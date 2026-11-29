import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import console


class Upstream(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if payload['url'].endswith('/reject'):
            self.send_response(403)
            self.end_headers()
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({'verdict': 'AI_UNAVAILABLE', 'totalRiskScore': None,
                                    'screenshotBase64': 'test-screenshot', 'finalUrl': payload['url']}).encode())


class ConsoleTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        console.DB = Path(self.temp.name) / 'audit.db'
        console.initialize()
        self.backend = ThreadingHTTPServer(('127.0.0.1', 0), Upstream)
        console.UPSTREAM = f'http://127.0.0.1:{self.backend.server_port}'
        self.proxy = ThreadingHTTPServer(('127.0.0.1', 0), console.Handler)
        for server in (self.backend, self.proxy):
            threading.Thread(target=server.serve_forever, daemon=True).start()

    def tearDown(self):
        for server in (self.backend, self.proxy):
            server.shutdown()
            server.server_close()
        self.temp.cleanup()

    def submit(self, url, **headers):
        request = Request(f'http://127.0.0.1:{self.proxy.server_port}/analyze',
                          data=json.dumps({'url': url}).encode(), headers=headers)
        return urlopen(request)

    def test_phone_host_header_response_preserved_audit_excludes_screenshot_and_key(self):
        with self.submit('https://example.com/path?q=1', Host='127.0.0.1:8000', **{'X-API-Key': 'test-secret'}) as response:
            result = json.load(response)
        self.assertEqual(result['screenshotBase64'], 'test-screenshot')
        with console.connect() as db:
            row = dict(db.execute('SELECT * FROM analysis_requests').fetchone())
        self.assertEqual(row['status'], 'AI_UNAVAILABLE')
        self.assertIsNone(row['risk_score'])
        self.assertEqual(row['url'], 'https://example.com/path?q=1')
        self.assertNotIn('screenshotBase64', row['result_json'])
        self.assertNotIn('test-secret', json.dumps(row))

    def test_backend_rejection_saved_as_error(self):
        with self.assertRaises(HTTPError) as error:
            self.submit('https://example.com/reject')
        self.assertEqual(error.exception.code, 403)
        with console.connect() as db:
            row = db.execute('SELECT status,http_status,verdict FROM analysis_requests').fetchone()
        self.assertEqual(tuple(row), ('ERROR', 403, None))

    def test_cross_origin_request_blocked_without_storage(self):
        with self.assertRaises(HTTPError) as error:
            self.submit('https://example.com', Origin='https://unrelated.example')
        self.assertEqual(error.exception.code, 403)
        with console.connect() as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM analysis_requests').fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()
