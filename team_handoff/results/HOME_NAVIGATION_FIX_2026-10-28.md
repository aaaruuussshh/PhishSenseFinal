# Home navigation correction

## Change

The bottom navigation restored saved navigation state for every destination, including the start destination (`dashboard`). A saved tab back stack could therefore be restored when Home was selected, displaying History/Settings instead of the dashboard.

`MainActivity.kt` now sets `restoreState = destination.route != "dashboard"`. Home navigates to the start destination without restoring that unrelated stack. Other tabs retain their existing saved-state behavior. No detection, backend, persistence schema or permission behavior changed.

The same source change is present in the original project and the local verification copy. The wrapper and dependencies remain unchanged.

## Verification

- Debug APK assembled successfully with JDK 17 and Gradle 8.9.
- Emulator: initial Home, History -> result -> Back -> Settings -> Home, History -> Home, Threats -> Home, Settings -> Home, and repeated Home selection all passed.
- Updated APK installed on both emulator and OPPO A16 using `install -r`.
- Phone UI verification is pending unlock; device was on the lock screen during the attempted navigation check. No lock-screen bypass attempted.
- Database row hashes matched before/after installation and emulator navigation: all 19 phone and 28 emulator scan records retained with identical contents at the checked checkpoint.
- Unit-test suites were not rerun for this scoped navigation fix.

Fixed APK SHA256: `ebd6de37ba4b4653a93986eeda100e3e2edf7389f64005cb497f8e4af9416c7a`.

Artifact: `C:\Users\Aarus\Documents\Codex\2026-10-05\do-we-have-an-early-prototype\emulator_verification_2026-10-28\app\build\outputs\apk\debug\app-debug.apk`.

Raw private verification evidence is under `home_fix_evidence_2026-10-28/` in the local task workspace. Historical UAT reports and the PDF summary remain snapshots from before this correction; this note records the new result separately.
