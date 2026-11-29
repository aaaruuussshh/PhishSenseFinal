"""Research endpoint isolation; no training, model selection, browser or provider calls."""
import asyncio
import subprocess
import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
import server
import research_ml

RESULT = {'status': 'COMPLETE', 'researchOnly': True, 'controlsProtection': False,
          'modelVersion': 'phishsense-url-v4', 'modelOutput': .8, 'researchBand': 'HIGH'}


class ResearchEndpointTests(unittest.TestCase):
    def setUp(self):
        self.enabled = server.limiter.enabled
        server.limiter.enabled = False

    def tearDown(self):
        server.limiter.enabled = self.enabled
        server.app.dependency_overrides.pop(server.verify_api_key, None)

    def test_manual_endpoint_never_detonates_or_runs_deep_analysis(self):
        server.app.dependency_overrides[server.verify_api_key] = lambda: 'test'
        with TestClient(server.app) as client, \
             patch.object(server, 'compare_research_model', AsyncMock(return_value=RESULT)) as worker, \
             patch.object(server, 'detonate', AsyncMock()) as browser, \
             patch.object(server, 'analyze_deep_with_fallback', AsyncMock()) as deep:
            response = client.post('/research/url-model', json={'url': 'https://example.com/path?q=A%2Fb'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), RESULT)
        worker.assert_awaited_once_with('https://example.com/path?q=A%2Fb')
        browser.assert_not_awaited()
        deep.assert_not_awaited()

    def test_access_key_gate_applies_before_research_inference(self):
        with TestClient(server.app) as client, patch.object(server, 'API_KEY', 'synthetic-access-key'), \
             patch.object(server, 'compare_research_model', AsyncMock()) as worker:
            response = client.post('/research/url-model', json={'url': 'https://example.com'})
        self.assertEqual(response.status_code, 403)
        worker.assert_not_awaited()

    def test_worker_timeout_remains_unavailable(self):
        with patch.object(research_ml, 'run_worker', side_effect=subprocess.TimeoutExpired('worker', 25)):
            result = asyncio.run(research_ml.compare('https://example.com'))
        self.assertEqual(result['status'], 'UNAVAILABLE')
        self.assertFalse(result['controlsProtection'])
        self.assertNotIn('modelOutput', result)

    def test_invalid_input_does_not_start_worker(self):
        with patch.object(research_ml, 'run_worker') as worker:
            result = asyncio.run(research_ml.compare(''))
        self.assertEqual(result['status'], 'INVALID_URL')
        worker.assert_not_called()
