# PhishSense URL ML V4 development investigation

**V4_DEVELOPMENT_PASS_FRESH_EXTERNAL_REQUIRED**. Android remains HOLD. No ONNX export or fresh external collection in this task.

110 preexisting model/schema/metadata/report/prediction/source/test files and TRAIN/VALIDATION CSV bytes were frozen before investigation and verified unchanged. Historical reference report bytes are hashed opaquely for preservation, not used in selection. Reference CSV/predictions remain unopened until the conditional final freeze stage. Full V3 schema extraction and normalization are unchanged; reduced sets merely select columns. No new features, synthetic labeled data, source weighting or model family changes.

Source separation is measured within label, correcting the label/source mixture limitation of the generic V3 source classifier. Fractional multi-source weighting exactly reuses V3 TRAIN-only weights. TRAIN-only unweighted scaling and Logistic Regression use the same fitting parameters; A0 uses the exact saved V3 model and reproduces its score cache bit-for-bit.

## Feature decision

```json
{
  "selected_feature_candidate": {
    "name": "A6_MINUS_HOST_STRUCTURE_GROUP",
    "stage": "group",
    "removed_features": [
      "hostname_dot_count",
      "hostname_hyphen_count",
      "hostname_digit_count",
      "subdomain_depth",
      "has_ip_hostname",
      "has_punycode",
      "has_explicit_port"
    ],
    "feature_count": 30,
    "C": 0.3,
    "pooled": {
      "threshold": 0.5,
      "precision": 0.9765477185726229,
      "recall": 0.8758830261651999,
      "f1": 0.9234802147047809,
      "roc_auc": 0.9837689587989097,
      "pr_auc": 0.9842558290119185,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.015078220034512998,
      "false_negative_rate": 0.12411697383480011,
      "confusion_matrix": [
        [
          34816,
          533
        ],
        [
          3145,
          22194
        ]
      ],
      "brier_score": 0.04235755243717911
    },
    "frontier": {
      "feasible_medium_exists": true,
      "feasible_point_count": 68,
      "feasible_min_infimum": 0.16541118066371796,
      "feasible_max_inclusive": 0.17117494613716275,
      "selected_medium": {
        "threshold": 0.1665,
        "score_boundary": 0.1665078360372909,
        "interval_lower_open": 0.16645551580067866,
        "interval_upper_closed": 0.1665078360372909,
        "source_rates": {
          "phiusiil_phishing": 0.9667045530520826,
          "phiusiil_benign": 0.04513087462554633,
          "phishtank_phishing": 0.9516204352292893,
          "tranco_benign_proxy": 0.09942613105565194
        },
        "min_phishing_recall": 0.9516204352292893,
        "max_benign_proxy_escalation": 0.09942613105565194,
        "benign_proxy_count": 2409,
        "backend_count": 26764,
        "backend_percentage": 44.10097548114948,
        "pooled_recall": 0.9611665811594775,
        "precision": 0.9099910327305335
      },
      "phishtank_95_recall_point": {
        "threshold": 0.171,
        "score_boundary": 0.17117494613716275,
        "interval_lower_open": 0.17096148574083034,
        "interval_upper_closed": 0.17117494613716275,
        "source_rates": {
          "phiusiil_phishing": 0.9657016781440129,
          "phiusiil_benign": 0.04346117959043363,
          "phishtank_phishing": 0.9500326888951154,
          "tranco_benign_proxy": 0.09602295475777392
        },
        "min_phishing_recall": 0.9500326888951154,
        "max_benign_proxy_escalation": 0.09602295475777392,
        "benign_proxy_count": 2324,
        "backend_count": 26647,
        "backend_percentage": 43.908186132349066,
        "pooled_recall": 0.9599037057500296,
        "precision": 0.9127856794385859
      },
      "unique_operating_points": 21747
    },
    "source_classifiers": {
      "phishing": {
        "roc_auc": 0.722902323085753,
        "accuracy": 0.6569059341798393,
        "macro_f1": 0.6375552031844806,
        "fit_count": 13437,
        "decision_count": 11577,
        "fit_source_counts": [
          6823,
          6614
        ],
        "decision_source_counts": [
          7809,
          3768
        ],
        "ambiguous_rows_excluded": 325,
        "domain_overlap": 0,
        "target": "source_b_not_phishing"
      },
      "benign": {
        "roc_auc": 0.9999383441831866,
        "accuracy": 0.9988149105796165,
        "macro_f1": 0.9987847192569008,
        "fit_count": 16785,
        "decision_count": 18564,
        "fit_source_counts": [
          9629,
          7156
        ],
        "decision_source_counts": [
          10734,
          7830
        ],
        "ambiguous_rows_excluded": 0,
        "domain_overlap": 0,
        "target": "source_b_not_phishing"
      }
    },
    "source_separability_improved": {
      "phishing": true,
      "benign": false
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
    "acceptable_feature_set": true
  },
  "top8_pair_candidates": [
    "subdomain_depth",
    "hostname_dot_count",
    "dot_count",
    "hostname_to_url_length_ratio",
    "repeated_character_run_max",
    "hostname_length",
    "special_char_ratio",
    "url_length"
  ],
  "group_feasible_candidates": [
    "A5_MINUS_GLOBAL_LEXICAL_COUNT_GROUP",
    "A6_MINUS_HOST_STRUCTURE_GROUP"
  ]
}
```

## C grid after feature selection

