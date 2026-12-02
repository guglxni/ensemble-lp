import contextlib
import copy
import io
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

from tools.reactive.canonical import CanonicalError, dumps, loads, sha256
from tools.reactive.cli import main
from tools.reactive.report import build_report, human_summary, load_component


RC = "0x00000000000000000000000000000000000000aa"
DEPLOYER = "0x00000000000000000000000000000000000000bb"
ORIGIN = "0x0000000000000000000000000000000000000001"
PROXY = "0x775c9b990ade401060b78d0e98684eef8d2466c1"
SYSTEM = "0x8888888888888888888888888888888888888888"
TX = "0x" + "11" * 32
REACTIVE_TX = "0x" + "22" * 32
DESTINATION_TX = "0x" + "33" * 32
BLOCK_HASH = "0x" + "44" * 32
FINALIZED_HASH = "0x" + "55" * 32
TOPIC0 = "0x" + "66" * 32
REQUEST_KEY = "0x" + "77" * 32


def origin_policy(chain_id=1301):
    return {
        "origin_chain_id": chain_id,
        "origin_contract": ORIGIN,
        "topic0": TOPIC0,
        "topic1": "any",
        "topic2": "any",
        "topic3": "any",
    }


def origin_event(chain_id=1301):
    return {"chain_id": chain_id, "contract": ORIGIN, "topics": [TOPIC0]}


def source_evidence():
    return {
        "receipt": {"transaction_hash": TX, "block_hash": BLOCK_HASH, "block_number": 90, "status": 1,
                    "logs": [{"log_index": 0, "contract": ORIGIN, "topics": [TOPIC0],
                              "transaction_hash": TX, "block_hash": BLOCK_HASH, "block_number": 90,
                              "removed": False}]},
        "block": {"number": 90, "hash": BLOCK_HASH, "timestamp": 1000},
        "latest": {"number": 91, "hash": FINALIZED_HASH},
        "finalized": {"number": 90, "hash": BLOCK_HASH},
    }


EVIDENCE = [{
    "id": "evidence-0001",
    "transport": "mcp-diagnostic",
    "request_file": "evidence/0001-request.json",
    "request_sha256": "00" * 32,
    "response_file": "evidence/0001-response.bin",
    "response_sha256": "11" * 32,
    "metadata_file": "evidence/0001-metadata.json",
    "metadata_sha256": "22" * 32,
}]
RPC_EVIDENCE = [dict(EVIDENCE[0], transport="json-rpc-independent")]


def component(kind, data, verdict="OK", findings=None, evidence=None):
    return {
        "schema_version": 1,
        "kind": kind,
        "mode": "synthetic",
        "verdict": verdict,
        "summary": f"{kind.upper()} {verdict}: synthetic",
        "findings": findings or [],
        "data": data,
        "evidence": copy.deepcopy(EVIDENCE if evidence is None else evidence),
    }


def decode_data():
    return {
        "reactive_transaction_hash": REACTIVE_TX,
        "payload": None,
        "destination_chain_id": 1301,
        "recipient": ORIGIN,
        "gas_limit": 100000,
        "rc": RC,
        "function_signature": "keepEpoch(address,address,uint64,bytes32,bytes32)",
        "diagnostic_verdict": "OK_DECODE",
        "first_address_slot_valid": True,
        "gas_valid": True,
        "recipient_has_code": True,
        "callback_sender_matches_rc": True,
        "destination_debt": 0,
        "destination_debt_clear": True,
        "decoded_destination_chain_id": 1301,
        "decoded_recipient": ORIGIN,
        "decoded_rc": RC,
        "decoded_gas_limit": 100000,
    }


