"""Bounded, passive browser evidence. This module does not assign a risk verdict.

``inspect_page`` is the production entry point. The private runner accepts an
in-process fixture transport solely so tests can exercise Chromium without
accessing a real site; the CLI and HTTP integration cannot enable that transport.
Network checks are best effort, not an OS/network sandbox or DNS pinning.
"""

from __future__ import annotations

import base64
from collections import Counter
import ipaddress
import json
import re
import socket
import sys
import time
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit


MAX_REQUESTS = 64
MAX_HOSTS = 24
MAX_NAVIGATIONS = 20
MAX_FORMS = 24
MAX_SCREENSHOT_BYTES = 1_500_000
MAX_RESPONSE_BYTES = 3_000_000
REDIRECT_STATUSES = {301, 302, 303, 307, 308}
CREDENTIAL_OR_CARD_FIELDS = {"password", "otp", "pin", "card_number", "card_security_code"}
BASE_LIMITATIONS = [
    "Passive evidence only: no controls were clicked, no form was submitted, and no credentials were entered. Findings are not a safe/phishing verdict.",
    "Only the main document and its observed requests are inspected during a short observation window; iframe forms, delayed behavior and JavaScript-only submission destinations may be missed.",
    "A fresh browser context blocks service workers, downloads, WebSockets and non-GET/HEAD requests. These restrictions can change page behavior.",
    "HTTP main-document redirects are followed as fresh checked GET navigations; redirecting subresources are blocked. Server/CDN/browser state can therefore differ from a normal visit.",
    "Public-address DNS checks are best effort. DNS can change between checking and connection; this is not DNS pinning, a network-isolated container, or a hardened OS sandbox.",
    "Output URLs omit credentials, query values and fragments. A viewport screenshot can still contain text supplied by the visited page.",
]


def sanitize_url(raw: str | None) -> str | None:
    """Keep useful URL structure without userinfo, fragment or query values."""
    if not raw:
        return None
    try:
        parts = urlsplit(str(raw)[:8192])
        if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
            return None
        host = parts.hostname.encode("idna").decode("ascii").lower()
        port = parts.port
        netloc = f"[{host}]" if ":" in host else host
        if port and port != (443 if parts.scheme.lower() == "https" else 80):
            netloc += f":{port}"
        keys = []
        for parameter in parts.query.split("&")[:16]:
            if not parameter:
                continue
            key = unquote(parameter.split("=", 1)[0])
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]{0,30}", key):
                key = "redacted_key"
            keys.append(key + "=[REDACTED]")
        path = re.sub(r"[\x00-\x20\x7f]", "", parts.path or "/")[:1024]
        return urlunsplit((parts.scheme.lower(), netloc, path, "&".join(keys), ""))
    except (ValueError, UnicodeError, TypeError):
        return None


def _public_address(address: str) -> bool:
    try:
        parsed = ipaddress.ip_address(address.split("%", 1)[0])
        # Check IPv4-mapped IPv6 explicitly as some runtimes classify it differently.
        if isinstance(parsed, ipaddress.IPv6Address) and parsed.ipv4_mapped:
            parsed = parsed.ipv4_mapped
        return parsed.is_global and not parsed.is_multicast
    except ValueError:
        return False


def _check_url(raw: str, resolver=socket.getaddrinfo) -> tuple[bool, str]:
    """Fail closed for malformed, credential-bearing, non-public or unknown hosts."""
    try:
        if not isinstance(raw, str) or len(raw) > 8192 or any(ord(c) < 33 for c in raw):
            return False, "invalid_url"
        parts = urlsplit(raw)
        if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
            return False, "unsupported_url"
        if parts.username is not None or parts.password is not None:
            return False, "url_credentials_blocked"
        host = parts.hostname.encode("idna").decode("ascii").lower().rstrip(".")
        port = parts.port or (443 if parts.scheme.lower() == "https" else 80)
        if not 1 <= port <= 65535:
            return False, "invalid_port"
        if host in {"localhost", "localhost.localdomain"} or host.endswith((".localhost", ".local", ".internal", ".home", ".lan")):
            return False, "private_host_blocked"
        try:
            ipaddress.ip_address(host.split("%", 1)[0])
            return (_public_address(host), "public_address" if _public_address(host) else "private_address_blocked")
        except ValueError:
            pass
        answers = resolver(host, port, type=socket.SOCK_STREAM)
        addresses = {answer[4][0] for answer in answers}
        if not addresses:
            return False, "dns_unavailable"
        if not all(_public_address(address) for address in addresses):
            return False, "private_address_blocked"
        return True, "public_address"
    except (ValueError, UnicodeError, OSError, TypeError):
        return False, "dns_or_url_unavailable"


