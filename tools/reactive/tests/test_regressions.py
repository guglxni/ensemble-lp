import copy
import io
import unittest
import urllib.error

from tools.reactive.canonical import CanonicalError
from tools.reactive.evidence import EvidenceStore
from tools.reactive.monitor import Monitor
from tools.reactive.report import build_report
from tools.reactive.tests.test_cli_report import healthy_components, report_for
from tools.reactive.tests.test_monitor import (
    DEPLOYER,
    ORIGIN,
    RC,
    REF,
    TOPIC0,
    TX,
    FakeMCP,
    FakeRPC,
    network_response,
    subscription,
)
from tools.reactive.transport import JsonRPCClient, MCPClient, TransportError


class BoundaryRegressionTests(unittest.TestCase):
    def test_unrelated_inactive_history_does_not_fail_exact_active_filter(self):
        response = {"verdict": "OK_SUBSCRIPTIONS", "data": {"subscriptions": [subscription(), subscription(active=False, topic0="0x" + "99" * 32)]}}
        monitor = Monitor(FakeMCP(response), FakeRPC({}), mode="synthetic")
        result = monitor.subscriptions(
            RC,
            expected={
                "origin_chain_id": 1301, "origin_contract": ORIGIN, "topic0": TOPIC0,
                "topic1": "any", "topic2": "any", "topic3": "any",
            },
        )
        self.assertEqual(result["verdict"], "OK")

    def test_health_unknown_active_count_and_explicit_cannot_pay_are_not_ok(self):
        unknown = Monitor(FakeMCP({"data": {"debt": 0, "reserves": 10}}), FakeRPC({}), mode="synthetic").health(RC)
        cannot_pay = Monitor(
            FakeMCP({"data": {"debt": 0, "reserves": 10, "activeSubscriptionCount": 1, "canPay": False}}),
            FakeRPC({}),
            mode="synthetic",
        ).health(RC)
        self.assertEqual(unknown["verdict"], "UNAVAILABLE")
        self.assertIsNone(unknown["data"]["can_react"])
        self.assertEqual(cannot_pay["verdict"], "FAIL")
        self.assertIn("CANNOT_PAY", {item["code"] for item in cannot_pay["findings"]})

    def test_trace_reactive_unknown_react_result_is_warn(self):
        from tools.reactive.tests.test_cli_report import CliTests
        response = CliTests().fixture_value()["mcp"]["trace_reactive_tx"]
        del response["data"]["reactSucceeded"]
        result = Monitor(FakeMCP(response), FakeRPC({}), mode="synthetic").trace_reactive("0x" + "22" * 32)
        self.assertEqual(result["verdict"], "WARN")
        self.assertIn("REACT_EXECUTION_UNKNOWN", {item["code"] for item in result["findings"]})

    def test_trace_origin_malformed_source_hash_is_unavailable(self):
        response = {"data": {"reactiveTransactions": [], "sourceBlockHash": "bad"}}
        result = Monitor(FakeMCP(response), FakeRPC({}), mode="synthetic").trace_origin(1301, TX, 0)
        self.assertEqual(result["verdict"], "UNAVAILABLE")
        self.assertIn("MALFORMED_MCP_RESPONSE", {item["code"] for item in result["findings"]})

    def test_destination_preserves_known_revert_when_finality_rpc_fails(self):
        responses = {
            ("eth_chainId", None): "0x515",
            ("eth_getTransactionReceipt", TX): {
                "transactionHash": TX, "blockNumber": "0x64", "blockHash": "0x" + "44" * 32, "status": "0x0",
            },
            ("eth_getBlockByNumber", "0x64"): {"number": "0x64", "hash": "0x" + "44" * 32},
            ("eth_getBlockByNumber", "latest"): {"number": "0x65", "hash": "0x" + "55" * 32},
            ("eth_getBlockByNumber", "finalized"): TransportError("RPC_TIMEOUT"),
        }
        result = Monitor(FakeMCP(network_response()), FakeRPC(responses), mode="synthetic").destination(1301, "https://rpc.example", TX)
        self.assertEqual(result["verdict"], "FAIL")
        codes = {item["code"] for item in result["findings"]}
        self.assertIn("DESTINATION_REVERTED", codes)
        self.assertIn("RPC_TIMEOUT", codes)

    def test_mcp_rejects_float_arguments_before_spawning(self):
        spawned = []
        client = MCPClient(
            EvidenceStore(__import__("tempfile").mkdtemp() + "/runs"),
            command_prefix=["definitely-not-run"],
        )
        # Patch Popen through the module so no executable lookup can occur.
        from unittest import mock
        with mock.patch("tools.reactive.transport.subprocess.Popen", side_effect=AssertionError("subprocess spawned")) as popen:
            with self.assertRaises(CanonicalError):
                client.call("get_rc_health", {"rc": RC, "lookbackBlocks": 1.5})
        popen.assert_not_called()
        self.assertEqual(spawned, [])

    def test_report_rejects_malformed_nested_lane_and_topic(self):
        bad_lane = healthy_components()
        bad_lane[0]["data"]["lanes"] = ["not-an-object"]
        bad_topic = healthy_components()
        bad_topic[1]["data"]["subscriptions"][0]["topics"][0] = "not-a-topic"
        for components in (bad_lane, bad_topic):
            with self.subTest(kind=components[0]["kind"]), self.assertRaises(CanonicalError):
                report_for(components)

    def test_rpc_http_503_is_retried_with_bounded_attempts(self):
        body = b'{"jsonrpc":"2.0","id":1,"result":"0x515"}'
        calls = []

        class Response:
            status = 200
            def read(self, _limit):
                return body
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False

        def opener(*_args, **_kwargs):
            calls.append(1)
            if len(calls) < 3:
                raise urllib.error.HTTPError("https://rpc.example", 503, "busy", {}, io.BytesIO(b"busy"))
            return Response()

        client = JsonRPCClient(
            EvidenceStore(__import__("tempfile").mkdtemp() + "/runs"),
            opener=opener,
            sleeper=lambda _seconds: None,
        )
        result, evidence = client.call("https://rpc.example", "eth_chainId", [])
        self.assertEqual(result, "0x515")
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(evidence), 3)


if __name__ == "__main__":
    unittest.main()
