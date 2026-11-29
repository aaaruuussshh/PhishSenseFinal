"""Title classification and endpoint regressions; all navigation/AI is synthetic."""
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server
from fastapi.testclient import TestClient


BENIGN_TITLES = [
    "Phishing - Wikipedia",
    "Understanding phishing attacks",
    "Security - Microsoft",
    "Account Security Guide",
    "Malware analysis research",
    "Warning signs of fraud",
    "Phishing", "Security", "Malware", "Warning",
    "This site", "Blocked", "Disabled", "Threat", "Stop!",
    "Dangerous sitemap", "Security warningless guide", "Privacy errors explained",
    "",
]
WARNING_TITLES = [
    "Deceptive site ahead", "Phishing warning", "Security warning",
    "Suspected phishing site", "Dangerous site", "Malware warning",
    "Privacy error", "Your connection is not private",
    "Reported attack page", "Reported attack site",
]
TITLE_FLAG = "Page title contains security warning — link may have been flagged by another service"
CONTRACT = {
    "finalUrl", "pageTitle", "redirectChain", "screenshotBase64",
    "forensicData", "redFlags", "totalRiskScore", "verdict",
}
SAFE_AI = {
    "is_phishing": False, "confidence": 100, "brand_impersonated": None,
    "red_flags": [], "reasoning": "Synthetic benign analysis.",
}


class TitleClassificationTests(unittest.TestCase):
    def test_generic_topics_are_not_security_interstitials(self):
        for title in BENIGN_TITLES:
            with self.subTest(title=title):
                self.assertFalse(server.is_security_warning_title(title))

    def test_explicit_warning_titles_remain_detected(self):
        for title in WARNING_TITLES:
            with self.subTest(title=title):
                self.assertTrue(server.is_security_warning_title(title))

    def test_warning_matching_normalizes_case_and_whitespace(self):
        for title in ["  SECURITY   WARNING  ", "Privacy\nerror", "PHISHING WARNING - Browser"]:
            with self.subTest(title=title):
                self.assertTrue(server.is_security_warning_title(title))


class EndpointTitleRegressionTests(unittest.TestCase):
    def setUp(self):
        self.old_enabled = server.limiter.enabled
        server.limiter.enabled = False
        server.app.dependency_overrides[server.verify_api_key] = lambda: "synthetic-test"
        self.client = TestClient(server.app)
        self.local_patch = patch.object(server, 'analyze_with_local_vision', AsyncMock(return_value={
            'ai_available': False, 'reasoning': 'Synthetic local provider outage.'}))
        self.local_patch.start()

    def tearDown(self):
        self.local_patch.stop()
        self.client.close()
        server.app.dependency_overrides.pop(server.verify_api_key, None)
        server.limiter.enabled = self.old_enabled

    def analyze(self, title, ai=None, technical=None, heuristic=None, error=None):
        sandbox = {
            "final_url": "https://example.com", "page_title": title,
            "redirect_chain": [], "screenshot_base64": "c3ludGhldGlj",
            "outgoing_links": [], "error": error,
        }
        if error:
            sandbox["screenshot_base64"] = None
        with patch.object(server, "detonate", AsyncMock(return_value=sandbox)), \
             patch.object(server, "is_trusted_domain", return_value=False), \
             patch.object(server, "run_heuristic_engine", return_value=heuristic or {}), \
             patch.object(server, "get_technical_flags", return_value=list(technical or [])), \
             patch.object(server, "analyze_with_gemini", AsyncMock(return_value=ai or SAFE_AI)), \
             patch.object(server, "analyze_url_text_with_gemini", AsyncMock(return_value=ai or SAFE_AI)):
            response = self.client.post("/analyze", json={"url": "https://example.com"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(set(data), CONTRACT)
        return data

    def test_benign_titles_neither_add_flag_nor_override_score(self):
        for title in BENIGN_TITLES:
            with self.subTest(title=title):
                data = self.analyze(title)
                self.assertEqual(data["verdict"], "LIKELY SAFE")
                self.assertEqual(data["totalRiskScore"], 5.0)
                self.assertNotIn(TITLE_FLAG, data["redFlags"])
                self.assertNotIn(TITLE_FLAG, data["forensicData"]["technicalFlags"])

    def test_explicit_warnings_keep_flag_and_existing_score_override(self):
        for title in WARNING_TITLES:
            with self.subTest(title=title):
                data = self.analyze(title)
                self.assertEqual(data["verdict"], "SUSPICIOUS")
                self.assertEqual(data["totalRiskScore"], 45.0)
                self.assertIn(TITLE_FLAG, data["redFlags"])
                self.assertIn(TITLE_FLAG, data["forensicData"]["technicalFlags"])

    def test_topic_title_does_not_suppress_independent_evidence(self):
        ai = {"is_phishing": True, "confidence": 90, "brand_impersonated": "Synthetic brand",
              "red_flags": ["Synthetic deceptive form"], "reasoning": "Synthetic independent evidence."}
        heuristic = {"domainAge": 3, "heuristicScore": 80,
                     "heuristicFlags": ["Synthetic heuristic evidence"]}
        technical = ["Synthetic independent domain mismatch"]
        data = self.analyze("Phishing - Wikipedia", ai, technical, heuristic)
        self.assertEqual(data["verdict"], "DANGEROUS")
        self.assertEqual(data["totalRiskScore"], 100.0)
        for key, value in ai.items():
            self.assertEqual(data["forensicData"]["geminiAnalysis"][key], value)
        self.assertEqual(data['forensicData']['geminiAnalysis']['analysisMode'], 'captured_page')
        self.assertEqual(data["forensicData"]["technicalFlags"], technical)
        for flag in technical + heuristic["heuristicFlags"] + ai["red_flags"]:
            self.assertIn(flag, data["redFlags"])
        self.assertNotIn(TITLE_FLAG, data["redFlags"])

    def test_ai_unavailable_contract_is_preserved(self):
        ai = {"ai_available": False, "is_phishing": None, "red_flags": []}
        data = self.analyze("Phishing - Wikipedia", ai)
        self.assertEqual(data["verdict"], "AI_UNAVAILABLE")
        self.assertIsNone(data["totalRiskScore"])
        self.assertNotIn(TITLE_FLAG, data["forensicData"]["technicalFlags"])

    def test_text_fallback_scoring_and_contract_are_preserved(self):
        data = self.analyze("Privacy error", error="Synthetic navigation failure")
        self.assertEqual(data["verdict"], "LIKELY SAFE")
        self.assertEqual(data["totalRiskScore"], 5.0)
        self.assertIsNone(data["screenshotBase64"])
        self.assertEqual(data["pageTitle"], "")
        self.assertNotIn(TITLE_FLAG, data["redFlags"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
