# Verification

Verified on 2026-10-29.

- Three automated tests passed using a controlled HTTP upstream: response forwarding including Android port-8000 Host handling; SQLite persistence of AI_UNAVAILABLE with null score; screenshot/key omission; HTTP rejection stored as ERROR; cross-origin rejection without a database insert.
- Console started on localhost:8765 and loaded in the in-app browser.
- Existing phone SQLite snapshot opened read-only: 19 scans. This is not a new phone capture.
- Original FastAPI backend started on localhost:8000. The normal PowerShell launcher failed on a CIM access restriction, so the existing venv ran `python -B -m uvicorn server:app --host 127.0.0.1 --port 8000` from its backend directory instead.
- A real browser submission of https://example.com passed through the console to the existing backend, returned COMPLETE / LIKELY SAFE / 5.0, and persisted to the console SQLite database. Evidence mode was URL_TEXT_ONLY; no page capture or successful vision analysis is claimed.
- Android source, APK, ML models and backend scoring code were not modified.
- Live notification → phone → console routing has not been exercised in this implementation pass. README provides the reversible adb route commands.

Long-running sessions for this implementation: console and original backend. Stop each with Ctrl+C when finished.