def healthy_components():
    callback = {
        "destination_chain_id": 1301,
        "transaction_hash": DESTINATION_TX,
        "recipient": ORIGIN,
        "proxy": PROXY,
        "sender": RC,
        "status": "success",
        "request_key": REQUEST_KEY,
    }
    return [
        component("network", {
            "network": "lasna", "chain_id": 5318007, "system_contract": SYSTEM,
            "head": 100, "sequencer_ingesting": True, "diagnostic_verdict": "OK_NETWORK",
            "lanes": [{"chain_id": 1301, "name": "Unichain Sepolia", "callback_proxy": PROXY}],
            "required_lanes": [{"chain_id": 1301, "expected_callback_proxy": PROXY, "callback_proxy": PROXY}],
        }),
        component("subscriptions", {
            "rc": RC, "deployer": DEPLOYER, "deployer_check": "checked",
            "diagnostic_verdict": "OK_SUBSCRIPTIONS",
            "expected_filter": origin_policy(),
            "subscriptions": [{"origin_chain_id": 1301, "origin_contract": ORIGIN, "topics": [TOPIC0, "any", "any", "any"], "active": True}],
            "deployer_subscriptions": [],
        }),
        component("health", {
            "rc": RC, "debt": 0, "reserves": 1000, "balance": 32,
            "diagnostic_verdict": "OK_HEALTH",
            "active_subscription_count": 1, "can_pay": True, "can_react": True,
            "payment_failure_count": 0, "react_revert_count": 0,
        }),
        component("trace-origin", {
            "origin_chain_id": 1301, "transaction_hash": TX, "log_index": 0, "rc": RC,
            "reactive_transaction_hashes": [REACTIVE_TX], "callbacks": [callback],
            "source_block_hash": BLOCK_HASH, "source_block_number": 90,
            "source_timestamp": 1000, "source_finalized": True, "diagnostic_verdict": "OK_TRACE",
            "expected_filter": origin_policy(), "origin_event": origin_event(),
            "source_evidence": source_evidence(),
        }),
        component("trace-reactive", {
            "reactive_transaction_hash": REACTIVE_TX,
            "origin": {
                "chain_id": 1301, "transaction_hash": TX, "log_index": 0, "block_hash": BLOCK_HASH,
                "contract": ORIGIN, "topics": [TOPIC0],
                "source_evidence": source_evidence(),
            },
            "callbacks": [callback], "react_succeeded": True, "diagnostic_verdict": "OK_TRACE",
            "expected_filter": origin_policy(),
        }),
        component("decode-callback", decode_data() | {
            "expected_filter": origin_policy(), "origin_event": origin_event(),
        }),
        component("destination", {
            "chain_id": 1301, "transaction_hash": DESTINATION_TX, "rpc_url": "https://rpc.example",
            "receipt_status": 1, "block_number": 100, "block_hash": BLOCK_HASH,
            "block_timestamp": 1010, "canonical_block_hash": BLOCK_HASH, "latest_block_number": 101,
            "latest_block_hash": FINALIZED_HASH, "finalized_block_number": 100,
            "finalized_block_hash": BLOCK_HASH, "finalized": True, "confirmations": 2,
        }, evidence=RPC_EVIDENCE),
    ]


def report_for(
    components,
    delay=100,
    delay_seconds=None,
    recipient=ORIGIN,
    request_key=REQUEST_KEY,
    origin_chain_id=1301,
    origin_contract=ORIGIN,
    topic0=TOPIC0,
    topic1="any",
    topic2="any",
    topic3="any",
    callback_proxy=PROXY,
):
    return build_report(
        components,
        [sha256(dumps(item)) for item in components],
        max_callback_delay_blocks=delay,
        max_callback_delay_seconds=delay_seconds,
        expected_callback_recipient=recipient,
        expected_request_key=request_key,
        expected_origin_chain_id=origin_chain_id,
        expected_origin_contract=origin_contract,
        expected_topic0=topic0,
        expected_topic1=topic1,
        expected_topic2=topic2,
        expected_topic3=topic3,
        expected_callback_proxy=callback_proxy,
    )


