# PhishSense URL ML V1 report

## Dataset census

```json
{
  "dataset_available": true,
  "dataset_files": [
    "C:\\Users\\Aarus\\OneDrive\\Documents\\ChatGPT\\EL sem3\\ml\\data\\raw\\PhiUSIIL_Phishing_URL_Dataset.csv"
  ],
  "raw_rows": 235795,
  "valid_rows_before_dedup": 235795,
  "invalid_urls": 0,
  "invalid_labels": 0,
  "invalid_timestamps": 0,
  "duplicates_removed": 643,
  "conflicting_urls_removed": 0,
  "conflicting_rows_removed": 0,
  "dataset_format": "phiusiil",
  "source_label_counts": {
    "0": 100945,
    "1": 134850
  },
  "label_mapping": {
    "0": 1,
    "1": 0
  },
  "label_mapping_source": "https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset",
  "label_mapping_verified": true,
  "used_columns": [
    "URL",
    "label"
  ],
  "source_internal_phishing_count": 100945,
  "source_internal_benign_count": 134850,
  "deduplicated_rows": 235152,
  "phishing_count": 100302,
  "benign_count": 134850,
  "registered_domain_count": 196046,
  "dataset_sha256": "a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6"
}
```

## Domain split census and leakage checks

```json
{
  "seed": 42,
  "split_method": "deterministic_group_disjoint",
  "split_reason": "Timestamps absent or incomplete",
  "domain_grouping": {
    "tldextract_version": "5.1.2",
    "private_suffixes_included": true,
    "network_enabled": false,
    "psl_snapshot_sha256": "4d5c9ad1b09c9912a5ff5ea83ca3c894d9964b4f6b5eb8ce2868188e1bc018b1"
  },
  "chronological_rows_purged": 0,
  "overlap_checks": {
    "train_validation_registered_domain_overlap": 0,
    "train_test_registered_domain_overlap": 0,
    "validation_test_registered_domain_overlap": 0
  },
  "splits": {
    "train": {
      "count": 164607,
      "domains": 137775,
      "label_counts": {
        "1": 69951,
        "0": 94656
      }
    },
    "validation": {
      "count": 35277,
      "domains": 29064,
      "label_counts": {
        "1": 15229,
        "0": 20048
      }
    },
    "test": {
      "count": 35268,
      "domains": 29207,
      "label_counts": {
        "1": 15122,
        "0": 20146
      }
    }
  },
  "validation_roles": {
    "calibration_fit_count": 17638,
    "decision_count": 17639,
    "domain_overlap": 0
  }
}
```

## Exact features

Schema `url-v1`; 38 features in frozen order:

