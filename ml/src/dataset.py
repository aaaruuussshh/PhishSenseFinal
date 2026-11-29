"""Real CSV ingestion, conflict removal, and offline domain-disjoint splitting."""
import csv
import hashlib
import ipaddress
import importlib.resources
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import tldextract

from .url_normalizer import normalize_url

SEED = 42
_PSL = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None,
                           fallback_to_snapshot=True, include_psl_private_domains=True)
_LABELS = {"1": 1, "phishing": 1, "malicious": 1, "bad": 1,
           "0": 0, "benign": 0, "legitimate": 0, "safe": 0, "good": 0}


@dataclass(frozen=True)
class Record:
    url: str
    label: int
    domain: str
    timestamp: datetime | None = None


def normalize_label(value: str) -> int:
    try:
        return _LABELS[value.strip().lower()]
    except (KeyError, AttributeError) as exc:
        raise ValueError("Unsupported label") from exc


def registered_domain(url: str) -> str:
    host = urlsplit(normalize_url(url)).hostname
    try:
        return "ip:" + ipaddress.ip_address(host).compressed
    except ValueError:
        result = _PSL(host)
        # Unknown suffix and single-label hosts are grouped conservatively by the last two labels.
        return f"{result.domain}.{result.suffix}" if result.domain and result.suffix else ".".join(host.split(".")[-2:])


def _timestamp(value: str) -> datetime | None:
    if not value or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return None
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def load_dataset(paths: list[Path], dataset_format="internal") -> tuple[list[Record], dict]:
    if dataset_format not in ("internal", "phiusiil"):
        raise ValueError("Unsupported dataset format")
    if dataset_format == "internal" and any(path.name.lower() == "phiusiil_phishing_url_dataset.csv" for path in paths):
        raise ValueError("PhiUSIIL requires explicit --dataset-format phiusiil to invert source labels")
    census = {"dataset_available": False, "dataset_files": [str(path.resolve()) for path in paths],
              "raw_rows": 0, "valid_rows_before_dedup": 0, "invalid_urls": 0,
              "invalid_labels": 0, "invalid_timestamps": 0, "duplicates_removed": 0,
              "conflicting_urls_removed": 0, "conflicting_rows_removed": 0}
    census.update(dataset_format=dataset_format, source_label_counts={"0": 0, "1": 0},
                  label_mapping={"0": 1, "1": 0} if dataset_format == "phiusiil" else {"0": 0, "1": 1})
    if dataset_format == "phiusiil":
        census["label_mapping_source"] = "https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset"
        census["label_mapping_verified"] = True
        census["used_columns"] = ["URL", "label"]
        census["source_internal_phishing_count"] = 0
        census["source_internal_benign_count"] = 0
    records_by_url = defaultdict(list)
    digest = hashlib.sha256()
    for path in sorted(paths):
        if not path.is_file():
            raise ValueError(f"Dataset not found: {path}")
        with path.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            header = {name.strip().lower(): name for name in reader.fieldnames or []}
            if not {"url", "label"}.issubset(header):
                raise ValueError(f"{path.name}: required columns are url,label")
            for row in reader:
                census["raw_rows"] += 1
                try:
                    source_label = (row.get(header["label"], "") or "").strip()
                    if source_label in census["source_label_counts"]:
                        census["source_label_counts"][source_label] += 1
                    if dataset_format == "phiusiil":
                        if source_label not in ("0", "1"):
                            raise ValueError("PhiUSIIL label must be 0 or 1")
                        label = 1 - int(source_label)
                        census["source_internal_phishing_count" if label else "source_internal_benign_count"] += 1
                    else:
                        label = normalize_label(source_label)
                except ValueError:
                    census["invalid_labels"] += 1
                    continue
                try:
                    url = normalize_url(row.get(header["url"], ""))
                except ValueError:
                    census["invalid_urls"] += 1
                    continue
                raw_time = "" if dataset_format == "phiusiil" else row.get(header.get("timestamp", ""), "") or ""
                timestamp = _timestamp(raw_time)
                if raw_time and timestamp is None:
                    census["invalid_timestamps"] += 1
                census["valid_rows_before_dedup"] += 1
                records_by_url[url].append(Record(url, label, registered_domain(url), timestamp))
    records = []
    for url, entries in sorted(records_by_url.items()):
        if len({entry.label for entry in entries}) > 1:
            census["conflicting_urls_removed"] += 1
            census["conflicting_rows_removed"] += len(entries)
            continue
        census["duplicates_removed"] += len(entries) - 1
        # Keep latest known timestamp, so repeated observations cannot appear as an older example.
        latest = max((entry.timestamp for entry in entries if entry.timestamp is not None), default=None)
        records.append(Record(url, entries[0].label, entries[0].domain, latest))
    census.update(dataset_available=bool(records), deduplicated_rows=len(records),
                  phishing_count=sum(record.label for record in records),
                  benign_count=sum(record.label == 0 for record in records),
                  registered_domain_count=len({record.domain for record in records}),
                  dataset_sha256=digest.hexdigest() if paths else None)
    return records, census


