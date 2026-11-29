# Optional local AI fallback

The backend keeps Gemini as the primary deep-analysis provider. When Gemini explicitly reports unavailable, a local Ollama model may run as a fallback. It is never called after a successful Gemini answer.

Phase 3 adds `PHISHSENSE_AI_PROVIDER=auto|local|gemini`. `auto` uses Gemini with local fallback; `local` sends analysis directly to the configured Qwen model; `gemini` disables fallback. The Phase 3 Wi-Fi launcher defaults to `local`, so it can operate without cloud credentials. The service now starts without Gemini keys and reports an honest unavailable result if its selected provider cannot run. `/health` reports server reachability and configuration; it does not confirm inference health.

Both providers now share strict decision validation before scoring. Empty objects, missing/null decisions, nonnumeric/out-of-range confidence, malformed flags, and empty reasoning cannot produce a successful verdict. Provider/mode metadata is returned for successful and unavailable outcomes. The Android app saves it in its existing evidence list.

The screenshot path requires a vision model, `qwen3-vl:4b-instruct`. The already-downloaded `qwen3:4b` model is text-only and cannot analyze page screenshots. For URL-only fallback after a capture failure, the configured vision model receives URL text and derived heuristic flags; it must not claim page content was inspected.

Configuration:

```text
PHISHSENSE_LOCAL_AI_ENABLED=true
PHISHSENSE_LOCAL_VISION_MODEL=qwen3-vl:4b-instruct
OLLAMA_CHAT_URL=http://127.0.0.1:11434/api/chat
PHISHSENSE_LOCAL_AI_TIMEOUT_SECONDS=90
```

Local fallback defaults on for the local backend and defaults off on Render. It can be disabled with `PHISHSENSE_LOCAL_AI_ENABLED=false`. Ollama must be running on the same computer as the backend. The model request uses a 8192-token context, temperature 0, JSON output format and a 768-token answer limit. Screenshot pixels stay on the machine; the Ollama endpoint is localhost.

Responses from local inference include `analysisProvider`, `analysisMode` (`captured_page` or `url_text_only`) and `fallbackUsed` inside `forensicData.geminiAnalysis`; those fields distinguish local fallback output from Gemini. Invalid JSON, missing fields, HTTP errors and timeouts produce AI_UNAVAILABLE with a null score. They never become a safe verdict.

The local model is not yet accuracy validated for phishing detection. Its availability and ability to return valid structured results are separate from the quality of its judgments.

Use the explicit instruct tag: the thinking variant can exhaust the token budget without producing answer content even with think=false. Responses are constrained by a JSON schema; truncated generations remain unavailable.

Vision requests reserve an 8192-token context: 4K can reject screenshots outright or truncate the answer when image tokens fill the context.