1. `url_length` — Unicode code points in canonical URL including scheme and authority.
2. `hostname_length` — Code points in canonical ASCII hostname excluding IPv6 brackets, userinfo, and port.
3. `path_length` — Code points in raw preserved path, including slashes and percent escapes.
4. `query_length` — Code points in raw preserved query, excluding the leading ?.
5. `dot_count` — Occurrences of literal '.' in the canonical URL.
6. `hyphen_count` — Occurrences of literal '-' in the canonical URL.
7. `underscore_count` — Occurrences of literal '_' in the canonical URL.
8. `slash_count` — Occurrences of literal '/' in the canonical URL.
9. `digit_count` — ASCII digits 0-9 in the canonical URL.
10. `at_count` — Occurrences of literal '@' in the canonical URL.
11. `question_count` — Occurrences of literal '?' in the canonical URL.
12. `equals_count` — Occurrences of literal '=' in the canonical URL.
13. `ampersand_count` — Occurrences of literal '&' in the canonical URL.
14. `percent_count` — Occurrences of literal '%' in the canonical URL.
15. `colon_count` — Occurrences of literal ':' in the canonical URL.
16. `digit_ratio` — ASCII digit count / canonical URL length.
17. `special_char_ratio` — Count of non-ASCII-alphanumeric code points / canonical URL length.
18. `hostname_dot_count` — Literal dots in canonical hostname.
19. `hostname_hyphen_count` — Literal hyphens in canonical hostname.
20. `hostname_digit_count` — ASCII digits in canonical hostname.
21. `subdomain_depth` — Lexical max(host label count - 2, 0); 0 for IP hosts. Not PSL-derived.
22. `path_depth` — Nonempty slash-delimited raw path segments.
23. `query_parameter_count` — Nonempty ampersand-delimited raw query segments (duplicates counted).
24. `url_entropy` — Shannon entropy in bits over canonical URL code points; 0 for empty.
25. `hostname_entropy` — Shannon entropy in bits over canonical hostname code points.
26. `max_token_length` — Maximum length of tokens split on non-ASCII-alphanumeric characters; 0 if none.
27. `average_token_length` — Mean token length under the same tokenization; 0 if none.
28. `has_ip_hostname` — 1 if hostname is valid IPv4 or IPv6, otherwise 0.
29. `has_punycode` — 1 if any hostname label begins with xn--, otherwise 0.
30. `uses_http_not_https` — 1 for canonical http scheme; 0 for https.
31. `has_explicit_port` — 1 if an explicit numeric port was preserved, including default ports.
32. `suspicious_token_count` — Occurrences of complete lowercased ASCII tokens in the fixed vocabulary. Repetitions count.
33. `suspicious_token_ratio` — Suspicious token occurrences / total tokens, including scheme tokens.
34. `repeated_character_run_max` — Longest case-sensitive consecutive identical-code-point run in canonical URL.
35. `encoded_character_count` — Number of literal percent-hex-hex sequences; no decoding is performed.
36. `hostname_to_url_length_ratio` — Canonical hostname length / canonical URL length.
37. `path_to_url_length_ratio` — Preserved raw path length / canonical URL length.
38. `query_to_url_length_ratio` — Preserved raw query length / canonical URL length.

The full normalization and fixed token contract is in `../artifacts/feature_schema.json`.
Golden feature vectors are unit fixtures and contain no training labels.

## Candidate models

Logistic Regression (train-fitted StandardScaler), Random Forest, and sklearn HistGradientBoostingClassifier.
All preprocessing and estimator fitting use TRAIN only. No external URL information is used.

## Validation and selection

The validation set is further partitioned into domain-disjoint calibration-fit and decision subsets (50/50, seed 42).
Candidate comparison, calibration assessment, and threshold selection use the decision subset. Calibration fits use only its separate fitting subset.
Choose using validation PR-AUC (average precision), never held-out test performance. The request's test-based selection suggestion would conflict with its locked-test rule.
Among ONNX/parity-compatible candidates within 0.01 absolute validation PR-AUC of the best compatible candidate, prefer Logistic Regression, then Random Forest, then HistGradientBoosting.
This simplicity policy does not establish statistically significant differences; no winner is claimed without real results.

