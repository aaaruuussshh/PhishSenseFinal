"""Build V5 development data with URL/group deduplication and preserved historical roles."""

import argparse
import bz2
from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit, urlunsplit
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / "data" / "local"
ML = ROOT.parent
sys.path.insert(0, str(ML.parent))
from ml.src.dataset import registered_domain
from ml.src.url_normalizer_v2 import normalize_url

SECRET_KEY = re.compile(r"(?:^|[-_])(?:token|session|sid|auth|password|secret|key|signature|sig|email|phone|code)(?:$|[-_])", re.I)
SECRET_VALUE_ATOM = re.compile(r"%[a-fA-F0-9]{2}|[a-zA-Z]|[0-9]")
SCORE_FILES = (
    "commoncrawl_exposed_registered_domains.txt",
    "openphish_exposed_registered_domains.txt",
)
SEED = "phishsense-url-v5-42831"


@dataclass(frozen=True, slots=True)
class Example:
    url: str
    label: int
    domain: str
    source: str
    role: str
    deep: bool
    query: bool


def digest(raw):
    return sha256(raw.encode("utf-8")).hexdigest()


def rank(raw, salt=SEED):
    return int(digest(salt + "|" + raw)[:12], 16)


def group_role(group):
    bucket = rank(group) % 100
    return "train" if bucket < 78 else "calibration" if bucket < 89 else "decision"


def normalize(raw):
    if not isinstance(raw, str) or len(raw) > 8192:
        raise ValueError("missing or overlong URL")
    normalized = normalize_url(raw)
    parts = urlsplit(normalized)
    if parts.username is not None or parts.password is not None:
        raise ValueError("embedded user information")
    query = []
    for item in parts.query.split("&"):
        key, sep, value = item.partition("=")
        if sep and (SECRET_KEY.search(unquote(key)) or "@" in unquote(value)):
            value = SECRET_VALUE_ATOM.sub(
                lambda part: "%30" if part[0].startswith("%") else "0" if part[0].isdigit() else "x",
                value,
            )
        query.append(key + sep + value)
    safe = normalize_url(urlunsplit(("https", parts.netloc, parts.path, "&".join(query), "")))
    return normalized, parts, safe


def prior_qa(qa):
    prior = set()
    evaluated = qa / "real_link_qa_state" / "run-private.json"
    if evaluated.is_file():
        prior.update(case["url"] for case in json.loads(evaluated.read_text(encoding="utf-8")))
    op_file = qa / "real_openphish_feed.txt"
    op_urls = set(op_file.read_text(encoding="utf-8-sig").splitlines())
    prior.update(op_urls)
    pt_file = qa / "real_phishtank_feed.bz2"
    positives = json.loads(bz2.decompress(pt_file.read_bytes()))
    seen = set(op_urls)
    matching = []
    for item in sorted(positives, key=lambda row: (row["verification_time"], row["phish_id"]), reverse=True):
        url = item["url"]
        if item["verified"] != "yes" or item["online"] != "yes" or url in seen:
            continue
        try:
            if not urlsplit(url).hostname or urlsplit(url).username is not None:
                continue
        except ValueError:
            continue
        seen.add(url)
        matching.append(url)
        if len(matching) == 300:
            break
    prior.update(matching)
    return prior, positives


def load_exclusions(qa):
    historical = set((ML / "data/external/v4_fresh/global_development_registered_domains.txt").read_text(
        encoding="utf-8").splitlines())
    ledger = Path.home() / "Downloads/PhishSense_Missing_ML_Data_2026-10-23.zip"
    exposed = set()
    with ZipFile(ledger) as archive:
        for name in SCORE_FILES:
            path = next(member for member in archive.namelist() if member.endswith("/" + name))
            exposed.update(archive.read(path).decode("utf-8-sig").splitlines())
    prior, positives = prior_qa(qa)
    recent_domains = set()
    for url in prior:
        try:
            recent_domains.add(registered_domain(url))
        except ValueError:
            pass
    return historical, exposed, recent_domains, positives


def latest_stress(positives, reserved, limit):
    selected = {}
    for row in positives:
        if (row["verified"] != "yes" or row["online"] != "yes"
                or row.get("submission_time", "") <= "2026-10-03"):
            continue
        if rank(row["url"], "later-verified-positives") % 100 >= 32:
            continue
        try:
            url = normalize_url(row["url"])
            domain = registered_domain(url)
        except ValueError:
            continue
        if domain in reserved:
            continue
        order = rank(url, "later-within-domain")
        previous = selected.get(domain)
        if previous is None or order < previous[0]:
            selected[domain] = (order, url)
    domains = sorted(selected, key=lambda domain: rank(domain, "later-group"))[:limit]
    return [(selected[domain][1], 1, "later_phishtank") for domain in domains]


