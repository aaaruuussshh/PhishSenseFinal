# PhishSense URL ML V2 report

**V2_HOLD**. Android remains HOLD; fresh unseen external validation is required.

V1 is preserved as a research baseline. V2 uses only PhiUSIIL URL and original label for fitting; no fabricated labels or equivalent-row augmentation.
The unchanged V1 domain allocation is reused after V2 normalization-before-deduplication. The reference set was already observed during V1 and is not pristine.
Validation is divided into domain-disjoint calibration-fit and decision subsets; TRAIN alone fits each classifier/scaler.
C, calibration and thresholds are frozen before reference/stress results. The previously observed PhishTank/Tranco snapshots influenced representation diagnosis, not fitting or threshold selection.
Root empty and / canonicalize to empty; default ports disappear; non-default ports, meaningful paths/queries/percent encoding and HTTP/HTTPS distinction remain.
url-v2 has 37 features. Whole-URL slash_count becomes path_slash_count; colon_count is removed. :// is excluded from punctuation ratios, counts, tokens and body entropy.

## Exact features

1. `url_length`: Unicode code points in canonical URL including scheme and authority.
2. `hostname_length`: Code points in canonical ASCII hostname excluding IPv6 brackets, userinfo, and port.
3. `path_length`: Unicode code points in canonical path; equivalent roots have empty path and length 0.
4. `query_length`: Code points in raw preserved query, excluding the leading ?.
5. `dot_count`: Occurrences of literal '.' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
6. `hyphen_count`: Occurrences of literal '-' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
7. `underscore_count`: Occurrences of literal '_' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
8. `path_slash_count`: Literal slashes in parsed canonical path ONLY; scheme syntax excluded; equivalent root paths are empty so count 0.
9. `digit_count`: ASCII digits 0-9 in authority + canonical path + optional ?query, excluding scheme and :// syntax.
10. `at_count`: Occurrences of literal '@' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
11. `question_count`: Occurrences of literal '?' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
12. `equals_count`: Occurrences of literal '=' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
13. `ampersand_count`: Occurrences of literal '&' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
14. `percent_count`: Occurrences of literal '%' in authority + canonical path + optional ?query, excluding scheme and :// syntax.
15. `digit_ratio`: ASCII digits in authority + canonical path + optional ?query, excluding scheme and :// syntax / its code-point length.
16. `special_char_ratio`: Non-ASCII-alphanumeric code points in authority + canonical path + optional ?query, excluding scheme and :// syntax / its code-point length.
17. `hostname_dot_count`: Literal dots in canonical hostname.
18. `hostname_hyphen_count`: Literal hyphens in canonical hostname.
19. `hostname_digit_count`: ASCII digits in canonical hostname.
20. `subdomain_depth`: Lexical max(host label count - 2, 0); 0 for IP hosts. Not PSL-derived.
21. `path_depth`: Nonempty slash-delimited raw path segments.
22. `query_parameter_count`: Nonempty ampersand-delimited raw query segments (duplicates counted).
23. `url_entropy`: Shannon entropy in bits over authority + canonical path + optional ?query, excluding scheme and :// syntax, case sensitive.
24. `hostname_entropy`: Shannon entropy in bits over canonical hostname code points.
25. `max_token_length`: Maximum token length in authority + canonical path + optional ?query, excluding scheme and :// syntax, tokenized [A-Za-z0-9]+; scheme excluded.
26. `average_token_length`: Mean token length in authority + canonical path + optional ?query, excluding scheme and :// syntax, tokenized [A-Za-z0-9]+; scheme excluded.
27. `has_ip_hostname`: 1 if hostname is valid IPv4 or IPv6, otherwise 0.
28. `has_punycode`: 1 if any hostname label begins with xn--, otherwise 0.
29. `uses_http_not_https`: 1 for canonical http scheme; 0 for https.
30. `has_explicit_port`: 1 for a retained non-default explicit port; default HTTP 80/HTTPS 443 ports normalize away.
31. `suspicious_token_count`: Occurrences of complete lowercased ASCII tokens in authority/path/query only using frozen 26-token vocabulary; repetitions counted.
32. `suspicious_token_ratio`: Suspicious token occurrences / authority-path-query token count; scheme excluded.
33. `repeated_character_run_max`: Longest case-sensitive consecutive identical-code-point run in authority + canonical path + optional ?query, excluding scheme and :// syntax.
34. `encoded_character_count`: Count of literal percent-hex-hex escapes in authority/path/query; no decoding.
35. `hostname_to_url_length_ratio`: Canonical hostname length / canonical URL length.
36. `path_to_url_length_ratio`: Canonical meaningful path length / canonical URL length; roots have 0.
37. `query_to_url_length_ratio`: Preserved raw query length / canonical URL length.

