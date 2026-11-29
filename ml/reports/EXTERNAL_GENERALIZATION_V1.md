# External generalization V1

## Scope and decision

**HOLD_BEFORE_ANDROID_DEPLOYMENT**. Frozen Logistic Regression, url-v1, 38 features, MEDIUM 0.048 and HIGH 0.95.
External inputs are evaluation-only and were not added to training. No fitting, recalibration, threshold tuning or feature change occurred.
ONNX supplied all external routing/performance scores. Python/scikit was used only for deterministic parity samples.
No phishing or Tranco member URL was fetched, opened or resolved. Network/DNS calls are disabled during evaluation.
TEST was not scored or used for optimization. The registered_domain column from each original split, including TEST, was read solely for the explicitly requested overlap exclusions; TEST URL/label fields were never accessed.
Model weights, schema, metadata, feature implementation, Android and backend are unchanged.

## Source provenance

[Official PhishTank feed documentation](https://phishtank.net/developer_info.php). Only verified=yes and online=yes rows were eligible.
[Official latest standard Tranco list](https://tranco-list.eu/). Tranco is POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth; its rates are not definitive false-positive rates.
Download timestamps, feed Last-Modified, Tranco list ID/configuration, file SHA256 and original-domain census follow.

```json
{
  "sources": {
    "phishtank": {
      "attempted_at_utc": "2026-10-03T11:35:57.812565+00:00",
      "requested_url": "https://data.phishtank.com/data/online-valid.csv.gz",
      "status_code": 200,
      "final_url": "https://cdn.phishtank.com/datadumps/verified_online.csv.gz",
      "headers": {
        "Content-Type": "application/gzip",
        "Last-Modified": "Sat, 03 Oct 2026 11:22:01 GMT",
        "ETag": "\"35c54e23360994fb1cdeab792e010044\"",
        "Date": "Sat, 03 Oct 2026 11:36:02 GMT"
      },
      "file": "online-valid.csv.gz",
      "sha256": "6f147d8fa5c45849442b11c6a459861c0d23e3bc85173b49d21b63851a33ed59",
      "bytes": 2601709,
      "downloaded_at_utc": "2026-10-03T11:35:59.891360+00:00"
    },
    "tranco": {
      "attempted_at_utc": "2026-10-03T11:35:59.892402+00:00",
      "requested_url": "https://tranco-list.eu/top-1m.csv.zip",
      "status_code": 200,
      "final_url": "https://tranco-list.eu/download/daily/top-1m.csv.zip",
      "headers": {
        "Content-Type": "application/zip",
        "Last-Modified": "Fri, 02 Oct 2026 22:24:28 GMT",
        "ETag": "\"18dad6b36500f0e0-93d95b\"",
        "Date": "Sat, 03 Oct 2026 11:36:05 GMT"
      },
      "file": "top-1m.csv.zip",
      "sha256": "ce1b6ebf87676d9fa65bcc3fa45eaa47d83dcdf877834fb2fc88d258eeab4733",
      "bytes": 9689435,
      "downloaded_at_utc": "2026-10-03T11:36:02.835717+00:00",
      "list_id_http_status": 200,
      "latest_list_id_at_download": "94GG2",
      "list_metadata_url": "https://tranco-list.eu/api/lists/id/94GG2",
      "list_metadata_http_status": 200,
      "list_metadata": {
        "list_id": "94GG2",
        "available": true,
        "failed": false,
        "download": "https://tranco-list.eu/download/94GG2/1000000",
        "created_on": "2026-10-02T22:00:01.622247",
        "configuration": {
          "isDailyList": true,
          "filterTLD": "false",
          "combinationMethod": "dowdall",
          "providers": [
            "crux",
            "farsight",
            "majestic",
            "radar",
            "umbrella"
          ],
          "startDate": "2026-09-03",
          "filterPLD": "on",
          "listPrefix": "1000000",
          "endDate": "2026-10-02"
        }
      }
    }
  },
  "original_domains": {
    "unique_domains": 196046,
    "split_domain_counts": {
      "train": 137775,
      "validation": 29064,
      "test": 29207
    },
    "purpose": "overlap exclusion only; no original TEST scoring, labels or optimization",
    "domain_set_sha256": "3dc8295136273ecb52a83d6929cdac2352b8d6411a2b3235e9260bdf99252276"
  }
}
```

## PhishTank cleaning and temporal census

```json
{
  "raw_rows": 75055,
  "verified_online_rows": 75055,
  "status_rejected": 0,
  "invalid_urls": 40,
  "valid_rows": 75015,
  "duplicates_removed": 76,
  "status": "AVAILABLE",
  "source_file": "data\\external\\phishtank\\online-valid.csv.gz",
  "dataset_sha256": "6f147d8fa5c45849442b11c6a459861c0d23e3bc85173b49d21b63851a33ed59",
  "unique_valid_rows": 74939,
  "original_domain_overlap_removed": 33627,
  "original_overlap_unique_domains": 2003,
  "final_rows": 41312,
  "unique_domains": 24480,
  "sample_sufficient": true,
  "independent_domain_count_at_least_1000": true,
  "duplicate_time_policy": "first feed occurrence retained; timestamps never used in selection or scoring",
  "submission_time": {
    "scope": "retained unique external phishing URLs",
    "valid_timestamps": 41312,
    "missing_or_invalid_timestamps": 0,
    "min_utc": "2011-02-18T10:50:32+00:00",
    "max_utc": "2026-10-03T09:38:00+00:00",
    "year_month_counts": {
      "2011-02": 1,
      "2012-06": 1,
      "2016-06": 1,
      "2017-07": 2,
      "2018-01": 1,
      "2018-10": 2,
      "2019-07": 1,
      "2019-09": 1,
      "2020-04": 2,
      "2020-06": 2,
      "2020-08": 1,
      "2020-09": 2,
      "2020-11": 1,
      "2021-01": 1,
      "2021-03": 1,
      "2021-05": 1,
      "2021-08": 4,
      "2021-09": 3,
      "2021-11": 1,
      "2021-12": 1,
      "2022-01": 8,
      "2022-02": 2,
      "2022-03": 7,
      "2022-04": 6,
      "2022-05": 9,
      "2022-06": 21,
      "2022-07": 13,
      "2022-08": 17,
      "2022-09": 6,
      "2022-10": 13,
      "2022-11": 25,
      "2022-12": 28,
      "2023-01": 34,
      "2023-02": 26,
      "2023-03": 46,
      "2023-04": 34,
      "2023-05": 203,
      "2023-06": 250,
      "2023-07": 297,
      "2023-08": 328,
      "2023-09": 204,
      "2023-10": 263,
      "2023-11": 308,
      "2023-12": 308,
      "2024-01": 211,
      "2024-02": 295,
      "2024-03": 335,
      "2024-04": 350,
      "2024-05": 230,
      "2024-06": 597,
      "2024-07": 622,
      "2024-08": 1302,
      "2024-09": 762,
      "2024-10": 469,
      "2024-11": 448,
      "2024-12": 210,
      "2025-01": 237,
      "2025-02": 104,
      "2025-03": 99,
      "2025-04": 125,
      "2025-05": 252,
      "2025-06": 179,
      "2025-07": 513,
      "2025-08": 1088,
      "2025-09": 460,
      "2025-10": 458,
      "2025-11": 443,
      "2025-12": 210,
      "2026-01": 832,
      "2026-02": 1264,
      "2026-03": 866,
      "2026-04": 2235,
      "2026-05": 4562,
      "2026-06": 5113,
      "2026-07": 5975,
      "2026-08": 4499,
      "2026-09": 3253,
      "2026-10": 228
    },
    "after_phiusiil_donation_date_2024_03_03": 38304,
    "after_phiusiil_collection_period": "UNKNOWN: per-URL collection dates and exact collection cutoff unavailable; donation is not collection cutoff"
  },
  "verification_time": {
    "scope": "retained unique external phishing URLs",
    "valid_timestamps": 41312,
    "missing_or_invalid_timestamps": 0,
    "min_utc": "2011-02-19T00:05:43+00:00",
    "max_utc": "2026-10-03T09:41:18+00:00",
    "year_month_counts": {
      "2011-02": 1,
      "2012-06": 1,
      "2017-09": 1,
      "2018-01": 1,
      "2018-07": 1,
      "2018-10": 2,
      "2019-07": 1,
      "2019-11": 1,
      "2020-04": 2,
      "2020-06": 1,
      "2020-08": 1,
      "2020-09": 1,
      "2020-11": 1,
      "2020-12": 1,
      "2021-01": 1,
      "2021-03": 1,
      "2021-07": 1,
      "2021-08": 4,
      "2021-09": 3,
      "2021-11": 1,
      "2021-12": 1,
      "2022-01": 3,
      "2022-02": 7,
      "2022-03": 6,
      "2022-04": 6,
      "2022-05": 5,
      "2022-06": 13,
      "2022-07": 6,
      "2022-08": 9,
      "2022-09": 6,
      "2022-10": 8,
      "2022-11": 17,
      "2022-12": 23,
      "2023-01": 31,
      "2023-02": 29,
      "2023-03": 39,
      "2023-04": 33,
      "2023-05": 196,
      "2023-06": 260,
      "2023-07": 290,
      "2023-08": 327,
      "2023-09": 205,
      "2023-10": 260,
      "2023-11": 308,
      "2023-12": 308,
      "2024-01": 216,
      "2024-02": 292,
      "2024-03": 337,
      "2024-04": 345,
      "2024-05": 238,
      "2024-06": 600,
      "2024-07": 632,
      "2024-08": 1305,
      "2024-09": 762,
      "2024-10": 468,
      "2024-11": 451,
      "2024-12": 210,
      "2025-01": 239,
      "2025-02": 102,
      "2025-03": 98,
      "2025-04": 123,
      "2025-05": 257,
      "2025-06": 169,
      "2025-07": 520,
      "2025-08": 1087,
      "2025-09": 448,
      "2025-10": 466,
      "2025-11": 435,
      "2025-12": 220,
      "2026-01": 840,
      "2026-02": 1273,
      "2026-03": 861,
      "2026-04": 2180,
      "2026-05": 4609,
      "2026-06": 5101,
      "2026-07": 5960,
      "2026-08": 4503,
      "2026-09": 3310,
      "2026-10": 232
    },
    "after_phiusiil_donation_date_2024_03_03": 38364,
    "after_phiusiil_collection_period": "UNKNOWN: per-URL collection dates and exact collection cutoff unavailable; donation is not collection cutoff"
  }
}
```
Exact PhiUSIIL collection-period dates cannot be established from local metadata. Counts after its 2024-03-03 donation are descriptive, not proof of post-collection URL novelty.
Duplicates retain the first feed occurrence. Feed timestamps represent submissions/verifications, not attack onset.

## PhishTank frozen inference and acceptance gate

Gate: **STRONG_EXTERNAL_PHISHING_RESULT**.

```json
{
  "status": "EVALUATED",
  "count": 41312,
  "routing": {
    "LOW": 90,
    "MEDIUM": 975,
    "HIGH": 40247
  },
  "score_percentiles": {
    "min": 0.0,
    "p01": 0.22291686564683916,
    "p05": 0.999998927116394,
    "p10": 0.9999998807907104,
    "p25": 1.0,
    "p50": 1.0,
    "p75": 1.0,
    "p90": 1.0,
    "p95": 1.0,
    "p99": 1.0,
    "max": 1.0
  },
  "raw_score_range_diagnostics": {
    "below_zero_count": 0,
    "above_one_count": 0,
    "minimum_raw_score": 0.0,
    "maximum_raw_score": 1.0,
    "maximum_range_overshoot": 0.0,
    "raw_scores_preserved_without_clipping": true
  },
  "escalation_rate": 0.9978214562354764,
  "high_rate": 0.9742205654531371,
  "parity": {
    "sample_count": 50,
    "unique_domains": 50,
    "minimum_sample_met": true,
    "selection": "ascending SHA256 of canonical URL, one URL per registered domain, first 50",
    "sample_urls_sha256": "7cb63893ff421ab643b7263fb47aac6b4b14487c219860ff19feff29de6ec9ee",
    "maximum_absolute_probability_delta": 9.205121520583504e-08,
    "routing_disagreements": 0,
    "probability_tolerance": 1e-05
  },
  "external_phishing_escalation_recall": 0.9978214562354764,
  "high_only_recall": 0.9742205654531371,
  "phishing_routed_low": 90
}
```

## Tranco cleaning

Only ranks 1 through 100,000 from the standard list were considered; excluded rows were not replenished from lower ranks.
Strings were constructed deterministically as https://<listed-domain>/, canonicalized, deduplicated, then excluded against original and retained PhishTank registered domains.

```json
{
  "raw_rows": 100000,
  "valid_rows": 99998,
  "invalid_rows": 2,
  "duplicates_removed": 0,
  "additional_registered_domain_duplicates_removed": 3,
  "status": "AVAILABLE",
  "source_file": "data\\external\\tranco\\top-1m.csv.zip",
  "dataset_sha256": "ce1b6ebf87676d9fa65bcc3fa45eaa47d83dcdf877834fb2fc88d258eeab4733",
  "uncompressed_csv_sha256": "c5a05417a5a7a816e55b4527e29fa95bce35e31b79664aacaa1c5a632d44167b",
  "original_domain_overlap_removed": 11534,
  "original_overlap_unique_domains": 11534,
  "phishtank_domain_overlap_removed": 308,
  "final_rows": 88153,
  "unique_domains": 88153,
  "rank_limit": 100000,
  "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY; not verified benign ground truth"
}
```

## Tranco proxy stress results

MEDIUM+HIGH is POPULAR_DOMAIN_ESCALATION_RATE. HIGH is POPULAR_DOMAIN_HIGH_ALERT_RATE. Neither is definitive benign accuracy/FPR.

```json
{
  "status": "EVALUATED",
  "count": 88153,
  "routing": {
    "LOW": 1,
    "MEDIUM": 0,
    "HIGH": 88152
  },
  "score_percentiles": {
    "min": 0.0,
    "p01": 0.9999992847442627,
    "p05": 0.9999997019767761,
    "p10": 0.9999998211860657,
    "p25": 0.9999999403953552,
    "p50": 1.0,
    "p75": 1.0,
    "p90": 1.0,
    "p95": 1.0,
    "p99": 1.0,
    "max": 1.0000001192092896
  },
  "raw_score_range_diagnostics": {
    "below_zero_count": 0,
    "above_one_count": 2,
    "minimum_raw_score": 0.0,
    "maximum_raw_score": 1.0000001192092896,
    "maximum_range_overshoot": 1.1920928955078125e-07,
    "raw_scores_preserved_without_clipping": true
  },
  "escalation_rate": 0.9999886560865767,
  "high_rate": 0.9999886560865767,
  "parity": {
    "sample_count": 50,
    "unique_domains": 50,
    "minimum_sample_met": true,
    "selection": "ascending SHA256 of canonical URL, one URL per registered domain, first 50",
    "sample_urls_sha256": "e904a28389c2d18b0d3389a03d20188bf312fdbe462c8aa86e5fa5e24195d3e6",
    "maximum_absolute_probability_delta": 8.931654194022087e-08,
    "routing_disagreements": 0,
    "probability_tolerance": 1e-05
  },
  "popular_domain_escalation_rate": 0.9999886560865767,
  "popular_domain_high_alert_rate": 0.9999886560865767,
  "diagnostic_concern": "SERIOUS_CONCERN"
}
```

## Score distribution shifts

External distributions use frozen ONNX scores; baseline validation distributions are reused from the existing threshold audit (Python raw scores), without rescoring validation or TEST.

| Percentile | PhiUSIIL validation phishing | PhishTank phishing | PhiUSIIL validation benign | Tranco popular proxy |
| --- | --- | --- | --- | --- |
| min | 0.001132597872845857 | 0.0 | 0.0003294718272476348 | 0.0 |
| p01 | 0.508282261734171 | 0.22291686564683916 | 0.0011518408661432107 | 0.9999992847442627 |
| p05 | 0.9999907151179502 | 0.999998927116394 | 0.0020172769266965014 | 0.9999997019767761 |
| p10 | 0.9999929708088279 | 0.9999998807907104 | 0.002682016247483985 | 0.9999998211860657 |
| p25 | 0.9999969396392037 | 1.0 | 0.0035860943187886983 | 0.9999999403953552 |
| p50 | 0.99999999636874 | 1.0 | 0.004693574925294307 | 1.0 |
| p75 | 1.0 | 1.0 | 0.006311674144564679 | 1.0 |
| p90 | 1.0 | 1.0 | 0.009660861393441595 | 1.0 |
| p95 | 1.0 | 1.0 | 0.016040672138054216 | 1.0 |
| p99 | 1.0 | 1.0 | 0.0725450768378255 | 1.0 |
| max | 1.0 | 1.0 | 0.9106333306312488 | 1.0000001192092896 |

PhishTank phishing median score is 1.0 versus PhiUSIIL validation phishing 0.99999999636874.
PhishTank LOW fraction is 0.217854%; PhiUSIIL validation at the same frozen thresholds routed 68/15,229 phishing URLs LOW (0.4465%).
Tranco proxy median is 1.0 versus PhiUSIIL validation benign 0.004693574925294307.
All Tranco inputs deliberately have HTTPS/root paths, resembling the known PhiUSIIL benign construction. Low proxy alert rates cannot establish generalization to legitimate deep links or arbitrary traffic.

## Diagnostic feature patterns: PhishTank LOW versus escalated

Aggregate URL-string features only; no webpage inspection. Binary feature means are observed fractions.

```json
{
  "LOW": {
    "count": 90,
    "features": {
      "url_length": {
        "mean": 28.03333282470703,
        "median": 25.0,
        "p25": 22.0,
        "p75": 30.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 18.955554962158203,
        "median": 17.0,
        "p25": 14.0,
        "p75": 22.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 1.0,
        "median": 1.0,
        "p25": 1.0,
        "p75": 1.0,
        "nonzero_fraction": 0.9333333333333333
      },
      "suspicious_token_count": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "url_entropy": {
        "mean": 3.7960495948791504,
        "median": 3.882045030593872,
        "p25": 3.6737799644470215,
        "p75": 4.0174689292907715,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "has_punycode": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "uses_http_not_https": {
        "mean": 0.011111111380159855,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.011111111111111112
      }
    }
  },
  "ESCALATED": {
    "count": 41222,
    "features": {
      "url_length": {
        "mean": 50.360511779785156,
        "median": 40.0,
        "p25": 30.0,
        "p75": 50.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 25.376060485839844,
        "median": 24.0,
        "p25": 16.0,
        "p75": 33.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 0.8370044827461243,
        "median": 1.0,
        "p25": 1.0,
        "p75": 1.0,
        "nonzero_fraction": 0.7772791227985056
      },
      "suspicious_token_count": {
        "mean": 0.056159332394599915,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.05074959972830042
      },
      "url_entropy": {
        "mean": 4.251408100128174,
        "median": 4.182005882263184,
        "p25": 3.9763522148132324,
        "p75": 4.469004154205322,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0006792489439249039,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0006792489447382465
      },
      "has_punycode": {
        "mean": 0.0006549900281243026,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0006549900538547378
      },
      "uses_http_not_https": {
        "mean": 0.14322449266910553,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.143224491776236
      }
    }
  },
  "MEDIUM": {
    "count": 975,
    "features": {
      "url_length": {
        "mean": 27.299488067626953,
        "median": 25.0,
        "p25": 22.0,
        "p75": 32.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 19.295385360717773,
        "median": 17.0,
        "p25": 14.0,
        "p75": 24.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 0.5671795010566711,
        "median": 1.0,
        "p25": 0.0,
        "p75": 1.0,
        "nonzero_fraction": 0.5558974358974359
      },
      "suspicious_token_count": {
        "mean": 0.037948716431856155,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.03794871794871795
      },
      "url_entropy": {
        "mean": 3.866608142852783,
        "median": 3.8848588466644287,
        "p25": 3.6897037029266357,
        "p75": 4.015319347381592,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "has_punycode": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "uses_http_not_https": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      }
    }
  },
  "HIGH": {
    "count": 40247,
    "features": {
      "url_length": {
        "mean": 50.91917419433594,
        "median": 40.0,
        "p25": 30.0,
        "p75": 51.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 25.52336883544922,
        "median": 24.0,
        "p25": 16.0,
        "p75": 33.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 0.843541145324707,
        "median": 1.0,
        "p25": 1.0,
        "p75": 1.0,
        "nonzero_fraction": 0.7826421845106467
      },
      "suspicious_token_count": {
        "mean": 0.05660049244761467,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.05105970631351405
      },
      "url_entropy": {
        "mean": 4.260729789733887,
        "median": 4.1898980140686035,
        "p25": 3.988415002822876,
        "p75": 4.477973461151123,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0006957040168344975,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0006957040276293885
      },
      "has_punycode": {
        "mean": 0.0006708574364893138,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0006708574552140533
      },
      "uses_http_not_https": {
        "mean": 0.14669416844844818,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.14669416354013964
      }
    }
  }
}
```

## Diagnostic feature patterns: Tranco LOW versus flagged proxy

Aggregate URL-string features only; no webpage inspection. Binary feature means are observed fractions.

```json
{
  "LOW": {
    "count": 1,
    "features": {
      "url_length": {
        "mean": 75.0,
        "median": 75.0,
        "p25": 75.0,
        "p75": 75.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 66.0,
        "median": 66.0,
        "p25": 66.0,
        "p75": 66.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "suspicious_token_count": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "url_entropy": {
        "mean": 1.484407663345337,
        "median": 1.484407663345337,
        "p25": 1.484407663345337,
        "p75": 1.484407663345337,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "has_punycode": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "uses_http_not_https": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      }
    }
  },
  "ESCALATED": {
    "count": 88152,
    "features": {
      "url_length": {
        "mean": 21.59334945678711,
        "median": 21.0,
        "p25": 19.0,
        "p75": 24.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 12.593350410461426,
        "median": 12.0,
        "p25": 10.0,
        "p75": 15.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 0.09487022459506989,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.09349759506307287
      },
      "suspicious_token_count": {
        "mean": 0.001157092279754579,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0011457482530175152
      },
      "url_entropy": {
        "mean": 3.671612024307251,
        "median": 3.683542251586914,
        "p25": 3.536886692047119,
        "p75": 3.82393479347229,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "has_punycode": {
        "mean": 0.0014747254317626357,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0014747254741809602
      },
      "uses_http_not_https": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      }
    }
  },
  "MEDIUM": {
    "count": 0,
    "features": null
  },
  "HIGH": {
    "count": 88152,
    "features": {
      "url_length": {
        "mean": 21.59334945678711,
        "median": 21.0,
        "p25": 19.0,
        "p75": 24.0,
        "nonzero_fraction": 1.0
      },
      "hostname_length": {
        "mean": 12.593350410461426,
        "median": 12.0,
        "p25": 10.0,
        "p75": 15.0,
        "nonzero_fraction": 1.0
      },
      "subdomain_depth": {
        "mean": 0.09487022459506989,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.09349759506307287
      },
      "suspicious_token_count": {
        "mean": 0.001157092279754579,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0011457482530175152
      },
      "url_entropy": {
        "mean": 3.671612024307251,
        "median": 3.683542251586914,
        "p25": 3.536886692047119,
        "p75": 3.82393479347229,
        "nonzero_fraction": 1.0
      },
      "has_ip_hostname": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      },
      "has_punycode": {
        "mean": 0.0014747254317626357,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0014747254741809602
      },
      "uses_http_not_https": {
        "mean": 0.0,
        "median": 0.0,
        "p25": 0.0,
        "p75": 0.0,
        "nonzero_fraction": 0.0
      }
    }
  }
}
```

## Numerical parity

At least 50 distinct registered domains per source are selected deterministically by URL SHA256 order, independent of labels/scores. Sample identities are hashed for reproducibility.
Maximum external delta: 9.205121520583504e-08; routing disagreements: 0; sample/tolerance gate passed: True.
No threshold was altered to obtain this result.

## Known limitations

This is one contemporaneous verified-online PhishTank snapshot and a synthetic popular-domain root-URL proxy. Surviving online attacks and reporting/verification practices introduce selection bias.
No exact registered domain is shared with the original experiment or between the two cleaned external sources. Domain disjointness does not prove campaign, infrastructure, collection-method or source independence.
Multiple phishing URLs can share a domain; rows are not statistically independent. Unique domain counts are provided. No IID statistical population guarantee is claimed.
Tranco membership does not prove benignness; excluding overlap with a phishing snapshot does not verify benignness either.
Tranco high-rate flags are operational diagnostics: >5% concern, >10% serious concern, not statistical acceptance guarantees.
No combined precision, PR-AUC or definitive FPR is reported for two differently sampled sources with proxy negatives.
Measured parity concerns only the reported deterministic samples, not every possible future URL or Android runtime.
Any tiny finite ONNX output overshoot outside [0,1] is recorded in raw_score_range_diagnostics. Raw scores are preserved without clipping for routing, percentiles and parity; overshoots above 1e-5 stop evaluation. These are numerical output-contract limitations, not probabilities below zero in a statistical sense.
These sources alone do not demonstrate production-grade generalization. No Android deployment is performed.

## Preservation hashes

```json
{
  "before": {
    "artifacts\\phishsense_url_v1.onnx": "c890ec2b5b325034c9d02b26e5fdf0e8e95887a886145d0172a20aa7f4554d6e",
    "artifacts\\feature_schema.json": "2173a592a8eae96e47e4f1ba8bfbbbb0a1735276c1b53fd433c81dcdb614796c",
    "artifacts\\model_metadata.json": "7ba89f4fd843e5f711e6b3a9f22fca42d1029ab6ce4dded30d1b838dd51b9899",
    "artifacts\\phishsense_url_v1.joblib": "4b3cc14184962937c87ec9da3c1e13baccc2a4b40f4c378cb4205588cf8382d6",
    "src\\features.py": "af929cb22f090d2046eeede35b832abc59cf4c21707fcfa134532bdc05b51871",
    "src\\url_normalizer.py": "4f2398c10279363bef97f686a282cfedf1eac41618398b57ba46cc92bf4243ae"
  },
  "after": {
    "artifacts\\phishsense_url_v1.onnx": "c890ec2b5b325034c9d02b26e5fdf0e8e95887a886145d0172a20aa7f4554d6e",
    "artifacts\\feature_schema.json": "2173a592a8eae96e47e4f1ba8bfbbbb0a1735276c1b53fd433c81dcdb614796c",
    "artifacts\\model_metadata.json": "7ba89f4fd843e5f711e6b3a9f22fca42d1029ab6ce4dded30d1b838dd51b9899",
    "artifacts\\phishsense_url_v1.joblib": "4b3cc14184962937c87ec9da3c1e13baccc2a4b40f4c378cb4205588cf8382d6",
    "src\\features.py": "af929cb22f090d2046eeede35b832abc59cf4c21707fcfa134532bdc05b51871",
    "src\\url_normalizer.py": "4f2398c10279363bef97f686a282cfedf1eac41618398b57ba46cc92bf4243ae"
  },
  "unchanged": true
}
```

## Interpretation of operational failure

PhishTank escalation recall is 99.7821% (90 phishing URLs routed LOW), a strong
result under the requested positive-source gate. This does not establish useful
selectivity: Tranco proxy escalation and HIGH-alert rates are both 99.9989%
(88,152 of 88,153 proxy domains), exceeding the serious-concern gate by a wide margin.
The combined verdict is HOLD_BEFORE_ANDROID_DEPLOYMENT.

The PhiUSIIL validation benign median score is 0.0046935749; the external popular
proxy median is 1.0. Tranco is not verified benign ground truth, so this is an
operational alarm-rate failure, not a claim of a definitive 99.9989% false-positive
rate. It also makes the favorable PhishTank recall insufficient as deployment evidence.

PhishTank LOW URLs are shorter (median 25 versus 40 code points for escalated URLs),
have shorter hostnames (17 versus 24), lower URL entropy (median 3.8820 versus 4.1820),
and zero suspicious tokens/IP/punycode in this sample. Only 1/90 LOW URLs uses HTTP,
versus about 14.32% of escalated URLs. LOW subdomain depth median is 1 in both groups;
these are descriptions, not causal attribution or new feature proposals.

All flagged Tranco proxy strings are HTTPS; their median URL length is 21, hostname
length 12, subdomain depth 0, and suspicious-token count 0. They have no IP hostnames
and only about 0.1475% punycode hostnames. The lone LOW proxy is atypically long
(URL length 75) with entropy 1.4844. No URL was visited to examine these patterns.

A supplementary comparison computed the EXISTING frozen features for validation
benign rows without rescoring them. All 20,048 have path_length=0; every prescribed
Tranco input https://domain/ has path_length=1. The frozen normalizer preserves this
slash. This is a consequential structural source difference: path_length and related
URL ratios have nonzero learned coefficients. Validation benign subdomain and
hostname patterns also differ. The coefficient census below is descriptive; it does
not prove that a single feature alone causes the observed score shift. Inputs,
features, model weights and thresholds were not changed to improve the result.

```json
{
  "validation_benign_patterns": {
    "count": 20048,
    "scope": "existing VALIDATION benign feature extraction only; no new inference/calibration/TEST evaluation",
    "features": {
      "url_length": {
        "mean": 27.190243415802076,
        "median": 27.0,
        "min": 17.0,
        "max": 56.0,
        "nonzero_count": 20048
      },
      "hostname_length": {
        "mean": 19.190243415802076,
        "median": 19.0,
        "min": 9.0,
        "max": 48.0,
        "nonzero_count": 20048
      },
      "subdomain_depth": {
        "mean": 1.1705407023144454,
        "median": 1.0,
        "min": 1.0,
        "max": 4.0,
        "nonzero_count": 20048
      },
      "suspicious_token_count": {
        "mean": 0.0003990422984836393,
        "median": 0.0,
        "min": 0.0,
        "max": 1.0,
        "nonzero_count": 8
      },
      "url_entropy": {
        "mean": 3.8531411336192303,
        "median": 3.8636085987091064,
        "min": 2.9477028846740723,
        "max": 4.4812541007995605,
        "nonzero_count": 20048
      },
      "has_ip_hostname": {
        "mean": 0.0,
        "median": 0.0,
        "min": 0.0,
        "max": 0.0,
        "nonzero_count": 0
      },
      "has_punycode": {
        "mean": 0.0,
        "median": 0.0,
        "min": 0.0,
        "max": 0.0,
        "nonzero_count": 0
      },
      "uses_http_not_https": {
        "mean": 0.0,
        "median": 0.0,
        "min": 0.0,
        "max": 0.0,
        "nonzero_count": 0
      },
      "path_length": {
        "mean": 0.0,
        "median": 0.0,
        "min": 0.0,
        "max": 0.0,
        "nonzero_count": 0
      },
      "slash_count": {
        "mean": 2.0,
        "median": 2.0,
        "min": 2.0,
        "max": 2.0,
        "nonzero_count": 20048
      },
      "path_depth": {
        "mean": 0.0,
        "median": 0.0,
        "min": 0.0,
        "max": 0.0,
        "nonzero_count": 0
      },
      "path_to_url_length_ratio": {
        "mean": 0.0,
        "median": 0.0,
        "min": 0.0,
        "max": 0.0,
        "nonzero_count": 0
      }
    }
  },
  "frozen_model_coefficients": {
    "url_length": {
      "standardized_coefficient": 2.9322121673050487,
      "train_scaler_mean": 34.90856403433633,
      "train_scaler_scale": 35.333363949175094
    },
    "hostname_length": {
      "standardized_coefficient": -1.1288001200288664,
      "train_scaler_mean": 21.48539855534698,
      "train_scaler_scale": 9.109716597885564
    },
    "subdomain_depth": {
      "standardized_coefficient": 0.9279400983610893,
      "train_scaler_mean": 1.149726317835815,
      "train_scaler_scale": 0.5900007643792187
    },
    "suspicious_token_count": {
      "standardized_coefficient": 0.38031558785446934,
      "train_scaler_mean": 0.025855522547643783,
      "train_scaler_scale": 0.1880014394001173
    },
    "url_entropy": {
      "standardized_coefficient": -0.6587160064088418,
      "train_scaler_mean": 3.96084142887239,
      "train_scaler_scale": 0.31351248893619627
    },
    "has_ip_hostname": {
      "standardized_coefficient": -0.4335524386206148,
      "train_scaler_mean": 0.0022963786473236252,
      "train_scaler_scale": 0.04786549166584103
    },
    "has_punycode": {
      "standardized_coefficient": 0.2226301391324675,
      "train_scaler_mean": 0.0006500331091630368,
      "train_scaler_scale": 0.02548745899697169
    },
    "uses_http_not_https": {
      "standardized_coefficient": 8.225092459749181,
      "train_scaler_mean": 0.21346601298851203,
      "train_scaler_scale": 0.40975391918346743
    },
    "path_length": {
      "standardized_coefficient": 0.41763827222965033,
      "train_scaler_mean": 3.531927560796321,
      "train_scaler_scale": 21.84572235216812
    },
    "slash_count": {
      "standardized_coefficient": 15.968666932387402,
      "train_scaler_mean": 2.4219443887562497,
      "train_scaler_scale": 0.9814689734001678
    },
    "path_depth": {
      "standardized_coefficient": 0.42741963802784905,
      "train_scaler_mean": 0.23557321377584187,
      "train_scaler_scale": 0.8051159324522742
    },
    "path_to_url_length_ratio": {
      "standardized_coefficient": 3.152074900754366,
      "train_scaler_mean": 0.049314515807901416,
      "train_scaler_scale": 0.1470873734098645
    }
  }
}
```

The frozen ONNX emitted two proxy scores of 1.0000001192092896, an overshoot of
1.1920928955078125e-7. These raw scores remain in percentiles and routing; none was
clipped. This numerical contract limitation is separate from the much larger
operational distribution shift. On the required 50+50 distinct-domain parity sample,
maximum Python/ONNX delta is 9.205121520583504e-8 with zero routing disagreements.
No model repair, retraining or threshold adjustment is included in this evaluation.

The frozen standardized slash_count coefficient is 15.9686669324 and the train
scale is 0.9814689734. A single extra slash contributes approximately +16.27 to
the linear logit with other inputs held constant. PhiUSIIL validation benign URLs
all have slash_count=2; prescribed Tranco root URLs have slash_count=3. This
analytical coefficient description reinforces the structural source-bias concern;
it is not a changed-input evaluation or evidence that all other variables are irrelevant.
