# Phase 2 prototype status

## Implemented

- Notification URL ingestion, deterministic local URL-risk engine, and safe local warnings.
- Room scan persistence with dashboard statistics, history, and per-scan result details.
- WorkManager deep-scan lifecycle and isolated Retrofit DTO/API/repository layer.
- Live Protection is persisted and prevents new listener events from being processed when off.

## Verified

- `gradlew.bat test`: PASS (20 unit tests, 0 failures)
- `gradlew.bat assembleDebug -PphishSenseBackendBaseUrl=http://127.0.0.1:8000/`: PASS
- APK: `app/build/outputs/apk/debug/app-debug.apk`

## Backend status

`phase1_backend/server.py` now loads `.env` before importing `key_manager`. The Python 3.11 `.venv` has the pinned requirements and Playwright Chromium installed. The backend started locally with 5 Gemini key names detected; no key values were exposed. `KAVACH_API_KEY` is not configured, and the unauthenticated safe request succeeded.

Verified locally: `GET /health` returned HTTP 200. `POST /analyze` for `https://example.com` ran Playwright and Gemini successfully and returned HTTP 200 with verdict `LIKELY SAFE`, a numeric `totalRiskScore`, and the expected forensic/Gemini analysis structure. Backend AI-unavailable responses preserve nullable `totalRiskScore`; Android mapper tests pass for nullable scores and map AI-unavailable/network failures to `UNAVAILABLE`. Debug builds accept `phishSenseBackendBaseUrl` as a Gradle property, and cleartext traffic is allowed only in the debug manifest.

The debug APK was assembled with `-PphishSenseBackendBaseUrl=http://127.0.0.1:8000/`. `adb reverse`, APK installation, and notification-to-result end-to-end testing remain pending because `adb devices` reported no attached device.

Local startup from `phase1_backend/`: `python -m uvicorn server:app --host 0.0.0.0 --port 8000`. A physical phone must use the PC LAN IP, `adb reverse`, or a deployed URL—not `localhost`.

## Physical test

`PHYSICAL_DEVICE_TEST=PENDING`: ADB is installed, but no Android device was attached during this integration pass. No APK installation or physical-device flow is claimed as verified.

## Remaining Phase 2 work

- Connect the OPPO A16, run `adb reverse tcp:8000 tcp:8000`, install the debug APK, and verify the notification-to-backend-to-result flow using `https://example.com`.
- Verify the backend-unavailable state on the physical device; unit-level failure mapping is verified, but the UI flow has not been exercised on-device.
- Replace `HeuristicUrlRiskEngine` with a real ONNX implementation only after receiving `url_classifier.onnx`, its feature schema, and test vectors.

## Local Backend Commands

Start: `.\phase1_backend\start_backend.ps1`
Stop: `.\phase1_backend\stop_backend.ps1`
Restart: `.\phase1_backend\restart_backend.ps1`
