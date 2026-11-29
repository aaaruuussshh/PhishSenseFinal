# Threshold audit V1

## Scope and frozen inputs

Validation has 35,277 URLs: 15,229 phishing and 20,048 benign.
The saved Logistic Regression and its saved calibration (none) are unchanged.
All scores use the frozen 38 URL-only features. Only validation.csv is opened for labeled scoring.
No TEST CSV, test predictions, test metrics file, or test lock is opened by this audit.
The existing report and model metadata were read as requested; their historical TEST section did not enter this analysis.
The entire existing validation split is used here, including the former calibration-fit subset.
This reused validation is not a fresh independent performance estimate. No model selection or calibration fitting occurs.

### Identity hashes

```json
{
  "artifacts\\phishsense_url_v1.joblib": "4b3cc14184962937c87ec9da3c1e13baccc2a4b40f4c378cb4205588cf8382d6",
  "artifacts\\phishsense_url_v1.onnx": "c890ec2b5b325034c9d02b26e5fdf0e8e95887a886145d0172a20aa7f4554d6e",
  "artifacts\\feature_schema.json": "2173a592a8eae96e47e4f1ba8bfbbbb0a1735276c1b53fd433c81dcdb614796c",
  "src\\features.py": "af929cb22f090d2046eeede35b832abc59cf4c21707fcfa134532bdc05b51871"
}
```
Validation CSV SHA256: `7f9a37b25f1ed1da6eb6aef073a789e6476ef086f9e26aad802c3537c58226b4`.

## Probability distributions

Python probabilities; NumPy linear percentile interpolation. Values near 1 are retained without rounding to 1.

| Percentile | Phishing | Benign |
| --- | --- | --- |
| min | 0.001132597872845857 | 0.0003294718272476348 |
| p01 | 0.508282261734171 | 0.0011518408661432107 |
| p05 | 0.9999907151179502 | 0.0020172769266965014 |
| p10 | 0.9999929708088279 | 0.002682016247483985 |
| p25 | 0.9999969396392037 | 0.0035860943187886983 |
| p50 | 0.99999999636874 | 0.004693574925294307 |
| p75 | 1.0 | 0.006311674144564679 |
| p90 | 1.0 | 0.009660861393441595 |
| p95 | 1.0 | 0.016040672138054216 |
| p99 | 1.0 | 0.0725450768378255 |
| max | 1.0 | 0.9106333306312488 |

### Histogram counts

Bins include the lower edge and exclude the upper edge, except the last bin includes 1.0.

| Score bin | Phishing | Benign |
| --- | --- | --- |
| 0–0.1 | 87 | 19908 |
| 0.1–0.25 | 26 | 96 |
| 0.25–0.5 | 38 | 34 |
| 0.5–0.75 | 41 | 5 |
| 0.75–0.9 | 22 | 4 |
| 0.9–0.95 | 4 | 1 |
| 0.95–0.99 | 13 | 0 |
| 0.99–0.999 | 18 | 0 |
| 0.999–0.9999 | 12 | 0 |
| 0.9999–1.0 | 14968 | 0 |

## MEDIUM recall candidates

Highest empirical score boundary meeting each requested recall target, ties handled as a group.
These are diagnostic frontier points; the operational recommendation is selected separately.

| Recall target | Threshold | Recall | Precision | FPR | FNR | Benign escalated | Phishing missed | All URLs escalated % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.99 | 0.5078806696759953 | 0.9900190426160614 | 0.999337177702658 | 0.0004988028731045491 | 0.009980957383938538 | 10 | 152 | 42.767242112424526 |
| 0.995 | 0.06101721132088891 | 0.9950095213080308 | 0.984344549824607 | 0.012021149241819632 | 0.004990478691969269 | 241 | 76 | 43.63749751963035 |
| 0.999 | 0.0036045742495505076 | 0.9990150371002692 | 0.5044596969395537 | 0.7454608938547486 | 0.000984962899730777 | 14945 | 15 | 85.49196360234714 |