def rows_from_legacy():
    eligible = {"phiusiil_benign": 12, "phiusiil_phishing": 24, "phishtank_phishing": 32}
    with (ML / "data/processed_v3/train.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            origin = next((name for name in eligible if row["source"] == name), None)
            if origin and rank(row["canonical_url"], "legacy-size") % 100 < eligible[origin]:
                yield row["canonical_url"], int(row["label"]), "legacy_" + origin


def sampled_urls(filename, source_name, benign_percent, phishing_percent):
    with (LOCAL / filename).open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            label = int(row["label"])
            keep = phishing_percent if label else benign_percent
            if rank(row["url"], source_name + "-size") % 100 < keep:
                yield row["url"], label, source_name


def rows_from_new_sources(revision):
    if revision != "initial":
        yield from sampled_urls("phreshphish_development.csv", "phreshphish", 100, 100)
    if revision == "enriched":
        with (LOCAL / "publisher_query_development.csv").open(encoding="utf-8", newline="") as source:
            for row in csv.DictReader(source):
                yield row["url"], int(row["label"]), row["source"]
    yield from sampled_urls("deepurlbench_development.csv", "deepurlbench", 55, 35)
    with ZipFile(LOCAL / "phishvn_v4.zip") as archive:
        # The published train CSV is the only archive split opened for modelling.
        with io.TextIOWrapper(archive.open("data/splits/url_train.csv"), encoding="utf-8-sig", newline="") as source:
            for row in csv.DictReader(source):
                if row["label"] == "phishing" and row["source"] == "tinnhiemmang" and row["tier"] in ("gold", "silver"):
                    yield row["url"], 1, "phishvn_verified"
                elif row["label"] == "benign" and row["source"] in ("tinnhiem_web", "tinnhiem_org") and row["tier"] == "gold":
                    yield row["url"], 0, "phishvn_trusted"
    with (LOCAL / "legitphish.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if row["ClassLabel"] == "1":
                try:
                    parts = urlsplit(row["URL"])
                    if parts.query or parts.path not in ("", "/"):
                        yield row["URL"], 0, "legitphish_deep"
                except ValueError:
                    continue


def dataset_paths(revision):
    suffix = "" if revision == "initial" else "_" + revision
    return LOCAL / f"v5_development{suffix}.csv", ROOT / "reports" / f"data_census{suffix}.json"


def prepare(qa, revision):
    historical, exposed, recent, positives = load_exclusions(qa)
    withheld = exposed | recent
    validation_stress = latest_stress(positives, withheld | historical, 3200)
    del positives
    stress_domains = {registered_domain(url) for url, _, _ in validation_stress}
    rejected = Counter()
    by_identity = {}
    conflicts = set()
    domain_budget = Counter()

    def add(raw, label, source):
        try:
            canonical, parts, safe = normalize(raw)
            domain = registered_domain(canonical)
        except ValueError:
            rejected[(source, "invalid_or_sensitive")] += 1
            return
        legacy = source.startswith("legacy_")
        stress = source == "later_phishtank"
        if (domain in withheld or (not legacy and domain in historical)
                or (not stress and domain in stress_domains)):
            rejected[(source, "excluded_domain")] += 1
            return
        safe_parts = urlsplit(safe)
        authority = safe_parts.netloc.removeprefix("www.")
        identity = digest(urlunsplit(("https", authority, safe_parts.path, safe_parts.query, "")))
        if identity in conflicts:
            rejected[(source, "conflict")] += 1
            return
        existing = by_identity.get(identity)
        if existing:
            if existing.label != label:
                conflicts.add(identity)
                del by_identity[identity]
                rejected[(source, "conflict")] += 1
            else:
                rejected[(source, "duplicate")] += 1
            return
        budget_key = (domain, label)
        if domain_budget[budget_key] >= 8:
            rejected[(source, "domain_cap")] += 1
            return
        domain_budget[budget_key] += 1
        role = "decision" if stress else group_role(domain)
        by_identity[identity] = Example(safe, label, domain, source, role, bool(parts.path or parts.query), bool(parts.query))

    for loader in (rows_from_new_sources(revision), rows_from_legacy(), iter(validation_stress)):
        for raw, label, source in loader:
            add(raw, label, source)

    rows = list(by_identity.values())
    domain_roles = {}
    for record in rows:
        assert domain_roles.setdefault(record.domain, record.role) == record.role
    path, census_path = dataset_paths(revision)
    temporary = path.with_suffix(".part")
    with temporary.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["url", "label", "domain", "source", "role", "deep", "query"])
        for row in rows:
            writer.writerow([row.url, row.label, row.domain, row.source, row.role, int(row.deep), int(row.query)])
    temporary.replace(path)
    counts = Counter((r.role, r.source, r.label, r.deep, r.query) for r in rows)
    groups = Counter((r.role, r.source, r.label) for r in rows)
    census = {
        "revision": revision,
        "corpus_sha256": sha256(path.read_bytes()).hexdigest(),
        "protocol_sha256": sha256((ROOT / "protocol.json").read_bytes()).hexdigest(),
        "historic_exclusion_domains": len(historical),
        "exposed_exclusion_domains": len(exposed),
        "november_qa_exclusion_domains": len(recent),
        "source_role_counts": [{"role": role, "source": source, "label": label, "rows": count}
                               for (role, source, label), count in sorted(groups.items())],
        "structure_counts": [{"role": role, "source": source, "label": label, "deep": deep, "query": query, "rows": count}
                             for (role, source, label, deep, query), count in sorted(counts.items())],
        "rejected": [{"source": source, "reason": cause, "count": count}
                     for (source, cause), count in sorted(rejected.items())],
        "total_rows": len(rows), "total_domains": len(domain_roles), "role_domain_overlap": 0,
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    census_path.write_text(json.dumps(census, indent=2) + "\n", encoding="utf-8")
    for role in ("train", "calibration", "decision"):
        group = [r for r in rows if r.role == role]
        print(role, len(group), "rows", len({r.domain for r in group}), "domains",
              sum(r.label for r in group), "phishing", sum(r.deep and not r.label for r in group), "benign deep", flush=True)
    return census


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-qa", type=Path, required=True, help="Path to the app test workspace tmp directory.")
    parser.add_argument("--revision", choices=["initial", "expanded", "enriched"], default="initial")
    args = parser.parse_args()
    prepare(args.prior_qa, args.revision)
