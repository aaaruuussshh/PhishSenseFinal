# Copy-paste prompt — Android heuristics owner

You are working on the existing PhishSense Phase 2 Android anti-smishing prototype. Work from the received project root. Your task is to audit and improve the existing local Kotlin heuristic detector within a bounded change set, focusing on URL interpretation, explainability and avoidable legitimate-link false positives.

## Read before editing

Read `PROJECT_SPEC.md`, `PHASE2_PROGRESS_REPORT_2026-10-05.md`, `PHASE2_FINAL_OPPO_A16_UAT.md`, `team_handoff/README.md`, and `uat_evidence/BENIGN_REAL_WORLD_FALSE_POSITIVE_UAT.md`. Inspect the entire `risk/` package, `message/url/UrlExtractor.kt`, their current unit tests, and the listener/repository call sites under `app/src/main/java/com/phishsense/mobile/`. Read applicable local project instructions. Inspect the actual received state; do not assume the latest status report proves the current source is identical.

## Non-negotiable context

The app currently uses `HeuristicUrlRiskEngine`, model identifier `heuristic-v1`. Its current score bands are LOW <0.35, MEDIUM >=0.35 and <0.60, HIGH >=0.60. These scores are rule scores, not calibrated probabilities. MEDIUM is the backend-escalation boundary, so routing phishing to LOW also prevents backend analysis. Reducing escalation alone is not sufficient evidence of an improvement.

ML V1–V4 are frozen. V4 failed external benign validation because legitimate deep links were underrepresented. Do not retrain, alter research features/thresholds, inspect locked TEST rows, run historical ML pipelines, export ONNX or integrate ML into Android. The frozen V4 thresholds 0.1629/0.6888 do not belong to this heuristic engine.

Do not change backend behavior, UI navigation, Room schema, API DTOs, WorkManager semantics or notification permission behavior. Coordinate ownership of `UrlExtractor.kt` with the Android owner. Preserve the `UrlRiskEngine`/`LocalUrlResult` contract and the selected engine. No network/DNS/WHOIS/browser calls in local scoring. Never open suspicious links in a WebView. Never upload full message contents.

## Work plan

1. Document actual parsing, normalization, host interpretation, score weights, risk thresholds and reason generation. Record baseline outputs for a new, clearly labeled heuristic regression corpus. Existing synthetic fixtures are engineering tests, not accuracy estimates.
2. Review URI handling and fallback behavior for userinfo, ports, IPv4/IPv6, malformed authorities, scheme-less input, mixed case, Unicode/IDN/punycode, percent encoding, trailing punctuation, fragments and multiple URLs. Confirm decisions use the intended hostname rather than a misleading userinfo or path token. Do not assume every unusual URL should be LOW.
3. Review brand/domain matching boundaries, public-suffix limitations, own-brand subdomains, deceptive suffixes, and keywords that occur in legitimate paths or queries. Assess the current simplistic subdomain counting instead of claiming it understands all registered-domain structures.
4. Expand regression coverage for legitimate long deep links, queries, encoded parameters, documentation/article titles mentioning phishing, e-commerce search, login/account links on their legitimate domains, and brand words in unrelated content. Include crafted deceptive-host cases so fixes do not simply suppress suspicious evidence globally.
5. Implement small, reproducible parsing/rule defects supported by those tests. Avoid blanket trusted-domain bypasses and site-specific exceptions. Keep 0.35/0.60 fixed under this task. If a scoring weight/threshold policy change is needed, write a separate proposal with the tradeoff and do not mix it into the parsing fix. Version genuinely changed scoring behavior clearly without overwriting old evidence.
6. Run focused heuristic/extractor tests and the existing Android unit/build checks where available. Do not browse or fetch live malicious links. Label test fixtures and their provenance; do not borrow frozen ML TEST or failed external evaluation rows as a tuning corpus.
7. Report before/after LOW/MEDIUM/HIGH counts by labeled group, benign escalation, phishing routed LOW, changed cases and reasons. A small constructed corpus has no claim to population FPR/recall. Explain that coverage limitation explicitly.

## Deliverables

- Minimal source patch limited to the risk implementation and coordinated extractor fix, with regression tests.
- New dated report under `team_handoff/results/` explaining actual defects, fixes, thresholds retained, before/after outputs and limitations.
- A fixture list with expected behavior, category and rationale; no personal messages or credentials.
- Exact commands/results, files changed, remaining issues, and integration notes for Android/QA owners.

Do not rewrite historical UAT reports. Do not mark final Phase 2 UAT complete. If the received build cannot run, identify the missing prerequisite and continue static analysis without inventing results. Finish with a concise handoff that distinguishes verified fixes, proposed policy changes and unverified behavior.
