"""Lock the selected V5 model and run a phishing-only blind evaluation once."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import time
from types import SimpleNamespace
from urllib.parse import urlsplit, urlunsplit

from prepare import LOCAL, ROOT, dataset_paths, load_exclusions, normalize, registered_domain


REPORTS = ROOT / "reports"
PLAN = REPORTS / "blind_phreshphish_plan.json"
RESULT = REPORTS / "blind_phreshphish_results.json"
INPUT = LOCAL / "blind_phreshphish_urls.csv"
INPUT_MANIFEST = LOCAL / "blind_phreshphish_input_manifest.json"
ARTIFACTS = ROOT / "artifacts" / "local"
REVISIONS = ("initial", "expanded", "enriched")
UPSTREAM_REVISION = "eca603e0ecd4f698f8d4d226c088659e72681239"
TEST_SHARD = re.compile(r"data/test-[0-9]+\.parquet")
SCORE_FILES = ("prepare.py", "signals.py", "train.py", "train_cnn.py", "blind_phishing_test.py")


def checksum(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_new_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as target:
        json.dump(value, target, indent=2, allow_nan=False)
        target.write("\n")


def freeze():
    candidates = [read_json(REPORTS / f"{run}.json") for run in ("v5_cnn", "v5_cnn_ranking")]
    best = max(candidates, key=lambda item: item["candidates"][item["selected"]]["decision_rank"])
    checkpoint = ARTIFACTS / (best["run"] + ".pt")
    linear = ARTIFACTS / "v5_expanded.joblib"
    if checksum(checkpoint) != best["selected_artifact_sha256"] or checksum(linear) != best["linear_artifact_sha256"]:
        raise ValueError("The model or its linear component does not match development records")
    corpora = {}
    for revision in REVISIONS:
        table, census = dataset_paths(revision)
        expected = read_json(census)["corpus_sha256"]
        if checksum(table) != expected:
            raise ValueError(f"The {revision} development corpus differs from its census")
        corpora[revision] = expected
    selected = best["candidates"][best["selected"]]["decision"]
    plan = {
        "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "development_model": best["run"], "candidate": best["selected"],
        "checkpoint": checkpoint.name, "checkpoint_sha256": best["selected_artifact_sha256"],
        "linear_component": linear.name, "linear_component_sha256": best["linear_artifact_sha256"],
        "threshold": selected["threshold"],
        "development_result": selected["overall"],
        "development_corpora_sha256": corpora,
        "scoring_code_sha256": {name: checksum(ROOT / name) for name in SCORE_FILES},
        "source": "phreshphish/phreshphish", "source_revision": UPSTREAM_REVISION,
        "publisher_split": "test", "test_label": "phish", "source_columns": ["url", "label"],
        "exclusions": "V5 train, calibration and decision domains from all revisions; historical development, prior external and Android QA exposure ledgers",
        "primary_unit": "One URL per registered domain, picked by ascending SHA-256 of the normalized URL",
        "secondary_unit": "All deduplicated eligible normalized URLs",
        "positive_rule": "frozen score >= frozen threshold",
    }
    save_new_json(PLAN, plan)
    print(f"Locked {checkpoint.name}, threshold {plan['threshold']:.12f}, publisher test revision {UPSTREAM_REVISION}.")


def verified_plan():
    plan = read_json(PLAN)
    for name, digest in plan["scoring_code_sha256"].items():
        if checksum(ROOT / name) != digest:
            raise ValueError(f"Scoring code has changed since the blind test was locked: {name}")
    for filename, digest in ((plan["checkpoint"], plan["checkpoint_sha256"]),
                             (plan["linear_component"], plan["linear_component_sha256"])):
        if checksum(ARTIFACTS / filename) != digest:
            raise ValueError(f"Frozen artifact has changed: {filename}")
    return plan


def excluded_domains(plan, qa_folder):
    development = set()
    for revision, expected in plan["development_corpora_sha256"].items():
        table, _ = dataset_paths(revision)
        if checksum(table) != expected:
            raise ValueError(f"The {revision} development corpus changed after locking")
        with table.open(encoding="utf-8", newline="") as file:
            development.update(row["domain"] for row in csv.DictReader(file))
    historical, exposed, recent, _ = load_exclusions(qa_folder)
    return development, historical | exposed | recent


def fetch_test_shard(shard, plan):
    from fetch_deepurlbench import HTTPRangeFile, parquet
    from fetch_phreshphish import RESOLVE

    revision, path = plan["source_revision"], shard["path"]
    location = f"{RESOLVE}/{revision}/{path}"
    for attempt in range(3):
        try:
            with HTTPRangeFile(location, shard["size"], limit=20_000_000) as stream:
                file = parquet.ParquetFile(stream)
                if not set(plan["source_columns"]).issubset(file.schema_arrow.names):
                    raise ValueError(f"Publisher shard {path} lacks URL and label columns")
                counts, urls = Counter(), []
                for batch in file.iter_batches(columns=plan["source_columns"], use_threads=False):
                    labels = batch["label"].to_pylist()
                    counts.update(labels)
                    urls.extend(url for url, label in zip(batch["url"].to_pylist(), labels)
                                if label == plan["test_label"])
                return counts, urls, stream.bytes_read
        except OSError:
            if attempt == 2:
                raise
            time.sleep(attempt + 1)


def prepare_input(qa_folder):
    from fetch_phreshphish import API, read_json as fetch_json

    if INPUT_MANIFEST.exists():
        raise FileExistsError("A blind input manifest already exists")
    plan = verified_plan()
    development, old_exposure = excluded_domains(plan, qa_folder)
    manifest = fetch_json(f"{API}/tree/{plan['source_revision']}/data?limit=500")
    shards = sorted((item for item in manifest if TEST_SHARD.fullmatch(item["path"])), key=lambda row: row["path"])
    if not shards:
        raise ValueError("Publisher test split is unavailable at the locked revision")
    accepted = {}
    label_counts, excluded = Counter(), Counter()
    transferred = 0
    with ThreadPoolExecutor(max_workers=4) as executor:
        requests = [executor.submit(fetch_test_shard, shard, plan) for shard in shards]
        for index, request in enumerate(requests, start=1):
            labels, urls, byte_count = request.result()
            label_counts.update(labels)
            transferred += byte_count
            for raw in urls:
                try:
                    canonical, _, url = normalize(raw)
                    domain = registered_domain(canonical)
                except ValueError:
                    excluded["invalid_or_unsupported"] += 1
                    continue
                if domain in development:
                    excluded["v5_development_domain"] += 1
                    continue
                if domain in old_exposure:
                    excluded["prior_project_domain"] += 1
                    continue
                parts = urlsplit(url)
                identity = urlunsplit(("https", parts.netloc.removeprefix("www."), parts.path, parts.query, ""))
                if identity in accepted:
                    excluded["duplicate_normalized_url"] += 1
                    continue
                accepted[identity] = (domain, url)
            if index % 5 == 0 or index == len(shards):
                print(f"Read {index}/{len(shards)} official test shards.", flush=True)
    if len(accepted) + sum(excluded.values()) != label_counts[plan["test_label"]]:
        raise ValueError("Publisher phishing rows did not reconcile with filtering")
    if not accepted:
        raise ValueError("No domain-disjoint phishing URLs remain after filtering")
    representatives = {}
    for domain, url in accepted.values():
        key = sha256(url.encode("utf-8")).hexdigest()
        if domain not in representatives or key < representatives[domain]:
            representatives[domain] = key
    pending = INPUT.with_suffix(".part")
    with pending.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("domain", "url", "representative"))
        for domain, url in accepted.values():
            key = sha256(url.encode("utf-8")).hexdigest()
            writer.writerow((domain, url, int(key == representatives[domain])))
    pending.replace(INPUT)
    save_new_json(INPUT_MANIFEST, {
        "locked_plan_sha256": checksum(PLAN), "input_sha256": checksum(INPUT),
        "publisher_shards": [row["path"] for row in shards], "bytes_transferred": transferred,
        "publisher_class_counts": label_counts, "excluded_counts_in_order": {
            key: excluded[key] for key in
            ("invalid_or_unsupported", "v5_development_domain", "prior_project_domain", "duplicate_normalized_url")
        },
        "v5_development_domains": len(development), "prior_project_domains": len(old_exposure),
        "eligible_urls": len(accepted), "eligible_domains": len(representatives),
    })
    print(f"Sealed {len(accepted):,} eligible phishing URLs across {len(representatives):,} unseen domains.")


def score(device_name):
    import numpy as np
    from train_cnn import URLCNN, expanded_features, joblib, probabilities, tensor_inputs, torch
    from train import predict_bundle

    plan = verified_plan()
    manifest = read_json(INPUT_MANIFEST)
    if manifest["locked_plan_sha256"] != checksum(PLAN) or manifest["input_sha256"] != checksum(INPUT):
        raise ValueError("Blind inputs differ from the sealed preparation record")
    if RESULT.exists():
        raise FileExistsError("A scored blind test already exists")
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    device = torch.device(device_name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable. Use --device cpu to replay the frozen model.")
    checkpoint = torch.load(ARTIFACTS / plan["checkpoint"], map_location=device, weights_only=True)
    if (checkpoint["candidate"] != plan["candidate"] or checkpoint["threshold"] != plan["threshold"]
            or checkpoint["linear_artifact_sha256"] != plan["linear_component_sha256"]
            or checkpoint["root_deep_cutoffs"] is not None):
        raise ValueError("Checkpoint configuration differs from the selected global-cutoff model")
    linear = joblib.load(ARTIFACTS / plan["linear_component"])
    model = URLCNN().to(device)
    model.load_state_dict(checkpoint["state"])
    mean, std = (checkpoint[key].cpu().numpy() for key in ("mean", "std"))
    blend = checkpoint["cnn_weight"]

    def infer(urls):
        features = np.asarray([expanded_features(url) for url in urls], dtype=np.float32)
        inputs = tensor_inputs(SimpleNamespace(urls=urls, features=features), mean, std, device)
        rows = torch.arange(len(urls), device=device)
        return blend * probabilities(model, inputs, rows) + (1 - blend) * predict_bundle(linear, urls, features)

    threshold = plan["threshold"]
    development, _ = dataset_paths("enriched")
    with development.open(encoding="utf-8", newline="") as file:
        replay = [(row["url"], row["label"] == "1") for row in csv.DictReader(file) if row["role"] == "decision"]
    replay_labels = np.array([label for _, label in replay], dtype=bool)
    replay_positive = infer([url for url, _ in replay]) >= threshold
    tp = int(np.count_nonzero(replay_positive & replay_labels))
    fp = int(np.count_nonzero(replay_positive & ~replay_labels))
    if tp != plan["development_result"]["tp"] or fp != plan["development_result"]["fp"]:
        raise ValueError("Frozen inference failed to reproduce the stored development counts")
    print("Frozen inference reproduced the selected development result.", flush=True)

    with INPUT.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    urls = [row["url"] for row in rows]
    domains = {row["domain"] for row in rows}
    representatives = [i for i, row in enumerate(rows) if row["representative"] == "1"]
    representative_domains = {rows[i]["domain"] for i in representatives}
    if (len(urls) != manifest["eligible_urls"] or len(domains) != manifest["eligible_domains"]
            or len(representatives) != len(domains) or representative_domains != domains):
        raise ValueError("Sealed URL and domain counts differ from the input manifest")
    eligible = infer(urls)
    if not np.all(np.isfinite(eligible)) or np.any((eligible < 0) | (eligible > 1)):
        raise ValueError("The frozen model returned invalid blind scores")
    detected = eligible >= threshold

    def totals(selection):
        caught = int(np.count_nonzero(selection))
        return {"phishing_urls": len(selection), "caught": caught, "missed": len(selection) - caught,
                "recall": caught / len(selection) if len(selection) else None}

    representative_scores = detected[representatives]
    roots = np.array([not (part.path or part.query) for part in (urlsplit(urls[i]) for i in representatives)])
    result = {
        "scored_utc": datetime.now(timezone.utc).isoformat(), "plan_sha256": checksum(PLAN),
        "source_revision": plan["source_revision"], "device": device_name,
        "candidate": plan["candidate"], "checkpoint": plan["checkpoint"],
        "threshold": threshold, "cnn_weight": blend, "preflight_development_match": True,
        "source_and_filtering": manifest,
        "primary_one_per_domain": totals(representative_scores),
        "secondary_all_urls": totals(detected),
        "representative_roots": totals(representative_scores[roots]),
        "representative_deep_links": totals(representative_scores[~roots]),
    }
    save_new_json(RESULT, result)
    print(json.dumps({key: result[key] for key in ("primary_one_per_domain", "secondary_all_urls")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "prepare", "score"))
    parser.add_argument("--prior-qa", type=Path)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    elif args.stage == "prepare":
        if args.prior_qa is None:
            parser.error("prepare requires --prior-qa")
        prepare_input(args.prior_qa)
    else:
        score(args.device)