```json
[
  {
    "C": 0.03,
    "pooled_full_validation": {
      "threshold": 0.5,
      "precision": 0.9782294489611563,
      "recall": 0.8547298630569478,
      "f1": 0.9123191305629857,
      "roc_auc": 0.9814419244570344,
      "pr_auc": 0.9816112913125218,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.013635463520891681,
      "false_negative_rate": 0.1452701369430522,
      "confusion_matrix": [
        [
          34867,
          482
        ],
        [
          3681,
          21658
        ]
      ],
      "brier_score": 0.0480405327396865
    },
    "full_validation_frontier": {
      "feasible_medium_exists": false,
      "feasible_point_count": 0,
      "feasible_min_infimum": null,
      "feasible_max_inclusive": null,
      "selected_medium": null,
      "phishtank_95_recall_point": {
        "threshold": 0.15283,
        "score_boundary": 0.15284302114457554,
        "interval_lower_open": 0.15282260709147846,
        "interval_upper_closed": 0.15284302114457554,
        "source_rates": {
          "phiusiil_phishing": 0.9689777361770409,
          "phiusiil_benign": 0.06816284437460099,
          "phishtank_phishing": 0.9500326888951154,
          "tranco_benign_proxy": 0.12718537301481384
        },
        "min_phishing_recall": 0.9500326888951154,
        "max_benign_proxy_escalation": 0.12718537301481384,
        "benign_proxy_count": 3294,
        "backend_count": 27660,
        "backend_percentage": 45.57737938307408,
        "pooled_recall": 0.9616006945814752,
        "precision": 0.8809110629067245
      },
      "unique_operating_points": 23173
    },
    "decision_pair": {
      "medium": null,
      "high": null,
      "frontier": {
        "feasible_medium_exists": false,
        "feasible_point_count": 0,
        "feasible_min_infimum": null,
        "feasible_max_inclusive": null,
        "selected_medium": null,
        "phishtank_95_recall_point": {
          "threshold": 0.1809,
          "score_boundary": 0.18093319792695747,
          "interval_lower_open": 0.18089802864336807,
          "interval_upper_closed": 0.18093319792695747,
          "source_rates": {
            "phiusiil_phishing": 0.9655516724912631,
            "phiusiil_benign": 0.05030743432084964,
            "phishtank_phishing": 0.9506421556283052,
            "tranco_benign_proxy": 0.10268199233716475
          },
          "min_phishing_recall": 0.9506421556283052,
          "max_benign_proxy_escalation": 0.10268199233716475,
          "benign_proxy_count": 1344,
          "backend_count": 12668,
          "backend_percentage": 41.74795676245716,
          "pooled_recall": 0.9612903225806452,
          "precision": 0.8939059046416167
        },
        "unique_operating_points": 12472
      },
      "supported": false
    },
    "development_pair_gate": false,
    "original_extra_full_high_gate_result": false
  },
  {
    "C": 0.1,
    "pooled_full_validation": {
      "threshold": 0.5,
      "precision": 0.9778311965811965,
      "recall": 0.8668850388728837,
      "f1": 0.9190218187143067,
      "roc_auc": 0.9832748503993729,
      "pr_auc": 0.9836518211311889,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.014088093015361113,
      "false_negative_rate": 0.1331149611271163,
      "confusion_matrix": [
        [
          34851,
          498
        ],
        [
          3373,
          21966
        ]
      ],
      "brier_score": 0.04422086756448447
    },
    "full_validation_frontier": {
      "feasible_medium_exists": false,
      "feasible_point_count": 0,
      "feasible_min_infimum": null,
      "feasible_max_inclusive": null,
      "selected_medium": null,
      "phishtank_95_recall_point": {
        "threshold": 0.16076,
        "score_boundary": 0.1607604314545314,
        "interval_lower_open": 0.1607523643430743,
        "interval_upper_closed": 0.1607604314545314,
        "source_rates": {
          "phiusiil_phishing": 0.9669719863609012,
          "phiusiil_benign": 0.051023915925944116,
          "phishtank_phishing": 0.9500326888951154,
          "tranco_benign_proxy": 0.10736687575070065
        },
        "min_phishing_recall": 0.9500326888951154,
        "max_benign_proxy_escalation": 0.10736687575070065,
        "benign_proxy_count": 2648,
        "backend_count": 26988,
        "backend_percentage": 44.470076456630636,
        "pooled_recall": 0.9605746083112988,
        "precision": 0.9018823180672891
      },
      "unique_operating_points": 22453
    },
    "decision_pair": {
      "medium": {
        "threshold": 0.17,
        "score_boundary": 0.17001225926908825,
        "interval_lower_open": 0.16997228331788813,
        "interval_upper_closed": 0.17001225926908825,
        "source_rates": {
          "phiusiil_phishing": 0.9660509236145781,
          "phiusiil_benign": 0.04676728153530837,
          "phishtank_phishing": 0.9534122387307983,
          "tranco_benign_proxy": 0.09987228607918264
        },
        "min_phishing_recall": 0.9534122387307983,
        "max_benign_proxy_escalation": 0.09987228607918264,
        "benign_proxy_count": 1284,
        "backend_count": 12621,
        "backend_percentage": 41.593066174532034,
        "pooled_recall": 0.9623938879456706,
        "precision": 0.8982647967672927
      },
      "high": {
        "threshold": 0.6645,
        "precision": 0.9900037023324695,
        "recall": 0.9079796264855687,
        "count": 10804
      },
      "frontier": {
        "feasible_medium_exists": true,
        "feasible_point_count": 75,
        "feasible_min_infimum": 0.1692425677048002,
        "feasible_max_inclusive": 0.17861054988853237,
        "selected_medium": {
          "threshold": 0.17,
          "score_boundary": 0.17001225926908825,
          "interval_lower_open": 0.16997228331788813,
          "interval_upper_closed": 0.17001225926908825,
          "source_rates": {
            "phiusiil_phishing": 0.9660509236145781,
            "phiusiil_benign": 0.04676728153530837,
            "phishtank_phishing": 0.9534122387307983,
            "tranco_benign_proxy": 0.09987228607918264
          },
          "min_phishing_recall": 0.9534122387307983,
          "max_benign_proxy_escalation": 0.09987228607918264,
          "benign_proxy_count": 1284,
          "backend_count": 12621,
          "backend_percentage": 41.593066174532034,
          "pooled_recall": 0.9623938879456706,
          "precision": 0.8982647967672927
        },
        "phishtank_95_recall_point": {
          "threshold": 0.17861,
          "score_boundary": 0.17861054988853237,
          "interval_lower_open": 0.17860795233549684,
          "interval_upper_closed": 0.17861054988853237,
          "source_rates": {
            "phiusiil_phishing": 0.9646779830254618,
            "phiusiil_benign": 0.043692938326812,
            "phishtank_phishing": 0.9501385041551247,
            "tranco_benign_proxy": 0.09272030651340996
          },
          "min_phishing_recall": 0.9501385041551247,
          "max_benign_proxy_escalation": 0.09272030651340996,
          "benign_proxy_count": 1195,
          "backend_count": 12508,
          "backend_percentage": 41.220669654626946,
          "pooled_recall": 0.9603565365025467,
          "precision": 0.9044611448672849
        },
        "unique_operating_points": 12095
      },
      "supported": true
    },
    "development_pair_gate": false,
    "original_extra_full_high_gate_result": false
  },
  {
    "C": 0.3,
    "pooled_full_validation": {
      "threshold": 0.5,
      "precision": 0.9765477185726229,
      "recall": 0.8758830261651999,
      "f1": 0.9234802147047809,
      "roc_auc": 0.9837689587989097,
      "pr_auc": 0.9842558290119185,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.015078220034512998,
      "false_negative_rate": 0.12411697383480011,
      "confusion_matrix": [
        [
          34816,
          533
        ],
        [
          3145,
          22194
        ]
      ],
      "brier_score": 0.04235755243717911
    },
    "full_validation_frontier": {
      "feasible_medium_exists": true,
      "feasible_point_count": 68,
      "feasible_min_infimum": 0.16541118066371796,
      "feasible_max_inclusive": 0.17117494613716275,
      "selected_medium": {
        "threshold": 0.1665,
        "score_boundary": 0.1665078360372909,
        "interval_lower_open": 0.16645551580067866,
        "interval_upper_closed": 0.1665078360372909,
        "source_rates": {
          "phiusiil_phishing": 0.9667045530520826,
          "phiusiil_benign": 0.04513087462554633,
          "phishtank_phishing": 0.9516204352292893,
          "tranco_benign_proxy": 0.09942613105565194
        },
        "min_phishing_recall": 0.9516204352292893,
        "max_benign_proxy_escalation": 0.09942613105565194,
        "benign_proxy_count": 2409,
        "backend_count": 26764,
        "backend_percentage": 44.10097548114948,
        "pooled_recall": 0.9611665811594775,
        "precision": 0.9099910327305335
      },
      "phishtank_95_recall_point": {
        "threshold": 0.171,
        "score_boundary": 0.17117494613716275,
        "interval_lower_open": 0.17096148574083034,
        "interval_upper_closed": 0.17117494613716275,
        "source_rates": {
          "phiusiil_phishing": 0.9657016781440129,
          "phiusiil_benign": 0.04346117959043363,
          "phishtank_phishing": 0.9500326888951154,
          "tranco_benign_proxy": 0.09602295475777392
        },
        "min_phishing_recall": 0.9500326888951154,
        "max_benign_proxy_escalation": 0.09602295475777392,
        "benign_proxy_count": 2324,
        "backend_count": 26647,
        "backend_percentage": 43.908186132349066,
        "pooled_recall": 0.9599037057500296,
        "precision": 0.9127856794385859
      },
      "unique_operating_points": 21747
    },
    "decision_pair": {
      "medium": {
        "threshold": 0.16354,
        "score_boundary": 0.1635646116464103,
        "interval_lower_open": 0.1635061973957817,
        "interval_upper_closed": 0.1635646116464103,
        "source_rates": {
          "phiusiil_phishing": 0.967174238642037,
          "phiusiil_benign": 0.04490404322712875,
          "phishtank_phishing": 0.9531604129942081,
          "tranco_benign_proxy": 0.09974457215836526
        },
        "min_phishing_recall": 0.9531604129942081,
        "max_benign_proxy_escalation": 0.09974457215836526,
        "benign_proxy_count": 1263,
        "backend_count": 12608,
        "backend_percentage": 41.55022409702083,
        "pooled_recall": 0.9630730050933786,
        "precision": 0.8998255076142132
      },
      "high": {
        "threshold": 0.672164,
        "precision": 0.9900424119491057,
        "recall": 0.9115449915110356,
        "count": 10846
      },
      "frontier": {
        "feasible_medium_exists": true,
        "feasible_point_count": 93,
        "feasible_min_infimum": 0.16273956808230122,
        "feasible_max_inclusive": 0.17727955068024961,
        "selected_medium": {
          "threshold": 0.16354,
          "score_boundary": 0.1635646116464103,
          "interval_lower_open": 0.1635061973957817,
          "interval_upper_closed": 0.1635646116464103,
          "source_rates": {
            "phiusiil_phishing": 0.967174238642037,
            "phiusiil_benign": 0.04490404322712875,
            "phishtank_phishing": 0.9531604129942081,
            "tranco_benign_proxy": 0.09974457215836526
          },
          "min_phishing_recall": 0.9531604129942081,
          "max_benign_proxy_escalation": 0.09974457215836526,
          "benign_proxy_count": 1263,
          "backend_count": 12608,
          "backend_percentage": 41.55022409702083,
          "pooled_recall": 0.9630730050933786,
          "precision": 0.8998255076142132
        },
        "phishtank_95_recall_point": {
          "threshold": 0.177,
          "score_boundary": 0.17727955068024961,
          "interval_lower_open": 0.1769935535982455,
          "interval_upper_closed": 0.17727955068024961,
          "source_rates": {
            "phiusiil_phishing": 0.9655516724912631,
            "phiusiil_benign": 0.04155021427240544,
            "phishtank_phishing": 0.9501385041551247,
            "tranco_benign_proxy": 0.09029374201787994
          },
          "min_phishing_recall": 0.9501385041551247,
          "max_benign_proxy_escalation": 0.09029374201787994,
          "benign_proxy_count": 1153,
          "backend_count": 12473,
          "backend_percentage": 41.10532559978908,
          "pooled_recall": 0.9609507640067911,
          "precision": 0.9075603303134772
        },
        "unique_operating_points": 11726
      },
      "supported": true
    },
    "development_pair_gate": false,
    "original_extra_full_high_gate_result": false
  },
  {
    "C": 1.0,
    "pooled_full_validation": {
      "threshold": 0.5,
      "precision": 0.9758293631714673,
      "recall": 0.8810923872291724,
      "f1": 0.926044215853001,
      "roc_auc": 0.9838754460323412,
      "pr_auc": 0.9844411225670378,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.015644006902599792,
      "false_negative_rate": 0.11890761277082758,
      "confusion_matrix": [
        [
          34796,
          553
        ],
        [
          3013,
          22326
        ]
      ],
      "brier_score": 0.04151143223832528
    },
    "full_validation_frontier": {
      "feasible_medium_exists": true,
      "feasible_point_count": 120,
      "feasible_min_infimum": 0.16222539619971682,
      "feasible_max_inclusive": 0.17376174009813167,
      "selected_medium": {
        "threshold": 0.1629,
        "score_boundary": 0.16296701157310073,
        "interval_lower_open": 0.16287202429636205,
        "interval_upper_closed": 0.16296701157310073,
        "source_rates": {
          "phiusiil_phishing": 0.9670388446881059,
          "phiusiil_benign": 0.043362962235427,
          "phishtank_phishing": 0.951994022602036,
          "tranco_benign_proxy": 0.09975977579073803
        },
        "min_phishing_recall": 0.951994022602036,
        "max_benign_proxy_escalation": 0.09975977579073803,
        "benign_proxy_count": 2378,
        "backend_count": 26742,
        "backend_percentage": 44.06472449248616,
        "pooled_recall": 0.9615217648683847,
        "precision": 0.9110762097075761
      },
      "phishtank_95_recall_point": {
        "threshold": 0.1737,
        "score_boundary": 0.17376174009813167,
        "interval_lower_open": 0.17355625435430916,
        "interval_upper_closed": 0.17376174009813167,
        "source_rates": {
          "phiusiil_phishing": 0.9657016781440129,
          "phiusiil_benign": 0.04061287629524137,
          "phishtank_phishing": 0.9500326888951154,
          "tranco_benign_proxy": 0.09121847057253436
        },
        "min_phishing_recall": 0.9500326888951154,
        "max_benign_proxy_escalation": 0.09121847057253436,
        "benign_proxy_count": 2194,
        "backend_count": 26517,
        "backend_percentage": 43.69397574479304,
        "pooled_recall": 0.9599037057500296,
        "precision": 0.9172606252592677
      },
      "unique_operating_points": 20834
    },
    "decision_pair": {
      "medium": {
        "threshold": 0.1629,
        "score_boundary": 0.16296701157310073,
        "interval_lower_open": 0.16287202429636205,
        "interval_upper_closed": 0.16296701157310073,
        "source_rates": {
          "phiusiil_phishing": 0.9675486769845232,
          "phiusiil_benign": 0.042947643003540155,
          "phishtank_phishing": 0.9516494585746663,
          "tranco_benign_proxy": 0.09821200510855684
        },
        "min_phishing_recall": 0.9516494585746663,
        "max_benign_proxy_escalation": 0.09821200510855684,
        "benign_proxy_count": 1230,
        "backend_count": 12572,
        "backend_percentage": 41.43158449775903,
        "pooled_recall": 0.9628183361629881,
        "precision": 0.902163538020999
      },
      "high": {
        "threshold": 0.6888,
        "precision": 0.9900405754334194,
        "recall": 0.9113752122241087,
        "count": 10844
      },
      "frontier": {
        "feasible_medium_exists": true,
        "feasible_point_count": 87,
        "feasible_min_infimum": 0.1601551870773828,
        "feasible_max_inclusive": 0.1739464560732916,
        "selected_medium": {
          "threshold": 0.1629,
          "score_boundary": 0.16296701157310073,
          "interval_lower_open": 0.16287202429636205,
          "interval_upper_closed": 0.16296701157310073,
          "source_rates": {
            "phiusiil_phishing": 0.9675486769845232,
            "phiusiil_benign": 0.042947643003540155,
            "phishtank_phishing": 0.9516494585746663,
            "tranco_benign_proxy": 0.09821200510855684
          },
          "min_phishing_recall": 0.9516494585746663,
          "max_benign_proxy_escalation": 0.09821200510855684,
          "benign_proxy_count": 1230,
          "backend_count": 12572,
          "backend_percentage": 41.43158449775903,
          "pooled_recall": 0.9628183361629881,
          "precision": 0.902163538020999
        },
        "phishtank_95_recall_point": {
          "threshold": 0.1739,
          "score_boundary": 0.1739464560732916,
          "interval_lower_open": 0.1737841472582934,
          "interval_upper_closed": 0.1739464560732916,
          "source_rates": {
            "phiusiil_phishing": 0.9660509236145781,
            "phiusiil_benign": 0.04005962362586175,
            "phishtank_phishing": 0.9501385041551247,
            "tranco_benign_proxy": 0.09003831417624521
          },
          "min_phishing_recall": 0.9501385041551247,
          "max_benign_proxy_escalation": 0.09003831417624521,
          "benign_proxy_count": 1135,
          "backend_count": 12459,
          "backend_percentage": 41.05918797785394,
          "pooled_recall": 0.9612903225806452,
          "precision": 0.9089011959226262
        },
        "unique_operating_points": 11300
      },
      "supported": true
    },
    "development_pair_gate": true,
    "original_extra_full_high_gate_result": false
  }
]
```

