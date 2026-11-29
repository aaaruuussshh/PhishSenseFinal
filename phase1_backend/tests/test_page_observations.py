import json
import unittest
from unittest.mock import AsyncMock, Mock, patch

from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

from browser_forensics import collect_page_observations
import server


class PageObservationTests(unittest.TestCase):
    def test_captured_details_match_observed_markup_and_text_without_contacting_destination(self):
        requests = []
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            context = browser.new_context(service_workers="block")
            context.route("**/*", lambda route: route.abort())
            page = context.new_page()
            page.on("request", lambda request: requests.append(request.url))
            page.set_content("""
                <title>Controlled page</title>
                <h1>Amazon example</h1>
                <p>The notice demands payment in gift vouchers and asks for a redemption code.</p>
                <span hidden>PhonePe</span>
                <form action="https://destination.example/record?token=QUERY_SECRET" method="post">
                    <input type="password" value="FIELD_VALUE_SECRET">
                </form>
            """)
            result = collect_page_observations(page)
            self.assertEqual(result["claims"], ["Amazon"])
            self.assertIn("Gift voucher or redemption-code wording", result["requests"])
            self.assertIn("Payment or transfer wording", result["requests"])
            self.assertEqual(result["declaredDestinations"][0]["host"], "destination.example")
            self.assertEqual(result["declaredDestinations"][0]["sensitiveFields"], ["password"])
            self.assertEqual(requests, [])
            self.assertNotIn("QUERY_SECRET", json.dumps(result))
            self.assertNotIn("FIELD_VALUE_SECRET", json.dumps(result))

            page.set_content("<h1>Campus schedule</h1><p>The library opens at 9 AM.</p>")
            result = collect_page_observations(page)
            self.assertEqual(result["requests"], [])
            self.assertEqual(result["declaredDestinations"], [])
            self.assertNotIn("verdict", result)

    def test_failed_observation_returns_an_explicit_unknown_state(self):
        page = Mock()
        page.evaluate.side_effect = RuntimeError("private browser error")
        result = collect_page_observations(page)
        self.assertEqual(result["status"], "UNAVAILABLE")
        self.assertEqual(result["requests"], [])
        self.assertNotIn("private browser error", result["detail"])

    def test_unavailable_ai_keeps_captured_observations_without_adding_a_verdict(self):
        url = "https://campus.example/bulletin"
        observations = {
            "status": "COMPLETE", "claims": [], "requests": ["Payment or transfer wording"],
            "declaredDestinations": [], "detail": "Page text matches are unverified.",
        }
        capture = {
            "final_url": url, "page_title": "Library bulletin", "redirect_chain": [],
            "screenshot_base64": "c3ludGhldGlj", "outgoing_links": [], "error": None,
            "page_observations": observations,
        }
        with (
            patch.dict(server.app.dependency_overrides, {server.verify_api_key: lambda: "synthetic"}),
            patch.object(server.limiter, "enabled", False),
            patch.object(server, "detonate", AsyncMock(return_value=capture)),
            patch.object(server, "is_trusted_domain", return_value=False),
            patch.object(server, "run_heuristic_engine", return_value={}),
            patch.object(server, "get_technical_flags", return_value=[]),
            patch.object(server, "analyze_deep_with_fallback", AsyncMock(return_value={"ai_available": False})),
            TestClient(server.app) as client,
        ):
            response = client.post("/analyze", json={"url": url})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["verdict"], "AI_UNAVAILABLE")
        self.assertIsNone(result["totalRiskScore"])
        self.assertEqual(result["forensicData"]["pageObservations"], observations)

    def test_off_domain_microsoft_sign_in_is_suspicious_with_low_confidence_ai(self):
        url = "https://portal.example/"
        observations = {
            "status": "COMPLETE",
            "declaredDestinations": [{
                "host": "login.microsoftonline.com", "method": "POST",
                "originRelation": "CROSS_ORIGIN", "sensitiveFields": ["email", "password"],
            }],
        }
        capture = {
            "final_url": url, "page_title": "Sign in to Microsoft", "redirect_chain": [],
            "screenshot_base64": "c3ludGhldGlj", "outgoing_links": [],
            "page_observations": observations,
        }
        analyze_ai = AsyncMock(return_value=server.provider_outcome({
            "is_phishing": False, "confidence": 55, "brand_impersonated": None,
            "red_flags": [], "reasoning": "The page resembles an ordinary sign-in form.",
        }, server.LOCAL_VISION_MODEL, "captured_page"))
        with (
            patch.dict(server.app.dependency_overrides, {server.verify_api_key: lambda: "synthetic"}),
            patch.object(server.limiter, "enabled", False),
            patch.object(server, "AI_PROVIDER", "gemini"),
            patch.object(server, "prefetch_domain_metadata", return_value=None),
            patch.object(server, "detonate", AsyncMock(return_value=capture)),
            patch.object(server, "run_heuristic_engine", return_value={}),
            patch.object(server, "analyze_deep_with_fallback", analyze_ai),
            TestClient(server.app) as client,
        ):
            response = client.post("/analyze", json={"url": url})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["verdict"], "SUSPICIOUS")
        flag, = result["forensicData"]["technicalFlags"]
        self.assertIn("Potential brand impersonation:", flag)
        self.assertIn(flag, analyze_ai.await_args.args[2])
        self.assertEqual(result["forensicData"]["pageObservations"], observations)

    def test_sign_in_mismatch_requires_an_official_claim_and_both_fields(self):
        form = {"declaredDestinations": [{"sensitiveFields": ["email", "password"]}]}
        for host in ("login.microsoftonline.com", "login.live.com", "account.microsoft.com"):
            with self.subTest(host=host):
                url = f"https://{host}/"
                self.assertIsNone(server.microsoft_sign_in_mismatch(url, "Sign in to Microsoft", form))
                self.assertNotIn("Potential brand impersonation:", " ".join(server.get_technical_flags(url)))
        portal = "https://portal.example/"
        self.assertIsNone(server.microsoft_sign_in_mismatch(portal, "Sign in with Microsoft", form))
        self.assertIsNone(server.microsoft_sign_in_mismatch(portal, "Sign in to Microsoft | Help", form))
        self.assertIsNone(server.microsoft_sign_in_mismatch(portal, "Sign in to Microsoft", None))
        password_only = {"declaredDestinations": [{"sensitiveFields": ["password"]}]}
        self.assertIsNone(server.microsoft_sign_in_mismatch(portal, "Sign in to Microsoft", password_only))