def _sensitive_categories(control: dict) -> list[str]:
    """Categorize metadata only; input values never enter this module."""
    field_type = str(control.get("type", "")).lower()
    autocomplete = str(control.get("autocomplete", "")).lower().split()
    tokens = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(control.get("name", "")) + " " + str(control.get("id", ""))).lower()
    tokens = set(re.findall(r"[a-z0-9]+", tokens))
    categories = set()
    if field_type == "password" or {"current-password", "new-password"}.intersection(autocomplete):
        categories.add("password")
    if "one-time-code" in autocomplete or {"otp", "totp", "verificationcode", "onetimecode"}.intersection(tokens) or {"verification", "code"}.issubset(tokens):
        categories.add("otp")
    if "pin" in tokens:
        categories.add("pin")
    if "cc-number" in autocomplete or {"card", "number"}.issubset(tokens):
        categories.add("card_number")
    if "cc-csc" in autocomplete or {"cvv", "cvc", "csc"}.intersection(tokens):
        categories.add("card_security_code")
    if field_type == "email" or "email" in autocomplete or "email" in tokens:
        categories.add("email")
    return sorted(categories)


def _origin(raw: str | None):
    try:
        parts = urlsplit(raw or "")
        if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
            return None
        return (parts.scheme.lower(), parts.hostname.lower().rstrip("."), parts.port or (443 if parts.scheme.lower() == "https" else 80))
    except ValueError:
        return None


def _form_evidence(raw_form: dict, page_url: str) -> tuple[dict, list[dict]]:
    action = raw_form.get("action")
    action_origin = _origin(action)
    method = str(raw_form.get("method") or "GET").upper()[:32]
    sensitive = sorted({category for control in raw_form.get("controls", [])[:100] for category in _sensitive_categories(control)})
    if raw_form.get("unassociated") or not action_origin:
        action, action_origin, method = None, None, "UNKNOWN"
    cross_origin = bool(action_origin and _origin(page_url) and action_origin != _origin(page_url))
    insecure = bool(action_origin and action_origin[0] == "http")
    evidence = {
        "actionUrl": sanitize_url(action),
        "actionHost": action_origin[1] if action_origin else None,
        "method": method,
        "sensitiveFields": sensitive,
        "crossOrigin": cross_origin,
        "insecureTransport": insecure,
    }
    findings = []
    def add(code, severity, summary, detail):
        findings.append({"code": code, "severity": severity, "summary": summary, "evidence": detail})
    if sensitive:
        has_credentials_or_card = bool(CREDENTIAL_OR_CARD_FIELDS.intersection(sensitive))
        target = sanitize_url(action) or "No declared HTTP(S) destination"
        detail = f"Fields: {', '.join(sensitive)}; declared method: {method}; destination: {target}. No submission was performed."
        if insecure:
            if has_credentials_or_card:
                add("SENSITIVE_FORM_HTTP", "HIGH", "The form declares an unencrypted HTTP destination for credentials or card details.", detail)
            else:
                add("SENSITIVE_FORM_HTTP", "MEDIUM", "The form declares an unencrypted HTTP destination for an email address.", detail)
        if method == "GET":
            if has_credentials_or_card:
                add("SENSITIVE_FORM_GET", "HIGH", "The declared GET form can expose credentials or card details in the URL.", detail)
            else:
                severity = "MEDIUM" if insecure or cross_origin else "INFO"
                add("SENSITIVE_FORM_GET", severity, "The declared GET form can put an email address in the URL.", detail)
        if cross_origin:
            add("CROSS_ORIGIN_SENSITIVE_FORM", "MEDIUM", "Sensitive fields have a different-origin submission target; review its ownership. Legitimate SSO can also do this.", detail)
        if not action_origin:
            add("UNKNOWN_SENSITIVE_DESTINATION", "MEDIUM", "Sensitive controls have no inspectable native HTTP(S) submission target; JavaScript behavior was not inferred.", detail)
    return evidence, findings


