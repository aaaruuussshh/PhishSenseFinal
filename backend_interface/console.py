"""Local PhishSense teaching console. Python standard library only."""
import argparse
import ipaddress
import json
import sqlite3
import time
import uuid
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'data' / 'backend_audit.sqlite3'
UPSTREAM = 'http://127.0.0.1:8000'
ANDROID = None


@contextmanager
def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('''CREATE TABLE IF NOT EXISTS analysis_requests (
            id TEXT PRIMARY KEY, received_at TEXT NOT NULL, url TEXT NOT NULL,
            status TEXT NOT NULL, http_status INTEGER, duration_ms INTEGER,
            verdict TEXT, risk_score REAL, evidence_mode TEXT,
            result_json TEXT, error TEXT)''')


def android_data():
    if ANDROID is None:
        return {'available': False, 'message': 'No Android snapshot imported. Use --android-db with a consistent SQLite backup.'}
    try:
        from contextlib import closing
        with closing(sqlite3.connect(ANDROID.as_uri() + '?mode=ro', uri=True)) as db:
            db.row_factory = sqlite3.Row
            schema = [dict(r) for r in db.execute('PRAGMA table_info(scans)')]
            rows = [dict(r) for r in db.execute('SELECT * FROM scans ORDER BY timestamp DESC LIMIT 500')]
            # Sender identity is unnecessary for demonstrating URL storage.
            for row in rows:
                row.pop('sender', None)
            count = db.execute('SELECT COUNT(*) FROM scans').fetchone()[0]
        return {'available': True, 'path': str(ANDROID), 'snapshot_modified_at': datetime.fromtimestamp(ANDROID.stat().st_mtime, timezone.utc).isoformat(), 'count': count, 'schema': schema, 'rows': rows}
    except sqlite3.Error:
        return {'available': False, 'message': 'Snapshot cannot be read as a Room scans database. Supply a consistent backup including committed WAL contents.'}


def analyze(payload, key):
    ident = str(uuid.uuid4())
    started = time.monotonic()
    url = payload.get('url')
    if not isinstance(url, str) or not url.strip() or len(url) > 8192:
        return 400, {'detail': 'Enter a URL of at most 8192 characters.'}
    url = url.strip()
    with connect() as db:
        db.execute('INSERT INTO analysis_requests(id, received_at, url, status) VALUES (?,?,?,?)',
                   (ident, datetime.now(timezone.utc).isoformat(), url, 'PROCESSING'))
    headers = {'Content-Type': 'application/json'}
    if key:
        headers['X-API-Key'] = key
    code, result, error = 502, {}, None
    try:
        req = Request(UPSTREAM + '/analyze', data=json.dumps(payload).encode(), headers=headers, method='POST')
        with urlopen(req, timeout=240) as response:
            code = response.status
            result = json.load(response)
    except HTTPError as exc:
        code = exc.code
        error = 'Backend rejected the request (HTTP %s).' % code
    except (URLError, TimeoutError, OSError):
        error = 'Backend unavailable or timed out. Check the backend terminal and /health.'
    except (ValueError, TypeError):
        error = 'Backend returned an invalid JSON response.'
    if not isinstance(result, dict):
        result, error, code = {}, 'Backend response must be a JSON object.', 502
    # Do not persist screenshots or request headers/API keys in the audit DB.
    stored = {k: v for k, v in result.items() if k != 'screenshotBase64'}
    evidence = ('PAGE_CAPTURE' if result.get('screenshotBase64') else 'URL_TEXT_ONLY') if not error else None
    status = 'ERROR' if error else ('AI_UNAVAILABLE' if result.get('verdict') == 'AI_UNAVAILABLE' else 'COMPLETE')
    with connect() as db:
        db.execute('''UPDATE analysis_requests SET status=?, http_status=?, duration_ms=?, verdict=?,
                      risk_score=?, evidence_mode=?, result_json=?, error=? WHERE id=?''',
                   (status, code, round((time.monotonic()-started)*1000), result.get('verdict'), result.get('totalRiskScore'),
                    evidence, json.dumps(stored), error, ident))
    return code, ({'detail': error} if error else result)


def research_compare(payload, key, endpoint='/research/url-model'):
    """Forward explicit research inputs without writing protection/audit records."""
    url = payload.get('url')
    if not isinstance(url, str) or not url.strip() or len(url) > 8192:
        return 400, {'detail': 'Enter one URL of at most 8192 characters.'}
    headers = {'Content-Type': 'application/json'}
    if key:
        headers['X-API-Key'] = key
    try:
        request = Request(UPSTREAM + endpoint, data=json.dumps({'url': url}).encode(), headers=headers)
        with urlopen(request, timeout=45) as response:
            data = json.load(response)
            if not isinstance(data, dict):
                return 502, {'detail': 'Invalid research response.'}
            return response.status, data
    except HTTPError as exc:
        return exc.code, {'detail': 'Research endpoint rejected the request.'}
    except (OSError, ValueError):
        return 503, {'detail': 'Research endpoint unavailable.'}


