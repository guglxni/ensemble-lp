import contextlib
import copy
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error

from tools.reactive.canonical import CanonicalError, dumps, loads, sha256
from tools.reactive.evidence import EvidenceStore
from tools.reactive.monitor import Monitor
from tools.reactive.report import human_summary
from tools.reactive.tests.test_cli_report import (
    DEPLOYER,
    DESTINATION_TX,
    ORIGIN,
    PROXY,
    RC,
    REACTIVE_TX,
    REQUEST_KEY,
    TOPIC0,
    TX,
    CliTests,
)
from tools.reactive.tests.test_monitor import FakeRPC, MonitorTests
from tools.reactive.transport import JsonRPCClient, MCPClient, TransportError, validate_rpc_attempt


class CanonicalBoundaryRepair03Tests(unittest.TestCase):
    def test_oversized_integer_and_deep_nesting_are_canonical_errors(self):
        inputs = (
            b'{"n":' + b"1" * 5000 + b"}\n",
            b"[" * 2000 + b"0" + b"]" * 2000,
        )
        for raw in inputs:
            with self.subTest(size=len(raw)), self.assertRaises(CanonicalError):
                loads(raw)

    def test_actual_cli_returns_two_without_traceback_for_bounded_bad_json(self):
        with tempfile.TemporaryDirectory(dir=Path.home()) as temporary:
            root = Path(temporary)
            for name, raw in (
                ("integer", b'{"n":' + b"1" * 5000 + b"}\n"),
                ("nesting", b"[" * 2000 + b"0" + b"]" * 2000),
            ):
                source = root / name
                source.mkdir()
                (source / "result.json").write_bytes(raw)
                environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
                completed = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "tools.reactive",
                        "--run-root",
                        str(root / f"{name}-output"),
                        "report",
                        "--input",
                        str(source / "result.json"),
                    ],
                    cwd=Path(__file__).resolve().parents[3],
                    env=environment,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=10,
                    check=False,
                )
                with self.subTest(case=name):
                    self.assertEqual(completed.returncode, 2, completed.stderr)
                    self.assertNotIn(b"Traceback", completed.stderr + completed.stdout)
                    self.assertEqual(json.loads(completed.stdout)["error"]["code"], "INVALID_INPUT")
                    expected_message = "JSON integer exceeds digit bound" if name == "integer" else "malformed or excessively nested JSON"
                    self.assertEqual(json.loads(completed.stdout)["error"]["message"], expected_message)
                    self.assertEqual(completed.stderr, b"")


class AtomicBundleRepair03Tests(unittest.TestCase):
    def test_every_result_bundle_replace_failure_preserves_prior_complete_bundle(self):
        for failed_name in ("result.json", "summary.txt", "manifest.json"):
            with self.subTest(failed_name=failed_name), tempfile.TemporaryDirectory() as temporary:
                store = EvidenceStore(Path(temporary) / "runs")
                store.write_result({"version": "old"}, "old summary\n")
                paths = {name: store.run_dir / name for name in ("result.json", "summary.txt", "manifest.json")}
                before = {name: path.read_bytes() for name, path in paths.items()}
                real_replace = os.replace

                def fail_once_at_target(source, target):
                    if Path(target).name == failed_name:
                        raise OSError("injected replacement failure")
                    return real_replace(source, target)

                with mock.patch("tools.reactive.evidence.os.replace", side_effect=fail_once_at_target):
                    with self.assertRaises(CanonicalError):
                        store.write_result({"version": "new"}, "new summary\n")
                self.assertEqual({name: path.read_bytes() for name, path in paths.items()}, before)
                self.assertFalse([path for path in store.run_dir.iterdir() if ".tmp-" in path.name])