```json
[
  {
    "name": "logistic_regression",
    "validation_metrics": {
      "threshold": 0.5,
      "precision": 0.9994697070131248,
      "recall": 0.9893700787401575,
      "f1": 0.9943942491591373,
      "roc_auc": 0.998114232564427,
      "pr_auc": 0.9986052963006175,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.00039924144126160294,
      "false_negative_rate": 0.01062992125984252,
      "confusion_matrix": [
        [
          10015,
          4
        ],
        [
          81,
          7539
        ]
      ],
      "brier_score": 0.004038084022214641
    },
    "training_seconds": 0.5711415000041598,
    "python_size_bytes": 2319,
    "inference_latency_ms_per_url": 0.34604999746079557,
    "onnx_compatible": true,
    "onnx_size_bytes": 1465,
    "onnx_error": null
  },
  {
    "name": "random_forest",
    "validation_metrics": {
      "threshold": 0.5,
      "precision": 0.9996044303797469,
      "recall": 0.9948818897637796,
      "f1": 0.9972375690607734,
      "roc_auc": 0.9982287132139224,
      "pr_auc": 0.9986874019757348,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.00029943108094620223,
      "false_negative_rate": 0.005118110236220472,
      "confusion_matrix": [
        [
          10016,
          3
        ],
        [
          39,
          7581
        ]
      ],
      "brier_score": 0.002308733432354394
    },
    "training_seconds": 3.9508301000023494,
    "python_size_bytes": 14097402,
    "inference_latency_ms_per_url": 17.89124999777414,
    "onnx_compatible": false,
    "onnx_size_bytes": null,
    "onnx_error": "Unable to create node 'TreeEnsembleClassifier' with name='TreeEnsembleClassifier' and attributes={'class_ids': [0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n                ... [41653708 characters omitted; SHA256=0e18c305338fc84babf7e57bae4fbdb0f368d789c22ea33c4c283786ceac7458] ...      999,\n                       0,\n                       1001,\n                       1002,\n                       1003,\n                       0,\n                       0,\n                       0,\n                       0,\n                       0,\n                       0],\n 'nodes_values': array([0.5, 0.5, 2.5, ..., 0. , 0. , 0. ], shape=(175412,), dtype=float32),\n 'post_transform': 'NONE'}."
  },
  {
    "name": "hist_gradient_boosting",
    "validation_metrics": {
      "threshold": 0.5,
      "precision": 0.9994725738396625,
      "recall": 0.994750656167979,
      "f1": 0.9971060247303342,
      "roc_auc": 0.9982434489954649,
      "pr_auc": 0.9986851255711259,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.00039924144126160294,
      "false_negative_rate": 0.005249343832020997,
      "confusion_matrix": [
        [
          10015,
          4
        ],
        [
          40,
          7580
        ]
      ],
      "brier_score": 0.002336046858520615
    },
    "training_seconds": 2.744259900006,
    "python_size_bytes": 732314,
    "inference_latency_ms_per_url": 1.8210999987786636,
    "onnx_compatible": false,
    "onnx_size_bytes": null,
    "onnx_error": "Unable to create node 'TreeEnsembleClassifier' with name='TreeEnsembleClassifier' and attributes={'base_values': array([-0.30245426], dtype=float32),\n 'class_ids': [0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0,\n               0 ... [2987668 characters omitted; SHA256=3e4edc23bc40211ed45703ffcaa0f6ac6791bee4ecddba4515a50dc23ae50895] ...                0,\n                       np.uint32(53),\n                       0,\n                       0,\n                       0,\n                       np.uint32(57),\n                       0,\n                       0,\n                       0,\n                       0],\n 'nodes_values': array([0.5, 0.5, 2.5, ..., 0. , 0. , 0. ], shape=(12004,), dtype=float32),\n 'post_transform': 'LOGISTIC'}."
  }
]
```

Selection uncertainty (validation domains, not test):
```json
{
  "method": "paired registered-domain bootstrap on validation decision subset",
  "seed": 42,
  "valid_repetitions": 200,
  "selected_minus_best_pr_auc_interval_95": [
    0.0,
    0.0
  ],
  "difference_distinguishable_from_zero": false,
  "superiority_claimed": false,
  "interpretation": "Operational selection uses compatibility and simplicity; this is not a claim that the selected candidate is statistically superior"
}
```

## Calibration

```json
{
  "method": "none",
  "raw_brier": 0.004038084022214641,
  "calibrated_brier": null,
  "fit_count": 17638,
  "assessment_count": 17639,
  "reason": "Sigmoid did not improve decision-subset Brier by 0.001 with a positive slope; retain raw probabilities",
  "candidate_calibrated_brier": 0.0038482453952701245,
  "candidate_parameters": {
    "method": "sigmoid_on_logit",
    "slope": 1.2532890807342492,
    "intercept": 0.8307938428186901,
    "epsilon": 1e-07
  }
}
```

## Threshold selection