## Calibration and final validation

```json
{
  "full_validation": {
    "pooled_at_0_5": {
      "threshold": 0.5,
      "precision": 0.9758293631714673,
      "recall": 0.8810923872291724,
      "f1": 0.926044215853001,
      "roc_auc": 0.9838754460323412,
      "pr_auc": 0.9844411225670378,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.015644006902599792,
      "false_negative_rate": 0.11890761277082758,
      "confusion_matrix": [
        [
          34796,
          553
        ],
        [
          3013,
          22326
        ]
      ],
      "brier_score": 0.04151143223832528
    },
    "per_source": {
      "phiusiil_phishing": {
        "count": 14957,
        "score_percentiles": {
          "min": 1.3371826370691018e-23,
          "p01": 0.02575977315265901,
          "p05": 0.3396458592745911,
          "p10": 0.7803849139040798,
          "p25": 0.999943779499155,
          "p50": 0.9999990077841876,
          "p75": 0.9999999999433855,
          "p90": 1.0,
          "p95": 1.0,
          "p99": 1.0,
          "max": 1.0
        },
        "raw_binary_at_0_5_positive_rate": 0.9301999063983419,
        "recall_at_0_5": 0.9301999063983419,
        "FPR_at_0_5": null,
        "brier": 0.0503613937580374,
        "escalation_rate": 0.9670388446881059,
        "high_alert_rate": 0.9101424082369459,
        "bands": {
          "LOW": 493,
          "MEDIUM": 851,
          "HIGH": 13613
        },
        "label_semantics": "SOURCE_PROVIDED_LABEL"
      },
      "phiusiil_benign": {
        "count": 20363,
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
        },
        "raw_binary_at_0_5_positive_rate": 0.012228060698325395,
        "recall_at_0_5": null,
        "FPR_at_0_5": 0.012228060698325395,
        "brier": 0.010314671713565534,
        "escalation_rate": 0.043362962235427,
        "high_alert_rate": 0.0049599764278347985,
        "bands": {
          "LOW": 19480,
          "MEDIUM": 782,
          "HIGH": 101
        },
        "label_semantics": "SOURCE_PROVIDED_LABEL"
      },
      "phishtank_phishing": {
        "count": 10707,
        "score_percentiles": {
          "min": 2.6305748464460342e-11,
          "p01": 0.022685289174893854,
          "p05": 0.17376174009813167,
          "p10": 0.34554969697875154,
          "p25": 0.5917078429062195,
          "p50": 0.995104451939291,
          "p75": 0.9999999999446152,
          "p90": 1.0,
          "p95": 1.0,
          "p99": 1.0,
          "max": 1.0
        },
        "raw_binary_at_0_5_positive_rate": 0.8096572335855048,
        "recall_at_0_5": 0.8096572335855048,
        "FPR_at_0_5": null,
        "brier": 0.1235911827694895,
        "escalation_rate": 0.951994022602036,
        "high_alert_rate": 0.6949659101522369,
        "bands": {
          "LOW": 514,
          "MEDIUM": 2752,
          "HIGH": 7441
        },
        "label_semantics": "SOURCE_PROVIDED_LABEL"
      },
      "tranco_benign_proxy": {
        "count": 14986,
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
        },
        "raw_binary_at_0_5_positive_rate": 0.020285599893233686,
        "recall_at_0_5": null,
        "FPR_at_0_5": null,
        "brier": 0.018663777158288625,
        "escalation_rate": 0.09975977579073803,
        "high_alert_rate": 0.008541305218203657,
        "bands": {
          "LOW": 13491,
          "MEDIUM": 1367,
          "HIGH": 128
        },
        "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth"
      }
    },
    "medium_threshold": 0.1629,
    "high_threshold": 0.6888,
    "reliability": {
      "ece_10_equal_width": 0.027687626270451363,
      "bins": [
        {
          "lower": 0.0,
          "upper": 0.1,
          "count": 31824,
          "mean_score": 0.027755523700340082,
          "observed_phishing_fraction": 0.020864756158873805
        },
        {
          "lower": 0.1,
          "upper": 0.2,
          "count": 2796,
          "mean_score": 0.13968784722629693,
          "observed_phishing_fraction": 0.18311874105865522
        },
        {
          "lower": 0.2,
          "upper": 0.3,
          "count": 1072,
          "mean_score": 0.24400633147797263,
          "observed_phishing_fraction": 0.27798507462686567
        },
        {
          "lower": 0.3,
          "upper": 0.4,
          "count": 1086,
          "mean_score": 0.35350831987738196,
          "observed_phishing_fraction": 0.6795580110497238
        },
        {
          "lower": 0.4,
          "upper": 0.5,
          "count": 1031,
          "mean_score": 0.4493917460133612,
          "observed_phishing_fraction": 0.7769156159068865
        },
        {
          "lower": 0.5,
          "upper": 0.6,
          "count": 1056,
          "mean_score": 0.5477029775829176,
          "observed_phishing_fraction": 0.8143939393939394
        },
        {
          "lower": 0.6,
          "upper": 0.7,
          "count": 851,
          "mean_score": 0.648590068787388,
          "observed_phishing_fraction": 0.8378378378378378
        },
        {
          "lower": 0.7,
          "upper": 0.8,
          "count": 735,
          "mean_score": 0.7470846656722211,
          "observed_phishing_fraction": 0.8789115646258503
        },
        {
          "lower": 0.8,
          "upper": 0.9,
          "count": 841,
          "mean_score": 0.8551192006016998,
          "observed_phishing_fraction": 0.9215219976218787
        },
        {
          "lower": 0.9,
          "upper": 1.0,
          "count": 19396,
          "mean_score": 0.9958766353671894,
          "observed_phishing_fraction": 0.9967003505877501
        }
      ],
      "saturation_fraction": 0.185506195623517,
      "exact_zero_count": 0,
      "exact_one_count": 3768
    }
  },
  "decision_validation": {
    "pooled_at_0_5": {
      "threshold": 0.5,
      "precision": 0.9748618292030665,
      "recall": 0.9283531409168081,
      "f1": 0.9510392208018088,
      "roc_auc": 0.9860213841968809,
      "pr_auc": 0.9862811327922686,
      "pr_auc_definition": "average_precision (non-interpolated PR area)",
      "false_positive_rate": 0.015190691661279896,
      "false_negative_rate": 0.07164685908319185,
      "confusion_matrix": [
        [
          18282,
          282
        ],
        [
          844,
          10936
        ]
      ],
      "brier_score": 0.028845236572194802
    },
    "per_source": {
      "phiusiil_phishing": {
        "count": 8012,
        "score_percentiles": {
          "min": 1.3371826370691018e-23,
          "p01": 0.02540516017998182,
          "p05": 0.3549068009522182,
          "p10": 0.8311319582557151,
          "p25": 0.9998164318339875,
          "p50": 0.9999989049416453,
          "p75": 0.9999999993357711,
          "p90": 1.0,
          "p95": 1.0,
          "p99": 1.0,
          "max": 1.0
        },
        "raw_binary_at_0_5_positive_rate": 0.9357214178731902,
        "recall_at_0_5": 0.9357214178731902,
        "FPR_at_0_5": null,
        "brier": 0.04779247799014441,
        "escalation_rate": 0.9675486769845232,
        "high_alert_rate": 0.9182476285571642,
        "bands": {
          "LOW": 260,
          "MEDIUM": 395,
          "HIGH": 7357
        },
        "label_semantics": "SOURCE_PROVIDED_LABEL"
      },
      "phiusiil_benign": {
        "count": 10734,
        "score_percentiles": {
          "min": 0.001594582554103603,
          "p01": 0.0036091072818361146,
          "p05": 0.006003367084992714,
          "p10": 0.008253541933589808,
          "p25": 0.014099580810166327,
          "p50": 0.02536647775495267,
          "p75": 0.04346929349909096,
          "p90": 0.07869347934022511,
          "p95": 0.14751993384503256,
          "p99": 0.5289386911679135,
          "max": 0.9676090177058543
        },
        "raw_binary_at_0_5_positive_rate": 0.012483696664803428,
        "recall_at_0_5": null,
        "FPR_at_0_5": 0.012483696664803428,
        "brier": 0.010075354553327405,
        "escalation_rate": 0.042947643003540155,
        "high_alert_rate": 0.004285448108813117,
        "bands": {
          "LOW": 10273,
          "MEDIUM": 415,
          "HIGH": 46
        },
        "label_semantics": "SOURCE_PROVIDED_LABEL"
      },
      "phishtank_phishing": {
        "count": 3971,
        "score_percentiles": {
          "min": 5.585960988862087e-05,
          "p01": 0.025921154224661618,
          "p05": 0.1750739907017899,
          "p10": 0.5765923252419316,
          "p25": 0.9980973819376142,
          "p50": 0.9999999943394102,
          "p75": 1.0,
          "p90": 1.0,
          "p95": 1.0,
          "p99": 1.0,
          "max": 1.0
        },
        "raw_binary_at_0_5_positive_rate": 0.9073281289347771,
        "recall_at_0_5": 0.9073281289347771,
        "FPR_at_0_5": null,
        "brier": 0.06784509366683551,
        "escalation_rate": 0.9516494585746663,
        "high_alert_rate": 0.8889448501636867,
        "bands": {
          "LOW": 192,
          "MEDIUM": 249,
          "HIGH": 3530
        },
        "label_semantics": "SOURCE_PROVIDED_LABEL"
      },
      "tranco_benign_proxy": {
        "count": 7830,
        "score_percentiles": {
          "min": 4.9184753620122885e-05,
          "p01": 0.0008555411583362835,
          "p05": 0.002197713975268111,
          "p10": 0.0035166874089778617,
          "p25": 0.008695205301895317,
          "p50": 0.024325765811218262,
          "p75": 0.0676167583366083,
          "p90": 0.16016433258684282,
          "p95": 0.26967295625440085,
          "p99": 0.6406906343417594,
          "max": 0.9999999995666291
        },
        "raw_binary_at_0_5_positive_rate": 0.018901660280970626,
        "recall_at_0_5": null,
        "FPR_at_0_5": null,
        "brier": 0.01801008653834865,
        "escalation_rate": 0.09821200510855684,
        "high_alert_rate": 0.007918263090676884,
        "bands": {
          "LOW": 7061,
          "MEDIUM": 707,
          "HIGH": 62
        },
        "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth"
      }
    },
    "medium_threshold": 0.1629,
    "high_threshold": 0.6888,
    "reliability": {
      "ece_10_equal_width": 0.007167033331698689,
      "bins": [
        {
          "lower": 0.0,
          "upper": 0.1,
          "count": 16698,
          "mean_score": 0.027634015999211285,
          "observed_phishing_fraction": 0.018924422086477422
        },
        {
          "lower": 0.1,
          "upper": 0.2,
          "count": 1387,
          "mean_score": 0.1398310736668132,
          "observed_phishing_fraction": 0.13987022350396539
        },
        {
          "lower": 0.2,
          "upper": 0.3,
          "count": 506,
          "mean_score": 0.24295032014285936,
          "observed_phishing_fraction": 0.2134387351778656
        },
        {
          "lower": 0.3,
          "upper": 0.4,
          "count": 305,
          "mean_score": 0.35487133678291727,
          "observed_phishing_fraction": 0.3901639344262295
        },
        {
          "lower": 0.4,
          "upper": 0.5,
          "count": 230,
          "mean_score": 0.4458429716359409,
          "observed_phishing_fraction": 0.4652173913043478
        },
        {
          "lower": 0.5,
          "upper": 0.6,
          "count": 211,
          "mean_score": 0.5434108434403476,
          "observed_phishing_fraction": 0.4786729857819905
        },
        {
          "lower": 0.6,
          "upper": 0.7,
          "count": 177,
          "mean_score": 0.6497811408814684,
          "observed_phishing_fraction": 0.6271186440677966
        },
        {
          "lower": 0.7,
          "upper": 0.8,
          "count": 199,
          "mean_score": 0.748999013022426,
          "observed_phishing_fraction": 0.7688442211055276
        },
        {
          "lower": 0.8,
          "upper": 0.9,
          "count": 330,
          "mean_score": 0.8587915328163338,
          "observed_phishing_fraction": 0.9
        },
        {
          "lower": 0.9,
          "upper": 1.0,
          "count": 10301,
          "mean_score": 0.9967365111969911,
          "observed_phishing_fraction": 0.997378895252888
        }
      ],
      "saturation_fraction": 0.2066965462694437,
      "exact_zero_count": 0,
      "exact_one_count": 2321
    }
  },
  "calibration_comparison": {
    "raw_decision_brier": 0.028845236572194802,
    "sigmoid_decision_brier": 0.03296280592389823,
    "sigmoid_parameters": {
      "method": "sigmoid_on_logit",
      "slope": 1.3687842480581265,
      "intercept": 1.3320292555853375,
      "epsilon": 1e-07
    },
    "sigmoid_development_gate": false,
    "adopted": false,
    "rejection_reason": "Decision Brier worsened; no adoption regardless of gate scope."
  },
  "clearance": {
    "medium": 2.797570363793911e-05,
    "high": 8.086636235182798e-05
  },
  "development_gate": true,
  "C": 1.0,
  "calibration_method": "NONE",
  "high_precision_full_validation_diagnostic": 0.9891185554763602,
  "high_precision_decision_gate": 0.9900405754334194,
  "gate_scope_correction": {
    "utc": "2026-10-03T14:02:27.850942+00:00",
    "reason": "User Step 15 explicitly gates HIGH precision on validation decision rows only. The first implementation incorrectly also required full-validation HIGH precision.",
    "change": "Remove only the extra full-validation HIGH gate; retain all four full-validation MEDIUM gates, decision gates, gap and invariance.",
    "no_model_or_feature_or_threshold_changes": true,
    "reference_previously_unopened": true,
    "original_policy_preserved": "v4_original_policy_before_gate_scope_correction.json",
    "full_validation_high_precision": 0.9891185554763602,
    "decision_validation_high_precision": 0.9900405754334194
  }
}
```

