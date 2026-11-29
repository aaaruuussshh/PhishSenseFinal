# Files to send and setup on another computer

All paths below are relative to the received PhishSense project root. Preserve relative paths; do not flatten source folders. This checklist was prepared on 19 October 2026 from the current local tree.

## 1. Recommended source bundle — all developers

Copy these folders/files as a single root folder, subject to the exclusions below:

| Include | Why |
|---|---|
| `PROJECT_SPEC.md` | Architecture, privacy and scope rules |
| `PHASE2_PROTOTYPE_STATUS.md` | Earlier implementation context; some status is stale |
| `PHASE2_PROGRESS_REPORT_2026-10-05.md` | Consolidated progress and limitations |
| `PHASE2_FULL_EMULATOR_UAT.md` | Emulator behavior and historical findings |
| `PHASE2_FINAL_OPPO_A16_UAT.md` | Latest recorded physical acceptance gaps |
| `team_handoff/` | This guide and all five teammate prompts |
| `settings.gradle.kts`, `build.gradle.kts`, `gradle.properties` | Android build configuration; inspect for locally added secrets before copying |
| `gradlew`, `gradlew.bat`, `gradle/wrapper/` | Wrapper scripts, JAR and properties; keep all of them |
| `app/build.gradle.kts` and `app/src/` | Full application source, manifests, resources and unit tests |
| `PhishSenseTestSender/` excluding build/cache/local configuration | Existing controlled notification sender and its independent Gradle wrapper |
| `phase1_backend/` excluding secrets/environments/runtime files | FastAPI code and setup scripts |
| `ml/README.md`, `ml/DATA_REQUIRED.md`, `ml/requirements.txt`, `ml/requirements-lock.txt` | ML context and dependency information; old training examples are historical |
| `ml/reports/` | Frozen reports, metrics, preservation manifests and test locks; private team access |

Also include existing tracked build support/configuration files if the snapshot contains additional ones. Retain any applicable `AGENTS.md` or local project instructions if present in the snapshot; none was identified in the source inventory used for this guide. Respect the exclusions even if making a full folder copy.

This shared bundle avoids missing imports or Gradle/plugin configuration when teammates work from different computers. ML source/artifacts/data can be a separate research archive.

## 2. Role-specific minimum and key files

### A. Heuristics owner

Send the common Android project above, rather than only a few Kotlin files. Important edit/review locations:

```text
app/src/main/java/com/phishsense/mobile/risk/HeuristicUrlRiskEngine.kt
app/src/main/java/com/phishsense/mobile/risk/UrlRiskEngine.kt
app/src/main/java/com/phishsense/mobile/risk/UrlRiskEngineProvider.kt
app/src/main/java/com/phishsense/mobile/risk/OnnxUrlRiskEngine.kt
app/src/main/java/com/phishsense/mobile/risk/model/
app/src/main/java/com/phishsense/mobile/message/url/UrlExtractor.kt
app/src/main/java/com/phishsense/mobile/message/service/PhishSenseNotificationListenerService.kt
app/src/main/java/com/phishsense/mobile/data/ScanRepository.kt
app/src/test/java/com/phishsense/mobile/risk/HeuristicUrlRiskEngineTest.kt
app/src/test/java/com/phishsense/mobile/message/url/UrlExtractorTest.kt
uat_evidence/BENIGN_REAL_WORLD_FALSE_POSITIVE_UAT.md
```

ML data/model files are not needed to develop the Kotlin heuristic engine. Send the frozen decision and summary reports so that no one substitutes a failed research model.

### B. ML owner — research archive

For planning from reports, send `ml/src/`, `ml/tests/`, `ml/tests_v2/`, both requirements files, README/DATA_REQUIRED, `ml/reports/` and the handoff documents. For a complete research backup and provenance/domain-exclusion work, also send **all** `ml/artifacts/` and **all** `ml/data/`, privately and subject to source redistribution terms. A report-only bundle is enough to start the default planning task; it is not enough to reproduce corpus provenance checks.

Important existing artifacts:

```text
ml/artifacts/model_metadata.json
ml/artifacts/model_metadata_v2.json
ml/artifacts/model_metadata_v3.json
ml/artifacts/model_metadata_v4.json
ml/artifacts/feature_schema.json
ml/artifacts/feature_schema_v2.json
ml/artifacts/feature_schema_v3.json
ml/artifacts/feature_schema_v4.json
ml/artifacts/feature_test_vectors.json
ml/artifacts/phishsense_url_v1.joblib
ml/artifacts/phishsense_url_v1.onnx
ml/artifacts/phishsense_url_v2.joblib
ml/artifacts/phishsense_url_v3.joblib
ml/artifacts/phishsense_url_v4.joblib
ml/artifacts/v4_ablation_*.joblib
```

