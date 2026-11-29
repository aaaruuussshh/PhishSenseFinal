"""Exercise the real FastAPI app with page capture deliberately unavailable."""
import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

BACKEND = Path(r'C:\Users\Aarus\OneDrive\Documents\ChatGPT\EL sem3\phase1_backend')
sys.path.insert(0, str(BACKEND))
spec = importlib.util.spec_from_file_location('bank_regression_server', BACKEND / 'server.py')
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
from fastapi.testclient import TestClient


class BankRegression(unittest.TestCase):
    def test_official_domain_identity_cannot_match_suffix_or_embedded_www(self):
        for url in ('https://sbi.bank.in/', 'https://www.hdfc.bank.in/'):
            self.assertTrue(server.is_trusted_domain(url))
        for url in ('https://sbi.bank.in.example/', 'https://sbi-account-verify.example/', 'https://sbi.www.bank.in/'):
            self.assertFalse(server.is_trusted_domain(url))

    def test_official_capture_failure_is_unavailable_and_not_safe_or_dangerous(self):
        capture = {'error': 'controlled capture failure', 'screenshot_base64': None}
        with patch.object(server, 'API_KEY', ''), patch.object(server, 'detonate', AsyncMock(return_value=capture)), patch.object(server, 'run_heuristic_engine', return_value={}), patch.object(server.key_manager, 'get_key', AsyncMock()) as get_key:
            with TestClient(server.app) as client:
                for url in ('https://sbi.bank.in/', 'https://www.hdfc.bank.in/'):
                    response = client.post('/analyze', json={'url': url})
                    self.assertEqual(response.status_code, 200)
                    result = response.json()
                    self.assertEqual(result['verdict'], 'AI_UNAVAILABLE')
                    self.assertIsNone(result['totalRiskScore'])
                    self.assertIn('page capture failed', result['forensicData']['geminiAnalysis']['reasoning'])
            get_key.assert_not_awaited()


if __name__ == '__main__':
    unittest.main()
