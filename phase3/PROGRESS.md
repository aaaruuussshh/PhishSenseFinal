# PhishSense Phase 3 implementation checkpoint

Phase 3 is in progress. The user requested a complete application with wireless phone access. The physical phone check was explicitly deferred; no new phone installation or wireless phone pass is claimed here.

**Technical capabilities:** version code 6 adds Browser Forensics (actual form destinations, redirects and requested hosts) and an on-device QR Link Inspector with native image sharing. Debug/release builds pass 108 Android tests per variant; the backend suite passes 60 tests. See `TECHNICAL_FEATURES.md` and `output/PhishSense_Phase3_TechnicalFeatures.apk`. Standalone forensic evidence does not change normal protection verdicts.

**Screenshot evidence:** version code 5 adds backend browser PNG display and private per-scan storage. Users can explicitly capture/refresh a page from the Screenshot tab, including LOW scans. Live emulator capture and file storage passed; see `SCREENSHOT_CAPTURE.md` and `output/PhishSense_Phase3_ScreenshotCapture.apk`. Latest suites: 87 Android tests per variant, 34 backend tests and 8 portal tests.

**Earlier interactive pack:** Link X-Ray, native text sharing/selection, manual scan-and-review, Safety Pulse charts and the Spot the Trap practice challenge. The new build is `output/PhishSense_Phase3_InteractiveDemo.apk`, version code 4. Both Android variants pass 85 tests. See `PHASE3_DEMO_FEATURES.md` for implementation details, research sources and the presentation sequence.

**Experimental ML comparison:** the actual frozen V4 model runs through the backend for the separately authorized research screen. It remains outside automatic protection. See `EXPERIMENTAL_ML_VERIFICATION.md`; its original standalone checkpoint remains available as `output/PhishSense_Phase3_ExperimentalML.apk` (version code 3). Backend/portal/research source was unchanged by the interactive feature pack. The table below retains the earlier foundation checkpoint.

## Implemented

- Editable, saved backend address in Android Settings. Private HTTP addresses are accepted in debug builds; release builds require HTTPS. Invalid addresses, embedded credentials, query strings, and non-root paths are rejected.
- Optional backend access-key entry, separate from provider credentials. The key is no longer a Gradle-generated APK constant. Device backup is disabled; existing Room records are retained by the source change.
- A Wi-Fi API listener on a specific private laptop address. The portal and FastAPI remain on loopback. Only the native app health, analysis, research comparison, capture and forensic routes are exposed to the phone; portal history and management routes are not exposed through this listener.
- A launcher for the backend, portal, and Wi-Fi listener, with occupied-port checks and cleanup of its own processes.
- HTTP link extraction expanded to bare ASCII/`www` domains, preserving paths and queries. Bare links receive an assumed HTTPS scheme; explicit HTTP is preserved.
- Gemini and Qwen response validation before scoring: required fields, strict decision types, bounded numeric confidence, valid flags/brand/reasoning, and rejection of contradictory negative decisions.
- Qwen direct-primary mode, alongside cloud-only and automatic-fallback modes. Cloud credentials are no longer required just to start the local backend.
- Qwen output constrained by a decision-consistent JSON schema. A weak negative decision becomes SUSPICIOUS in either evidence mode.
- Provider, capture-versus-URL evidence mode, and fallback details retained in Android's existing evidence list. The UI now distinguishes unavailable analysis from a confirmed connection failure.
- Development APK: `output/PhishSense_Phase3_Development.apk`, version `1.1-phase3`, version code 2.

## Verification

| Check | Result and scope |
|---|---|
| Android debug tests | 47 tests, zero failures/errors/skips; debug APK build successful |
| Android release checks | 47 tests, zero failures/errors/skips; unsigned release build and vital lint passed; no signed release was produced |
| Backend regression tests | 27 tests passed, using controlled provider/browser outputs where appropriate |
| Portal/Wi-Fi API tests | 7 tests passed: forwarding, audit persistence, failure handling, origin/host checks, and restriction of portal access |
| Actual local Qwen screenshot smoke | Valid captured-page JSON through FastAPI TestClient; Gemini outage, page fixture, and selected heuristic inputs controlled; actual Ollama inference used |
| Actual local Qwen URL-only request | Sent through the laptop's private LAN interface → phone listener → real FastAPI → actual Qwen → persistent portal audit |
| Phone wireless operation | Deferred by user; not tested on a physical phone |
| Source/build match | Android source and the separate build copy matched byte-for-byte at packaging |
| Scoped APK inspection | No `.env`, ONNX payload, or Google API-key pattern found by the recorded checks; not a complete security audit |

The live URL-only check used the inert fixture `https://rnicrosoft.example/login`, not an IP address as the analyzed URL. Qwen returned a valid negative decision with confidence 30 and explicitly limited URL-only evidence. The backend retained **SUSPICIOUS / 15.0** under the uncertainty policy, and the portal stored the same verdict and score as COMPLETE. This verifies plumbing and handling of uncertainty, not phishing-detection accuracy or successful capture of a real phishing page.

The screenshot fixture returned Qwen phishing=true, confidence=90, brand=State Bank of India, with a backend SUSPICIOUS score of 50.0. It used a locally rendered synthetic login screenshot, not a live bank site. Backend score and model confidence are different quantities; neither is a calibrated probability of real-world harm.

An earlier trial returned contradictory model fields and was rejected as AI_UNAVAILABLE with a null score. That failure remains in the audit history and in `output/phase3-wireless-before-schema-fix.json`. The corrected result is in `output/phase3-wireless-check.json`.

## Run and connect

The canonical source is `C:\Users\Aarus\OneDrive\Documents\ChatGPT\EL sem3`. From that root:

```powershell
.\phase3\START_PHASE3.ps1 --provider local
```

Use the launcher’s printed phone address in Android Settings. The tested laptop address at this checkpoint was `http://192.168.1.148:8766/`; DHCP can change it. The laptop portal is `http://127.0.0.1:8765/`.

The Wi-Fi API and portal were started for inspection. They still require a running laptop and Ollama. No public backend was deployed, no router or firewall settings were changed, and no independent mobile-data access is claimed. A same-laptop request through its LAN address does not establish reachability through the router/firewall from the phone.

See `PHASE3_PLAN.md` for phone setup, remaining implementation tasks, and the acceptance checklist. The canonical copy is `phase3/README.md` in the project root. New portal source is also present in the canonical project's `backend_interface/` folder so the project can be worked on from one root.

## Preserved research boundary

Frozen ML V1–V4 artifacts, feature definitions and model thresholds remain unchanged. The subsequently authorized research screen uses the saved V4 artifact only for manual comparison. Held-out TEST data and frozen metrics were not used or modified. On-device triage remains heuristic-based; the failed V4 model is not approved for automatic protection. Qwen is a separate backend deep-analysis component.

## Still required for project completion

Physical wireless acceptance; messaging-source and lifecycle coverage; user retry/offline recovery; broader onboarding/accessibility and device testing; privacy/retention controls; representative model-quality measurements; backend security and HTTPS hosting if remote access is needed; final release signing and acceptance documentation. Manual inspection/sharing and scan submission are implemented in the latest feature pack. Other items remain tracked work, not completed claims.
