# PhishSense backend inspection interface

This local interface demonstrates real backend requests and SQLite persistence. It does not change Android or the original backend's scoring. Python standard library only; no package installation is needed.

## Start

1. Start the existing backend in its usual terminal with `phase1_backend/start_backend.ps1`. It listens on port 8000. Its existing `.env` remains in that project.
2. From this directory run `python console.py` (or use the backend virtual environment's Python).
3. Open http://127.0.0.1:8765 . The interface binds only to localhost.
4. Submit a controlled URL. Observe PROCESSING → COMPLETE, AI_UNAVAILABLE or ERROR and click the request to inspect its stored evidence. Backend errors never become a successful result in the console.

The form bypasses Android's local routing and submits directly to the backend. It is a backend demonstration, not a notification detection test. If the backend requires X-API-Key, enter it into the password field; it remains in browser memory and is forwarded but never saved to the database.

## Show Android storage

Android already uses Room over SQLite, table `scans`, schema version 1. Its DAO uses INSERT OR REPLACE and SELECT ordered by timestamp. These records include LOW scans that never reach the backend.

Start with `python console.py --android-db "C:\path\to\consistent\phishsense.db"`. Use an exported, consistent SQLite backup. For an active WAL database, exporting just its main file may omit recent records; use Android Studio Database Inspector's export facility or a SQLite backup that includes committed WAL data. The console opens the supplied database read-only and displays its actual schema and newest 500 rows. It omits sender identity. Snapshot file modification time is shown, not claimed as acquisition time. This is a historical snapshot, not live phone synchronization.

## Capture phone requests live

With the original backend on 8000 and this console on 8765, direct the device's existing port-8000 tunnel through the console:

```powershell
adb -s DEVICE_SERIAL reverse tcp:8000 tcp:8765
```

The debug app must already use http://127.0.0.1:8000/ . Send a notification with a controlled MEDIUM/HIGH URL. Its POST /analyze goes phone → console (8765) → existing backend (8000). Responses retain the original successful backend JSON, including screenshot data; screenshot bytes are excluded from audit storage. Requests sent directly to backend 8000 are not recorded here. No claim is made that all historical requests have been captured.

Restore the original tunnel after the demonstration:

```powershell
adb -s DEVICE_SERIAL reverse tcp:8000 tcp:8000
```

## Explain the two databases

* Existing Android database: Room `scans`, persistent app scan history, stored on the device.
* New console database: `data/backend_audit.sqlite3`, table `analysis_requests`, persistent request audit on the laptop. This was added for inspection; the original FastAPI backend had no scan-history database.
* The audit stores URL, request ID, UTC received time, status, response HTTP code, elapsed time, verdict, score, evidence mode and JSON evidence. It excludes API keys, screenshots and message bodies. URL paths and queries are preserved. Raw request preliminary metadata is not persisted.
* Evidence mode PAGE_CAPTURE means a screenshot was returned, not proof that Gemini vision ran: trusted-domain handling can skip Gemini. URL_TEXT_ONLY means no screenshot was returned. AI availability and reasoning are visible in the response JSON.
* Console IDs identify proxy requests; they are not Android scan IDs. Match a phone demonstration by URL and timestamp, not by asserting a shared identifier.
* Existing scoring and fallback limitations remain. A returned verdict is evidence of execution, not an accuracy certification.

## Storage queries for the mentor

```sql
PRAGMA table_info(analysis_requests);
SELECT id, received_at, url, status, verdict, risk_score, evidence_mode
FROM analysis_requests ORDER BY received_at DESC;

-- Against an Android snapshot:
PRAGMA table_info(scans);
SELECT scanId, url, localRiskLevel, localUrlScore, deepScanStatus, finalVerdict
FROM scans ORDER BY timestamp DESC;
```

The UI provides fixed read-only queries. It does not expose a general SQL execution endpoint. Requests still processing when the console is stopped remain PROCESSING; they are not automatically replayed. A proxy timeout is logged as ERROR even if the upstream later completes. The console is intended for a local supervised presentation.
