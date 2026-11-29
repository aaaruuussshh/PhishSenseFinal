# V4 bounded feature ablation

Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign. Exact frozen V3 TRAIN/VALIDATION hashes and memberships are retained.

## Predeclared experiment and selection policy

```json
{
  "declared_at_utc": "2026-10-03T13:52:38.925571+00:00",
  "groups": {
    "LENGTH_GROUP": [
      "url_length",
      "hostname_length",
      "path_length",
      "query_length"
    ],
    "GLOBAL_LEXICAL_COUNT_GROUP": [
      "dot_count",
      "hyphen_count",
      "underscore_count",
      "path_slash_count",
      "digit_count",
      "at_count",
      "question_count",
      "equals_count",
      "ampersand_count",
      "percent_count"
    ],
    "RATIO_GROUP": [
      "digit_ratio",
      "special_char_ratio",
      "hostname_to_url_length_ratio",
      "path_to_url_length_ratio",
      "query_to_url_length_ratio"
    ],
    "HOST_STRUCTURE_GROUP": [
      "hostname_dot_count",
      "hostname_hyphen_count",
      "hostname_digit_count",
      "subdomain_depth",
      "has_ip_hostname",
      "has_punycode",
      "has_explicit_port"
    ],
    "PATH_QUERY_STRUCTURE_GROUP": [
      "path_depth",
      "query_parameter_count",
      "encoded_character_count"
    ],
    "ENTROPY_GROUP": [
      "url_entropy",
      "hostname_entropy"
    ],
    "TOKEN_LENGTH_GROUP": [
      "max_token_length",
      "average_token_length"
    ],
    "SECURITY_LEXICAL_GROUP": [
      "suspicious_token_count",
      "suspicious_token_ratio",
      "uses_http_not_https",
      "repeated_character_run_max"
    ]
  },
  "first_pass": [
    "LENGTH_GROUP",
    "RATIO_GROUP",
    "TOKEN_LENGTH_GROUP",
    "ENTROPY_GROUP",
    "GLOBAL_LEXICAL_COUNT_GROUP",
    "HOST_STRUCTURE_GROUP",
    "PATH_QUERY_STRUCTURE_GROUP"
  ],
  "model": "LogisticRegression lbfgs max_iter3000 tol1e-7 random_state42; unweighted TRAIN StandardScaler; fixed V3 SOURCE_STRATUM_BALANCED sample weights",
  "first_pass_C": 0.3,
  "splits": "Exact V3 TRAIN/VALIDATION; same V3 calibration-fit/decision domains seed43; no new split",
  "source_diagnostic": "Two within-label Logistic Regression diagnostics fixed C=.1 class_weight=balanced, fitted only on existing validation-fit domains and scored on disjoint decision domains. Ambiguous within-label multi-source rows excluded. Primary metric held-domain ROC-AUC; improvement means decrease >1e-6 in at least one task relative to FULL_37. Never an inference input.",
  "feature_source_rank": "Descending symmetric univariate ROC-AUC, then KS statistic, then absolute standardized mean difference, then frozen feature order. Label rank uses pooled symmetric AUC, then pooled abs SMD.",
  "bounded_pair_candidates": "Top 8 by max within-label source strength times (1 - max within-Phi/pooled label strength / .5), where strength=symmetric AUC-.5. Feature order breaks ties. Diagnostics predate any ablation results.",
  "LOO_condition": "Only if none of seven group removals has exact full-validation MEDIUM feasibility; 37 removals at C=.3.",
  "pair_condition": "Only if no group feasibility and at least one LOO removal lowers Tranco escalation at 95% PhishTank recall by >=.001 absolute; all 28 pairs among pre-ranked top8; no triples.",
  "medium": "Exhaustive unique-score frontier; ties grouped; mandatory each phishing-source recall>=.95 and each benign-source escalation<=.10 using integer comparisons; proxy<=.05 optional. Rank feasible points by max minimum phishing recall, min maximum benign/proxy rate, min total benign/proxy workload, shortest safe decimal.",
  "feature_acceptance": "Full-validation MEDIUM feasibility, PR-AUC degradation<=.01 versus frozen V3, no invariance regression, at least one within-label held-domain source AUC decrease>1e-6.",
  "feature_selection": "Fewest removed features, lowest max benign/proxy at ranked full-validation feasible point, highest min phishing recall, higher PR-AUC, frozen feature order.",
  "C_grid": [
    0.03,
    0.1,
    0.3,
    1.0
  ],
  "C_selection": "Development gate first (decision HIGH precision and four source gates, plus full-validation four MEDIUM source gates), then full-validation PR-AUC, Brier, smaller C.",
  "high": "Decision-only exact lowest precision>=.99 point above MEDIUM with gap>=.01; full-validation HIGH precision is diagnostic only; no retuning.",
  "calibration": "Fit only on validation-fit; adopt only if decision Brier improves and decision HIGH/full-and-decision source gates pass.",
  "numerical_clearance": "Chosen boundary farther than 100 float64 ULP from nearest validation score; record float32 clearance separately, no ONNX robustness claim.",
  "reference": "No reference CSV/predictions during investigation. Only if final feature/C/calibration/pair gates and invariance pass, freeze all configuration/model bytes then infer once; never tune afterward.",
  "onnx": "No ONNX export in this development investigation; optional conditional export deferred.",
  "proxy_label": "POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth; all existing sources development evidence; no new data",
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

## Results

| Candidate | Removed features | Full-validation feasible points | PR-AUC | Brier | Phishing source AUC | Benign source AUC | Acceptable |
|---|---|---|---|---|---|---|---|
| A0_FULL_37 | none | 0 | 0.9840277095934125 | 0.04299709686023213 | 0.7524740255609035 | 0.9999033876432796 | False |
| A1_MINUS_LENGTH_GROUP | url_length,hostname_length,path_length,query_length | 0 | 0.9793337278747971 | 0.05183560361243251 | 0.7601442473829124 | 0.9998993304002202 | False |
| A2_MINUS_RATIO_GROUP | digit_ratio,special_char_ratio,hostname_to_url_length_ratio,path_to_url_length_ratio,query_to_url_length_ratio | 0 | 0.9831455190468485 | 0.044927089299352546 | 0.6756424245365533 | 0.9998800079288762 | False |
| A3_MINUS_TOKEN_LENGTH_GROUP | max_token_length,average_token_length | 0 | 0.9739394099028109 | 0.05683862322525408 | 0.7584024904303626 | 0.9998652245725677 | False |
| A4_MINUS_ENTROPY_GROUP | url_entropy,hostname_entropy | 0 | 0.9838801698847324 | 0.04345215378210919 | 0.7070726921329544 | 0.9999055173984339 | False |
| A5_MINUS_GLOBAL_LEXICAL_COUNT_GROUP | dot_count,hyphen_count,underscore_count,path_slash_count,digit_count,at_count,question_count,equals_count,ampersand_count,percent_count | 37 | 0.984081925696749 | 0.0430213200242317 | 0.7303659130585619 | 0.9999151429398855 | True |
| A6_MINUS_HOST_STRUCTURE_GROUP | hostname_dot_count,hostname_hyphen_count,hostname_digit_count,subdomain_depth,has_ip_hostname,has_punycode,has_explicit_port | 68 | 0.9842558290119185 | 0.04235755243717911 | 0.722902323085753 | 0.9999383441831866 | True |
| A7_MINUS_PATH_QUERY_STRUCTURE_GROUP | path_depth,query_parameter_count,encoded_character_count | 0 | 0.9840355181680576 | 0.04297680658502176 | 0.7489252934783998 | 0.9999033876432796 | False |

All exact frontier summaries, recall/workload operating points and per-candidate source classifier metrics/invariance checks are in v4_validation_metrics.json. csv feasible-min values are infima with open lower endpoints. Ties are processed as a group. No coarse threshold grid. Security lexical features are retained in every first-pass group experiment. LOO/pair branches run only under their declared conditions.

Selected feature experiment: A6_MINUS_HOST_STRUCTURE_GROUP. LOO run=False; pair run=False; pair count=0.

This is repeated development selection on observed validation data, not fresh independent evidence. Candidate multiplicity and domain-level collection dependence limit causal/generalization claims. Removing a group does not isolate a single feature effect. Coefficient magnitude alone is not a removal criterion.

All 156211 distinct ablation operating points, with the four per-source recall/escalation frontiers, are exported in `v4_ablation_threshold_frontiers.csv`. These use cached validation scores only; no additional model fitting or reference inference.
