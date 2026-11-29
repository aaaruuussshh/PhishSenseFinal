# V4 fresh Common Crawl legitimate benchmark

**FAIL**. V4 and Android remain HOLD pending the final decision.

Source: [original Mendeley record](https://data.mendeley.com/datasets/3jddhy2f6s/1), DOI `10.17632/3jddhy2f6s.1`, Tandin Wangchuk. This historical Common Crawl-derived subset is development-unseen after registered-domain exclusion, not evidence of current URL liveness or absolute safety. No URL was browsed or resolved. Only dataset URL strings and legitimate identities were used. Numeric mapping was verified against the original record census, not assumed.

All files in the supplied directory were inspected: only dataset2.csv exists, with URL and Label columns and no engineered feature columns. The original dataset file is untouched. Phishing rows were used only to identify label counts; their raw URLs never entered inference or diagnostics.

The prior frozen global domain union (308,679 domains across all V1/V2/V3 splits; V4 reused V3) was verified by SHA and reused. Every retained URL has zero prior-development and cleaned OpenPhish domain overlap. Paths and queries remain intact under frozen V4 normalization.

## Complete results

```json
{
  "provenance": {
    "dataset_title": "Phishing URL dataset",
    "contributor": "Tandin Wangchuk",
    "doi": "10.17632/3jddhy2f6s.1",
    "official_record": "https://data.mendeley.com/datasets/3jddhy2f6s/1",
    "role": "FRESH_EXTERNAL_BENIGN_COMMONCRAWL",
    "legitimate_source": "Common Crawl CC-MAIN-2024-33",
    "filename": "data\\external\\commoncrawl_benign\\dataset2.csv",
    "sha256": "fccce1a99282b3cd8a1fe08fa83350fe44f7afc4c8889a6d0a94ef9c4d7897e3",
    "file_size": 11234312,
    "raw_columns": [
      "URL",
      "Label"
    ],
    "raw_total_rows": 149726,
    "url_column": "URL",
    "label_column": "Label",
    "label_values": {
      "1": 54807,
      "0": 94919
    },
    "legitimate_label_used": "0",
    "label_semantics_evidence": "Unique exact match between original record class census (94,919 legitimate / 54,807 phishing) and local label census (0=94,919 / 1=54,807). Mapping is dataset-specific, not assumed from numeric encoding.",
    "download_timestamp": "Not supplied; filesystem timestamp is not asserted as download time.",
    "inspection_utc": "2026-10-04T07:15:36.564402+00:00",
    "phishing_subset_used": false,
    "dataset_engineered_features_used": false
  },
  "census": {
    "raw_rows": 94919,
    "valid_rows": 94908,
    "invalid_rows": 11,
    "duplicates_removed": 20513,
    "development_domain_overlap_removed": 69931,
    "openphish_domain_overlap_removed": 0,
    "final_rows": 4464,
    "unique_registered_domains": 405,
    "remaining_development_domain_overlap": 0,
    "exact_canonical_overlap_policy": "Necessarily excluded by registered-domain overlap; no redundant pre-exclusion count computed in this continuation."
  },
  "sample_limited": true,
  "routing": {
    "count": 4464,
    "LOW": 0,
    "MEDIUM": 4,
    "HIGH": 4460,
    "escalation_rate": 1.0,
    "high_rate": 0.9991039426523297,
    "score_percentiles": {
      "min": 0.17453081629315673,
      "p01": 0.9964809211132193,
      "p05": 0.9999999665845206,
      "p10": 0.9999999979118255,
      "p25": 0.99999999999994,
      "p50": 1.0,
      "p75": 1.0,
      "p90": 1.0,
      "p95": 1.0,
      "p99": 1.0,
      "max": 1.0
    }
  },
  "subgroups": {
    "HAS_PATH": {
      "count": 4278,
      "LOW": 0,
      "MEDIUM": 0,
      "HIGH": 4278,
      "escalation_rate": 1.0,
      "high_rate": 1.0,
      "score_percentiles": {
        "min": 0.9999872257413766,
        "p01": 0.9999997567078712,
        "p05": 0.9999999906316616,
        "p10": 0.9999999990306264,
        "p25": 0.9999999999999722,
        "p50": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "HAS_QUERY": {
      "count": 491,
      "LOW": 0,
      "MEDIUM": 0,
      "HIGH": 491,
      "escalation_rate": 1.0,
      "high_rate": 1.0,
      "score_percentiles": {
        "min": 0.9999999060867769,
        "p01": 0.9999999901375581,
        "p05": 1.0,
        "p10": 1.0,
        "p25": 1.0,
        "p50": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "HAS_PATH_AND_QUERY": {
      "count": 435,
      "LOW": 0,
      "MEDIUM": 0,
      "HIGH": 435,
      "escalation_rate": 1.0,
      "high_rate": 1.0,
      "score_percentiles": {
        "min": 0.9999999060867769,
        "p01": 1.0,
        "p05": 1.0,
        "p10": 1.0,
        "p25": 1.0,
        "p50": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "ROOT_LIKE": {
      "count": 130,
      "LOW": 0,
      "MEDIUM": 4,
      "HIGH": 126,
      "escalation_rate": 1.0,
      "high_rate": 0.9692307692307692,
      "score_percentiles": {
        "min": 0.17453081629315673,
        "p01": 0.4229346431163978,
        "p05": 0.8321294460718682,
        "p10": 0.9074536315993819,
        "p25": 0.9820953475785097,
        "p50": 0.9999928123405671,
        "p75": 0.999999998375106,
        "p90": 0.9999999999976104,
        "p95": 0.9999999999996737,
        "p99": 0.9999999999999858,
        "max": 0.9999999999999993
      }
    }
  },
  "error_analysis": {
    "comparison_unavailable": true,
    "group_a_count": 4464,
    "group_b_count": 0
  },
  "source_shift": {
    "commoncrawl_vs_phiusiil_benign_validation": {
      "classification": "SEVERE_SHIFT",
      "ks": 0.9967130959289611,
      "escalation_rate_difference": 0.956637037764573,
      "external": {
        "count": 4464,
        "LOW": 0,
        "MEDIUM": 4,
        "HIGH": 4460,
        "escalation_rate": 1.0,
        "high_rate": 0.9991039426523297,
        "score_percentiles": {
          "min": 0.17453081629315673,
          "p01": 0.9964809211132193,
          "p05": 0.9999999665845206,
          "p10": 0.9999999979118255,
          "p25": 0.99999999999994,
          "p50": 1.0,
          "p75": 1.0,
          "p90": 1.0,
          "p95": 1.0,
          "p99": 1.0,
          "max": 1.0
        }
      },
      "development": {
        "count": 20363,
        "LOW": 19480,
        "MEDIUM": 782,
        "HIGH": 101,
        "escalation_rate": 0.043362962235427,
        "high_rate": 0.0049599764278347985,
        "score_percentiles": {
          "min": 0.001594582554103603,
          "p01": 0.0036091072818361146,
          "p05": 0.0060050555308480994,
          "p10": 0.008253541933589808,
          "p25": 0.014200335885604418,
          "p50": 0.02536647775495267,
          "p75": 0.0437079121327272,
          "p90": 0.07811954491527262,
          "p95": 0.14626787509496647,
          "p99": 0.5289776707569447,
          "max": 0.9834567606906119
        }
      }
    },
    "commoncrawl_vs_tranco_proxy_validation": {
      "classification": "SEVERE_SHIFT",
      "ks": 0.994685571527452,
      "escalation_rate_difference": 0.900240224209262,
      "external": {
        "count": 4464,
        "LOW": 0,
        "MEDIUM": 4,
        "HIGH": 4460,
        "escalation_rate": 1.0,
        "high_rate": 0.9991039426523297,
        "score_percentiles": {
          "min": 0.17453081629315673,
          "p01": 0.9964809211132193,
          "p05": 0.9999999665845206,
          "p10": 0.9999999979118255,
          "p25": 0.99999999999994,
          "p50": 1.0,
          "p75": 1.0,
          "p90": 1.0,
          "p95": 1.0,
          "p99": 1.0,
          "max": 1.0
        }
      },
      "development": {
        "count": 14986,
        "LOW": 13491,
        "MEDIUM": 1367,
        "HIGH": 128,
        "escalation_rate": 0.09975977579073803,
        "high_rate": 0.008541305218203657,
        "score_percentiles": {
          "min": 3.5845854374868596e-05,
          "p01": 0.000811400489999476,
          "p05": 0.0022166736536473833,
          "p10": 0.0035166874089778617,
          "p25": 0.00898636262151527,
          "p50": 0.024489179738984266,
          "p75": 0.06799350564316745,
          "p90": 0.16218668329246255,
          "p95": 0.27093597513037293,
          "p99": 0.6526728692932335,
          "max": 0.9999999995666291
        }
      }
    }
  },
  "invariance": {
    "domain_count": 1000,
    "fixture_count": 4000,
    "canonical_disagreements": 0,
    "feature_disagreements": 0,
    "maximum_probability_delta": 0.0,
    "routing_disagreements": 0,
    "four_transformations": [
      "root_trailing_slash",
      "hostname_case",
      "fragment",
      "default_port"
    ],
    "fixtures_unlabelled_never_training_rows": true,
    "pass": true
  },
  "gates": {
    "benign": false,
    "openphish": true,
    "zero_development_domain_overlap": true,
    "zero_openphish_domain_overlap": true,
    "invariance": true
  },
  "strong_5_percent_target": false,
  "high_false_alert_concern": true,
  "balanced_external_high_precision_diagnostic": 0.48612415627752853,
  "fresh_external_validation": "FAIL",
  "onnx": {
    "export": false,
    "path": null,
    "maximum_probability_delta": null,
    "routing_disagreements": null
  },
  "frozen_artifacts_unchanged": true,
  "after_hashes": {
    "data\\external\\commoncrawl_benign\\dataset2.csv": "fccce1a99282b3cd8a1fe08fa83350fe44f7afc4c8889a6d0a94ef9c4d7897e3",
    "data\\external\\v4_fresh\\global_development_registered_domains.txt": "1b6e52fc367672f0a0fbf14477f61da75917a062fb03e341bcaf19686295cabe",
    "data\\external\\v4_fresh\\openphish_scores.csv": "3fe79ad39aefa1e06374ade6d7a4ca0283768e884cd01850e1b264fa73fb4793",
    "artifacts\\phishsense_url_v4.joblib": "32f1ff9caab1fced99f8769cb6de5078da3863a6f1a142b65155aed65529675a",
    "artifacts\\feature_schema_v4.json": "a8fbbe8f8b4bd5f617c24ee1e0a97eae1c1b7848904450737f8832b65be2d614",
    "artifacts\\model_metadata_v4.json": "ca64766e8e8dcf0873c5aa25c477efada398e96d649ca71d2145f89954fab647",
    "reports\\v4_frozen_configuration.json": "ca64766e8e8dcf0873c5aa25c477efada398e96d649ca71d2145f89954fab647"
  }
}
```

Subgroup HAS_PATH and HAS_QUERY masks overlap; HAS_PATH_AND_QUERY is their intersection. ROOT_LIKE has neither meaningful path nor query after frozen normalization.

Error comparisons use escalated benign vs LOW benign. All 30 frozen features are aggregated; no feature inference or repair from differences. Source shift uses the previously declared KS/routing-difference diagnostic cutoffs; comparisons use only frozen V4 VALIDATION predictions. The internal reference set was not re-evaluated.

Balanced HIGH precision assumes equal class weights: OpenPhish HIGH rate / (OpenPhish HIGH rate + Common Crawl benign HIGH rate). It is descriptive, not an operational prevalence-independent precision estimate. OpenPhish remains SAMPLE_LIMITED; observations are clustered by domain. No retraining or threshold/C/calibration/weight/token/feature changes.

## Final decision and benign error aggregates

**V4_FRESH_EXTERNAL_FAIL_ANDROID_HOLD**. The frozen 10% benign escalation gate failed: 100% of retained legitimate URLs escalated, and 99.9104% entered HIGH. ONNX export is prohibited by the failed gate. No model or threshold repair was attempted.

No benign LOW URLs remain, so escalated-vs-LOW feature differences are not estimable. The following existing-feature aggregates describe the errors without fabricating a comparison. Domains are clustered and the benchmark is SAMPLE_LIMITED (4,464 rows, 405 domains).

```json
[
  {
    "feature": "url_length",
    "count": 4464,
    "mean": 73.9910394265233,
    "min": 21.0,
    "p10": 41.0,
    "median": 61.5,
    "p90": 116.0,
    "max": 672.0
  },
  {
    "feature": "hostname_length",
    "count": 4464,
    "mean": 27.136200716845877,
    "min": 14.0,
    "p10": 18.0,
    "median": 26.0,
    "p90": 39.0,
    "max": 70.0
  },
  {
    "feature": "path_length",
    "count": 4464,
    "mean": 30.018145161290324,
    "min": 0.0,
    "p10": 11.0,
    "median": 24.0,
    "p90": 60.0,
    "max": 242.0
  },
  {
    "feature": "query_length",
    "count": 4464,
    "mean": 8.872087813620071,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 6.0,
    "max": 570.0
  },
  {
    "feature": "dot_count",
    "count": 4464,
    "mean": 2.953181003584229,
    "min": 1.0,
    "p10": 2.0,
    "median": 3.0,
    "p90": 5.0,
    "max": 15.0
  },
  {
    "feature": "hyphen_count",
    "count": 4464,
    "mean": 1.9861111111111112,
    "min": 0.0,
    "p10": 0.0,
    "median": 1.0,
    "p90": 5.0,
    "max": 29.0
  },
  {
    "feature": "underscore_count",
    "count": 4464,
    "mean": 0.23364695340501793,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 17.0
  },
  {
    "feature": "path_slash_count",
    "count": 4464,
    "mean": 2.7004928315412187,
    "min": 0.0,
    "p10": 1.0,
    "median": 2.0,
    "p90": 5.0,
    "max": 15.0
  },
  {
    "feature": "digit_count",
    "count": 4464,
    "mean": 9.229166666666666,
    "min": 0.0,
    "p10": 0.0,
    "median": 8.0,
    "p90": 18.0,
    "max": 94.0
  },
  {
    "feature": "at_count",
    "count": 4464,
    "mean": 0.0013440860215053765,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 2.0
  },
  {
    "feature": "question_count",
    "count": 4464,
    "mean": 0.11491935483870967,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 3.0
  },
  {
    "feature": "equals_count",
    "count": 4464,
    "mean": 0.4464605734767025,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 20.0
  },
  {
    "feature": "ampersand_count",
    "count": 4464,
    "mean": 0.3288530465949821,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 18.0
  },
  {
    "feature": "percent_count",
    "count": 4464,
    "mean": 0.4390681003584229,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 66.0
  },
  {
    "feature": "digit_ratio",
    "count": 4464,
    "mean": 0.15215031498680925,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.12922201305627823,
    "p90": 0.32692307233810425,
    "max": 0.5
  },
  {
    "feature": "special_char_ratio",
    "count": 4464,
    "mean": 0.1371672802152426,
    "min": 0.05000000074505806,
    "p10": 0.09090909361839294,
    "median": 0.13636364042758942,
    "p90": 0.17499999701976776,
    "max": 0.3076923191547394
  },
  {
    "feature": "path_depth",
    "count": 4464,
    "mean": 2.5403225806451615,
    "min": 0.0,
    "p10": 1.0,
    "median": 2.0,
    "p90": 5.0,
    "max": 15.0
  },
  {
    "feature": "query_parameter_count",
    "count": 4464,
    "mean": 0.4388440860215054,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 19.0
  },
  {
    "feature": "url_entropy",
    "count": 4464,
    "mean": 4.385854852883192,
    "min": 3.2037017345428467,
    "p10": 3.969777798652649,
    "median": 4.409495830535889,
    "p90": 4.7543579101562505,
    "max": 5.706936836242676
  },
  {
    "feature": "hostname_entropy",
    "count": 4464,
    "mean": 3.8393718658489138,
    "min": 2.8556036949157715,
    "p10": 3.419381856918335,
    "median": 3.8230679035186768,
    "p90": 4.253434181213379,
    "max": 4.82181978225708
  },
  {
    "feature": "max_token_length",
    "count": 4464,
    "mean": 13.053091397849462,
    "min": 6.0,
    "p10": 8.0,
    "median": 11.0,
    "p90": 20.0,
    "max": 54.0
  },
  {
    "feature": "average_token_length",
    "count": 4464,
    "mean": 5.9703567025375195,
    "min": 2.232142925262451,
    "p10": 4.449999809265137,
    "median": 5.625,
    "p90": 8.199999809265137,
    "max": 12.666666984558105
  },
  {
    "feature": "uses_http_not_https",
    "count": 4464,
    "mean": 0.24596774193548387,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 1.0
  },
  {
    "feature": "suspicious_token_count",
    "count": 4464,
    "mean": 0.01568100358422939,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 2.0
  },
  {
    "feature": "suspicious_token_ratio",
    "count": 4464,
    "mean": 0.0016675169225431657,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 0.2857142984867096
  },
  {
    "feature": "repeated_character_run_max",
    "count": 4464,
    "mean": 2.0454749103942653,
    "min": 1.0,
    "p10": 1.0,
    "median": 2.0,
    "p90": 3.0,
    "max": 8.0
  },
  {
    "feature": "encoded_character_count",
    "count": 4464,
    "mean": 0.4390681003584229,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 66.0
  },
  {
    "feature": "hostname_to_url_length_ratio",
    "count": 4464,
    "mean": 0.42511814500215234,
    "min": 0.05239180102944374,
    "p10": 0.2481940194964409,
    "median": 0.4000000059604645,
    "p90": 0.6134164333343508,
    "max": 0.8870967626571655
  },
  {
    "feature": "path_to_url_length_ratio",
    "count": 4464,
    "mean": 0.3968260662878887,
    "min": 0.0,
    "p10": 0.16363635659217834,
    "median": 0.41259920597076416,
    "p90": 0.630877995491028,
    "max": 0.8673835396766663
  },
  {
    "feature": "query_to_url_length_ratio",
    "count": 4464,
    "mean": 0.048307887824272276,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.10696930736303487,
    "max": 0.8724373579025269
  }
]
```
