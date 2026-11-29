# URL training data

The local UCI PhiUSIIL dataset is available at
`data/raw/PhiUSIIL_Phishing_URL_Dataset.csv`. Use its `URL` and `label` columns only;
all engineered and webpage columns are ignored, including timestamps.

Its source labels are **0 = phishing, 1 = legitimate**. The explicit `phiusiil`
ingestion profile remaps **source 0 -> internal 1 (phishing)** and
**source 1 -> internal 0 (benign)**. The generic internal profile is refused for
this filename to prevent accidental label reversal. An ingestion unit test and
[official UCI documentation](https://archive.ics.uci.edu/dataset/967/phiusil-phishing-url-dataset)
verify this convention. UCI reports 235,795 rows (100,945 phishing, 134,850 legitimate).
The actual local census and dataset SHA256 are recorded in `reports/data_census.json`.
UCI licenses the dataset under CC BY 4.0; its donation date is 2024-03-03.
No per-URL collection timestamps are used, so temporal generalization is unmeasured.

Original run from the repository root:

```powershell
& .\ml\.venv\Scripts\python.exe -m ml.src.pipeline --input ml/data/raw/PhiUSIIL_Phishing_URL_Dataset.csv --dataset-format phiusiil
```

An existing `reports/test_lock.json` blocks repeated held-out evaluation. A new
research experiment needs a deliberately versioned corpus and held-out plan;
do not delete the lock to tune on the same test set.

## Generic internal profile

Other real UTF-8 CSV files require `url,label`. Generic internal labels are
phishing/malicious/bad/1 -> 1; benign/legitimate/safe/good/0 -> 0.
Matching trims whitespace and is case-insensitive. Unsupported labels are rejected.
Other columns are ignored except optional timezone-aware ISO 8601 `timestamp`.
Provide provenance, licensing, collection dates, labeling methods and known biases.

Exact canonical URL conflicts are removed entirely. Domain splits and each internal
validation partition need both classes. No URL is fetched, resolved or executed.
The artificial fixtures and golden feature vectors are never used for training.
No usable data returns exit code 2 before estimator fitting.
