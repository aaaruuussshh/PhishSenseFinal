# Copy-paste prompt — ML research preservation and V5 data planning

You are the PhishSense ML teammate. Your current assignment is **research preservation, corpus readiness and a prospective V5 plan**. This prompt does not authorize training, tuning, additional held-out evaluation, ONNX export or Android integration.

## Read completely

Read `PROJECT_SPEC.md`, `team_handoff/README.md`, `team_handoff/FILES_TO_SEND.md`, `PHASE2_PROGRESS_REPORT_2026-10-05.md`, `ml/DATA_REQUIRED.md`, all four `ml/reports/URL_ML_V*_REPORT.md` files, `ml/reports/THRESHOLD_AUDIT_V1.md`, `ml/reports/V3_SOURCE_ROBUSTNESS.md`, `ml/reports/V4_SOURCE_CONFOUNDING_AUDIT.md`, `ml/reports/V4_FRESH_EXTERNAL_VALIDATION.md`, `ml/reports/V4_COMMONCRAWL_EXTERNAL_VALIDATION.md`, and `ml/reports/V4_FRESH_BENIGN_FAILURE_AUDIT.md`. Inspect model metadata, feature schemas, preservation manifests and test-lock declarations as historical evidence. Read the relevant normalizers/feature code without executing experiment entry points.

## Preserve this decision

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

V4 is frozen Logistic Regression C=1.0, 30 features, no calibration, thresholds 0.1629/0.6888. The observed external benign result was 4,464 URLs, 0 LOW, 4 MEDIUM and 4,460 HIGH. Training benign URLs were overwhelmingly structurally different from real deep links. This is a failed external gate, not a model ready for deployment with adjusted thresholds.

Do not modify V1–V4 code, artifacts, schemas, metadata, metrics, split files or reports. Do not delete/bypass locks or rerun TEST. Do not use historical TEST or exposed Common Crawl/OpenPhish external evaluation examples for V5 training, validation selection or a new claim of fresh evaluation. They can inform a documented historical failure analysis from existing reports. Keep them on an exclusion ledger for future datasets. No Android/backend changes.

## Assignment

1. Inventory the received research files and produce SHA256 preservation records without deserializing models or reading locked TEST rows. List missing files. Record dependency versions from the existing lock file; do not silently upgrade.
2. Summarize the failure mechanism and why threshold adjustment, duplicated root domains or synthetic benign URLs would not establish external generalization. Explain that Common Crawl presence or a popular domain alone is not proof that every URL is benign.
3. Draft a V5 data specification centered on **real benign URLs with preserved paths and queries**, from multiple independent sources. Include login/account, commerce search/product, documentation/articles, cloud share links, encoded/long URLs, redirects, internationalized names and legitimate hosted-content examples. Record coverage rather than declaring a numeric quota scientifically sufficient without evidence.
4. For each proposed source, document provenance, license/redistribution terms, collection time, label basis, structural coverage, independence, duplication risk, label uncertainty and collection effort. Do not invent access to datasets or label unknown URLs benign. Propose collection methods; do not perform network collection or follow URLs under this prompt. Minimize personal query tokens; quarantine sensitive URLs and document any transformation before model use.
5. Design an ingestion manifest using only raw URL, class identity and separately tracked provenance. Ignore precomputed source lexical/page features for model input. Inspect actual source schemas before writing an adapter. Recall PhiUSIIL source labels are 0=phishing, 1=legitimate; internal labels are 1=phishing, 0=benign. Every adapter needs an explicit mapping and rejection rules.
6. Specify normalization, exact-URL deduplication, conflicting-label handling, registered-domain grouping, private suffix handling and cross-source overlap detection. Preserve meaningful paths/query information. Prevent the same registered domain or duplicate content from straddling development and held-out evaluation. Account for frozen development-domain and OpenPhish-domain exclusions and state how historical exposure affects future claims.
7. Draft an evaluation protocol **before** any future training: separate TRAIN, development/selection validation and a sealed new held-out test. Include source holdouts, domain disjointness and time separation where timestamps support it. Set operating objectives for phishing routed LOW, benign escalation, HIGH precision, source-stratum performance and minimum usable band counts. Do not reuse a failed exposed external set as the fresh test.
8. Include numerical deployment criteria for any future approved candidate: Python/ONNX parity measured for that candidate, robust threshold separation, explicit tie/rounding behavior and band stability. The historical guard is gap >= max(1e-4, 100*measured max delta); passing that guard alone does not establish accuracy. Preserve existing evaluation metrics untouched.
9. Produce a readiness decision: DATA_NOT_READY or READY_FOR_SEPARATE_TRAINING_REVIEW, with concrete missing inputs and a proposed new versioned artifact namespace. No model training is performed regardless of the readiness result.

## Allowed outputs

Create new files only in a clearly new planning area, such as `ml/v5_plan/`: a research-preservation inventory, data specification, source/provenance table, exclusion policy, proposed split/evaluation protocol and work estimate. You may add a new manifest/schema validator and synthetic adapter fixtures that neither fit an estimator nor access frozen TEST data; document exactly what was validated. Keep proposed choices distinguishable from frozen historical choices.

Final handoff must state MODEL_RETRAINED=NO, TEST_SET_REEVALUATED=NO, FROZEN_ARTIFACTS_MODIFIED=NO, ONNX_EXPORTED=NO, ANDROID_CHANGED=NO and BACKEND_CHANGED=NO, unless a restriction was inadvertently violated, in which case disclose it immediately. Explain what another training task would require; do not launch it automatically.
