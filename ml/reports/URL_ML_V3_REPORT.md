# PhishSense URL ML V3

**V3_HOLD**. Android remains HOLD pending fresh external validation.

All existing V1/V2 artifacts, reports, locks, manifests, data and source files were hashed before the experiment and verified unchanged (70 protected files). Only new V3 files were created.

PhishTank and Tranco were observed in V1/V2 and now explicitly become DEVELOPMENT TRAINING / VALIDATION DATA. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign. Its existing top100000 domain-root representation is reused; no synthetic labeled URLs, generated paths or new snapshots were added. Full verified-online PhishTank data are eligible; old V1 domain exclusions are not inherited. No URL was opened, resolved or fetched.

Schema url-v3 reuses frozen V2 normalization and all 37 feature names/order/definitions/vocabulary unchanged. The only schema changes are version and provenance. Unweighted TRAIN scaling is shared across weighting schemes; weighting changes estimator loss only. Source is excluded from inference inputs. Source memberships may overlap but pooled canonical rows are unique.

Global domain-disjoint splitting uses 128 seed42 allocation trials, optimizing source/row proportions without predictions. Validation calibration-fit and decision domains are disjoint. All candidate/threshold/calibration selection uses decision data; development pass also requires the same frozen pair to pass full validation. Internal reference predictions are produced once after configuration/model hashes are frozen. Existing V1/V2 test files are hashed only and never rescored.

This experiment changes training source diversity and loss weighting while preserving the feature map. A new split and source composition prevent treating comparisons with V2 as a controlled causal estimate. Popular root proxies cannot represent legitimate deep links. Pooled PR-AUC is average precision; pooled precision/calibration depend on the development mixture and proxy label assumption. Targets are empirical, not population guarantees.

## Predeclared policy

```json
{
  "declared_at_utc": "2026-10-03T12:52:52.321262+00:00",
  "seed": 42,
  "C_grid": [
    0.003,
    0.01,
    0.03,
    0.1,
    0.3
  ],
  "weighting_schemes": [
    "UNIFORM_ROWS",
    "CLASS_BALANCED",
    "SOURCE_STRATUM_BALANCED"
  ],
  "train_fit_only": true,
  "scaler": "Unweighted TRAIN StandardScaler shared across schemes to isolate estimator weighting; TRAIN estimator sample_weight only.",
  "multi_provenance_weight": "Fractional attribution 1/k to each of k source strata; inverse fractional stratum totals, mean row weight 1. Approximately equal attributed weight; actual totals reported.",
  "split": "Best of 128 seeded global domain permutations by squared row/source allocation deviation; no model predictions used. 70/15/15.",
  "validation": "Domain-disjoint 50/50 calibration-fit and decision subsets. All selection on decision; full validation gate confirmation also required.",
  "medium": "Highest unique decision score with recall >=.95 on EACH phishing source. This minimizes benign escalation among recall-qualified points. Require EACH benign/proxy escalation <=.10. Prefer proxy<=.05. Midpoint below that boundary preserving decisions. No forced deployment threshold.",
  "high": "Lowest decision boundary with pooled empirical precision>=.99 and gap>=.01, nonempty HIGH; midpoint when legal. Full validation precision>=.99 required.",
  "calibration": "Positive-slope sigmoid on logit fitted only on calibration-fit. Adopt only if decision Brier improves >=.0001 and >=1% relative, ECE does not worsen, saturation increase<=.01, each source Brier increase<=.001, and no source escalation rate worsens >.001 at its recall-qualified frontier.",
  "selection": "Gate-qualified candidates first; prefer proxy<=.05; minimize max benign/proxy frontier escalation, then pooled Brier, then descending PR-AUC, then saturation, smaller C, scheme order. If none qualify retain best research candidate by same order with null deployment thresholds.",
  "acceptance": {
    "phishing_source_recall_min": 0.95,
    "benign_source_escalation_max": 0.1,
    "preferred_proxy_escalation_max": 0.05,
    "domain_overlap": 0,
    "invariance_disagreements": 0,
    "high_precision_min": 0.99,
    "gap_min": 0.01
  },
  "reference": "Exactly one inference after model/configuration/diagnostic and deployment thresholds frozen. No post-reference tuning.",
  "tranco_role": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign; already observed DEVELOPMENT TRAINING / VALIDATION DATA; top100000 existing snapshot only",
  "no_network": true
}
```

