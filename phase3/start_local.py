"""Start the owned backend and inspection portal, with an optional Wi-Fi phone API."""
import argparse
import ipaddress
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

PROJECT = Path(__file__).resolve().parents[1]


def private_address(value):
    address = ipaddress.IPv4Address(value)
    if not any(address in ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')):
        raise ValueError('Select a specific private Wi-Fi IPv4 address.')
    return str(address)


def detect_address():
    # UDP connect selects the outbound adapter without sending a packet.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.connect(('192.0.2.1', 9))
        return private_address(sock.getsockname()[0])


def ensure_port_available(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((host, port))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phone-host', help='Laptop private Wi-Fi IPv4; auto-detect if omitted')
    parser.add_argument('--provider', choices=('auto', 'local', 'gemini'), default='local')
    args = parser.parse_args()
    try:
        phone_host = private_address(args.phone_host) if args.phone_host else detect_address()
        for host, port in (('127.0.0.1', 8000), ('127.0.0.1', 8765), (phone_host, 8766)):
            ensure_port_available(host, port)
    except (OSError, ValueError) as exc:
        parser.error(f'Cannot start: {exc}. Existing processes were not stopped. Use --phone-host to select the adapter.')
    python = PROJECT / 'phase1_backend' / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not python.exists():
        parser.error('Create the backend Python environment and install phase1_backend/requirements.txt first.')
    children = []
    env = os.environ.copy()
    env['PYTHONUTF8'] = '1'
    env['PHISHSENSE_AI_PROVIDER'] = args.provider
    env['PHISHSENSE_LOCAL_AI_ENABLED'] = 'true' if args.provider != 'gemini' else 'false'
    env.setdefault('PHISHSENSE_LOCAL_VISION_MODEL', 'qwen3-vl:4b-instruct')
    try:
        backend = subprocess.Popen([str(python), '-X', 'utf8', '-m', 'uvicorn', 'server:app',
            '--host', '127.0.0.1', '--port', '8000'], cwd=PROJECT / 'phase1_backend', env=env)
        children.append(backend)
        deadline = time.monotonic() + 30
        while True:
            if backend.poll() is not None:
                raise RuntimeError('Backend exited during startup; read the terminal output above.')
            try:
                with urlopen('http://127.0.0.1:8000/health', timeout=1) as response:
                    health = json.load(response)
                if 'PhishSense' in health.get('status', ''):
                    break
            except (OSError, ValueError):
                pass
            if time.monotonic() > deadline:
                raise RuntimeError('Backend health was not ready within 30 seconds.')
            time.sleep(.3)
        portal_dir = PROJECT / 'backend_interface'
        command = [str(python), '-X', 'utf8', str(portal_dir / 'console.py'), '--phone-host', phone_host]
        portal = subprocess.Popen(command, cwd=portal_dir, env=env)
        children.append(portal)
        print(f'\nPhone Settings > Backend address: http://{phone_host}:8766/', flush=True)
        print('Laptop portal: http://127.0.0.1:8765/', flush=True)
        print('No adb reverse is needed. Keep this terminal open; Ctrl+C stops these owned services.', flush=True)
        while all(child.poll() is None for child in children):
            time.sleep(.5)
        raise RuntimeError('A service exited; stopping the remaining service.')
    except KeyboardInterrupt:
        pass
    finally:
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()


if __name__ == '__main__':
    main()
