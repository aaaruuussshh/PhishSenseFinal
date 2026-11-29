"""Small synthetic fixtures validate cleaning/splits only; no estimator is trained."""
import csv
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from ml.src.dataset import (Record, grouped_partition, load_dataset, normalize_label,
                            overlap_checks, registered_domain, split_dataset)


class DatasetTests(unittest.TestCase):
    def test_phiusiil_explicit_label_inversion_and_ignored_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "PhiUSIIL_Phishing_URL_Dataset.csv"
            path.write_text("URL,label,URLLength,timestamp\nhttps://phishing.test,0,999,bad\nhttps://legitimate.test,1,999,bad\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dataset([path])
            rows, census = load_dataset([path], dataset_format="phiusiil")
            self.assertEqual({row.url: row.label for row in rows},
                             {"https://phishing.test": 1, "https://legitimate.test": 0})
            self.assertEqual(census["source_label_counts"], {"0": 1, "1": 1})
            self.assertEqual(census["label_mapping"], {"0": 1, "1": 0})
            self.assertEqual(census["phishing_count"], 1)
            self.assertEqual(census["benign_count"], 1)
            self.assertEqual(census["invalid_timestamps"], 0)
            self.assertTrue(all(row.timestamp is None for row in rows))

    def test_labels(self):
        for label in ("phishing", "malicious", "bad", "1", " PHISHING "):
            self.assertEqual(normalize_label(label), 1)
        for label in ("benign", "legitimate", "safe", "good", "0"):
            self.assertEqual(normalize_label(label), 0)
        for label in ("unknown", "2", "1.0", None):
            with self.assertRaises(ValueError):
                normalize_label(label)

    def test_dedup_conflicts_invalid_and_timestamps(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.csv"
            with path.open("w", newline="", encoding="utf-8") as output:
                writer = csv.writer(output)
                writer.writerow(["url", "label", "timestamp"])
                writer.writerows([
                    ["HTTPS://EXAMPLE.COM/a#f", "safe", "2024-01-01T00:00:00Z"],
                    ["https://example.com/a", "0", "2024-01-02T00:00:00Z"],
                    ["https://conflict.test", "1", ""], ["https://CONFLICT.TEST#f", "benign", ""],
                    ["https://safe.test", "good", "bad timestamp"], ["ftp://bad.test", "0", ""],
                    ["https://unknown.test", "unknown", ""],
                ])
            rows, census = load_dataset([path])
            self.assertEqual(census["raw_rows"], 7)
            self.assertEqual(census["valid_rows_before_dedup"], 5)
            self.assertEqual(census["deduplicated_rows"], 2)
            self.assertEqual(census["duplicates_removed"], 1)
            self.assertEqual(census["conflicting_urls_removed"], 1)
            self.assertEqual(census["conflicting_rows_removed"], 2)
            self.assertEqual(census["invalid_urls"], 1)
            self.assertEqual(census["invalid_labels"], 1)
            self.assertEqual(census["invalid_timestamps"], 1)
            self.assertEqual(rows[0].timestamp.day, 2)

    def test_conflicts_across_files(self):
        with tempfile.TemporaryDirectory() as folder:
            files = []
            for index, label in enumerate((0, 1)):
                path = Path(folder) / f"{index}.csv"
                path.write_text(f"url,label\nhttps://example.com,{label}\n", encoding="utf-8")
                files.append(path)
            rows, census = load_dataset(files)
            self.assertFalse(rows)
            self.assertEqual(census["conflicting_rows_removed"], 2)

    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("address,class\na,b\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_dataset([path])

    def test_psl_grouping_offline(self):
        with patch("requests.sessions.Session.request", side_effect=AssertionError("No HTTP")), \
             patch("socket.getaddrinfo", side_effect=AssertionError("No DNS")):
            self.assertEqual(registered_domain("https://login.example.co.uk/a"), "example.co.uk")
            self.assertEqual(registered_domain("https://secure.example.co.uk"), "example.co.uk")
            self.assertEqual(registered_domain("https://a.tenant.github.io"), "tenant.github.io")
            self.assertNotEqual(registered_domain("https://a.github.io"), registered_domain("https://b.github.io"))
            self.assertEqual(registered_domain("https://192.168.1.1"), "ip:192.168.1.1")
            self.assertEqual(registered_domain("https://a.b.unknownsuffix"), "b.unknownsuffix")

    @staticmethod
    def records():
        return [Record(f"https://domain{i}.test/{label}", label, f"domain{i}.test")
                for i in range(100) for label in (0, 1)]

    def test_domain_disjoint_deterministic(self):
        records = self.records()
        splits, census = split_dataset(records)
        other, _ = split_dataset(list(reversed(records)))
        self.assertEqual(splits, other)
        self.assertEqual(census["overlap_checks"], overlap_checks(splits))
        self.assertTrue(all(value == 0 for value in census["overlap_checks"].values()))
        self.assertEqual([len(splits[name]) for name in ("train", "validation", "test")], [140, 30, 30])
        self.assertEqual(sum(map(len, splits.values())), len(records))

    def test_validation_roles_disjoint(self):
        first, second = grouped_partition(self.records(), (.5, .5))
        self.assertFalse({row.domain for row in first} & {row.domain for row in second})

    def test_insufficient_domains_refused(self):
        with self.assertRaises(ValueError):
            split_dataset([Record("https://example.com/a", 0, "example.com"), Record("https://example.com/b", 1, "example.com")])

    def test_chronological_purge(self):
        start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        rows = [Record(f"https://domain{i}.test", i % 2, f"domain{i}.test", start + timedelta(days=i)) for i in range(100)]
        rows.extend([Record("https://spanning.test/old", 1, "spanning.test", start),
                     Record("https://spanning.test/new", 1, "spanning.test", start + timedelta(days=99))])
        splits, census = split_dataset(rows)
        self.assertEqual(census["split_method"], "chronological_domain_disjoint_purged")
        self.assertEqual(census["chronological_rows_purged"], 2)
        self.assertLess(max(row.timestamp for row in splits["train"]), min(row.timestamp for row in splits["validation"]))
        self.assertLess(max(row.timestamp for row in splits["validation"]), min(row.timestamp for row in splits["test"]))
        self.assertTrue(all(value == 0 for value in census["overlap_checks"].values()))

    def test_chronological_fallback_logged(self):
        now = datetime(2024, 1, 1, tzinfo=timezone.utc)
        rows = [Record(row.url, row.label, row.domain, now) for row in self.records()]
        _, census = split_dataset(rows)
        self.assertEqual(census["split_method"], "deterministic_group_disjoint")
        self.assertIn("fallback", census["split_reason"])