The existing models are preserved evidence. The presence of a joblib/ONNX file is not deployment approval. Only load trusted project model files; pickle/joblib loading executes Python serialization code.

Existing data inventory to preserve privately:

```text
ml/data/raw/PhiUSIIL_Phishing_URL_Dataset.csv
ml/data/processed/                 # train.csv, validation.csv, test.csv
ml/data/processed_v2/              # train.csv, validation.csv, test.csv
ml/data/processed_v3/              # train.csv, validation.csv, internal_reference_test.csv
ml/data/external/original_registered_domains.txt
ml/data/external/tranco/           # top-1m.csv.zip, source_provenance.json
ml/data/external/phishtank/        # online-valid.csv.gz, source_provenance.json
ml/data/external/iscx_url2016/All.csv
ml/data/external/commoncrawl_benign/dataset2.csv
ml/data/external/v4_fresh/         # frozen feeds, scores, provenance and domain exclusions
```

In particular retain `ml/data/external/v4_fresh/global_development_registered_domains.txt`, `openphish_community_feed.txt` and `openphish_provenance.json` for historical contamination checks. Copying a frozen TEST file for archival integrity does **not** authorize opening it, rescoring it, optimizing against it or using it for V5 training. Keep such files read-only and outside any new automated data-loader glob.

Retain every `*test_lock.json` and preservation/selection/split manifest under `ml/reports/`. Do not copy only the selected model and drop its provenance. Check licenses/registration terms before redistributing raw third-party datasets; if restricted, send checksums, provenance and instructions to obtain the same source through the authorized channel.

### C. Android owner

Send the complete Android/TestSender source bundle and UAT reports. Especially:

```text
app/src/main/java/com/phishsense/mobile/MainActivity.kt
app/src/main/java/com/phishsense/mobile/NotificationPermissionPolicy.kt
app/src/main/java/com/phishsense/mobile/ProtectionSettings.kt
app/src/main/java/com/phishsense/mobile/PhishSenseApplication.kt
app/src/main/java/com/phishsense/mobile/ui/
app/src/main/java/com/phishsense/mobile/warning/
app/src/main/java/com/phishsense/mobile/worker/
app/src/main/java/com/phishsense/mobile/network/
app/src/main/java/com/phishsense/mobile/data/
app/src/main/java/com/phishsense/mobile/model/
app/src/main/AndroidManifest.xml
app/src/debug/AndroidManifest.xml
app/src/test/
```

### D. Backend owner

Send the complete sanitized `phase1_backend/`, the Android `network/` and `model/` source for contract reference, and these evidence files:

```text
phase1_backend/server.py
phase1_backend/heuristic_engine.py
phase1_backend/key_manager.py
phase1_backend/requirements.txt
phase1_backend/runtime.txt
phase1_backend/start_backend.ps1
phase1_backend/stop_backend.ps1
phase1_backend/restart_backend.ps1
phase1_backend/benchmark.py
phase1_backend/tests/test_title_warnings.py
uat_evidence/BACKEND_BENIGN_REAL_WORLD_UAT.md
uat_evidence/BACKEND_BROWSER_RELIABILITY_RETEST.md
uat_evidence/BACKEND_TITLE_FALSE_POSITIVE_FIX.md
```

### E. QA/integration owner

Send the common source bundle, the complete **reviewed/sanitized** `uat_evidence/`, both current debug APKs if direct installation is desired, and the other owners' change reports/patches. Reports contain original computer paths; substitute the recipient's root rather than creating those original absolute paths. Device/database/log artifacts may contain private metadata; remove unrelated user data before sharing. Do not modify the originals to sanitize a copy.

## 3. Exclude from normal transfer

- Real `.env`, `.env.*` containing values, API/provider credentials, service account files, tokens and private signing keys/keystores.
- Every `.venv/`, `venv/`, `.gradle/`, `.kotlin/`, `build/`, `__pycache__/`, `.pytest_cache/`, `*.pyc` and dependency cache. Explicitly selected APKs are an exception to excluding build outputs.
- `local.properties`, machine SDK/JDK paths, IDE workspace state and `*.iml` files.
- `phase1_backend/.backend-owner.json`, process IDs, live runtime logs, device backups and live Room databases.
- Personal notification screenshots/dumps and unreviewed logcat or server logs.
- An arbitrary `.git/` folder copied from a dirty checkout. Use an actual private clone/remote workflow if sharing history; inspect history for secrets before distributing it.