## Frozen pre-training policy

```json
{
  "C_grid": [
    0.01,
    0.03,
    0.1,
    0.3,
    1.0
  ],
  "seed": 42,
  "selection": "Within .002 of best decision PR-AUC, .005 of best Brier/FPR, and .005 of best recall; minimize saturation fraction then C. If no joint qualifier, best PR-AUC then smallest C.",
  "saturation_definition": "p<=1e-6 or p>=1-1e-6",
  "calibration": "Sigmoid fit on separate validation calibration subset; adopt positive slope only if decision Brier improves >=.0001 and >=1% relative, without increasing saturation >.01 absolute.",
  "medium": "99.5% empirical recall frontier, rounded down to .001 with validation numerical clearance. Report 99/99.5/99.9 tradeoffs. Workload is disclosed, not tuned to external results.",
  "high": "Empirical precision >=99.5%, conservative score at least .95, rounded up .001, gap>=.001; fall back to attainable 99% only if 99.5% unavailable.",
  "threshold_gap_minimum": 0.001,
  "validation_boundary_clearance": 1e-05,
  "development_external_gate": "PhishTank escalation recall>=.95; Tranco escalation<=.05 for clean diagnostic pass (> .05 HOLD operational concern, > .10 serious concern); no near-universal alerts; invariance disagreements zero.",
  "test_role": "INTERNAL_REFERENCE_TEST, observed V1 domains; not pristine external benchmark",
  "external_role": "DEVELOPMENT_EXTERNAL_STRESS_SETS; previously observed in V1; never train/fit/calibrate/select C/thresholds using them"
}
```

## Dataset census

```json
{
  "raw_rows": 235795,
  "invalid_rows": 0,
  "valid_rows": 235795,
  "duplicates_removed": 1106,
  "conflicting_urls_removed": 1,
  "conflicting_rows_removed": 2,
  "source_label_counts": {
    "0": 100945,
    "1": 134850
  },
  "label_mapping": {
    "0": 1,
    "1": 0
  },
  "used_columns": [
    "URL",
    "label"
  ],
  "dataset_sha256": "a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6",
  "final_rows": 234687,
  "phishing_count": 99838,
  "benign_count": 134849,
  "unique_domains": 196045
}
```

## Exact inherited split census

```json
{
  "method": "exact inherited V1 registered-domain allocation",
  "seed": 42,
  "held_out_role": "INTERNAL_REFERENCE_TEST",
  "overlap_checks": {
    "train_validation_registered_domain_overlap": 0,
    "train_test_registered_domain_overlap": 0,
    "validation_test_registered_domain_overlap": 0
  },
  "splits": {
    "train": {
      "count": 164293,
      "domains": 137775,
      "phishing": 69637,
      "benign": 94656,
      "row_count_change_from_v1": -314
    },
    "validation": {
      "count": 35205,
      "domains": 29063,
      "phishing": 15158,
      "benign": 20047,
      "row_count_change_from_v1": -72
    },
    "test": {
      "count": 35189,
      "domains": 29207,
      "phishing": 15043,
      "benign": 20146,
      "row_count_change_from_v1": -79
    }
  },
  "domains_reallocated": 0,
  "membership_change_reason": "V2 canonicalization merges equivalent URLs before deduplication; domains retain their V1 split"
}
```

