# PhishSense teammate handoff

Prepared: 19 October 2026. Source review and documentation only; no builds, tests, servers or ML experiments were run to create this handoff. Progress evidence is principally from 4–5 October; teammates must check their received snapshot before claiming anything has passed on their computer.

## Start here

Send a **source project**, rather than just an APK, to anyone who will develop the application. Preserve its folder structure. The recommended transfer is one sanitized source snapshot for all teammates, with the large ML data archive sent separately to the ML owner. An APK is sufficient only for basic installation/testing.

The current app is a sideloaded academic prototype. Android uses `heuristic-v1`, not the research classifier. Notification URLs are assessed locally; MEDIUM/HIGH results queue backend analysis; LOW results stay local. Final backend verdicts and local risk scores are separate concepts.

Latest recorded physical status: core OPPO A16 flow verified; final acceptance incomplete. Home navigation after a warning/result stack is defective; lock-screen, reboot, prolonged background and some permission/verdict branches remain pending. Historical successes do not prove a backend is running today.

## Divide the work

| Teammate | Prompt | Responsibility | Priority |
|---|---|---|---|
| A | `01_HEURISTICS_PROMPT.md` | Android URL parsing/rules, explanations and regression coverage | Audit legitimate deep links and parsing before changing scores |
| B | `02_ML_PROMPT.md` | Preserve frozen research; prepare V5 data and evaluation plan | Data readiness first; no training or integration under this prompt |
| C | `03_ANDROID_PROMPT.md` | Navigation, permission/lifecycle correctness and app behavior | Reproduce and repair Home navigation |
| D | `04_BACKEND_PROMPT.md` | Backend setup, browser/error handling and contract reliability | Reproducible local operation on the new computer |
| E / integration owner | `05_QA_INTEGRATION_PROMPT.md` | Portable setup, release candidate and physical acceptance evidence | Close pending UAT without silently changing detection |

For a smaller team, combine C and E. Keep one reviewer responsible for shared contracts and the final merged candidate. Heuristics work and ML research can proceed independently because they are separate implementations.

**How to use:** send `README.md`, `FILES_TO_SEND.md`, the assigned prompt and its required source bundle. The teammate opens the received project root in their coding assistant and pastes the entire assigned prompt. Every prompt includes the common constraints so it can stand alone. Do not launch all five prompts in one checkout at the same time.

## Files and transfer

`FILES_TO_SEND.md` lists the exact folders/files, role-specific additions, exclusions, optional APKs, dependency setup and backend connectivity options. Paths inside these handoff documents are relative to the **received project root**, making them usable on another computer. The original root is `C:\Users\Aarus\OneDrive\Documents\ChatGPT\EL sem3`.

Never put real `.env` files, API keys, signing secrets or device backups in the shared archive. Recipients create their own local configuration. Screenshots/logs may contain message metadata and URLs; review evidence before sharing it.

## Frozen research decision — retain verbatim

```text
PHISHSENSE_URL_ML_RESEARCH = COMPLETE
V1 = FROZEN_RESEARCH_BASELINE
V2 = FROZEN_REPRESENTATION_REPAIR
V3 = FROZEN_MULTI_SOURCE_HOLD
V4 = FROZEN_FAILED_EXTERNAL
ONNX_DEPLOYMENT = NOT_APPROVED
ANDROID_ML_INTEGRATION = NOT_APPROVED
ROOT_CAUSE = LEGITIMATE_DEEP_LINK_UNDERREPRESENTATION
FUTURE_WORK = V5 requires substantial real benign deep-link training data
              from multiple independent sources
```

V4's 30 features, Logistic Regression C=1.0, no calibration, T_MEDIUM=0.1629 and T_HIGH=0.6888 are historical frozen settings. They are not Android heuristic settings. Old V1 README commands can start training; do not execute them as setup or delete test locks. The existing V1 ONNX file is not an approved deployment artifact.

## Coordination and integration rules

1. Use one shared source snapshot/version as the base. Record its identifier or SHA256 manifest. Do not initialize over or replace an existing repository.
2. Each person uses a separate branch, such as `codex/heuristics-review`, `codex/ml-v5-data-plan`, `codex/android-navigation`, `codex/backend-reliability` or `codex/phase2-acceptance`.
3. Share source changes through a private Git remote if available; otherwise send a patch plus an explicit file manifest and base identifier. Do not merge by copying entire divergent folders over each other.
4. One owner edits a shared file at a time. `UrlExtractor.kt` is owned by heuristics; Android coordinates listener changes with that owner. Risk interfaces, API DTOs, Room schema and worker transitions require joint review before modification.
5. Preserve historical reports, model files, test locks and metrics. Write new dated reports for new runs; record commit, tool versions, commands, device and actual outcomes.
6. A teammate's tests support their branch only. The integration owner runs the agreed acceptance checks on the combined candidate before claiming readiness.
7. Keep local 0–1 scores and backend 0–100 scores distinct. Use verdict/status mapping for final warning severity. UNAVAILABLE is never a safe verdict.
8. Keep suspicious URLs out of Android WebViews. Keep full notification bodies on-device. No backend/provider secret belongs in the APK.

## Suggested sequence

First get clean builds and local backend setup reproducible; preserve a baseline. Android fixes the known navigation issue while heuristics audits parsing and false positives. ML prepares a data proposal without reopening frozen models. Backend verifies the known Chromium/title repairs. Merge app/backend changes, then run physical UAT on the exact combined artifact. ML training remains a separate future decision.

## What this handoff does not claim

No source archive or remote repository was created by preparing these files. No application code, thresholds, models or historical results were changed. The file list is a packaging guide, not evidence that a recipient already has a complete environment.