DOM_FORMS_SCRIPT = r"""() => {
    const controls = nodes => Array.from(nodes).slice(0, 100).map(el => ({
        type: (el.getAttribute('type') || el.tagName).toLowerCase(),
        autocomplete: (el.getAttribute('autocomplete') || '').slice(0, 100),
        name: (el.getAttribute('name') || '').slice(0, 100),
        id: (el.getAttribute('id') || '').slice(0, 100)
    }));
    const result = [];
    for (const form of Array.from(document.forms).slice(0, 24)) {
        const fields = controls(form.elements);
        result.push({action: form.action, method: form.method || 'get', controls: fields});
        for (const submitter of Array.from(form.elements).filter(el =>
            el.hasAttribute('formaction') && ['button', 'input'].includes(el.tagName.toLowerCase())
        ).slice(0, 8)) {
            result.push({action: submitter.formAction,
                method: submitter.getAttribute('formmethod') || form.method || 'get', controls: fields});
        }
    }
    const unassociated = Array.from(document.querySelectorAll('input')).filter(el => !el.form);
    if (unassociated.length) result.push({unassociated: true, controls: controls(unassociated)});
    return {forms: result.slice(0, 24), truncated: result.length > 24 || document.forms.length > 24};
}"""


MAX_OBSERVATION_TEXT = 12_000
KNOWN_IDENTITY_LABELS = (
    "Amazon", "Microsoft", "Google", "PayPal", "Flipkart",
    "HDFC Bank", "ICICI Bank", "State Bank of India", "SBI", "PhonePe", "Paytm",
)
REQUEST_TEXT_CUES = (
    ("Gift voucher or redemption-code wording", r"\bgift[\s-]+(?:voucher|card)s?\b|\bredemption[\s-]+codes?\b"),
    ("Payment or transfer wording", r"\b(?:pay|send)\s+(?:the\s+)?(?:fee|penalty|deposit|money)\b|\b(?:payment|transfer)\s+(?:requested|required|due)\b|\bdemands? payment\b"),
    ("Callback or messaging wording", r"\b(?:call|whatsapp|contact|message)\s+(?:us|this number|the number|(?:our|the) (?:support|helpline))\b"),
)

PAGE_OBSERVATION_SCRIPT = """limit => {
    const dom = (""" + DOM_FORMS_SCRIPT + """)();
    const body = document.body;
    const text = body ? body.innerText || '' : '';
    return {
        forms: dom.forms,
        text: text.slice(0, limit),
        incomplete: !body || dom.truncated || text.length > limit || !!document.querySelector('iframe, frame')
    };
}"""