```json
{
  "threshold_medium": 0.9999901801775714,
  "threshold_high": 0.9999902395417303,
  "targets_supported": true,
  "method": "Highest recall-qualified medium and lowest precision-qualified high threshold; 95% Wilson lower bounds must meet .95 recall/.90 precision; medium < high.",
  "medium_operating_point": {
    "threshold": 0.9999901801775714,
    "precision": 1.0,
    "recall": 0.9549868766404199,
    "false_positive_rate": 0.0,
    "predicted_phishing_count": 7277,
    "phishing_support": 7620,
    "precision_wilson_lower_95": 0.999472388069096,
    "recall_wilson_lower_95": 0.9500979444662883
  },
  "high_operating_point": {
    "threshold": 0.9999902395417303,
    "precision": 1.0,
    "recall": 0.9548556430446195,
    "false_positive_rate": 0.0,
    "predicted_phishing_count": 7276,
    "phishing_support": 7620,
    "precision_wilson_lower_95": 0.9994723155933514,
    "recall_wilson_lower_95": 0.9499603289426318
  },
  "empirical_medium_operating_point": {
    "threshold": 0.9999907020718429,
    "precision": 1.0,
    "recall": 0.95,
    "false_positive_rate": 0.0,
    "predicted_phishing_count": 7239,
    "phishing_support": 7620,
    "precision_wilson_lower_95": 0.9994696199216101,
    "recall_wilson_lower_95": 0.9448757624139097
  },
  "empirical_high_operating_point": {
    "threshold": 0.9999907135191247,
    "precision": 1.0,
    "recall": 0.9496062992125984,
    "false_positive_rate": 0.0,
    "predicted_phishing_count": 7236,
    "phishing_support": 7620,
    "precision_wilson_lower_95": 0.9994694001460467,
    "recall_wilson_lower_95": 0.9444640833826248
  },
  "reason": "Validation supports the ordered target pair"
}
```

## Final locked test results

```json
{
  "binary_at_0_5": {
    "threshold": 0.5,
    "precision": 0.9992647058823529,
    "recall": 0.9885597143235022,
    "f1": 0.9938833854132039,
    "roc_auc": 0.997944431322553,
    "pr_auc": 0.9984699017422396,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.000546014097091234,
    "false_negative_rate": 0.011440285676497818,
    "confusion_matrix": [
      [
        20135,
        11
      ],
      [
        173,
        14949
      ]
    ],
    "brier_score": 0.004131807923246183
  },
  "evaluation_count": 1,
  "medium_operating_point": {
    "threshold": 0.9999901801775714,
    "precision": 1.0,
    "recall": 0.9508662875281048,
    "f1": 0.9748144130707433,
    "roc_auc": 0.997944431322553,
    "pr_auc": 0.9984699017422396,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.0,
    "false_negative_rate": 0.049133712471895255,
    "confusion_matrix": [
      [
        20146,
        0
      ],
      [
        743,
        14379
      ]
    ],
    "brier_score": 0.004131807923246183
  },
  "high_operating_point": {
    "threshold": 0.9999902395417303,
    "precision": 1.0,
    "recall": 0.9507340298902262,
    "f1": 0.9747449066070036,
    "roc_auc": 0.997944431322553,
    "pr_auc": 0.9984699017422396,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.0,
    "false_negative_rate": 0.04926597010977384,
    "confusion_matrix": [
      [
        20146,
        0
      ],
      [
        745,
        14377
      ]
    ],
    "brier_score": 0.004131807923246183
  }
}
```

## Latency

```json
{
  "python": {
    "mean_ms_per_url": 0.20312200493322052,
    "median_ms_per_url": 0.1883000004454516,
    "p95_ms_per_url": 0.3385899977729423,
    "sample_count": 256,
    "repetitions": 3,
    "includes_feature_extraction": true,
    "scope": "This Python CPU host; not Android or OPPO latency"
  },
  "onnx_cpu": {
    "mean_ms_per_url": 0.0911904948755667,
    "median_ms_per_url": 0.07415000072796829,
    "p95_ms_per_url": 0.22348999700625427,
    "sample_count": 256,
    "repetitions": 3,
    "includes_feature_extraction": true,
    "scope": "ONNX Runtime CPU on this host, not Android/OPPO hardware"
  }
}
```

## Model size

```json
1639
```

## ONNX parity

```json
{
  "url_count": 24,
  "maximum_probability_delta": 8.967451583519193e-07,
  "tolerance": 1e-05,
  "input_name": "features",
  "output_name": "phishing_probability",
  "provider": "CPUExecutionProvider"
}
```

## Known limitations