class FinalityRepair03Tests(unittest.TestCase):
    def test_finalized_ahead_of_latest_is_unavailable_and_never_finalized_ok(self):
        responses = MonitorTests().rpc_responses(finalized_number=102)
        result = Monitor(FakeRPC({}), FakeRPC(responses), mode="synthetic").destination(
            1301, "https://rpc.example", "0x" + "11" * 32
        )
        self.assertEqual(result["verdict"], "UNAVAILABLE")
        self.assertIsNot(result["data"]["finalized"], True)
        self.assertIn("DESTINATION_HEAD_INCONSISTENT", {item["code"] for item in result["findings"]})

    def test_latest_and_finalized_hash_conflict_at_same_height_is_unavailable(self):
        responses = MonitorTests().rpc_responses(finalized_number=101)
        responses[("eth_getBlockByNumber", "finalized")] = {
            "number": "0x65", "hash": "0x" + "44" * 32,
        }
        result = Monitor(FakeRPC({}), FakeRPC(responses), mode="synthetic").destination(
            1301, "https://rpc.example", "0x" + "11" * 32
        )
        self.assertEqual(result["verdict"], "UNAVAILABLE")
        self.assertIsNot(result["data"]["finalized"], True)
        self.assertIn("DESTINATION_HEAD_INCONSISTENT", {item["code"] for item in result["findings"]})


