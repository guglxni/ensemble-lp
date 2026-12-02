import copy
import unittest

from tools.reactive.monitor import (
    LASNA_CHAIN_ID,
    SYSTEM_CONTRACT,
    UNICHAIN_SEPOLIA_CHAIN_ID,
    UNICHAIN_SEPOLIA_PROXY,
    Monitor,
)
from tools.reactive.transport import TransportError


RC = "0x00000000000000000000000000000000000000aa"
DEPLOYER = "0x00000000000000000000000000000000000000bb"
ORIGIN = "0x0000000000000000000000000000000000000001"
TX = "0x" + "11" * 32
REACTIVE_TX = "0x" + "22" * 32
DESTINATION_TX = "0x" + "33" * 32
BLOCK_HASH = "0x" + "44" * 32
FINALIZED_HASH = "0x" + "55" * 32
TOPIC0 = "0x" + "66" * 32
REF = {
    "id": "evidence-0001",
    "transport": "mcp-diagnostic",
    "request_file": "evidence/0001-request.json",
    "request_sha256": "00" * 32,
    "response_file": "evidence/0001-response.bin",
    "response_sha256": "11" * 32,
    "metadata_file": "evidence/0001-metadata.json",
    "metadata_sha256": "22" * 32,
}


def network_response(chain_id=LASNA_CHAIN_ID, proxy=UNICHAIN_SEPOLIA_PROXY):
    return {
        "tool": "get_network_info",
        "network": "lasna",
        "verdict": "OK_NETWORK",
        "findings": [{"stage": "sequencer", "verdict": "SEQUENCER_MOVING"}],
        "data": {
            "architecture": "omni",
            "chainId": chain_id,
            "head": 100,
            "systemContract": SYSTEM_CONTRACT,
            "chains": [
                {"chainId": 1301, "name": "Unichain Sepolia", "callbackProxy": proxy},
                {"chainId": 5318007, "name": "Reactive Lasna", "callbackProxy": None},
            ],
        },
    }


def subscription(active=True, chain_id=1301, contract=ORIGIN, topic0=TOPIC0):
    return {
        "chainId": chain_id,
        "contract": contract,
        "topic0": topic0,
        "topic1": "any",
        "topic2": "any",
        "topic3": "any",
        "active": active,
    }


class FakeMCP:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def call(self, tool, arguments):
        self.calls.append((tool, arguments))
        if isinstance(self.response, Exception):
            raise self.response
        return copy.deepcopy(self.response), [dict(REF)]


class FakeRPC:
    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def call(self, url, method, params):
        self.calls.append((url, method, params))
        key = (method, params[0] if params else None)
        value = self.responses.get(key)
        if isinstance(value, Exception):
            raise value
        if key not in self.responses:
            raise TransportError("FIXTURE_MISSING_RPC_RESPONSE")
        return copy.deepcopy(value), [dict(REF, transport="json-rpc-independent")]


