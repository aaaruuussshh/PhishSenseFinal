# V2 source bias audit

**V2_HOLD**

Both HTTPS root spellings have identical canonical URLs, vectors and routes. Tranco rows use the original V1 exclusion sample and are not fresh final tests.
No PhishTank or Tranco row entered fitting/calibration/model or threshold selection.

## Score distributions

```json
{
  "PhiUSIIL_validation_benign": {
    "min": 6.687974343956709e-05,
    "p01": 0.004794182001387356,
    "p05": 0.0056972260995331505,
    "p10": 0.006342591427902741,
    "p25": 0.007904751251164136,
    "p50": 0.011165385817139776,
    "p75": 0.017973914391139864,
    "p90": 0.03164734161090737,
    "p95": 0.04994024341059981,
    "p99": 0.21019655750886632,
    "max": 0.9518841913982887
  },
  "PhiUSIIL_validation_phishing": {
    "min": 4.956847080148536e-25,
    "p01": 0.2668576170207722,
    "p05": 0.9066154688758885,
    "p10": 0.9907471814198788,
    "p25": 0.9979931746993428,
    "p50": 0.9997894914793812,
    "p75": 0.9999999984245741,
    "p90": 0.9999999999999987,
    "p95": 1.0,
    "p99": 1.0,
    "max": 1.0
  },
  "Tranco_proxy": {
    "min": 2.2132997811618988e-107,
    "p01": 0.3217735902927356,
    "p05": 0.43673615199418947,
    "p10": 0.5237348081041658,
    "p25": 0.9817777721843015,
    "p50": 0.987818336530257,
    "p75": 0.9921815825220109,
    "p90": 0.9960058932924704,
    "p95": 0.9980821182013748,
    "p99": 0.9997085972655775,
    "max": 1.0
  },
  "PhishTank_phishing": {
    "min": 2.291621990623757e-115,
    "p01": 0.10170969770409548,
    "p05": 0.7728860189897386,
    "p10": 0.9531654106495779,
    "p25": 0.9998013250854877,
    "p50": 0.9999989254994103,
    "p75": 0.9999999999279849,
    "p90": 0.999999999999998,
    "p95": 1.0,
    "p99": 1.0,
    "max": 1.0
  }
}
```

## Development stress census and routing

```json
{
  "passed": false,
  "sets": {
    "phishtank": {
      "role": "DEVELOPMENT_EXTERNAL_STRESS_SET",
      "v1_cleaned_rows": 41312,
      "v2_rows": 41039,
      "v2_equivalence_duplicates_removed": 273,
      "unique_domains": 24480,
      "routing": {
        "LOW": 119,
        "MEDIUM": 3936,
        "HIGH": 36984
      },
      "escalation_rate": 0.9971003192085577,
      "high_rate": 0.9011915495016936,
      "score_percentiles": {
        "min": 2.291621990623757e-115,
        "p01": 0.10170969770409548,
        "p05": 0.7728860189897386,
        "p10": 0.9531654106495779,
        "p25": 0.9998013250854877,
        "p50": 0.9999989254994103,
        "p75": 0.9999999999279849,
        "p90": 0.999999999999998,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "source_census_v1_exclusions": {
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
    },
    "tranco": {
      "role": "DEVELOPMENT_EXTERNAL_STRESS_SET",
      "v1_cleaned_rows": 88153,
      "v2_rows": 88153,
      "v2_equivalence_duplicates_removed": 0,
      "unique_domains": 88153,
      "routing": {
        "LOW": 298,
        "MEDIUM": 16773,
        "HIGH": 71082
      },
      "escalation_rate": 0.9966195137998707,
      "high_rate": 0.8063480539516522,
      "score_percentiles": {
        "min": 2.2132997811618988e-107,
        "p01": 0.3217735902927356,
        "p05": 0.43673615199418947,
        "p10": 0.5237348081041658,
        "p25": 0.9817777721843015,
        "p50": 0.987818336530257,
        "p75": 0.9921815825220109,
        "p90": 0.9960058932924704,
        "p95": 0.9980821182013748,
        "p99": 0.9997085972655775,
        "max": 1.0
      },
      "source_census_v1_exclusions": {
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
      },
      "root_slash_canonical_disagreements": 0,
      "root_slash_feature_disagreements": 0,
      "root_slash_routing_disagreements": 0,
      "maximum_equivalent_root_probability_delta": 0.0,
      "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth",
      "flag": "SERIOUS_CONCERN"
    }
  },
  "no_external_training_or_tuning": true
}
```

