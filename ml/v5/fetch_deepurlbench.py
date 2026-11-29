"""Fetch a bounded labelled URL sample from public DeepURLBench Parquet range requests."""

import csv
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / ".deps"))
import pyarrow.parquet as parquet

URL = "https://huggingface.co/datasets/DeepInstinct/DeepURLBench/resolve/main/urls_without_dns.parquet"
SIZE = 1_094_091_115
LIMIT = 360_000_000
CUTOFF = datetime(2022, 9, 1)
TRAIN_CLASSES = {"benign": 0, "phish": 1, "phishing": 1}


class HTTPRangeFile(io.RawIOBase):
    def __init__(self, url=URL, size=SIZE, limit=LIMIT):
        super().__init__()
        self.url = url
        self.size = size
        self.limit = limit
        self.offset = 0
        self.bytes_read = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.offset

    def seek(self, offset, whence=0):
        self.offset = {0: 0, 1: self.offset, 2: self.size}[whence] + offset
        if self.offset < 0:
            raise OSError("Negative parquet offset")
        return self.offset

    def read(self, length=-1):
        if length == -1:
            length = self.size - self.offset
        length = min(length, self.size - self.offset)
        if length <= 0:
            return b""
        if self.bytes_read + length > self.limit:
            raise OSError("Public Parquet sample byte limit exceeded")
        start, end = self.offset, self.offset + length - 1
        request = Request(f"{self.url}?download=true&offset={start}&end={end}",
                          headers={"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"})
        with urlopen(request, timeout=65) as response:
            expected = f"bytes {start}-{end}/{self.size}"
            if response.status != 206 or response.headers.get("Content-Range") != expected:
                raise OSError("Publisher failed to return the requested byte range")
            data = response.read(length + 1)
        if len(data) != length:
            raise OSError("Incomplete Parquet byte range")
        self.offset += length
        self.bytes_read += length
        return data


def main():
    out = ROOT / "data" / "local"
    out.mkdir(parents=True, exist_ok=True)
    destination = out / "deepurlbench_development.csv"
    pending = destination.with_suffix(".part")
    rng = np.random.default_rng(42831)
    stream = HTTPRangeFile()
    file = parquet.ParquetFile(stream)
    index = file.schema_arrow.names.index("first_seen")
    historical = []
    for group in range(file.num_row_groups):
        stat = file.metadata.row_group(group).column(index).statistics
        if stat and stat.has_min_max and stat.max < CUTOFF:
            historical.append(group)
    if not historical:
        raise RuntimeError("No row groups comply with the publisher's training-date cutoff")
    # Draw evenly spaced intact row groups with a deterministic within-group sample.
    groups = sorted({historical[i] for i in np.linspace(0, len(historical) - 1, min(7, len(historical)), dtype=int)})
    counts = [0, 0]
    print(f"{file.num_row_groups} row groups. Reading {len(groups)} historical groups.", flush=True)
    with pending.open("w", encoding="utf-8", newline="") as handle:
        output = csv.writer(handle)
        output.writerow(["url", "label"])
        for group in groups:
            group_counts = [0, 0]
            size = file.metadata.row_group(group).num_rows
            sample_probability = min(1.0, 65_000 / size)
            for batch in file.iter_batches(batch_size=16_384, row_groups=[group], columns=["url", "label"], use_threads=False):
                indexes = np.flatnonzero(rng.random(batch.num_rows) < sample_probability)
                for i in indexes:
                    label = TRAIN_CLASSES.get(batch.column(1)[int(i)].as_py())
                    if label is None or group_counts[label] >= 24_000:
                        continue
                    value = batch.column(0)[int(i)].as_py()
                    if isinstance(value, str) and len(value) <= 8192:
                        output.writerow([value, label])
                        group_counts[label] += 1
            counts = [left + right for left, right in zip(counts, group_counts)]
            print(f"Row group {group}: {group_counts[0]} benign, {group_counts[1]} phishing", flush=True)
    pending.replace(destination)
    metadata = {
        "source": "Deep Instinct, DeepURLBench", "publication": "https://arxiv.org/abs/2501.00356",
        "data": URL, "licence": "CC BY-NC 4.0", "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "rows": {"benign": counts[0], "phishing": counts[1]}, "author_training_cutoff": CUTOFF.isoformat(),
        "columns_read": ["url", "label"], "metadata_column_checked": "first_seen",
        "row_groups": groups, "bytes_transferred": stream.bytes_read,
        "sha256": sha256(destination.read_bytes()).hexdigest(),
    }
    (out / "deepurlbench_provenance.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {sum(counts)} labelled development URLs.", flush=True)


if __name__ == "__main__":
    main()