## Validation-only C grid

```json
[
  {
    "C": 0.01,
    "metrics": {
      "threshold": 0.5,
      "precision": 0.9977181208053691,
      "recall": 0.9809951168008446,
      "f1": 0.9892859519531509,
      "roc_auc": 0.9962457581253503,
      "pr_auc": 0.997140395883608,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.0016955914621982844,
      "false_negative_rate": 0.019004883199155338,
      "confusion_matrix": [
        [
          10009,
          17
        ],
        [
          144,
          7433
        ]
      ],
      "brier_score": 0.00821271773633669
    },
    "saturation": {
      "fraction": 0.1325910356189286,
      "exact_zero": 0,
      "exact_one": 144,
      "score_percentiles": {
        "min": 7.380179653976907e-26,
        "p01": 0.005179267967366521,
        "p05": 0.007023582047866022,
        "p10": 0.008683401256761876,
        "p25": 0.012938565854750218,
        "p50": 0.0352404170376252,
        "p75": 0.9979705645932362,
        "p90": 0.999999954325428,
        "p95": 0.9999999999968419,
        "p99": 0.9999999999999991,
        "max": 1.0
      }
    },
    "training_seconds": 0.4082829999970272
  },
  {
    "C": 0.03,
    "metrics": {
      "threshold": 0.5,
      "precision": 0.9975919732441472,
      "recall": 0.9841625973340372,
      "f1": 0.9908317831517406,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.0017953321364452424,
      "false_negative_rate": 0.015837402665962782,
      "confusion_matrix": [
        [
          10008,
          18
        ],
        [
          120,
          7457
        ]
      ],
      "brier_score": 0.0075805965335689115
    },
    "saturation": {
      "fraction": 0.16872124069760835,
      "exact_zero": 0,
      "exact_one": 905,
      "score_percentiles": {
        "min": 4.956847080148536e-25,
        "p01": 0.005022309003880674,
        "p05": 0.006203446485805063,
        "p10": 0.007211413722773779,
        "p25": 0.010270621414807252,
        "p50": 0.02731738965659852,
        "p75": 0.9994093513981085,
        "p90": 0.9999999998878051,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "training_seconds": 0.34912079999776324
  },
  {
    "C": 0.1,
    "metrics": {
      "threshold": 0.5,
      "precision": 0.9958677685950413,
      "recall": 0.9860102943117329,
      "f1": 0.9909145168777771,
      "roc_auc": 0.9962566839217901,
      "pr_auc": 0.9972362540830892,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.0030919609016556954,
      "false_negative_rate": 0.013989705688267124,
      "confusion_matrix": [
        [
          9995,
          31
        ],
        [
          106,
          7471
        ]
      ],
      "brier_score": 0.007354705507383052
    },
    "saturation": {
      "fraction": 0.1940010225529739,
      "exact_zero": 0,
      "exact_one": 1317,
      "score_percentiles": {
        "min": 5.7889951376608445e-22,
        "p01": 0.005768185065431585,
        "p05": 0.006445547901283068,
        "p10": 0.007542051732241037,
        "p25": 0.008982316302445758,
        "p50": 0.021789547917793233,
        "p75": 0.9998962237892144,
        "p90": 0.9999999999997163,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "training_seconds": 0.3695088000022224
  },
  {
    "C": 0.3,
    "metrics": {
      "threshold": 0.5,
      "precision": 0.9919087412123624,
      "recall": 0.9869341428005807,
      "f1": 0.989415189203493,
      "roc_auc": 0.996139040737714,
      "pr_auc": 0.9971833299485044,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.006084181129064433,
      "false_negative_rate": 0.013065857199419295,
      "confusion_matrix": [
        [
          9965,
          61
        ],
        [
          99,
          7478
        ]
      ],
      "brier_score": 0.007570401068115296
    },
    "saturation": {
      "fraction": 0.23069931261716753,
      "exact_zero": 0,
      "exact_one": 1909,
      "score_percentiles": {
        "min": 2.2624146625236665e-18,
        "p01": 0.004756486026739476,
        "p05": 0.005719440855409439,
        "p10": 0.007016185558831277,
        "p25": 0.008644494024247957,
        "p50": 0.01869495003264187,
        "p75": 0.9999979598377986,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "training_seconds": 0.3586871000006795
  },
  {
    "C": 1.0,
    "metrics": {
      "threshold": 0.5,
      "precision": 0.9917815482502651,
      "recall": 0.9874620562227795,
      "f1": 0.9896170888168772,
      "roc_auc": 0.9962137442254204,
      "pr_auc": 0.9972285604878046,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.006183921803311391,
      "false_negative_rate": 0.012537943777220536,
      "confusion_matrix": [
        [
          9964,
          62
        ],
        [
          95,
          7482
        ]
      ],
      "brier_score": 0.0074800560294394
    },
    "saturation": {
      "fraction": 0.3482929046185309,
      "exact_zero": 0,
      "exact_one": 2942,
      "score_percentiles": {
        "min": 1.0197912176049402e-08,
        "p01": 0.0030342400023636337,
        "p05": 0.004869186309745161,
        "p10": 0.006054232604960962,
        "p25": 0.008199562486668557,
        "p50": 0.01633290713826406,
        "p75": 0.999999999999432,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "training_seconds": 0.3738563000006252
  }
]
```