class Handler(BaseHTTPRequestHandler):
    def allowed_hosts(self, path):
        hosts = (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')
        if path in ('/health', '/analyze', '/research/url-model', '/capture', '/forensics'):
            hosts += ('127.0.0.1:8000', 'localhost:8000')
        return hosts

    def log_message(self, *_):
        pass  # URLs/keys are not printed to the terminal.

    def respond(self, code, data, content_type='application/json'):
        raw = json.dumps(data).encode() if content_type == 'application/json' else data
        self.send_response(code)
        self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlsplit(self.path).path
        expected = self.allowed_hosts(path)
        if self.headers.get('Host') not in expected:
            return self.respond(403, {'detail': 'Local console only.'})
        if path == '/health':
            try:
                with urlopen(UPSTREAM + '/health', timeout=2) as response:
                    return self.respond(response.status, json.load(response))
            except (OSError, ValueError):
                return self.respond(503, {'detail': 'Backend unavailable'})
        if path in ('/', '/app.js', '/style.css'):
            name, mime = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'), '/style.css': ('style.css', 'text/css')}[path]
            return self.respond(200, (ROOT / name).read_bytes(), mime)
        if path == '/api/state':
            try:
                with urlopen(UPSTREAM + '/health', timeout=2) as response:
                    health = json.load(response)
            except (OSError, ValueError):
                health = {'status': 'OFFLINE'}
            with connect() as db:
                rows = [dict(r) for r in db.execute('SELECT * FROM analysis_requests ORDER BY received_at DESC LIMIT 500')]
                count = db.execute('SELECT COUNT(*) FROM analysis_requests').fetchone()[0]
                schema = [dict(r) for r in db.execute('PRAGMA table_info(analysis_requests)')]
            return self.respond(200, {'health': health, 'upstream': UPSTREAM, 'database': str(DB), 'count': count, 'schema': schema, 'rows': rows, 'android': android_data()})
        return self.respond(404, {'detail': 'Not found'})

    def do_POST(self):
        expected = self.allowed_hosts(self.path)
        if self.headers.get('Host') not in expected:
            return self.respond(403, {'detail': 'Local console only.'})
        origin = self.headers.get('Origin')
        if origin and origin not in tuple('http://' + h for h in expected):
            return self.respond(403, {'detail': 'Cross-origin submission blocked.'})
        if self.path not in ('/analyze', '/api/analyze', '/research/url-model', '/capture', '/forensics'):
            return self.respond(404, {'detail': 'Not found'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length < 1 or length > 65536:
                return self.respond(413, {'detail': 'Request size must be 1–65536 bytes.'})
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError()
        except (ValueError, UnicodeError):
            return self.respond(400, {'detail': 'Expected a JSON object.'})
        if self.path in ('/capture', '/forensics'):
            code, result = research_compare(payload, self.headers.get('X-API-Key'), self.path)
        else:
            forward = research_compare if self.path == '/research/url-model' else analyze
            code, result = forward(payload, self.headers.get('X-API-Key'))
        return self.respond(code, result)


class PhoneHandler(Handler):
    """LAN API listener; never exposes portal pages or stored scan history."""
    def allowed_hosts(self, path):
        return (f'{self.server.server_address[0]}:{self.server.server_port}',)

    def do_GET(self):
        if self.path != '/health' or self.headers.get('Origin'):
            return self.respond(403, {'detail': 'Phone listener exposes only native /health and /analyze requests.'})
        return super().do_GET()

    def do_POST(self):
        if self.path not in ('/analyze', '/research/url-model', '/capture', '/forensics') or self.headers.get('Origin'):
            return self.respond(403, {'detail': 'Phone listener exposes only native app API requests.'})
        return super().do_POST()


def private_ipv4(value):
    try:
        address = ipaddress.IPv4Address(value)
    except ipaddress.AddressValueError:
        raise argparse.ArgumentTypeError('Use the private IPv4 address of this laptop Wi-Fi adapter.')
    if not any(address in ipaddress.ip_network(network) for network in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')):
        raise argparse.ArgumentTypeError('Phone listener must bind a specific RFC1918 address, not a public address or 0.0.0.0.')
    return str(address)


def main():
    global ANDROID, DB
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--android-db', type=Path)
    parser.add_argument('--database', type=Path, default=DB)
    parser.add_argument('--phone-host', type=private_ipv4, help='Optional private Wi-Fi address for the phone API only')
    parser.add_argument('--phone-port', type=int, default=8766)
    args = parser.parse_args()
    DB = args.database.resolve()
    if args.android_db:
        ANDROID = args.android_db.resolve(strict=True)
        if ANDROID == DB:
            parser.error('Android snapshot and backend audit must be different files.')
    initialize()
    print(f'PhishSense console: http://127.0.0.1:{args.port} (Ctrl+C to stop)', flush=True)
    print(f'Audit database: {DB}', flush=True)
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as portal:
        phone = None
        try:
            if args.phone_host:
                phone = ThreadingHTTPServer((args.phone_host, args.phone_port), PhoneHandler)
                threading.Thread(target=phone.serve_forever, daemon=True).start()
                print(f'Phone backend address: http://{args.phone_host}:{args.phone_port}/', flush=True)
                print('Phone and laptop must share a trusted Wi-Fi network. The laptop must stay awake.', flush=True)
            portal.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if phone:
                phone.shutdown()
                phone.server_close()


if __name__ == '__main__':
    main()