## Data census

```json
{
  "raw_rows": {
    "phiusiil": 235795,
    "phishtank": 75055,
    "tranco": 100000
  },
  "invalid_rows": {
    "phishtank_phishing": 40,
    "tranco_benign_proxy": 2
  },
  "source_role": "DEVELOPMENT TRAINING / VALIDATION DATA",
  "tranco_label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign; already observed DEVELOPMENT TRAINING / VALIDATION DATA; top100000 existing snapshot only",
  "label_mapping": {
    "PhiUSIIL 0": 1,
    "PhiUSIIL 1": 0
  },
  "source_sha256": {
    "phiusiil": "a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6",
    "phishtank": "6f147d8fa5c45849442b11c6a459861c0d23e3bc85173b49d21b63851a33ed59",
    "tranco": "ce1b6ebf87676d9fa65bcc3fa45eaa47d83dcdf877834fb2fc88d258eeab4733"
  },
  "tranco_rank_limit": 100000,
  "phishtank_verified_online_rows": 75055,
  "tranco_phishing_domain_collisions_removed": 1018,
  "cross_source_duplicates_removed": 2103,
  "within_source_duplicates_removed": 1512,
  "conflicting_urls_removed": 4,
  "conflicting_rows_removed": 8,
  "unique_rows": 406167,
  "unique_domains": 308676,
  "retained_source_memberships": {
    "phiusiil_phishing": 99838,
    "phiusiil_benign": 134846,
    "phishtank_phishing": 74606,
    "tranco_benign_proxy": 98980
  },
  "provenance_counting": "Per-source counts include each canonical row belonging to that source; pooled counts count each row once."
}
```

## Split census and overlap

```json
{
  "role": "INTERNAL_REFERENCE_TEST is development reference, not fresh external evidence",
  "splits": {
    "TRAIN": {
      "count": 285131,
      "domains": 216049,
      "source_census": {
        "phiusiil_phishing": 70593,
        "phiusiil_benign": 94367,
        "phishtank_phishing": 52433,
        "tranco_benign_proxy": 69260
      },
      "phishing_count": 121510,
      "sha256": "8244f040b5e547f290d7d003779a0e6dc198ff1e3be82bbf883ef49b35b3d337"
    },
    "VALIDATION": {
      "count": 60688,
      "domains": 46451,
      "source_census": {
        "phiusiil_phishing": 14957,
        "phiusiil_benign": 20363,
        "phishtank_phishing": 10707,
        "tranco_benign_proxy": 14986
      },
      "phishing_count": 25339,
      "sha256": "2e7c9327861e86c4b589e9228af483ed1b764a7babe6540994bf98f288cd320a"
    },
    "INTERNAL_REFERENCE_TEST": {
      "count": 60348,
      "domains": 46176,
      "source_census": {
        "phiusiil_phishing": 14288,
        "phiusiil_benign": 20116,
        "phishtank_phishing": 11466,
        "tranco_benign_proxy": 14734
      },
      "phishing_count": 25500,
      "sha256": "84911c1a915992cd9b65c709915d8863fa3dd34d2c3972bad61db63f0ec78bca"
    }
  },
  "overlap": {
    "train_validation": 0,
    "train_test": 0,
    "validation_test": 0
  },
  "validation_roles": {
    "calibration_fit_count": 30344,
    "decision_count": 30344,
    "domain_overlap": 0
  }
}
```

## Frozen configuration

```json
{
  "frozen_at_utc": "2026-10-03T12:55:39.116096+00:00",
  "weighting": "SOURCE_STRATUM_BALANCED",
  "C": 0.3,
  "calibration": null,
  "calibration_method": "NONE",
  "threshold_medium": null,
  "threshold_high": null,
  "diagnostic_threshold_medium": 0.17645432113162368,
  "diagnostic_threshold_high": 0.6915535613400483,
  "diagnostic_thresholds_not_deployment_authorized": true,
  "development_gate": "HOLD",
  "schema_version": "url-v3",
  "feature_count": 37,
  "model_version": "phishsense-url-v3",
  "android_deployment": "HOLD",
  "source_roles": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign; already observed DEVELOPMENT TRAINING / VALIDATION DATA; top100000 existing snapshot only",
  "selection_policy_sha256": "c58f24958d266f9056f52372adafe5436ab1acfcf51855868abb1e18cb2a1147",
  "model_sha256": "4d85c6e541acb5c2a3bea993a1142920eb9f3df8a632f217f24824c2c7eb97dc",
  "onnx": {
    "exported": false,
    "path": null,
    "maximum_probability_delta": null,
    "routing_disagreements": null
  },
  "fresh_external_validation_required": true
}
```

