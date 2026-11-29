"""Isolated adapter to the existing ML runtime; no model dependency in the API venv."""
import asyncio
import json
import os
from pathlib import Path
import subprocess

PROJECT = Path(__file__).resolve().parents[1]
WORKER = PROJECT / 'phase3/research_inference.py'
PYTHON = PROJECT / 'ml/.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
_slot = asyncio.Semaphore(1)


def unavailable(detail):
    return {'status': 'UNAVAILABLE', 'researchOnly': True, 'controlsProtection': False, 'detail': detail}


def run_worker(url):
    if not PYTHON.is_file() or not WORKER.is_file():
        return unavailable('The original ML Python environment is not available on this backend.')
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['OMP_NUM_THREADS'] = '1'
    env['OPENBLAS_NUM_THREADS'] = '1'
    result = subprocess.run([str(PYTHON), '-B', '-X', 'utf8', str(WORKER)],
        input=json.dumps({'url': url}), capture_output=True, text=True, encoding='utf-8',
        cwd=PROJECT, env=env, timeout=25,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    if result.returncode != 0:
        return unavailable('The frozen research worker could not start.')
    data = json.loads(result.stdout)
    if not isinstance(data, dict) or data.get('researchOnly') is not True or data.get('controlsProtection') is not False:
        return unavailable('Research worker returned an invalid response.')
    return data


async def compare(url):
    if not isinstance(url, str) or not url.strip() or len(url) > 8192:
        return {'status': 'INVALID_URL', 'researchOnly': True, 'controlsProtection': False,
                'detail': 'Enter one URL of at most 8192 characters.'}
    try:
        await asyncio.wait_for(_slot.acquire(), timeout=2)
    except asyncio.TimeoutError:
        return unavailable('Research comparison is busy. Try again shortly.')
    try:
        return await asyncio.to_thread(run_worker, url.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return unavailable('Frozen research comparison could not complete within its runtime limit.')
    finally:
        _slot.release()
