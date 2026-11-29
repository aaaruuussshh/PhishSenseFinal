# PhishSense Mobile

Purpose:
Android anti-smishing prototype.

Core future flow:
Message detected
→ URL extracted
→ local URL ML
→ risk classification
→ suspicious URL escalated to PhishSense FastAPI backend
→ deep-analysis result returned
→ user alerted.

Architecture rules:

1. Suspicious URLs must NEVER be opened in an Android WebView for analysis.
2. Message contents should remain on-device wherever possible.
3. Only suspicious URLs and minimal derived metadata should later be sent to the backend.
4. No secrets/API keys may be hard-coded in the APK.
5. Keep Android architecture simple:
   UI → ViewModel → Repository/Data Source.
6. Do not add features unless explicitly requested.
7. Do not modify the existing Phase 1 backend unless explicitly instructed.
8. Build/test after every implementation stage.
9. ML will later be provided through a replaceable UrlRiskEngine interface.
10. This is a sideloaded academic prototype, not a Play Store application.