## Full validation

```json
{
  "pooled_at_0_5": {
    "threshold": 0.5,
    "precision": 0.9773089171974523,
    "recall": 0.8719760053672205,
    "f1": 0.9216426470894946,
    "roc_auc": 0.9835513293568178,
    "pr_auc": 0.9840277095934125,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.014512433166426208,
    "false_negative_rate": 0.1280239946327795,
    "confusion_matrix": [
      [
        34836,
        513
      ],
      [
        3244,
        22095
      ]
    ],
    "brier_score": 0.04299709686023213
  },
  "per_source": {
    "phiusiil_phishing": {
      "count": 14957,
      "score_percentiles": {
        "min": 1.7898241915972345e-23,
        "p01": 0.024659448334441357,
        "p05": 0.3185365541039023,
        "p10": 0.7763439295347734,
        "p25": 0.9996445746655062,
        "p50": 0.9999702664836297,
        "p75": 0.9999999993382307,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9291301731630675,
      "recall_at_0_5": 0.9291301731630675,
      "FPR_at_0_5": null,
      "brier": 0.0509344990811585,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phiusiil_benign": {
      "count": 20363,
      "score_percentiles": {
        "min": 0.0016415392287525978,
        "p01": 0.0035989916522043094,
        "p05": 0.006101138591834788,
        "p10": 0.008163438342114535,
        "p25": 0.014019729472411736,
        "p50": 0.025337183142929025,
        "p75": 0.044569378977710634,
        "p90": 0.08122660103242003,
        "p95": 0.1452462980569838,
        "p99": 0.515439695913818,
        "max": 0.9886121369809994
      },
      "raw_binary_at_0_5_positive_rate": 0.011098561115749153,
      "recall_at_0_5": null,
      "FPR_at_0_5": 0.011098561115749153,
      "brier": 0.010155355666528202,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phishtank_phishing": {
      "count": 10707,
      "score_percentiles": {
        "min": 3.0362813155925323e-11,
        "p01": 0.02528988186846736,
        "p05": 0.1631569915534299,
        "p10": 0.3160149466918149,
        "p25": 0.5637532740265374,
        "p50": 0.9954788435297866,
        "p75": 0.9999999994531837,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.7894835154571775,
      "recall_at_0_5": 0.7894835154571775,
      "FPR_at_0_5": null,
      "brier": 0.13204834804111093,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "tranco_benign_proxy": {
      "count": 14986,
      "score_percentiles": {
        "min": 1.943318668559663e-05,
        "p01": 0.0008701285411510004,
        "p05": 0.002482495212839551,
        "p10": 0.003974310428964589,
        "p25": 0.00960096555629945,
        "p50": 0.025353887198217556,
        "p75": 0.07009634936334334,
        "p90": 0.1641892794789629,
        "p95": 0.2697560233816116,
        "p99": 0.6365070165774369,
        "max": 0.9999999999667524
      },
      "raw_binary_at_0_5_positive_rate": 0.01915120779394101,
      "recall_at_0_5": null,
      "FPR_at_0_5": null,
      "brier": 0.018319694251818387,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth"
    }
  },
  "medium_threshold": null,
  "high_threshold": null,
  "reliability": {
    "ece_10_equal_width": 0.028723595140024708,
    "bins": [
      {
        "lower": 0.0,
        "upper": 0.1,
        "count": 31695,
        "mean_score": 0.02812714927304878,
        "observed_phishing_fraction": 0.021549140242940527
      },
      {
        "lower": 0.1,
        "upper": 0.2,
        "count": 2962,
        "mean_score": 0.13968065027945065,
        "observed_phishing_fraction": 0.18095881161377447
      },
      {
        "lower": 0.2,
        "upper": 0.3,
        "count": 1201,
        "mean_score": 0.2490346348740848,
        "observed_phishing_fraction": 0.35803497085761865
      },
      {
        "lower": 0.3,
        "upper": 0.4,
        "count": 1144,
        "mean_score": 0.349346156623286,
        "observed_phishing_fraction": 0.6800699300699301
      },
      {
        "lower": 0.4,
        "upper": 0.5,
        "count": 1078,
        "mean_score": 0.44847996997126705,
        "observed_phishing_fraction": 0.7578849721706865
      },
      {
        "lower": 0.5,
        "upper": 0.6,
        "count": 974,
        "mean_score": 0.5481173620746482,
        "observed_phishing_fraction": 0.8254620123203286
      },
      {
        "lower": 0.6,
        "upper": 0.7,
        "count": 754,
        "mean_score": 0.6484821584062954,
        "observed_phishing_fraction": 0.8262599469496021
      },
      {
        "lower": 0.7,
        "upper": 0.8,
        "count": 694,
        "mean_score": 0.7470056836048371,
        "observed_phishing_fraction": 0.8688760806916427
      },
      {
        "lower": 0.8,
        "upper": 0.9,
        "count": 751,
        "mean_score": 0.8499944989326739,
        "observed_phishing_fraction": 0.9107856191744341
      },
      {
        "lower": 0.9,
        "upper": 1.0,
        "count": 19435,
        "mean_score": 0.9954095543974602,
        "observed_phishing_fraction": 0.9972215075894005
      }
    ],
    "saturation_fraction": 0.14816767730029,
    "exact_zero_count": 0,
    "exact_one_count": 3264
  }
}
```