## Validation calibration

```json
{
  "adopted_method": "none",
  "raw_brier": 0.0075805965335689115,
  "candidate_sigmoid_brier": 0.0070068272801081435,
  "parameters": null,
  "candidate_parameters": {
    "method": "sigmoid_on_logit",
    "slope": 1.3940632444620107,
    "intercept": 0.5501736429258978,
    "epsilon": 1e-07
  },
  "adopted": false,
  "raw_saturation": {
    "fraction": 0.16872124069760835,
    "exact_zero": 0,
    "exact_one": 905,
    "score_percentiles": {
      "min": 4.956847080148536e-25,
      "p01": 0.005022309003880674,
      "p05": 0.006203446485805063,
      "p10": 0.007211413722773779,
      "p25": 0.010270621414807252,
      "p50": 0.02731738965659852,
      "p75": 0.9994093513981085,
      "p90": 0.9999999998878051,
      "p95": 1.0,
      "p99": 1.0,
      "max": 1.0
    }
  },
  "candidate_saturation": {
    "fraction": 0.21161165710390276,
    "exact_zero": 0,
    "exact_one": 0,
    "score_percentiles": {
      "min": 3.023393857406475e-10,
      "p01": 0.0010874946796807722,
      "p05": 0.0014617073495156012,
      "p10": 0.0018050099596521256,
      "p25": 0.0029644112115748966,
      "p50": 0.011772284180147845,
      "p75": 0.9999817844843233,
      "p90": 0.9999999998993949,
      "p95": 0.9999999998993949,
      "p99": 0.9999999998993949,
      "max": 0.9999999998993949
    }
  },
  "raw_reliability_bins": [
    {
      "bin": [
        0.0,
        0.1
      ],
      "count": 9881,
      "mean_score": 0.015356253831352426,
      "observed_phishing_fraction": 0.00698309887663192
    },
    {
      "bin": [
        0.1,
        0.2
      ],
      "count": 108,
      "mean_score": 0.14304334966751042,
      "observed_phishing_fraction": 0.1111111111111111
    },
    {
      "bin": [
        0.2,
        0.3
      ],
      "count": 41,
      "mean_score": 0.2410809044562479,
      "observed_phishing_fraction": 0.14634146341463414
    },
    {
      "bin": [
        0.3,
        0.4
      ],
      "count": 45,
      "mean_score": 0.3609514038754818,
      "observed_phishing_fraction": 0.08888888888888889
    },
    {
      "bin": [
        0.4,
        0.5
      ],
      "count": 53,
      "mean_score": 0.44588763552687827,
      "observed_phishing_fraction": 0.5471698113207547
    },
    {
      "bin": [
        0.5,
        0.6
      ],
      "count": 41,
      "mean_score": 0.5496577461558245,
      "observed_phishing_fraction": 0.8536585365853658
    },
    {
      "bin": [
        0.6,
        0.7
      ],
      "count": 44,
      "mean_score": 0.6471659005046012,
      "observed_phishing_fraction": 0.8636363636363636
    },
    {
      "bin": [
        0.7,
        0.8
      ],
      "count": 86,
      "mean_score": 0.7523658828937729,
      "observed_phishing_fraction": 0.9534883720930233
    },
    {
      "bin": [
        0.8,
        0.9
      ],
      "count": 100,
      "mean_score": 0.8557841147881595,
      "observed_phishing_fraction": 0.99
    },
    {
      "bin": [
        0.9,
        1.0
      ],
      "count": 7204,
      "mean_score": 0.9970254244266986,
      "observed_phishing_fraction": 0.9998611882287618
    }
  ],
  "candidate_reliability_bins": [
    {
      "bin": [
        0.0,
        0.1
      ],
      "count": 9916,
      "mean_score": 0.006367572109561973,
      "observed_phishing_fraction": 0.006958450988301734
    },
    {
      "bin": [
        0.1,
        0.2
      ],
      "count": 72,
      "mean_score": 0.145878994348292,
      "observed_phishing_fraction": 0.16666666666666666
    },
    {
      "bin": [
        0.2,
        0.3
      ],
      "count": 33,
      "mean_score": 0.24083817666585808,
      "observed_phishing_fraction": 0.15151515151515152
    },
    {
      "bin": [
        0.3,
        0.4
      ],
      "count": 17,
      "mean_score": 0.34466926501608625,
      "observed_phishing_fraction": 0.058823529411764705
    },
    {
      "bin": [
        0.4,
        0.5
      ],
      "count": 38,
      "mean_score": 0.45492966881143626,
      "observed_phishing_fraction": 0.13157894736842105
    },
    {
      "bin": [
        0.5,
        0.6
      ],
      "count": 44,
      "mean_score": 0.5525714561169188,
      "observed_phishing_fraction": 0.5
    },
    {
      "bin": [
        0.6,
        0.7
      ],
      "count": 32,
      "mean_score": 0.658552535786336,
      "observed_phishing_fraction": 0.8125
    },
    {
      "bin": [
        0.7,
        0.8
      ],
      "count": 41,
      "mean_score": 0.7564695214223461,
      "observed_phishing_fraction": 0.8536585365853658
    },
    {
      "bin": [
        0.8,
        0.9
      ],
      "count": 72,
      "mean_score": 0.8623310289205125,
      "observed_phishing_fraction": 0.9444444444444444
    },
    {
      "bin": [
        0.9,
        1.0
      ],
      "count": 7338,
      "mean_score": 0.9984936810493453,
      "observed_phishing_fraction": 0.9994548923412374
    }
  ],
  "fit_count": 17602,
  "assessment_count": 17603,
  "policy": "Sigmoid fit on separate validation calibration subset; adopt positive slope only if decision Brier improves >=.0001 and >=1% relative, without increasing saturation >.01 absolute.",
  "isotonic": "Not used: sigmoid comparison and portable compact parametric calibration suffice for this experiment"
}
```

