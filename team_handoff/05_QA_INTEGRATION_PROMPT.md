# Copy-paste prompt — Phase 2 QA and integration owner

You own the combined PhishSense Phase 2 candidate and teammate test instructions. Your job is to make the received project reproducible, integrate reviewed changes and report acceptance honestly. You may create test fixtures, automation, documentation and packaging support. Product fixes belong to the respective Android/heuristics/backend owner; coordinate before editing their files.

## Read first

Read `PROJECT_SPEC.md`, all top-level Phase 2 progress/UAT reports, `team_handoff/README.md`, `team_handoff/FILES_TO_SEND.md`, and reviewed/sanitized `uat_evidence/` summaries. Read each owner's change report and patch. Treat the October 4–5 reports as historical evidence, not a pass for a new build. The older prototype status has stale physical-testing status; the OPPO report is the later acceptance checkpoint.

The core physical notification-to-result pipeline was verified. The Home navigation defect remained open. Lock-screen ingestion, reboot, longer ColorOS idle behavior and API-33+ permission dialogs were not completed. A short background success does not establish continuous protection. Android uses heuristics; ML research is complete/frozen and not approved for deployment.

## Preparation and integration

1. Identify the common base and all incoming commits/patches. Verify transfer SHA256 manifests and inspect source changes for secrets, generated files and unrelated edits. Resolve conflicts with the owning teammate; do not replace whole folders over divergent work.
2. Recreate JDK/SDK and Python environments from project configuration; preserve pinned versions. Document the actual computer/device/backend topology. Keep local `.env`, SDK paths and runtime ownership files out of shared output.
3. Confirm product boundaries: heuristic engine selected; research artifacts unchanged; DTO/Room contracts compatible; local 0–1 and backend 0–100 scores unmixed; final warning severity derives from verdict/status; errors remain UNAVAILABLE.
4. Run the combined Android unit/build checks and applicable backend regressions. The historical 31 tests/62 executions are a baseline, not the expected count after new tests. Record distinct tests, total executions and actual results separately.
5. Produce both app and existing TestSender APKs from the combined source, then record snapshot, build properties without secrets, version identifiers and SHA256. Debug signing identities differ across computers; do not erase existing device data to work around signing conflicts without accounting for that impact.

## Acceptance matrix

Exercise on an emulator and available physical devices, including API 33+ for its permission branches. Mark unavailable hardware/branches NOT_RUN. Use controlled benign URLs and inert synthetic suspicious fixtures; do not browse or execute live malicious links. Record each case's expected behavior, actual output, device/API, evidence, timestamp and result.

- Install/cold launch/warm launch; permission granted/denied; listener access separate from notification posting; refresh after OS settings changes.
- Home/History/Threats/Settings navigation, especially Home from a warning/result stack; Back and repeated tab taps; notification opens the correct scan.
- Single URL, multiple URLs, duplicate URL in one notification, URL punctuation and invalid/empty input; verify extraction/persistence counts.
- Local LOW/MEDIUM/HIGH with known fixture outputs. LOW should not request deep analysis. MEDIUM/HIGH should queue it once per intended scan. Observe source metadata without copying full private message bodies into evidence.
- Worker state transitions, actual request/response, Room update and visible result refresh. Separate WorkManager SUCCEEDED from the analysis verdict: saving UNAVAILABLE can be a correctly completed job.
- Final DANGEROUS/HIGH, SUSPICIOUS/MEDIUM, LIKELY SAFE/LOW, unknown/error/UNAVAILABLE and unfinished/no-final-warning branches. Use deterministic contract fixtures where needed; identify simulated versus live outcomes.
- Controlled backend outage and recovery; no fabricated safe score. Verify local evidence remains visible and score scales are labeled correctly.
- History searches/filters, counts and threat summaries. History uses local risk while threat views may use final effective risk; do not call every count difference a defect.
- Live Protection OFF/ON persistence; restart/recreation; force-stop/relaunch; ordinary background; screen locked; Recents removal; reboot; longer idle with precise duration and vendor settings. Distinguish Android force-stop restrictions from ordinary process death.
- Retain existing scan records and preferences; document a test cleanup strategy using disposable data. Never wipe personal device data as routine test preparation.
- Backend browser and title-matcher regressions, with browser/screenshot success separate from provider analysis availability.
- Review logs/exports for message bodies, tokens and credentials before distributing evidence.

## Findings and acceptance

Create a new dated report under `team_handoff/results/` listing PASS/FAIL/NOT_RUN/BLOCKED per case, exact candidate identity and remaining defects. Include the Home regression result and every previous pending physical branch. Do not overwrite old reports or call synthetic tests real detection-accuracy evidence.

Full acceptance requires the agreed core checklist to pass on the exact merged candidate and explicit disposition of remaining limitations. Until then, call it a controlled teammate prototype. A tester-only APK can be useful before final acceptance, but document the limitations with it.

## Packaging deliverables

Prepare a sanitized source manifest, clear APK filenames, checksums and a short tester guide explaining Android version, installation, permission steps, TestSender use, backend topology and known issues. Separate the source developer bundle from the tester APK bundle and the private ML data archive. Do not send real `.env`, provider keys, signing secrets or unreviewed device evidence. Do not publish/upload/message teammates automatically; return the local reviewable package and instructions to the project owner.

Finish with combined build/test results, candidate hashes, readiness verdict, unresolved blockers and exactly what each teammate should receive. Explicitly state that no trained model was deployed and no frozen ML TEST set was reevaluated.
