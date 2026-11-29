# PhishSense V5 URL classifier

**Selected result: 89.09% accuracy and 88.19% balanced accuracy on 22,583 domain-held-out development URLs.** The selected model escalated 83.23% of phishing URLs and 6.85% of benign URLs. V5 remains research-only because it missed the recall and balanced-accuracy targets.

## Evaluation design

V5 is a new URL-only training experiment. A positive prediction sends a link for deeper review. Accuracy counts correctly routed URLs. Balanced accuracy averages phishing recall and benign specificity so the benign majority has equal weight with the phishing class.

The working acceptance target is at least 90% balanced accuracy, at least 95% phishing recall per supported source, and at most 10% benign escalation per supported source. A supported class and source has at least 100 distinct registered domains in the decision data. The target follows the project's earlier operating limits and was recorded before fitting.

Data is grouped by offline Public Suffix List registered domain, including private suffixes. Each domain belongs to exactly one role. Estimators fit only on training groups. Separate calibration groups set the operating cutoff. Candidates are compared on decision groups outside both roles. These are development results because the decision groups inform candidate selection.

The reserved confirmation source is the CompPhish V4 URL and label mapping. Its content is kept sealed until a candidate clears the development gate and its configuration is frozen. Historical frozen ML test files were not used. [CompPhish V4](https://data.mendeley.com/datasets/fmbs4kp9wz/4)

## Data

| Revision | Training URLs | Calibration URLs | Decision URLs | Benign deep links in training |
|---|---:|---:|---:|---:|
| Initial | 96,178 | 13,384 | 14,263 | 33,401 |
| Expanded | 156,375 | 21,581 | 22,578 | 56,784 |
| Enriched | 156,409 | 21,589 | 22,583 | 56,818 |

The initial run combined domain-grouped samples from the existing V3 training split, DeepURLBench's historical training window, verified and trusted rows from the publisher's PhishVN training split, and a small LegitPhish benign supplement. The V3 popularity-only negatives were excluded. The newer PhishTank cohort is an additional decision-only phishing stress sample. [DeepURLBench paper](https://arxiv.org/abs/2501.00356) · [DeepURLBench data](https://huggingface.co/datasets/DeepInstinct/DeepURLBench) · [PhishVN data](https://data.mendeley.com/datasets/b97hxbxtpd/4) · [LegitPhish data](https://data.mendeley.com/datasets/hx4m73v2sf/2) · [PhishTank feed](https://www.phishtank.org/developer_info.php)

The expanded run added newer publisher-labeled PhreshPhish links. We read the URL and class columns from 40 official training shards. The enrichment collected query URLs from official US and UK government catalog metadata. Forty-seven catalog links survived overlap, deduplication and per-domain caps. These links cover a narrow portion of legitimate query traffic. [PhreshPhish paper](https://arxiv.org/abs/2507.10854) · [PhreshPhish data](https://huggingface.co/datasets/phreshphish/phreshphish) · [US Data.gov Catalog API](https://resources.data.gov/catalog-api/) · [UK government data catalog](https://www.data.gov.uk/)

Two other sourcing leads did not supply the missing query coverage. The URL-Phish paper cites the Research Organization Registry for its benign source. The PhiShark2026 paper describes a corpus distributed to approved research users. [URL-Phish paper](https://doi.org/10.1016/j.dib.2025.112162) · [Research Organization Registry data](https://doi.org/10.5281/zenodo.6347574) · [PhiShark2026 paper](https://arxiv.org/abs/2608.23199)

URL scoring used strings offline. Paths and queries were retained in preparation, with sensitive query values masked. The fitted component feature variants omit query strings because the development sources supply too few independently labeled benign queries. A separate character candidate used query keys. The paired comparisons use the same scheme-normalized URL strings for every model. No source label, upstream engineered feature, page content, or collection timestamp is a model input.

## Completed classical experiments

The initial experiment compared logistic regression, histogram gradient boosting, sparse character n-grams, and their blends. The best selected model attained 86.66% accuracy, 84.87% balanced accuracy, 79.30% phishing recall, and 9.56% benign escalation. Frozen V4 scored 58.16% balanced accuracy on those same 14,263 decision URLs. The combined cohort includes historical training data that V4 could already have seen.

The expanded experiment added public-suffix-aware URL features, source balancing, and separate hostname and path n-grams. The selected model blended 75% sparse character score with 25% boosted structural score. Its artifact reproduced every confusion-matrix cell when reloaded.

| Expanded decision cohort | Accuracy | Balanced accuracy | Phishing recall | Benign escalation |
|---|---:|---:|---:|---:|
| Selected V5 | 88.30% | 87.12% | 80.65% | 6.40% |
| Compiled Android URL rules | 60.49% | 51.83% | 4.14% | 0.48% |

The Android comparator executes the compiled URL extractor and heuristic engine offline with one URL per neutral message. It estimates automatic URL-only escalation. The phone UI, live backend, and Qwen are outside the run.

On the enriched development cohort, lowering the selected classical model's cutoff to reach 95% recall per supported calibration source produced 98.89% overall decision recall and 48.40% benign escalation. This illustrates the cost of closing the recall gap by changing the cutoff alone.

## Neural experiments and selected model

The two neural runs used separate character convolution encoders for the hostname and path, alongside URL structure. The first used binary cross-entropy. The second added a ranking term that trained on legitimate links receiving the highest scores in each training batch. Both compared fixed blends with the classical model and tested cutoffs calibrated globally or separately for root URLs and deep links.

The selected checkpoint combines 30% of the hard-negative neural score with 70% of the classical V5 score. Calibration selected the tenth training epoch. The operating cutoff is `0.5187810439011021`. Reloading the saved weights reproduced all four confusion-matrix counts. The research checkpoint depends on both the [neural weights](../v5/artifacts/local/v5_cnn_ranking.pt) and the [classical model](../v5/artifacts/local/v5_expanded.joblib).

| Same 22,583 enriched decision URLs | Accuracy | Balanced accuracy | Phishing recall | Benign escalation |
|---|---:|---:|---:|---:|
| Compiled Android URL rules | 60.50% | 51.83% | 4.14% | 0.48% |
| Frozen V4 at its recorded cutoff | 51.33% | 56.20% | 82.95% | 70.56% |
| Classical V5 | 88.30% | 87.12% | 80.65% | 6.40% |
| V5 neural blend with binary loss | 88.90% | 87.84% | 82.02% | 6.33% |
| **Selected V5 neural blend with ranking loss** | **89.09%** | **88.19%** | **83.23%** | **6.85%** |

The selected model correctly escalated **7,689 of 9,238 phishing URLs** and missed **1,549**. It kept **12,431 of 13,345 benign URLs** out of review and escalated **914**. Precision was 89.38%, F1 was 86.19%, and ROC-AUC was 0.9576.

The new-source subset removes all three legacy training cohorts from the paired comparison. On its 19,095 URLs, V5 achieved 90.24% accuracy, 86.05% phishing recall, and 7.36% benign escalation. V4 achieved 45.94% accuracy on those same URLs.

| Selected V5 slice | Phishing caught | Benign escalated |
|---|---:|---:|
| Later verified PhishTank URLs | 619 / 701 (88.30%) | |
| PhreshPhish | 3,841 / 4,408 (87.14%) | 85 / 3,908 (2.18%) |
| DeepURLBench | 1,342 / 1,618 (82.94%) | 805 / 8,118 (9.92%) |
| Verified PhishVN URLs | 174 / 218 (79.82%) | |
| Legacy PhiUSIIL phishing URLs | 1,018 / 1,475 (69.02%) | |
| Deep links from all sources | 3,755 / 4,258 (88.19%) | 353 / 8,088 (4.36%) |
| Query URLs from all sources | 459 / 514 (89.30%) | 0 / 5 |

## Acceptance result

Every supported benign source stayed below 10% escalation. The lowest supported phishing recall was 69.02%. Balanced accuracy missed the 90% minimum. A lower cutoff aimed at 95% recall per supported calibration source raised overall decision recall to 98.78% and benign escalation to 44.74%.

The decision query slice includes only five benign URLs from two registered domains. It cannot establish the false-alarm rate for legitimate query links. The independent CompPhish confirmation remains sealed. The saved research artifacts are separate from the Android and backend pipelines.

## Reproducibility

Training entry points and scoped dependencies are under [ml/v5](../v5/). Save the original downloads and source manifests in the ignored local data folder. The preparation script accepts the path to the existing QA workspace and applies its prior-exposure exclusions. The per-run JSON records contain the dataset and model SHA-256 values, cohort counts, model and cutoff comparisons, per-source metrics and URL-shape slices. The artifact files are research checkpoints.

The classical fits used the ML environment with Python 3.11 and scikit-learn 1.7.2. The neural fits used PyTorch 2.7.1 with CUDA 12.6 and an RTX 4060 Laptop GPU. PyArrow for column-only dataset retrieval and PyTorch for the neural training runs are installed in isolated V5 directories.

Run `ml/v5/prepare.py` with `--prior-qa` and the relevant data revision. The fit entry points are `ml/v5/train.py`, `ml/v5/train_expanded.py` and `ml/v5/train_cnn.py`. The frozen V4 checksum matches the existing model metadata.

- [Initial experiment metrics](../v5/reports/v5_initial.json)
- [Expanded experiment metrics](../v5/reports/v5_expanded.json)
- [Enriched corpus census](../v5/reports/data_census_enriched.json)
- [Enriched rules and classical-model diagnostics](../v5/reports/v5_enriched_baselines.json)
- [Neural binary-loss experiment metrics](../v5/reports/v5_cnn.json)
- [Neural hard-negative ranking experiment metrics](../v5/reports/v5_cnn_ranking.json)