## Validation thresholds

```json
{
  "threshold_medium": 0.009999999999999995,
  "threshold_high": 0.95,
  "supported": true,
  "minimum_gap": 0.001,
  "medium_candidates": [
    {
      "target_recall": 0.99,
      "threshold": 0.17524781722437568,
      "precision": 0.9825802226588081,
      "recall": 0.9901016233337733,
      "f1": 0.986326584275572,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.013265509674845402,
      "false_negative_rate": 0.009898376666226739,
      "confusion_matrix": [
        [
          9893,
          133
        ],
        [
          75,
          7502
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 133,
      "phishing_missed": 75,
      "escalated_count": 7635,
      "total_escalation_percentage": 43.37328864398114
    },
    {
      "target_recall": 0.995,
      "threshold": 0.016091497143290986,
      "precision": 0.717958484098267,
      "recall": 0.9951168008446615,
      "f1": 0.8341169312461972,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.2954318771194893,
      "false_negative_rate": 0.0048831991553385246,
      "confusion_matrix": [
        [
          7064,
          2962
        ],
        [
          37,
          7540
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 2962,
      "phishing_missed": 37,
      "escalated_count": 10502,
      "total_escalation_percentage": 59.66028517866273
    },
    {
      "target_recall": 0.999,
      "threshold": 0.007059391114344451,
      "precision": 0.4724753463987018,
      "recall": 0.9990761515111521,
      "f1": 0.6415526081613627,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.8430081787352882,
      "false_negative_rate": 0.000923848488847829,
      "confusion_matrix": [
        [
          1574,
          8452
        ],
        [
          7,
          7570
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 8452,
      "phishing_missed": 7,
      "escalated_count": 16022,
      "total_escalation_percentage": 91.0185763790263
    }
  ],
  "high_candidates": [
    {
      "target_precision": 0.95,
      "attainable": true,
      "threshold": 0.0628318619025573,
      "precision": 0.950063211125158,
      "recall": 0.9918173419559192,
      "f1": 0.9704913798669852,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.03939756632754837,
      "false_negative_rate": 0.008182658044080771,
      "confusion_matrix": [
        [
          9631,
          395
        ],
        [
          62,
          7515
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 395,
      "phishing_missed": 62,
      "escalated_count": 7910,
      "total_escalation_percentage": 44.93552235414418
    },
    {
      "target_precision": 0.975,
      "attainable": true,
      "threshold": 0.11175560593985635,
      "precision": 0.9750649350649351,
      "recall": 0.9908934934670715,
      "f1": 0.9829154938796885,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.019150209455415918,
      "false_negative_rate": 0.0091065065329286,
      "confusion_matrix": [
        [
          9834,
          192
        ],
        [
          69,
          7508
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 192,
      "phishing_missed": 69,
      "escalated_count": 7700,
      "total_escalation_percentage": 43.74254388456513
    },
    {
      "target_precision": 0.99,
      "attainable": true,
      "threshold": 0.35677388078800293,
      "precision": 0.9900859220092532,
      "recall": 0.988517883067177,
      "f1": 0.9893012812045965,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.007480550568521843,
      "false_negative_rate": 0.011482116932823017,
      "confusion_matrix": [
        [
          9951,
          75
        ],
        [
          87,
          7490
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 75,
      "phishing_missed": 87,
      "escalated_count": 7565,
      "total_escalation_percentage": 42.97562915412146
    },
    {
      "target_precision": 0.995,
      "attainable": true,
      "threshold": 0.4164841695074944,
      "precision": 0.9953438871890382,
      "recall": 0.9874620562227795,
      "f1": 0.9913873062143899,
      "roc_auc": 0.9963094173441253,
      "pr_auc": 0.9972152267232703,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.0034909235986435266,
      "false_negative_rate": 0.012537943777220536,
      "confusion_matrix": [
        [
          9991,
          35
        ],
        [
          95,
          7482
        ]
      ],
      "brier_score": 0.0075805965335689115,
      "benign_escalated": 35,
      "phishing_missed": 95,
      "escalated_count": 7517,
      "total_escalation_percentage": 42.70294836107482
    }
  ],
  "medium_operating_point": {
    "threshold": 0.009999999999999995,
    "precision": 0.5630496348189,
    "recall": 0.9970964761779069,
    "f1": 0.719695165515599,
    "roc_auc": 0.9963094173441253,
    "pr_auc": 0.9972152267232703,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.5847795731099142,
    "false_negative_rate": 0.002903523822093177,
    "confusion_matrix": [
      [
        4163,
        5863
      ],
      [
        22,
        7555
      ]
    ],
    "brier_score": 0.0075805965335689115,
    "benign_escalated": 5863,
    "phishing_missed": 22,
    "escalated_count": 13418,
    "total_escalation_percentage": 76.2256433562461
  },
  "high_operating_point": {
    "threshold": 0.95,
    "precision": 0.9998586572438163,
    "recall": 0.933614887158506,
    "f1": 0.9656019656019657,
    "roc_auc": 0.9963094173441253,
    "pr_auc": 0.9972152267232703,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 9.974067424695791e-05,
    "false_negative_rate": 0.066385112841494,
    "confusion_matrix": [
      [
        10025,
        1
      ],
      [
        503,
        7074
      ]
    ],
    "brier_score": 0.0075805965335689115,
    "benign_escalated": 1,
    "phishing_missed": 503,
    "escalated_count": 7075,
    "total_escalation_percentage": 40.19201272510367
  },
  "method": {
    "medium": "99.5% empirical recall frontier, rounded down to .001 with validation numerical clearance. Report 99/99.5/99.9 tradeoffs. Workload is disclosed, not tuned to external results.",
    "high": "Empirical precision >=99.5%, conservative score at least .95, rounded up .001, gap>=.001; fall back to attainable 99% only if 99.5% unavailable."
  },
  "validation_scope": "decision subset only; not external or reference test",
  "reason": "Ordered rounded validation-supported pair"
}
```

