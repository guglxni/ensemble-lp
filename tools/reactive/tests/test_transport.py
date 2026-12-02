import json
import os
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock

from tools.reactive.canonical import CanonicalError, dumps, loads
from tools.reactive.evidence import EvidenceStore
from tools.reactive.transport import (
    Fixture,
    JsonRPCClient,
    MCPClient,
    TransportError,
)


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def store(self, name="runs"):
        return EvidenceStore(self.root / name)

    def test_mcp_subprocess_uses_argument_array_and_preserves_raw_evidence(self):
        script = self.root / "fake_mcporter.py"
        script.write_text(textwrap.dedent("""
            import json, os, pathlib, sys
            pathlib.Path(sys.argv[0] + '.argv').write_text(json.dumps(sys.argv))
            pathlib.Path(sys.argv[0] + '.env').write_text(json.dumps(dict(os.environ)))
            print('{"tool":"get_network_info","data":{"chainId":5318007}}')
        """))
        store = self.store()
        with mock.patch.dict(os.environ, {"ENSEMBLE_SECRET_CANARY": "do-not-pass"}):
            client = MCPClient(store, command_prefix=[sys.executable, str(script)])
            response, evidence = client.call("get_network_info", {"network": "lasna"})
        self.assertEqual(response["data"]["chainId"], 5318007)
        argv = json.loads(Path(str(script) + ".argv").read_text())
        self.assertEqual(argv[-2:], ["--output", "json"])
        self.assertIn("https://mcp.rnk.dev/mcp.get_network_info(network: \"lasna\")", argv)
        child_env = json.loads(Path(str(script) + ".env").read_text())
        self.assertNotIn("ENSEMBLE_SECRET_CANARY", child_env)
        raw = (store.run_dir / evidence[0]["response_file"]).read_bytes()
        self.assertEqual(loads(raw), response)
        metadata = loads((store.run_dir / evidence[0]["metadata_file"]).read_bytes())
        self.assertEqual(metadata["exit_status"], 0)
        self.assertIn("stderr", metadata)

    def test_mcp_retries_server_busy_then_succeeds(self):
        script = self.root / "retry_mcporter.py"
        script.write_text(textwrap.dedent("""
            import json, pathlib, sys
            counter = pathlib.Path(sys.argv[0] + '.count')
            count = int(counter.read_text()) if counter.exists() else 0
            counter.write_text(str(count + 1))
            if count < 2:
                print(json.dumps({'error': {'code': 'SERVER_BUSY', 'message': 'busy'}}))
            else:
                print(json.dumps({'tool': 'get_network_info', 'data': {'chainId': 5318007}}))
        """))
        store = self.store("retry-runs")
        client = MCPClient(
            store,
            command_prefix=[sys.executable, str(script)],
            sleeper=lambda _seconds: None,
        )
        response, evidence = client.call("get_network_info", {"network": "lasna"})
        self.assertEqual(response["data"]["chainId"], 5318007)
        self.assertEqual(len(evidence), 3)
        self.assertEqual(Path(str(script) + ".count").read_text(), "3")

    def test_mcp_rate_limit_cap_is_unavailable_not_success(self):
        script = self.root / "limited_mcporter.py"
        script.write_text("print('{\"error\":{\"code\":\"RPC_LIMIT_REACHED\"}}')\n")
        client = MCPClient(
            self.store("limited-runs"),
            command_prefix=[sys.executable, str(script)],
            sleeper=lambda _seconds: None,
        )
        with self.assertRaises(TransportError) as caught:
            client.call("get_network_info", {"network": "lasna"})
        self.assertEqual(caught.exception.code, "RPC_LIMIT_REACHED")
        self.assertEqual(len(caught.exception.evidence), 3)

    def test_mcp_timeout_kills_descendant_process_group(self):
        script = self.root / "slow_mcporter.py"
        script.write_text(textwrap.dedent("""
            import pathlib, subprocess, sys, time
            child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
            pathlib.Path(sys.argv[0] + '.pid').write_text(str(child.pid))
            time.sleep(30)
        """))
        client = MCPClient(
            self.store("slow-runs"),
            command_prefix=[sys.executable, str(script)],
            timeout=1.0,
            attempts=1,
        )
        with self.assertRaises(TransportError) as caught:
            client.call("get_network_info", {"network": "lasna"})
        self.assertEqual(caught.exception.code, "MCP_TIMEOUT")
        child_pid = int(Path(str(script) + ".pid").read_text())
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                break
            time.sleep(0.05)
        else:
            self.fail("descendant process survived MCP timeout cleanup")

    def test_mcp_rejects_malformed_and_duplicate_json(self):
        for index, output in enumerate((b'{"a":1,"a":2}\n', b'not-json\n')):
            script = self.root / f"bad_{index}.py"
            script.write_text(f"import sys; sys.stdout.buffer.write({output!r})\n")
            client = MCPClient(
                self.store(f"bad-runs-{index}"),
                command_prefix=[sys.executable, str(script)],
                attempts=1,
            )
            with self.subTest(output=output), self.assertRaises(TransportError) as caught:
                client.call("get_network_info", {"network": "lasna"})
            self.assertEqual(caught.exception.code, "MCP_MALFORMED_JSON")

    def test_fixture_mcp_and_rpc_are_explicitly_synthetic(self):
        fixture_path = self.root / "fixture.json"
        fixture_path.write_bytes(dumps({
            "schema_version": 1,
            "mcp": {"get_network_info": {"tool": "get_network_info", "data": {"chainId": 5318007}}},
            "rpc": [{
                "url": "https://rpc.test",
                "method": "eth_chainId",
                "params": [],
                "response": {"jsonrpc": "2.0", "id": 1, "result": "0x515"},
            }],
        }))
        fixture = Fixture.from_file(fixture_path)
        mcp_response, _ = MCPClient(self.store("fixture-mcp"), fixture=fixture).call(
            "get_network_info", {"network": "lasna"}
        )
        rpc_result, _ = JsonRPCClient(self.store("fixture-rpc"), fixture=fixture).call(
            "https://rpc.test", "eth_chainId", []
        )
        self.assertEqual(mcp_response["data"]["chainId"], 5318007)
        self.assertEqual(rpc_result, "0x515")
        self.assertEqual(fixture.mode, "synthetic")

    def test_rpc_rejects_wrong_id_error_and_duplicate_json(self):
        class Response:
            def __init__(self, body):
                self.body = body
                self.status = 200
                self.headers = {}
            def read(self, _limit):
                return self.body
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False

        bodies = (
            b'{"jsonrpc":"2.0","id":2,"result":"0x1"}',
            b'{"jsonrpc":"2.0","id":1,"result":"0x1","result":"0x2"}',
            b'{"jsonrpc":"2.0","id":1,"error":{"code":-32000,"message":"missing"}}',
        )
        for index, body in enumerate(bodies):
            client = JsonRPCClient(
                self.store(f"rpc-bad-{index}"),
                opener=lambda *_args, _body=body, **_kwargs: Response(_body),
                attempts=1,
            )
            with self.subTest(body=body), self.assertRaises(TransportError):
                client.call("https://rpc.example", "eth_chainId", [])

    def test_secret_rpc_url_is_rejected_before_network_or_logging(self):
        opened = []
        client = JsonRPCClient(
            self.store("secret-runs"),
            opener=lambda *args, **kwargs: opened.append((args, kwargs)),
        )
        secret = "https://user:secret-canary@rpc.example/?token=secret-canary"
        with self.assertRaises(CanonicalError) as caught:
            client.call(secret, "eth_chainId", [])
        self.assertEqual(opened, [])
        self.assertNotIn("secret-canary", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