class ReportTests(unittest.TestCase):
    def test_empty_report_is_explicitly_not_configured_and_accounting_not_applicable(self):
        report = build_report([], [])
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertIn("RC_NOT_CONFIGURED", {item["code"] for item in report["findings"]})
        checks = {item["id"]: item["status"] for item in report["research_checks"]}
        self.assertEqual(checks["bridge-accounting-conservation"], "NOT_APPLICABLE")
        self.assertEqual(checks["value-transfer-conservation"], "NOT_APPLICABLE")

    def test_healthy_relation_binds_origin_reactive_callback_and_final_receipt(self):
        report = report_for(healthy_components())
        self.assertEqual(report["verdict"], "OK", report["findings"])
        self.assertEqual(report["mode"], "synthetic")
        checks = {item["id"]: item for item in report["research_checks"]}
        self.assertEqual(checks["xchainwatcher-event-relation"]["status"], "OK")
        self.assertEqual(checks["conditional-callback-atomicity"]["status"], "OK")
        self.assertEqual(checks["conditional-callback-atomicity"]["delay_blocks"], 10)
        self.assertEqual(checks["xir-domain-delivery-identity"]["status"], "OK")
        self.assertEqual(len(report["source_hashes"]), 7)
        self.assertIn("MCP diagnostic", human_summary(report))

    def test_wrong_callback_sender_proxy_and_destination_chain_fail_identity(self):
        for field, value in (("sender", DEPLOYER), ("proxy", DEPLOYER), ("destination_chain_id", 84532)):
            components = healthy_components()
            components[4]["data"]["callbacks"][0][field] = value
            report = report_for(components)
            with self.subTest(field=field):
                self.assertEqual(report["verdict"], "FAIL")
                self.assertEqual(
                    next(item for item in report["research_checks"] if item["id"] == "xir-domain-delivery-identity")["status"],
                    "FAIL",
                )

    def test_duplicate_callbacks_and_excess_delay_are_explicit_warnings(self):
        components = healthy_components()
        duplicate = copy.deepcopy(components[4]["data"]["callbacks"][0])
        duplicate["transaction_hash"] = "0x" + "88" * 32
        components[4]["data"]["callbacks"].append(duplicate)
        report = report_for(components, delay=9)
        codes = {item["code"] for item in report["findings"]}
        self.assertEqual(report["verdict"], "WARN")
        self.assertIn("DUPLICATE_CALLBACK_DELIVERY", codes)
        self.assertIn("CALLBACK_DELAY_EXCEEDS_POLICY", codes)

    def test_missing_callback_is_unavailable_not_failed_delivery(self):
        components = healthy_components()
        components[3]["data"]["callbacks"] = []
        components[4]["data"]["callbacks"] = []
        report = report_for(components)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertIn("CALLBACK_NOT_RECORDED", {item["code"] for item in report["findings"]})

    def test_origin_reactive_mismatch_and_nonfinal_origin_fail(self):
        mismatch = healthy_components()
        mismatch[4]["data"]["origin"]["log_index"] = 1
        mismatch_report = report_for(mismatch)
        nonfinal = healthy_components()
        nonfinal[3]["data"]["source_finalized"] = False
        nonfinal_report = report_for(nonfinal)
        self.assertEqual(mismatch_report["verdict"], "FAIL")
        self.assertIn("ORIGIN_REACTIVE_IDENTITY_MISMATCH", {item["code"] for item in mismatch_report["findings"]})
        self.assertEqual(nonfinal_report["verdict"], "FAIL")
        self.assertIn("ORIGIN_NOT_FINAL", {item["code"] for item in nonfinal_report["findings"]})

    def test_component_schema_rejects_extra_keys_bad_hashes_and_duplicate_json(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "component.json"
            value = healthy_components()[0]
            value["unexpected"] = True
            path.write_bytes(dumps(value))
            with self.assertRaises(CanonicalError):
                load_component(path)
            path.write_bytes(b'{"schema_version":1,"schema_version":1}')
            with self.assertRaises(CanonicalError):
                load_component(path)
            bad = healthy_components()[0]
            bad["evidence"][0]["response_sha256"] = "not-a-hash"
            with self.assertRaises(CanonicalError):
                report_for([bad])

    def test_source_hash_binds_exact_input_bytes(self):
        value = healthy_components()[0]
        first = sha256(dumps(value))
        value["data"]["head"] = 101
        second = sha256(dumps(value))
        self.assertNotEqual(first, second)


class CliTests(unittest.TestCase):
    def setUp(self):
        # The descriptor-contained loader intentionally rejects symlinked ancestors.
        # Avoid macOS `/var` -> `/private/var` in the default temporary path.
        self.temporary = tempfile.TemporaryDirectory(dir=Path.home())
        self.root = Path(self.temporary.name)
        self.fixture = self.root / "fixture.json"
        self.fixture.write_bytes(dumps(self.fixture_value()))

    def tearDown(self):
        self.temporary.cleanup()

    def fixture_value(self):
        callback = {
            "destinationChainId": 1301, "transactionHash": DESTINATION_TX,
            "recipient": ORIGIN, "callbackProxy": PROXY, "reactiveContract": RC,
            "status": "success", "requestKey": REQUEST_KEY,
        }
        return {
            "schema_version": 1,
            "mcp": {
                "get_network_info": {
                    "verdict": "OK_NETWORK", "findings": [{"stage": "sequencer", "verdict": "SEQUENCER_MOVING"}],
                    "data": {"chainId": 5318007, "head": 100, "systemContract": SYSTEM, "chains": [
                        {"chainId": 1301, "name": "Unichain Sepolia", "callbackProxy": PROXY},
                    ]},
                },
                "list_subscriptions": {"verdict": "OK_SUBSCRIPTIONS", "data": {
                    "subscriptions": [{"chainId": 1301, "contract": ORIGIN, "topic0": TOPIC0, "topic1": "any", "topic2": "any", "topic3": "any", "active": True}],
                    "deployerSubscriptions": [],
                }},
                "get_rc_health": {"verdict": "OK_HEALTH", "data": {
                    "debt": 0, "reserves": 1000, "balance": 32, "activeSubscriptionCount": 1,
                    "paymentFailures": [], "reactReverts": [],
                }},
                "trace_origin_event": {"verdict": "OK_TRACE", "data": {
                    "originChainId": 1301, "originContract": ORIGIN, "topics": [TOPIC0],
                    "reactiveTransactions": [{"txHash": REACTIVE_TX, "callbacks": [callback]}],
                    "sourceBlockHash": BLOCK_HASH, "sourceBlockNumber": 90, "sourceTimestamp": 1000, "sourceFinalized": True,
                    "sourceEvidence": source_evidence(),
                }},
                "trace_reactive_tx": {"verdict": "OK_TRACE", "data": {
                    "reactSucceeded": True,
                    "origin": {
                        "chainId": 1301, "txHash": TX, "logIndex": 0, "blockHash": BLOCK_HASH,
                        "contract": ORIGIN, "topics": [TOPIC0],
                        "sourceEvidence": source_evidence(),
                    },
                    "callbacks": [callback],
                }},
                "decode_callback": {"verdict": "OK_DECODE", "data": {
                    "originChainId": 1301, "originContract": ORIGIN, "topics": [TOPIC0],
                    "firstAddressSlotValid": True,
                    "gasValid": True,
                    "recipientHasCode": True,
                    "callbackSenderMatchesRc": True,
                    "destinationDebt": 0,
                    "destinationDebtClear": True,
                    "destinationChainId": 1301,
                    "recipient": ORIGIN,
                    "rc": RC,
                    "gasLimit": 100000,
                }},
            },
            "rpc": [
                {"url": "https://rpc.example", "method": "eth_chainId", "params": [], "response": {"jsonrpc": "2.0", "id": 1, "result": "0x515"}},
                {"url": "https://rpc.example", "method": "eth_getTransactionReceipt", "params": [DESTINATION_TX], "response": {"jsonrpc": "2.0", "id": 1, "result": {
                    "transactionHash": DESTINATION_TX, "blockNumber": "0x64", "blockHash": BLOCK_HASH, "status": "0x1",
                }}},
                {"url": "https://rpc.example", "method": "eth_getBlockByNumber", "params": ["0x64", False], "response": {"jsonrpc": "2.0", "id": 1, "result": {"number": "0x64", "hash": BLOCK_HASH, "timestamp": "0x3f2"}}},
                {"url": "https://rpc.example", "method": "eth_getBlockByNumber", "params": ["latest", False], "response": {"jsonrpc": "2.0", "id": 1, "result": {"number": "0x65", "hash": FINALIZED_HASH}}},
                {"url": "https://rpc.example", "method": "eth_getBlockByNumber", "params": ["finalized", False], "response": {"jsonrpc": "2.0", "id": 1, "result": {"number": "0x64", "hash": BLOCK_HASH}}},
            ],
        }

    def invoke(self, arguments):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            status = main(arguments)
        return status, stdout.getvalue().encode(), stderr.getvalue().encode()

    def run_full_report(self, run_root):
        common = ["--run-root", str(run_root), "--fixture", str(self.fixture)]
        commands = [
            ["network"],
            ["subscriptions", "--rc", RC, "--deployer", DEPLOYER, "--origin-chain-id", "1301", "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["health", "--rc", RC],
            ["trace-origin", "--chain-id", "1301", "--tx", TX, "--log-index", "0", "--rc", RC,
             "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["trace-reactive", "--tx", REACTIVE_TX,
             "--origin-chain-id", "1301", "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["decode-callback", "--reactive-tx", REACTIVE_TX, "--destination-chain-id", "1301",
             "--recipient", ORIGIN, "--gas-limit", "100000", "--rc", RC,
             "--function-signature", "keepEpoch(address,address,uint64,bytes32,bytes32)",
             "--origin-chain-id", "1301", "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["destination", "--chain-id", "1301", "--rpc-url", "https://rpc.example", "--tx", DESTINATION_TX],
        ]
        inputs = []
        for command in commands:
            if "--topic0" in command:
                command.extend(["--topic1", "any", "--topic2", "any", "--topic3", "any"])
            before = set(run_root.iterdir()) if run_root.exists() else set()
            status, output, error = self.invoke(common + command)
            self.assertEqual(status, 0, (command, output, error))
            self.assertEqual(error, b"")
            after = set(run_root.iterdir())
            created = after - before
            self.assertEqual(len(created), 1)
            result_path = created.pop() / "result.json"
            self.assertEqual(result_path.read_bytes(), output)
            inputs.append(result_path)
        before_report = set(run_root.iterdir())
        status, report_bytes, error = self.invoke(common + [
            "report",
            *(arg for path in inputs for arg in ("--input", str(path))),
            "--expected-callback-recipient", ORIGIN,
            "--expected-request-key", REQUEST_KEY,
            "--expected-origin-chain-id", "1301",
            "--expected-origin-contract", ORIGIN,
            "--expected-topic0", TOPIC0,
            "--expected-topic1", "any", "--expected-topic2", "any", "--expected-topic3", "any",
            "--expected-callback-proxy", PROXY,
        ])
        self.assertEqual(status, 0, (report_bytes, error))
        report = loads(report_bytes)
        self.assertEqual(report["verdict"], "OK")
        self.assertEqual(report["mode"], "synthetic")
        created_report = set(run_root.iterdir()) - before_report
        self.assertEqual(len(created_report), 1)
        report_run = created_report.pop()
        return report_bytes, (report_run / "summary.txt").read_bytes(), report

    def test_cli_synthetic_end_to_end_report_is_deterministic_twice(self):
        first = self.run_full_report(self.root / "runs-one")
        second = self.run_full_report(self.root / "runs-two")
        self.assertEqual(first[0], second[0])
        self.assertEqual(first[1], second[1])
        self.assertEqual(sha256(first[0]), sha256(second[0]))
        for run_root in (self.root / "runs-one", self.root / "runs-two"):
            for run in run_root.iterdir():
                self.assertEqual(stat.S_IMODE(run.stat().st_mode), 0o700)
                for path in run.rglob("*"):
                    if path.is_file():
                        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)

    def test_cli_rejects_secret_url_without_canary_or_child_call(self):
        secret = "https://user:secret-canary@rpc.example/?token=secret-canary"
        status, output, error = self.invoke([
            "--run-root", str(self.root / "secret-runs"), "--fixture", str(self.fixture),
            "destination", "--chain-id", "1301", "--rpc-url", secret, "--tx", DESTINATION_TX,
        ])
        self.assertEqual(status, 2)
        self.assertNotIn(b"secret-canary", output + error)
        self.assertEqual(loads(output)["verdict"], "FAIL")

    def test_cli_report_rejects_tampered_raw_evidence(self):
        run_root = self.root / "tampered-runs"
        status, _output, error = self.invoke([
            "--run-root", str(run_root), "--fixture", str(self.fixture), "network",
        ])
        self.assertEqual(status, 0)
        self.assertEqual(error, b"")
        run = next(run_root.iterdir())
        result = loads((run / "result.json").read_bytes())
        response_path = run / result["evidence"][0]["response_file"]
        response_path.write_bytes(b'{"tampered":true}\n')
        status, output, _error = self.invoke([
            "--run-root", str(self.root / "tampered-report"),
            "report", "--input", str(run / "result.json"),
        ])
        self.assertEqual(status, 2)
        self.assertIn("evidence", loads(output)["error"]["message"])

    def test_cli_empty_report_is_unavailable(self):
        status, output, error = self.invoke(["--run-root", str(self.root / "empty-runs"), "report"])
        self.assertEqual(status, 3)
        self.assertEqual(loads(output)["verdict"], "UNAVAILABLE")
        self.assertEqual(error, b"")


if __name__ == "__main__":
    unittest.main()