## Representation stress BEFORE external evaluation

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

## INTERNAL_REFERENCE_TEST (not pristine external benchmark)

```json
{
  "role": "INTERNAL_REFERENCE_TEST; V1 allocation previously observed",
  "evaluation_count": 1,
  "binary_at_0_5": {
    "threshold": 0.5,
    "precision": 0.996899015774572,
    "recall": 0.9830485940304461,
    "f1": 0.9899253606453124,
    "roc_auc": 0.9948036945137958,
    "pr_auc": 0.9964152282105938,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.0022833316787451603,
    "false_negative_rate": 0.016951405969553947,
    "confusion_matrix": [
      [
        20100,
        46
      ],
      [
        255,
        14788
      ]
    ],
    "brier_score": 0.007996397181549049
  },
  "medium_operating_point": {
    "threshold": 0.009999999999999995,
    "precision": 0.5630356337392873,
    "recall": 0.9957455294821511,
    "f1": 0.7193315244795544,
    "roc_auc": 0.9948036945137958,
    "pr_auc": 0.9964152282105938,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.5770376253350541,
    "false_negative_rate": 0.004254470517848833,
    "confusion_matrix": [
      [
        8521,
        11625
      ],
      [
        64,
        14979
      ]
    ],
    "brier_score": 0.007996397181549049,
    "benign_escalated": 11625,
    "phishing_missed": 64,
    "escalated_count": 26604,
    "total_escalation_percentage": 75.60317144562221
  },
  "high_operating_point": {
    "threshold": 0.95,
    "precision": 0.9999290931007587,
    "recall": 0.9374459881672539,
    "f1": 0.9676799560831675,
    "roc_auc": 0.9948036945137958,
    "pr_auc": 0.9964152282105938,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 4.963764519011218e-05,
    "false_negative_rate": 0.06255401183274613,
    "confusion_matrix": [
      [
        20145,
        1
      ],
      [
        941,
        14102
      ]
    ],
    "brier_score": 0.007996397181549049,
    "benign_escalated": 1,
    "phishing_missed": 941,
    "escalated_count": 14103,
    "total_escalation_percentage": 40.077865241979026
  }
}
```

