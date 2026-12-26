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
from fp.fp import FreeProxy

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
        self.assertEqual(run.call_args.kwargs["timeout"], 120)

    def test_proxy_list_without_code_or_https(self):
        table = b"""<table id="list">
            <tr><th>Protocol</th><th>IP:Port</th><th>Anonymity</th></tr>
            <tr><td>HTTP</td><td>192.0.2.1:8080</td><td>elite</td></tr>
            <tr><td>SOCKS5</td><td>192.0.2.2:1080</td><td>elite</td></tr>
        </table>"""
        original = FreeProxy._REQUIRED_COLUMNS
        proxy = Mock()
        def discover(**kwargs):
            self.assertEqual(FreeProxy()._parse_proxy_list(table), ["192.0.2.1:8080"])
            return True
        proxy.FreeProxies.side_effect = discover
        google.initialize_free_proxy(proxy)
        proxy.FreeProxies.assert_called_once()
        self.assertEqual(FreeProxy._REQUIRED_COLUMNS, original)

    def test_proxy_list_still_requires_protocol(self):
        table = b'<table id="list"><tr><th>IP:Port</th><th>Anonymity</th></tr></table>'
        original = FreeProxy._REQUIRED_COLUMNS
        proxy = Mock()
        proxy.FreeProxies.side_effect = lambda **kw: FreeProxy()._parse_proxy_list(table)
        with self.assertRaisesRegex(FreeProxyException, "protocol"):
            google.initialize_free_proxy(proxy)
        self.assertEqual(FreeProxy._REQUIRED_COLUMNS, original)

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
                with patch.dict(sys.modules, scholarly=module):
                    self.assertEqual(google.fetch_once(mode, "author"), AUTHOR)
                client.use_proxy.assert_called_once_with(proxy, proxy)
                self.assertEqual(proxy.FreeProxies.call_count, int(mode == "free-proxy"))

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
