"""One locked comparison on the publisher's separately held-out Phish360 URLs."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlsplit, urlunsplit

from v6_data import (
    CSV, LOCAL, REPORTS, ROOT, acquire_phish360, checksum, known_domains,
    normalize, read_json, registered_domain, write_json,
)
from v6_model import DeepLinkClassifier, FrozenV5, encode_inputs, np, probabilities, torch
from signals import expanded_features
from train import metrics


PLAN = REPORTS / "holdout_plan.json"
RESULT = REPORTS / "holdout_results.json"
MODEL = ROOT / "artifacts" / "local" / "v6_deep_link_specialist.pt"
POLICY = MODEL.with_name("v6_research_policy.json")
TEST_INPUT = LOCAL / "phish360_test.csv"
TEST_MANIFEST = LOCAL / "phish360_test_manifest.json"


def freeze():
    if PLAN.exists():
        return read_json(PLAN)
    if TEST_INPUT.exists() or TEST_MANIFEST.exists():
        raise ValueError("Publisher test inputs already exist outside the frozen comparison")
    scores = read_json(REPORTS / "calibration_refinement.json")
    policy = read_json(POLICY)
    if (policy["candidate"] != scores["selected"] or scores["selected"] == "v5_frozen"
            or checksum(MODEL) != scores["artifact_sha256"] or checksum(CSV) != scores["corpus_sha256"]):
        raise ValueError("The selected development configuration is inconsistent")
    plan = {
        "frozen_utc": datetime.now(timezone.utc).isoformat(), "source": "Phish360",
        "author_split": "Test", "models": ["frozen V5", "selected V6 development candidate"],
        "policy": policy, "specialist_sha256": checksum(MODEL), "policy_sha256": checksum(POLICY),
        "corpus_sha256": checksum(CSV),
        "primary": "One URL per (registered domain, author label) for deep links only",
        "secondary": "All eligible exact-deduplicated URLs with both URL-shape slices",
        "exclusions": "Every V6 development, known V5 development and prior evaluation domain",
    }
    with PLAN.open("x", encoding="utf-8", newline="\n") as file:
        json.dump(plan, file, indent=2, allow_nan=False)
        file.write("\n")
    return plan


def cohort(qa):
    v5_domains, historical, past, _ = known_domains(qa)
    with CSV.open(encoding="utf-8", newline="") as file:
        seen = {row["domain"] for row in csv.DictReader(file)}
    seen.update(v5_domains)
    seen.update(historical)
    seen.update(past)
    raw_counts, excluded = Counter(), Counter()
    records = {}
    conflicts = set()
    with TEST_INPUT.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            label = int(row["label"])
            raw_counts[label] += 1
            try:
                canonical, parts, url = normalize(row["url"])
                domain = registered_domain(canonical)
            except ValueError:
                excluded["invalid_or_unsupported"] += 1
                continue
            if domain in seen:
                excluded["prior_domain_overlap"] += 1
                continue
            safe = urlsplit(url)
            key = urlunsplit(("https", safe.netloc.removeprefix("www."), safe.path, safe.query, ""))
            if key in conflicts:
                excluded["ambiguous_label"] += 1
                continue
            prior = records.get(key)
            if prior and prior[1] != label:
                conflicts.add(key)
                del records[key]
                excluded["ambiguous_label"] += 2
                continue
            if prior:
                excluded["duplicate"] += 1
                continue
            records[key] = (url, label, domain, bool(parts.path or parts.query), bool(parts.query))
    if len(records) + sum(excluded.values()) != sum(raw_counts.values()):
        raise ValueError("Holdout filtering counts do not reconcile")
    return list(records.values()), raw_counts, excluded


def test(qa):
    if RESULT.exists():
        raise FileExistsError("This locked holdout has already been scored")
    plan = freeze()
    if (checksum(MODEL) != plan["specialist_sha256"] or checksum(POLICY) != plan["policy_sha256"]
            or checksum(CSV) != plan["corpus_sha256"]):
        raise ValueError("A frozen model, policy or development corpus changed")
    if not TEST_MANIFEST.exists():
        acquire_phish360("test")
    manifest = read_json(TEST_MANIFEST)
    if manifest["author_split"] != "test" or checksum(TEST_INPUT) != manifest["sha256"]:
        raise ValueError("Publisher holdout differs from its source manifest")
    rows, raw_counts, excluded = cohort(qa)
    if not rows:
        raise ValueError("No fresh domains remain in this publisher holdout")
    urls, labels, domains, deep, query = zip(*rows)
    labels, domains = np.asarray(labels), np.asarray(domains)
    deep, query = np.asarray(deep), np.asarray(query)
    representative = {}
    for i in np.flatnonzero(deep):
        identity = (domains[i], labels[i])
        digest = sha256(urls[i].encode()).digest()
        if identity not in representative or digest < representative[identity][0]:
            representative[identity] = (digest, i)
    primary = np.asarray([i for _, i in representative.values()], dtype=np.int64)
    print(f"Held out {len(rows):,} URLs and {len(primary):,} domain/class deep-link representatives.", flush=True)
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    features = np.asarray([expanded_features(url) for url in urls], dtype=np.float32)
    data = SimpleNamespace(urls=list(urls), features=features)
    v5 = FrozenV5(device)
    baseline = v5.score(data.urls, data.features)
    policy = plan["policy"]
    if v5.report["selected_artifact_sha256"] != policy["v5_sha256"]:
        raise ValueError("The baseline checkpoint differs from the frozen V6 policy")
    checkpoint = torch.load(MODEL, map_location=device, weights_only=True)
    model = DeepLinkClassifier(checkpoint["use_query_keys"]).to(device)
    model.load_state_dict(checkpoint["state"])
    mean, std = (checkpoint[key].cpu().numpy() for key in ("mean", "std"))
    tensors = encode_inputs(data, mean, std, checkpoint["use_query_keys"], device)
    focused = probabilities(model, tensors, torch.arange(len(rows), device=device))
    weight = policy["specialist_weight"]
    adjusted = weight * focused + (1 - weight) * baseline
    if not np.all(np.isfinite(adjusted)) or not np.all(np.isfinite(baseline)):
        raise ValueError("A held-out model returned invalid scores")
    before = baseline >= v5.threshold
    after = np.where(deep, adjusted >= policy["deep_threshold"], baseline >= policy["root_threshold"])

    def paired(selection):
        expected = labels[selection]
        old, new = before[selection], after[selection]
        return {
            "v5": metrics(expected, old, 0.5), "v6": metrics(expected, new, 0.5),
            "benign_domains": len(set(domains[selection][expected == 0])),
            "phishing_domains": len(set(domains[selection][expected == 1])),
            "phishing_rescued": int(np.count_nonzero((expected == 1) & ~old & new)),
            "phishing_regressions": int(np.count_nonzero((expected == 1) & old & ~new)),
        }

    primary_result = paired(primary)
    report = {
        "plan_sha256": checksum(PLAN), "policy": policy, "publisher_manifest": manifest,
        "raw_label_counts": raw_counts, "excluded": excluded, "eligible_registered_domains": len(set(domains)),
        "primary_domain_class_deep_links": primary_result, "all_deep_links": paired(deep),
        "roots": paired(~deep), "query_links": paired(query), "all_links": paired(np.arange(len(rows))),
    }
    write_json(RESULT, report)
    for model_name in ("v5", "v6"):
        counts = primary_result[model_name]
        print(f"{model_name.upper()} deep holdout: {counts['tp']} phishing caught, {counts['fn']} missed, "
              f"{counts['fp']} benign escalated, {counts['tn']} benign kept out.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-qa", type=Path, required=True)
    test(parser.parse_args().prior_qa)
