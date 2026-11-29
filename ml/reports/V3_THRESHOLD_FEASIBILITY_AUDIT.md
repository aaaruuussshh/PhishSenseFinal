# V3 threshold feasibility audit

**V3_THRESHOLD_FEASIBILITY=FAIL**. VALIDATION ONLY; Android remains HOLD. No ONNX export.

## Frozen inputs and reproducibility

The saved SOURCE_STRATUM_BALANCED Logistic Regression C=0.3, TRAIN-fitted scaler, NONE calibration, url-v3 and 37 frozen features are unchanged. VALIDATION split SHA256 matches the existing manifest. Recomputed 60,688 probabilities match the existing score cache bit-for-bit (max delta 0), URL hashes/labels/source provenance match row-by-row, and every stored full-validation source percentile matches exactly. Source census: {"phiusiil_phishing": 14957, "phiusiil_benign": 20363, "phishtank_phishing": 10707, "tranco_benign_proxy": 14986}. Multi-provenance rows count once in pooled metrics and in each applicable source census. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign ground truth.

Only validation.csv, its score cache, the saved model/schema/metadata, and existing reports/manifests were accessed. No INTERNAL_REFERENCE_TEST data, prediction file or reference lock was opened; historical summaries present in the requested reports are not inputs to the audit. No new test metrics are reported.

## Exact frontier method

Positive/escalated means p>=threshold. All 21366 unique full-validation scores are grouped exactly, including tied scores. For successive scores a<b, every threshold in (a,b] yields the same operating point; the first interval begins at 0. The possible empty-prediction interval above the maximum score cannot satisfy recall or defined HIGH precision. CSV contains every unique boundary and midpoint with all source, pooled and workload rates. No coarse threshold grid or probability modification. Mandatory rates use integer comparisons (100*TP>=95*N and 10*FP<=N) to avoid decimal gate ambiguity.

MEDIUM ranking is maximum minimum phishing-source recall, then minimum maximum benign/proxy escalation, then minimum total benign/proxy escalation count, then shortest safe decimal threshold. All candidate intervals are audited, not only the previous decision-subset frontier. Preferred proxy<=5% is reported separately without replacing the four mandatory gates.

## MEDIUM feasible region

FEASIBLE_MEDIUM_EXISTS=NO; unique operating points=0.

Feasible intervals (open lower endpoint, closed upper endpoint unless specified): []. Preferred <=5% proxy point count=0.

Both phishing recall constraints require threshold <= 0.16307211904929017. At the highest recall-qualified boundary, Tranco proxy escalation is 10.0894167890%. Both alarm constraints require threshold > 0.16418927947896289. At the lowest alarm-qualified operating point, PhishTank recall is 94.9098720463%. These threshold requirements do not intersect. This is an exact validation incompatibility for this frozen model; a different rounding choice cannot repair it.

## Local PhishTank recall trade-off

Each point is the highest score boundary achieving the requested recall, with ties included. A safe interior decimal for the same operating interval is shown.

| Target | Boundary | Safe threshold | Phi phishing recall | PhishTank recall | Phi benign escalation | Tranco proxy escalation | Backend workload % |
|---|---|---|---|---|---|---|---|
| 0.94 | 0.1869477436475339 | 0.1869 | 0.9635622116734639 | 0.9400392266741384 | 0.038697637872612094 | 0.08608034165220872 | 43.273793830740836 |
| 0.945 | 0.1738886764820364 | 0.1738 | 0.9657016781440129 | 0.9462034183244606 | 0.041791484555320925 | 0.09275323635393033 | 43.703862378064855 |
| 0.95 | 0.16307211904929017 | 0.16304 | 0.9669051280336965 | 0.9500326888951154 | 0.044541570495506555 | 0.1008941678900307 | 44.094384392301606 |
| 0.955 | 0.14379003926051856 | 0.14375 | 0.9691114528314502 | 0.9550761184271972 | 0.05043461179590434 | 0.11744294675030029 | 44.842472976535724 |
| 0.96 | 0.12846756909084983 | 0.1284 | 0.971250919301999 | 0.9600261511160922 | 0.05834110887393802 | 0.13512611770986255 | 45.67624571579225 |
| 0.97 | 0.09162130707141083 | 0.09161 | 0.9778030353680551 | 0.9700196133370692 | 0.08559642488827776 | 0.1997197384225277 | 48.50382283153177 |

## HIGH precision frontier

Precision need not be monotone with threshold; all unique operating points are searched. The lowest qualifying operating interval maximizes HIGH coverage. Its lower endpoint is generally open, so there is an infimum rather than a smallest real threshold; a safe interior decimal represents the interval. If no MEDIUM exists, these are standalone precision diagnostics and do not establish a feasible pair or satisfy a MEDIUM gap.

| Precision target | Boundary | Safe threshold | Precision | Phishing HIGH recall | Phi benign HIGH | Tranco proxy HIGH | HIGH count |
|---|---|---|---|---|---|---|---|
| 0.99 | 0.7030113919241109 | 0.703 | 0.9900282851526919 | 0.8149887525158847 | 0.004665324362814909 | 0.007540371012945416 | 20859 |
| 0.9925 | 0.7579507960000861 | 0.7576 | 0.9925172396928644 | 0.8008997987292317 | 0.0033884987477287238 | 0.00560523154944615 | 20447 |
| 0.995 | 0.8285929150720199 | 0.8285 | 0.9950433084664296 | 0.7843245589802281 | 0.0018170210676226488 | 0.004137194715067396 | 19973 |
| 0.9975 | 0.9097606454873937 | 0.9097 | 0.9975150134603438 | 0.7604088559138088 | 0.0007857388400530373 | 0.0021353263045509143 | 19316 |

## Selected pair, bands and numerical safety

No valid MEDIUM/HIGH pair exists. Selected thresholds, three-band routing, threshold gap and chosen-boundary numerical clearance are N/A. Standalone HIGH precision attainability does not resolve MEDIUM infeasibility. No diagnostic pair is silently adopted.

## Preservation and next action

Model, scaler, features, calibration, weighting, C, datasets and memberships unchanged. Protected existing artifact/report hashes all match; no V1/V2 report overwrite. No V3 metadata/report threshold sections were changed on FAIL. Complete hashes and machine-readable points are in v3_threshold_feasibility_audit.json; all boundary rates are in v3_threshold_frontier.csv.

V4 feature/source-confounding investigation is the next project stage if FAIL; it is not performed in this task. Keep V3 frozen and Android HOLD.

## Independent consistency check

Direct boolean masks independently confirm all six local recall points, all four HIGH precision targets and the alarm-limit point at both their exact boundaries and safe decimal representatives (22 checks). Independent per-source order statistics reproduce the disjoint recall upper bound and alarm lower bound. At 95% PhishTank recall, 1,512 Tranco proxy rows escalate versus the maximum permitted 1,498 (14 too many). All 21,366 CSV operating points are infeasible for MEDIUM. Existing protected hashes remain unchanged. See v3_threshold_audit_consistency.json.