def collect_page_observations(page) -> dict:
    """Observe the already-loaded main document without following links or submitting forms."""
    try:
        dom = page.evaluate(PAGE_OBSERVATION_SCRIPT, MAX_OBSERVATION_TEXT)
        observed_text = " ".join(dom["text"].split())
        claims = [
            label for label in KNOWN_IDENTITY_LABELS
            if re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", observed_text, re.IGNORECASE)
        ]
        requests = [
            label for label, pattern in REQUEST_TEXT_CUES
            if re.search(pattern, observed_text, re.IGNORECASE)
        ]
        destinations = []
        unknown_target = False
        for raw_form in dom["forms"]:
            form, _findings = _form_evidence(raw_form, page.url)
            if not form["sensitiveFields"]:
                continue
            method = form["method"]
            host = (
                urlsplit(form["actionUrl"]).hostname
                if form["actionUrl"] and method in {"GET", "POST"}
                else None
            )
            unknown_target |= not bool(host)
            item = {
                "host": host or "Unknown",
                "method": method if host else "UNKNOWN",
                "sensitiveFields": form["sensitiveFields"],
                "originRelation": (
                    ("CROSS_ORIGIN" if form["crossOrigin"] else "SAME_ORIGIN")
                    if host else "UNKNOWN"
                ),
            }
            if item not in destinations:
                destinations.append(item)
        if destinations:
            requests.append("Sensitive field types found in page markup")
    except Exception:
        # Failure to collect optional evidence must not invalidate an existing capture.
        return {
            "status": "UNAVAILABLE", "claims": [], "requests": [], "declaredDestinations": [],
            "detail": "Page observations could not be collected. The page's requests and destinations are unknown.",
        }
    detail = (
        "Page text matches are unverified. Form destinations are declared targets only. "
        "No form was submitted. Other requests or destinations may be present."
    )
    if dom["incomplete"]:
        detail += " Only part of the page was covered by this observation."
    if unknown_target:
        detail += " At least one sensitive control had no observable declared HTTP(S) target."
    return {
        "status": "PARTIAL" if dom["incomplete"] or unknown_target else "COMPLETE",
        "claims": claims,
        "requests": requests,
        "declaredDestinations": destinations,
        "detail": detail,
    }


def _empty_result(url: str) -> dict:
    return {
        "status": "UNAVAILABLE", "requestedUrl": sanitize_url(url), "finalUrl": None,
        "pageTitle": "", "screenshotBase64": None, "forms": [], "navigations": [],
        "networkHosts": [], "findings": [], "limitations": list(BASE_LIMITATIONS),
    }


