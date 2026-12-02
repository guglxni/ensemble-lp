import copy
import unittest

from tools.reactive.canonical import CanonicalError, dumps, loads, sha256
from tools.reactive.report import build_report
from tools.reactive.tests.test_cli_report import (
    BLOCK_HASH,
    DEPLOYER,
    DESTINATION_TX,
    ORIGIN,
    RC,
    REACTIVE_TX,
    REQUEST_KEY,
    TX,
    CliTests,
    healthy_components,
    report_for,
)


class AggregateRepairTests(unittest.TestCase):
    def test_empty_evidence_is_rejected_for_every_component_kind(self):
        for index in range(len(healthy_components())):
            components = healthy_components()
            components[index]["evidence"] = []
            with self.subTest(kind=components[index]["kind"]), self.assertRaisesRegex(CanonicalError, "evidence"):
                report_for(components)

    def test_component_verdict_must_equal_worst_nested_finding(self):
        components = healthy_components()
        components[0]["findings"] = [{"code": "INJECTED_FAIL", "verdict": "FAIL", "message": "negative control"}]
        components[0]["verdict"] = "OK"
        with self.assertRaisesRegex(CanonicalError, "verdict"):
            report_for(components)

    def test_health_rc_mismatch_fails_cross_component_identity(self):
        components = healthy_components()
        components[2]["data"]["rc"] = DEPLOYER
        report = report_for(components)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("RC_IDENTITY_MISMATCH", {item["code"] for item in report["findings"]})

    def test_origin_and_callback_rc_mismatch_fails_cross_component_identity(self):
        components = healthy_components()
        components[3]["data"]["rc"] = DEPLOYER
        components[3]["data"]["callbacks"][0]["sender"] = DEPLOYER
        components[4]["data"]["callbacks"][0]["sender"] = DEPLOYER
        report = report_for(components)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("RC_IDENTITY_MISMATCH", {item["code"] for item in report["findings"]})

    def test_unavailable_expected_rc_does_not_disable_sender_authentication(self):
        components = healthy_components()
        components[3]["data"]["rc"] = None
        components = [item for item in components if item["kind"] not in {"subscriptions", "health"}]
        report = report_for(components)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertIn("RC_IDENTITY_UNAVAILABLE", {item["code"] for item in report["findings"]})
        check = next(item for item in report["research_checks"] if item["id"] == "xir-domain-delivery-identity")
        self.assertNotEqual(check["status"], "OK")

    def test_missing_callback_recipient_and_request_key_are_unavailable(self):
        components = healthy_components()
        for index in (3, 4):
            components[index]["data"]["callbacks"][0]["recipient"] = None
            components[index]["data"]["callbacks"][0]["request_key"] = None
        report = report_for(components)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("CALLBACK_RECIPIENT_UNKNOWN", codes)
        self.assertIn("CALLBACK_REQUEST_KEY_UNKNOWN", codes)
        check = next(item for item in report["research_checks"] if item["id"] == "xir-domain-delivery-identity")
        self.assertEqual(check["status"], "UNAVAILABLE")

    def test_callback_recipient_and_request_key_mismatch_fail(self):
        for field, value in (("recipient", DEPLOYER), ("request_key", BLOCK_HASH)):
            components = healthy_components()
            components[4]["data"]["callbacks"][0][field] = value
            report = report_for(components)
            with self.subTest(field=field):
                self.assertEqual(report["verdict"], "FAIL")
                expected_code = "CALLBACK_RECIPIENT_MISMATCH" if field == "recipient" else "CALLBACK_REQUEST_KEY_MISMATCH"
                self.assertIn(expected_code, {item["code"] for item in report["findings"]})

    def test_missing_reviewed_callback_expectations_are_unavailable(self):
        report = report_for(healthy_components(), recipient=None, request_key=None)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("CALLBACK_RECIPIENT_EXPECTATION_MISSING", codes)
        self.assertIn("CALLBACK_REQUEST_KEY_EXPECTATION_MISSING", codes)

    def test_decode_component_is_required_for_aggregate_ok(self):
        components = [item for item in healthy_components() if item["kind"] != "decode-callback"]
        report = report_for(components)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertIn("COMPONENT_MISSING", {item["code"] for item in report["findings"]})

    def test_decode_identity_is_bound_to_reactive_destination_and_rc(self):
        mutations = (
            ("reactive_transaction_hash", TX, "DECODE_REACTIVE_TX_MISMATCH"),
            ("destination_chain_id", 11155111, "DECODE_DESTINATION_MISMATCH"),
            ("recipient", DEPLOYER, "DECODE_RECIPIENT_MISMATCH"),
            ("rc", DEPLOYER, "RC_IDENTITY_MISMATCH"),
        )
        for field, value, code in mutations:
            components = healthy_components()
            next(item for item in components if item["kind"] == "decode-callback")["data"][field] = value
            report = report_for(components)
            with self.subTest(field=field):
                self.assertEqual(report["verdict"], "FAIL")
                self.assertIn(code, {item["code"] for item in report["findings"]})

    def test_decode_function_signature_is_mandatory_and_exact(self):
        for value in (None, "wrong()"):
            components = healthy_components()
            next(item for item in components if item["kind"] == "decode-callback")["data"]["function_signature"] = value
            with self.subTest(value=value), self.assertRaisesRegex(CanonicalError, "function signature"):
                report_for(components)

    def test_cross_chain_block_numbers_are_never_subtracted(self):
        components = healthy_components()
        components[3]["data"]["origin_chain_id"] = 11155111
        components[3]["data"]["source_block_number"] = 1000000
        for source in (components[3]["data"]["source_evidence"], components[4]["data"]["origin"]["source_evidence"]):
            source["receipt"]["block_number"] = 1000000
            source["receipt"]["logs"][0]["block_number"] = 1000000
            for key in ("block", "latest", "finalized"):
                source[key]["number"] = 1000001 if key == "latest" else 1000000
        components[4]["data"]["origin"]["chain_id"] = 11155111
        components[1]["data"]["expected_filter"]["origin_chain_id"] = 11155111
        components[1]["data"]["subscriptions"][0]["origin_chain_id"] = 11155111
        for index in (3, 4, 5):
            components[index]["data"]["expected_filter"]["origin_chain_id"] = 11155111
        for index in (3, 5):
            components[index]["data"]["origin_event"]["chain_id"] = 11155111
        report = report_for(components, origin_chain_id=11155111)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("CALLBACK_DELAY_POLICY_MISSING", codes)
        self.assertNotIn("DESTINATION_PREDATES_ORIGIN", codes)
        check = next(item for item in report["research_checks"] if item["id"] == "conditional-callback-atomicity")
        self.assertIsNone(check["delay_blocks"])
        self.assertEqual(check["status"], "UNAVAILABLE")


