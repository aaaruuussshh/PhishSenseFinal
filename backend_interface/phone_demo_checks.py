import json
import sqlite3
import subprocess
import sys
import time
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import emulator_flow_check as flow

SERIAL = 'IFZ5IJF6G6W4QSGM'
OUT = ROOT / 'backend_interface' / 'data' / 'phone_checks'
OUT.mkdir(parents=True, exist_ok=True)

def adb(*args):
    result = subprocess.run([flow.ADB, '-s', SERIAL, *args], capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace'))
    return result.stdout

flow.adb = adb
flow.OUT = OUT

def rows():
    # Copied DB+WAL for observation only; final snapshot is taken with app stopped.
    folder = OUT / str(time.time_ns())
    folder.mkdir()
    for name in ('phishsense.db', 'phishsense.db-wal', 'phishsense.db-shm'):
        try:
            (folder / name).write_bytes(adb('exec-out', 'run-as', 'com.phishsense.mobile', 'cat', 'databases/' + name))
        except RuntimeError:
            pass
    db = sqlite3.connect(folder / 'phishsense.db')
    try:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute('SELECT * FROM scans ORDER BY timestamp')]
    finally:
        db.close()

if __name__ == '__main__':
    command = sys.argv[1]
    if command == 'baseline':
        (OUT / 'baseline.json').write_text(json.dumps([r['scanId'] for r in rows()]))
        print('Baseline saved (scan identifiers only).')
    elif command == 'send':
        adb('shell', 'am', 'start', '-W', '-n', 'com.phishsense.testsender/.MainActivity')
        url, label = sys.argv[2:4]
        tree = flow.dump()
        edit = next(n for n in tree.iter('node') if n.get('class') == 'android.widget.EditText')
        flow.tap(edit)
        adb('shell', 'input', 'keyevent', '123')
        adb('shell', 'input', 'keyevent', *(['67'] * (len(edit.get('text', '')) + 2)))
        adb('shell', 'input', 'text', shlex.quote(url))
        adb('shell', 'input', 'keyevent', '4')
        tree = flow.dump()
        edit = next(n for n in tree.iter('node') if n.get('class') == 'android.widget.EditText')
        if edit.get('text') != url:
            raise RuntimeError('Test URL entry did not match; no notification sent.')
        flow.tap(next(n for n in tree.iter('node') if n.get('text') == 'Send Test Notification'))
        time.sleep(2)
        print('Sent', label, url, flush=True)
    elif command == 'results':
        old = set(json.loads((OUT / 'baseline.json').read_text()))
        keys = ('scanId', 'url', 'localUrlScore', 'localRiskLevel', 'localReasons', 'deepScanStatus', 'finalRisk', 'finalVerdict')
        results = [{k: r[k] for k in keys} for r in rows() if r['scanId'] not in old]
        (OUT / 'results.json').write_text(json.dumps(results, indent=2))
        print(json.dumps(results, indent=2))
    elif command == 'export':
        adb('shell', 'am', 'force-stop', 'com.phishsense.mobile')
        try:
            rows()  # Produce a settled DB+WAL copy while the app is stopped.
            latest = max((p for p in OUT.iterdir() if p.is_dir()), key=lambda p: int(p.name))
            source = sqlite3.connect(latest / 'phishsense.db')
            target = sqlite3.connect(OUT.parent / 'android_demo_snapshot.sqlite3')
            try:
                source.backup(target)
                assert target.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
            finally:
                source.close()
                target.close()
            print('Consistent Android snapshot exported; integrity_check=ok')
        finally:
            adb('shell', 'am', 'start', '-W', '-n', 'com.phishsense.mobile/.MainActivity')