def overlap_checks(splits: dict[str, list[Record]]) -> dict:
    groups = {name: {record.domain for record in values} for name, values in splits.items()}
    return {f"{a}_{b}_registered_domain_overlap": len(groups[a] & groups[b])
            for a, b in (("train", "validation"), ("train", "test"), ("validation", "test"))}


def _both_classes(rows: list[Record]) -> bool:
    return {record.label for record in rows} == {0, 1}


def grouped_partition(records: list[Record], fractions=(0.70, 0.15, 0.15), seed=SEED) -> list[list[Record]]:
    """Deterministic search over domain permutations; never splits a domain's rows."""
    grouped = defaultdict(list)
    for record in records:
        grouped[record.domain].append(record)
    keys = sorted(grouped)
    if len(keys) < len(fractions) or abs(sum(fractions) - 1) > 1e-9:
        raise ValueError("Insufficient domain groups for disjoint splits")
    counts = {key: len(grouped[key]) for key in keys}
    rng = random.Random(seed)
    best, best_score = None, float("inf")
    overall_positive = sum(row.label for row in records) / len(records)
    for _ in range(64):
        order = keys.copy()
        rng.shuffle(order)
        cumulative = [0]
        for key in order:
            cumulative.append(cumulative[-1] + counts[key])
        boundaries = [0]
        target = 0.0
        for part, fraction in enumerate(fractions[:-1]):
            target += fraction * len(records)
            lower = boundaries[-1] + 1
            upper = len(order) - (len(fractions) - part - 1)
            boundaries.append(min(range(lower, upper + 1), key=lambda i: abs(cumulative[i] - target)))
        boundaries.append(len(order))
        parts = [[row for key in order[a:b] for row in grouped[key]]
                 for a, b in zip(boundaries, boundaries[1:])]
        if not all(_both_classes(part) for part in parts):
            continue
        score = sum(abs(len(part) / len(records) - fraction) +
                    0.2 * abs(sum(row.label for row in part) / len(part) - overall_positive)
                    for part, fraction in zip(parts, fractions))
        if score < best_score:
            best, best_score = parts, score
    if best is None:
        raise ValueError("Cannot obtain domain-disjoint splits containing both classes; supply more independent domains")
    return [sorted(part, key=lambda row: row.url) for part in best]


def split_dataset(records: list[Record]) -> tuple[dict[str, list[Record]], dict]:
    method, reason, purged = "deterministic_group_disjoint", "Timestamps absent or incomplete", 0
    parts = None
    if records and all(record.timestamp is not None for record in records):
        ordered = sorted(records, key=lambda row: row.timestamp)
        cutoff1 = ordered[min(len(ordered) - 1, int(len(ordered) * .70))].timestamp
        cutoff2 = ordered[min(len(ordered) - 1, int(len(ordered) * .85))].timestamp
        grouped = defaultdict(list)
        for record in records:
            grouped[record.domain].append(record)
        candidate = [[], [], []]
        for entries in grouped.values():
            start, end = min(row.timestamp for row in entries), max(row.timestamp for row in entries)
            if end <= cutoff1:
                candidate[0].extend(entries)
            elif start > cutoff1 and end <= cutoff2:
                candidate[1].extend(entries)
            elif start > cutoff2:
                candidate[2].extend(entries)
        retained = sum(map(len, candidate))
        if all(_both_classes(part) for part in candidate) and retained >= len(records) * .80:
            parts, purged = candidate, len(records) - retained
            method, reason = "chronological_domain_disjoint_purged", "Domains spanning temporal boundaries excluded"
        else:
            reason = "Chronological purging left <80% of rows or a split without both classes; group-disjoint fallback"
    if parts is None:
        parts = grouped_partition(records)
    splits = dict(zip(("train", "validation", "test"), parts))
    overlaps = overlap_checks(splits)
    if any(overlaps.values()):
        raise ValueError("Registered-domain leakage detected")
    census = {"seed": SEED, "split_method": method, "split_reason": reason,
              "domain_grouping": {"tldextract_version": tldextract.__version__, "private_suffixes_included": True,
                                  "network_enabled": False,
                                  "psl_snapshot_sha256": hashlib.sha256(importlib.resources.files("tldextract").joinpath(".tld_set_snapshot").read_bytes()).hexdigest()},
              "chronological_rows_purged": purged, "overlap_checks": overlaps,
              "splits": {name: {"count": len(rows), "domains": len({row.domain for row in rows}),
                                "label_counts": dict(Counter(str(row.label) for row in rows))}
                         for name, rows in splits.items()}}
    return splits, census


def write_processed(splits: dict[str, list[Record]], directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    for name, rows in splits.items():
        with (directory / f"{name}.csv").open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["url", "label", "registered_domain", "timestamp"])
            writer.writerows((row.url, row.label, row.domain, row.timestamp.isoformat() if row.timestamp else "") for row in rows)