class RepairCliTests(unittest.TestCase):
    fixture_value = CliTests.fixture_value
    invoke = CliTests.invoke
    run_full_report = CliTests.run_full_report

    def setUp(self):
        CliTests.setUp(self)

    def tearDown(self):
        CliTests.tearDown(self)

    def decode_command(self):
        return [
            "decode-callback", "--reactive-tx", REACTIVE_TX,
            "--destination-chain-id", "1301", "--recipient", ORIGIN,
            "--gas-limit", "100000", "--rc", RC,
            "--function-signature", "keepEpoch(address,address,uint64,bytes32,bytes32)",
        ]

    def commands(self):
        return [
            ["network"],
            ["subscriptions", "--rc", RC, "--deployer", DEPLOYER,
             "--origin-chain-id", "1301", "--origin-contract", ORIGIN,
             "--topic0", "0x" + "66" * 32,
             "--topic1", "any", "--topic2", "any", "--topic3", "any"],
            ["health", "--rc", RC],
            ["trace-origin", "--chain-id", "1301", "--tx", TX, "--log-index", "0", "--rc", RC],
            ["trace-reactive", "--tx", REACTIVE_TX],
            self.decode_command(),
            ["destination", "--chain-id", "1301", "--rpc-url", "https://rpc.example", "--tx", DESTINATION_TX],
        ]

    def run_command(self, command, fixture=None, name="runs"):
        fixture_path = self.fixture if fixture is None else self.root / f"{name}-fixture.json"
        if fixture is not None:
            fixture_path.write_bytes(dumps(fixture))
        status, output, error = self.invoke([
            "--run-root", str(self.root / name), "--fixture", str(fixture_path), *command,
        ])
        return status, loads(output), error

    def test_every_mcp_backed_command_rejects_failure_and_unknown_verdicts(self):
        cases = [
            ("get_network_info", ["network"]),
            ("list_subscriptions", self.commands()[1]),
            ("get_rc_health", ["health", "--rc", RC]),
            ("trace_origin_event", self.commands()[3]),
            ("trace_reactive_tx", ["trace-reactive", "--tx", REACTIVE_TX]),
            ("decode_callback", self.decode_command()),
        ]
        for tool, command in cases:
            for diagnostic, expected_status in (("FAIL_SYNTHETIC", 1), ("UNKNOWN_SYNTHETIC", 3)):
                fixture = self.fixture_value()
                fixture["mcp"][tool]["verdict"] = diagnostic
                status, result, _error = self.run_command(
                    command, fixture, f"{tool}-{diagnostic}",
                )
                with self.subTest(tool=tool, diagnostic=diagnostic):
                    self.assertEqual(status, expected_status, result)
                    self.assertNotEqual(result["verdict"], "OK")

    def test_trace_origin_failed_pending_and_unknown_callbacks_are_not_ok(self):
        for callback_status, expected_status, expected_code in (
            ("failed", 1, "CALLBACK_FAILED"),
            ("pending", 0, "CALLBACK_DELIVERY_UNKNOWN"),
            ("unknown", 0, "CALLBACK_DELIVERY_UNKNOWN"),
        ):
            fixture = self.fixture_value()
            fixture["mcp"]["trace_origin_event"]["data"]["reactiveTransactions"][0]["callbacks"][0]["status"] = callback_status
            status, result, _error = self.run_command(self.commands()[3], fixture, f"origin-{callback_status}")
            with self.subTest(status=callback_status):
                self.assertEqual(status, expected_status, result)
                self.assertIn(expected_code, {item["code"] for item in result["findings"]})

    def test_zero_topic0_is_a_zero_topic_wildcard_failure(self):
        fixture = self.fixture_value()
        fixture["mcp"]["list_subscriptions"]["data"]["subscriptions"][0]["topic0"] = "0x" + "00" * 32
        status, result, _error = self.run_command(["subscriptions", "--rc", RC], fixture, "zero-topic0")
        self.assertEqual(status, 1)
        self.assertIn("ZERO_TOPIC_WILDCARD", {item["code"] for item in result["findings"]})

    def test_decode_callback_validates_all_required_checks(self):
        mutations = (
            ("firstAddressSlotValid", False, "FIRST_ADDRESS_SLOT_INVALID"),
            ("gasValid", False, "CALLBACK_GAS_INVALID"),
            ("recipientHasCode", False, "RECIPIENT_CODE_MISSING"),
            ("callbackSenderMatchesRc", False, "CALLBACK_SENDER_RC_MISMATCH"),
            ("destinationDebtClear", False, "DESTINATION_DEBT"),
        )
        for field, value, code in mutations:
            fixture = self.fixture_value()
            fixture["mcp"]["decode_callback"]["data"][field] = value
            status, result, _error = self.run_command(self.decode_command(), fixture, f"decode-{field}")
            with self.subTest(field=field):
                self.assertEqual(status, 1, result)
                self.assertIn(code, {item["code"] for item in result["findings"]})

    def test_decode_callback_missing_checks_are_unavailable(self):
        cases = (
            ("gasValid", "CALLBACK_GAS_UNKNOWN"),
            ("destinationDebt", "DESTINATION_DEBT_UNKNOWN"),
            ("destinationDebtClear", "DESTINATION_DEBT_CLEAR_UNKNOWN"),
        )
        for field, code in cases:
            for source in ("reactive", "payload"):
                fixture = self.fixture_value()
                del fixture["mcp"]["decode_callback"]["data"][field]
                command = self.decode_command()
                if source == "payload":
                    command = ["--payload" if value == "--reactive-tx" else "0x1234" if value == REACTIVE_TX else value for value in command]
                status, result, _error = self.run_command(command, fixture, f"decode-missing-{field}-{source}")
                with self.subTest(field=field, source=source):
                    self.assertEqual(status, 3, result)
                    self.assertIn(code, {item["code"] for item in result["findings"]})

    def test_decode_callback_signature_is_required_and_exact(self):
        for source in ("reactive", "payload"):
            command = self.decode_command()
            if source == "payload":
                command = ["--payload" if value == "--reactive-tx" else "0x1234" if value == REACTIVE_TX else value for value in command]
            missing = command[:-2]
            with self.subTest(source=source, case="missing"), self.assertRaises(SystemExit) as raised:
                self.run_command(missing, name=f"decode-missing-signature-{source}")
            self.assertEqual(raised.exception.code, 2)
            wrong = [*command[:-1], "wrong()"]
            status, result, _error = self.run_command(wrong, name=f"decode-wrong-signature-{source}")
            with self.subTest(source=source, case="wrong"):
                self.assertEqual(status, 2)
                self.assertIn("function signature", result["error"]["message"])

    def test_missing_debt_fields_make_authenticated_aggregate_unavailable(self):
        for field in ("destinationDebt", "destinationDebtClear"):
            fixture = self.fixture_value()
            del fixture["mcp"]["decode_callback"]["data"][field]
            inputs = []
            for index, command in enumerate(self.commands()):
                status, result, error = self.run_command(command, fixture, f"debt-{field}-{index}")
                self.assertEqual(error, b"")
                run = next((self.root / f"debt-{field}-{index}").iterdir())
                inputs.append(run / "result.json")
                if command[0] == "decode-callback":
                    self.assertEqual(status, 3, result)
                    self.assertEqual(result["verdict"], "UNAVAILABLE")
            status, output, error = self.invoke([
                "--run-root", str(self.root / f"debt-{field}-report"),
                "report", *(arg for path in inputs for arg in ("--input", str(path))),
                "--expected-callback-recipient", ORIGIN, "--expected-request-key", REQUEST_KEY,
            ])
            with self.subTest(field=field):
                self.assertEqual(status, 3, (output, error))
                report = loads(output)
                self.assertEqual(report["verdict"], "UNAVAILABLE")
                decode = next(item for item in report["components"] if item["kind"] == "decode-callback")
                self.assertEqual(decode["verdict"], "UNAVAILABLE")

    def test_unavailable_partial_traces_return_canonical_aggregate(self):
        fixture = self.fixture_value()
        del fixture["mcp"]["trace_origin_event"]
        del fixture["mcp"]["trace_reactive_tx"]
        inputs = []
        for index, command in enumerate(self.commands()):
            status, result, error = self.run_command(command, fixture, f"unavailable-{index}")
            self.assertEqual(error, b"")
            run_root = self.root / f"unavailable-{index}"
            run = next(run_root.iterdir())
            inputs.append(run / "result.json")
            if command[0] in {"trace-origin", "trace-reactive"}:
                self.assertEqual(status, 3)
                self.assertEqual(result["verdict"], "UNAVAILABLE")
        status, output, error = self.invoke([
            "--run-root", str(self.root / "unavailable-report"), "--fixture", str(self.root / "unavailable-0-fixture.json"),
            "report", *(arg for path in inputs for arg in ("--input", str(path))),
            "--expected-callback-recipient", ORIGIN, "--expected-request-key", REQUEST_KEY,
        ])
        self.assertEqual(status, 3, (output, error))
        report = loads(output)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertEqual(len(report["components"]), 7)
        destination = next(item for item in report["components"] if item["kind"] == "destination")
        self.assertEqual(destination["verdict"], "OK")

    def test_evidence_free_live_components_are_rejected(self):
        self.run_full_report(self.root / "evidence-free-source")
        inputs = []
        for run in (self.root / "evidence-free-source").iterdir():
            path = run / "result.json"
            value = loads(path.read_bytes())
            if value["kind"] == "reactive-monitor-report":
                continue
            value["evidence"] = []
            value["mode"] = "live"
            path.write_bytes(dumps(value))
            inputs.append(path)
        status, output, _error = self.invoke([
            "--run-root", str(self.root / "evidence-free-report"), "report",
            *(arg for path in inputs for arg in ("--input", str(path))),
            "--expected-callback-recipient", ORIGIN, "--expected-request-key", REQUEST_KEY,
        ])
        self.assertEqual(status, 2)
        self.assertIn("evidence", loads(output)["error"]["message"])

    def test_inconsistent_component_verdict_is_rejected_through_cli(self):
        self.run_full_report(self.root / "inconsistent-source")
        inputs = []
        for run in (self.root / "inconsistent-source").iterdir():
            path = run / "result.json"
            value = loads(path.read_bytes())
            if value["kind"] == "reactive-monitor-report":
                continue
            if value["kind"] == "network":
                value["findings"] = [{"code": "INJECTED_FAIL", "verdict": "FAIL", "message": "negative control"}]
                value["verdict"] = "OK"
                path.write_bytes(dumps(value))
            inputs.append(path)
        status, output, _error = self.invoke([
            "--run-root", str(self.root / "inconsistent-report"), "report",
            *(arg for path in inputs for arg in ("--input", str(path))),
            "--expected-callback-recipient", ORIGIN, "--expected-request-key", REQUEST_KEY,
        ])
        self.assertEqual(status, 2)
        self.assertIn("verdict", loads(output)["error"]["message"])

    def test_adjacent_manifest_is_required(self):
        status, _result, _error = self.run_command(["network"], name="manifest-source")
        self.assertEqual(status, 0)
        run = next((self.root / "manifest-source").iterdir())
        (run / "manifest.json").unlink()
        status, output, _error = self.invoke([
            "--run-root", str(self.root / "manifest-report"), "report", "--input", str(run / "result.json"),
        ])
        self.assertEqual(status, 2)
        self.assertIn("manifest", loads(output)["error"]["message"])

    def test_raw_response_content_is_replayed_not_merely_hash_checked(self):
        status, result, _error = self.run_command(["network"], name="replay-source")
        self.assertEqual(status, 0)
        run = next((self.root / "replay-source").iterdir())
        result_path = run / "result.json"
        response_path = run / result["evidence"][0]["response_file"]
        response = loads(response_path.read_bytes())
        response["data"]["head"] = 101
        response_bytes = dumps(response)
        response_path.write_bytes(response_bytes)
        result["evidence"][0]["response_sha256"] = sha256(response_bytes)
        result_bytes = dumps(result)
        result_path.write_bytes(result_bytes)
        manifest_path = run / "manifest.json"
        manifest = loads(manifest_path.read_bytes())
        manifest["result_sha256"] = sha256(result_bytes)
        manifest_path.write_bytes(dumps(manifest))
        status, output, _error = self.invoke([
            "--run-root", str(self.root / "replay-report"), "report", "--input", str(result_path),
        ])
        self.assertEqual(status, 2)
        self.assertIn("content", loads(output)["error"]["message"])


if __name__ == "__main__":
    unittest.main()