## Final decision-selected pair

```json
{
  "medium": {
    "threshold": 0.1629,
    "score_boundary": 0.16296701157310073,
    "interval_lower_open": 0.16287202429636205,
    "interval_upper_closed": 0.16296701157310073,
    "source_rates": {
      "phiusiil_phishing": 0.9675486769845232,
      "phiusiil_benign": 0.042947643003540155,
      "phishtank_phishing": 0.9516494585746663,
      "tranco_benign_proxy": 0.09821200510855684
    },
    "min_phishing_recall": 0.9516494585746663,
    "max_benign_proxy_escalation": 0.09821200510855684,
    "benign_proxy_count": 1230,
    "backend_count": 12572,
    "backend_percentage": 41.43158449775903,
    "pooled_recall": 0.9628183361629881,
    "precision": 0.902163538020999
  },
  "high": {
    "threshold": 0.6888,
    "precision": 0.9900405754334194,
    "recall": 0.9113752122241087,
    "count": 10844
  },
  "frontier": {
    "feasible_medium_exists": true,
    "feasible_point_count": 87,
    "feasible_min_infimum": 0.1601551870773828,
    "feasible_max_inclusive": 0.1739464560732916,
    "selected_medium": {
      "threshold": 0.1629,
      "score_boundary": 0.16296701157310073,
      "interval_lower_open": 0.16287202429636205,
      "interval_upper_closed": 0.16296701157310073,
      "source_rates": {
        "phiusiil_phishing": 0.9675486769845232,
        "phiusiil_benign": 0.042947643003540155,
        "phishtank_phishing": 0.9516494585746663,
        "tranco_benign_proxy": 0.09821200510855684
      },
      "min_phishing_recall": 0.9516494585746663,
      "max_benign_proxy_escalation": 0.09821200510855684,
      "benign_proxy_count": 1230,
      "backend_count": 12572,
      "backend_percentage": 41.43158449775903,
      "pooled_recall": 0.9628183361629881,
      "precision": 0.902163538020999
    },
    "phishtank_95_recall_point": {
      "threshold": 0.1739,
      "score_boundary": 0.1739464560732916,
      "interval_lower_open": 0.1737841472582934,
      "interval_upper_closed": 0.1739464560732916,
      "source_rates": {
        "phiusiil_phishing": 0.9660509236145781,
        "phiusiil_benign": 0.04005962362586175,
        "phishtank_phishing": 0.9501385041551247,
        "tranco_benign_proxy": 0.09003831417624521
      },
      "min_phishing_recall": 0.9501385041551247,
      "max_benign_proxy_escalation": 0.09003831417624521,
      "benign_proxy_count": 1135,
      "backend_count": 12459,
      "backend_percentage": 41.05918797785394,
      "pooled_recall": 0.9612903225806452,
      "precision": 0.9089011959226262
    },
    "unique_operating_points": 11300
  },
  "supported": true
}
```