class MonitorTests(unittest.TestCase):
    def monitor(self, mcp_response=None, rpc_responses=None):
        return Monitor(
            FakeMCP(mcp_response if mcp_response is not None else network_response()),
            FakeRPC(rpc_responses or {}),
            mode="synthetic",
        )

    def test_network_validates_lasna_and_required_unichain_lane(self):
        result = self.monitor().network()
        self.assertEqual(result["verdict"], "OK")
        self.assertEqual(result["data"]["chain_id"], 5318007)
        self.assertEqual(result["data"]["required_lanes"][0]["callback_proxy"], UNICHAIN_SEPOLIA_PROXY.lower())
        self.assertEqual(result["mode"], "synthetic")

    def test_network_rejects_wrong_chain_and_proxy(self):
        wrong_chain = self.monitor(network_response(chain_id=1)).network()
        wrong_proxy = self.monitor(network_response(proxy=RC)).network()
        self.assertEqual(wrong_chain["verdict"], "FAIL")
        self.assertIn("REACTIVE_CHAIN_MISMATCH", {f["code"] for f in wrong_chain["findings"]})
        self.assertEqual(wrong_proxy["verdict"], "FAIL")
        self.assertIn("CALLBACK_PROXY_MISMATCH", {f["code"] for f in wrong_proxy["findings"]})

    def test_network_missing_lane_and_stopped_sequencer_are_not_ok(self):
        response = network_response()
        response["data"]["chains"] = []
        response["findings"] = [{"stage": "sequencer", "verdict": "SEQUENCER_STOPPED"}]
        result = self.monitor(response).network()
        codes = {f["code"] for f in result["findings"]}
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("REQUIRED_LANE_MISSING", codes)
        self.assertIn("SEQUENCER_NOT_INGESTING", codes)

    def test_subscriptions_accepts_exact_active_filter(self):
        response = {"verdict": "OK_SUBSCRIPTIONS", "data": {"subscriptions": [subscription()], "deployerSubscriptions": []}}
        result = self.monitor(response).subscriptions(
            RC,
            deployer=DEPLOYER,
            expected={
                "origin_chain_id": 1301, "origin_contract": ORIGIN, "topic0": TOPIC0,
                "topic1": "any", "topic2": "any", "topic3": "any",
            },
        )
        self.assertEqual(result["verdict"], "OK")
        self.assertTrue(result["data"]["subscriptions"][0]["active"])
        self.assertEqual(result["data"]["deployer_check"], "checked")

    def test_subscriptions_rejects_inactive_and_wrong_filter(self):
        inactive = {"data": {"subscriptions": [subscription(active=False)]}}
        wrong = {"data": {"subscriptions": [subscription(chain_id=84532)]}}
        expected = {
            "origin_chain_id": 1301, "origin_contract": ORIGIN, "topic0": TOPIC0,
            "topic1": "any", "topic2": "any", "topic3": "any",
        }
        inactive_result = self.monitor(inactive).subscriptions(RC, expected=expected)
        wrong_result = self.monitor(wrong).subscriptions(RC, expected=expected)
        self.assertEqual(inactive_result["verdict"], "FAIL")
        self.assertIn("SUBSCRIPTION_INACTIVE", {f["code"] for f in inactive_result["findings"]})
        self.assertEqual(wrong_result["verdict"], "FAIL")
        self.assertIn("EXPECTED_FILTER_NOT_ACTIVE", {f["code"] for f in wrong_result["findings"]})

    def test_subscriptions_flags_deployer_eoa_duplicates_and_zero_wildcard(self):
        zero = "0x" + "00" * 32
        first = subscription()
        first["topic1"] = zero
        second = subscription()
        second["topic1"] = zero
        response = {"data": {
            "subscriptions": [first, second],
            "deployerSubscriptions": [subscription()],
        }}
        result = self.monitor(response).subscriptions(RC, deployer=DEPLOYER)
        codes = {f["code"] for f in result["findings"]}
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIn("DEPLOYER_EOA_SUBSCRIPTION", codes)
        self.assertIn("DUPLICATE_ACTIVE_SUBSCRIPTION", codes)
        self.assertIn("ZERO_TOPIC_WILDCARD", codes)

    def test_health_reports_integer_balances_and_derived_capabilities(self):
        response = {"verdict": "OK_HEALTH", "data": {
            "debt": "0x0", "reserves": "1000", "balance": "0x20",
            "activeSubscriptionCount": 1, "paymentFailures": [], "reactReverts": [],
        }}
        result = self.monitor(response).health(RC)
        self.assertEqual(result["verdict"], "OK")
        self.assertEqual(result["data"]["debt"], 0)
        self.assertEqual(result["data"]["reserves"], 1000)
        self.assertEqual(result["data"]["balance"], 32)
        self.assertIs(result["data"]["can_pay"], True)
        self.assertIs(result["data"]["can_react"], True)

    def test_health_positive_debt_and_zero_reserves_fail_closed(self):
        response = {"data": {"debt": 1, "reserves": 0, "balance": 999, "activeSubscriptionCount": 1}}
        result = self.monitor(response).health(RC)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertIs(result["data"]["can_pay"], False)
        self.assertIs(result["data"]["can_react"], False)
        self.assertIn("REACTIVE_DEBT", {f["code"] for f in result["findings"]})
        self.assertIn("NO_REACTIVE_RESERVES", {f["code"] for f in result["findings"]})

    def test_health_unknown_fields_stay_unknown_and_balance_is_not_reserves(self):
        result = self.monitor({"data": {"balance": 999}}).health(RC)
        self.assertEqual(result["verdict"], "UNAVAILABLE")
        self.assertIsNone(result["data"]["debt"])
        self.assertIsNone(result["data"]["reserves"])
        self.assertIsNone(result["data"]["can_pay"])
        self.assertIsNone(result["data"]["can_react"])

    def test_trace_reactive_normalizes_origin_and_callback_delivery_identity(self):
        from tools.reactive.tests.test_cli_report import source_evidence
        source = source_evidence()
        source["receipt"]["logs"][0]["log_index"] = 2
        response = {"verdict": "OK_TRACE", "data": {
            "reactSucceeded": True,
            "origin": {"chainId": 1301, "txHash": TX, "logIndex": 2, "blockHash": BLOCK_HASH,
                       "contract": ORIGIN, "topics": [TOPIC0], "sourceEvidence": source},
            "callbacks": [{
                "destinationChainId": 1301,
                "transactionHash": DESTINATION_TX,
                "recipient": ORIGIN,
                "callbackProxy": UNICHAIN_SEPOLIA_PROXY,
                "reactiveContract": RC,
                "status": "success",
                "requestKey": TOPIC0,
            }],
        }}
        result = self.monitor(response).trace_reactive(REACTIVE_TX)
        self.assertEqual(result["verdict"], "OK")
        self.assertEqual(result["data"]["origin"]["transaction_hash"], TX)
        self.assertEqual(result["data"]["callbacks"][0]["sender"], RC.lower())

    def test_trace_origin_missing_callback_is_warn_not_failure_proof(self):
        from tools.reactive.tests.test_cli_report import source_evidence
        response = {"verdict": "CALLBACK_PENDING", "data": {
            "reactiveTransactions": [{"txHash": REACTIVE_TX, "callbacks": []}],
            "sourceBlockHash": BLOCK_HASH,
            "sourceBlockNumber": 90, "sourceEvidence": source_evidence(),
            "originChainId": 1301, "originContract": ORIGIN, "topics": [TOPIC0],
            "sourceFinalized": False,
        }}
        result = self.monitor(response).trace_origin(1301, TX, 0, rc=RC)
        self.assertEqual(result["verdict"], "WARN")
        self.assertEqual(result["data"]["reactive_transaction_hashes"], [REACTIVE_TX])
        self.assertEqual(result["data"]["callbacks"], [])
        self.assertIn("CALLBACK_NOT_RECORDED", {f["code"] for f in result["findings"]})

    def rpc_responses(self, status="0x1", canonical_hash=BLOCK_HASH, finalized_number=100):
        return {
            ("eth_chainId", None): "0x515",
            ("eth_getTransactionReceipt", TX): {
                "transactionHash": TX,
                "blockNumber": "0x64",
                "blockHash": BLOCK_HASH,
                "status": status,
            },
            ("eth_getBlockByNumber", "0x64"): {"number": "0x64", "hash": canonical_hash},
            ("eth_getBlockByNumber", "latest"): {"number": "0x65", "hash": FINALIZED_HASH},
            ("eth_getBlockByNumber", "finalized"): {
                "number": hex(finalized_number),
                "hash": BLOCK_HASH if finalized_number == 100 else FINALIZED_HASH,
            },
        }

    def test_destination_independently_proves_successful_finalized_receipt(self):
        result = self.monitor(rpc_responses=self.rpc_responses()).destination(1301, "https://sepolia.unichain.org", TX)
        self.assertEqual(result["verdict"], "OK")
        self.assertEqual(result["data"]["chain_id"], 1301)
        self.assertEqual(result["data"]["receipt_status"], 1)
        self.assertEqual(result["data"]["confirmations"], 2)
        self.assertIs(result["data"]["finalized"], True)
        self.assertEqual(result["evidence"][-1]["transport"], "json-rpc-independent")

    def test_destination_detects_reorg_revert_and_nonfinal_receipt(self):
        reorg = self.monitor(rpc_responses=self.rpc_responses(canonical_hash=FINALIZED_HASH)).destination(1301, "https://rpc.example", TX)
        reverted = self.monitor(rpc_responses=self.rpc_responses(status="0x0")).destination(1301, "https://rpc.example", TX)
        pending = self.monitor(rpc_responses=self.rpc_responses(finalized_number=99)).destination(1301, "https://rpc.example", TX)
        self.assertEqual(reorg["verdict"], "FAIL")
        self.assertIn("DESTINATION_REORG", {f["code"] for f in reorg["findings"]})
        self.assertEqual(reverted["verdict"], "FAIL")
        self.assertIn("DESTINATION_REVERTED", {f["code"] for f in reverted["findings"]})
        self.assertEqual(pending["verdict"], "WARN")
        self.assertIs(pending["data"]["finalized"], False)

    def test_destination_missing_receipt_and_rpc_timeout_are_unavailable(self):
        responses = self.rpc_responses()
        responses[("eth_getTransactionReceipt", TX)] = None
        missing = self.monitor(rpc_responses=responses).destination(1301, "https://rpc.example", TX)
        timeout_responses = {("eth_chainId", None): TransportError("RPC_TIMEOUT")}
        timeout = self.monitor(rpc_responses=timeout_responses).destination(1301, "https://rpc.example", TX)
        self.assertEqual(missing["verdict"], "UNAVAILABLE")
        self.assertIn("DESTINATION_RECEIPT_MISSING", {f["code"] for f in missing["findings"]})
        self.assertEqual(timeout["verdict"], "UNAVAILABLE")
        self.assertIn("RPC_TIMEOUT", {f["code"] for f in timeout["findings"]})

    def test_malformed_mcp_schema_is_unavailable_not_live_success(self):
        result = self.monitor({"data": {"chainId": "not-a-chain"}}).network()
        self.assertEqual(result["verdict"], "UNAVAILABLE")
        self.assertIn("MALFORMED_MCP_RESPONSE", {f["code"] for f in result["findings"]})

    def test_mcp_unavailable_preserves_transport_evidence(self):
        error = TransportError("SERVER_BUSY", [REF])
        result = self.monitor(error).network()
        self.assertEqual(result["verdict"], "UNAVAILABLE")
        self.assertEqual(result["evidence"], [REF])
        self.assertIn("SERVER_BUSY", {f["code"] for f in result["findings"]})


if __name__ == "__main__":
    unittest.main()
