"""Fetch only URL and class columns from the publisher's PhreshPhish train Parquet."""

from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
from hashlib import file_digest
import json
import time
from urllib.request import urlopen
from urllib.parse import urlsplit

import numpy as np

from fetch_deepurlbench import ROOT, HTTPRangeFile, parquet


API = "https://huggingface.co/api/datasets/phreshphish/phreshphish"
RESOLVE = "https://huggingface.co/datasets/phreshphish/phreshphish/resolve"
LABELS = {"benign": 0, "phish": 1}


def read_json(url):
    with urlopen(url, timeout=45) as response:
        return json.load(response)


def fetch_shard(shard, revision, seed):
    name, size = shard["path"], shard["size"]
    for attempt in range(3):
        try:
            rng = np.random.default_rng(seed)
            stream = HTTPRangeFile(f"{RESOLVE}/{revision}/{name}", size, limit=20_000_000)
            with stream:
                dataset = parquet.ParquetFile(stream)
                if not {"url", "label"}.issubset(dataset.schema_arrow.names):
                    raise ValueError("Expected URL and label columns")
                rows = []
                for batch in dataset.iter_batches(columns=["url", "label"], batch_size=4096, use_threads=False):
                    for raw, label, sample in zip(batch["url"].to_pylist(), batch["label"].to_pylist(),
                                                  rng.random(batch.num_rows)):
                        if label not in LABELS or not isinstance(raw, str) or not 8 <= len(raw) <= 8192:
                            continue
                        try:
                            parts = urlsplit(raw if "://" in raw else "https://" + raw)
                        except ValueError:
                            continue
                        # Preserve rare real benign query URLs. Sample more common shapes to bound memory.
                        keep = 1.0 if label == "benign" and parts.query else 0.55
                        if sample < keep:
                            rows.append((raw, LABELS[label], bool(parts.query)))
                return rows, stream.bytes_read
        except OSError:
            if attempt == 2:
                raise
            time.sleep(1 + attempt)


def main():
    dataset = read_json(API)
    revision = dataset["sha"]
    manifest = read_json(f"{API}/tree/{revision}/data?limit=500")
    shards = sorted(
        [item for item in manifest if item["path"].startswith("data/train-") and item["path"].endswith(".parquet")],
        key=lambda item: item["path"],
    )
    if not shards:
        raise ValueError("Publisher TRAIN Parquet manifest empty")
    stride = np.linspace(0, len(shards) - 1, min(40, len(shards)), dtype=int)
    selected = [shards[index] for index in stride]
    out = ROOT / "data" / "local"
    out.mkdir(parents=True, exist_ok=True)
    destination = out / "phreshphish_development.csv"
    temporary = destination.with_suffix(".part")
    count = [0, 0]
    query_count = [0, 0]
    transferred = 0
    print(f"Reading URL and label columns from {len(selected)} official training shards.", flush=True)
    with temporary.open("w", encoding="utf-8", newline="") as handle, ThreadPoolExecutor(max_workers=4) as executor:
        writer = csv.writer(handle)
        writer.writerow(["url", "label"])
        futures = [executor.submit(fetch_shard, shard, revision, 42831 + i) for i, shard in enumerate(selected)]
        for shard, future in zip(selected, futures):
            rows, read_bytes = future.result()
            for raw, label, query in rows:
                writer.writerow((raw, label))
                count[label] += 1
                query_count[label] += query
            transferred += read_bytes
            print(f"{shard['path']}: {len(rows):,} URLs, {transferred:,} bytes total.", flush=True)
    temporary.replace(destination)
    with destination.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    provenance = {
        "source": "PhreshPhish", "publication": "https://arxiv.org/abs/2507.10854",
        "licence": "CC BY 4.0, anti-phishing research terms",
        "dataset": API, "revision": revision, "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "columns_read": ["url", "label"], "author_split": "train",
        "shards": [item["path"] for item in selected], "bytes_transferred": transferred,
        "rows": dict(zip(["benign", "phishing"], count)),
        "query_rows": dict(zip(["benign", "phishing"], query_count)),
        "sha256": digest,
    }
    (out / "phreshphish_provenance.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {sum(count):,} URLs, including {query_count[0]:,} benign URLs with queries.", flush=True)


if __name__ == "__main__":
    main()