## Representation invariance

```json
{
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
}
```

Final threshold selection uses only the fixed validation decision rows. The four MEDIUM source gates also pass full validation; HIGH precision is gated on decision rows as specified in Step 15. Full-validation HIGH precision is reported as a diagnostic without retuning. Calibration fits only on the separate validation-fit domains after feature/C selection. Empirical precision/recall are corpus estimates, not population or deployment guarantees.

## Frozen internal reference evaluation exactly once

```json
{
  "pooled_at_0_5": {
    "threshold": 0.5,
    "precision": 0.9815454656314784,
    "recall": 0.9469411764705883,
    "f1": 0.9639328556316241,
    "roc_auc": 0.9898842193098543,
    "pr_auc": 0.9908962564298989,
    "pr_auc_definition": "average_precision (non-interpolated PR area)",
    "false_positive_rate": 0.013028007346189164,
    "false_negative_rate": 0.05305882352941176,
    "confusion_matrix": [
      [
        34394,
        454
      ],
      [
        1353,
        24147
      ]
    ],
    "brier_score": 0.023738668768031504
  },
  "per_source": {
    "phiusiil_phishing": {
      "count": 14288,
      "score_percentiles": {
        "min": 3.384504933065988e-08,
        "p01": 0.03433572538519031,
        "p05": 0.4929370497904919,
        "p10": 0.9529189453796918,
        "p25": 0.9999950826477355,
        "p50": 0.9999994232602065,
        "p75": 0.9999999989074146,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9496080627099664,
      "recall_at_0_5": 0.9496080627099664,
      "FPR_at_0_5": null,
      "brier": 0.03698270870597814,
      "escalation_rate": 0.9741741321388577,
      "high_alert_rate": 0.9388997760358343,
      "bands": {
        "LOW": 369,
        "MEDIUM": 504,
        "HIGH": 13415
      },
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phiusiil_benign": {
      "count": 20116,
      "score_percentiles": {
        "min": 0.0012950109429434515,
        "p01": 0.0036091072818361146,
        "p05": 0.006373017974582789,
        "p10": 0.008253541933589808,
        "p25": 0.014330155924475469,
        "p50": 0.025109635257223397,
        "p75": 0.04281788601605772,
        "p90": 0.07673995579102218,
        "p95": 0.13742842745817818,
        "p99": 0.4926764946437619,
        "max": 0.9974488813138013
      },
      "raw_binary_at_0_5_positive_rate": 0.00994233446013124,
      "recall_at_0_5": null,
      "FPR_at_0_5": 0.00994233446013124,
      "brier": 0.00906488915020198,
      "escalation_rate": 0.041210976337243986,
      "high_alert_rate": 0.004275203817856433,
      "bands": {
        "LOW": 19287,
        "MEDIUM": 743,
        "HIGH": 86
      },
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "phishtank_phishing": {
      "count": 11466,
      "score_percentiles": {
        "min": 0.00021121568515667248,
        "p01": 0.040414269556336646,
        "p05": 0.3832307658454428,
        "p10": 0.9147424382974514,
        "p25": 0.9999397257360313,
        "p50": 0.9999721860071523,
        "p75": 0.9999999999884082,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.9406942264085121,
      "recall_at_0_5": 0.9406942264085121,
      "FPR_at_0_5": null,
      "brier": 0.0437134018236575,
      "escalation_rate": 0.9669457526600383,
      "high_alert_rate": 0.9303157160300017,
      "bands": {
        "LOW": 379,
        "MEDIUM": 420,
        "HIGH": 10667
      },
      "label_semantics": "SOURCE_PROVIDED_LABEL"
    },
    "tranco_benign_proxy": {
      "count": 14734,
      "score_percentiles": {
        "min": 1.5608308714259926e-05,
        "p01": 0.0008555411583362835,
        "p05": 0.002288304331053918,
        "p10": 0.0035166874089778617,
        "p25": 0.009193222800048167,
        "p50": 0.024257724926605263,
        "p75": 0.06679861522186126,
        "p90": 0.15347576717874806,
        "p95": 0.25662632415482434,
        "p99": 0.6415279333119552,
        "max": 1.0
      },
      "raw_binary_at_0_5_positive_rate": 0.017239038957513234,
      "recall_at_0_5": null,
      "FPR_at_0_5": null,
      "brier": 0.01719349820232299,
      "escalation_rate": 0.09352517985611511,
      "high_alert_rate": 0.008076557621827067,
      "bands": {
        "LOW": 13356,
        "MEDIUM": 1259,
        "HIGH": 119
      },
      "label_semantics": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth"
    }
  },
  "medium_threshold": 0.1629,
  "high_threshold": 0.6888,
  "reliability": {
    "ece_10_equal_width": 0.008691352078457991,
    "bins": [
      {
        "lower": 0.0,
        "upper": 0.1,
        "count": 31338,
        "mean_score": 0.027604769781633506,
        "observed_phishing_fraction": 0.015986980662454527
      },
      {
        "lower": 0.1,
        "upper": 0.2,
        "count": 2605,
        "mean_score": 0.13833991177741425,
        "observed_phishing_fraction": 0.12744721689059502
      },
      {
        "lower": 0.2,
        "upper": 0.3,
        "count": 950,
        "mean_score": 0.24426711691986594,
        "observed_phishing_fraction": 0.19263157894736843
      },
      {
        "lower": 0.3,
        "upper": 0.4,
        "count": 492,
        "mean_score": 0.35167914560182584,
        "observed_phishing_fraction": 0.3313008130081301
      },
      {
        "lower": 0.4,
        "upper": 0.5,
        "count": 362,
        "mean_score": 0.4451546068180316,
        "observed_phishing_fraction": 0.48066298342541436
      },
      {
        "lower": 0.5,
        "upper": 0.6,
        "count": 285,
        "mean_score": 0.5454024701473179,
        "observed_phishing_fraction": 0.45964912280701753
      },
      {
        "lower": 0.6,
        "upper": 0.7,
        "count": 254,
        "mean_score": 0.6523477771856327,
        "observed_phishing_fraction": 0.5905511811023622
      },
      {
        "lower": 0.7,
        "upper": 0.8,
        "count": 303,
        "mean_score": 0.7506712619937597,
        "observed_phishing_fraction": 0.7425742574257426
      },
      {
        "lower": 0.8,
        "upper": 0.9,
        "count": 465,
        "mean_score": 0.8560856076364282,
        "observed_phishing_fraction": 0.875268817204301
      },
      {
        "lower": 0.9,
        "upper": 1.0,
        "count": 23294,
        "mean_score": 0.997793784337668,
        "observed_phishing_fraction": 0.9974242294153001
      }
    ],
    "saturation_fraction": 0.20194538344269902,
    "exact_zero_count": 0,
    "exact_one_count": 3114
  },
  "evaluation_count": 1,
  "high_precision": 0.9914916576741097,
  "frozen_gate_pass": true,
  "configuration_sha256": "ca64766e8e8dcf0873c5aa25c477efada398e96d649ca71d2145f89954fab647"
}
```