def _inspect_with_browser(url: str, *, _fixture_transport=None) -> dict:
    """Internal test seam, never exposed through inspect_page, CLI, or environment.

    A fixture transport returns {status, headers, body} for reserved .example URLs.
    It never falls back to the network. Production has no fixture transport.
    """
    result = _empty_result(url)
    fixture_mode = _fixture_transport is not None
    checks = {}
    hosts = Counter()
    blocked = Counter()
    observed = 0
    partial = []
    started = time.monotonic()
    response_status = {}
    pending_redirects = []
    redirect_destinations = set()
    followed_redirects = 0

    def allowed(raw):
        try:
            parts = urlsplit(raw)
            if fixture_mode:
                return (parts.scheme in {"http", "https"} and bool(parts.hostname) and parts.hostname.endswith(".example") and parts.username is None, "fixture_only")
            key = (parts.scheme, parts.hostname, parts.port)
            if key not in checks:
                if len(checks) >= MAX_HOSTS:
                    return False, "host_limit"
                checks[key] = _check_url(raw)
            # Cached DNS must never turn credential-bearing or non-HTTP URLs into allowed ones.
            if parts.username is not None or parts.password is not None:
                return False, "url_credentials_blocked"
            return checks[key]
        except (ValueError, TypeError):
            return False, "invalid_url"

    ok, reason = allowed(url)
    if not ok:
        result["detail"] = f"The browser could not open the requested URL ({reason.replace('_', ' ')})."
        result["limitations"].append(result["detail"])
        return result

    def navigation(raw, status, kind):
        clean = sanitize_url(raw)
        if not clean:
            return
        for item in result["navigations"]:
            if item["url"] == clean and item["kind"] == kind:
                if status is not None:
                    item["status"] = status
                return
        if len(result["navigations"]) < MAX_NAVIGATIONS:
            result["navigations"].append({"url": clean, "status": status, "kind": kind})
        elif "Navigation event limit reached." not in partial:
            partial.append("Navigation event limit reached.")

    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, args=[
                "--disable-dev-shm-usage", "--disable-background-networking", "--disable-component-update",
                "--disable-sync", "--no-first-run", "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
                "--disable-features=MediaRouter",
            ])
            context = None
            try:
                context = browser.new_context(
                    viewport={"width": 390, "height": 844}, device_scale_factor=1,
                    accept_downloads=False, service_workers="block", java_script_enabled=True,
                    permissions=[], locale="en-IN", timezone_id="Asia/Kolkata",
                )
                context.set_default_timeout(4000)
                context.route_web_socket("**/*", lambda websocket: websocket.close())

                def handle_route(route):
                    nonlocal observed
                    request = route.request
                    observed += 1
                    try:
                        host = urlsplit(request.url).hostname
                        if host and (host in hosts or len(hosts) < MAX_HOSTS):
                            hosts[host.lower()] += 1
                        if observed > MAX_REQUESTS or time.monotonic() - started > 22:
                            blocked["request_or_time_limit"] += 1
                            route.abort("blockedbyclient")
                            return
                        if request.method.upper() not in {"GET", "HEAD"}:
                            blocked["non_get_head"] += 1
                            route.abort("blockedbyclient")
                            return
                        allowed_request, why = allowed(request.url)
                        if not allowed_request:
                            blocked[why] += 1
                            route.abort("blockedbyclient")
                            return
                        if request.resource_type in {"media"}:
                            blocked["media"] += 1
                            route.abort("blockedbyclient")
                            return
                        if fixture_mode:
                            fixture = _fixture_transport(request.url)
                            if fixture is None:
                                blocked["missing_fixture"] += 1
                                route.abort("blockedbyclient")
                                return
                            status = fixture.get("status", 200)
                            headers = fixture.get("headers", {})
                            body = fixture.get("body", "")
                        else:
                            response = route.fetch(max_redirects=0, max_retries=0, timeout=6000)
                            status, headers = response.status, response.headers
                            if int(headers.get("content-length", "0") or "0") > MAX_RESPONSE_BYTES:
                                blocked["response_size_limit"] += 1
                                route.abort("blockedbyclient")
                                return
                            body = response.body()
                            if len(body) > MAX_RESPONSE_BYTES:
                                blocked["response_size_limit"] += 1
                                route.abort("blockedbyclient")
                                return
                        if "attachment" in headers.get("content-disposition", "").lower():
                            blocked["download"] += 1
                            route.abort("blockedbyclient")
                            return
                        is_main = request.is_navigation_request() and request.frame == page.main_frame
                        if is_main:
                            response_status[request.url] = status
                            kind = "initial" if not result["navigations"] else ("http_redirect" if request.url in redirect_destinations else "navigation")
                            navigation(request.url, status, kind)
                        if status in REDIRECT_STATUSES and headers.get("location"):
                            destination = urljoin(request.url, headers["location"])
                            permitted, why = allowed(destination)
                            if not permitted:
                                blocked["redirect_" + why] += 1
                                route.abort("blockedbyclient")
                                return
                            if is_main:
                                navigation(destination, None, "http_redirect")
                                # Playwright routing only intercepts the first request in an
                                # automatic redirect chain. Stop that chain and navigate afresh
                                # after this handler returns so every hop is policy checked.
                                pending_redirects.append(destination)
                                redirect_destinations.add(destination)
                                route.abort("aborted")
                                return
                            blocked["subresource_redirect"] += 1
                            route.abort("blockedbyclient")
                            return
                        # APIResponse bodies are decoded; do not forward stale transfer sizes/encodings.
                        headers = {key: value for key, value in headers.items() if key.lower() not in {"content-encoding", "content-length", "transfer-encoding"}}
                        route.fulfill(status=status, headers=headers, body=body)
                    except Exception:
                        blocked["request_failed"] += 1
                        try:
                            route.abort("failed")
                        except Exception:
                            pass

                context.route("**/*", handle_route)
                page = context.new_page()
                page.on("dialog", lambda dialog: dialog.dismiss())
                page.on("popup", lambda popup: popup.close())

                def handle_frame(frame):
                    if frame == page.main_frame and _origin(frame.url):
                        clean = sanitize_url(frame.url)
                        previous = next((item for item in reversed(result["navigations"]) if item["url"] == clean), None)
                        if previous is None:
                            navigation(frame.url, response_status.get(frame.url), "initial" if not result["navigations"] else "navigation")

                page.on("framenavigated", handle_frame)
                def navigate(target):
                    nonlocal followed_redirects
                    while target:
                        remaining = 22 - (time.monotonic() - started)
                        if remaining <= 0 or followed_redirects > 8:
                            partial.append("Navigation time or redirect limit reached.")
                            return False
                        try:
                            page.goto(target, wait_until="domcontentloaded", timeout=min(12000, max(100, remaining * 1000)))
                        except Exception:
                            if not pending_redirects:
                                partial.append("A navigation did not complete normally; no successful verdict is inferred.")
                                return False
                        if pending_redirects:
                            followed_redirects += 1
                            target = pending_redirects.pop(0)
                        else:
                            return _origin(page.url) is not None
                    return False

                loaded = navigate(url)
                if loaded:
                    try:
                        for _ in range(12):
                            page.wait_for_timeout(100)
                            if pending_redirects:
                                loaded = navigate(pending_redirects.pop(0))
                                if not loaded:
                                    break
                        if not loaded:
                            raise RuntimeError("No inspectable document")
                        result["finalUrl"] = sanitize_url(page.url)
                        result["pageTitle"] = re.sub(r"[\x00-\x1f\x7f]", " ", page.title())[:200]
                        main_status = response_status.get(page.url)
                        if main_status is not None and not 200 <= main_status < 300:
                            partial.append(f"The final page returned HTTP {main_status}. The evidence may describe an error or challenge page.")
                        dom = page.evaluate(DOM_FORMS_SCRIPT)
                        signatures = set()
                        for raw_form in dom.get("forms", [])[:MAX_FORMS]:
                            form, findings = _form_evidence(raw_form, page.url)
                            signature = json.dumps(form, sort_keys=True)
                            if signature not in signatures:
                                signatures.add(signature)
                                result["forms"].append(form)
                                result["findings"].extend(findings)
                        if dom.get("truncated"):
                            partial.append("Form inspection limit reached.")
                        result["status"] = "COMPLETE"
                    except Exception:
                        partial.append("The main-document DOM could not be fully inspected.")
                    try:
                        png = page.screenshot(type="png", full_page=False, timeout=4000, animations="disabled")
                        if len(png) <= MAX_SCREENSHOT_BYTES:
                            result["screenshotBase64"] = base64.b64encode(png).decode("ascii")
                        else:
                            partial.append("Viewport screenshot exceeded the output size limit and was omitted.")
                    except Exception:
                        partial.append("Viewport screenshot was unavailable.")
                else:
                    partial.append("No inspectable main document was loaded.")
            finally:
                if context is not None:
                    context.close()
                browser.close()
    except Exception:
        partial.append("Browser inspection was unavailable; browser startup or execution failed.")

    result["networkHosts"] = [{"host": host, "count": count} for host, count in sorted(hosts.items(), key=lambda item: (-item[1], item[0]))]
    if blocked:
        counts = ", ".join(f"{key}={value}" for key, value in sorted(blocked.items()))
        result["findings"].append({
            "code": "BROWSER_REQUESTS_RESTRICTED", "severity": "INFO",
            "summary": "Requests were stopped by the passive inspection policy; page behavior may be incomplete.",
            "evidence": counts,
        })
        partial.append("One or more requests were restricted or unavailable: " + counts + ".")
    if partial:
        result["limitations"].extend(dict.fromkeys(partial))
        if result["status"] == "COMPLETE" or result["screenshotBase64"] or result["forms"]:
            result["status"] = "PARTIAL"
    if result["status"] == "UNAVAILABLE":
        result["detail"] = "The headless browser did not load a page it could inspect."
    result["findings"] = result["findings"][:72]
    return result


def inspect_page(url: str) -> dict:
    """Inspect one public HTTP(S) URL; no configurable network-guard bypass."""
    return _inspect_with_browser(url)


def _main():
    try:
        incoming = sys.stdin.buffer.read(65_537)
        if len(incoming) > 65_536:
            raise ValueError("Input exceeds byte limit")
        payload = json.loads(incoming.decode("utf-8"))
        url = payload.get("url") if isinstance(payload, dict) else None
        result = inspect_page(url) if isinstance(url, str) else _empty_result("")
        if not isinstance(url, str):
            result["limitations"].append("A URL string is required.")
    except Exception:
        result = _empty_result("")
        result["limitations"].append("Inspection input could not be processed.")
    sys.stdout.write(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    sys.stdout.flush()


if __name__ == "__main__":
    _main()
