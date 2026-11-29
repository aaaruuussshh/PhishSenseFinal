# Experimental ML comparison: implementation and verification

The app now includes **Home → Experimental ML**, explicitly authorized by the user as a research comparison. It uses the actual frozen V4 Logistic Regression model through the configured backend and displays that result beside the existing local heuristic assessment.

## Implemented behavior

- Manual URL entry and short/deep example controls.
- Read-only inference with the saved V4 pipeline: original scaling, 30 original features, C = 1.0, no calibration, research thresholds 0.1629 and 0.6888.
- Original frozen URL normalization, preserving meaningful paths and queries.
- Model/schema SHA-256 checks before inference and contract checks on both backend and Android.
- A visible failed-external-validation notice, uncalibrated raw output, research band and expandable feature values.
- Execution through the existing ML Python environment, with a bounded timeout and unavailable state.
- No website capture, Gemini/Qwen call, new model fitting, calibration, threshold tuning, ONNX export or on-device model payload for this feature.
- No automatic notification scoring by V4, warning generation, normal history insertion or normal protection-audit insertion from the comparison action.

## Executed checks

| Check | Observed result |
|---|---|
| Android debug unit suite | 51 tests, zero failures/errors/skips |
| Android release unit suite | 51 tests, zero failures/errors/skips; 51 distinct tests run in two variants |
| APK builds | Debug and unsigned release succeeded; release vital lint passed |
| Backend suite | 31 tests passed, including authorization and isolation of the research endpoint |
| Portal/Wi-Fi suite | 8 tests passed, including research forwarding without protection-audit insertion |
| Frozen inference fixture suite | 4 tests passed using unlabelled synthetic inputs, including feature/normalization parity and hash rejection |
| Live LAN endpoint | Two synthetic example.com inputs completed through the phone API and actual frozen classifier |
| Emulator UI | Actual backend comparisons rendered in the new screen for both example controls |
| Scan/history isolation | Emulator Home scan count stayed 27 before/after comparisons; normal portal audit count stayed 2 in the direct LAN checks |
| Frozen-file preservation | Model, schema, metadata and frozen feature/normalizer source hashes matched the pre-change snapshot |
| Physical phone | Deferred by user; no physical installation or phone pass claimed |

## Observed demonstration outputs

| Manual input | Canonical input | Raw model output | Research band |
|---|---|---|---|
| `https://example.com/` | `https://example.com` | 0.02019227807500658 | LOW |
| `https://example.com/documents/view?file=guide&lang=en` | Same meaningful path/query | 1.0 | HIGH |

These are synthetic demonstrations, not an accuracy evaluation or fresh validation set. The deep-link output illustrates why this classifier must remain a research comparison. The model's output is not a calibrated probability of harm. No TRAIN, VALIDATION, held-out TEST or external benchmark row files were opened for this implementation, and no frozen metrics were overwritten.

## APK and source

- APK: `output/PhishSense_Phase3_ExperimentalML.apk`
- Version: `1.1-phase3-ml-demo`, version code 3.
- APK SHA-256: `a387186b3c0c3ac654f6273ecfc35060cf54192efac7cc1bed432e1ff681bd19`.
- Canonical source: `C:\Users\Aarus\OneDrive\Documents\ChatGPT\EL sem3`.
- Backend adapter: `phase1_backend/research_ml.py`.
- Read-only inference worker: `phase3/research_inference.py`.
- App screen: `app/src/main/java/com/phishsense/mobile/ui/screens/ResearchModelScreen.kt`.
- Use and presentation notes: `phase3/EXPERIMENTAL_ML.md` in the project root.

Builds used the existing local `phase3_build/` copy to avoid OneDrive generated-file locks. It matches the modified Android source. The new APK is separate from the earlier Phase 3 foundation APK. No physical-phone data was cleared.

## Evidence

- `output/experimental-ml-live-check.json`
- `output/experimental-ml-checkpoint.json`
- `output/experimental-ml-backend-tests.txt`
- `output/experimental_ml_emulator/results.json`
- `output/experimental_ml_emulator/research-form.png`
- `output/experimental_ml_emulator/short-comparison.png`
- `output/experimental_ml_emulator/deep-comparison.png`

The updated local Phase 3 services remain available for inspection. On this laptop the Wi-Fi API address is currently `http://192.168.1.148:8766/`; it can change with DHCP. The emulator used this LAN address, with no USB backend bridge. Physical Wi-Fi/router/firewall acceptance still needs the deferred phone check.
