# PhishSense V6 on Android

Version `1.6-phase3-v6` uses the frozen V6 URL model during notification scanning and Link X-Ray. Android runs the model locally. The engine records `heuristic-v1 + V6` when both checks run and records a reason when V6 requests deeper review.

A V6 review signal can raise a LOW result to MEDIUM. Existing MEDIUM and HIGH rule results keep their level. Suspect URLs enter the existing WorkManager review queue, which uses the backend configured on the phone. Link X-Ray previews the local assessment before Save, including when the backend is unavailable.

## Model package

The APK includes both ONNX neural graphs, the classical branch parameters, and the offline Public Suffix List. It uses the calibrated V6 thresholds for roots and deep links and the exact frozen V5 and V6 ensemble weights. The model parses URL strings locally and uses query parameter names as inputs.

The export records SHA-256 identifiers for the trained checkpoints and all runtime assets. The neural export matched the saved Python checkpoints within (4.77 × 10^{-7}) on the shipped parity examples. The model reported 85.26% phishing deep-link recall and 4.90% benign deep-link escalation in the separate Phish360 holdout. [Model evaluation](../ml/reports/URL_ML_V6_DEEP_LINK_REPORT.md) · [Bundled model manifest](../app/src/main/assets/url_v6/manifest.json) · [ONNX Runtime for Android](https://onnxruntime.ai/docs/install/#install-on-android) · [Public Suffix List](https://publicsuffix.org/list/)

## Build

Use the Android project root and JDK 17. The standard debug APK supports configuring an HTTP backend for local demos. The final app package is `com.phishsense.mobile`.

```powershell
.\gradlew.bat :app:testDebugUnitTest :app:assembleDebug
```

The existing trained artifacts can regenerate the packaged assets through `ml/v6/export_android.py` in the ML environment. The export reads the frozen checkpoints and operating policy.

## Verification

- All 121 Android unit tests passed, including the Kotlin feature and classical-score checks against the frozen Python export.
- Both debug and light variants assembled. The universal debug APK passed signing and 16 KB package alignment checks. The ARM64 and x86-64 ONNX libraries also passed the native segment alignment check.
- On the 16 KB Android emulator, the ordinary reference link remained LOW. A synthetic deep link on the reserved `.example` domain moved from the heuristic LOW result to a V6-assisted MEDIUM result with a local screening score of 72 out of 100.
- Notification ingestion stored the two expected bands and the V6 model version. The MEDIUM case entered the review queue and its worker completed. Link X-Ray independently showed both results before submission.