The backend's existing `.gitignore` is not a complete team-wide exclusion policy. Do not assume an ordinary ZIP or `git add .` will automatically exclude every sensitive file.

## 4. Recipient setup — Android

Use Android Studio, JDK 17 and Android SDK/platform-tools with compile SDK 35. Preserve the pinned wrapper/plugin/dependency versions; do not upgrade simply to open the project. Let Android Studio create the new machine's `local.properties`. Internet access may be needed for dependencies. These commands are setup guidance and were not run while preparing the handoff:

```powershell
# From the received root, after configuring the local JDK/SDK:
.\gradlew.bat assembleDebug -PphishSenseBackendBaseUrl=http://127.0.0.1:8000/

# TestSender is a separate Gradle project:
Set-Location .\PhishSenseTestSender
.\gradlew.bat assembleDebug
```

Grant Notification Access on the test phone and enable warning notifications. API 33+ also has the normal runtime posting permission. Install on Android 8/API 26 or later. A different computer's debug signing key can cause `INSTALL_FAILED_UPDATE_INCOMPATIBLE` against an existing installation. Use the same deliberately managed team signing identity or uninstall on a disposable test device after accounting for data loss; never force an uninstall of a teammate's valued data.

## 5. Recipient setup — backend and ML

Python 3.11 is the recorded project environment. Create fresh environments rather than copying Windows virtual environments:

```powershell
# Backend, from project root:
py -3.11 -m venv phase1_backend/.venv
& .\phase1_backend\.venv\Scripts\python.exe -m pip install -r phase1_backend/requirements.txt
& .\phase1_backend\.venv\Scripts\python.exe -m playwright install chromium

# ML environment only; this command does not train or evaluate:
py -3.11 -m venv ml/.venv
& .\ml\.venv\Scripts\python.exe -m pip install -r ml/requirements-lock.txt
```

Backend owner creates `phase1_backend/.env` locally. Supported variable names found in source include `GEMINI_API_KEY` or numbered `GEMINI_API_KEY_1` through `GEMINI_API_KEY_10`, optional `KAVACH_API_KEY`, and `ALLOWED_ORIGIN`. Obtain actual values separately. At least one usable Gemini key is currently required by the key-manager initialization. A blank placeholder is not a functioning backend. Do not print keys when debugging setup.

Run the provided backend start script from the received copy once configured. It expects the local `.venv` and `.env`; it binds to `0.0.0.0:8000`, so review access on the chosen network. Use the stop/restart scripts for that copy; do not terminate unrelated port owners. Review scripts before execution.

For an attached physical Android phone, the recorded development topology is:

```powershell
adb devices
adb -s <YOUR_DEVICE_SERIAL> reverse tcp:8000 tcp:8000
```

Use the actual chosen device serial, not the original owner's device ID. The APK's `127.0.0.1` is the **phone**, and reaches the PC backend only when the bridge is established. For the standard Android emulator, a build can instead use `http://10.0.2.2:8000/`. A LAN endpoint requires a separately configured build using the development computer's reachable address and deliberate firewall/network configuration. Base URLs require a trailing slash. Debug cleartext policy must match the chosen HTTP setup; do not broaden production policy indiscriminately.

`phishSenseBackendApiKey` is an existing build property, but values embedded in an APK are recoverable. Do not put a provider key or production shared secret in it. An authenticated shared deployment needs a separately reviewed credential design. Local USB testing does not constitute an internet-accessible teammate backend.

## 6. Optional tester-only APK bundle

Copy the two files below under unambiguous names in a separate transfer folder:

| Original path | Suggested transfer name |
|---|---|
| `app/build/outputs/apk/debug/app-debug.apk` | `PhishSense-debug.apk` |
| `PhishSenseTestSender/app/build/outputs/apk/debug/app-debug.apk` | `PhishSenseTestSender-debug.apk` |

Include installation/permission steps, the known Home issue and the backend connectivity limitation. APKs alone do not allow source development. Recompute SHA256 on the files actually sent; do not reuse a historical hash after rebuilding.

## 7. Transfer acceptance checklist

Sender: record snapshot/commit, file list, artifact/data SHA256, exclusions and known gaps. Review metadata and licensing. Receiver: compare hashes, confirm wrappers and source folders exist, create local environments/configuration, and report missing files. Hash comparison verifies the transfer, not application correctness. Keep frozen TEST sets and old models out of new experimental loaders. Share subsequent work as reviewed patches/commits plus dated evidence.