Reference is already observed development evidence, not pristine external validation. No post-reference changes to features/C/calibration/thresholds.

## Next action

Separate fresh unseen external validation before deployment; legitimate deep-link coverage is still missing.

## Gate scope correction before reference access

```json
{
  "utc": "2026-10-03T14:02:27.850942+00:00",
  "reason": "User Step 15 explicitly gates HIGH precision on validation decision rows only. The first implementation incorrectly also required full-validation HIGH precision.",
  "change": "Remove only the extra full-validation HIGH gate; retain all four full-validation MEDIUM gates, decision gates, gap and invariance.",
  "no_model_or_feature_or_threshold_changes": true,
  "reference_previously_unopened": true,
  "original_policy_preserved": "v4_original_policy_before_gate_scope_correction.json",
  "full_validation_high_precision": 0.9891185554763602,
  "decision_validation_high_precision": 0.9900405754334194
}
```

The original implementation added a full-validation HIGH precision gate beyond Step 15. Correcting its scope changed no model, feature, calibration or threshold. The original policy is retained for transparency. Full-validation HIGH precision falls below 99%; decision HIGH precision meets the required gate narrowly. This remains a robustness limitation requiring fresh independent evidence.

The selected MEDIUM threshold clears the full-validation feasible lower endpoint by only about 0.000675. The Tranco escalation rate is close to the 10% cap. Development feasibility has been repaired, but population-level margins and legitimate deep-link coverage remain unresolved. Android deployment remains HOLD.

All 156211 distinct ablation operating points, with the four per-source recall/escalation frontiers, are exported in `v4_ablation_threshold_frontiers.csv`. These use cached validation scores only; no additional model fitting or reference inference.
