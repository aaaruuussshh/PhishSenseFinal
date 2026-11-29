# Copy-paste prompt — backend setup and reliability owner

You are the PhishSense backend teammate. This assignment explicitly authorizes bounded changes to the existing Phase 1 backend for Phase 2 setup/reliability and its focused tests. It does not authorize redesigning detection, changing prompts or thresholds, or deploying a public service.

## Read first

Read `PROJECT_SPEC.md`, `PHASE2_PROGRESS_REPORT_2026-10-05.md`, `PHASE2_FINAL_OPPO_A16_UAT.md`, `team_handoff/FILES_TO_SEND.md` and the three backend UAT reports under `uat_evidence/`: `BACKEND_BENIGN_REAL_WORLD_UAT.md`, `BACKEND_BROWSER_RELIABILITY_RETEST.md`, and `BACKEND_TITLE_FALSE_POSITIVE_FIX.md`. Read all backend source/setup scripts and existing tests. Read Android `network/PhishSenseApi.kt`, `network/dto/AnalyzeDtos.kt`, `network/BackendRepository.kt` and `model/DeepScanModels.kt` as the consumer contract.

## Current behavior and constraints

FastAPI serves `/health` and `/analyze`; the app sends a URL and existing preliminary-report shape. Backend risk scores use a different scale from local Android scores. Preserve verdict strings, nullable/error behavior and DTO compatibility. Backend/provider failures must never become a fabricated safe result. Screenshots can support backend analysis but are not stored as Android screenshot evidence.

The known Windows Chromium failure was repaired by removing `--single-process`. A broad title-word match falsely flagged “Phishing - Wikipedia”; the repair uses explicit warning/interstitial phrases with shared boundary-aware matching. Preserve both repairs and their regression cases. AI may be skipped by existing trusted-domain logic, so a screenshot success does not prove an AI call succeeded.

Do not modify Android, ML, heuristic thresholds, backend scoring policy, Gemini prompts, trusted-domain policy or authentication contract as a side effect of reliability fixes. V1–V4 ML remain frozen; no ONNX integration. No production deployment or bulk scanning.

## Work

1. Create a fresh Python 3.11 environment using `requirements.txt`; install the matching Playwright Chromium. Record dependency/browser versions and source snapshot. Do not copy an old `.venv` or silently upgrade dependencies to fix setup.
2. Configure `.env` locally with authorized credentials. Verify loading happens before key-manager initialization; inspect key presence without logging values. Read `.env` variable names in source. Missing/exhausted credentials must be reported honestly. Never commit or place provider keys in an APK.
3. Verify the received start/stop/restart scripts identify only the backend process they own and fail clearly when port 8000 belongs to another process. Preserve ownership/cleanup logic; do not kill unrelated services. Document bind address and the controlled network used.
4. Run local health and controlled analysis checks. Confirm request parsing and Android-compatible response shape for complete, pending/unavailable/error and malformed response situations as applicable. Use deterministic mocks for provider failure paths and a small benign live smoke test only when credentials/network access are authorized.
5. Confirm browser launch remains free of `--single-process`; reproduce navigation/screenshot behavior on the recipient OS and ensure browser resources close on success, timeout and exceptions. Diagnose before editing; keep fixes small.
6. Retest the title matcher with benign discussion/article titles and explicit warning-page titles. Do not implement Wikipedia-specific exceptions, generic “phishing” overrides or new score tuning. Preserve the existing title warning contract.
7. Examine timeout, empty page, browser failure, malformed AI output, exhausted quota and connection interruption paths. Ensure null/unknown results are represented consistently and do not present completed safe analysis. Add focused regressions for any changed path.
8. Document a teammate setup topology: USB adb reverse, emulator host address, or separately configured controlled LAN. Explain that phone loopback does not reach the PC without a bridge. Do not expose this backend publicly or add public tunnels under this task. Flag redirect/SSRF/network-isolation requirements as blockers for any future shared internet deployment rather than quietly treating a local browser scanner as production-ready.
9. Run existing focused tests and new regressions relevant to the patch. Record browser and AI outcomes separately. Do not infer general phishing detection accuracy from a small benign regression set.

## Deliverables

- A reproducible setup/runbook with placeholders and no real credentials.
- Minimal backend patch/tests for demonstrated setup or reliability defects, if any.
- New dated report under `team_handoff/results/` with exact environment, commands, endpoints exercised, before/after evidence and remaining blockers.
- Contract compatibility notes for Android/QA, including error/status/null-score behavior and whether actual Gemini analysis was available.

If setup is already correct, deliver evidence and documentation without inventing a code change. Preserve historical reports and frozen metrics. State what was and was not tested. A local health pass is not proof of remote teammate access or production readiness.
