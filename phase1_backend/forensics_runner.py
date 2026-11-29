"""Bounded, owned subprocess for passive browser evidence; never an AI verdict."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading

_SLOT = threading.BoundedSemaphore(1)
WORKER = Path(__file__).with_name('browser_forensics.py')
TIMEOUT_SECONDS = 30
MAX_OUTPUT_BYTES = 8 * 1024 * 1024


def unavailable(reason):
    return {'status': 'UNAVAILABLE', 'limitations': [reason]}


def _stop_owned(process):
    if process.poll() is not None:
        return
    if os.name == 'nt':
        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=5, check=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if process.poll() is None:
        process.kill()
    process.communicate(timeout=5)


def run_inspection(url):
    if not _SLOT.acquire(timeout=2):
        return unavailable('Another forensic inspection is running. Try again shortly.')
    process = None
    try:
        # The browser worker needs its runtime and browser paths, not AI/access keys.
        env = {k: v for k, v in os.environ.items()
               if not any(word in k.upper() for word in ('KEY', 'TOKEN', 'SECRET', 'PASSWORD'))}
        kwargs = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {'start_new_session': True}
        process = subprocess.Popen([sys.executable, str(WORKER)], cwd=WORKER.parent,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, env=env, **kwargs)
        output, _ = process.communicate(json.dumps({'url': url}).encode('utf-8'), timeout=TIMEOUT_SECONDS)
        if process.returncode or len(output) > MAX_OUTPUT_BYTES:
            return unavailable('The browser worker could not complete a bounded inspection.')
        result = json.loads(output)
        if not isinstance(result, dict) or result.get('status') not in ('COMPLETE', 'PARTIAL', 'UNAVAILABLE'):
            return unavailable('The browser worker returned an invalid evidence response.')
        return result
    except subprocess.TimeoutExpired:
        return unavailable('Inspection reached the browser time limit; no safety verdict was produced.')
    except (OSError, ValueError):
        return unavailable('Browser forensics is unavailable. Check the backend browser installation.')
    finally:
        try:
            if process is not None:
                try:
                    _stop_owned(process)
                except (OSError, subprocess.TimeoutExpired):
                    # Cleanup trouble must not turn an unavailable inspection into HTTP 500.
                    # The kill remains scoped to this worker and its owned child tree.
                    if process.poll() is None:
                        try:
                            process.kill()
                        except OSError:
                            pass
        finally:
            _SLOT.release()