## HIGH precision candidates

Lowest observed score boundary meeting each empirical precision target. Precision need not be monotone in threshold.
These dataset-specific frontiers are not calibrated confidence guarantees; HIGH must also exceed MEDIUM by the guard.

| Precision target | Threshold | Precision | Recall | FPR | Classified HIGH |
| --- | --- | --- | --- | --- | --- |
| 0.95 | 0.01943781261288419 | 0.950009396729938 | 0.9957974916278154 | 0.039804469273743016 | 15963 |
| 0.975 | 0.036705471594913906 | 0.9750466267927198 | 0.9955348348545539 | 0.019353551476456503 | 15549 |
| 0.99 | 0.08998591160739007 | 0.9900614620112462 | 0.9942872151815615 | 0.007581803671189146 | 15294 |
| 0.995 | 0.19069580650005774 | 0.9951302974466965 | 0.9929739313152538 | 0.003691141260973663 | 15196 |

## Rounded operational trade-offs

| Threshold | Recall | Precision | FPR | Benign escalated | Phishing missed | All URLs escalated % |
| --- | --- | --- | --- | --- | --- | --- |
| 0.001 | 1.0 | 0.43280188706056216 | 0.995510774142059 | 19958 | 0 | 99.74487626498852 |
| 0.005 | 0.9980300742005385 | 0.6375419463087248 | 0.43101556264964086 | 8641 | 30 | 67.5794426963744 |
| 0.01 | 0.9965854619476 | 0.8888433382137628 | 0.09467278531524341 | 1898 | 52 | 48.40264194801146 |
| 0.02 | 0.9957318274345 | 0.9513771252901688 | 0.03865722266560256 | 775 | 65 | 45.182413470533206 |
| 0.025 | 0.9956004990478692 | 0.9630947087594487 | 0.028980446927374302 | 581 | 67 | 44.62681066984154 |
| 0.045 | 0.9955348348545539 | 0.9796459033341949 | 0.015712290502793297 | 315 | 68 | 43.86994358930748 |
| 0.048 | 0.9955348348545539 | 0.9805329194153408 | 0.015013966480446927 | 301 | 68 | 43.83025767497236 |
| 0.05 | 0.9954691706612384 | 0.9816745451013404 | 0.01411612130885874 | 283 | 69 | 43.77639821980327 |
| 0.051 | 0.9954035064679231 | 0.9819913195569088 | 0.013866719872306464 | 278 | 70 | 43.7593899708025 |
| 0.1 | 0.9942872151815615 | 0.990838895432535 | 0.006983240223463687 | 140 | 87 | 43.3200102049494 |
| 0.2 | 0.9929739313152538 | 0.9956544640505662 | 0.003292098962490024 | 66 | 107 | 43.053547637270746 |
| 0.5 | 0.9900847068093769 | 0.9993372216330859 | 0.0004988028731045491 | 10 | 151 | 42.77007682059132 |
| 0.9 | 0.9859478626305076 | 0.9999334043686734 | 4.988028731045491e-05 | 1 | 214 | 42.565977832582135 |
| 0.95 | 0.9856852058572461 | 1.0 | 0.0 | 0 | 218 | 42.55180429174816 |
| 0.99 | 0.984831571344146 | 1.0 | 0.0 | 0 | 231 | 42.51495308557984 |

## Numerical safety

Original fixed-fixture max delta: 8.967451583519193e-07; required guard: max(1e-4,100×delta) = 0.0001.
Existing ONNX also scored only VALIDATION: measured max delta 1.075924586646515e-06.
Guard using the larger of original and validation deltas: 0.0001075924586646515.
Recommended gap: 0.9019999999999999; Python/ONNX selected band disagreements: 0.
Measured maximum deltas are observations, not a proof of a global error bound on future URLs.
Threshold separation does not by itself guarantee identical routing close to either individual boundary.

