# PhishSense phone and backend presentation checks

Device: OPPO A16 / CPH2269, serial IFZ5IJF6G6W4QSGM. Updated debug APK installed without clearing app data. Notifications were generated with PhishSense Test Sender, not actual SMS, WhatsApp or Gmail messages in this pass.

## Observed phone results

| Notification URL | Local band / score | Deep result | Portal request |
|---|---|---|---|
| `https://sbi.bank.in/` | LOW / 0 | Local only | None, as designed |
| `https://www.hdfc.bank.in/` | LOW / 0 | Local only | None, as designed |
| `https://www.microsoft.com/` | LOW / 0 | Local only | None, as designed |
| `https://rnicrosoft.example/verify` | MEDIUM / 0.35 | DANGEROUS / 63.75 | Recorded and complete |
| `https://sbi-account-verify.example/login` | HIGH / 0.60 | DANGEROUS / 67.5 | Recorded and complete |
| Long URL below | HIGH / 0.66 | DANGEROUS / 86.25 | Recorded and complete |
| `https://amazon-login-security.example/signin` with USB backend tunnel removed | HIGH / 0.60 | UNAVAILABLE / null score | No request reached portal |
| `https://paypal-account-verify.example/login` after tunnel restored | HIGH / 0.60 | AI_UNAVAILABLE / null score | Recorded; backend reachable, AI unavailable |

Long HIGH example, including its preserved query:

```text
https://login-security-12345.account.portal.secure.example/verify?payment=wallet&update=secure&signin=confirm
```

The synthetic `.example` cases are controlled URL-structure demonstrations. They do not test captured malicious page content or establish performance on live phishing. Their backend evidence mode was URL_TEXT_ONLY. Scores are observed outcomes, not stable promises of Gemini output on every run.

## Bank issue found and corrected

Initial backend checks incorrectly returned DANGEROUS for official SBI and HDFC URLs when page capture failed. The URL-only AI wrongly treated their current domains as impersonators. These failed checks remain in the audit log as historical evidence.

Corrections:

- Added HDFC's verified `hdfc.bank.in` domain to the backend's existing exact-domain policy.
- Changed `www.` handling to remove only a leading prefix, rather than arbitrary occurrences inside the hostname.
- On known official domains, capture failure now returns AI_UNAVAILABLE with null score and a clear content-verification limitation. It does not convert capture failure into a safe verdict.
- Added current SBI domains to the Android heuristic's official SBI domain set. No thresholds or ML models changed.

Live backend retests of official SBI and HDFC both returned LIKELY SAFE / 5, with PAGE_CAPTURE. The existing backend policy skips Gemini for trusted captured domains; this is not evidence of independent Gemini validation.

Official-domain references: [SBI migration notice](https://bank.sbi/redirect/?link_id=gbja_in_sbi_2), [HDFC official website](https://www.hdfc.bank.in/).

## Portal verification and SQLite evidence

- USB routing: device port 8000 → laptop console port 8765 → original backend port 8000.
- Actual phone escalations appeared in the portal as PROCESSING and then completed with the same scores/verdicts saved by Android.
- The backend audit is persistent SQLite at `data/backend_audit.sqlite3`, table `analysis_requests`.
- A consistent phone snapshot was exported after pending workers finished, while the app was stopped, then the app was reopened. SQLite `integrity_check` passed. Snapshot: `data/android_demo_snapshot.sqlite3`.
- Portal's Android SQLite tab now uses this new snapshot. It remains a snapshot, not automatic phone synchronization. Backend request updates are live every four seconds.
- The console now forwards GET /health as well as POST /analyze, including Android's port-8000 Host header. Unreachable upstream health returns HTTP 503.
- Audit history retains pre-fix failures; use timestamps and the latest tests when presenting the correction.

## Checks and artifacts

- Android: 33 tests passed; `assembleDebug` succeeded.
- Backend/console: five regression tests passed, including actual FastAPI routing with controlled capture failure, domain impersonation boundary checks and proxy persistence tests.
- APK: `../output/PhishSense_Demo_2026-10-29.apk`
- APK SHA256: `BE055DC0AEC1550B0CA45B2A4C38CDFFAC56261AEBBE71A669B2657D65561D26`
- Phone test results: `data/phone_checks/results.json` (only this pass's new scan rows, sender omitted).

## Presentation sequence

1. Keep laptop awake, phone USB-connected and unlocked, original backend and console running. Open http://127.0.0.1:8765 .
2. Open the Android SQLite tab and explain Room's `scans` schema and the LOW rows. Its export time and historical nature are visible.
3. Show an official URL as LOW on the phone; explain why it produces no backend request.
4. Send a controlled suspicious URL through Test Sender. Watch the portal request and then the phone result. Existing completed examples remain available if Gemini becomes unavailable.
5. Click a portal row to show stored JSON evidence, HTTP status, duration, verdict and score. Show the schema tab's INSERT/UPDATE explanation.
6. Explain the unavailable result using the recorded disconnected and AI-unavailable cases.

## Limits still present

This prototype is not foolproof. One connected recovery request returned AI_UNAVAILABLE, so AI availability cannot be guaranteed for tomorrow. Bare domains without http(s) are still outside the extractor's supported format. Only notification-visible text is inspected. This pass did not retest real SMS, WhatsApp or Gmail delivery, every bank URL, Live Protection toggling or notification deduplication. The backend still has existing URL-only fallback and scoring limitations. No claim of production readiness or phishing-detection accuracy follows from these execution checks.
