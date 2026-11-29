"""Real backend checks; synthetic phishing URLs use reserved .example domains."""
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

CASES = [
    ('official_sbi', 'https://sbi.bank.in/'),
    ('official_hdfc', 'https://www.hdfc.bank.in/'),
    ('official_microsoft', 'https://www.microsoft.com/'),
    ('synthetic_bank_impersonation', 'https://sbi-account-verify.example/login'),
    ('synthetic_visual_typo', 'https://rnicrosoft.example/verify'),
    ('synthetic_many_signals', 'https://login-security-12345.account.portal.secure.example/verify?payment=wallet&update=secure&signin=confirm'),
]
out = Path(__file__).parent / 'data' / 'demo_backend_results.json'
results = []
for label, url in CASES:
    started = time.monotonic()
    try:
        req = Request('http://127.0.0.1:8765/api/analyze', data=json.dumps({'url': url}).encode(), headers={'Content-Type': 'application/json'})
        with urlopen(req, timeout=190) as response:
            data = json.load(response)
        row = {'case': label, 'url': url, 'verdict': data.get('verdict'), 'score': data.get('totalRiskScore'), 'evidence': 'PAGE_CAPTURE' if data.get('screenshotBase64') else 'URL_TEXT_ONLY', 'reasoning': data.get('forensicData', {}).get('geminiAnalysis', {}).get('reasoning')}
    except (HTTPError, URLError, TimeoutError) as exc:
        row = {'case': label, 'url': url, 'error': type(exc).__name__}
    row['duration_seconds'] = round(time.monotonic() - started, 2)
    results.append(row)
    out.write_text(json.dumps(results, indent=2), encoding='utf-8')
    print(json.dumps(row), flush=True)
