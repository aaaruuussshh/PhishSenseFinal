"""Exercise the real FastAPI contract with an isolated passive-browser worker."""
from copy import deepcopy
import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
import server


OBSERVATION = {
    'status': 'PARTIAL',
    'requestedUrl': 'https://example.com/start',
    'finalUrl': 'https://example.com/sign-in',
    'pageTitle': 'Synthetic sign-in',
    'screenshotBase64': None,
    'forms': [{
        'actionUrl': 'https://identity.example.org/session',
        'actionHost': 'identity.example.org', 'method': 'POST',
        'sensitiveFields': ['password'], 'crossOrigin': True,
        'insecureTransport': False,
    }],
    'navigations': [{'url': 'https://example.com/start', 'status': 302, 'kind': 'initial'}],
    'networkHosts': [{'host': 'example.com', 'count': 2}],
    'findings': [{
        'code': 'CROSS_ORIGIN_SENSITIVE_FORM', 'severity': 'MEDIUM',
        'summary': 'Sensitive form action uses another origin',
        'evidence': 'Observed form action host: identity.example.org',
    }],
    'limitations': ['Synthetic capture ended before all resources completed'],
}


class ForensicsEndpointTests(unittest.TestCase):
    def setUp(self):
        self.limiter_enabled = server.limiter.enabled
        self.old_overrides = dict(server.app.dependency_overrides)
        server.limiter.enabled = False
        server.app.dependency_overrides.pop(server.verify_api_key, None)
        self.client = TestClient(server.app)

    def tearDown(self):
        self.client.close()
        server.limiter.enabled = self.limiter_enabled
        server.app.dependency_overrides.clear()
        server.app.dependency_overrides.update(self.old_overrides)

    def test_evidence_is_returned_without_ai_heuristics_or_an_overall_verdict(self):
        fixture = deepcopy(OBSERVATION)
        with patch.object(server, 'API_KEY', ''), \
             patch.object(server, 'run_inspection', return_value=fixture) as worker, \
             patch.object(server, 'analyze_deep_with_fallback', AsyncMock()) as ai, \
             patch.object(server, 'run_heuristic_engine') as heuristic, \
             patch.object(server, 'detonate', AsyncMock()) as analysis_browser, \
             patch.object(server, 'detonate_sync') as capture_browser:
            response = self.client.post('/forensics', json={'url': '  https://example.com/start  '})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), fixture)
        worker.assert_called_once_with('https://example.com/start')
        ai.assert_not_awaited()
        heuristic.assert_not_called()
        analysis_browser.assert_not_awaited()
        capture_browser.assert_not_called()
        for field in ('verdict', 'totalRiskScore', 'modelOutput', 'geminiAnalysis', 'aiProvider'):
            self.assertNotIn(field, response.json())

    def test_access_key_guard_rejects_missing_and_wrong_keys_before_worker(self):
        with patch.object(server, 'API_KEY', 'synthetic-access-key'), \
             patch.object(server, 'run_inspection') as worker:
            for headers in ({}, {'X-API-Key': 'wrong-key'}):
                with self.subTest(headers=headers):
                    response = self.client.post('/forensics', json={'url': 'https://example.com/'}, headers=headers)
                    self.assertEqual(response.status_code, 403)
            worker.assert_not_called()

    def test_configured_key_and_explicitly_empty_key_configuration_follow_existing_guard(self):
        for configured_key, headers in (
            ('synthetic-access-key', {'X-API-Key': 'synthetic-access-key'}),
            ('', {}),
        ):
            with self.subTest(configured=bool(configured_key)), \
                 patch.object(server, 'API_KEY', configured_key), \
                 patch.object(server, 'run_inspection', return_value=OBSERVATION) as worker:
                response = self.client.post('/forensics', json={'url': 'https://example.com/'}, headers=headers)
                self.assertEqual(response.status_code, 200)
                worker.assert_called_once_with('https://example.com/')

    def test_invalid_url_is_rejected_before_any_worker_starts(self):
        invalid_urls = (
            '', '   ', 'example.com', 'http://', 'file:///etc/passwd',
            'javascript:alert(1)', 'ftp://example.com/file',
            'https://user:secret@example.com/', 'https://@example.com/', 'https://example.com:bad/',
            'https://example.com:65536/', 'https://[broken/',
            'https://example.com/' + 'x' * 8192,
        )
        with patch.object(server, 'API_KEY', ''), patch.object(server, 'run_inspection') as worker:
            for url in invalid_urls:
                with self.subTest(url=url[:100]):
                    response = self.client.post('/forensics', json={'url': url})
                    self.assertEqual(response.status_code, 400)
            worker.assert_not_called()

    def test_missing_or_nonstr_url_is_rejected_by_request_schema_before_worker(self):
        with patch.object(server, 'API_KEY', ''), patch.object(server, 'run_inspection') as worker:
            for body in ({}, {'url': None}, {'url': ['https://example.com/']}):
                with self.subTest(body=body):
                    response = self.client.post('/forensics', json=body)
                    self.assertEqual(response.status_code, 422)
            worker.assert_not_called()

    def test_worker_unavailable_is_preserved_without_fake_capture_or_verdict(self):
        unavailable = {'status': 'UNAVAILABLE', 'limitations': ['Browser worker reached its time limit']}
        with patch.object(server, 'API_KEY', ''), \
             patch.object(server, 'run_inspection', return_value=unavailable):
            response = self.client.post('/forensics', json={'url': 'https://example.com/'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), unavailable)
        self.assertNotIn('verdict', response.json())
        self.assertNotIn('screenshotBase64', response.json())
