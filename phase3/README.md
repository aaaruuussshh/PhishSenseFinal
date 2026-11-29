# Phase 3: finishing PhishSense

The objective is a complete, usable application with wireless phone access, reliable local checks and deep analysis, understandable results, inspectable storage, and a reproducible setup. This first increment implements the wireless configuration and analysis contract. Physical wireless acceptance is deferred at the user's request.

The current interactive build additionally includes **Link X-Ray**, **Share to PhishSense**, manual scan saving/escalation, **Safety Pulse**, and **Spot the Trap**. See `DEMO_FEATURES.md` for research references, behavior and presentation steps. The **Experimental ML** comparison remains separate from normal protection.

## Start on this computer

Open the project root in Android Studio:

`C:\Users\Aarus\OneDrive\Documents\ChatGPT\EL sem3`

From that root, run:

```powershell
.\phase3\START_PHASE3.ps1 --provider local
```

The launcher detects the active private adapter. If there are multiple adapters, specify the laptop's Wi-Fi address:

```powershell
.\phase3\START_PHASE3.ps1 --phone-host 192.168.1.148 --provider local
```

Use the address printed by the launcher; the example IP can change with DHCP. No model download or package installation is performed by the launcher. The backend's existing Python environment and Playwright installation are required. For local inference, Ollama must be running with `qwen3-vl:4b-instruct` installed. Existing `.env` remains local to the backend.

The launcher starts and owns these services:

| Address | Purpose |
|---|---|
| `127.0.0.1:8000` | FastAPI backend, laptop only |
| `127.0.0.1:8765` | Inspection portal and SQLite audit view, laptop only |
| Laptop private Wi-Fi IPv4, port `8766` | Phone `/health` and `/analyze` API |
| `127.0.0.1:11434` | Existing Ollama service, laptop only |

Ctrl+C stops the services launched by this command. The launcher refuses occupied ports and does not stop unrelated existing processes. The Wi-Fi API does not expose portal pages, stored scan history, or key-management routes. The portal persists normal `/analyze` requests in SQLite. The explicitly authorized `/research/url-model` comparison endpoint does not add protection audit rows.

## Connect the phone without a backend USB bridge

1. Install `PhishSense_Phase3_Development.apk` on the phone. A USB install is convenient initially; the ongoing backend connection uses Wi-Fi.
2. Connect the phone and laptop to the same trusted Wi-Fi network.
3. Open PhishSense → Settings → Connectivity.
4. Enter the printed phone backend address, for example `http://192.168.1.148:8766/`.
5. If the backend has `KAVACH_API_KEY` configured, enter that backend access key in the optional field. Never put a Gemini or other provider key into the phone. The field is saved privately on the device; app backup is disabled.
6. Tap **Save and check connection**. A connected server does not guarantee that its AI provider is ready.
7. Remove any old `adb reverse` bridge and unplug USB before the physical acceptance test. The saved LAN address, not loopback, must remain configured.
8. Send a controlled Test Sender notification. Check the local result, deep result, saved History, and the laptop portal's corresponding request.

This debug APK supports HTTP on private local addresses. Release builds require HTTPS. The laptop must remain awake and both the backend and Ollama must remain running for local deep analysis. Wireless LAN operation does not make the backend independent of the laptop. Access from a different network or mobile data needs a separately deployed HTTPS backend.

If connection fails, check the displayed IP, both devices' Wi-Fi, VPN routing, router client isolation, and the laptop firewall. Windows may require allowing this Python listener on the **Private** network for TCP 8766, scoped to the local subnet. No firewall or router configuration was changed in this increment, and no public endpoint was deployed. Do not port-forward this development listener to the internet.

## Provider modes

| Mode | Behavior |
|---|---|
| `local` | Qwen is primary; no Gemini call for analysis. Launcher default. |
| `auto` | Gemini first, then Qwen if the primary response is unavailable or invalid. |
| `gemini` | Gemini only; local fallback disabled. |

Provider output is checked before scoring. Missing fields, wrong types, invalid confidence, contradictory negative decisions, or truncated local output become unavailable rather than safe. Qwen generation is constrained by a JSON schema. A weak negative decision remains suspicious in both URL-only and captured-page modes. This is an engineering policy, not measured model calibration.

The existing `forensicData.geminiAnalysis` response field is retained for Android compatibility even when Qwen is used. Its `analysisProvider`, `analysisMode`, and `fallbackUsed` fields identify the actual source. Android saves those details in its existing evidence list, without changing the Room schema. The backend can start without Gemini credentials for local-only operation.

## Changes in this increment

- Saved backend address and optional access key, editable in app Settings; no APK rebuild for a new Wi-Fi IP.
- Private-LAN phone listener with live backend audit persistence and a laptop-only portal.
- Separate short health timeouts and longer, bounded analysis timeouts; cancellation is propagated.
- Bare ASCII/`www` domains are accepted and normalized with an assumed `https://`, preserving paths and queries. Explicit HTTP stays HTTP. Email addresses and unsupported schemes are excluded by the tested cases. This does not verify that the inferred HTTPS URL is reachable; dotted text can still be ambiguous.
- Shared Gemini/Qwen response validation, direct local provider mode, and honest nullable unavailable outcomes.
- Provider/evidence-mode details retained in the Android result evidence. The AI tab no longer equates every AI-unavailable outcome with a failed server connection.
- A build and test checkpoint, installable development APK, and implementation/acceptance plan.

Frozen V1–V4 URL ML artifacts, features, thresholds and TEST data remain unchanged. Normal protection continues to use heuristics. The user has separately authorized a manual **Experimental ML** comparison screen that uses the frozen V4 artifact through the backend; see `EXPERIMENTAL_ML.md`. The failed model remains unapproved for automatic protection. Qwen deep analysis is separate from this URL-classifier research.

## Completion plan

| Area | Current checkpoint | Evidence required before completion |
|---|---|---|
| Wireless on the same Wi-Fi | Implemented; server-side LAN route and audit exercised | Install on phone; remove USB bridge; verify a notification creates matching Android/portal results; repeat after app relaunch |
| Deep analysis | Strict JSON handling and real Qwen URL/screenshot smoke checks pass | Representative legitimate and suspicious evidence, failure/latency tests, and documented quality measurements |
| Android intake | Heuristic pipeline plus bare-link extraction implemented | Real SMS, WhatsApp, Gmail and multiple-message fixtures; verify notification privacy settings and missing-text cases |
| Retry/recovery | Existing WorkManager lifecycle retained | Add deliberate user retry and a bounded transient-failure policy; verify offline-to-online recovery without duplicate records |
| Everyday UI | Manual X-Ray/share flow, scan submission, analytics, educational challenge and editable connection setup implemented | Simplify permission onboarding further; verify TalkBack, large fonts and more physical devices |
| Device reliability | Historical Phase 2 checks retained | Locked-screen, reboot, long idle, API 33+ permission branches, additional physical devices |
| Storage/privacy | Room and audit SQLite retained; no provider key in APK | Retention/delete/export controls, access-key lifecycle, privacy review, redaction and storage-security decisions |
| Backend deployment | Local/LAN development service only | Authenticated HTTPS hosting, SSRF/redirect/egress controls, resource limits, durable audit storage and recovery before shared internet deployment |
| ML research | Frozen; deployment not approved | A separately authorized V5 data/evaluation effort if trained local ML is required; current failures cannot be bypassed |
| Final delivery | Development APK available | Release artifact, final acceptance matrix, installation instructions, known limits and reproducible demo |

These are tracked implementation and acceptance tasks. Phase 3 is in progress; this first increment is not final project sign-off.
