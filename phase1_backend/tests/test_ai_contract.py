"""Malformed model output must never become a completed safe verdict."""
import asyncio
import json
import os
import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
import server
from ai_contract import validate_ai_result
from key_manager import GeminiKeyManager

VALID = {'is_phishing': False, 'confidence': 95, 'brand_impersonated': None,
         'red_flags': [], 'reasoning': 'Synthetic decision based on supplied evidence.'}


class AiContractTests(unittest.TestCase):
    def test_invalid_fields_are_rejected_instead_of_coerced(self):
        invalid = [{}, [], None, {**VALID, 'is_phishing': None}, {**VALID, 'is_phishing': 'false'},
                   {**VALID, 'confidence': True}, {**VALID, 'confidence': float('nan')},
                   {**VALID, 'confidence': 101}, {**VALID, 'confidence': '95'},
                   {**VALID, 'confidence': 10 ** 500},
                   {**VALID, 'brand_impersonated': []}, {**VALID, 'red_flags': 'flag'},
                   {**VALID, 'brand_impersonated': 'Impersonated brand'}, {**VALID, 'red_flags': ['Credential phishing']},
                   {**VALID, 'red_flags': [None]}, {**VALID, 'reasoning': ''}]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_ai_result(value)

    def test_valid_decision_is_preserved(self):
        self.assertEqual(validate_ai_result(VALID), VALID)

    def test_cloud_free_key_manager_does_not_block_startup(self):
        with patch.dict(os.environ, {}, clear=True):
            manager = GeminiKeyManager()
        self.assertIsNone(asyncio.run(manager.get_key()))
        self.assertEqual(manager.status['active'], 0)

    def test_local_primary_does_not_call_cloud_and_has_correct_provenance(self):
        with patch.object(server, 'AI_PROVIDER', 'local'), \
             patch.object(server, 'analyze_with_local_vision', AsyncMock(return_value=VALID)), \
             patch.object(server, 'analyze_url_text_with_gemini', AsyncMock()) as cloud:
            result = asyncio.run(server.analyze_deep_with_fallback('https://paypal-verify.example/login', None, [], []))
        cloud.assert_not_awaited()
        self.assertTrue(result['ai_available'])
        self.assertFalse(result['fallbackUsed'])
        self.assertEqual(result['analysisMode'], 'url_text_only')
        self.assertIn('Page could not be inspected', result['reasoning'])

    def test_invalid_primary_triggers_local_fallback_only_in_auto_mode(self):
        with patch.object(server, 'AI_PROVIDER', 'auto'), patch.object(server, 'LOCAL_AI_ENABLED', True), \
             patch.object(server, 'analyze_with_gemini', AsyncMock(return_value={})), \
             patch.object(server, 'analyze_with_local_vision', AsyncMock(return_value=VALID)) as local:
            result = asyncio.run(server.analyze_deep_with_fallback('https://paypal-verify.example/login', 'image', [], []))
        local.assert_awaited_once()
        self.assertTrue(result['ai_available'])
        self.assertTrue(result['fallbackUsed'])

    def test_known_domain_capture_failure_never_runs_model(self):
        with patch.object(server, 'AI_PROVIDER', 'local'), \
             patch.object(server, 'analyze_with_local_vision', AsyncMock()) as local:
            result = asyncio.run(server.analyze_deep_with_fallback('https://sbi.bank.in/', None, [], []))
        local.assert_not_awaited()
        self.assertFalse(result['ai_available'])
        self.assertIsNone(result['confidence'])

    def test_bad_decisions_return_json_unavailable_on_both_endpoint_paths(self):
        server.app.dependency_overrides[server.verify_api_key] = lambda: 'test'
        old_limiter = server.limiter.enabled
        server.limiter.enabled = False
        try:
            with TestClient(server.app) as client, patch.object(server, 'AI_PROVIDER', 'gemini'), \
                 patch.object(server, 'is_trusted_domain', return_value=False), \
                 patch.object(server, 'run_heuristic_engine', return_value={}), \
                 patch.object(server, 'get_technical_flags', return_value=[]):
                for screenshot in (None, 'synthetic-image'):
                    for invalid in ({}, {'is_phishing': None}, [], {**VALID, 'confidence': None}, {**VALID, 'red_flags': None}):
                        with self.subTest(screenshot=bool(screenshot), invalid=invalid), \
                             patch.object(server, 'detonate', AsyncMock(return_value={
                                 'final_url': 'https://paypal-verify.example/login', 'page_title': '', 'redirect_chain': [],
                                 'screenshot_base64': screenshot, 'outgoing_links': [], 'error': None})), \
                             patch.object(server, 'analyze_with_gemini', AsyncMock(return_value=invalid)), \
                             patch.object(server, 'analyze_url_text_with_gemini', AsyncMock(return_value=invalid)):
                            response = client.post('/analyze', json={'url': 'https://paypal-verify.example/login'})
                            self.assertEqual(response.status_code, 200)
                            data = response.json()
                            self.assertEqual(data['verdict'], 'AI_UNAVAILABLE')
                            self.assertIsNone(data['totalRiskScore'])
                            self.assertFalse(data['forensicData']['geminiAnalysis']['ai_available'])
        finally:
            server.app.dependency_overrides.pop(server.verify_api_key, None)
            server.limiter.enabled = old_limiter

    def test_weak_negative_needs_other_evidence_to_raise_a_warning(self):
        server.app.dependency_overrides[server.verify_api_key] = lambda: 'test'
        old_limiter = server.limiter.enabled
        server.limiter.enabled = False
        try:
            with TestClient(server.app) as client, patch.object(server, 'AI_PROVIDER', 'gemini'), \
                 patch.object(server, 'is_trusted_domain', return_value=False), \
                 patch.object(server, 'run_heuristic_engine', return_value={}):
                for screenshot in (None, 'synthetic-image'):
                    for flags in ([], ['Potential brand impersonation: unrelated host']):
                        with self.subTest(screenshot=bool(screenshot), flags=bool(flags)), \
                             patch.object(server, 'get_technical_flags', return_value=flags), \
                             patch.object(server, 'detonate', AsyncMock(return_value={
                                 'final_url': 'https://example.test/', 'page_title': '', 'redirect_chain': [],
                                 'screenshot_base64': screenshot, 'outgoing_links': [], 'error': None})), \
                             patch.object(server, 'analyze_with_gemini', AsyncMock(return_value={**VALID, 'confidence': 30})), \
                             patch.object(server, 'analyze_url_text_with_gemini', AsyncMock(return_value={**VALID, 'confidence': 30})):
                            response = client.post('/analyze', json={'url': 'https://example.test/'})
                            self.assertEqual(response.status_code, 200)
                            data = response.json()
                            self.assertEqual(data['verdict'], 'SUSPICIOUS' if flags else 'AI_UNAVAILABLE')
                            self.assertEqual(data['screenshotBase64'], screenshot)
                            if not flags:
                                self.assertIsNone(data['totalRiskScore'])
        finally:
            server.app.dependency_overrides.pop(server.verify_api_key, None)
            server.limiter.enabled = old_limiter

    def test_low_confidence_local_assessments_are_returned_for_review(self):
        url = 'https://example.test/'
        with (
            patch.dict(server.app.dependency_overrides, {server.verify_api_key: lambda: 'test'}),
            patch.object(server.limiter, 'enabled', False),
            patch.object(server, 'AI_PROVIDER', 'local'),
            patch.object(server, 'start_local_model_warmup'),
            patch.object(server, 'is_trusted_domain', return_value=False),
            patch.object(server, 'run_heuristic_engine', return_value={}),
            patch.object(server, 'prefetch_domain_metadata'),
            TestClient(server.app) as client,
        ):
            for screenshot, mode in ((None, 'url_text_only'), ('synthetic-image', 'captured_page')):
                captured = {
                    'final_url': url, 'page_title': '', 'redirect_chain': [],
                    'screenshot_base64': screenshot, 'outgoing_links': [],
                }
                for is_phishing, confidence in ((False, 30), (True, 0)):
                    with (
                        self.subTest(mode=mode, is_phishing=is_phishing),
                        patch.object(server, 'detonate', AsyncMock(return_value=captured)),
                        patch.object(server, 'analyze_with_local_vision', AsyncMock(return_value={
                            **VALID, 'is_phishing': is_phishing, 'confidence': confidence,
                        })),
                    ):
                        response = client.post('/analyze', json={'url': url})
                    self.assertEqual(response.status_code, 200)
                    data = response.json()
                    self.assertEqual(data['verdict'], 'SUSPICIOUS')
                    self.assertEqual(data['screenshotBase64'], screenshot)
                    ai = data['forensicData']['geminiAnalysis']
                    self.assertTrue(ai['ai_available'])
                    self.assertIs(ai['is_phishing'], is_phishing)
                    self.assertEqual(ai['analysisProvider'], server.LOCAL_VISION_MODEL)
                    self.assertEqual(ai['analysisMode'], mode)
                    self.assertEqual(ai['confidence'], confidence)
                    self.assertIn(f'low confidence ({confidence}/100)', ai['reasoning'])
                    self.assertIn(VALID['reasoning'], ai['reasoning'])
