import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

from fp.errors import FreeProxyException

import google

AUTHOR = {"citedby": 1074, "hindex": 19, "publications": [
    {"author_pub_id": "author:paper", "num_citations": 42}]}


def success(command, **kwargs):
    Path(command[-1]).write_text(json.dumps(AUTHOR))


class CitationTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, GOOGLE_SCHOLAR_PROXY="")
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_configured_proxy_is_first(self):
        with patch.dict(os.environ, GOOGLE_SCHOLAR_PROXY="http://user:password@proxy:8080"), \
             patch.object(google.subprocess, "run", side_effect=success) as run:
            self.assertEqual(google.fetch_author("author"), AUTHOR)
        self.assertEqual(run.call_args.args[0][-2], "configured-proxy")
        self.assertNotIn("password", str(run.call_args.args[0]))

    def test_configured_proxy_failure_falls_back(self):
        calls = []
        def run(command, **kwargs):
            calls.append(command[-2])
            if len(calls) == 1:
                raise subprocess.CalledProcessError(1, command)
            success(command)
        with patch.dict(os.environ, GOOGLE_SCHOLAR_PROXY="http://proxy:8080"), \
             patch.object(google.subprocess, "run", side_effect=run), patch.object(google.time, "sleep"):
            self.assertEqual(google.fetch_author("author"), AUTHOR)
        self.assertEqual(calls, ["configured-proxy", "direct"])

    def test_configured_proxy_routes_both_connections(self):
        client, proxy = Mock(), Mock()
        client.fill.return_value = copy.deepcopy(AUTHOR)
        module = types.SimpleNamespace(scholarly=client, ProxyGenerator=Mock(return_value=proxy))
        with patch.dict(sys.modules, scholarly=module), \
             patch.dict(os.environ, GOOGLE_SCHOLAR_PROXY="http://proxy:8080"), \
             patch.object(google.logging, "getLogger"):
            self.assertEqual(google.fetch_once("configured-proxy", "author"), AUTHOR)
        proxy.SingleProxy.assert_called_once_with(http="http://proxy:8080")
        client.use_proxy.assert_called_once_with(proxy, proxy)
        proxy.FreeProxies.assert_not_called()

    def test_configured_proxy_errors_do_not_leak_credentials(self):
        import traceback
        with patch.dict(os.environ, GOOGLE_SCHOLAR_ID="author"), \
             patch.object(sys, "argv", ["google.py", "--worker", "configured-proxy", "unused.json"]), \
             patch.object(google, "fetch_once", side_effect=ValueError("http://user:secret@proxy:8080")):
            try:
                google.main()
            except RuntimeError:
                error = traceback.format_exc()
            else:
                self.fail("Expected a failure")
        self.assertNotIn("user:secret", error)
        self.assertIn("check proxy connectivity", error)

    def test_direct_success_does_not_retry(self):
        with patch.object(google.subprocess, "run", side_effect=success) as run:
            self.assertEqual(google.fetch_author("author"), AUTHOR)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0][-2], "direct")
        self.assertEqual(run.call_args.kwargs["timeout"], 45)

    def test_proxy_table_without_code_and_https_columns(self):
        table = b"""<table id="list">
            <tr><th>Protocol</th><th>Country</th><th>IP:Port</th></tr>
            <tr><td>HTTPS</td><td>US</td><td>8.8.8.8:8080</td></tr>
            <tr><td>HTTP</td><td>US</td><td>1.1.1.1:3128</td></tr>
            <tr><td>SOCKS5</td><td>US</td><td>8.8.8.8:1080</td></tr>
        </table>"""
        with patch("fp.fp.requests.get", return_value=Mock(content=table)):
            self.assertEqual(list(google.free_proxy_urls()),
                             ["http://8.8.8.8:8080", "http://1.1.1.1:3128"])

    def test_proxy_table_requires_protocol(self):
        table = b'<table id="list"><tr><th>IP:Port</th></tr></table>'
        with patch("fp.fp.requests.get", return_value=Mock(content=table)):
            with self.assertRaisesRegex(FreeProxyException, "protocol"):
                list(google.free_proxy_urls())

    def test_unusable_proxy_list_fails_cleanly(self):
        invalid = ["127.0.0.1:8080", "169.254.169.254:80", "10.0.0.5:8080",
                   "224.0.0.1:8080", "8.8.8.8:0", "8.8.8.8:65536",
                   "user:pass@8.8.8.8:80", "999.1.2.3:8080"]
        for endpoints in ([], invalid):
            proxy = Mock()
            with patch("fp.fp.FreeProxy.get_proxy_list", return_value=endpoints):
                with self.assertRaisesRegex(RuntimeError, "No usable HTTP proxy"):
                    google.initialize_free_proxy(proxy)
            proxy.SingleProxy.assert_not_called()

    def test_proxy_discovery_is_bounded(self):
        proxy = Mock()
        proxy.SingleProxy.return_value = False
        urls = [f"http://192.0.2.{n}:80" for n in range(1, 6)]
        with patch.object(google, "free_proxy_urls", return_value=urls):
            with self.assertRaisesRegex(RuntimeError, "No usable HTTP proxy"):
                google.initialize_free_proxy(proxy)
        self.assertEqual(proxy.SingleProxy.call_count, 3)

    def test_scholar_retry_uses_remaining_candidates_without_refetching(self):
        proxy = Mock()
        proxy.SingleProxy.side_effect = [False, True]
        urls = [f"http://192.0.2.{n}:80" for n in range(1, 6)]
        with patch.object(google, "free_proxy_urls", return_value=urls) as feed:
            google.initialize_free_proxy(proxy)
            retry = proxy._set_proxy_generator.call_args.args[0]
            self.assertEqual(retry(urls[1]), urls[2])
            with self.assertRaises(StopIteration):
                retry(urls[2])
            feed.assert_called_once()

    def test_timeout_falls_back_to_proxy(self):
        calls = []
        def run(command, **kwargs):
            calls.append(command[-2])
            if len(calls) == 1:
                raise subprocess.TimeoutExpired(command, 120)
            success(command)
        with patch.object(google.subprocess, "run", side_effect=run), patch.object(google.time, "sleep"):
            self.assertEqual(google.fetch_author("author"), AUTHOR)
        self.assertEqual(calls, ["direct", "free-proxy"])

    def test_bad_payload_retries(self):
        calls = []
        def run(command, **kwargs):
            calls.append(command)
            Path(command[-1]).write_text('{}' if len(calls) == 1 else json.dumps(AUTHOR))
        with patch.object(google.subprocess, "run", side_effect=run), patch.object(google.time, "sleep"):
            self.assertEqual(google.fetch_author("author"), AUTHOR)
        self.assertEqual(len(calls), 2)

    def test_total_failure_preserves_previous_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path.cwd()
            try:
                os.chdir(tmp)
                Path("results").mkdir()
                Path("results/gs.json").write_text('previous data')
                with patch.dict(os.environ, GOOGLE_SCHOLAR_ID="author"), patch.object(sys, "argv", ["google.py"]), \
                     patch.object(google.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "worker")) as run, \
                     patch.object(google.time, "sleep"):
                    with self.assertRaisesRegex(RuntimeError, "unchanged"):
                        google.main()
                self.assertEqual(run.call_count, 3)
                self.assertEqual(Path("results/gs.json").read_text(), 'previous data')
            finally:
                os.chdir(old)

    def test_worker_configures_both_connections(self):
        for mode in ("direct", "free-proxy"):
            with self.subTest(mode=mode):
                client, proxy = Mock(), Mock()
                client.fill.return_value = copy.deepcopy(AUTHOR)
                module = types.SimpleNamespace(scholarly=client, ProxyGenerator=Mock(return_value=proxy))
                with patch.dict(sys.modules, scholarly=module), patch.object(
                    google, "free_proxy_urls", return_value=["http://192.0.2.1:8080"]
                ) as feed:
                    self.assertEqual(google.fetch_once(mode, "author"), AUTHOR)
                client.use_proxy.assert_called_once_with(proxy, proxy)
                proxy.FreeProxies.assert_not_called()
                self.assertEqual(feed.call_count, int(mode == "free-proxy"))
                self.assertEqual(proxy.SingleProxy.call_count, int(mode == "free-proxy"))

    def test_output_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            google.write_results(copy.deepcopy(AUTHOR), output)
            data = json.loads((output / "gs.json").read_text())
            self.assertIn("updated", data)
            self.assertEqual(data["publications"]["author:paper"]["num_citations"], 42)
            for path, count in (("citation.json", "1074"), ("h.json", "19"), ("pubs/author:paper.json", "42")):
                self.assertEqual(json.loads((output / path).read_text())["message"], count)

    def test_invalid_data_does_not_touch_output(self):
        for bad in ({}, {**AUTHOR, "citedby": -1}, {**AUTHOR, "publications": []},
                    {**AUTHOR, "publications": [{"author_pub_id": "../../escape", "num_citations": 1}]}):
            with tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "results"
                with self.assertRaises(ValueError):
                    google.write_results(bad, output)
                self.assertFalse(output.exists())

    def test_missing_id_fails_before_fetch(self):
        with patch.dict(os.environ, GOOGLE_SCHOLAR_ID=""), patch.object(google, "fetch_author") as fetch:
            with self.assertRaisesRegex(ValueError, "GOOGLE_SCHOLAR_ID"):
                google.main()
            fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