## Every viable pair in the evaluated candidate set

Candidate set: three recall-frontier MEDIUM points plus rounded 0.048, crossed with four precision-frontier HIGH points plus strong-score 0.95.
Viability here means ordered numerical separation meeting the guard; it does not mean an acceptable escalation workload.
Band rules: LOW p < MEDIUM; MEDIUM MEDIUM ≤ p < HIGH; HIGH p ≥ HIGH.

| MEDIUM | HIGH | Gap | LOW | MEDIUM band | HIGH band | LOW phishing / PHISHING_ROUTED_LOW | MEDIUM phishing | HIGH phishing | LOW benign | MEDIUM benign | HIGH benign |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.5078806696759953 | 0.95 | 0.44211933032400463 | 20190 | 76 | 15011 | 152 | 66 | 15011 | 20038 | 10 | 0 |
| 0.06101721132088891 | 0.08998591160739007 | 0.028968700286501163 | 19883 | 100 | 15294 | 76 | 11 | 15142 | 19807 | 89 | 152 |
| 0.06101721132088891 | 0.19069580650005774 | 0.12967859517916883 | 19883 | 198 | 15196 | 76 | 31 | 15122 | 19807 | 167 | 74 |
| 0.06101721132088891 | 0.95 | 0.8889827886791111 | 19883 | 383 | 15011 | 76 | 142 | 15011 | 19807 | 241 | 0 |
| 0.0036045742495505076 | 0.01943781261288419 | 0.015833238363333682 | 5118 | 14196 | 15963 | 15 | 49 | 15165 | 5103 | 14147 | 798 |
| 0.0036045742495505076 | 0.036705471594913906 | 0.0331008973453634 | 5118 | 14610 | 15549 | 15 | 53 | 15161 | 5103 | 14557 | 388 |
| 0.0036045742495505076 | 0.08998591160739007 | 0.08638133735783957 | 5118 | 14865 | 15294 | 15 | 72 | 15142 | 5103 | 14793 | 152 |
| 0.0036045742495505076 | 0.19069580650005774 | 0.18709123225050722 | 5118 | 14963 | 15196 | 15 | 92 | 15122 | 5103 | 14871 | 74 |
| 0.0036045742495505076 | 0.95 | 0.9463954257504494 | 5118 | 15148 | 15011 | 15 | 203 | 15011 | 5103 | 14945 | 0 |
| 0.048 | 0.08998591160739007 | 0.04198591160739007 | 19815 | 168 | 15294 | 68 | 19 | 15142 | 19747 | 149 | 152 |
| 0.048 | 0.19069580650005774 | 0.14269580650005775 | 19815 | 266 | 15196 | 68 | 39 | 15122 | 19747 | 227 | 74 |
| 0.048 | 0.95 | 0.9019999999999999 | 19815 | 451 | 15011 | 68 | 150 | 15011 | 19747 | 301 | 0 |

### Rejected candidate pairs

| MEDIUM | HIGH | Gap | Reason |
| --- | --- | --- | --- |
| 0.5078806696759953 | 0.01943781261288419 | -0.48844285706311114 | Ordering or numerical gap fails |
| 0.5078806696759953 | 0.036705471594913906 | -0.47117519808108144 | Ordering or numerical gap fails |
| 0.5078806696759953 | 0.08998591160739007 | -0.41789475806860527 | Ordering or numerical gap fails |
| 0.5078806696759953 | 0.19069580650005774 | -0.3171848631759376 | Ordering or numerical gap fails |
| 0.06101721132088891 | 0.01943781261288419 | -0.041579398708004714 | Ordering or numerical gap fails |
| 0.06101721132088891 | 0.036705471594913906 | -0.024311739725975 | Ordering or numerical gap fails |
| 0.048 | 0.01943781261288419 | -0.02856218738711581 | Ordering or numerical gap fails |
| 0.048 | 0.036705471594913906 | -0.011294528405086095 | Ordering or numerical gap fails |

