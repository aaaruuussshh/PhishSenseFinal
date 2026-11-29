# PhishSense V6 deep-link evaluation

The selected V6 model caught **746 of 875** phishing deep links in a separate publisher holdout, compared with **680 of 875** for frozen V5. The held-out deep-link recall was 85.26%.

The V5 blind evaluation found the largest gap on phishing URLs with a path or query. V6 tests two ways to catch more of those links while controlling how often legitimate links are sent for deeper review. The completed V5 blind set contributes only domain keys to the exclusions. The experiments use fresh calibration and decision domains. [V5 blind evaluation](URL_ML_V5_BLIND_PHISHING_TEST.md)

## Data and method

The path specialist trained on 141,970 labeled deep links. This included 41,896 phishing links and 100,074 benign links. Three additional sources supplied new examples.

- Phish360 contributed publisher TrainVal records, including verified legitimate login and account pages. The script reads URL and split metadata from class-labeled Parquet files. [Phish360 paper](https://doi.org/10.3390/app16020751) · [Authors' dataset files](https://github.com/almakhamreh/Multimodal-Phishing-Benchmarks#download-datasets)
- PhreshPhish contributed URL and label columns from 16 official training shards that the V5 trainer had left unused. [PhreshPhish data](https://huggingface.co/datasets/phreshphish/phreshphish)
- DeepURLBench contributed URL and label columns from two unused row groups in the publisher's historical training window. [DeepURLBench paper](https://arxiv.org/abs/2501.00356) · [Dataset card](https://huggingface.co/datasets/DeepInstinct/DeepURLBench)

Each registrable domain belongs to one role. The 9,110 calibration URLs determine cutoffs. The 9,227 fresh decision URLs cover 8,998 registered domains and include 1,766 phishing deep links and 3,708 benign deep links. They support paired comparisons of experimental candidates. The URL models read strings offline.

The first experiment uses the frozen V5 model with a deep-link-specific cutoff derived from calibration. The second fits a deeper path representation using overlapping windows, a hostname encoder and structural features. The research candidates use fixed blends of the specialist with V5. The calibration design limits benign deep-link escalation at 9% or 10% on supported sources. At evaluation, the project uses a 95% deep phishing recall target and a 10% benign escalation limit.

The legitimate query subset grew to 306 training URLs. The decision cohort includes 19 benign query URLs, which limits conclusions about that class of links.

## Matched development results

| Same fresh decision URLs | Frozen V5 | Selected V6 |
|---|---:|---:|
| Phishing deep links caught | 1,507 / 1,766 (85.33%) | 1,577 / 1,766 (89.30%) |
| Benign deep links sent for review | 162 / 3,708 (4.37%) | 229 / 3,708 (6.18%) |
| Phishing root URLs caught | 1,134 / 1,440 (78.75%) | 1,102 / 1,440 (76.53%) |
| All phishing URLs caught | 2,641 / 3,206 (82.38%) | 2,679 / 3,206 (83.56%) |
| All benign URLs sent for review | 427 / 6,021 (7.09%) | 453 / 6,021 (7.52%) |
| Overall accuracy | 89.25% | 89.38% |

The original cutoff-only change reached 88.73% deep-link recall and exceeded the full benign review cap in one source. The first specialist sweep reached 90.54% deep-link recall with the same source-level constraint still binding. The calibration refinement accounts for both homepage and deep-link alerts when setting the thresholds. That produced a candidate below 10% benign escalation for every supported decision source, both for deep links and across all URLs.

The selected deep-link score blends 75% of the specialist and 25% of frozen V5. The deep-link cutoff is `0.3748100193945783` on that blended score. Root URLs use the V5 score with a separate cutoff of `0.5400727770476018`. The threshold search used calibration domains. These operating points apply to the V6 research policy.

V6 recovered 117 deep-link phishing misses and introduced 47 other deep-link misses, a net gain of 70. It missed 32 additional phishing root URLs and removed 41 benign root escalations. Among query links, it caught 195 of 196 phishing examples and escalated 5 of 19 benign examples. This query result has limited benign coverage.

## Separate publisher holdout

The V6 weights and both cutoffs were locked before extracting the URLs in Phish360's separate Test split. Phish360 collected this dataset between 2020 and 2023. The project used its separate TrainVal split during development. The holdout excludes every V6 development domain and domains in the V5 development and earlier project exposure ledgers. [Phish360 paper](https://doi.org/10.3390/app16020751)

The publisher supplied 2,771 labeled test URLs. Domain overlap removed 1,140 and deduplication removed 11. The remaining 1,620 URLs span 1,532 registered domains. The primary deep-link sample keeps one URL per registered domain and class, yielding 875 phishing and 469 benign representatives. Both models scored the same inputs offline.

| Held-out deep-link sample | Frozen V5 | Selected V6 |
|---|---:|---:|
| Phishing caught | 680 / 875 (77.71%) | 746 / 875 (85.26%) |
| Phishing missed | 195 | 129 |
| Benign sent for review | 7 / 469 (1.49%) | 23 / 469 (4.90%) |
| Accuracy | 84.97% | 88.69% |
| Balanced accuracy | 88.11% | 90.18% |

V6 caught 98 deep-link misses from V5 and missed 32 phishing deep links that V5 had caught. In the full holdout, it caught 868 of 1,033 phishing URLs and sent 28 of 587 benign URLs for review. The root slice lost three detections. The query slice had 20 benign URLs. V6 escalated six, compared with two for V5.

V6 improved deep-link detection on both new cohorts and fell short of the 95% recall target. It remains a research candidate. The separate CompPhish confirmation set and the completed V5 blind set remain outside this work.

## Artifacts

- [Data census and corpus checksum](../v6/reports/data_census.json)
- [Calibration protocol](../v6/protocol.json)
- [Initial development results](../v6/reports/development_results.json)
- [Review budget calibration and paired case changes](../v6/reports/calibration_refinement.json)
- [Research policy](../v6/artifacts/local/v6_research_policy.json)
- [Frozen holdout plan](../v6/reports/holdout_plan.json)
- [Held-out counts and per-slice metrics](../v6/reports/holdout_results.json)
