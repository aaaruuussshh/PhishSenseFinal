# PhishSense: browser evidence and QR link inspection

This Phase 3 increment adds two technical capabilities: passive browser forensics and offline QR URL extraction. They are available from Home under **Technical inspection** in app version `1.4-phase3-forensics` (version code 6).

## Browser Forensics

The user enters a URL and explicitly selects **Run forensic inspection**. Android sends that URL to `/forensics` on the saved backend address, using the optional backend access key. The laptop portal forwards the request to FastAPI; FastAPI runs a separate, time-limited Python browser worker. This feature does not call Gemini or Qwen.

The worker uses Playwright Chromium to load the page, wait briefly for JavaScript-created content, inspect the main document and return structured JSON. Android displays:

- Declared form submission URLs, hosts and methods, including submit-button `formaction` overrides.
- Sensitive field categories such as password, OTP, PIN and card fields. Input values are not read.
- Evidence of different-origin submission targets, unencrypted HTTP targets and native GET submission of sensitive fields.
- Main-document HTTP redirects and observed navigations, with response statuses where available.
- Requested network hosts and request counts, including requests that inspection policy blocked.
- Explicit partial/unavailable states and collection limitations.

Unknown JavaScript destinations remain unknown. A different-origin action can be a legitimate identity provider or payment service; it is supporting evidence, not an automatic phishing verdict. No forms are filled, clicked or submitted. An empty finding list does not establish safety. The existing heuristic/AI routing and stored scan verdict are not changed by a forensic inspection.

The worker uses a fresh browser context, blocks service workers, downloads, WebSockets and methods other than GET/HEAD, and applies request/host/navigation/output limits. It makes best-effort public-address checks for destinations. Main HTTP redirects are followed using separately checked fresh GET navigations; redirecting subresources are blocked. These restrictions can change page behavior. Output URLs remove user information, query values and fragments. URL paths and page-supplied text may still contain sensitive content; the visited site receives the page request.

One inspection runs at a time per backend process, with a 30-second worker timeout and cleanup targeting that worker's process tree. The current implementation is **not a hardened OS sandbox, DNS pinning or a network-isolated container**. Main-document inspection can miss iframe forms, delayed interactions and JavaScript-only submission behavior. It is a local prototype capability, not proof that an arbitrary malicious page is safe to execute on a shared production server.

The worker also returns a bounded viewport PNG. This screen currently displays structured evidence; the existing per-scan Screenshot tab remains the image viewer. Standalone forensic runs are not written as normal protection events to Room or to the portal's `analysis_requests` table. The earlier screenshot/deep-AI flow remains separate.

## QR Link Inspector

The user chooses a PNG, JPEG or WebP image through Android's picker, or shares an image to PhishSense from another app. ZXing decodes the image locally. No camera/storage permission is added, and PhishSense does not upload or retain the image.

Reads are bounded to 12 MB of compressed data, dimensions are checked before allocating a bitmap, and images are sampled to at most four million pixels and 4,096 pixels per dimension. Transparent and inverted QR codes are handled. Images with multiple decoded QR codes are rejected rather than choosing a destination silently.

Only a single explicit HTTP(S) URL is accepted. Wi-Fi credentials, contacts, payment commands, unsupported payloads and URL user information are hidden. This is web-link QR inspection, not a payment-app verifier or general barcode scanner. Decoding does not verify the owner or safety of the encoded website.

The extracted hostname and URL appear before any network access. **Inspect URL offline** opens Link X-Ray. After local inspection, **Prepare browser inspection** opens Browser Forensics with the URL filled in; the user must still explicitly run the browser check. Saving an X-Ray assessment continues to use the existing normal scan rules: LOW stays local, MEDIUM/HIGH queues backend deep analysis.

## Verification

| Check | Result |
|---|---|
| Android JVM tests | 108 passed per debug/release variant, no failures/errors/skips |
| Build | Debug APK and unsigned release APK built; release vital lint passed |
| Backend suite | 60 passed on the project's pinned environment, including real FastAPI tests |
| Browser behavior fixtures | Actual Chromium with intercepted reserved `.example` pages; JS-created forms, overrides, 302→200 navigation, destination hosts, blocked POST and private redirect checks passed |
| Live benign page | Portal → FastAPI → subprocess → Chromium on `https://example.com/`: COMPLETE, HTTP 200, actual host records and PNG |
| QR unit decoding | Actual generated QR RGB images, inversion/transparency, multiple codes, unsupported payloads and bounded reads passed |
| Frozen ML | Saved V4 artifact/schema/metadata/normalizer hashes match the prior baseline; no retraining, feature/threshold change or dataset TEST access |