class CrossChainRepair03Tests(unittest.TestCase):
    fixture_value = CliTests.fixture_value
    invoke = CliTests.invoke
    ethereum_proxy = "0xaa14d9cd0f788ca23d11805986c1d8bd035d23b4"

    def setUp(self):
        CliTests.setUp(self)

    def tearDown(self):
        CliTests.tearDown(self)

    def cross_chain_fixture(self):
        fixture = self.fixture_value()
        origin_chain = 5318007
        destination_chain = 11155111
        fixture["mcp"]["get_network_info"]["data"]["chains"][0].update({
            "chainId": destination_chain, "callbackProxy": self.ethereum_proxy,
        })
        fixture["mcp"]["list_subscriptions"]["data"]["subscriptions"][0]["chainId"] = origin_chain
        origin = fixture["mcp"]["trace_origin_event"]["data"]
        origin["originChainId"] = origin_chain
        fixture["mcp"]["decode_callback"]["data"]["originChainId"] = origin_chain
        origin["sourceTimestamp"] = 1000
        origin["reactiveTransactions"][0]["callbacks"][0].update({
            "destinationChainId": destination_chain, "callbackProxy": self.ethereum_proxy,
        })
        reactive = fixture["mcp"]["trace_reactive_tx"]["data"]
        reactive["origin"]["chainId"] = origin_chain
        reactive["callbacks"][0].update({
            "destinationChainId": destination_chain, "callbackProxy": self.ethereum_proxy,
        })
        fixture["mcp"]["decode_callback"]["data"]["destinationChainId"] = destination_chain
        for record in fixture["rpc"]:
            if record["method"] == "eth_chainId":
                record["response"]["result"] = hex(destination_chain)
            if record["method"] == "eth_getBlockByNumber" and record["params"] == ["0x64", False]:
                record["response"]["result"]["timestamp"] = "0x3f2"
        return fixture

    def run_cross_chain_report(self, run_root):
        fixture_path = self.root / f"{run_root.name}-fixture.json"
        fixture_path.write_bytes(dumps(self.cross_chain_fixture()))
        common = ["--run-root", str(run_root), "--fixture", str(fixture_path)]
        commands = [
            ["network", "--require-lane", f"11155111:{self.ethereum_proxy}"],
            ["subscriptions", "--rc", RC, "--deployer", DEPLOYER,
             "--origin-chain-id", "5318007", "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["health", "--rc", RC],
            ["trace-origin", "--chain-id", "5318007", "--tx", TX, "--log-index", "0", "--rc", RC,
             "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["trace-reactive", "--tx", REACTIVE_TX,
             "--origin-chain-id", "5318007", "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["decode-callback", "--reactive-tx", REACTIVE_TX,
             "--destination-chain-id", "11155111", "--recipient", ORIGIN,
             "--gas-limit", "100000", "--rc", RC,
             "--function-signature", "keepEpoch(address,address,uint64,bytes32,bytes32)",
             "--origin-chain-id", "5318007", "--origin-contract", ORIGIN, "--topic0", TOPIC0],
            ["destination", "--chain-id", "11155111", "--rpc-url", "https://rpc.example", "--tx", DESTINATION_TX],
        ]
        inputs = []
        for command in commands:
            if "--topic0" in command:
                command.extend(["--topic1", "any", "--topic2", "any", "--topic3", "any"])
            before = set(run_root.iterdir()) if run_root.exists() else set()
            status, output, error = self.invoke(common + command)
            self.assertEqual(status, 0, (command, output, error))
            created = set(run_root.iterdir()) - before
            self.assertEqual(len(created), 1)
            inputs.append(created.pop() / "result.json")
        before_report = set(run_root.iterdir())
        status, report_bytes, error = self.invoke(common + [
            "report", *(arg for path in inputs for arg in ("--input", str(path))),
            "--expected-callback-recipient", ORIGIN,
            "--expected-request-key", REQUEST_KEY,
            "--expected-origin-chain-id", "5318007",
            "--expected-origin-contract", ORIGIN,
            "--expected-topic0", TOPIC0,
            "--expected-topic1", "any", "--expected-topic2", "any", "--expected-topic3", "any",
            "--expected-callback-proxy", self.ethereum_proxy,
            "--max-callback-delay-seconds", "10",
        ])
        self.assertEqual(status, 0, (report_bytes, error))
        report = loads(report_bytes)
        self.assertEqual(report["verdict"], "OK", report["findings"])
        self.assertEqual(report["mode"], "synthetic")
        check = next(item for item in report["research_checks"] if item["id"] == "conditional-callback-atomicity")
        self.assertIsNone(check["delay_blocks"])
        self.assertEqual(check["delay_seconds"], 10)
        created_report = set(run_root.iterdir()) - before_report
        self.assertEqual(len(created_report), 1)
        report_run = created_report.pop()
        return report_bytes, (report_run / "summary.txt").read_bytes(), report

    def direct_cross_chain_components(self):
        from tools.reactive.tests.test_cli_report import healthy_components

        components = healthy_components()
        components[0]["data"]["lanes"][0].update({
            "chain_id": 11155111, "callback_proxy": self.ethereum_proxy,
        })
        components[0]["data"]["required_lanes"][0].update({
            "chain_id": 11155111,
            "expected_callback_proxy": self.ethereum_proxy,
            "callback_proxy": self.ethereum_proxy,
        })
        components[1]["data"]["expected_filter"]["origin_chain_id"] = 5318007
        components[1]["data"]["subscriptions"][0]["origin_chain_id"] = 5318007
        components[3]["data"]["origin_chain_id"] = 5318007
        components[4]["data"]["origin"]["chain_id"] = 5318007
        for index in (3, 4, 5):
            components[index]["data"]["expected_filter"]["origin_chain_id"] = 5318007
        for index in (3, 5):
            components[index]["data"]["origin_event"]["chain_id"] = 5318007
        for index in (3, 4):
            components[index]["data"]["callbacks"][0].update({
                "destination_chain_id": 11155111, "proxy": self.ethereum_proxy,
            })
        components[5]["data"]["destination_chain_id"] = 11155111
        components[5]["data"]["decoded_destination_chain_id"] = 11155111
        components[6]["data"]["chain_id"] = 11155111
        return components

    def test_cross_chain_requires_explicit_policy_and_authenticated_timestamps(self):
        from tools.reactive.tests.test_cli_report import report_for

        missing_policy = report_for(
            self.direct_cross_chain_components(),
            origin_chain_id=5318007,
            callback_proxy=self.ethereum_proxy,
        )
        self.assertEqual(missing_policy["verdict"], "UNAVAILABLE")
        self.assertIn("CALLBACK_DELAY_POLICY_MISSING", {item["code"] for item in missing_policy["findings"]})
        for field in ("source_timestamp", "block_timestamp"):
            components = self.direct_cross_chain_components()
            index = 3 if field == "source_timestamp" else 6
            components[index]["data"][field] = None
            report = report_for(
                components, delay_seconds=10,
                origin_chain_id=5318007, callback_proxy=self.ethereum_proxy,
            )
            with self.subTest(field=field):
                self.assertEqual(report["verdict"], "UNAVAILABLE")
                self.assertIn("CALLBACK_DELAY_UNKNOWN", {item["code"] for item in report["findings"]})

    def test_cross_chain_timestamp_delay_boundaries_never_use_block_subtraction(self):
        from tools.reactive.tests.test_cli_report import report_for

        for timestamp, verdict, code in ((1011, "WARN", "CALLBACK_DELAY_EXCEEDS_POLICY"), (999, "FAIL", "DESTINATION_PREDATES_ORIGIN")):
            components = self.direct_cross_chain_components()
            components[3]["data"]["source_block_number"] = 10_000_000
            for source in (components[3]["data"]["source_evidence"], components[4]["data"]["origin"]["source_evidence"]):
                source["receipt"]["block_number"] = 10_000_000
                source["receipt"]["logs"][0]["block_number"] = 10_000_000
                for key in ("block", "latest", "finalized"):
                    source[key]["number"] = 10_000_001 if key == "latest" else 10_000_000
            components[6]["data"]["block_timestamp"] = timestamp
            report = report_for(
                components, delay_seconds=10,
                origin_chain_id=5318007, callback_proxy=self.ethereum_proxy,
            )
            with self.subTest(timestamp=timestamp):
                self.assertEqual(report["verdict"], verdict)
                self.assertIn(code, {item["code"] for item in report["findings"]})
                check = next(item for item in report["research_checks"] if item["id"] == "conditional-callback-atomicity")
                self.assertIsNone(check["delay_blocks"])
                self.assertEqual(check["delay_seconds"], timestamp - 1000)

    def test_lasna_to_ethereum_timestamp_policy_is_deterministic_twice(self):
        try:
            first = self.run_cross_chain_report(self.root / "cross-chain-one")
            second = self.run_cross_chain_report(self.root / "cross-chain-two")
        except SystemExit as exc:
            self.fail(f"cross-chain CLI rejected reviewed timestamp policy: {exc}")
        self.assertEqual(first[0], second[0])
        self.assertEqual(first[1], second[1])
        self.assertEqual(sha256(first[0]), sha256(second[0]))
        self.assertEqual(first[2]["policy"]["max_callback_delay_seconds"], 10)


class AggregatePolicyRepair03Tests(unittest.TestCase):
    def test_reviewed_origin_filter_and_callback_proxy_are_mandatory(self):
        from tools.reactive.tests.test_cli_report import healthy_components

        components = healthy_components()
        from tools.reactive.report import build_report
        report = build_report(
            components,
            [sha256(dumps(item)) for item in components],
            expected_callback_recipient=ORIGIN,
            expected_request_key=REQUEST_KEY,
        )
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("ORIGIN_FILTER_EXPECTATION_MISSING", codes)
        self.assertIn("CALLBACK_PROXY_EXPECTATION_MISSING", codes)

    def test_wrong_reviewed_origin_identities_fail_exact_policy_match(self):
        from tools.reactive.tests.test_cli_report import BLOCK_HASH, healthy_components, report_for

        for field, value in (
            ("origin_chain_id", 11155111),
            ("origin_contract", DEPLOYER),
            ("topic0", BLOCK_HASH),
        ):
            with self.subTest(field=field):
                report = report_for(healthy_components(), **{field: value})
                self.assertEqual(report["verdict"], "FAIL")
                self.assertIn("ORIGIN_FILTER_POLICY_MISMATCH", {item["code"] for item in report["findings"]})

    def test_removed_origin_and_lane_policy_cannot_disable_external_policy(self):
        from tools.reactive.tests.test_cli_report import healthy_components, report_for

        components = healthy_components()
        components[0]["data"]["required_lanes"] = []
        components[1]["data"]["expected_filter"] = None
        report = report_for(components)
        self.assertEqual(report["verdict"], "FAIL")
        codes = {item["code"] for item in report["findings"]}
        self.assertIn("ORIGIN_FILTER_POLICY_MISMATCH", codes)
        self.assertIn("DESTINATION_LANE_POLICY_MISMATCH", codes)


class AggregateTransportRepair03Tests(unittest.TestCase):
    fixture_value = CliTests.fixture_value
    invoke = CliTests.invoke
    run_full_report = CliTests.run_full_report
    kinds = (
        "network", "subscriptions", "health", "trace-origin", "trace-reactive",
        "decode-callback", "destination",
    )

    def setUp(self):
        CliTests.setUp(self)

    def tearDown(self):
        CliTests.tearDown(self)

    def runs_by_kind(self, run_root):
        found = {}
        for run in run_root.iterdir():
            value = loads((run / "result.json").read_bytes())
            if value["kind"] != "reactive-monitor-report":
                found[value["kind"]] = run
        self.assertEqual(set(found), set(self.kinds))
        return found

    def rewrite_result(self, run, result):
        raw = dumps(result)
        (run / "result.json").write_bytes(raw)
        manifest_path = run / "manifest.json"
        manifest = loads(manifest_path.read_bytes())
        manifest["result_sha256"] = sha256(raw)
        manifest_path.write_bytes(dumps(manifest))

    def replace_artifact(self, run, result, index, artifact, value):
        reference = result["evidence"][index]
        raw = value if isinstance(value, bytes) else dumps(value)
        (run / reference[f"{artifact}_file"]).write_bytes(raw)
        reference[f"{artifact}_sha256"] = sha256(raw)

    def aggregate(self, runs, name="aggregate"):
        inputs = [runs[kind] / "result.json" for kind in self.kinds]
        status, output, error = self.invoke([
            "--run-root", str(self.root / name), "report",
            *(arg for path in inputs for arg in ("--input", str(path))),
            "--expected-callback-recipient", ORIGIN,
            "--expected-request-key", REQUEST_KEY,
            "--expected-origin-chain-id", "1301",
            "--expected-origin-contract", ORIGIN,
            "--expected-topic0", TOPIC0,
            "--expected-topic1", "any", "--expected-topic2", "any", "--expected-topic3", "any",
            "--expected-callback-proxy", PROXY,
        ])
        return status, loads(output), error

    def response_index(self, run, result, method):
        for index, reference in enumerate(result["evidence"]):
            request = loads((run / reference["request_file"]).read_bytes())
            if request["body"]["method"] == method:
                return index
        self.fail(method)

    def mark_synthetic(self, run):
        result = loads((run / "result.json").read_bytes())
        result["mode"] = "synthetic"
        for index, reference in enumerate(result["evidence"]):
            metadata = loads((run / reference["metadata_file"]).read_bytes())
            metadata["synthetic"] = True
            self.replace_artifact(run, result, index, "metadata", metadata)
        self.rewrite_result(run, result)
        return result

    def test_full_seven_component_live_relabel_is_offline_and_unavailable(self):
        self.run_full_report(self.root / "runs")
        runs = self.runs_by_kind(self.root / "runs")
        for run in runs.values():
            result = loads((run / "result.json").read_bytes())
            result["mode"] = "live"
            for index, reference in enumerate(result["evidence"]):
                metadata = loads((run / reference["metadata_file"]).read_bytes())
                metadata["synthetic"] = False
                self.replace_artifact(run, result, index, "metadata", metadata)
            self.rewrite_result(run, result)
        status, report, error = self.aggregate(runs)
        self.assertEqual(status, 3, report)
        self.assertEqual(report["verdict"], "UNAVAILABLE")
        self.assertEqual(report["mode"], "offline-internal-consistency")
        self.assertNotEqual((report["mode"], report["verdict"]), ("live", "OK"))
        self.assertTrue(report["policy"]["live_acceptance"].startswith("UNAVAILABLE"))
        self.assertEqual(error, b"")

    def test_rehashed_wrong_rpc_id_and_nonzero_mcp_exit_are_rejected(self):
        for case in ("rpc-id", "mcp-exit"):
            with self.subTest(case=case):
                root = self.root / case
                self.run_full_report(root / "runs")
                runs = self.runs_by_kind(root / "runs")
                kind = "destination" if case == "rpc-id" else "network"
                run = runs[kind]
                result = loads((run / "result.json").read_bytes())
                index = self.response_index(run, result, "eth_chainId") if case == "rpc-id" else 0
                artifact = "response" if case == "rpc-id" else "metadata"
                reference = result["evidence"][index]
                value = loads((run / reference[f"{artifact}_file"]).read_bytes())
                if case == "rpc-id":
                    value["id"] = 2
                else:
                    value["exit_status"] = 1
                self.replace_artifact(run, result, index, artifact, value)
                self.rewrite_result(run, result)
                status, report, _error = self.aggregate(runs, f"{case}-aggregate")
                self.assertEqual(status, 2, report)

    def test_impossible_rpc_metadata_retries_are_rejected_by_aggregate(self):
        for code in ("SERVER_BUSY", "RPC_LIMIT_REACHED"):
            with self.subTest(code=code):
                root = self.root / f"impossible-{code}"
                self.run_full_report(root / "runs")
                runs = self.runs_by_kind(root / "runs")
                run = runs["destination"]
                result = loads((run / "result.json").read_bytes())
                index = self.response_index(run, result, "eth_chainId")
                original = result["evidence"][index]
                metadata = loads((run / original["metadata_file"]).read_bytes())
                metadata["attempt"] = 2
                self.replace_artifact(run, result, index, "metadata", metadata)

                fake = copy.deepcopy(original)
                fake["id"] = "evidence-impossible-retry"
                for artifact, suffix in (("request", "json"), ("response", "bin"), ("metadata", "json")):
                    fake[f"{artifact}_file"] = f"evidence/impossible-{artifact}.{suffix}"
                request_bytes = (run / original["request_file"]).read_bytes()
                (run / fake["request_file"]).write_bytes(request_bytes)
                fake["request_sha256"] = sha256(request_bytes)
                response_bytes = b"not-json\n"
                (run / fake["response_file"]).write_bytes(response_bytes)
                fake["response_sha256"] = sha256(response_bytes)
                fake_metadata = {"attempt": 1, "http_status": 200, "error_code": code, "synthetic": True}
                fake_metadata_bytes = dumps(fake_metadata)
                (run / fake["metadata_file"]).write_bytes(fake_metadata_bytes)
                fake["metadata_sha256"] = sha256(fake_metadata_bytes)
                result["evidence"].insert(index, fake)
                self.rewrite_result(run, result)
                with self.assertRaises(TransportError) as direct:
                    validate_rpc_attempt(
                        b"not-json\n",
                        {"attempt": 1, "http_status": 200, "error_code": code, "synthetic": True},
                        synthetic=True,
                        expected_attempt=1,
                        attempts=3,
                    )
                self.assertEqual(str(direct.exception), "RPC_METADATA")
                status, report, _error = self.aggregate(runs, f"impossible-{code}-aggregate")
                self.assertEqual(status, 2, report)
                self.assertIn(report["error"]["message"], {"RPC_METADATA", "component content has unreferenced raw RPC responses"})

    def test_symlinked_component_parent_and_ancestor_are_rejected(self):
        for case in ("parent", "ancestor"):
            with self.subTest(case=case):
                root = self.root / f"symlink-{case}"
                self.run_full_report(root / "runs")
                runs = self.runs_by_kind(root / "runs")
                original = runs["network"]
                if case == "parent":
                    link = root / "linked-network-run"
                    link.symlink_to(original, target_is_directory=True)
                    runs["network"] = link
                else:
                    link = root / "linked-runs-root"
                    link.symlink_to(root / "runs", target_is_directory=True)
                    runs["network"] = link / original.name
                status, report, _error = self.aggregate(runs, f"{case}-aggregate")
                self.assertEqual(status, 2, report)

    def test_final_component_replacement_races_are_descriptor_safe(self):
        from tools.reactive.report import load_component

        self.run_full_report(self.root / "runs")
        run = self.runs_by_kind(self.root / "runs")["network"]
        result_path = run / "result.json"
        original = result_path.read_bytes()
        real_open = os.open
        swapped = False

        def replace_before_open(path, flags, mode=0o777, **kwargs):
            nonlocal swapped
            if path == "result.json" and kwargs.get("dir_fd") is not None and not swapped:
                swapped = True
                saved = run / "saved-result.json"
                os.replace(result_path, saved)
                result_path.symlink_to(saved)
            return real_open(path, flags, mode, **kwargs)

        with mock.patch("tools.reactive.report.os.open", side_effect=replace_before_open):
            with self.assertRaises(CanonicalError):
                load_component(result_path)
        self.assertTrue(swapped)
        os.replace(run / "saved-result.json", result_path)

        real_read = os.read
        replaced = False

        def replace_after_open(descriptor, size):
            nonlocal replaced
            chunk = real_read(descriptor, size)
            if chunk and b'"kind":"network"' in chunk and not replaced:
                replaced = True
                replacement = run / "replacement.json"
                replacement.write_bytes(b'{"replaced":true}\n')
                os.replace(replacement, result_path)
            return chunk

        with mock.patch("tools.reactive.report.os.read", side_effect=replace_after_open):
            component, source_hash = load_component(result_path)
        self.assertTrue(replaced)
        self.assertEqual(component["kind"], "network")
        self.assertEqual(source_hash, sha256(original))

    def test_nonregular_final_and_symlinked_evidence_parent_are_rejected(self):
        from tools.reactive.report import load_component

        self.run_full_report(self.root / "runs")
        run = self.runs_by_kind(self.root / "runs")["network"]
        result_path = run / "result.json"
        saved = run / "saved-result.json"
        os.replace(result_path, saved)
        result_path.mkdir()
        with self.assertRaises(CanonicalError):
            load_component(result_path)
        result_path.rmdir()
        os.replace(saved, result_path)

        evidence = run / "evidence"
        moved = run / "evidence-real"
        os.rename(evidence, moved)
        evidence.symlink_to(moved, target_is_directory=True)
        with self.assertRaises(CanonicalError):
            load_component(result_path)

    def test_mcp_busy_retry_success_is_replayed_with_all_attempts(self):
        self.run_full_report(self.root / "runs")
        runs = self.runs_by_kind(self.root / "runs")
        store = EvidenceStore(self.root / "local-mcp-retry")
        network_response = self.fixture_value()["mcp"]["get_network_info"]
        script = self.root / "retry_mcporter.py"
        script.write_text(
            "import json, pathlib, sys\n"
            "counter = pathlib.Path(sys.argv[0] + '.count')\n"
            "count = int(counter.read_text()) if counter.exists() else 0\n"
            "counter.write_text(str(count + 1))\n"
            f"success = {network_response!r}\n"
            "print(json.dumps({'error': {'code': 'SERVER_BUSY'}} if count < 2 else success))\n"
        )
        mcp = MCPClient(
            store, command_prefix=[sys.executable, str(script)], timeout=5,
            attempts=3, sleeper=lambda _seconds: None,
        )
        network = Monitor(mcp, None, mode="live").network()
        self.assertEqual(network["verdict"], "OK")
        self.assertEqual(len(network["evidence"]), 3)
        store.write_result(network, human_summary(network))
        runs["network"] = store.run_dir
        self.mark_synthetic(store.run_dir)
        status, report, _error = self.aggregate(runs, "mcp-retry-aggregate")
        self.assertEqual(status, 0, report)
        self.assertEqual(report["verdict"], "OK")
        component = next(item for item in report["components"] if item["kind"] == "network")
        self.assertEqual(len(component["evidence"]), 3)

    def test_rpc_429_and_503_nonjson_retry_successes_are_replayed(self):
        for http_status in (429, 503):
            with self.subTest(http_status=http_status):
                root = self.root / f"rpc-{http_status}"
                self.run_full_report(root / "runs")
                runs = self.runs_by_kind(root / "runs")
                store = EvidenceStore(root / "local-rpc-retry")
                fixture_records = self.fixture_value()["rpc"]
                calls = {"chainId": 0}

                class Response:
                    def __init__(self, body, status=200):
                        self.body = body
                        self.status = status

                    def read(self, _limit):
                        return self.body

                    def __enter__(self):
                        return self

                    def __exit__(self, *_args):
                        return False

                def opener(request, **_kwargs):
                    body = loads(request.data)
                    key = (body["method"], body["params"])
                    if body["method"] == "eth_chainId":
                        calls["chainId"] += 1
                        if calls["chainId"] < 3:
                            raise urllib.error.HTTPError(
                                request.full_url, http_status, "busy", {}, io.BytesIO(b"temporarily busy"),
                            )
                    for record in fixture_records:
                        if (record["method"], record["params"]) == key:
                            return Response(dumps(record["response"]))
                    raise AssertionError(key)

                rpc = JsonRPCClient(store, opener=opener, attempts=3, sleeper=lambda _seconds: None)
                destination = Monitor(None, rpc, mode="live").destination(
                    1301, "https://rpc.example", DESTINATION_TX,
                )
                self.assertEqual(destination["verdict"], "OK")
                self.assertEqual(len(destination["evidence"]), 7)
                store.write_result(destination, human_summary(destination))
                runs["destination"] = store.run_dir
                self.mark_synthetic(store.run_dir)
                status, report, _error = self.aggregate(runs, f"rpc-{http_status}-aggregate")
                self.assertEqual(status, 0, report)
                self.assertEqual(report["verdict"], "OK")
                component = next(item for item in report["components"] if item["kind"] == "destination")
                self.assertEqual(len(component["evidence"]), 7)


if __name__ == "__main__":
    unittest.main()