## Previously observed DEVELOPMENT EXTERNAL STRESS SETS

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

## Source score distributions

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

## Conditional ONNX export

```json
{
  "status": "NOT_EXPORTED_DEVELOPMENT_HOLD",
  "parity": null
}
```

## V1 preservation

```json
{
  "frozen_at_utc": "2026-10-03T12:16:54.953219+00:00",
  "before": {
    "artifacts/phishsense_url_v1.onnx": "c890ec2b5b325034c9d02b26e5fdf0e8e95887a886145d0172a20aa7f4554d6e",
    "artifacts/feature_schema.json": "2173a592a8eae96e47e4f1ba8bfbbbb0a1735276c1b53fd433c81dcdb614796c",
    "artifacts/model_metadata.json": "7ba89f4fd843e5f711e6b3a9f22fca42d1029ab6ce4dded30d1b838dd51b9899",
    "artifacts/phishsense_url_v1.joblib": "4b3cc14184962937c87ec9da3c1e13baccc2a4b40f4c378cb4205588cf8382d6",
    "reports/URL_ML_V1_REPORT.md": "1177cefe7f869aa0a7875daf702f7b9f4d82895b2eb3ceebf086e9e0e8b99bff",
    "reports/THRESHOLD_AUDIT_V1.md": "cd4141b6690c6b206a40f09456e88f116b9e1adfbf81cb0e16475938a34c419b",
    "reports/EXTERNAL_GENERALIZATION_V1.md": "ef26bbc123cd359834da438618315ea69c9b2294982bd1bdf675ef46adbf45db",
    "reports/final_test_metrics.json": "3a9c071c09c2568a3014e720723e9297cc3985f08c7d7f7169fd80b4b91f3487",
    "reports/test_lock.json": "9e39b1983f7c4b8ffed7b5365e13b83f346e7a676a08334e40162ab5e2782510"
  },
  "after": {
    "artifacts/phishsense_url_v1.onnx": "c890ec2b5b325034c9d02b26e5fdf0e8e95887a886145d0172a20aa7f4554d6e",
    "artifacts/feature_schema.json": "2173a592a8eae96e47e4f1ba8bfbbbb0a1735276c1b53fd433c81dcdb614796c",
    "artifacts/model_metadata.json": "7ba89f4fd843e5f711e6b3a9f22fca42d1029ab6ce4dded30d1b838dd51b9899",
    "artifacts/phishsense_url_v1.joblib": "4b3cc14184962937c87ec9da3c1e13baccc2a4b40f4c378cb4205588cf8382d6",
    "reports/URL_ML_V1_REPORT.md": "1177cefe7f869aa0a7875daf702f7b9f4d82895b2eb3ceebf086e9e0e8b99bff",
    "reports/THRESHOLD_AUDIT_V1.md": "cd4141b6690c6b206a40f09456e88f116b9e1adfbf81cb0e16475938a34c419b",
    "reports/EXTERNAL_GENERALIZATION_V1.md": "ef26bbc123cd359834da438618315ea69c9b2294982bd1bdf675ef46adbf45db",
    "reports/final_test_metrics.json": "3a9c071c09c2568a3014e720723e9297cc3985f08c7d7f7169fd80b4b91f3487",
    "reports/test_lock.json": "9e39b1983f7c4b8ffed7b5365e13b83f346e7a676a08334e40162ab5e2782510"
  },
  "all_preserved": true
}
```

## Limitations

Tranco is a popular-domain proxy, not ground-truth benign. Its root-only inputs do not validate legitimate deep links. PhiUSIIL still has class/source imbalances beyond formatting.
Threshold recall/precision targets are empirical, not population guarantees. MEDIUM 99.5% is the declared workload compromise; all higher/lower target tradeoffs are recorded.
No reference/external results were used to revise C, calibration, definitions or thresholds. A development HOLD is reported honestly; ONNX is exported only after the declared development gates pass.
ONNX raw numerical overshoot is reported; only inference API return values may be clipped. No Android latency or production generalization is claimed.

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