## Internal reference evaluated once

```json
{
  "pooled_at_0_5": {
    "threshold": 0.5,
    "precision": 0.9827831820586919,
    "recall": 0.9469019607843138,
    "f1": 0.9645089776108969,
    "roc_auc": 0.9898922857136426,
    "pr_auc": 0.9908458704682253,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.012138429752066115,
    "false_negative_rate": 0.053098039215686274,
    "confusion_matrix": [
      [
        34425,
        423
      ],
      [
        1354,
        24146
      ]
    ],
    "brier_score": 0.02361450509786031
  },
  "per_source": {
    "phiusiil_phishing": {
      "count": 14288,
      "score_percentiles": {
        "min": 3.581272612635263e-05,
        "p01": 0.03459826420029842,
        "p05": 0.5063283551999874,
        "p10": 0.9483618747886905,
        "p25": 0.9998319000985263,
        "p50": 0.9999832223792888,
        "p75": 0.9999999665718187,
        "p90": 0.9999999999999998,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9503779395296752,
      "recall_at_0_5": 0.9503779395296752,
      "FPR_at_0_5": null,
      "brier": 0.03653582724039503,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phiusiil_benign": {
      "count": 20116,
      "score_percentiles": {
        "min": 0.0011962999275532016,
        "p01": 0.0035989916522043094,
        "p05": 0.006157163812466899,
        "p10": 0.008040206184712163,
        "p25": 0.014019729472411736,
        "p50": 0.025260274219999573,
        "p75": 0.04369114843507923,
        "p90": 0.07980538115617013,
        "p95": 0.13796483138917376,
        "p99": 0.48189058684381153,
        "max": 0.9987064254840938
      },
      "raw_binary_at_0_5_positive_rate": 0.008848677669516802,
      "recall_at_0_5": null,
      "FPR_at_0_5": 0.008848677669516802,
      "brier": 0.008931353582677388,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phishtank_phishing": {
      "count": 11466,
      "score_percentiles": {
        "min": 8.04155007831318e-16,
        "p01": 0.041527549529908406,
        "p05": 0.36975481041207087,
        "p10": 0.905944519121229,
        "p25": 0.9997325595623734,
        "p50": 0.9999081493102733,
        "p75": 0.9999999993508488,
        "p90": 0.9999999999999984,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9396476539333682,
      "recall_at_0_5": 0.9396476539333682,
      "FPR_at_0_5": null,
      "brier": 0.044221651203815486,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "tranco_benign_proxy": {
      "count": 14734,
      "score_percentiles": {
        "min": 8.440314531410397e-06,
        "p01": 0.0008701285411510004,
        "p05": 0.002482495212839551,
        "p10": 0.003974310428964589,
        "p25": 0.00960096555629945,
        "p50": 0.025317348782522012,
        "p75": 0.06918603192821726,
        "p90": 0.15807872368736753,
        "p95": 0.2576835920868046,
        "p99": 0.6130777514387045,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.01662820686846749,
      "recall_at_0_5": null,
      "FPR_at_0_5": null,
      "brier": 0.01689845694928583,
      "escalation_rate": null,
      "high_alert_rate": null,
      "bands": null,
      "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth"
    }
  },
  "medium_threshold": null,
  "high_threshold": null,
  "reliability": {
    "ece_10_equal_width": 0.008769540542029013,
    "bins": [
      {
        "lower": 0.0,
        "upper": 0.1,
        "count": 31185,
        "mean_score": 0.027941383697891866,
        "observed_phishing_fraction": 0.016001282667949333
      },
      {
        "lower": 0.1,
        "upper": 0.2,
        "count": 2737,
        "mean_score": 0.13794474921616223,
        "observed_phishing_fraction": 0.11874314943368652
      },
      {
        "lower": 0.2,
        "upper": 0.3,
        "count": 960,
        "mean_score": 0.2425459570260889,
        "observed_phishing_fraction": 0.19375
      },
      {
        "lower": 0.3,
        "upper": 0.4,
        "count": 519,
        "mean_score": 0.3473326096842093,
        "observed_phishing_fraction": 0.3217726396917148
      },
      {
        "lower": 0.4,
        "upper": 0.5,
        "count": 378,
        "mean_score": 0.448354752602441,
        "observed_phishing_fraction": 0.46825396825396826
      },
      {
        "lower": 0.5,
        "upper": 0.6,
        "count": 273,
        "mean_score": 0.5482578842134789,
        "observed_phishing_fraction": 0.48717948717948717
      },
      {
        "lower": 0.6,
        "upper": 0.7,
        "count": 261,
        "mean_score": 0.6541139098462808,
        "observed_phishing_fraction": 0.6551724137931034
      },
      {
        "lower": 0.7,
        "upper": 0.8,
        "count": 310,
        "mean_score": 0.7525287139307174,
        "observed_phishing_fraction": 0.7322580645161291
      },
      {
        "lower": 0.8,
        "upper": 0.9,
        "count": 379,
        "mean_score": 0.8483221396463209,
        "observed_phishing_fraction": 0.8443271767810027
      },
      {
        "lower": 0.9,
        "upper": 1.0,
        "count": 23346,
        "mean_score": 0.9973041594896485,
        "observed_phishing_fraction": 0.9978154716011308
      }
    ],
    "saturation_fraction": 0.15437131305097104,
    "exact_zero_count": 0,
    "exact_one_count": 2425
  },
  "diagnostic_non_deployment_routing": {
    "phiusiil_phishing": {
      "count": 14288,
      "score_percentiles": {
        "min": 3.581272612635263e-05,
        "p01": 0.03459826420029842,
        "p05": 0.5063283551999874,
        "p10": 0.9483618747886905,
        "p25": 0.9998319000985263,
        "p50": 0.9999832223792888,
        "p75": 0.9999999665718187,
        "p90": 0.9999999999999998,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9503779395296752,
      "recall_at_0_5": 0.9503779395296752,
      "FPR_at_0_5": null,
      "brier": 0.03653582724039503,
      "escalation_rate": 0.973614221724524,
      "high_alert_rate": 0.9392497200447928,
      "bands": {
        "LOW": 377,
        "MEDIUM": 491,
        "HIGH": 13420
      },
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phiusiil_benign": {
      "count": 20116,
      "score_percentiles": {
        "min": 0.0011962999275532016,
        "p01": 0.0035989916522043094,
        "p05": 0.006157163812466899,
        "p10": 0.008040206184712163,
        "p25": 0.014019729472411736,
        "p50": 0.025260274219999573,
        "p75": 0.04369114843507923,
        "p90": 0.07980538115617013,
        "p95": 0.13796483138917376,
        "p99": 0.48189058684381153,
        "max": 0.9987064254840938
      },
      "raw_binary_at_0_5_positive_rate": 0.008848677669516802,
      "recall_at_0_5": null,
      "FPR_at_0_5": 0.008848677669516802,
      "brier": 0.008931353582677388,
      "escalation_rate": 0.038874527739113145,
      "high_alert_rate": 0.0041757804732551205,
      "bands": {
        "LOW": 19334,
        "MEDIUM": 698,
        "HIGH": 84
      },
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phishtank_phishing": {
      "count": 11466,
      "score_percentiles": {
        "min": 8.04155007831318e-16,
        "p01": 0.041527549529908406,
        "p05": 0.36975481041207087,
        "p10": 0.905944519121229,
        "p25": 0.9997325595623734,
        "p50": 0.9999081493102733,
        "p75": 0.9999999993508488,
        "p90": 0.9999999999999984,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9396476539333682,
      "recall_at_0_5": 0.9396476539333682,
      "FPR_at_0_5": null,
      "brier": 0.044221651203815486,
      "escalation_rate": 0.9658119658119658,
      "high_alert_rate": 0.9285714285714286,
      "bands": {
        "LOW": 392,
        "MEDIUM": 427,
        "HIGH": 10647
      },
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "tranco_benign_proxy": {
      "count": 14734,
      "score_percentiles": {
        "min": 8.440314531410397e-06,
        "p01": 0.0008701285411510004,
        "p05": 0.002482495212839551,
        "p10": 0.003974310428964589,
        "p25": 0.00960096555629945,
        "p50": 0.025317348782522012,
        "p75": 0.06918603192821726,
        "p90": 0.15807872368736753,
        "p95": 0.2576835920868046,
        "p99": 0.6130777514387045,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.01662820686846749,
      "recall_at_0_5": null,
      "FPR_at_0_5": null,
      "brier": 0.01689845694928583,
      "escalation_rate": 0.08605945432333378,
      "high_alert_rate": 0.007805076693362291,
      "bands": {
        "LOW": 13466,
        "MEDIUM": 1153,
        "HIGH": 115
      },
      "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth"
    }
  },
  "evaluation_count": 1
}
```

