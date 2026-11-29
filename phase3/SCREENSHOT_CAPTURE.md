# Screenshot evidence in the app

The Screenshot tab now displays static PNG images captured by the existing backend Playwright browser. The Android app does not load the suspicious website in a WebView.

- Normal deep-analysis responses can save their returned image before updating the scan result.
- For LOW scans or older scans without an image, **Capture page screenshot** explicitly calls the new `/capture` endpoint. This takes a mobile viewport image without running AI or changing the saved verdict.
- A successful capture is validated and stored in app-private `files/scan_screenshots/<scanId>.png`, linked by the existing scan identifier. The Room schema is unchanged; images are not SQLite blobs.
- PNG bytes and dimensions are bounded. Missing/invalid captures show an unavailable/error state. A previous saved image is preserved if refresh fails.
- The image is static. Links, scripts and forms in it cannot be used on Android. The UI labels the requested URL and notes that the image can show a redirected page.
- Images can contain sensitive page content. They stay in private application storage; application backup is already disabled. There is no automatic screenshot sharing/export.

The term backend browser capture does not mean a hardened detonation service: the existing browser launch configuration includes disabled Chromium sandbox flags. This work adds screenshot evidence, not OS isolation, SSRF protection or public deployment approval. Use the existing controlled local setup; production containment remains separate work.

The new `/capture` route uses the existing backend access-key guard and a rate limit. The phone's Wi-Fi listener forwards it but does not add a normal phishing-analysis audit row, because capture does not constitute a new safety verdict. Existing normal analyses remain audited separately, without saving screenshot blobs in the portal database.

The new development build is version `1.3-phase3-capture`, version code 5. The older interactive tools and experimental ML comparison remain available. No frozen model, feature contract, threshold or dataset was changed.

Verification: 87 Android tests passed in each debug/release variant, both APK builds and release vital lint succeeded, 34 backend tests passed, and 8 portal tests passed. A real capture of `https://example.com/` was returned by the browser, displayed in the emulator Screenshot tab and stored as a private scan-ID PNG. The demonstration emulator currently uses an ADB port bridge to the laptop portal; this is not a new physical wireless acceptance check. Screenshot: `output/screenshot_capture_demo.png`. APK: `output/PhishSense_Phase3_ScreenshotCapture.apk`. The capture-only request did not change the scan's local LOW verdict or run AI.
