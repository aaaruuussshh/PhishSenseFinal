# PhishSense interactive demo features

This increment adds interactive ways to explain the project: Link X-Ray, native Android text sharing, Safety Pulse and Spot the Trap. They use the existing prototype, actual stored scans and clearly labelled practice questions.

## Features added

| Feature | What it does | What to demonstrate |
|---|---|---|
| Link X-Ray | Parses a URL locally, highlights its full hostname, shows scheme/port/path/query, offers decoded previews, and displays the existing heuristic findings with an animated gauge | Compare a familiar brand-looking prefix with the actual parsed hostname; reveal an encoded query without opening the website |
| Share to PhishSense | Receives plain text from Android's sharing and selected-text actions, then opens an editable inspection screen | Share a link into the app, inspect it, then explicitly save it if desired |
| Manual scan and review | Saves an inspected URL into the existing Room history; LOW completes locally and MEDIUM/HIGH queues the existing backend worker | Show the local result, a real backend escalation, and the corresponding stored record |
| Safety Pulse | Animated local-band donut, seven-day activity bars, deep-analysis outcomes, local-to-final changes and frequently stored reasons | Explain the pipeline with charts from the device's actual records |
| Spot the Trap | Five offline questions about full hostnames, misleading subdomains, userinfo, encoded queries, lookalikes and ports | Let a professor choose an answer, read the explanation and open the example in X-Ray |

The existing Experimental ML screen remains available separately. Its failed V4 validation notice and frozen research status remain in place.

## Why these features were selected

Android provides native plain-text sharing so a URL can be handed to an app from another application. Its guidance also says to let users review and edit shared content before using it. PhishSense therefore opens an editable draft rather than starting a background request when a share arrives. The implementation supports `ACTION_SEND` and selected-text `ACTION_PROCESS_TEXT`; receiving actual app-specific shares still needs device acceptance. [Android sharing documentation](https://developer.android.com/develop/ui/compose/sharing/receive).

URL structure has separate hostname, userinfo, port, path and query components. X-Ray shows the full parsed hostname and does not guess an owner or a registered domain from the last two labels. Its strict Java URI/IDN inspection is not a complete browser URL implementation, and it rejects ambiguous inputs. [WHATWG URL Standard](https://url.spec.whatwg.org/).

Research on URL-inspection tasks studies ways to make users attend to URL structure before visiting a page. That informed the educational hostname questions and the link-inspection workflow. This project has not repeated that paper's user study or measured an educational benefit for its quiz. [Lain et al., URL Inspection Tasks](https://arxiv.org/abs/2502.20234).

Compose semantics can expose descriptions of custom graphics to accessibility services and tests. The new gauges and charts include visible counts and semantic descriptions, so their meaning is not conveyed by color or animation alone. [Android Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics).

## Suggested presentation flow

1. Show Home and explain Live Protection, saved scans and the new interactive tools.
2. Open Link X-Ray, paste `https://rnicrosoft.example/verify`, and tap **Inspect link**. Show the parsed hostname, local reasons and rule score.
3. Inspect the practice URL `https://bank.example@verify-check.example/login`. Explain that text before `@` is userinfo, while the parsed host is `verify-check.example`. The app hides the userinfo and disables saving it.
4. Use an encoded-query example and reveal its preview. Explain that a URL mentioned in a query does not establish that a redirect happens.
5. Explicitly save an ordinary LOW URL to show Room history. Save a controlled suspicious fixture to show the existing queued worker and real backend/audit flow.
6. Open Safety Pulse and explain that its counts reflect saved local records, including manual checks. They are not detection accuracy or numbers of attacks blocked.
7. Run Spot the Trap with a professor. The final score counts their practice answers, not the detector's performance.
8. Show the separate trained-model comparison if discussing ML research, including its external deep-link failure.

Practice `.example` URLs are inert fixtures. They demonstrate parsing, routing and explanations; they do not establish live phishing detection accuracy. X-Ray, the quiz and analytics do not fetch websites. Only an explicit suspicious manual save uses the existing backend flow.

## Data and behavior details

- Shared text remains on the device; only the inspected URL is saved/sent when the user explicitly chooses Save.
- A share or quiz answer alone adds no scan and sends no backend request.
- Credential-bearing userinfo is masked during inspection and blocked from manual submission; embedded explicit URL userinfo is rejected. Decoded previews are display-only and never replace the submitted URL.
- Input changes clear the old inspection. Saved scans use the existing Room schema and are attributed to PhishSense as their source, rather than to a messaging application.
- PENDING now says queued/waiting. RUNNING says requesting backend analysis. Neither is presented as a completed analysis.
- Safety Pulse labels local bands separately from final backend verdicts and unavailable outcomes. Its seven-day chart uses the device's calendar/timezone.
- No camera, microphone, location, contact or SMS-reading permission was added. The new sharing flow is an explicit user action.
- Frozen ML artifacts/features/thresholds and protected dataset files are unchanged. No model training, ONNX export, accuracy tuning or new threat feed was added.

## Scope still pending

Physical phone acceptance remains deferred. The laptop must still run the backend for deep analysis over Wi-Fi. Different messaging apps' share-menu behavior, long-term Android background behavior, TalkBack testing and large-font/small-screen acceptance need broader device testing. These additions do not provide public HTTPS hosting or make the application foolproof.

## Build and execution evidence

- New APK: `output/PhishSense_Phase3_InteractiveDemo.apk`, version `1.2-phase3-demo`, version code 4.
- APK SHA-256: `ad3f0c86d91daf71ddf850cbb82f3eeba3962065fad393cdd28c05f343c6a4c2`.
- Android: 85 distinct JVM tests passed in each of debug and release, with zero failures/errors/skips. Debug APK and unsigned release assembled; release vital lint passed. The final signed release remains future work.
- Emulator: ten acceptance checks passed, covering warm/cold text sharing, selected-text inspection, credential masking/save prevention, decoded previews, manual LOW/HIGH paths, actual backend completion, real-data charts, quiz scoring, and handled-share rotation behavior.
- Native SEND and PROCESS_TEXT routing was exercised with explicit synthetic intents. Actual third-party share-menu acceptance on the phone is still pending.
- Two deliberately saved synthetic manual checks changed the emulator scan count from 27 to 29. Only the suspicious one created a backend request, changing the normal portal audit count from 2 to 3. Its actual returned verdict was DANGEROUS; that fixture result demonstrates the pipeline, not detection accuracy.
- Merely inspecting shared text and opening quiz examples did not create records or backend requests. The five-question quiz produced the expected 4/5 when one wrong and four correct answers were selected.
- Android source matches the separate build copy used to avoid OneDrive generated-file locks. Frozen model/schema/metadata/feature-source hashes remain unchanged. No protected corpus or holdout file was used.

Machine-readable records are `output/demo-features-checkpoint.json` and `output/demo_features_emulator/results.json`. Actual screenshots are in `output/demo_features_emulator/`, including `xray-lookalike.png`, `xray-userinfo.png`, `xray-decoded-preview.png`, `safety-pulse.png`, `safety-pulse-activity.png`, `challenge-feedback.png`, and `challenge-score.png`.
