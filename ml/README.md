# PhishSense URL ML V1

Offline URL-only features, dataset cleaning, domain-disjoint splits, sklearn baseline
training, validation selection/calibration/thresholds, one locked test, and ONNX export.
Android and the backend are not integrated with this work. Real PhiUSIIL training and locked evaluation results are in `reports/URL_ML_V1_REPORT.md`.

From the repository root (Python 3.11):

```powershell
python -m venv ml/.venv
& .\ml\.venv\Scripts\python.exe -m pip install -r ml/requirements-lock.txt
& .\ml\.venv\Scripts\python.exe -m ml.src.pipeline --input ml/data/raw/PhiUSIIL_Phishing_URL_Dataset.csv --dataset-format phiusiil
& .\ml\.venv\Scripts\python.exe -m ml.src.checks
```

Input requirements: [DATA_REQUIRED.md](DATA_REQUIRED.md).
Feature contract: `artifacts/feature_schema.json`; golden vectors: `artifacts/feature_test_vectors.json`.
Results and limitations: `reports/URL_ML_V1_REPORT.md`.
Test fixtures and in-memory mathematical ONNX graphs never train an estimator or
produce a deployable model. Real learned-model parity, latency, and candidate compatibility
are reported separately. An existing test lock prevents repeating held-out evaluation.

After real training, `UrlClassifier(Path('ml/artifacts')).predict(url)` returns a
float probability or `None` for invalid input. It uses only local ONNX inference
and lexical URL features. No network, DNS, WHOIS, reputation, or browser calls.
The output model accepts `features` float32 `[N,38]` and returns
`phishing_probability` float32 `[N]`. Thresholds may remain null if validation
cannot support the requested ordered pair; that prevents claiming deployable risk tiers.

Public/private suffix grouping uses tldextract's bundled snapshot with downloads
and disk caching disabled. Kotlin feature parity will require matching IDNA2003,
Unicode code-point length, normalization, tokenization, and all 38 feature positions.
Only Logistic Regression scales features; its scaler is fitted on TRAIN and included
in the exported ONNX graph. XGBoost, TensorFlow, and PyTorch are not dependencies.