Emulator acceptance passed for the real `/forensics` response: `https://example.com/`, HTTP 200, no forms and actual network-host records. Android's system image picker decoded the generated QR image; Google Photos → Share → PhishSense also decoded it through the native image-sharing contract. The extracted `https://rnicrosoft.example/verify` produced the existing local MEDIUM rule score 35, with both the `verify` keyword and Microsoft lookalike evidence. No scan was saved and no backend request was made for this reserved-domain QR. A synthetic Wi-Fi QR selected through the system file picker was rejected without displaying its SSID/password. A direct ADB SEND that lacked an effective provider read grant correctly showed an access error; the real Photos share succeeded.

The actual Windows timeout smoke also passed: a harmless worker and its child both terminated after the configured two-second test timeout, returned UNAVAILABLE and released the inspection slot. The production worker timeout remains 30 seconds. Nine portal tests passed across console and Wi-Fi forwarding suites.

Screenshots: `output/forensics_emulator_observation.png`, `forensics_emulator_details.png`, `qr_emulator_decoded.png`, `qr_emulator_shared_image.png`, `qr_emulator_xray.png`, and `qr_emulator_unsupported_hidden.png`. Timeout evidence: `output/forensics_timeout_check.json`. A physical wireless phone check remains deferred by the user; emulator forwarding does not prove physical Wi-Fi connectivity. No live phishing site was used as a validation target, and these tests do not measure detection accuracy.

## Inspect the evidence

- `output/forensics_live_example.json`: real public benign-page response, including viewport PNG base64.
- `output/forensics_controlled_fixture.json`: actual extracted observations from synthetic test pages, without base64.
- `output/forensics_controlled_fixture.png` and its `_PROVENANCE.md`: the exact controlled browser page and explanation of its synthetic origin.
- `output/qr_demo_rnicrosoft.png`: real QR encoding `https://rnicrosoft.example/verify`; `.example` is reserved and does not provide a live phishing page.
- `output/qr_demo_wifi_private.png`: synthetic Wi-Fi payload for verifying that unsupported contents stay hidden.
- `output/technical_features_checks.json`: Android test totals, source/build match and frozen-ML hash comparison.

## Source and launch

Canonical source: `C:\Users\Aarus\OneDrive\Documents\ChatGPT\EL sem3`.

Start from that directory:

```powershell
.\phase3\START_PHASE3.ps1 --provider local
```

For a physical phone, use the private Wi-Fi API address printed by the launcher in Android Settings. The local laptop portal stays at `http://127.0.0.1:8765/`. The debug APK accepts private HTTP; unsigned release builds require HTTPS and are not the sideload deliverable. The laptop must remain running for browser forensics, screenshot capture and deep AI analysis. QR decoding and Link X-Ray work locally.

Backend additions: `phase1_backend/browser_forensics.py`, `forensics_runner.py`, `/forensics` in `server.py`; forwarding in `backend_interface/console.py`. Android additions: `qr/`, `BrowserForensicsRepository`, `BrowserForensicsDtos`, `BrowserForensicsScreen`, `QrInspectorScreen`, plus native image-sharing/navigation integration. ZXing core is pinned to `3.5.3`.

## Primary references

- [Playwright network interception](https://playwright.dev/python/docs/network): observation and interception of browser requests.
- [Playwright Request API](https://playwright.dev/python/docs/api/class-request): request and redirect relationships.
- [Playwright BrowserContext routing](https://playwright.dev/python/docs/api/class-browsercontext#browser-context-route): routing and service-worker limitations.
- [ZXing project](https://github.com/zxing/zxing) and [pinned 3.5.3 artifact](https://repo.maven.apache.org/maven2/com/google/zxing/core/3.5.3/core-3.5.3.pom): on-device QR decoding dependency.

Implementation conclusions above come from the project code and verification artifacts; the references describe the underlying libraries.
