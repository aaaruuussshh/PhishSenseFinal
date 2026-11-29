"""Acquire additional development URLs and assemble group-disjoint V6 roles."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from hashlib import file_digest, sha256
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
V5 = ROOT.parent / "v5"
LOCAL = ROOT / "data" / "local"
REPORTS = ROOT / "reports"
CSV = LOCAL / "development.csv"
sys.path.insert(0, str(V5))

from prepare import LOCAL as V5_DATA, dataset_paths, load_exclusions, normalize, registered_domain


def checksum(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def write_json(path, values):
    pending = path.with_suffix(".part")
    pending.write_text(json.dumps(values, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    pending.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def new_role(domain):
    digest = sha256(("phishsense-v6-development-612947|" + domain).encode()).hexdigest()
    bucket = int(digest[:12], 16) % 100
    return "train" if bucket < 72 else "calibration" if bucket < 86 else "decision"


def acquire_phreshphish():
    from fetch_phreshphish import API, fetch_shard, read_json as read_remote_json

    earlier = read_json(V5_DATA / "phreshphish_provenance.json")
    revision = earlier["revision"]
    manifest = read_remote_json(f"{API}/tree/{revision}/data?limit=500")
    used = set(earlier["shards"])
    source = sorted(
        (item for item in manifest if item["path"].startswith("data/train-")
         and item["path"].endswith(".parquet") and item["path"] not in used),
        key=lambda item: item["path"],
    )
    if not source:
        raise ValueError("Publisher training shards were not available")
    path = LOCAL / "phreshphish_extra.csv"
    pending = path.with_suffix(".part")
    counts = [0, 0]
    queries = [0, 0]
    size = 0
    with pending.open("w", encoding="utf-8", newline="") as file, ThreadPoolExecutor(max_workers=4) as executor:
        writer = csv.writer(file)
        writer.writerow(("url", "label"))
        futures = [executor.submit(fetch_shard, shard, revision, 612947 + i) for i, shard in enumerate(source)]
        for shard, future in zip(source, futures):
            rows, transferred = future.result()
            for url, label, query in rows:
                writer.writerow((url, label))
                counts[label] += 1
                queries[label] += query
            size += transferred
            print(f"{shard['path']}: {len(rows):,} URL/label rows.", flush=True)
    pending.replace(path)
    write_json(LOCAL / "phreshphish_extra_manifest.json", {
        "revision": revision, "author_split": "train", "source": "PhreshPhish CC BY 4.0",
        "shards": [item["path"] for item in source], "rows_by_label": counts, "queries_by_label": queries,
        "bytes_fetched": size, "sha256": checksum(path), "created_utc": datetime.now(timezone.utc).isoformat(),
    })


def acquire_phish360(split="trainval"):
    from fetch_deepurlbench import HTTPRangeFile, parquet
    import pyarrow as pa

    resources = (
        (0, "1nsiCIAZoBOSs9bEEXq78Nveu6Q90SLzr", 500_062_998),
        (1, "1RVVwm0dwBvKzTenV4nnMbBEp60IYeMUO", 137_932_113),
    )

    class DriveRange(HTTPRangeFile):
        def read(self, length=-1):
            length = self.size - self.offset if length < 0 else min(length, self.size - self.offset)
            if length <= 0:
                return b""
            if self.bytes_read + length > self.limit:
                raise OSError("Parquet URL-column retrieval exceeded its byte budget")
            start, end = self.offset, self.offset + length - 1
            request = Request(self.url, headers={"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"})
            with urlopen(request, timeout=35) as response:
                if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{self.size}":
                    raise OSError("Public dataset provider did not return the requested byte range")
                data = response.read(length + 1)
            if len(data) != length:
                raise OSError("Incomplete Phish360 byte range")
            self.offset += length
            self.bytes_read += length
            return data

    path = LOCAL / f"phish360_{split}.csv"
    pending = path.with_suffix(".part")
    manifests = []
    with pending.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("url", "label"))
        for label, resource, size in resources:
            url = f"https://drive.usercontent.google.com/download?id={resource}&export=download&confirm=t"
            with DriveRange(url, size, limit=18_000_000) as stream:
                table = parquet.ParquetFile(stream)
                fields = {key.casefold(): key for key in table.schema_arrow.names}
                url_col, split_col = fields["url"], fields["image_path"]
                kept = 0
                for batch in table.iter_batches(columns=[url_col, split_col], use_threads=False):
                    indexes = []
                    for i, location in enumerate(batch[split_col].to_pylist()):
                        parts = location.replace("\\", "/").casefold().split("/") if isinstance(location, str) else []
                        if split in parts:
                            indexes.append(i)
                    urls = batch[url_col].take(pa.array(indexes, type=pa.int32())).to_pylist()
                    writer.writerows((raw, label) for raw in urls if isinstance(raw, str))
                    kept += sum(isinstance(raw, str) for raw in urls)
                manifests.append({
                    "label": label, "resource": resource, "selected_split_rows": kept,
                    "bytes_fetched": stream.bytes_read,
                })
                print(f"Phish360 class {label}: {kept:,} publisher {split} URLs.", flush=True)
                if not kept:
                    raise ValueError(f"Phish360 split metadata yielded no {split} URLs")
    pending.replace(path)
    write_json(LOCAL / f"phish360_{split}_manifest.json", {
        "source": "Phish360 via the authors' public benchmark repository, academic use",
        "publication": "https://doi.org/10.3390/app16020751", "author_split": split,
        "files": manifests, "sha256": checksum(path),
    })


def acquire_deepurlbench():
    from fetch_deepurlbench import CUTOFF, HTTPRangeFile, TRAIN_CLASSES, parquet
    import numpy as np

    previous = read_json(V5_DATA / "deepurlbench_provenance.json")
    path = LOCAL / "deepurlbench_extra.csv"
    pending = path.with_suffix(".part")
    counts = [0, 0]
    with HTTPRangeFile(limit=200_000_000) as stream:
        source = parquet.ParquetFile(stream)
        column = source.schema_arrow.names.index("first_seen")
        valid = []
        for index in range(source.num_row_groups):
            stats = source.metadata.row_group(index).column(column).statistics
            if index not in previous["row_groups"] and stats and stats.has_min_max and stats.max < CUTOFF:
                valid.append(index)
        if not valid:
            raise ValueError("No previously unused DeepURLBench training-window row groups")
        groups = [valid[i] for i in np.linspace(0, len(valid) - 1, min(2, len(valid)), dtype=int)]
        rng = np.random.default_rng(612947)
        with pending.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("url", "label"))
            for group in groups:
                local = [0, 0]
                total = source.metadata.row_group(group).num_rows
                for batch in source.iter_batches(batch_size=8192, row_groups=[group],
                                                 columns=["url", "label"], use_threads=False):
                    selected = np.flatnonzero(rng.random(batch.num_rows) < min(1.0, 52_000 / total))
                    for index in selected:
                        label = TRAIN_CLASSES.get(batch["label"][int(index)].as_py())
                        if label is not None and local[label] < 18_000:
                            url = batch["url"][int(index)].as_py()
                            if isinstance(url, str):
                                writer.writerow((url, label))
                                local[label] += 1
                counts = [left + right for left, right in zip(counts, local)]
                print(f"DeepURLBench training-window group {group}: {sum(local):,} URL/label rows.", flush=True)
        fetched = stream.bytes_read
    pending.replace(path)
    write_json(LOCAL / "deepurlbench_extra_manifest.json", {
        "source": "DeepURLBench CC BY-NC 4.0", "publisher_training_cutoff": CUTOFF.isoformat(),
        "groups": groups, "rows_by_label": counts, "bytes_fetched": fetched, "sha256": checksum(path),
    })


def known_domains(qa):
    seen = {}
    for revision in ("initial", "expanded", "enriched"):
        table, census = dataset_paths(revision)
        if checksum(table) != read_json(census)["corpus_sha256"]:
            raise ValueError("V5 development corpus failed its checksum")
        with table.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                if seen.setdefault(row["domain"], row["role"]) != row["role"]:
                    raise ValueError("Historical URL corpus domain roles disagree")
    known, earlier, recent, _ = load_exclusions(qa)
    with (V5_DATA / "blind_phreshphish_urls.csv").open(encoding="utf-8", newline="") as file:
        columns = csv.reader(file)
        assert next(columns)[0] == "domain"
        blind_domains = {row[0] for row in columns}
    return seen, known, earlier | recent | blind_domains, len(blind_domains)


def prepare(qa, extra_sources):
    seen, historic, held_out, blind_count = known_domains(qa)
    v5_train, _ = dataset_paths("enriched")
    target = {}
    conflicts = set()
    domain_counts = Counter()
    removed = Counter()
    counts = Counter()
    sizes = {}

    def add(url, label, domain, source, role, deep, query):
        parts = urlsplit(url)
        identity = urlunsplit(("https", parts.netloc.removeprefix("www."), parts.path, parts.query, ""))
        key = sha256(identity.encode()).digest()
        if key in conflicts:
            return
        existing = target.get(key)
        if existing:
            if label != existing[1]:
                conflicts.add(key)
                del target[key]
                removed[(source, "conflicting_labels")] += 1
            else:
                removed[(source, "duplicate")] += 1
            return
        if domain_counts[(domain, label)] >= 8:
            removed[(source, "domain_cap")] += 1
            return
        domain_counts[(domain, label)] += 1
        target[key] = (url, label, domain, source, role, deep, query)

    with v5_train.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["role"] == "train" and row["domain"] not in held_out:
                add(row["url"], int(row["label"]), row["domain"], row["source"], "train",
                    int(row["deep"]), int(row["query"]))

    for source in extra_sources:
        path = LOCAL / f"{source}.csv"
        sizes[source] = checksum(path)
        with path.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                try:
                    canonical, parts, safe = normalize(row["url"])
                    domain = registered_domain(canonical)
                except ValueError:
                    removed[(source, "invalid")] += 1
                    continue
                if domain in held_out or seen.get(domain, "train") != "train":
                    removed[(source, "prior_evaluation_domain")] += 1
                    continue
                role = "train" if domain in historic or domain in seen else new_role(domain)
                add(safe, int(row["label"]), domain, source, role, int(bool(parts.path or parts.query)),
                    int(bool(parts.query)))

    REPORTS.mkdir(parents=True, exist_ok=True)
    roles_by_domain = {}
    pending = CSV.with_suffix(".part")
    with pending.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("url", "label", "domain", "source", "role", "deep", "query"))
        for row in target.values():
            _, label, domain, source, role, deep, query = row
            if roles_by_domain.setdefault(domain, role) != role:
                raise ValueError("A new domain spans roles")
            counts[(role, source, label, deep, query)] += 1
            writer.writerow(row)
    pending.replace(CSV)
    write_json(REPORTS / "data_census.json", {
        "corpus_sha256": checksum(CSV), "protocol_sha256": checksum(ROOT / "protocol.json"),
        "v5_reference_train_sha256": checksum(v5_train), "extra_input_shas": sizes,
        "prior_blind_domain_keys_excluded": blind_count, "overlap_between_roles": 0,
        "counts": [dict(role=r, source=s, label=l, deep=d, query=q, rows=n)
                   for (r, s, l, d, q), n in sorted(counts.items())],
        "filtered": [dict(source=s, reason=r, rows=n) for (s, r), n in sorted(removed.items())],
    })
    for role in ("train", "calibration", "decision"):
        rows = [row for row in target.values() if row[4] == role]
        print(f"{role}: {len(rows):,} URLs, {len({r[2] for r in rows}):,} domains, "
              f"{sum(r[5] and r[1] for r in rows):,} deep phishing and "
              f"{sum(r[5] and not r[1] for r in rows):,} deep benign.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("fetch", "fetch-phish360", "fetch-deepurlbench", "prepare"))
    parser.add_argument("--prior-qa", type=Path)
    parser.add_argument("--source", action="append")
    args = parser.parse_args()
    LOCAL.mkdir(parents=True, exist_ok=True)
    if args.mode == "fetch":
        acquire_phreshphish()
    elif args.mode == "fetch-phish360":
        acquire_phish360()
    elif args.mode == "fetch-deepurlbench":
        acquire_deepurlbench()
    else:
        if args.prior_qa is None:
            parser.error("prepare requires --prior-qa")
        prepare(args.prior_qa, args.source or ["phreshphish_extra"])
