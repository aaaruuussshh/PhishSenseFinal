"""Gemini-unavailable fallback routing and Ollama response validation."""
import asyncio
import json
import unittest
from unittest.mock import AsyncMock, patch

import server


class LocalFallbackRoutingTests(unittest.TestCase):
    def test_gemini_success_skips_local_model(self):
        gemini = {"is_phishing": True, "confidence": 92, "brand_impersonated": "Example",
                  "red_flags": ["Synthetic signal"], "reasoning": "Synthetic Gemini result."}
        with patch.object(server, "analyze_with_gemini", AsyncMock(return_value=gemini)), \
             patch.object(server, "analyze_with_local_vision", AsyncMock()) as local:
            result = asyncio.run(server.analyze_deep_with_fallback("https://example.test", "image", [], []))
        for key, value in gemini.items():
            self.assertEqual(result[key], value)
        self.assertEqual(result['analysisProvider'], 'gemini-2.5-flash')
        local.assert_not_awaited()

    def test_gemini_unavailable_uses_screenshot_fallback(self):
        unavailable = {"ai_available": False, "is_phishing": None, "confidence": None,
                       "brand_impersonated": None, "red_flags": [], "reasoning": "Gemini offline"}
        local_result = {"ai_available": True, "is_phishing": True, "confidence": 88,
                        "brand_impersonated": "Example", "red_flags": ["Synthetic"],
                        "reasoning": "Local screenshot result.", "analysisProvider": "qwen3-vl:4b",
                        "analysisMode": "captured_page", "fallbackUsed": True}
        with patch.object(server, "analyze_with_gemini", AsyncMock(return_value=unavailable)), \
             patch.object(server, "analyze_with_local_vision", AsyncMock(return_value=local_result)) as local:
            result = asyncio.run(server.analyze_deep_with_fallback("https://example.test", "synthetic-base64", ["tech"], ["heuristic"]))
            self.assertEqual(result["analysisProvider"], server.LOCAL_VISION_MODEL)
        self.assertEqual(result["analysisMode"], "captured_page")
        local.assert_awaited_once_with("https://example.test", "synthetic-base64", ["tech"], ["heuristic"])

    def test_gemini_unavailable_uses_text_only_mode_without_image(self):
        unavailable = {"ai_available": False}
        local_result = {"ai_available": True, "analysisProvider": "qwen3-vl:4b", "analysisMode": "url_text_only"}
        with patch.object(server, "analyze_url_text_with_gemini", AsyncMock(return_value=unavailable)), \
             patch.object(server, "analyze_with_local_vision", AsyncMock(return_value=local_result)) as local:
            result = asyncio.run(server.analyze_deep_with_fallback("https://example.test/login", None, [], ["URL flag"]))
        self.assertEqual(result["analysisMode"], "url_text_only")
        local.assert_awaited_once_with("https://example.test/login", None, [], ["URL flag"])


class LocalResultValidationTests(unittest.TestCase):
    def test_uncertain_url_only_negative_does_not_become_safe(self):
        result = {'is_phishing': False, 'confidence': 30, 'analysisMode': 'url_text_only'}
        self.assertEqual(server.calculate_risk_score(result, {}, []), 15.0)
        result['analysisMode'] = 'captured_page'
        self.assertEqual(server.calculate_risk_score(result, {}, []), 40.0)

    def test_truncated_answer_is_unavailable_even_if_content_is_valid_json(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_): pass
            def read(self):
                return json.dumps({'done_reason': 'length', 'message': {'content': json.dumps({
                    'is_phishing': False, 'confidence': 99, 'brand_impersonated': None,
                    'red_flags': [], 'reasoning': 'Incomplete generation.'})}}).encode()
        with patch.object(server.urllib.request, 'urlopen', return_value=FakeResponse()):
            result = asyncio.run(server.analyze_with_local_vision('https://example.test', None, [], []))
        self.assertFalse(result['ai_available'])
        self.assertIsNone(result['confidence'])

    def test_local_model_requires_structured_decision(self):
        response = {"is_phishing": True, "confidence": 86, "brand_impersonated": "Example",
                    "red_flags": ["Synthetic evidence"], "reasoning": "Synthetic analysis."}

        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_): pass
            def read(self): return json.dumps({"message": {"content": json.dumps(response)}}).encode()

        with patch.object(server.urllib.request, "urlopen", return_value=FakeResponse()):
            result = asyncio.run(server.analyze_with_local_vision("https://example.test", "fake-image", [], []))
        self.assertTrue(result["ai_available"])
        self.assertTrue(result["is_phishing"])
        self.assertEqual(result["analysisMode"], "captured_page")
        self.assertTrue(result["fallbackUsed"])

    def test_malformed_local_result_remains_unavailable(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_): pass
            def read(self): return b'{"message":{"content":"{}"}}'

        with patch.object(server.urllib.request, "urlopen", return_value=FakeResponse()):
            result = asyncio.run(server.analyze_with_local_vision("https://example.test", None, [], []))
        self.assertFalse(result["ai_available"])
        self.assertIsNone(result["is_phishing"])
        self.assertEqual(result["analysisMode"], "url_text_only")


if __name__ == "__main__":
    unittest.main(verbosity=2)