## Invariance and conditional ONNX

```json
{
  "domains": 1000,
  "fixture_count": 4000,
  "disagreements": {},
  "maximum_probability_delta": 0.0,
  "pass": true,
  "fixtures_unlabelled_never_used_for_fitting": true
}
```

```json
{
  "exported": false,
  "path": null,
  "maximum_probability_delta": null,
  "routing_disagreements": null
}
```

## Feature decision

**MULTI_SOURCE_DATA_INSUFFICIENT_OR_FEATURE_SPACE_CONFOUNDED**. Keep the 37-feature research contract. No unsupported deployment threshold pair is forced; escalation fields at deployment thresholds are null. The frozen diagnostic recall-frontier thresholds are research error-analysis points only, explicitly separate from deployment routing. No ONNX is exported.

## Files

All 15 candidate per-source distributions, pooled metrics and NONE/Platt reliability comparisons are in v3_validation_metrics.json. Every unique decision threshold is saved in the 15 v3_frontier_*.csv files. v3_model_comparison.csv reports pooled .5 metrics and per-source rates at each candidate recall frontier. Weight totals are in v3_weighting_audit.json. The reference lock and configuration hashes are in v3_reference_test_lock.json and v3_frozen_configuration.json.

## Frozen diagnostic interpretation

The selected SOURCE_STRATUM_BALANCED C=0.3 model retains NONE calibration. The decision frontier at MEDIUM 0.17645432113162368 and HIGH 0.69155356134004831 is a **diagnostic pair only**; deployment thresholds remain null. Full validation PhishTank recall is 94.3868497245%, below 95%, and HIGH pooled precision is 98.9828080229%. Full-validation PhiUSIIL phishing recall is 96.5233669854%, PhiUSIIL benign escalation 4.1153071748%, Tranco proxy escalation 9.1351928467%, and proxy HIGH 0.7740557854%. Tranco remains POPULAR_DOMAIN_BENIGN_PROXY, not verified benign.

All 15 tested candidates failed the predeclared decision-selection plus full-validation confirmation procedure. This is a failure of this experiment; it is not a proof that every imaginable validation threshold/calibration method is impossible. The complete searched **decision** frontiers are archived; no alternative configuration or boundary was selected after reference results. The only additional inference in this documentation audit uses VALIDATION at already frozen diagnostic thresholds.

Source-classification accuracy is 85.5844198932%, macro-F1 0.7835620132, versus majority accuracy 61.5208519956%. This held-domain diagnostic indicates persistent source distinguishability; it does not prove the phishing model used a specific shortcut. The validation subrole census is in v3_validation_role_manifest.json. Nine contract regressions pass (v3_contract_regression.json), and 4,000 representation fixtures across 1,000 TRAIN roots show zero disagreements and zero probability delta.