URL-only signals cannot observe page contents, redirects, domain age, reputation, or novel phishing on legitimate hosts.
Dataset prevalence, source bias, unseen campaigns, label quality, and temporal drift affect calibration and generalization.
Unknown PSL suffixes use a conservative last-two-label fallback. Offline PSL version is pinned; future suffix changes are not fetched.
Chronological splitting purges boundary-spanning domains when at least 80% of rows and both classes remain; otherwise the report explicitly records a group-disjoint fallback.
Risk thresholds require both target rates to be supported by lower 95% Wilson bounds; an unsupported ordered pair remains null.
Malformed inputs return no probability. URLs longer than 65,536 code points are rejected rather than silently truncated.
Unicode length must be ported using code-point counts. IDNA2003, lexical tokenization, percent escaping, and feature order must match exactly in Kotlin.
Latency is measured on this Python host, not on an Android device. No Android integration or production readiness is claimed.

## Pipeline tests

See `pipeline_test_results.json` for the executed test census. Fixtures validate code and graph plumbing only; real learned-model evaluation/parity is recorded separately above.

## Run interpretation and provenance

Source: [UCI PhiUSIIL documentation](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset),
verified 2026-10-03. Source label 0 is phishing; source label 1 is legitimate.
Only URL and source label were ingested. No supplied engineered feature, webpage
content, domain column, or timestamp was used. UCI licenses the dataset CC BY 4.0.
Raw internal labels: 100,945 phishing and 134,850 benign. All 643 removed duplicate
rows were phishing; cleaned internal labels: 100,302 phishing and 134,850 benign.
All 235,795 raw rows had valid labels and URLs. No conflicting canonical URL was found.

Candidate metrics above are from 17,639 validation decision rows at threshold 0.5.
Calibration fits use 17,638 other validation rows. Final TEST metrics are for the
selected raw-probability model; binary_at_0_5 is the primary binary assessment,
and both frozen risk operating points are recorded separately. Confusion matrices
are [[TN, FP], [FN, TP]]. PR-AUC means sklearn average precision.

Sigmoid calibration was tested: Brier 0.0038482453952701245 versus raw
0.004038084022214641. The 0.0001898386269445165 improvement did not meet the frozen
0.001 minimum improvement policy, so calibration was not adopted. The null
calibrated_brier field denotes no adopted calibrated model; candidate_calibrated_brier
records the actual assessed calibrated score.

All three candidate validation PR-AUC values are within 0.01. The existing simplicity
policy would select Logistic Regression even if every converter succeeded.
Random Forest and HistGradientBoosting fit and evaluation succeeded, but conversion
failed while creating TreeEnsembleClassifier nodes in the installed ONNX stack.
Conversion errors are summarized with full-message hashes to avoid enormous reports.
The selected Logistic Regression export succeeded and parity passed on 24 fixed URLs.
No candidate or selected model was retrained after the test lock.

TRAIN phishing proportions are 42.4958%, validation 43.1698%, and test 42.8774%.
These are near the cleaned corpus's 42.6541% and were obtained without sharing domains.
See split_census.json for exact counts and zero overlaps.

Source bias is substantial: TRAIN has 94,656 benign URLs, all HTTPS with an empty or
root path; phishing TRAIN contains 35,138 HTTP and 34,813 HTTPS URLs, with 51,248
empty/root paths. These training-only descriptions are in train_source_bias.json.
Excellent corpus scores do not establish accuracy on diverse legitimate deep links,
new collection sources, future campaigns, or deployment traffic.

The selected thresholds differ by approximately 5.94e-8 and both sit near probability
1. The measured ONNX probability delta is larger than that gap. Probability parity
passes 1e-5, but risk-tier decision parity has not been established; do not treat
these two tiers as robust deployment boundaries. No thresholds were changed using
TEST or ONNX results. Latency includes URL normalization, feature extraction and
single-row inference on this Windows CPU host (256 rows, three repetitions);
Android performance is unmeasured.

The frozen schema SHA256 remains
2173a592a8eae96e47e4f1ba8bfbbbb0a1735276c1b53fd433c81dcdb614796c.
The task produced a real experimental model and completed one held-out evaluation.
Android and backend files were not changed by this work.
