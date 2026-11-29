# PhishSense

PhishSense is an Android phishing triage prototype with on-device URL assessment, QR inspection, and optional deep analysis with local Qwen. The laptop runs the backend and audit portal. The phone can connect to the backend over the same Wi-Fi network.

- Open this repository root in Android Studio to build the main app.
- Open [PhishSenseTestSender](PhishSenseTestSender/) in a separate Android Studio window to build the notification test app.
- Use the [Phase 3 setup guide](phase3/README.md) for the current backend in [phase1_backend](phase1_backend/), the Wi-Fi launcher, and the audit portal.
- See [ML research](ml/README.md) for training code, data requirements, and evaluation reports.

Credentials, downloaded datasets, device logs, and local scan history belong in local storage.
