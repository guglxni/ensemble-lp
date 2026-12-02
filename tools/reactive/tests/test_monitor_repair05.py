import os
import subprocess
import sys
import unittest
from pathlib import Path

from tools.reactive.canonical import CanonicalError, dumps, loads, sha256
from tools.reactive.monitor import _normalize_callbacks, normalize_expected_filter
from tools.reactive.report import build_report
from tools.reactive.tests import test_cli_report as cli_tests
from tools.reactive.tests import test_monitor_repair03 as repair03
from tools.reactive.tests.test_cli_report import (
    ORIGIN,
    PROXY,
    RC,
    REQUEST_KEY,
    TOPIC0,
    healthy_components,
    report_for,
)


class TopicPolicyRepair05Tests(unittest.TestCase):
    fixture_value = cli_tests.CliTests.fixture_value
    run_full_report = cli_tests.CliTests.run_full_report
    runs_by_kind = repair03.AggregateTransportRepair03Tests.runs_by_kind
    rewrite_result = repair03.AggregateTransportRepair03Tests.rewrite_result
    replace_artifact = repair03.AggregateTransportRepair03Tests.replace_artifact
    aggregate = repair03.AggregateTransportRepair03Tests.aggregate
    kinds = repair03.AggregateTransportRepair03Tests.kinds
    root: Path
    fixture: Path

    def invoke(self, arguments):
        completed = subprocess.run(
            [sys.executable, "-m", "tools.reactive", *arguments],
            cwd=Path(__file__).resolve().parents[3],
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False,
        )
        return completed.returncode, completed.stdout, completed.stderr

    def setUp(self):
        cli_tests.CliTests.setUp(self)

    def tearDown(self):
        cli_tests.CliTests.tearDown(self)

    def run_fixture_report(self, fixture, name):
        self.fixture.write_bytes(dumps(fixture))
        return self.run_full_report(self.root / name)

    def policy_args(self):
        return ["--origin-contract", ORIGIN, "--topic0", TOPIC0,
                "--topic1", "any", "--topic2", "any", "--topic3", "any"]

    def command(self, kind):
        if kind == "subscriptions":
            return [kind, "--rc", RC, "--origin-chain-id", "1301", *self.policy_args()]
        if kind == "trace-origin":
            return [kind, "--chain-id", "1301", "--tx", cli_tests.TX,
                    "--log-index", "0", "--rc", RC, *self.policy_args()]
        if kind == "trace-reactive":
            return [kind, "--tx", cli_tests.REACTIVE_TX, "--origin-chain-id", "1301", *self.policy_args()]
        return [kind, "--reactive-tx", cli_tests.REACTIVE_TX, "--destination-chain-id", "1301",
                "--recipient", ORIGIN, "--gas-limit", "100000", "--rc", RC,
                "--function-signature", "keepEpoch(address,address,uint64,bytes32,bytes32)",
                "--origin-chain-id", "1301", *self.policy_args()]

    def component_result(self, fixture, kind, name, command=None):
        self.fixture.write_bytes(dumps(fixture))
        status, raw, error = self.invoke([
            "--run-root", str(self.root / name), "--fixture", str(self.fixture), *(command or self.command(kind)),
        ])
        self.assertEqual(error, b"")
        return status, loads(raw)

    def test_full_topic_policy_positive_control_and_noncanonical_wildcards(self):
        healthy = self.run_fixture_report(self.fixture_value(), "healthy-topics")
        self.assertEqual(healthy[2]["verdict"], "OK", healthy[2]["findings"])
        self.assertEqual(
            healthy[2]["policy"]["expected_topics"],
            [TOPIC0, "any", "any", "any"],
        )
        for index in (1, 2, 3):
            fixture = self.fixture_value()
            fixture["mcp"]["list_subscriptions"]["data"]["subscriptions"][0][f"topic{index}"] = "0x" + "99" * 32
            with self.subTest(topic=index):
                status, result = self.component_result(fixture, "subscriptions", f"noncanonical-topic{index}")
                self.assertEqual(status, 1, result)
                self.assertIn("EXPECTED_FILTER_NOT_ACTIVE", {item["code"] for item in result["findings"]})

    def test_aggregate_requires_indexed_topic_policy(self):
        components = healthy_components()
        report = build_report(
            components,
            [sha256(dumps(item)) for item in components],
            expected_callback_recipient=ORIGIN,
            expected_request_key=REQUEST_KEY,
            expected_origin_chain_id=1301,
            expected_origin_contract=ORIGIN,
            expected_topic0=TOPIC0,
            expected_callback_proxy=PROXY,
        )
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertIn("ORIGIN_FILTER_EXPECTATION_MISSING", {item["code"] for item in report["findings"]})

    def test_event_topic_policy_binds_every_event_backed_component(self):
        for tool in ("trace_origin_event", "trace_reactive_tx", "decode_callback"):
            fixture = self.fixture_value()
            if tool == "trace_origin_event":
                fixture["mcp"][tool]["data"]["originChainId"] = 1301
                fixture["mcp"][tool]["data"]["originContract"] = ORIGIN
                fixture["mcp"][tool]["data"]["topics"] = [TOPIC0, "0x" + "99" * 32]
            elif tool == "trace_reactive_tx":
                fixture["mcp"][tool]["data"]["origin"]["contract"] = ORIGIN
                fixture["mcp"][tool]["data"]["origin"]["topics"] = [TOPIC0, "0x" + "99" * 32]
            else:
                fixture["mcp"][tool]["data"]["originChainId"] = 1301
                fixture["mcp"][tool]["data"]["originContract"] = ORIGIN
                fixture["mcp"][tool]["data"]["topics"] = [TOPIC0, "0x" + "99" * 32]
            kind = {"trace_origin_event": "trace-origin", "trace_reactive_tx": "trace-reactive",
                    "decode_callback": "decode-callback"}[tool]
            with self.subTest(tool=tool):
                status, result = self.component_result(fixture, kind, f"extra-event-topic-{tool}")
                self.assertEqual(status, 1, result)
                self.assertIn("ORIGIN_EVENT_FILTER_MISMATCH", {item["code"] for item in result["findings"]})

    def test_direct_aggregate_enforces_event_topics_and_component_policy(self):
        for index in (3, 4, 5):
            for mutation in ("event", "policy"):
                components = healthy_components()
                data = components[index]["data"]
                if mutation == "policy":
                    data["expected_filter"]["topic2"] = cli_tests.BLOCK_HASH
                else:
                    event = data["origin"] if index == 4 else data["origin_event"]
                    event["topics"].append(cli_tests.BLOCK_HASH)
                with self.subTest(kind=components[index]["kind"], mutation=mutation):
                    self.assertEqual(report_for(components)["verdict"], "FAIL")

    def test_partial_cli_topic_policy_is_invalid_not_implicitly_wildcarded(self):
        for kind in ("subscriptions", "trace-origin", "trace-reactive", "decode-callback"):
            args = self.command(kind)
            del args[args.index("--topic2"):args.index("--topic2") + 2]
            status, output, error = self.invoke([
                "--run-root", str(self.root / f"partial-{kind}"), "--fixture", str(self.fixture), *args,
            ])
            with self.subTest(kind=kind):
                self.assertEqual(status, 2, output)
                self.assertEqual(loads(output)["error"]["code"], "INVALID_INPUT")
                self.assertEqual(error, b"")

    def test_zero_request_keys_are_rejected_by_normalizer_schema_and_expected_policy(self):
        zero = "0x" + "00" * 32
        with self.assertRaisesRegex(CanonicalError, "nonzero"):
            _normalize_callbacks([{"destinationChainId": 1301, "requestKey": zero}])
        with self.assertRaisesRegex(CanonicalError, "nonzero"):
            report_for(healthy_components(), request_key=zero)
        for index in (3, 4):
            components = healthy_components()
            components[index]["data"]["callbacks"][0]["request_key"] = zero
            with self.subTest(index=index), self.assertRaisesRegex(CanonicalError, "nonzero"):
                report_for(components)

    def test_zero_request_key_actual_trace_cli_and_report_policy(self):
        for tool, kind in (("trace_origin_event", "trace-origin"), ("trace_reactive_tx", "trace-reactive")):
            fixture = self.fixture_value()
            data = fixture["mcp"][tool]["data"]
            callbacks = data["callbacks"] if tool == "trace_reactive_tx" else data["reactiveTransactions"][0]["callbacks"]
            callbacks[0]["requestKey"] = "0x" + "00" * 32
            status, result = self.component_result(fixture, kind, f"zero-{kind}")
            self.assertEqual(status, 3, result)
            self.assertIn("MALFORMED_MCP_RESPONSE", {item["code"] for item in result["findings"]})
        status, raw, error = self.invoke([
            "--run-root", str(self.root / "zero-policy"), "report", "--expected-request-key", "0x" + "00" * 32,
        ])
        self.assertEqual(status, 2, raw)
        self.assertIn("nonzero", loads(raw)["error"]["message"])
        self.assertEqual(error, b"")

    def test_missing_source_hashes_are_unavailable_direct_and_actual_cli(self):
        for indexes in ((3,), (4,), (3, 4)):
            components = healthy_components()
            fixture = self.fixture_value()
            for index in indexes:
                if index == 3:
                    components[index]["data"]["source_block_hash"] = None
                    del fixture["mcp"]["trace_origin_event"]["data"]["sourceBlockHash"]
                else:
                    components[index]["data"]["origin"]["block_hash"] = None
                    del fixture["mcp"]["trace_reactive_tx"]["data"]["origin"]["blockHash"]
            with self.subTest(indexes=indexes):
                report = report_for(components)
                self.assertEqual(report["verdict"], "UNAVAILABLE", report["findings"])
                self.assertIn("ORIGIN_BLOCK_HASH_UNAVAILABLE", {item["code"] for item in report["findings"]})
                for index in indexes:
                    status, result = self.component_result(fixture, components[index]["kind"], f"missing-{indexes}-{index}")
                    self.assertEqual(status, 3, result)

    def test_rehashed_raw_topic_hash_and_key_tampering_cannot_accept(self):
        for kind, mutation in (("subscriptions", "topic1"), ("subscriptions", "topic2"),
                               ("subscriptions", "topic3"), ("trace-origin", "hash"),
                               ("trace-reactive", "hash"), ("trace-origin", "key"), ("trace-reactive", "key")):
            name = f"rehashed-{kind}-{mutation}"
            self.run_fixture_report(self.fixture_value(), name)
            runs = self.runs_by_kind(self.root / name)
            run = runs[kind]
            result = loads((run / "result.json").read_bytes())
            raw = loads((run / result["evidence"][0]["response_file"]).read_bytes())
            data = raw["data"]
            if mutation.startswith("topic"):
                data["subscriptions"][0][mutation] = cli_tests.BLOCK_HASH
            elif mutation == "hash":
                if kind == "trace-origin":
                    del data["sourceBlockHash"]
                else:
                    del data["origin"]["blockHash"]
            elif kind == "trace-origin":
                data["reactiveTransactions"][0]["callbacks"][0]["requestKey"] = "0x" + "00" * 32
            else:
                data["callbacks"][0]["requestKey"] = "0x" + "00" * 32
            self.replace_artifact(run, result, 0, "response", raw)
            self.rewrite_result(run, result)
            with self.subTest(kind=kind, mutation=mutation):
                status, report, error = self.aggregate(runs, f"{name}-report")
                self.assertEqual(status, 2, report)
                self.assertIn("content", report["error"]["message"])
                self.assertEqual(error, b"")


    def test_source_receipt_block_and_finality_binding_actual_cli(self):
        cases = (
            ("missing", "UNAVAILABLE", "SOURCE_EVIDENCE_UNAVAILABLE"),
            ("receipt-hash", "FAIL", "SOURCE_RECEIPT_MISMATCH"),
            ("receipt-tx", "FAIL", "SOURCE_RECEIPT_MISMATCH"),
            ("receipt-number", "FAIL", "SOURCE_BLOCK_MISMATCH"),
            ("reverted", "FAIL", "SOURCE_RECEIPT_REVERTED"),
            ("log-hash", "FAIL", "SOURCE_LOG_MISMATCH"),
            ("log-topic", "FAIL", "SOURCE_LOG_MISMATCH"),
            ("removed-log", "FAIL", "SOURCE_LOG_MISMATCH"),
            ("block-hash", "FAIL", "SOURCE_BLOCK_MISMATCH"),
            ("finality-conflict", "FAIL", "SOURCE_FINALITY_CONFLICT"),
            ("nonfinal", "FAIL", "SOURCE_NOT_FINAL"),
            ("head-conflict", "UNAVAILABLE", "SOURCE_HEAD_INCONSISTENT"),
        )
        for kind, tool in (("trace-origin", "trace_origin_event"), ("trace-reactive", "trace_reactive_tx")):
            for case, verdict, code in cases:
                fixture = self.fixture_value()
                data = fixture["mcp"][tool]["data"]
                container = data if kind == "trace-origin" else data["origin"]
                evidence = container["sourceEvidence"]
                if case == "missing":
                    del container["sourceEvidence"]
                elif case == "receipt-hash":
                    evidence["receipt"]["block_hash"] = cli_tests.FINALIZED_HASH
                elif case == "receipt-tx":
                    evidence["receipt"]["transaction_hash"] = cli_tests.REACTIVE_TX
                elif case == "receipt-number":
                    evidence["receipt"]["block_number"] = 89
                elif case == "reverted":
                    evidence["receipt"]["status"] = 0
                elif case == "log-hash":
                    evidence["receipt"]["logs"][0]["block_hash"] = cli_tests.FINALIZED_HASH
                elif case == "log-topic":
                    evidence["receipt"]["logs"][0]["topics"] = [cli_tests.FINALIZED_HASH]
                elif case == "removed-log":
                    evidence["receipt"]["logs"][0]["removed"] = True
                elif case == "block-hash":
                    evidence["block"]["hash"] = cli_tests.FINALIZED_HASH
                elif case == "finality-conflict":
                    evidence["finalized"]["hash"] = cli_tests.FINALIZED_HASH
                elif case == "nonfinal":
                    evidence["finalized"]["number"] = 89
                else:
                    evidence["finalized"]["number"] = 92
                with self.subTest(kind=kind, case=case):
                    status, result = self.component_result(fixture, kind, f"source-{kind}-{case}")
                    self.assertEqual(status, 3 if verdict == "UNAVAILABLE" else 1, result)
                    self.assertEqual(result["verdict"], verdict)
                    self.assertIn(code, {item["code"] for item in result["findings"]})

    def test_exact_indexed_topics_positive_and_each_index_mismatch(self):
        topics = [TOPIC0, "0x" + "81" * 32, "0x" + "82" * 32, "0x" + "83" * 32]
        for kind, tool in (("subscriptions", "list_subscriptions"), ("trace-origin", "trace_origin_event"),
                           ("trace-reactive", "trace_reactive_tx"), ("decode-callback", "decode_callback")):
            for index in (None, 1, 2, 3):
                fixture = self.fixture_value()
                data = fixture["mcp"][tool]["data"]
                event = data["origin"] if kind == "trace-reactive" else data
                if kind == "subscriptions":
                    data["subscriptions"][0].update({f"topic{i}": value for i, value in enumerate(topics)})
                else:
                    event["topics"] = topics.copy()
                    if "sourceEvidence" in event:
                        event["sourceEvidence"]["receipt"]["logs"][0]["topics"] = topics.copy()
                args = self.command(kind)
                for i in (1, 2, 3):
                    args[args.index(f"--topic{i}") + 1] = topics[i]
                if index is not None:
                    if kind == "subscriptions":
                        data["subscriptions"][0][f"topic{index}"] = cli_tests.BLOCK_HASH
                    else:
                        event["topics"][index] = cli_tests.BLOCK_HASH
                        if "sourceEvidence" in event:
                            event["sourceEvidence"]["receipt"]["logs"][0]["topics"][index] = cli_tests.BLOCK_HASH
                with self.subTest(kind=kind, index=index):
                    status, result = self.component_result(fixture, kind, f"exact-{kind}-{index}", args)
                    self.assertEqual(status, 0 if index is None else 1, result)
                    self.assertEqual(result["verdict"], "OK" if index is None else "FAIL")

    def test_missing_hashes_actual_seven_component_aggregate(self):
        for indexes in ((3,), (4,), (3, 4)):
            name = "aggregate-missing-" + "-".join(map(str, indexes))
            self.run_fixture_report(self.fixture_value(), name)
            runs = self.runs_by_kind(self.root / name)
            fixture = self.fixture_value()
            for index in indexes:
                kind = "trace-origin" if index == 3 else "trace-reactive"
                if index == 3:
                    del fixture["mcp"]["trace_origin_event"]["data"]["sourceBlockHash"]
                else:
                    del fixture["mcp"]["trace_reactive_tx"]["data"]["origin"]["blockHash"]
                subroot = f"{name}-{kind}"
                status, result = self.component_result(fixture, kind, subroot)
                self.assertEqual(status, 3, result)
                runs[kind] = next((self.root / subroot).iterdir())
            status, report, error = self.aggregate(runs, f"{name}-report")
            self.assertEqual(status, 3, report)
            self.assertEqual(report["verdict"], "UNAVAILABLE")
            self.assertIn("ORIGIN_BLOCK_HASH_UNAVAILABLE", {item["code"] for item in report["findings"]})
            self.assertEqual(error, b"")

    def test_rehashed_zero_normalized_request_key_fails_schema(self):
        self.run_fixture_report(self.fixture_value(), "zero-schema")
        runs = self.runs_by_kind(self.root / "zero-schema")
        for kind in ("trace-origin", "trace-reactive"):
            run = runs[kind]
            result = loads((run / "result.json").read_bytes())
            result["data"]["callbacks"][0]["request_key"] = "0x" + "00" * 32
            self.rewrite_result(run, result)
        status, report, error = self.aggregate(runs, "zero-schema-report")
        self.assertEqual(status, 2, report)
        self.assertIn("nonzero", report["error"]["message"])
        self.assertEqual(error, b"")

    def test_source_direct_aggregate_and_schema_cannot_bypass_relations(self):
        for index in (3, 4):
            for case in ("missing", "reorg", "nonfinal", "missing-field"):
                components = healthy_components()
                container = components[index]["data"] if index == 3 else components[index]["data"]["origin"]
                source = container["source_evidence"]
                if case == "missing":
                    container["source_evidence"] = None
                elif case == "reorg":
                    source["block"]["hash"] = cli_tests.FINALIZED_HASH
                elif case == "nonfinal":
                    source["finalized"]["number"] = 89
                else:
                    del source["receipt"]["block_hash"]
                with self.subTest(index=index, case=case):
                    if case == "missing-field":
                        with self.assertRaises(CanonicalError):
                            report_for(components)
                    else:
                        report = report_for(components)
                        self.assertEqual(report["verdict"], "UNAVAILABLE" if case == "missing" else "FAIL")
                        check = next(c for c in report["research_checks"] if c["id"] == "xchainwatcher-event-relation")
                        self.assertEqual(check["status"], report["verdict"])

    def test_complete_policy_schema_and_missing_each_aggregate_topic(self):
        for index in range(4):
            policy = cli_tests.origin_policy()
            del policy[f"topic{index}"]
            with self.subTest(index=index), self.assertRaises(CanonicalError):
                normalize_expected_filter(policy)
            report = report_for(healthy_components(), **{f"topic{index}": None})
            self.assertEqual(report["verdict"], "UNAVAILABLE")

    def test_fully_rehashed_noncanonical_subscription_cannot_replace_external_policy(self):
        for index in (1, 2, 3):
            name = f"forged-topic{index}"
            self.run_fixture_report(self.fixture_value(), name)
            runs = self.runs_by_kind(self.root / name)
            run = runs["subscriptions"]
            result = loads((run / "result.json").read_bytes())
            raw = loads((run / result["evidence"][0]["response_file"]).read_bytes())
            raw["data"]["subscriptions"][0][f"topic{index}"] = cli_tests.BLOCK_HASH
            result["data"]["subscriptions"][0]["topics"][index] = cli_tests.BLOCK_HASH
            result["data"]["expected_filter"][f"topic{index}"] = cli_tests.BLOCK_HASH
            self.replace_artifact(run, result, 0, "response", raw)
            self.rewrite_result(run, result)
            status, report, error = self.aggregate(runs, f"{name}-report")
            self.assertEqual(status, 2, report)
            self.assertIn("content", report["error"]["message"])
            self.assertEqual(error, b"")

    def test_source_hash_mismatch_unknown_finality_and_timestamp_are_not_acceptance(self):
        for case in ("hash", "finality", "timestamp", "number"):
            components = healthy_components()
            if case == "hash":
                components[4]["data"]["origin"]["block_hash"] = cli_tests.FINALIZED_HASH
            elif case == "finality":
                components[3]["data"]["source_finalized"] = None
            elif case == "timestamp":
                components[3]["data"]["source_timestamp"] = 1001
            else:
                components[3]["data"]["source_block_number"] = None
            report = report_for(components)
            self.assertEqual(report["verdict"], "UNAVAILABLE" if case in {"finality", "number"} else "FAIL")


if __name__ == "__main__":
    unittest.main()
