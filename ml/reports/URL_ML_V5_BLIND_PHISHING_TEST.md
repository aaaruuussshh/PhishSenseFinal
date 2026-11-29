# PhishSense V5 blind phishing test

The frozen model detected **68.93%** of the phishing links when each unseen domain contributed one URL. It detected **71.81%** across all eligible URLs. The test ran on 27 November 2026.

| Scoring group | Phishing URLs | Caught | Missed | Recall |
|---|---:|---:|---:|---:|
| **One URL per unseen registered domain** | **50,768** | **34,996** | **15,772** | **68.93%** |
| All eligible phishing URLs | 69,082 | 49,609 | 19,473 | 71.81% |
| Root URLs in the one-per-domain sample | 29,034 | 22,614 | 6,420 | 77.89% |
| Deep links in the one-per-domain sample | 21,734 | 12,382 | 9,352 | 56.97% |

The all-URL recall was 11.42 percentage points below the 83.23% observed on the development decision cohort. Both blind results fell below the project's 95% recall target. The blind cohort contains only phishing URLs, so it measures recall. Overall accuracy and the benign false-alarm rate require benign test examples.

## Frozen model

The selection used the existing V5 development results. The selected checkpoint combines 30% hard-negative CNN score and 70% classical V5 score. The escalation cutoff was `0.5187810439011021`. The checkpoint, classical component, cutoff, scoring code, and input rules were recorded before reading the test rows.

The offline inference first reproduced the recorded development confusion matrix. Each eligible blind URL then received one score. The primary sample selected the URL with the lowest SHA-256 hash within each registered domain. A root URL has an empty normalized path and no query. The classifier evaluated URL strings without opening webpages.

## Source and exclusions

The test used the phishing label from all 21 Parquet shards in the official PhreshPhish test split at revision `eca603e0ecd4f698f8d4d226c088659e72681239`. V5 had received a sample from the publisher's separate training split. The blind test excluded domains from all V5 training, calibration and decision corpora, plus the earlier project exposure ledgers. [PhreshPhish dataset card at the pinned revision](https://huggingface.co/datasets/phreshphish/phreshphish/blob/eca603e0ecd4f698f8d4d226c088659e72681239/README.md) · [PhreshPhish research paper](https://arxiv.org/abs/2507.10854)

| Filter applied to the phishing rows | URLs |
|---|---:|
| Publisher-labeled phishing rows | 76,800 |
| Invalid or unsupported URLs excluded | 179 |
| V5 development domains excluded | 2,282 |
| Earlier project domains excluded | 3,813 |
| Duplicate normalized URLs excluded | 1,444 |
| Eligible for scoring | 69,082 |

The test used the existing V5 URL normalization and the offline Public Suffix List for grouping. The aggregate output contains counts and checksums. The separate CompPhish confirmation set remains reserved.

- [Frozen scoring plan](../v5/reports/blind_phreshphish_plan.json)
- [Machine-readable results](../v5/reports/blind_phreshphish_results.json)
- [V5 development report](URL_ML_V5_REPORT.md)
