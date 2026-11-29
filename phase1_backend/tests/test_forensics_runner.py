"""Bounded worker transport, owned cleanup, and isolation from provider secrets."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

import forensics_runner


class ForensicsRunnerTests(unittest.TestCase):
    def setUp(self):
        self.slot = threading.BoundedSemaphore(1)
        self.slot_patch = patch.object(forensics_runner, '_SLOT', self.slot)
        self.slot_patch.start()
        self.addCleanup(self.slot_patch.stop)

    def assert_slot_released(self):
        self.assertTrue(self.slot.acquire(blocking=False), 'inspection slot leaked')
        self.slot.release()

    @staticmethod
    def finished_process(output=b'{"status":"COMPLETE"}', returncode=0):
        process = Mock()
        process.returncode = returncode
        process.communicate.return_value = (output, None)
        process.poll.return_value = returncode
        return process

    def test_timeout_stops_only_the_owned_process_and_releases_slot(self):
        process = Mock()
        process.communicate.side_effect = subprocess.TimeoutExpired('synthetic-worker', 30)
        with patch.object(forensics_runner.subprocess, 'Popen', return_value=process), \
             patch.object(forensics_runner, '_stop_owned') as stop:
            result = forensics_runner.run_inspection('https://example.com/')
        self.assertEqual(result['status'], 'UNAVAILABLE')
        self.assertIn('time limit', ' '.join(result['limitations']))
        self.assertNotIn('verdict', result)
        process.communicate.assert_called_once_with(
            json.dumps({'url': 'https://example.com/'}).encode('utf-8'),
            timeout=forensics_runner.TIMEOUT_SECONDS)
        stop.assert_called_once_with(process)
        self.assert_slot_released()

    def test_invalid_or_oversized_worker_output_never_becomes_success(self):
        cases = (
            (b'not json', 0), (b'[]', 0), (b'{"status":"SAFE"}', 0),
            (b'{"status":"COMPLETE"}', 2),
            (b'x' * 129, 0),
        )
        for output, code in cases:
            with self.subTest(output=output[:60], code=code):
                process = self.finished_process(output, code)
                with patch.object(forensics_runner, 'MAX_OUTPUT_BYTES', 128), \
                     patch.object(forensics_runner.subprocess, 'Popen', return_value=process), \
                     patch.object(forensics_runner, '_stop_owned') as stop:
                    result = forensics_runner.run_inspection('https://example.com/')
                self.assertEqual(result['status'], 'UNAVAILABLE')
                stop.assert_called_once_with(process)
                self.assert_slot_released()

    def test_cleanup_timeout_keeps_inspection_unavailable_and_releases_slot(self):
        process = Mock()
        process.poll.return_value = None
        process.communicate.side_effect = subprocess.TimeoutExpired('synthetic-worker', 30)
        with patch.object(forensics_runner.subprocess, 'Popen', return_value=process), \
             patch.object(forensics_runner, '_stop_owned', side_effect=subprocess.TimeoutExpired('cleanup', 5)):
            result = forensics_runner.run_inspection('https://example.com/')
        self.assertEqual(result['status'], 'UNAVAILABLE')
        process.kill.assert_called_once_with()
        self.assert_slot_released()

    def test_spawn_failure_releases_slot_without_claiming_capture(self):
        with patch.object(forensics_runner.subprocess, 'Popen', side_effect=OSError('synthetic spawn failure')), \
             patch.object(forensics_runner, '_stop_owned') as stop:
            result = forensics_runner.run_inspection('https://example.com/')
        self.assertEqual(result['status'], 'UNAVAILABLE')
        stop.assert_not_called()
        self.assert_slot_released()

    def test_busy_runner_does_not_spawn_or_release_another_requests_slot(self):
        busy = Mock()
        busy.acquire.return_value = False
        with patch.object(forensics_runner, '_SLOT', busy), \
             patch.object(forensics_runner.subprocess, 'Popen') as popen:
            result = forensics_runner.run_inspection('https://example.com/')
        self.assertEqual(result['status'], 'UNAVAILABLE')
        popen.assert_not_called()
        busy.acquire.assert_called_once_with(timeout=2)
        busy.release.assert_not_called()

    def test_windows_cleanup_targets_owned_pid_tree_with_finite_waits(self):
        process = Mock(pid=74123)
        process.poll.side_effect = [None, None]
        with patch.object(forensics_runner.os, 'name', 'nt'), \
             patch.object(forensics_runner.subprocess, 'run') as taskkill:
            forensics_runner._stop_owned(process)
        taskkill.assert_called_once_with(
            ['taskkill', '/PID', '74123', '/T', '/F'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5, check=False)
        process.kill.assert_called_once_with()
        process.communicate.assert_called_once_with(timeout=5)

    def test_completed_process_needs_no_termination(self):
        process = self.finished_process()
        with patch.object(forensics_runner.subprocess, 'run') as taskkill, \
             patch.object(forensics_runner.os, 'killpg', create=True) as kill_group:
            forensics_runner._stop_owned(process)
        taskkill.assert_not_called()
        kill_group.assert_not_called()
        process.kill.assert_not_called()

    def test_real_harmless_worker_receives_exact_url_and_no_provider_secrets(self):
        # This child runs Python JSON I/O only: no Playwright, DNS or page access.
        script = '''import json, os, sys
body = json.load(sys.stdin)
names = ("PHISHSENSE_TEST_API_KEY", "PHISHSENSE_TEST_TOKEN", "PHISHSENSE_TEST_SECRET", "PHISHSENSE_TEST_PASSWORD")
print(json.dumps({"status": "PARTIAL", "requestedUrl": body["url"],
                  "limitations": ["Synthetic Python transport test; no browser opened"],
                  "leakedSecrets": [name for name in names if name in os.environ],
                  "marker": os.environ.get("PHISHSENSE_FORENSICS_TEST_MARKER")}))
'''
        raw_url = 'https://example.com/deep/path?file=A%2FB&lang=en'
        env = {
            'PHISHSENSE_TEST_API_KEY': 'synthetic-do-not-forward',
            'PHISHSENSE_TEST_TOKEN': 'synthetic-do-not-forward',
            'PHISHSENSE_TEST_SECRET': 'synthetic-do-not-forward',
            'PHISHSENSE_TEST_PASSWORD': 'synthetic-do-not-forward',
            'PHISHSENSE_FORENSICS_TEST_MARKER': 'harmless-runtime-setting',
        }
        with tempfile.TemporaryDirectory(prefix='phishsense-forensics-test-') as directory:
            worker = Path(directory) / 'harmless_worker.py'
            worker.write_text(script, encoding='utf-8')
            with patch.object(forensics_runner, 'WORKER', worker), \
                 patch.object(forensics_runner, 'TIMEOUT_SECONDS', 5), \
                 patch.dict(os.environ, env):
                result = forensics_runner.run_inspection(raw_url)
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertEqual(result['requestedUrl'], raw_url)
        self.assertEqual(result['leakedSecrets'], [])
        self.assertEqual(result['marker'], 'harmless-runtime-setting')
        self.assertNotIn('verdict', result)
        self.assert_slot_released()
