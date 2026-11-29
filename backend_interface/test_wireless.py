"""Exercise LAN API restrictions and actual SQLite auditing with a controlled upstream."""
import argparse
import json
import tempfile
import threading
import unittest
from unittest.mock import patch
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import console


class Upstream(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status":"PhishSense backend is running"}')
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({'verdict': 'SUSPICIOUS', 'totalRiskScore': 42,
            'finalUrl': body['url'], 'forensicData': {'geminiAnalysis': {
                'analysisProvider': 'synthetic-test', 'analysisMode': 'url_text_only'}}}).encode())


class WirelessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original = console.DB, console.UPSTREAM
        console.DB = Path(self.temp.name) / 'audit.sqlite3'
        console.initialize()
        self.upstream = ThreadingHTTPServer(('127.0.0.1', 0), Upstream)
        console.UPSTREAM = f'http://127.0.0.1:{self.upstream.server_port}'
        self.phone = ThreadingHTTPServer(('127.0.0.1', 0), console.PhoneHandler)
        for server in (self.upstream, self.phone):
            threading.Thread(target=server.serve_forever, daemon=True).start()
        self.url = f'http://127.0.0.1:{self.phone.server_port}'

    def tearDown(self):
        for server in (self.upstream, self.phone):
            server.shutdown()
            server.server_close()
        console.DB, console.UPSTREAM = self.original
        self.temp.cleanup()

    def test_phone_health_and_analysis_are_audited(self):
        with urlopen(self.url + '/health') as response:
            self.assertIn('PhishSense', json.load(response)['status'])
        body = {'url': 'https://paypal-verify.example/login?q=A%2Fb'}
        with urlopen(Request(self.url + '/analyze', data=json.dumps(body).encode(),
                            headers={'Content-Type': 'application/json'})) as response:
            self.assertEqual(json.load(response)['verdict'], 'SUSPICIOUS')
        with console.connect() as db:
            row = db.execute('SELECT url,status FROM analysis_requests').fetchone()
        self.assertEqual(tuple(row), (body['url'], 'COMPLETE'))

    def test_phone_cannot_read_portal_database_or_pages(self):
        for path in ('/', '/api/state', '/app.js', '/keys/status'):
            with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                urlopen(self.url + path)
            self.assertEqual(error.exception.code, 403)

    def test_browser_origin_and_wrong_host_are_rejected_without_insert(self):
        for headers in ({'Origin': 'http://unrelated.example'}, {'Host': 'unrelated.example'}):
            with self.subTest(headers=headers), self.assertRaises(HTTPError) as error:
                urlopen(Request(self.url + '/analyze', data=b'{"url":"https://example.com"}', headers=headers))
            self.assertEqual(error.exception.code, 403)
        with console.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM analysis_requests').fetchone()[0], 0)

    def test_listener_configuration_requires_private_adapter_address(self):
        self.assertEqual(console.private_ipv4('192.168.1.148'), '192.168.1.148')
        for value in ('0.0.0.0', '127.0.0.1', '8.8.8.8', 'localhost'):
            with self.assertRaises(argparse.ArgumentTypeError):
                console.private_ipv4(value)

    def test_research_compare_forwards_separately_without_protection_audit(self):
        result = {'status': 'COMPLETE', 'researchOnly': True, 'controlsProtection': False,
                  'modelOutput': .8, 'researchBand': 'HIGH'}
        with patch.object(console, 'research_compare', return_value=(200, result)) as forward:
            with urlopen(Request(self.url + '/research/url-model', data=b'{"url":"https://example.com"}',
                                headers={'Content-Type': 'application/json'})) as response:
                self.assertEqual(json.load(response), result)
        forward.assert_called_once_with({'url': 'https://example.com'}, None)
        with console.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM analysis_requests').fetchone()[0], 0)

    def test_forensics_forwarding_keeps_evidence_out_of_analysis_history(self):
        result = {'status': 'PARTIAL', 'limitations': ['Controlled test only']}
        with patch.object(console, 'research_compare', return_value=(200, result)) as forward:
            with urlopen(Request(self.url + '/forensics', data=b'{"url":"https://example.com"}',
                                headers={'Content-Type': 'application/json', 'X-API-Key': 'synthetic-test'})) as response:
                self.assertEqual(json.load(response), result)
        forward.assert_called_once_with({'url': 'https://example.com'}, 'synthetic-test', '/forensics')
        with console.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM analysis_requests').fetchone()[0], 0)
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(self.url + '/forensics', data=b'{"url":"https://example.com"}',
                            headers={'Origin': 'http://unrelated.example'}))
        self.assertEqual(error.exception.code, 403)
