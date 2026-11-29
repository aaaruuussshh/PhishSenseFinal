# Copy-paste prompt — Android correctness and lifecycle owner

You are fixing the existing PhishSense Phase 2 Android prototype. Your first task is the recorded Home navigation defect; your second is to make the remaining permission/lifecycle behavior reviewable and correctly tested. Preserve detection and backend contracts.

## Read and establish the baseline

Read `PROJECT_SPEC.md`, `PHASE2_PROGRESS_REPORT_2026-10-05.md`, `PHASE2_FINAL_OPPO_A16_UAT.md`, `PHASE2_FULL_EMULATOR_UAT.md` and `team_handoff/README.md`. Inspect `MainActivity.kt`, the complete `ui/`, warning and permission implementations, `ProtectionSettings.kt`, `PhishSenseApplication.kt`, listener, worker, repository and Room definitions. Read all relevant tests and manifests. Paths are under `app/src/main/java/com/phishsense/mobile/` unless stated otherwise.

The latest recorded device was OPPO A16, Android 12/API 31. Core notification-to-result behavior passed. Home selection after a warning/result stack could leave the screen on Settings; cold relaunch rendered Home. The report still says IN_PROGRESS. Reproduce against the actual received source and capture route/back-stack behavior; do not assume every Home navigation path is broken.

## Scope and constraints

Own navigation, app state refresh, permission/lifecycle handling and associated UI tests. Coordinate any listener/extractor change with the heuristics owner. Do not change heuristic signals/weights/0.35–0.60 thresholds, selected engine, backend scores/prompts/API, ML, Room schema or worker semantics to fix navigation. Preserve data and Live Protection preferences. No broad UI redesign or dependency upgrades.

V1–V4 ML are frozen and deployment is not approved. Do not integrate the existing ONNX file. Never analyze a suspicious URL in an Android WebView. Keep message bodies local and secrets out of the APK.

## Work

1. Establish a reproducible development setup on the new computer with the existing wrapper, JDK 17 and SDK 35. Record baseline build/test results and explain environment blockers accurately.
2. Reproduce Home navigation from Settings, Threats, History and a warning-opened result, including repeated taps and Back. Inspect top-level route selection, restored state, single-top behavior and result argument handling. Repair the smallest root cause; do not hide it by force-finishing/relaunching the activity or clearing app data.
3. Verify notification deep links identify the intended saved scan, survive activity recreation/cold launch, and do not produce duplicate screens or stale selection. Preserve normal Back behavior and tab state where appropriate.
4. Retain separate notification listener access and warning-posting permission states. On API 33+, exercise first request, grant, denial, no repeated automatic prompt, and refresh after OS-settings changes. On API 31 verify posting without requesting the newer runtime permission. Do not bypass OS permission or battery controls.
5. Verify Live Protection OFF blocks new processing and remains OFF after recreation/relaunch. Check existing persisted scans and preferences survive the change. Investigate state refresh issues without introducing unrelated data migrations.
6. Test lifecycle behavior on available devices: normal background, screen locked, Recents removal, reboot and longer idle intervals. Record device/vendor settings and duration. Distinguish force-stop from ordinary process death: Android may suppress work/listeners after a force-stop until user launch, and that must not be labeled an app defect without evidence. Do not claim reliable indefinite background protection from a 20-second run.
7. Retain final warning mapping by verdict/status, not numeric score: DANGEROUS->HIGH; SUSPICIOUS->MEDIUM; LIKELY SAFE->LOW; unknown/failed/unavailable->UNAVAILABLE. Keep backend 0–100 scores separate from local 0–1.
8. Add targeted regression coverage and run the relevant existing tests/build. On physical devices test only available supported branches; explicitly mark unavailable device coverage NOT_RUN. Use TestSender and controlled benign/synthetic cases; do not click live phishing links.

## Acceptance and deliverables

- Home consistently selects Home from the reproduced routes without losing scan data.
- Result notifications open the intended scan; Back/top-level navigation remain coherent.
- Permission states and Live Protection reflect actual OS/preferences, not optimistic defaults.
- No regression in heuristic routing, backend contract, warning severity or persistence.
- Minimal source/test patch and a new dated Android report under `team_handoff/results/`, with device/tool versions, exact reproduction, before/after evidence and unresolved coverage.

Do not overwrite historical UAT documents or declare all Phase 2 accepted based on this branch alone. If a reboot/lock/idle scenario cannot be tested, leave it pending and give the QA owner concrete steps. Provide build configuration and APK SHA256 for the artifact actually produced; a historical APK hash is not valid for a rebuilt candidate.