## Provisional operational recommendation

Verdict: **VALIDATION_SUPPORTED_PROVISIONAL_THRESHOLDS**. MEDIUM = 0.048; HIGH = 0.95.
MEDIUM 0.048 is a rounded workload compromise: it catches more phishing than the 99.5% frontier while escalating few benign URLs. The initially considered 0.05 produced one Python/ONNX routing disagreement; lowering it to 0.048 catches one additional phishing URL and escalates 18 additional benign URLs. Both selected boundaries have nearest observed Python scores farther away than the stricter numerical guard.
Reducing MEDIUM to 0.02 catches three additional phishing URLs but escalates 474 additional benign URLs; 0.01 catches 16 additional but escalates 1,597 additional benign URLs versus 0.048.
The 99.9% recall frontier escalates about 74.5% of benign URLs. It remains documented, not silently treated as operationally acceptable.
No backend cost/capacity budget was supplied. The compromise is an explicit engineering recommendation, not a claim that 68 missed phishing URLs are harmless or optimal.
HIGH 0.95 represents a strong local score and observed precision 1.0 while keeping uncertain escalated scores in MEDIUM.
A lower HIGH frontier at 0.1907 meets empirical 99.5% precision on this corpus but has a low raw score; the recommendation uses the more conservative 0.95 boundary.
Raw scores are not calibrated posterior guarantees. The known root-path/HTTPS source bias remains a deployment limitation.

### Recommended operating points (including uncertainty)

```json
{
  "medium": {
    "threshold": 0.048,
    "recall": 0.9955348348545539,
    "precision": 0.9805329194153408,
    "FPR": 0.015013966480446927,
    "FNR": 0.004465165145446188,
    "benign_escalation_count": 301,
    "phishing_missed_count": 68,
    "classified_count": 15462,
    "escalated_percentage": 43.83025767497236,
    "recall_wilson_lower_95": 0.9943437430531727,
    "precision_wilson_lower_95": 0.9782328711103652
  },
  "high": {
    "threshold": 0.95,
    "recall": 0.9856852058572461,
    "precision": 1.0,
    "FPR": 0.0,
    "FNR": 0.014314794142753957,
    "benign_escalation_count": 0,
    "phishing_missed_count": 218,
    "classified_count": 15011,
    "escalated_percentage": 42.55180429174816,
    "recall_wilson_lower_95": 0.9836724151498016,
    "precision_wilson_lower_95": 0.99974415588528
  },
  "python_bands": {
    "LOW": {
      "count": 19815,
      "phishing": 68,
      "benign": 19747
    },
    "MEDIUM": {
      "count": 451,
      "phishing": 150,
      "benign": 301
    },
    "HIGH": {
      "count": 15011,
      "phishing": 15011,
      "benign": 0
    }
  },
  "onnx_bands": {
    "LOW": {
      "count": 19815,
      "phishing": 68,
      "benign": 19747
    },
    "MEDIUM": {
      "count": 451,
      "phishing": 150,
      "benign": 301
    },
    "HIGH": {
      "count": 15011,
      "phishing": 15011,
      "benign": 0
    }
  },
  "nearest_boundary_distance": {
    "medium": 0.0001512793763116596,
    "high": 0.00030812593504914165
  }
}
```
Recall targets above are empirical. The recommended MEDIUM lower 95% Wilson bound does not certify 99.5% population recall.

## Metadata and historical evaluation

Only current threshold fields and threshold-audit provenance in model_metadata.json are updated when the recommendation passes the validation and numerical criteria.
The previous threshold selection is retained as history. Existing embedded test_metrics remain unchanged and refer to the OLD frozen thresholds.
The frozen test metrics files, test lock, training report, model bytes, feature schema, Android and backend are not modified.
No TEST performance for the new pair is reported or inferred.
