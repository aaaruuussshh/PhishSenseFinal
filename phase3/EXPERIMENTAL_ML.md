# Experimental URL ML comparison

The user explicitly authorized an experimental ML comparison in the Android app. This adds actual read-only inference with the trained frozen V4 model. It does not approve that model for automatic protection.

## Use it

1. Start the updated Phase 3 backend/portal with `phase3/START_PHASE3.ps1`.
2. Install `PhishSense_Phase3_ExperimentalML.apk` and configure the backend in Settings.
3. From Home, open **Experimental ML**.
4. Enter a URL or choose a short/deep example and tap **Compare heuristics and ML**.
5. Review the local heuristic assessment and the model's raw output and research band. Expand **Show 30 features** to inspect the actual model inputs.

Only the URL is sent to the configured backend for this explicit action. The website is not opened. Results stay in memory and are not inserted into normal scan history or the portal's protection audit. This action creates no warning notifications or WorkManager jobs.

## Actual model used

| Setting | Frozen value |
|---|---|
| Model | `phishsense-url-v4` |
| Classifier | Logistic Regression, C = 1.0 |
| Features | 30, selected by the original retained V3 indices |
| Preprocessing | Original scaler inside the saved pipeline |
| URL normalization | Original `url_normalizer_v2` |
| Calibration | NONE |
| Research MEDIUM threshold | 0.1629 |
| Research HIGH threshold | 0.6888 |
| Execution | Backend's existing ML Python environment |
| Validation disposition | FROZEN_FAILED_EXTERNAL |

The frozen `.joblib` model and schema are checked against their SHA-256 identities before inference. The worker checks classifier type, C, class ordering, input count, schema ordering and absence of calibration. It calls the frozen feature extractor, selects the original 30 columns, and calls `predict_proba` on the saved model. It never calls training scripts, calibration or threshold selection. No ONNX was exported or put in the APK.

The adapter runs the existing `ml/.venv` interpreter as an isolated worker. The API environment does not need a second installation of scikit-learn. Missing artifacts/runtime, changed model/schema hashes, invalid input and timeouts produce an unavailable/error state. The original ML environment uses scikit-learn 1.7.2; no packages were installed or changed for this feature.

The model remains outside `UrlRiskEngineProvider`, notification ingestion, normal deep-analysis scoring and warning routing. The phone computes its heuristic result separately for the same canonical URL returned by frozen ML normalization. Normal notification behavior remains on `heuristic-v1` and the existing backend deep-analysis flow.

## Presentation wording

> We trained a Logistic Regression URL classifier and built an experimental comparison into the app. It uses 30 frozen lexical URL features, and we can inspect its output alongside our heuristic engine. External testing exposed false positives on legitimate deep links, so the trained model remains a research demonstration while normal protection uses heuristics and backend analysis.

The displayed output is not measured accuracy or a calibrated probability that the URL is phishing. A model output of 1.0 is not proof that a website is malicious. The failed external validation warning remains visible on the comparison screen.

## Verification basis

New tests cover frozen normalization and feature parity, root equivalence, artifact mismatch and invalid-URL rejection, API-key enforcement, worker timeouts, endpoint isolation from browser/deep analysis, Wi-Fi forwarding and Android response validation. Actual inference was exercised through the private LAN API with synthetic example.com URLs. No TRAIN, VALIDATION, held-out TEST or external benchmark row file was used. Model, feature-source, metadata and schema hashes are verified again after implementation.

The physical phone check remains deferred at the user's request. The workspace's `EXPERIMENTAL_ML_VERIFICATION.md` records final build and emulator results.