## Representation invariance

```json
{
  "domain_count": 1000,
  "results": {
    "ROOT_TRAILING_SLASH_INVARIANCE": {
      "domain_count": 1000,
      "canonical_disagreements": 0,
      "feature_disagreements": 0,
      "maximum_probability_delta": 0.0,
      "routing_disagreements": 0,
      "pass": true
    },
    "HOST_CASE_INVARIANCE": {
      "domain_count": 1000,
      "canonical_disagreements": 0,
      "feature_disagreements": 0,
      "maximum_probability_delta": 0.0,
      "routing_disagreements": 0,
      "pass": true
    },
    "FRAGMENT_INVARIANCE": {
      "domain_count": 1000,
      "canonical_disagreements": 0,
      "feature_disagreements": 0,
      "maximum_probability_delta": 0.0,
      "routing_disagreements": 0,
      "pass": true
    },
    "DEFAULT_PORT_INVARIANCE": {
      "domain_count": 1000,
      "canonical_disagreements": 0,
      "feature_disagreements": 0,
      "maximum_probability_delta": 0.0,
      "routing_disagreements": 0,
      "pass": true
    }
  },
  "routing_disagreements": 0,
  "all_pass": true,
  "fixtures_have_no_training_labels": true
}
```

The V1 proxy escalation rate was 99.9989%. Compare the measured V2 rate above; a large reduction repairs the catastrophic formatting response but does not establish unbiased generalization.
HTTP usage, root-only benign collection, token/hostname distributions and popular-domain selection can still carry source associations. These are limitations, not independently isolated causes.
Tranco proxy rates are operational stress diagnostics, not definitive FPR. Strong phishing recall alone cannot establish usable selectivity.

## Final interpretation

V2 fixes the explicitly defined root/default-port representation equivalences:
all four transformations pass on 1,000 domains, and both root spellings route
identically on all 88,153 Tranco development proxy domains. This is a representation
repair, not a successful source-bias repair overall.

The source-distribution problem remains severe. Tranco development proxy escalation
is 99.66195138%, HIGH-alert rate 80.63480540%, and median score 0.9878183365 versus
PhiUSIIL validation benign median 0.0111653858. These proxy alarm rates are not
verified benign FPR. PhishTank development escalation recall is 99.71003192%.
The combined V2 verdict is HOLD; no ONNX artifact is exported because the declared
development stress gate failed. No model/threshold adjustment followed these results.

Selected C=0.03. C=0.01 had less saturation but failed the frozen validation recall
eligibility margin; among qualifying candidates C=0.03 had the least saturation.
Platt improved decision Brier from 0.0075805965 to 0.0070068273 but was rejected because
it increased saturation beyond the frozen 0.01 absolute allowance; raw probabilities
are retained. This is not a claim that the assessed Platt Brier was worse.

The rounded MEDIUM boundary (approximately 0.01) has high empirical recall but
escalates 5,863 of 10,026 benign decision rows (58.47795731%). It is therefore a
high-workload research operating point, not deployment-ready risk routing.
The three target frontiers and their workload are provided in validation_thresholds_v2.json.
The predeclared downward rounding/clearance heuristic is recorded, not retrospectively
optimized using reference or external outcomes. The meaningful threshold gap is 0.94.

Nine isolated V2 contract/mapping tests pass; synthetic strings are contract fixtures
only and never enter an estimator fit. The representation stress suite evaluates
1,000 training-domain identities with no synthetic training labels. The new
INTERNAL_REFERENCE_TEST was evaluated once after freezing; its inherited V1 allocation
has already been observed, so this is not an untouched external benchmark.

All nine protected V1 artifact/report/lock hashes remain unchanged. Android and
backend remain unchanged. A genuinely fresh external evaluation is still required;
no new external source was downloaded for V2.
