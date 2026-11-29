import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
import server

class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.enabled=server.limiter.enabled
        server.limiter.enabled=False
        server.app.dependency_overrides[server.verify_api_key]=lambda:'test'
        self.client=TestClient(server.app)
    def tearDown(self):
        self.client.close()
        server.limiter.enabled=self.enabled
        server.app.dependency_overrides.pop(server.verify_api_key,None)
    def test_capture_returns_image_without_ai_or_verdict(self):
        fixture={'screenshot_base64':'synthetic-png','final_url':'https://example.com/','page_title':'Example'}
        with patch.object(server,'detonate_sync',return_value=fixture) as browser:
            data=self.client.post('/capture',json={'url':'https://example.com/'}).json()
        browser.assert_called_once_with('https://example.com/',False)
        self.assertEqual(data['status'],'COMPLETE')
        self.assertNotIn('verdict',data)
    def test_failed_capture_does_not_invent_an_image(self):
        with patch.object(server,'detonate_sync',return_value={'screenshot_base64':None}):
            data=self.client.post('/capture',json={'url':'https://example.com/'}).json()
        self.assertEqual(data['status'],'UNAVAILABLE')
        self.assertIsNone(data['screenshotBase64'])
    def test_http_error_document_is_unavailable_in_both_workflows(self):
        url = 'https://www.npci.org.in/'
        blocked = {'http_status': 403, 'screenshot_base64': 'blocked-page',
                   'page_title': 'Access Denied', 'final_url': url}
        with patch.object(server, 'detonate_sync', return_value=blocked):
            capture = self.client.post('/capture', json={'url': url}).json()
        self.assertEqual(capture['status'], 'UNAVAILABLE')
        self.assertIsNone(capture['screenshotBase64'])
        self.assertIn('HTTP 403', capture['detail'])
        with patch.object(server, 'detonate', AsyncMock(return_value=blocked)), \
             patch.object(server, 'analyze_deep_with_fallback', AsyncMock()) as ai, \
             patch.object(server, 'prefetch_domain_metadata'), \
             patch.object(server, 'run_heuristic_engine', return_value={}):
            review = self.client.post('/analyze', json={'url': url}).json()
        self.assertEqual(review['verdict'], 'AI_UNAVAILABLE')
        self.assertIsNone(review['totalRiskScore'])
        self.assertIsNone(review['screenshotBase64'])
        ai.assert_not_awaited()
    def test_rejects_unsupported_scheme_and_credentials(self):
        for url in ('file:///etc/passwd','https://user:secret@example.com/'):
            self.assertEqual(self.client.post('/capture',json={'url':url}).status_code,400)
