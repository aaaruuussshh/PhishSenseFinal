"""Regression checks for browser settling and concurrent dependency warm-up."""

import asyncio
from collections import OrderedDict
from threading import Event
import unittest
from unittest.mock import Mock, patch

import heuristic_engine
import server


class CaptureReadinessTests(unittest.TestCase):
    def test_loaded_visible_page_uses_short_settle(self):
        page = Mock()
        page.evaluate.return_value = True

        server.wait_for_capture(page)

        page.wait_for_load_state.assert_called_once()
        page.wait_for_timeout.assert_called_once_with(650)
        page.remove_listener.assert_called_once()

    def test_unready_page_keeps_the_full_settle_budget(self):
        page = Mock()
        page.evaluate.return_value = False

        server.wait_for_capture(page)

        self.assertGreater(page.wait_for_timeout.call_args.args[0], 2500)

    def test_main_frame_navigation_rechecks_readiness(self):
        page = Mock()
        page.evaluate.return_value = True

        waits = []

        def navigation_during_wait(milliseconds):
            waits.append(milliseconds)
            if len(waits) == 1:
                page.on.call_args.args[1](page.main_frame)

        page.wait_for_timeout.side_effect = navigation_during_wait
        server.wait_for_capture(page)

        self.assertEqual(page.wait_for_load_state.call_count, 2)
        self.assertEqual(waits, [650, 650])


class DomainMetadataTests(unittest.TestCase):
    def setUp(self):
        self.cache = patch.object(heuristic_engine, "_WHOIS_CACHE", OrderedDict())
        self.inflight = patch.object(heuristic_engine, "_WHOIS_INFLIGHT", {})
        self.addCleanup(self.cache.stop)
        self.addCleanup(self.inflight.stop)
        self.cache.start()
        self.inflight.start()

    def test_prefetch_and_analysis_share_one_lookup(self):
        metadata = {"creationDate": "2000-01-01", "registrar": "Example", "country": None, "domainAge": 1000}
        with patch.object(heuristic_engine, "_lookup_whois_data", return_value=metadata) as lookup:
            heuristic_engine.prefetch_domain_metadata("https://example.org/tutorial")
            first = heuristic_engine._get_whois_data("example.org")
            first.pop("domainAge")
            second = heuristic_engine._get_whois_data("example.org")

        self.assertEqual(second, metadata)
        lookup.assert_called_once_with("example.org")

    def test_wait_limit_releases_request_while_lookup_is_running(self):
        release = Event()

        def lookup(_domain):
            release.wait(timeout=2)
            return heuristic_engine._UNKNOWN_WHOIS.copy()

        with patch.object(heuristic_engine, "_lookup_whois_data", side_effect=lookup), \
             patch.object(heuristic_engine, "_WHOIS_WAIT_SECONDS", 0.01):
            _, future = heuristic_engine._whois_lookup("example.net")
            try:
                result = heuristic_engine._get_whois_data("example.net")
                self.assertFalse(future.done())
                self.assertIsNone(result["domainAge"])
            finally:
                release.set()
                future.result(timeout=2)


class LocalModelWarmupTests(unittest.TestCase):
    def test_local_primary_shares_an_inflight_preload(self):
        async def run():
            server.start_local_model_warmup()
            first = server._local_model_load_task
            server.start_local_model_warmup()
            self.assertIs(server._local_model_load_task, first)
            await first
            server.start_local_model_warmup()

        with patch.object(server, "AI_PROVIDER", "local"), \
             patch.object(server, "LOCAL_AI_ENABLED", True), \
             patch.object(server, "_local_model_load_task", None), \
             patch.object(server, "_local_model_warm_until", 0), \
             patch.object(server, "_request_ollama", return_value={"done_reason": "load"}) as request:
            asyncio.run(run())

        request.assert_called_once()
        payload = request.call_args.args[0]
        self.assertEqual(payload["messages"], [])
        self.assertEqual(payload["options"]["num_ctx"], server.LOCAL_AI_CONTEXT_SIZE)
        self.assertEqual(payload["keep_alive"], server.LOCAL_AI_KEEP_ALIVE_SECONDS)


if __name__ == "__main__":
    unittest.main()
