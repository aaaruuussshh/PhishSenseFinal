import unittest
import server
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

class LookalikeTests(unittest.TestCase):
    def test_promotional_parameter_on_unverified_host_requires_review(self):
        for url in ['https://gambah.com/?promo=steve10k', 'https://example.com/?%70romo=offer', 'https://example.com/?referral=friend']:
            flags = server.get_technical_flags(url)
            self.assertTrue(any(f.startswith('Unverified promotional offer:') for f in flags))
            self.assertEqual(server.calculate_risk_score({'is_phishing': False, 'confidence': 99}, {}, flags), 15.0)
        for url in ['https://amazon.in/?promo=sale', 'https://example.com/?utm_source=mail']:
            self.assertFalse(any(f.startswith('Unverified promotional offer:') for f in server.get_technical_flags(url)))

    def test_loaded_lookalike_page_cannot_be_safe_even_after_official_redirect(self):
        server.app.dependency_overrides[server.verify_api_key] = lambda: 'test'
        try:
            with TestClient(server.app) as client, \
                 patch.object(server, 'detonate', AsyncMock(return_value={
                     'final_url': 'https://google.com', 'page_title': 'Google',
                     'redirect_chain': [], 'screenshot_base64': 'synthetic',
                     'outgoing_links': [], 'error': None})), \
                 patch.object(server, 'run_heuristic_engine', return_value={}), \
                 patch.object(server, 'is_trusted_domain', return_value=True):
                response = client.post('/analyze', json={'url': 'https://g0ogle.com'})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['verdict'], 'SUSPICIOUS')
            self.assertTrue(any('impersonation' in f for f in response.json()['forensicData']['technicalFlags']))
        finally:
            server.app.dependency_overrides.pop(server.verify_api_key, None)

    def test_lookalikes_override_safe_ai(self):
        for host in ['goog1e.com', 'g00gle.com', 'micr0soft.com', 'rnicrosoft.com', 'paypa1.com', 'app1e.com', 'faceb00k.com', 'google.com.evil.example']:
            with self.subTest(host=host):
                flags = server.get_technical_flags('https://' + host)
                self.assertTrue(server.find_lookalike_brand(host))
                self.assertEqual(server.calculate_risk_score({'is_phishing': False, 'confidence': 99}, {}, flags), 15.0)

    def test_official_domains_and_path_mentions_are_not_lookalikes(self):
        for host in ['google.com', 'accounts.google.com', 'microsoft.com', 'sbi.bank.in', 'example.com']:
            self.assertIsNone(server.find_lookalike_brand(host))
        self.assertFalse(any(f.startswith('Potential brand impersonation:') for f in server.get_technical_flags('https://example.com/google')))
        from heuristic_engine import _run_heuristics
        flags, _ = _run_heuristics('https://www.iana.org/help/canara-bank-notice')
        self.assertFalse(any(flag.startswith('Typosquatting:') for flag in flags))
        flags, _ = _run_heuristics('https://canara-notice.invalid/')
        self.assertTrue(any(flag.startswith('Typosquatting: CANARA') for flag in flags))

    def test_verified_bank_in_domains_do_not_raise_brand_warnings(self):
        for host in ('icici.bank.in', 'hdfc.bank.in', 'sbi.bank.in', 'axis.bank.in', 'kotak.bank.in',
                     'canarabank.bank.in', 'yes.bank.in'):
            with self.subTest(host=host):
                url = f'https://www.{host}/'
                self.assertTrue(server.is_trusted_domain(url))
                self.assertEqual(server.get_technical_flags(url), [])
                report = server.run_heuristic_engine(url)
                self.assertEqual(report['whitelistMatch'], host)
                self.assertEqual(report['heuristicFlags'], [])

    def test_icici_redirect_uses_verified_bank_domain_policy(self):
        destination = 'https://www.icici.bank.in/'
        origin = 'https://www.icicibank.com/'
        capture = {'final_url': destination, 'page_title': 'ICICI Bank',
                   'redirect_chain': [origin], 'screenshot_base64': 'test-image',
                   'outgoing_links': [], 'error': None}
        old_enabled = server.limiter.enabled
        server.limiter.enabled = False
        server.app.dependency_overrides[server.verify_api_key] = lambda: 'test'
        try:
            with TestClient(server.app) as client, \
                 patch.object(server, 'detonate', AsyncMock(return_value=capture)), \
                 patch.object(server, 'analyze_deep_with_fallback', AsyncMock()) as analyze_ai:
                response = client.post('/analyze', json={'url': origin})
            self.assertEqual(response.status_code, 200)
            result = response.json()
            self.assertEqual(result['verdict'], 'LIKELY SAFE')
            self.assertEqual(result['redFlags'], [])
            self.assertEqual(result['forensicData']['geminiAnalysis']['analysisProvider'], 'domain_policy')
            analyze_ai.assert_not_awaited()
            unrelated_host = 'https://icici.bank.in.unrelated.invalid/'
            self.assertFalse(server.is_trusted_domain(unrelated_host))
            self.assertEqual(server.find_lookalike_brand('icici.bank.in.unrelated.invalid'), 'icici')
        finally:
            server.limiter.enabled = old_enabled
            server.app.dependency_overrides.pop(server.verify_api_key, None)
