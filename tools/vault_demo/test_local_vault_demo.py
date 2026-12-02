#!/usr/bin/env python3
"""Test-first controls for the integrated Vault/direct-exit local demo."""

from __future__ import annotations

import importlib.util
import copy
import hashlib
import json
import shutil
import socket
import tempfile
from pathlib import Path
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "ensemblelp_vault_demo", ROOT / "tools" / "vault_demo" / "local_vault_demo.py"
)
assert SPEC is not None and SPEC.loader is not None
vault_demo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(vault_demo)


class IndependentCoreMathTests(unittest.TestCase):
    def test_tick_zero_and_nested_floor_amount0(self):
        self.assertEqual(vault_demo.sqrt_price_at_tick(0), 1 << 96)
        # Independent integer oracle: floor(floor((L<<96)*(b-a)/b)/a).
        self.assertEqual(vault_demo.amount0_down(100, 200, 7), ((7 << 96) * 100 // 200) // 100)
        self.assertEqual(vault_demo.amount1_down(100, 200, 7), 7 * 100 // (1 << 96))

    def test_principal_branches_and_wrapping_fee_growth(self):
        lower = vault_demo.sqrt_price_at_tick(-60)
        upper = vault_demo.sqrt_price_at_tick(60)
        self.assertEqual(vault_demo.principal(lower - 1, lower, upper, 123)[1], 0)
        self.assertEqual(vault_demo.principal(upper, lower, upper, 123)[0], 0)
        in_range = vault_demo.principal(1 << 96, lower, upper, 10**18)
        self.assertGreater(in_range[0], 0)
        self.assertGreater(in_range[1], 0)
        self.assertEqual(
            vault_demo.attributable_fee(3, (1 << 256) - 5, 10),
            (8 * 10) // (1 << 128),
        )


class AcceptedK0VectorTests(unittest.TestCase):
    def test_exact_reviewed_cross_flow_identities(self):
        vector = vault_demo.accepted_k0_vector()
        self.assertEqual(vector["exactPartial"]["payout"], [40, 63])
        self.assertEqual(vector["quarantine"]["syntheticWithdrawalRemainder"], 117)
        self.assertEqual(136 * 100, 90 * 150 + 100)
        self.assertEqual(103 * 190, 95 * 206)
        self.assertEqual(36 * 94, 32 * 103 + 88)
        self.assertEqual(36 * 95, 33 * 103 + 21)
        self.assertEqual(2 * 128, 1 * 139 + 117)
        self.assertEqual(137 * 128, 126 * 139 + 22)


class ForgeGasArtifactTests(unittest.TestCase):
    def test_gasleft_records_are_parsed_per_test_and_mode(self):
        text = """Ran 2 tests for test/integration/VaultDemoGas.t.sol:VaultDemoGasTest
[PASS] test_first() (gas: 1)
Logs:
  VAULT_DEMO_OP_GAS|label=inception|before=100|after=70|gas=30
[PASS] test_second() (gas: 2)
Logs:
  VAULT_DEMO_OP_GAS|label=exit|before=200|after=120|gas=80
Suite result: ok. 2 passed; 0 failed; 0 skipped; finished in 1ms (1ms CPU time)
"""
        records = vault_demo.parse_forge_operation_gas(text, "normal")
        self.assertEqual([item["label"] for item in records], ["inception", "exit"])
        self.assertEqual(records[0]["testIdentity"], "test/integration/VaultDemoGas.t.sol:VaultDemoGasTest::test_first()")
        self.assertEqual(records[1]["gas"], 80)
        self.assertTrue(all(item["mode"] == "normal" for item in records))

    def test_gasleft_parser_rejects_bad_arithmetic_duplicates_and_failed_tests(self):
        base = """Ran 1 tests for test/integration/VaultDemoGas.t.sol:VaultDemoGasTest
[PASS] test_first() (gas: 1)
Logs:
  VAULT_DEMO_OP_GAS|label=inception|before=100|after=70|gas=30
Suite result: ok. 1 passed; 0 failed; 0 skipped; finished in 1ms (1ms CPU time)
"""
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "gas arithmetic"):
            vault_demo.parse_forge_operation_gas(base.replace("gas=30", "gas=29"), "normal")
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "unique"):
            vault_demo.parse_forge_operation_gas(base.replace("Suite result", "  VAULT_DEMO_OP_GAS|label=inception|before=100|after=70|gas=30\nSuite result"), "normal")
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "successful"):
            vault_demo.parse_forge_operation_gas(base.replace("0 failed", "1 failed"), "normal")

    def test_runner_executes_and_binds_both_real_gas_modes(self):
        with tempfile.TemporaryDirectory(dir=vault_demo.ROOT / "demo" / "vault") as temp:
            runner = vault_demo.Runner(Path(temp) / "output" / "evidence.json")
            records = runner.capture_forge_gas()
            self.assertEqual({item["mode"] for item in records}, {"normal", "gas-report"})
            self.assertEqual(len(records), 2 * len({item["label"] for item in records}))
            for mode, filename in (("normal", "forge-gas-normal.log"), ("gas-report", "forge-gas-report.log")):
                path = Path(temp) / "output" / filename
                self.assertTrue(path.is_file())
                selected = [item for item in records if item["mode"] == mode]
                self.assertTrue(selected)
                self.assertTrue(all(item["rawLogPath"] == filename for item in selected))
                self.assertTrue(all(item["rawLogSha256"] == vault_demo.sha256_file(path) for item in selected))
                self.assertTrue(all(item["testSourceSha256"] == vault_demo.GAS_TEST_SHA256 for item in selected))


class ForgeNegativeArtifactTests(unittest.TestCase):
    def sample(self):
        data = "0x12345678"
        record = (
            "VAULT_DEMO_NEGATIVE|label=sample|test=test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::test_sample()"
            f"|calldata={data}|calldataHash=0x{vault_demo.keccak(bytes.fromhex('12345678')).hex()}"
            "|revertSelector=0x12345678|revertReason=Sample|preStateHash=0x" + "11" * 32
            + "|postStateHash=0x" + "11" * 32
            + "|noPartialMutation=true|recovery=not_applicable|control=atomic_rollback"
        )
        return (
            "Ran 1 tests for test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest\n"
            "[PASS] test_sample() (gas: 1)\nLogs:\n  " + record
            + "\nSuite result: ok. 1 passed; 0 failed; 0 skipped; finished in 1ms (1ms CPU time)\n"
        )

    def test_negative_records_bind_calldata_selector_state_and_test(self):
        records = vault_demo.parse_forge_negatives(self.sample(), {"sample"})
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["label"], "sample")
        self.assertEqual(records[0]["revertSelector"], "0x12345678")
        self.assertTrue(records[0]["noPartialMutation"])

    def test_negative_parser_rejects_poisoned_calldata_selector_and_state(self):
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "calldata hash"):
            vault_demo.parse_forge_negatives(self.sample().replace("calldata=0x12345678", "calldata=0x12345679"), {"sample"})
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "pre/post state"):
            vault_demo.parse_forge_negatives(self.sample().replace("postStateHash=0x" + "11" * 32, "postStateHash=0x" + "22" * 32), {"sample"})
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "pre/post state"):
            reentrant = self.sample().replace("label=sample", "label=reentrant_claim").replace(
                "control=atomic_rollback", "control=nested_reentry_no_partial_mutation"
            ).replace("postStateHash=0x" + "11" * 32, "postStateHash=0x" + "22" * 32)
            vault_demo.parse_forge_negatives(reentrant, {"reentrant_claim"})
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "categories"):
            vault_demo.parse_forge_negatives(self.sample(), {"other"})

    def test_runner_captures_separate_real_negative_text_and_json(self):
        with tempfile.TemporaryDirectory(dir=vault_demo.ROOT / "demo" / "vault") as temp:
            runner = vault_demo.Runner(Path(temp) / "output" / "evidence.json")
            records = runner.capture_forge_negatives()
            self.assertEqual(set(records), vault_demo.REQUIRED_NEGATIVE_LABELS)
            self.assertEqual(len(records), len(vault_demo.REQUIRED_NEGATIVE_LABELS))
            for filename in ("forge-negative.log", "forge-negative.json"):
                path = Path(temp) / "output" / filename
                self.assertTrue(path.is_file())
                self.assertTrue(all(item[f"{filename.endswith('json') and 'json' or 'text'}LogSha256"] == vault_demo.sha256_file(path) for item in records.values()))


class RuntimeIdentityTests(unittest.TestCase):
    def test_only_declared_immutable_spans_are_masked(self):
        artifact = {
            "deployedBytecode": {
                "object": "0x0102030405",
                "linkReferences": {},
                "immutableReferences": {"7": [{"start": 2, "length": 1}]},
            }
        }
        record = vault_demo.reconstruct_runtime(artifact, "0x0102ff0405", {}, "0x" + "11" * 20)
        self.assertTrue(record["matchesLinkedArtifactOutsideImmutables"])
        self.assertEqual(record["immutableSpans"][0]["value"], "0xff")
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "outside immutable"):
            vault_demo.reconstruct_runtime(artifact, "0x0102ff04aa", {}, "0x" + "11" * 20)

    def test_explicit_library_link_is_reconstructed(self):
        library = "0x" + "22" * 20
        artifact = {
            "deployedBytecode": {
                "object": "0x01000000000000000000000000000000000000000002",
                "linkReferences": {"x.sol": {"X": [{"start": 1, "length": 20}]}},
                "immutableReferences": {},
            }
        }
        record = vault_demo.reconstruct_runtime(artifact, "0x01" + "22" * 20 + "02", {"X": library}, library)
        self.assertEqual(record["linkReferenceCount"], 1)
        self.assertEqual(record["runtimeBytes"], 22)

    def test_coordinated_router_immutable_change_is_independently_rejected(self):
        evidence_path = ROOT / "demo" / "vault" / "evidence.json"
        evidence = json.loads(evidence_path.read_text())
        # Keep the frozen evidence usable while this test-first repair changes only demo source hashes.
        for relative in evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        if "--jobs" not in evidence["commands"][0]["argv"]:
            evidence["commands"][0]["argv"].extend(["--jobs", "1"])
        if "--quiet" not in evidence["commands"][0]["argv"]:
            evidence["commands"][0]["argv"].append("--quiet")
        runtime = next(item for item in evidence["runtimes"] if item["name"] == "EnsembleRouter")
        span = runtime["deployment"]["immutableSpans"][0]
        self.assertEqual((span["astId"], span["start"], span["length"]), ("58498", 448, 32))
        for phase in ("deployment", "final"):
            record = runtime[phase]
            raw = bytearray.fromhex(record["runtimeCode"].removeprefix("0x"))
            raw[span["start"] + span["length"] - 1] ^= 1
            record["runtimeCode"] = "0x" + raw.hex()
            record["runtimeSha256"] = hashlib.sha256(raw).hexdigest()
            value = bytes(raw[span["start"]:span["start"] + span["length"]])
            record["immutableSpans"][0]["value"] = "0x" + value.hex()
            record["immutableSpans"][0]["sha256"] = hashlib.sha256(value).hexdigest()
            read = next(item for item in evidence["readbacks"] if item["id"] == record["readbackId"])
            read["rawResult"] = record["runtimeCode"]
            read["decoded"] = {"sha256": record["runtimeSha256"]}
            read["expected"] = copy.deepcopy(read["decoded"])
            read["rawResponseSha256"] = hashlib.sha256(json.dumps(
                {"result": read["rawResult"], "error": read["rawError"]}, sort_keys=True, separators=(",", ":")
            ).encode()).hexdigest()
        runtime["expectedImmutableSpans"] = copy.deepcopy(runtime["deployment"]["immutableSpans"])
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "immutable binding value mismatch EnsembleRouter:58498:448"):
            vault_demo.validate_preflight(evidence, evidence_path)

    def test_unknown_immutable_ast_fails_closed(self):
        derive = getattr(vault_demo, "derive_immutable_bindings", None)
        self.assertIsNotNone(derive, "independent immutable binding deriver missing")
        artifact = json.loads((ROOT / "demo" / "vault" / "artifacts" / "EnsembleRouter.json").read_text())
        artifact["deployedBytecode"]["immutableReferences"]["unknown-ast"] = [{"start": 0, "length": 32}]
        deployments = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())["deployments"]
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "immutable binding AST set mismatch EnsembleRouter"):
            derive("EnsembleRouter", artifact, deployments)


class ArtifactRebuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.captured = self.root / "artifacts"
        self.current_protocol = self.root / "protocol"
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", self.captured)
        for name, relative in vault_demo.ARTIFACT_PATHS.items():
            source = ROOT / "demo" / "vault" / "artifacts" / f"{name}.json"
            target = self.current_protocol / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        self.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())

    def tearDown(self):
        self.temp.cleanup()

    def load_artifacts(self):
        with mock.patch.object(vault_demo, "PROTOCOL", self.current_protocol):
            context = vault_demo.ValidationContext(copy.deepcopy(self.evidence), self.root / "evidence.json")
            context.load_artifacts()

    def current_path(self, name):
        return self.current_protocol / vault_demo.ARTIFACT_PATHS[name]

    @staticmethod
    def shift_source_map(mapping):
        shifted = []
        for entry in mapping.split(";"):
            fields = entry.split(":")
            if len(fields) >= 3 and fields[2]:
                fields[2] = str(int(fields[2]) + 1)
            shifted.append(":".join(fields))
        return ";".join(shifted)

    def test_compiler_id_ast_and_source_map_only_rebuild_is_accepted(self):
        path = self.current_path("ForecastValidation")
        artifact = json.loads(path.read_text())
        artifact["id"] += 3
        artifact["ast"] = {"nodeType": "SourceUnit", "id": 999999, "nodes": []}
        for key in ("bytecode", "deployedBytecode"):
            artifact[key]["sourceMap"] = self.shift_source_map(artifact[key]["sourceMap"])
        path.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
        self.assertNotEqual(vault_demo.sha256_file(path), self.evidence["artifactBundle"]["artifactHashes"]["ForecastValidation"])
        try:
            self.load_artifacts()
        except vault_demo.VaultDemoError as exc:
            self.fail(f"compiler-only rebuild was rejected: {exc}")

    def test_rebuild_rejects_executable_link_immutable_abi_and_metadata_drift(self):
        cases = (
            ("ForecastValidation", "creation-object", lambda a: a["bytecode"].__setitem__("object", vault_demo._flip_hex(a["bytecode"]["object"]))),
            ("ForecastValidation", "runtime-object", lambda a: a["deployedBytecode"].__setitem__("object", vault_demo._flip_hex(a["deployedBytecode"]["object"]))),
            ("EnsembleRouter", "creation-link", lambda a: a["bytecode"]["linkReferences"].__setitem__("Mutated.sol", {"Mutated": [{"start": 0, "length": 20}]})),
            ("EnsembleRouter", "runtime-immutable", lambda a: a["deployedBytecode"]["immutableReferences"].__setitem__("unknown", [{"start": 0, "length": 32}])),
            ("ForecastValidation", "abi", lambda a: a.__setitem__("abi", [])),
            ("ForecastValidation", "metadata", lambda a: a["metadata"]["settings"].__setitem__("compilationTarget", {"Mutated.sol": "ForecastValidation"})),
            ("ForecastValidation", "raw-metadata", lambda a: a.__setitem__("rawMetadata", a["rawMetadata"] + "00")),
            ("ForecastValidation", "method-identifiers", lambda a: a.__setitem__("methodIdentifiers", {})),
            ("ForecastValidation", "other-top-level-field", lambda a: a.__setitem__("unexpected", True)),
        )
        for name, label, mutate in cases:
            with self.subTest(label=label):
                for artifact_name, relative in vault_demo.ARTIFACT_PATHS.items():
                    shutil.copyfile(self.captured / f"{artifact_name}.json", self.current_protocol / relative)
                path = self.current_path(name)
                artifact = json.loads((self.captured / f"{name}.json").read_text())
                mutate(artifact)
                path.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
                with self.assertRaisesRegex(vault_demo.VaultDemoError, f"current artifact.*{name}"):
                    self.load_artifacts()

    def test_captured_artifact_hash_mutation_is_still_rejected(self):
        path = self.captured / "ForecastValidation.json"
        artifact = json.loads(path.read_text())
        artifact["id"] += 1
        path.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "captured artifact hash mismatch ForecastValidation"):
            self.load_artifacts()


class ScriptFixtureTests(unittest.TestCase):
    def test_script_contains_only_demo_fixtures_and_real_state_reads(self):
        source = (ROOT / "protocol" / "script" / "VaultDemo.s.sol").read_text()
        self.assertIn("contract LocalVaultClaimSource", source)
        self.assertIn("contract LocalVaultStateReader", source)
        self.assertIn("StateLibrary.getSlot0", source)
        self.assertIn("StateLibrary.getPositionInfo", source)
        self.assertIn("StateLibrary.getFeeGrowthInside", source)
        self.assertNotIn("contract LocalVault is EnsembleVault", source)


class OfflineSchemaRepair02Tests(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / "demo" / "vault" / "evidence.json"
        self.evidence = json.loads(self.path.read_text())
        for relative in self.evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                self.evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        for record in self.evidence["transactions"] + self.evidence["readbacks"]:
            record.setdefault("transport", {})

    def context(self, mutant):
        return vault_demo.ValidationContext(mutant, self.path)

    def test_source_set_root_and_controller_removal_are_rejected(self):
        for name, mutate in (
            ("controller-removal", lambda e: e["sources"]["files"].pop("protocol/src/EnsembleEpochController.sol")),
            ("root", lambda e: e["sources"].__setitem__("root", "not-the-reviewed-root")),
            ("unknown-source", lambda e: e["sources"]["files"].__setitem__("verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md", vault_demo.sha256_file(ROOT / "verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md"))),
        ):
            with self.subTest(name=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                with self.assertRaisesRegex(vault_demo.VaultDemoError, "source"):
                    self.context(mutant).validate_sources()

    def test_artifact_hash_keys_and_unlocked_account_schema_are_exact(self):
        mutant = copy.deepcopy(self.evidence)
        mutant["artifactBundle"]["artifactHashes"]["UnreviewedExtra"] = "0" * 64
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "artifact hash"):
            self.context(mutant).load_artifacts()
        mutant = copy.deepcopy(self.evidence)
        mutant["accounts"]["unlocked"] = False
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "accounts"):
            self.context(mutant).validate_basic()

    def test_log_ids_are_sequential_unique_and_annotation_keys_are_exact(self):
        for name, mutate in (
            ("duplicate", lambda e: e["logs"][0].__setitem__("id", e["logs"][1]["id"])),
            ("nonsequential", lambda e: e["logs"][0].__setitem__("id", "log-999999")),
            ("unknown-key", lambda e: e["logs"][0].__setitem__("unreviewed", True)),
        ):
            with self.subTest(name=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                with self.assertRaisesRegex(vault_demo.VaultDemoError, "log"):
                    self.context(mutant).validate_raw_annotations()

    def test_log_and_simulation_references_require_exact_existing_relationships(self):
        cases = (
            ("log-dangling", lambda e: e["logs"][0].__setitem__("transactionId", "tx-999999"), "log transaction reference mismatch log-0"),
            ("log-wrong-transaction", lambda e: e["logs"][0].__setitem__("transactionId", "tx-7"), "log transaction/receipt relationship mismatch log-0"),
            ("simulation-dangling", lambda e: e["transactions"][12].__setitem__("simulationReadbackId", "read-999999"), "simulation readback reference mismatch tx-12"),
            ("simulation-wrong-stage", lambda e: e["transactions"][12].__setitem__("simulationReadbackId", "read-0"), "simulation readback transaction/stage mismatch tx-12"),
        )
        for name, mutate, reason in cases:
            with self.subTest(name=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                with self.assertRaisesRegex(vault_demo.VaultDemoError, reason):
                    vault_demo.validate_preflight(mutant, self.path)


class SourceScopeRepair05Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        manifest_relative = "verification/HOOK-5B-REVIEW-MANIFEST-03.json"
        self.manifest = json.loads((ROOT / manifest_relative).read_text())
        self.accepted = set(self.manifest["files"])
        self.non_reactive = {
            str(path.relative_to(ROOT)) for path in (ROOT / "protocol" / "src").rglob("*.sol")
            if not str(path.relative_to(ROOT)).startswith("protocol/src/reactive/")
        }
        self.tooling = {
            str(path.relative_to(ROOT)) for pattern in ("*.py", "*.md", "*.txt")
            for path in (ROOT / "tools" / "vault_demo").glob(pattern)
        }
        required = self.accepted | self.non_reactive | self.tooling | {
            str(path.relative_to(ROOT)) for path in (ROOT / "protocol" / "src" / "reactive").rglob("*.sol")
        }
        required.update({
            manifest_relative,
            "protocol/script/VaultDemo.s.sol", "protocol/foundry.toml",
            "protocol/dependencies.lock.json", "protocol/remappings.txt",
            vault_demo.GAS_TEST_SOURCE, vault_demo.NEGATIVE_TEST_SOURCE,
            vault_demo.NEGATIVE_FIXTURE_SOURCE,
        })
        for relative in sorted(required):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, target)
        with mock.patch.object(vault_demo, "ROOT", self.root), mock.patch.object(
            vault_demo, "PROTOCOL", self.root / "protocol"
        ):
            self.baseline_files = vault_demo.Runner.source_hashes()
        self.evidence = {"sources": {
            "root": ".", "files": self.baseline_files,
            "dependencyLockSha256": vault_demo.sha256_file(self.root / "protocol" / "dependencies.lock.json"),
            "postRunHashesMatch": True,
        }}
        self.context = vault_demo.ValidationContext(self.evidence, ROOT / "demo" / "vault" / "evidence.json")
        self.enterContext(mock.patch.object(vault_demo, "ROOT", self.root))
        self.enterContext(mock.patch.object(vault_demo, "PROTOCOL", self.root / "protocol"))

    def test_reactive_changes_are_separate_while_every_hook6_source_stays_bound(self):
        self.assertEqual(len(self.accepted), 47)
        self.assertEqual(len(self.tooling), 4)
        self.assertTrue(self.non_reactive)
        self.context.validate_sources()
        self.assertEqual(
            {str(path.relative_to(self.root)) for path in (self.root / "protocol" / "src" / "reactive").rglob("*.sol")},
            {
                "protocol/src/reactive/EnsembleEpochReactive.sol",
                "protocol/src/reactive/EnsembleReactiveAdapter.sol",
                "protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol",
                "protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol",
                "protocol/src/reactive/types/ReactiveKeeperTypes.sol",
            },
        )

        reactive_addition = self.root / "protocol" / "src" / "reactive" / "UnrelatedReactiveAddition.sol"
        reactive_addition.write_text("// unrelated HOOK-10 source addition\n")
        self.context.validate_sources()
        self.assertFalse(any(relative.startswith("protocol/src/reactive/") for relative in self.baseline_files))
        self.assertNotIn(str(reactive_addition.relative_to(self.root)), vault_demo.Runner.source_hashes())
        reactive_addition.unlink()

        reactive_existing = self.root / "protocol" / "src" / "reactive" / "EnsembleEpochReactive.sol"
        reactive_bytes = reactive_existing.read_bytes()
        reactive_existing.write_bytes(reactive_bytes + b"\n// unrelated HOOK-10 source change\n")
        self.context.validate_sources()
        reactive_existing.write_bytes(reactive_bytes)

        for relative in sorted(self.baseline_files):
            with self.subTest(bound_source_mutation=relative):
                path = self.root / relative
                original = path.read_bytes()
                path.write_bytes(original + b"\n// HOOK-6 source-scope mutation\n")
                with self.assertRaisesRegex(vault_demo.VaultDemoError, "source"):
                    self.context.validate_sources()
                path.write_bytes(original)
                self.context.validate_sources()

        for relative in (
            "protocol/src/UnrelatedNonReactiveAddition.sol",
            "tools/vault_demo/unrelated_addition.py",
        ):
            with self.subTest(unaccepted_addition=relative):
                path = self.root / relative
                path.write_text("// unaccepted HOOK-6 source addition\n")
                with self.assertRaisesRegex(vault_demo.VaultDemoError, "exact current source hash set mismatch"):
                    self.context.validate_sources()
                path.unlink()
                self.context.validate_sources()

    def test_nested_tooling_additions_are_rejected(self):
        for suffix in ("py", "md", "txt"):
            with self.subTest(nested_tooling_addition=suffix):
                path = self.root / "tools" / "vault_demo" / "nested" / "deep" / f"unrelated_addition.{suffix}"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("unaccepted nested HOOK-6 tooling addition\n")
                with self.assertRaisesRegex(vault_demo.VaultDemoError, "exact current source hash set mismatch"):
                    self.context.validate_sources()
                path.unlink()
                self.context.validate_sources()

    def test_tooling_source_symlink_is_rejected_without_reading_its_target(self):
        target = self.root / "outside.py"
        target.write_text("outside source must not be followed\n")
        link = self.root / "tools" / "vault_demo" / "nested" / "source_link.py"
        link.parent.mkdir(parents=True)
        link.symlink_to(target)
        real_sha256 = vault_demo.sha256_file

        def guarded_sha256(path):
            if path in (link, target):
                raise AssertionError("symlink target was read")
            return real_sha256(path)

        with mock.patch.object(vault_demo, "sha256_file", side_effect=guarded_sha256):
            with self.assertRaisesRegex(vault_demo.VaultDemoError, "source symlink rejected"):
                self.context.validate_sources()


class MetadataAuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.input = self.root / "input"
        self.input.mkdir()
        self.evidence_path = self.input / "evidence.json"
        self.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in self.evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                self.evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        if "--jobs" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].extend(["--jobs", "1"])
        if "--quiet" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].append("--quiet")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", self.input / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", self.input / "logs")
        for stream in ("stdout", "stderr"):
            log = self.input / "logs" / f"00-build.{stream}.log"
            log.write_bytes(b"")
            self.evidence["commands"][0][f"{stream}Sha256"] = hashlib.sha256(b"").hexdigest()
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, self.input / filename)
        self.write(self.evidence)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, evidence):
        self.evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")

    def cli(self, command, fresh=None):
        import subprocess
        import sys
        argv = [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), command, "--evidence", str(self.evidence_path)]
        if fresh is not None:
            argv.extend(["--fresh-evidence", str(fresh)])
        return subprocess.run(argv, text=True, capture_output=True, check=False, timeout=180)

    @staticmethod
    def mutations():
        return {
            "process-command": lambda e: e["process"].__setitem__("command", ["anvil", "--host", "0.0.0.0", "--port", "1"]),
            "toolchain": lambda e: e["toolchain"].__setitem__("forge", "unverified-toolchain"),
            "limitations": lambda e: e.__setitem__("limitations", ["production security approved"]),
            "clock-action": lambda e: e["clockActions"][0].__setitem__("requestedTimestamp", e["clockActions"][0]["requestedTimestamp"] + 1),
            "offline-command": lambda e: e["commands"][1]["argv"].remove("--offline"),
            "command-log-link": lambda e: e["commands"][0].__setitem__("stderrSha256", "0" * 64),
        }

    def test_public_verify_rejects_falsified_security_metadata(self):
        for name, mutate in self.mutations().items():
            with self.subTest(name=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                self.write(mutant)
                result = self.cli("verify")
                self.assertNotEqual(result.returncode, 0, result.stdout)

    def test_public_replay_rejects_coordinated_metadata_before_owned_chain(self):
        mutant = copy.deepcopy(self.evidence)
        for mutate in self.mutations().values():
            mutate(mutant)
        self.write(mutant)
        fresh = self.root / "fresh" / "evidence.json"
        result = self.cli("replay", fresh)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse(fresh.parent.exists())

    def test_public_entrypoints_reject_dangling_log_and_simulation_references(self):
        cases = (
            (
                "log-transaction",
                lambda e: e["logs"][0].__setitem__("transactionId", "tx-999999"),
                "log transaction reference mismatch log-0",
            ),
            (
                "simulation-readback",
                lambda e: e["transactions"][12].__setitem__("simulationReadbackId", "read-999999"),
                "simulation readback reference mismatch tx-12",
            ),
        )
        for name, mutate, reason in cases:
            with self.subTest(name=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                self.write(mutant)
                verify = self.cli("verify")
                self.assertNotEqual(verify.returncode, 0, verify.stdout)
                self.assertIn(reason, verify.stderr)
                fresh = self.root / f"fresh-{name}" / "evidence.json"
                replay = self.cli("replay", fresh)
                self.assertNotEqual(replay.returncode, 0, replay.stdout)
                self.assertIn(reason, replay.stderr)
                self.assertFalse(fresh.parent.exists(), "pre-chain rejection created a replay root")

    def test_replay_projection_retains_security_and_semantic_metadata(self):
        fields = (
            "schema", "status", "design", "chain", "scenario", "sources", "artifactBundle",
            "limitations", "clockActions", "summary", "blockEvidenceSha256", "failedSteps",
        )
        for field in fields:
            with self.subTest(field=field):
                mutant = copy.deepcopy(self.evidence)
                mutant[field] = vault_demo._poison_value(mutant[field])
                difference = vault_demo.first_difference(vault_demo._raw_projection(self.evidence), vault_demo._raw_projection(mutant))
                self.assertIsNotNone(difference, field)
        nested_mutations = (
            ("process.command", lambda e: e["process"]["command"].__setitem__(2, "0.0.0.0")),
            ("toolchain", lambda e: e["toolchain"].__setitem__("forge", "unverified-toolchain")),
            ("commands", lambda e: e["commands"][1]["argv"].remove("--offline")),
        )
        for name, mutate in nested_mutations:
            with self.subTest(path=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                self.assertIsNotNone(vault_demo.first_difference(vault_demo._raw_projection(self.evidence), vault_demo._raw_projection(mutant)))


    def test_public_verify_rejects_falsified_port_and_pid_normalization_controls(self):
        for name, mutate in (
            ("port-1", lambda e: e["process"]["command"].__setitem__(4, "1")),
            ("port-65536", lambda e: e["process"]["command"].__setitem__(4, "65536")),
            ("coordinated-pid", lambda e: (e["process"].__setitem__("pid", e["process"]["pid"] + 1), e["process"].__setitem__("processGroup", e["process"]["pid"]))),
        ):
            with self.subTest(name=name):
                mutant = copy.deepcopy(self.evidence)
                mutate(mutant)
                self.write(mutant)
                result = self.cli("verify")
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_public_verify_valid_process_transport_control(self):
        result = self.cli("verify")
        self.assertEqual(result.returncode, 0, result.stderr)


class MutationDriverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.evidence_path = self.root / "evidence.json"
        self.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in self.evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                self.evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        if "--jobs" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].extend(["--jobs", "1"])
        if "--quiet" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].append("--quiet")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", self.root / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", self.root / "logs")
        for stream in ("stdout", "stderr"):
            log = self.root / "logs" / f"00-build.{stream}.log"
            log.write_bytes(b"")
            self.evidence["commands"][0][f"{stream}Sha256"] = hashlib.sha256(b"").hexdigest()
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, self.root / filename)
        self.evidence_path.write_text(json.dumps(self.evidence, indent=2, sort_keys=True) + "\n")

    def tearDown(self):
        self.temp.cleanup()

    def run_cases(self, cases, jobs=1):
        with mock.patch.object(vault_demo, "mutation_cases", return_value=cases):
            return vault_demo.run_mutations(self.evidence_path, jobs=jobs)

    @staticmethod
    def unchanged():
        return vault_demo.MutationCase("unchanged-benign-control", "control", [], "", "accept", lambda mutant, artifacts: None)

    def test_unchanged_control_uses_separate_fresh_output_tree(self):
        report = self.run_cases([self.unchanged()])
        self.assertEqual(report["status"], "success")
        self.assertEqual(report["executedCases"], 1)
        self.assertTrue(report["scratchCleanup"])

    @staticmethod
    def collision_cases():
        def harness_failure(mutant, artifacts):
            raise RuntimeError("intentional first-case failure")
        def schema_mutation(mutant, artifacts):
            mutant["schema"] = "invalid-duplicate-control"
        return [
            vault_demo.MutationCase("duplicate-case", "collision", [], "unused", "reject", harness_failure),
            vault_demo.MutationCase("duplicate-case", "collision", ["$.schema"], "evidence schema mismatch", "reject", schema_mutation),
        ]

    def assert_duplicate_rejected_before_scratch(self, jobs):
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "duplicate mutation case name"):
            self.run_cases(self.collision_cases(), jobs=jobs)
        self.assertFalse((self.root / "mutations").exists())
        self.assertFalse((self.root / "mutation-report.json").exists())

    def test_first_fails_last_passes_collision_is_rejected_serial(self):
        self.assert_duplicate_rejected_before_scratch(jobs=1)

    def test_first_fails_last_passes_collision_is_rejected_forked(self):
        self.assert_duplicate_rejected_before_scratch(jobs=2)

    def test_empty_case_name_is_rejected_before_scratch_or_execution(self):
        case = vault_demo.MutationCase("", "invalid", [], "", "reject", lambda mutant, artifacts: None)
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "empty mutation case name"):
            self.run_cases([case], jobs=2)
        self.assertFalse((self.root / "mutations").exists())
        self.assertFalse((self.root / "mutation-report.json").exists())

    def test_unique_name_harness_failure_stays_failed_and_counts_actual_attempt(self):
        case = self.collision_cases()[0]
        case.name = "unique-benign-failure"
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "mutation regression failed"):
            self.run_cases([case], jobs=1)
        report = json.loads((self.root / "mutation-report.json").read_text())
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["attemptedCases"], 1)
        self.assertEqual(report["executedCases"], 1)
        self.assertFalse(report["cases"][0]["passed"])
        self.assertTrue(report["scratchCleanup"])

    def test_reference_checks_preserve_existing_transaction_oracles(self):
        names = {
            "transaction-012-sender", "transaction-012-recipient", "transaction-012-calldata",
            "transaction-012-expectedStatus", "transaction-012-transactionHash",
        }
        simulation_read_ids = {
            transaction["simulationReadbackId"] for transaction in self.evidence["transactions"]
            if transaction.get("simulationReadbackId") is not None
        }
        for read_id in simulation_read_ids:
            index = int(read_id.split("-")[1])
            names.add(f"readback-{index:03d}-coordinated-raw-decoded")
        cases = [case for case in vault_demo.mutation_cases(self.evidence) if case.name in names]
        self.assertEqual({case.name for case in cases}, names)
        report = self.run_cases(cases, jobs=8)
        self.assertEqual(report["status"], "success")
        for row in report["cases"]:
            self.assertTrue(row["passed"], row)
            self.assertIn(row["expectedReason"], row["verifyError"])
            self.assertIn(row["expectedReason"], row["replayError"])


class FilesystemBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.input = self.root / "input"
        self.input.mkdir()
        self.evidence_path = self.input / "evidence.json"
        self.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in self.evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                self.evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        if "--jobs" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].extend(["--jobs", "1"])
        if "--quiet" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].append("--quiet")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", self.input / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", self.input / "logs")
        for stream in ("stdout", "stderr"):
            log = self.input / "logs" / f"00-build.{stream}.log"
            log.write_bytes(b"")
            self.evidence["commands"][0][f"{stream}Sha256"] = hashlib.sha256(b"").hexdigest()
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, self.input / filename)
        self.write_evidence()

    def tearDown(self):
        self.temp.cleanup()

    def write_evidence(self):
        self.evidence_path.write_text(json.dumps(self.evidence, indent=2, sort_keys=True) + "\n")

    def verify(self, path=None):
        import subprocess
        import sys
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "verify", "--evidence", str(path or self.evidence_path)],
            text=True, capture_output=True, check=False,
        )

    def assert_rejected(self, path=None, reason="path"):
        result = self.verify(path)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(reason, result.stderr)

    def test_artifact_directory_rejects_absolute_path(self):
        external = self.root / "external-absolute"
        shutil.copytree(self.input / "artifacts", external)
        self.evidence["artifactBundle"]["directory"] = str(external)
        self.write_evidence()
        self.assert_rejected(reason="artifact directory")

    def test_artifact_directory_rejects_parent_traversal(self):
        external = self.root / "external-traversal"
        shutil.copytree(self.input / "artifacts", external)
        self.evidence["artifactBundle"]["directory"] = "../external-traversal"
        self.write_evidence()
        self.assert_rejected(reason="artifact directory")

    def test_artifact_parent_symlink_is_rejected(self):
        external = self.root / "external-artifacts"
        (self.input / "artifacts").rename(external)
        (self.input / "artifacts").symlink_to(external, target_is_directory=True)
        self.assert_rejected(reason="symlink")

    def test_artifact_file_symlink_is_rejected(self):
        external = self.root / "external-ForecastValidation.json"
        (self.input / "artifacts" / "ForecastValidation.json").rename(external)
        (self.input / "artifacts" / "ForecastValidation.json").symlink_to(external)
        self.assert_rejected(reason="symlink")

    def test_evidence_symlink_is_rejected(self):
        alias_root = self.root / "alias"
        alias_root.mkdir()
        alias = alias_root / "evidence.json"
        alias.symlink_to(self.evidence_path)
        self.assert_rejected(alias, reason="symlink")

    def test_log_symlink_is_rejected(self):
        external = self.root / "external-gas.log"
        (self.input / "forge-gas-normal.log").rename(external)
        (self.input / "forge-gas-normal.log").symlink_to(external)
        self.assert_rejected(reason="symlink")


class RunnerFilesystemTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.output = self.root / "output"

    def tearDown(self):
        self.temp.cleanup()

    def prepare(self):
        runner = vault_demo.Runner(self.output / "evidence.json")
        with (
            mock.patch.object(vault_demo.Runner, "record_command", return_value=None),
            mock.patch.object(vault_demo.Runner, "capture_forge_gas", return_value=[]),
            mock.patch.object(vault_demo.Runner, "capture_forge_negatives", return_value={}),
        ):
            runner.prepare()
        return runner

    def test_prepare_rejects_artifact_parent_symlink_without_touching_sentinel(self):
        self.output.mkdir()
        external = self.root / "external"
        external.mkdir()
        sentinel = external / "ForecastValidation.json"
        sentinel.write_bytes(b"owned-sentinel")
        (self.output / "artifacts").symlink_to(external, target_is_directory=True)
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "symlink|preexisting"):
            self.prepare()
        self.assertEqual(sentinel.read_bytes(), b"owned-sentinel")

    def test_prepare_rejects_artifact_file_symlink_without_touching_sentinel(self):
        self.output.mkdir()
        (self.output / "artifacts").mkdir()
        sentinel = self.root / "sentinel.json"
        sentinel.write_bytes(b"owned-sentinel")
        (self.output / "artifacts" / "ForecastValidation.json").symlink_to(sentinel)
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "symlink|preexisting"):
            self.prepare()
        self.assertEqual(sentinel.read_bytes(), b"owned-sentinel")

    def test_prepare_rejects_hardlink_and_preexisting_targets(self):
        self.output.mkdir()
        (self.output / "artifacts").mkdir()
        sentinel = self.root / "sentinel.json"
        sentinel.write_bytes(b"owned-sentinel")
        import os
        os.link(sentinel, self.output / "artifacts" / "ForecastValidation.json")
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "preexisting|hardlink"):
            self.prepare()
        self.assertEqual(sentinel.read_bytes(), b"owned-sentinel")

    def test_prepare_benign_fresh_directory_has_safe_owned_outputs(self):
        runner = self.prepare()
        self.assertEqual(len(runner.artifacts), len(vault_demo.ARTIFACT_PATHS))
        self.assertEqual((runner.artifact_dir.stat().st_mode & 0o777), 0o700)
        for path in runner.artifact_dir.glob("*.json"):
            self.assertEqual(path.stat().st_nlink, 1)
            self.assertEqual((path.stat().st_mode & 0o777), 0o600)


class ReplayPathIsolationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def fixture(self, name):
        root = self.root / name
        root.mkdir()
        evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        if "--jobs" not in evidence["commands"][0]["argv"]:
            evidence["commands"][0]["argv"].extend(["--jobs", "1"])
        if "--quiet" not in evidence["commands"][0]["argv"]:
            evidence["commands"][0]["argv"].append("--quiet")
        path = root / "evidence.json"
        path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", root / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", root / "logs")
        for stream in ("stdout", "stderr"):
            log = root / "logs" / f"00-build.{stream}.log"
            log.write_bytes(b"")
            evidence["commands"][0][f"{stream}Sha256"] = hashlib.sha256(b"").hexdigest()
        path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, root / filename)
        return path

    def cli(self, source, fresh):
        import subprocess
        import sys
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "replay", "--evidence", str(source), "--fresh-evidence", str(fresh)],
            text=True, capture_output=True, check=False, timeout=180,
        )

    def assert_rejected_without_side_effects(self, source, fresh):
        original = source.read_bytes()
        result = self.cli(source, fresh)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("replay input/output", result.stderr)
        self.assertEqual(source.read_bytes(), original)
        self.assertFalse((source.parent / "anvil-replay.log").exists())
        self.assertFalse((source.parent / "replay-report.json").exists())

    def test_public_cli_rejects_same_path_before_overwrite_or_process(self):
        source = self.fixture("same")
        self.assert_rejected_without_side_effects(source, source)

    def test_public_cli_rejects_shared_parent_and_nested_artifact_tree(self):
        source = self.fixture("shared")
        self.assert_rejected_without_side_effects(source, source.parent / "replay" / "evidence.json")
        self.assertFalse((source.parent / "replay").exists())

    def test_public_cli_rejects_symlink_alias_before_overwrite_or_process(self):
        source = self.fixture("original")
        fresh_root = self.root / "alias-output"
        fresh_root.mkdir()
        fresh = fresh_root / "evidence.json"
        fresh.symlink_to(source)
        self.assert_rejected_without_side_effects(source, fresh)
        self.assertTrue(fresh.is_symlink())

    def test_public_cli_separate_path_control_preserves_input(self):
        source = self.fixture("separate-input")
        fresh = self.root / "separate-output" / "evidence.json"
        original = source.read_bytes()
        result = self.cli(source, fresh)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(source.read_bytes(), original)
        report = json.loads((fresh.parent / "replay-report.json").read_text())
        self.assertEqual(report["originalEvidenceSha256"], hashlib.sha256(original).hexdigest())


class StrictJsonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.evidence_path = self.root / "evidence.json"
        self.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in self.evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                self.evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        if "--jobs" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].extend(["--jobs", "1"])
        if "--quiet" not in self.evidence["commands"][0]["argv"]:
            self.evidence["commands"][0]["argv"].append("--quiet")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", self.root / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", self.root / "logs")
        for stream in ("stdout", "stderr"):
            log = self.root / "logs" / f"00-build.{stream}.log"
            log.write_bytes(b"")
            self.evidence["commands"][0][f"{stream}Sha256"] = hashlib.sha256(b"").hexdigest()
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, self.root / filename)
        self.write_evidence()

    def tearDown(self):
        self.temp.cleanup()

    def write_evidence(self):
        self.evidence_path.write_text(json.dumps(self.evidence, indent=2, sort_keys=True) + "\n")

    def verify(self):
        import subprocess
        import sys
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "verify", "--evidence", str(self.evidence_path)],
            text=True, capture_output=True, check=False,
        )

    def test_public_verify_rejects_recursive_duplicate_evidence_keys(self):
        original = self.evidence_path.read_text()
        self.evidence_path.write_text(original.replace('"schema":', '"schema": "ambiguous-duplicate", "schema":', 1))
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate JSON key", result.stderr)

    def test_public_verify_rejects_recursive_duplicate_artifact_keys(self):
        path = self.root / "artifacts" / "ForecastValidation.json"
        original = path.read_text()
        self.assertIn('"abi":[', original)
        path.write_text(original.replace('"abi":[', '"abi":[], "abi":[', 1))
        digest = vault_demo.sha256_file(path)
        self.evidence["artifactBundle"]["artifactHashes"]["ForecastValidation"] = digest
        self.evidence["artifacts"]["ForecastValidation"]["sha256"] = digest
        next(item for item in self.evidence["deployments"] if item["name"] == "ForecastValidation")["artifactSha256"] = digest
        next(item for item in self.evidence["runtimes"] if item["name"] == "ForecastValidation")["artifactSha256"] = digest
        self.write_evidence()
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate JSON key", result.stderr)


class ChildEnvironmentTests(unittest.TestCase):
    def test_minimal_allowlist_drops_credentials_tokens_and_rpc_routing(self):
        synthetic = {
            "PATH": "/usr/bin:/bin", "HOME": "/tmp/owned-home", "TMPDIR": "/tmp/owned-tmp",
            "AWS_SECRET_ACCESS_KEY": "synthetic-aws", "GITHUB_TOKEN": "synthetic-github",
            "FOUNDRY_ETH_RPC_URL": "http://127.0.0.1:1", "ETH_RPC_URL": "http://127.0.0.1:2",
            "PRIVATE_KEY": "synthetic-private", "MNEMONIC": "synthetic-mnemonic",
            "UNRELATED_TOKEN": "synthetic-token", "UNRELATED_SETTING": "must-not-propagate",
        }
        with mock.patch.dict(vault_demo.os.environ, synthetic, clear=True):
            cleaned = vault_demo.clean_environment()
        self.assertEqual(cleaned, {"PATH": "/usr/bin:/bin", "HOME": "/tmp/owned-home", "TMPDIR": "/tmp/owned-tmp"})
        self.assertFalse(any("TOKEN" in key or "PRIVATE" in key or "RPC" in key for key in cleaned))


class AbiCanonicalOutputTests(unittest.TestCase):
    def test_function_output_rejects_trailing_bytes(self):
        item = {"type": "function", "name": "value", "inputs": [], "outputs": [{"name": "value", "type": "uint256"}]}
        encoded = vault_demo.abi.encode_parameters(item["outputs"], [7])
        self.assertEqual(vault_demo.abi.decode_output(item, "0x" + encoded.hex()), {"value": 7})
        with self.assertRaisesRegex(ValueError, "canonical ABI output"):
            vault_demo.abi.decode_output(item, "0x" + encoded.hex() + "00")


class PublicEntrypointTests(unittest.TestCase):
    def test_shared_preflight_rejects_wrong_schema(self):
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "schema"):
            vault_demo.validate_preflight({"schema": "wrong"}, ROOT / "demo" / "vault" / "evidence.json")

    def test_public_commands_are_exposed(self):
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "--help"],
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("run", "verify", "replay", "mutate"):
            self.assertIn(command, result.stdout)


class OwnedAnvilLifecycleTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "demo" / "vault").mkdir(parents=True, exist_ok=True)
        self.temp = Path(tempfile.mkdtemp(prefix="lifecycle-", dir=ROOT / "demo" / "vault"))

    def tearDown(self):
        shutil.rmtree(self.temp, ignore_errors=True)

    def test_occupied_port_fails_before_spawning(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
            listener.bind(("127.0.0.1", 0)); listener.listen(1)
            port = listener.getsockname()[1]
            chain = vault_demo.OwnedAnvil(self.temp, "occupied", port=port)
            with self.assertRaisesRegex(vault_demo.VaultDemoError, "occupied"):
                chain.__enter__()
            self.assertIsNone(chain.process)

    def test_normal_exit_reaps_owned_process_group_and_listener(self):
        chain = vault_demo.OwnedAnvil(self.temp, "cleanup")
        with chain:
            self.assertEqual(int(chain.rpc.call("eth_chainId", []), 16), vault_demo.CHAIN_ID)
            self.assertTrue(chain.listener_present())
        self.assertTrue(chain.cleanup["processGroupReaped"])
        self.assertTrue(chain.cleanup["listenerGone"])
        self.assertTrue(chain.cleanup["logClosed"])
        self.assertFalse(chain.listener_present())


class MutationMatrixCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        # Test-first bridge for the pre-repair canonical file; regenerated evidence carries these fields itself.
        for runtime in cls.evidence["runtimes"]:
            if "immutableBindings" not in runtime:
                name = runtime["name"]
                artifact = json.loads((ROOT / "demo" / "vault" / "artifacts" / f"{name}.json").read_text())
                runtime["immutableBindings"] = vault_demo.bind_immutable_spans(
                    name, artifact, cls.evidence["deployments"], runtime["deployment"]["immutableSpans"]
                )

    def test_security_metadata_filesystem_and_parser_matrix_is_complete(self):
        cases = vault_demo.mutation_cases(self.evidence)
        paths = {path for case in cases for path in case.paths}
        for path in ("$.process.command", "$.process.stdout", "$.process.stderr", "$.process.cleanup.returnCode"):
            self.assertIn(path, paths)
        for field in self.evidence["toolchain"]:
            self.assertIn(f"$.toolchain.{field}", paths)
        for index, command in enumerate(self.evidence["commands"]):
            for field in command:
                self.assertIn(f"$.commands[{index}].{field}", paths)
        for index, action in enumerate(self.evidence["clockActions"]):
            for field in action:
                self.assertIn(f"$.clockActions[{index}].{field}", paths)
        for index, _statement in enumerate(self.evidence["limitations"]):
            self.assertIn(f"$.limitations[{index}]", paths)
        categories = {case.category for case in cases}
        for category in (
            "artifact-directory-absolute", "artifact-directory-traversal", "artifact-parent-symlink",
            "artifact-file-symlink", "log-symlink", "duplicate-json-evidence", "duplicate-json-artifact",
            "readback-noncanonical-output", "clock-action-remove", "clock-action-duplicate",
            "command-remove", "command-add", "limitations-remove", "limitations-add", "limitations-reorder",
            "source-remove", "source-root", "source-unknown-key", "source-duplicate-key", "accounts-unlocked",
            "artifact-hash-key-set", "log-id", "log-annotation-schema", "runner-process-port",
            "runner-process-transport", "runner-transport-record", "runner-forge-whole-test-gas",
            "runner-forge-negative-json-gas", "runner-forge-arbitrary-content",
        ):
            self.assertIn(category, categories)

    def test_dangling_annotation_references_have_permanent_prechain_cases(self):
        cases = {case.name: case for case in vault_demo.mutation_cases(self.evidence)}
        expected = {
            "log-000-transaction-reference": (
                "log-transaction-reference", "$.logs[0].transactionId",
                "log transaction reference mismatch log-0",
            ),
            "transaction-012-simulation-readback-reference": (
                "simulation-readback-reference", "$.transactions[12].simulationReadbackId",
                "simulation readback reference mismatch tx-12",
            ),
        }
        for name, (category, path, reason) in expected.items():
            with self.subTest(name=name):
                case = cases[name]
                self.assertEqual(case.category, category)
                self.assertEqual(case.paths, (path,))
                self.assertEqual(case.expected_reason, reason)
                self.assertEqual(case.expectation, "reject")

    def test_oracle_state_support_and_runner_metadata_matrix_is_complete(self):
        cases = vault_demo.mutation_cases(self.evidence)
        paths = {path for case in cases for path in case.paths}
        oracle_stages = ("S16.g2.k1Partial", "S26.g3.k5Partial", "S18.e1.ownerRemoval", "S27.e2.closeRemove")
        oracle_read_ids = set()
        for stage_id in oracle_stages:
            stage = next(item for item in self.evidence["stages"] if item["id"] == stage_id)
            for phase in ("preReads", "postReads"):
                reads = stage["expected"][phase]
                oracle_read_ids.add(reads["slot0"])
                for leg in reads["legs"]:
                    oracle_read_ids.update((leg["positionReadbackId"], leg["growthReadbackId"]))
        for read_id in sorted(oracle_read_ids, key=lambda value: int(value.split("-")[1])):
            index = int(read_id.split("-")[1])
            def leaf_total(value):
                if isinstance(value, dict):
                    return sum(leaf_total(child) for child in value.values())
                if isinstance(value, list):
                    return sum(leaf_total(child) for child in value)
                return 1
            expected_leaves = leaf_total(self.evidence["readbacks"][index]["decoded"])
            generated = [case for case in cases if case.category == "oracle-input-coordinated" and any(path.startswith(f"$.readbacks[{index}].decoded.") for path in case.paths)]
            self.assertEqual(len(generated), expected_leaves, read_id)
            self.assertTrue(all(f"$.readbacks[{index}].rawResult" in case.paths and f"$.readbacks[{index}].expected" in case.paths for case in generated), read_id)
            self.assertTrue(any(case.category == "oracle-block-binding" and f"$.readbacks[{index}].blockTag" in case.paths and f"$.readbacks[{index}].request" in case.paths for case in cases), read_id)
        for stage_id in ("S16.g2.k1Partial", "S26.g3.k5Partial"):
            evidence_logs = [i for i, log in enumerate(self.evidence["logs"]) if log["decoded"]["name"] == "DirectExitEvidence" and next(tx for tx in self.evidence["transactions"] if tx["id"] == log["transactionId"])["stage"] == stage_id]
            self.assertEqual(len(evidence_logs), 1)
            receipt = self.evidence["logs"][evidence_logs[0]]["decoded"]["args"]["receipt"]
            leaf_count = 0
            def count_leaves(value):
                nonlocal leaf_count
                if isinstance(value, dict):
                    for child in value.values():
                        count_leaves(child)
                elif isinstance(value, list):
                    for child in value:
                        count_leaves(child)
                else:
                    leaf_count += 1
            count_leaves(receipt)
            generated = [case for case in cases if case.category == "oracle-receipt-output" and case.name.startswith(stage_id + "-")]
            self.assertEqual(len(generated), leaf_count)
            for token in (0, 1):
                self.assertTrue(any(case.category == "oracle-zero-fee" and case.name == f"{stage_id}-token{token}" for case in cases))
        for index, log in enumerate(self.evidence["logs"]):
            tx = next(item for item in self.evidence["transactions"] if item["id"] == log["transactionId"])
            if tx["stage"] in oracle_stages and log["decoded"]["name"] == "ModifyLiquidity":
                self.assertTrue(any(case.category == "oracle-modify-liquidity" and f"$.logs[{index}].decoded" in case.paths for case in cases))
            if tx["stage"] in ("S16.g2.k1Partial", "S26.g3.k5Partial") and log["decoded"]["name"] == "Transfer":
                args = log["decoded"]["args"]
                is_core_take = args["from"].lower() == next(item["address"] for item in self.evidence["deployments"] if item["name"] == "PoolManager").lower() and args["to"].lower() == next(item["address"] for item in self.evidence["deployments"] if item["name"] == "EnsembleRouter").lower()
                self.assertEqual(any(case.category == "oracle-token-delta" and f"$.logs[{index}].decoded" in case.paths for case in cases), is_core_take, index)
        for stage_id in ("S15.e1.feesSupport", "S25.e2.fees"):
            for kind in ("tick-freeze", "tick-direction", "tick-chain", "tick-boundary"):
                self.assertTrue(any(case.category == kind and case.name.startswith(stage_id) for case in cases), (stage_id, kind))
        inventory_fields = ("generation", "inceptionHash", "cash0", "cash1", "passiveBasket0", "passiveBasket1", "benchmarkShares", "actualRemainderTotal", "syntheticRemainderTotal", "comparatorAvailable")
        for index, read in enumerate(self.evidence["readbacks"]):
            if read["name"].endswith("-inventory"):
                output_key = next(iter(read["decoded"]))
                for field in inventory_fields:
                    self.assertTrue(any(case.category == "vault-inventory" and f"$.readbacks[{index}].decoded.{output_key}.{field}" in case.paths for case in cases), (index, field))
            if read["name"].endswith("-totalSupply"):
                output_key = next(iter(read["decoded"]))
                self.assertTrue(any(case.category == "vault-supply" and f"$.readbacks[{index}].decoded.{output_key}" in case.paths for case in cases), index)
            if read["name"] in ("exitPreflight", "simulation-exit"):
                output_key = next(iter(read["decoded"]))
                self.assertTrue(any(case.category == "vault-transition" and f"$.readbacks[{index}].decoded.{output_key}.comparatorEvidence.transitionApplied" in case.paths for case in cases), index)
            if read["name"] == "retirement":
                self.assertTrue(any(case.category == "vault-closure" and f"$.readbacks[{index}].decoded.exactClosure" in case.paths for case in cases), index)
        for kind in ("support-claim-amount", "support-obligation-recipient", "support-obligation-amount", "support-consumed-id", "support-version", "support-hash", "residual-row", "residual-order", "residual-liquidity", "owner-min-out", "operation-digest"):
            self.assertTrue(any(case.category == kind for case in cases), kind)
        for index, _gas in enumerate(self.evidence["operationGas"]):
            for field in ("label", "mode", "before", "after", "gas", "wholeTestGas", "rawLogSha256", "normalizedRawLogSha256", "testIdentity"):
                self.assertIn(f"$.operationGas[{index}].{field}", paths)
        for index, negative in enumerate(self.evidence["negativeResults"]):
            if negative.get("lane") == "forge-fresh-evm":
                for field in ("label", "calldata", "calldataHash", "revertSelector", "testIdentity", "wholeTestGas", "textLogSha256", "jsonLogSha256", "normalizedTextLogSha256", "normalizedJsonLogSha256"):
                    self.assertIn(f"$.negativeResults[{index}].{field}", paths)
        for category in ("runner-gas-missing-artifact", "runner-negative-missing-artifact", "runner-gas-raw-log", "runner-negative-raw-log"):
            self.assertTrue(any(case.category == category for case in cases), category)
        for index, _stage in enumerate(self.evidence["stages"]):
            self.assertIn(f"$.stages[{index}].dependencies", paths)
        for key in self.evidence["summary"]:
            self.assertIn(f"$.summary.{key}", paths)
        for path in ("$.process.owned", "$.process.pid", "$.process.processGroup", "$.process.cleanup.processGroupReaped", "$.process.cleanup.listenerGone", "$.process.cleanup.logClosed", "$.replay.comparisonCounts", "$.replay.rejectionPhase"):
            self.assertIn(path, paths)

    def test_block_log_artifact_and_immutable_matrix_is_complete(self):
        cases = vault_demo.mutation_cases(self.evidence)
        paths = {path for case in cases for path in case.paths}
        for index, block in enumerate(self.evidence["blocks"]):
            for field in ("hash", "parentHash", "number", "timestamp", "transactions"):
                self.assertIn(f"$.blocks[{index}].{field}", paths)
            if not block["transactions"]:
                self.assertTrue(any(case.category == "block-remove-empty" and case.name.endswith(f"-{index}") for case in cases))
        for index, _log in enumerate(self.evidence["logs"]):
            for field in ("address", "topics[0]", "data", "logIndex"):
                self.assertIn(f"$.logs[{index}].raw.{field}", paths)
            self.assertIn(f"$.logs[{index}].decoded", paths)
            self.assertTrue(any(case.category == "log-coordinated" and f"$.logs[{index}].raw" in case.paths and f"$.logs[{index}].decoded" in case.paths for case in cases))
        for index, receipt in enumerate(self.evidence["receipts"]):
            if receipt["raw"]["logs"]:
                for operation in ("duplicate", "omit"):
                    self.assertTrue(any(case.category == f"log-{operation}" and case.name.endswith(f"-{index}") for case in cases))
            if len(receipt["raw"]["logs"]) > 1:
                self.assertTrue(any(case.category == "log-order" and case.name.endswith(f"-{index}") for case in cases))
        for name, metadata in self.evidence["artifacts"].items():
            for field in ("abiSha256", "creationBytecodeSha256", "deployedBytecodeSha256"):
                self.assertIn(f"$.artifacts.{name}.{field}", paths)
            self.assertIn(f"$.artifactBundle.artifactHashes.{name}", paths)
            for kind in ("creationLinkReferences", "runtimeLinkReferences"):
                for source, library_spans in metadata[kind].items():
                    for library, spans in library_spans.items():
                        for span_index, _span in enumerate(spans):
                            self.assertIn(f"$.artifacts.{name}.{kind}.{source}.{library}[{span_index}].start", paths)
        for source in self.evidence["sources"]["files"]:
            self.assertIn(f"$.sources.files.{source}", paths)
        for field in ("salt", "factory", "initCodeHash", "predictedAddress", "permissionBits", "factoryCode"):
            self.assertIn(f"$.deployments[11].create2.{field}", paths)
        for index, runtime in enumerate(self.evidence["runtimes"]):
            for operation in ("outside-byte", "undeclared-span", "deployment-final", "coordinated-runtime"):
                self.assertTrue(any(case.category == f"immutable-{operation}" and case.name.endswith(f"-{runtime['name']}") for case in cases), (operation, runtime["name"]))
            self.assertEqual(len(runtime.get("immutableBindings", [])), len(runtime["deployment"]["immutableSpans"]), runtime["name"])
            for span_index, _span in enumerate(runtime["deployment"]["immutableSpans"]):
                for operation in ("ast", "start", "length", "missing-span", "value", "hash", "inside-byte"):
                    self.assertTrue(any(case.category == f"immutable-{operation}" and case.name.endswith(f"-{runtime['name']}-{span_index}") for case in cases), (operation, runtime["name"], span_index))
                for operation in ("binding-source", "binding-expected-value", "binding-expected-hash", "binding-actual-value", "binding-actual-hash"):
                    self.assertTrue(any(case.category == f"immutable-{operation}" and case.name.endswith(f"-{runtime['name']}-{span_index}") for case in cases), (operation, runtime["name"], span_index))

    def test_every_immutable_inside_byte_case_coordinates_both_phases_and_raw_readbacks(self):
        artifacts = ROOT / "demo" / "vault" / "artifacts"
        cases = [case for case in vault_demo.mutation_cases(self.evidence) if case.category == "immutable-inside-byte"]
        self.assertEqual(len(cases), sum(len(runtime["deployment"]["immutableSpans"]) for runtime in self.evidence["runtimes"]))
        for case in cases:
            runtime_name = case.name.removeprefix("immutable-inside-byte-").rsplit("-", 1)[0]
            original = next(runtime for runtime in self.evidence["runtimes"] if runtime["name"] == runtime_name)
            mutant = copy.deepcopy(self.evidence)
            case.apply(mutant, artifacts)
            runtime = next(item for item in mutant["runtimes"] if item["name"] == runtime_name)
            deployment = next(item for item in mutant["deployments"] if item["name"] == runtime_name)
            original_deployment = next(item for item in self.evidence["deployments"] if item["name"] == runtime_name)
            self.assertEqual(deployment["constructorArgs"], original_deployment["constructorArgs"], case.name)
            for phase in ("deployment", "final"):
                record = runtime[phase]
                before = original[phase]
                self.assertNotEqual(record["runtimeCode"], before["runtimeCode"], case.name)
                read = next(item for item in mutant["readbacks"] if item["id"] == record["readbackId"])
                self.assertEqual(read["rawResult"], record["runtimeCode"], case.name)
                self.assertEqual(read["decoded"]["sha256"], record["runtimeSha256"], case.name)
                self.assertEqual(read["expected"], read["decoded"], case.name)
            self.assertEqual(runtime["expectedImmutableSpans"], runtime["deployment"]["immutableSpans"], case.name)

    def test_rebuild_negative_cases_reach_current_artifact_comparison(self):
        evidence_path = ROOT / "demo" / "vault" / "evidence.json"
        cases = [case for case in vault_demo.mutation_cases(self.evidence) if case.category == "rebuild-normalization-negative"]
        self.assertEqual(len(cases), 8 * len(self.evidence["artifacts"]))
        for case in cases:
            mutant = copy.deepcopy(self.evidence)
            for relative in mutant["sources"]["files"]:
                if relative.startswith("tools/vault_demo/"):
                    mutant["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
            if "--jobs" not in mutant["commands"][0]["argv"]:
                mutant["commands"][0]["argv"].extend(["--jobs", "1"])
            if "--quiet" not in mutant["commands"][0]["argv"]:
                mutant["commands"][0]["argv"].append("--quiet")
            for stream in ("stdout", "stderr"):
                mutant["commands"][0][f"{stream}Sha256"] = hashlib.sha256(b"").hexdigest()
            with tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault") as temp:
                artifact_dir = Path(temp) / "artifacts"
                shutil.copytree(evidence_path.parent / "artifacts", artifact_dir)
                shutil.copytree(evidence_path.parent / "logs", Path(temp) / "logs")
                for stream in ("stdout", "stderr"):
                    (Path(temp) / "logs" / f"00-build.{stream}.log").write_bytes(b"")
                for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
                    shutil.copyfile(evidence_path.parent / filename, Path(temp) / filename)
                try:
                    case.apply(mutant, artifact_dir)
                except Exception as exc:
                    self.fail(f"{case.name} raised a mutation harness error: {exc}")
                with self.assertRaisesRegex(vault_demo.VaultDemoError, case.expected_reason, msg=case.name):
                    vault_demo.validate_preflight(mutant, Path(temp) / "evidence.json")

    def test_library_removal_cases_reach_their_deployment_binding_oracle(self):
        evidence_path = ROOT / "demo" / "vault" / "evidence.json"
        cases = [
            case for case in vault_demo.mutation_cases(self.evidence)
            if case.category in {"library-remove-transaction", "library-remove-receipt"}
        ]
        self.assertEqual(len(cases), 12)
        for case in cases:
            with self.subTest(case=case.name):
                mutant = copy.deepcopy(self.evidence)
                for relative in mutant["sources"]["files"]:
                    if relative.startswith("tools/vault_demo/"):
                        mutant["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
                case.apply(mutant, evidence_path.parent / "artifacts")
                with self.assertRaisesRegex(vault_demo.VaultDemoError, case.expected_reason):
                    vault_demo.validate_preflight(mutant, evidence_path)

    def test_name_library_runtime_and_creation_matrix_is_complete(self):
        cases = vault_demo.mutation_cases(self.evidence)
        names = set(self.evidence["artifactBundle"]["names"])
        libraries = {item["name"] for item in self.evidence["libraries"]}
        for name in names:
            for operation in ("remove", "duplicate", "rename", "add"):
                self.assertTrue(any(case.category == f"runtime-{operation}" and case.name.endswith(f"-{name}") for case in cases), (operation, name))
                self.assertTrue(any(case.category == f"artifact-name-{operation}" and case.name.endswith(f"-{name}") for case in cases), (operation, name))
            for kind in ("creation-bytecode", "runtime-bytecode", "link-references", "immutable-references", "abi", "metadata", "raw-metadata", "method-identifiers"):
                self.assertTrue(any(case.category == "rebuild-normalization-negative" and case.name == f"rebuild-{kind}-{name}" for case in cases), (kind, name))
            partners = [case for case in cases if case.category == "runtime-complete-payload-swap" and case.name.startswith(f"{name}-to-")]
            self.assertEqual(len(partners), len(names) - 1)
        for name in libraries:
            for operation in ("remove", "duplicate", "rename", "add"):
                self.assertTrue(any(case.category == f"library-name-{operation}" and case.name.endswith(f"-{name}") for case in cases), (operation, name))
            for evidence_kind in ("record", "stage", "transaction", "receipt", "runtime", "consumer-link", "multi-record"):
                self.assertTrue(any(case.category == f"library-remove-{evidence_kind}" and case.name.endswith(f"-{name}") for case in cases), (evidence_kind, name))
            for swap in ("address", "stage", "transaction", "receipt", "coordinated-consumer"):
                self.assertTrue(any(case.category == f"library-swap-{swap}" and case.name.endswith(f"-{name}") for case in cases), (swap, name))
        creation_names = {"EnsembleRouter", "EnsembleVault", "EnsembleHook", "EnsembleScoring", "DirectExitLegacy", "LocalVaultClaimSource", "LocalVaultStateReader"}
        for name in creation_names:
            for kind in ("transaction", "receipt-address", "creation-input", "constructor-args", "creation-hash", "link-count", "artifact-rehash-relabel"):
                self.assertTrue(any(case.category == f"creation-{kind}" and case.name.endswith(f"-{name}") for case in cases), (kind, name))

    def test_vault_field_cases_mutate_their_named_field(self):
        cases = vault_demo.mutation_cases(self.evidence)
        read_index = next(i for i, item in enumerate(self.evidence["readbacks"]) if item["name"].endswith("-inventory"))
        artifacts = ROOT / "demo" / "vault" / "artifacts"
        mutants = []
        for field in ("generation", "cash0"):
            case = next(item for item in cases if item.category == "vault-inventory" and item.name == f"vault-inventory-{read_index}-{field}")
            mutant = copy.deepcopy(self.evidence)
            case.apply(mutant, artifacts)
            mutants.append(mutant)
        self.assertNotEqual(mutants[0]["readbacks"][read_index]["rawResult"], mutants[1]["readbacks"][read_index]["rawResult"])
        self.assertNotEqual(mutants[0]["readbacks"][read_index]["decoded"]["snapshot"]["generation"], self.evidence["readbacks"][read_index]["decoded"]["snapshot"]["generation"])
        self.assertEqual(mutants[0]["readbacks"][read_index]["decoded"]["snapshot"]["cash0"], self.evidence["readbacks"][read_index]["decoded"]["snapshot"]["cash0"])
        self.assertNotEqual(mutants[1]["readbacks"][read_index]["decoded"]["snapshot"]["cash0"], self.evidence["readbacks"][read_index]["decoded"]["snapshot"]["cash0"])

    def test_coordinated_log_cases_encode_scalar_leaves_without_harness_errors(self):
        cases = [case for case in vault_demo.mutation_cases(self.evidence) if case.category == "log-coordinated"]
        self.assertEqual(len(cases), len(self.evidence["logs"]))
        artifacts = ROOT / "demo" / "vault" / "artifacts"
        for index in (2, 24, 34, 96, 137):
            case = next(item for item in cases if item.name == f"log-{index:03d}-coordinated")
            mutant = copy.deepcopy(self.evidence)
            case.apply(mutant, artifacts)
            log = mutant["logs"][index]
            self.assertNotEqual(log["raw"], self.evidence["logs"][index]["raw"])
            self.assertNotEqual(log["decoded"], self.evidence["logs"][index]["decoded"])
            receipt = next(item for item in mutant["receipts"] if item["id"] == log["receiptId"])
            raw_log = next(item for item in receipt["raw"]["logs"] if item["logIndex"] == log["raw"]["logIndex"])
            self.assertEqual(raw_log["data"], log["raw"]["data"])
            self.assertEqual(raw_log["topics"], log["raw"]["topics"])

    def test_rounding_invisible_oracle_input_mutations_fail_preflight(self):
        cases = vault_demo.mutation_cases(self.evidence)
        evidence_path = ROOT / "demo" / "vault" / "evidence.json"
        for name in (
            "oracle-input-coordinated-read-348-feeGrowthInside0LastX128",
            "oracle-input-coordinated-read-671-feeGrowthInside0X128",
        ):
            case = next(item for item in cases if item.name == name)
            mutant = copy.deepcopy(self.evidence)
            case.apply(mutant, evidence_path.parent / "artifacts")
            with self.assertRaisesRegex(vault_demo.VaultDemoError, "raw oracle input hash mismatch"):
                vault_demo.validate_preflight(mutant, evidence_path)

    def test_report_executes_every_generated_case_without_skips(self):
        report = json.loads((ROOT / "demo" / "vault" / "mutation-report.json").read_text())
        generated = vault_demo.mutation_cases(self.evidence)
        self.assertEqual(report["status"], "success")
        self.assertEqual(report["baselineEvidenceSha256"], vault_demo.sha256_file(ROOT / "demo" / "vault" / "evidence.json"))
        self.assertTrue(report["scratchCleanup"])
        expected_categories = {}
        for case in generated:
            expected_categories[case.category] = expected_categories.get(case.category, 0) + 1
        self.assertEqual(report["categoryCounts"], expected_categories)
        self.assertEqual(report["generatedCases"], len(generated))
        self.assertEqual(report["executedCases"], len(generated))
        self.assertEqual(report["skippedCases"], 0)
        self.assertEqual(len(report["cases"]), len(generated))
        self.assertTrue(all(case["passed"] for case in report["cases"]))
        self.assertEqual([case["name"] for case in report["cases"]], [case.name for case in generated])
        for case in report["cases"]:
            self.assertIn("expectedReason", case)
            self.assertIn("paths", case)
            self.assertIn("evidenceSha256", case)
            self.assertIn("artifactBundleSha256", case)
            if case["rejectionPhase"] == "PRE_OWNED_CHAIN":
                self.assertNotEqual(case["verifyExit"], 0)
                self.assertNotEqual(case["replayExit"], 0)
                self.assertFalse(case["ownedChainStarted"])
                self.assertIn(case["expectedReason"], case["verifyError"])
                self.assertIn(case["expectedReason"], case["replayError"])

        controls = {case["name"]: case for case in report["cases"] if case["category"] == "control"}
        self.assertEqual(set(controls), {"unchanged-benign-control", "chain-coherent-raw-plus-decoded-postchain", "wall-clock-only-benign-control"})
        self.assertEqual((controls["unchanged-benign-control"]["verifyExit"], controls["unchanged-benign-control"]["replayExit"]), (0, 0))
        self.assertEqual((controls["wall-clock-only-benign-control"]["verifyExit"], controls["wall-clock-only-benign-control"]["replayExit"]), (0, 0))
        self.assertEqual(controls["chain-coherent-raw-plus-decoded-postchain"]["verifyExit"], 0)
        self.assertNotEqual(controls["chain-coherent-raw-plus-decoded-postchain"]["replayExit"], 0)
        self.assertEqual(controls["chain-coherent-raw-plus-decoded-postchain"]["rejectionPhase"], "POST_OWNED_CHAIN")
        self.assertTrue(all(controls["chain-coherent-raw-plus-decoded-postchain"]["ownedProcessCleanup"].get(key) is True for key in ("processGroupReaped", "listenerGone", "logClosed")))

    def test_every_transaction_receipt_and_readback_field_has_a_case(self):
        cases = vault_demo.mutation_cases(self.evidence)
        paths = {path for case in cases for path in case.paths}
        transaction_fields = (
            "transactionHash", "rawTransaction.input", "sender", "recipient",
            "nonce", "selector", "calldata", "value", "expectedStatus",
        )
        receipt_fields = (
            "status", "gasUsed", "cumulativeGasUsed", "effectiveGasPrice",
            "contractAddress", "logsBloom", "blockNumber", "blockHash",
            "transactionHash", "transactionIndex", "from", "to", "type",
        )
        readback_fields = (
            "blockTag", "blockHash", "request", "rawResult", "rawError",
            "decoded", "expected",
        )
        for index, _ in enumerate(self.evidence["transactions"]):
            for field in transaction_fields:
                self.assertIn(f"$.transactions[{index}].{field}", paths)
        for index, _ in enumerate(self.evidence["receipts"]):
            for field in receipt_fields:
                self.assertIn(f"$.receipts[{index}].raw.{field}", paths)
        for index, _ in enumerate(self.evidence["readbacks"]):
            for field in readback_fields:
                self.assertIn(f"$.readbacks[{index}].{field}", paths)
            coordinated = [case for case in cases if case.category == "readback-coordinated" and f"$.readbacks[{index}].rawResult" in case.paths]
            self.assertEqual(len(coordinated), 1)
            self.assertIn(f"$.readbacks[{index}].decoded", coordinated[0].paths)


class MutationProcessGroupRepair02Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def command(self, seconds):
        import sys
        grandchild = "import os,sys,time,pathlib; pathlib.Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(float(sys.argv[2]))"
        parent = (
            "import os,subprocess,sys,time,pathlib; "
            "p=subprocess.Popen([sys.executable,'-c'," + repr(grandchild) + ",sys.argv[2],sys.argv[3]]); "
            "pathlib.Path(sys.argv[1]).write_text(str(os.getpid())); p.wait()"
        )
        return [
            sys.executable, "-c", parent, str(self.root / "child.pid"),
            str(self.root / "grandchild.pid"), str(seconds),
        ]

    def assert_gone(self, pid):
        import os
        import time
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.05)
        self.fail(f"process {pid} survived owned-group cleanup")

    def test_forced_post_start_timeout_reaps_child_and_grandchild(self):
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "timed out"):
            vault_demo._run_mutation_cli(self.command(60), timeout=1)
        child = int((self.root / "child.pid").read_text())
        grandchild = int((self.root / "grandchild.pid").read_text())
        self.assert_gone(child)
        self.assert_gone(grandchild)

    def test_normal_child_and_grandchild_control_exits_without_survivors(self):
        stdout, stderr, returncode = vault_demo._run_mutation_cli(self.command(0.1), timeout=10)
        self.assertEqual((stdout, stderr, returncode), ("", "", 0))
        self.assert_gone(int((self.root / "child.pid").read_text()))
        self.assert_gone(int((self.root / "grandchild.pid").read_text()))

    def test_separate_session_descendant_pipe_inheritance_preserves_timeout_and_bystander(self):
        import json
        import os
        import signal
        import subprocess
        import sys

        child = "import time\nwhile True: time.sleep(1)\n"
        parent = (
            "import json,os,pathlib,subprocess,sys,time\n"
            "p=subprocess.Popen([sys.executable,'-c'," + repr(child) + "],start_new_session=True)\n"
            "pathlib.Path(sys.argv[1]).write_text(json.dumps({"
            "'pid':p.pid,'pgid':os.getpgid(p.pid),'session':os.getsid(p.pid),'executable':sys.executable}))\n"
            "while True: time.sleep(1)\n"
        )
        identity_path = self.root / "separate-session-child.json"
        command = [sys.executable, "-c", parent, str(identity_path)]
        bystander = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
        )

        def stop_bystander():
            if bystander.poll() is None:
                bystander.terminate()
                try:
                    bystander.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    bystander.kill()
                    bystander.wait(timeout=10)

        def stop_recorded_child():
            if not identity_path.exists():
                return
            record = json.loads(identity_path.read_text())
            current = subprocess.run(
                ["ps", "-p", str(record["pid"]), "-o", "pid=,pgid=,sess=,comm="],
                text=True, capture_output=True, timeout=10,
            ).stdout.strip().split(None, 3)
            if len(current) != 4 or tuple(map(int, current[:3])) != (
                record["pid"], record["pgid"], record["session"]
            ):
                return
            try:
                if not Path(current[3]).samefile(record["executable"]):
                    return
            except OSError:
                return
            try:
                os.killpg(record["pgid"], signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

        self.addCleanup(stop_bystander)
        self.addCleanup(stop_recorded_child)
        real_popen = subprocess.Popen
        created = []

        def capture_popen(*args, **kwargs):
            process = real_popen(*args, **kwargs)
            created.append(process)
            return process

        with mock.patch.object(vault_demo.subprocess, "Popen", capture_popen):
            with self.assertRaises(vault_demo.VaultDemoError) as caught:
                vault_demo._run_mutation_cli(command, timeout=1)
        self.assertEqual(str(caught.exception), "mutation CLI timed out; owned process group terminated")
        self.assertIsInstance(caught.exception.__cause__, subprocess.TimeoutExpired)
        record = json.loads(identity_path.read_text())
        self.assertEqual(record["pgid"], record["pid"])
        self.assertEqual(record["session"], record["pid"])
        self.assert_gone(record["pid"])
        self.assertIsNone(bystander.poll(), "unrelated bystander was signaled")
        self.assertIsNotNone(created[0].returncode, "CLI process was not reaped")
        self.assertTrue(created[0].stdout.closed)
        self.assertTrue(created[0].stderr.closed)

    def test_failed_group_reinspection_does_not_abort_other_authenticated_groups(self):
        import signal
        first = {
            "pid": 41001, "ppid": 42001, "pgid": 41001, "session": 41001,
            "started": "Wed Dec  2 12:00:00 2026", "command": "/tmp/owned-first",
        }
        second = {
            "pid": 41002, "ppid": 42001, "pgid": 41002, "session": 41002,
            "started": "Wed Dec  2 12:00:00 2026", "command": "/tmp/owned-second",
        }
        signals = []
        tables = [
            vault_demo.VaultDemoError("synthetic descendant re-inspection failure"),
            [second], [], [],
        ]
        with mock.patch.object(vault_demo, "_process_table", side_effect=tables):
            with mock.patch.object(
                vault_demo.os, "killpg",
                side_effect=lambda pgid, sig: signals.append((pgid, sig)),
            ):
                vault_demo._terminate_tracked_descendant_groups([first, second], 42001)
        self.assertEqual(signals, [(41002, signal.SIGTERM)])


class RealReplayTimeoutRepair03Tests(unittest.TestCase):
    def setUp(self):
        import sys
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)
        self.input = self.root / "input"
        self.input.mkdir()
        self.evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in self.evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                self.evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        (self.input / "evidence.json").write_text(json.dumps(self.evidence, indent=2, sort_keys=True) + "\n")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", self.input / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", self.input / "logs")
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, self.input / filename)
        self.identity_path = self.root / "anvil-identity.json"
        self.release_path = self.root / "release"
        self.fresh = self.root / "fresh" / "evidence.json"
        self.wrapper = self.root / "public_replay_driver.py"
        self.wrapper.write_text('''import importlib.util
import json
import os
from pathlib import Path
import sys
import time
module_path, source, fresh, identity, release, mode = sys.argv[1:]
spec = importlib.util.spec_from_file_location("owned_public_replay", module_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
original_enter = module.OwnedAnvil.__enter__
def recorded_enter(chain):
    result = original_enter(chain)
    record = {
        "pid": chain.process.pid,
        "processGroup": os.getpgid(chain.process.pid),
        "session": os.getsid(chain.process.pid),
        "port": chain.port,
        "cliPid": os.getpid(),
        "cliProcessGroup": os.getpgrp(),
        "cliSession": os.getsid(os.getpid()),
        "cliExecutable": sys.executable,
        "executable": chain.command[0],
    }
    temporary = Path(identity + ".tmp")
    temporary.write_text(json.dumps(record))
    temporary.replace(identity)
    if mode == "timeout":
        deadline = time.monotonic() + 120
        while not Path(release).exists():
            if time.monotonic() >= deadline:
                raise RuntimeError("test release barrier timed out")
            time.sleep(0.05)
    return result
module.OwnedAnvil.__enter__ = recorded_enter
raise SystemExit(module.main(["replay", "--evidence", source, "--fresh-evidence", fresh]))
''')
        self.addCleanup(self.cleanup_recorded_anvil)
        self.addCleanup(self.cleanup_recorded_cli)

    def tearDown(self):
        self.cleanup_recorded_cli()
        self.cleanup_recorded_anvil()
        self.temp.cleanup()

    def command(self, mode):
        import sys
        return [
            sys.executable, str(self.wrapper), str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"),
            str(self.input / "evidence.json"), str(self.fresh), str(self.identity_path),
            str(self.release_path), mode,
        ]

    def identity(self):
        return json.loads(self.identity_path.read_text())

    def cleanup_recorded_anvil(self):
        import os
        import signal
        import subprocess
        import time
        if not self.identity_path.exists():
            return
        record = self.identity()
        current = subprocess.run(
            ["ps", "-p", str(record["pid"]), "-o", "pid=,pgid=,comm="],
            text=True, capture_output=True, timeout=10,
        ).stdout.strip()
        if not current or "anvil" not in current:
            return
        fields = current.split(None, 2)
        if len(fields) != 3 or int(fields[1]) != record["processGroup"] or not Path(fields[2]).samefile(record["executable"]):
            return
        try:
            os.killpg(record["processGroup"], signal.SIGTERM)
        except ProcessLookupError:
            return
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            try:
                os.kill(record["pid"], 0)
            except ProcessLookupError:
                return
            time.sleep(0.05)
        try:
            os.killpg(record["processGroup"], signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass

    def cleanup_recorded_cli(self):
        import os
        import signal
        import subprocess
        import time
        if not self.identity_path.exists():
            return
        record = self.identity()
        current = subprocess.run(
            ["ps", "-p", str(record["cliPid"]), "-o", "pid=,pgid=,sess=,comm="],
            text=True, capture_output=True, timeout=10,
        ).stdout.strip()
        if not current:
            return
        fields = current.split(None, 3)
        if len(fields) != 4:
            return
        if (int(fields[0]), int(fields[1]), int(fields[2])) != (
            record["cliPid"], record["cliProcessGroup"], record["cliSession"]
        ):
            return
        try:
            if not Path(fields[3]).samefile(record["cliExecutable"]):
                return
        except OSError:
            return
        try:
            os.killpg(record["cliProcessGroup"], signal.SIGTERM)
        except ProcessLookupError:
            return
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            try:
                os.kill(record["cliPid"], 0)
            except ProcessLookupError:
                return
            time.sleep(0.05)
        try:
            os.killpg(record["cliProcessGroup"], signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass

    def assert_process_identity_gone(self, pid, process_group, session, label):
        import subprocess
        import time
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            result = subprocess.run(
                ["ps", "-axo", "pid=,pgid=,sess="],
                text=True, capture_output=True, timeout=10, check=True,
            )
            survivors = []
            for line in result.stdout.splitlines():
                fields = line.split()
                if len(fields) != 3:
                    continue
                actual_pid, actual_group, actual_session = (int(value) for value in fields)
                if pid == actual_pid or process_group == actual_group or session == actual_session:
                    survivors.append((actual_pid, actual_group, actual_session))
            if not survivors:
                return
            time.sleep(0.05)
        self.fail(f"{label} PID/PGID/session survived owned cleanup: {survivors}")

    def assert_recorded_anvil_gone(self, record):
        self.assertGreater(record["pid"], 1)
        self.assertEqual(record["processGroup"], record["pid"])
        self.assertEqual(record["session"], record["pid"])
        self.assertNotEqual(record["processGroup"], record["cliProcessGroup"])
        self.assert_process_identity_gone(
            record["pid"], record["processGroup"], record["session"], "recorded Anvil"
        )
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            self.assertNotEqual(sock.connect_ex(("127.0.0.1", record["port"])), 0, "recorded Anvil listener survived")

    def test_forced_timeout_after_real_public_replay_readiness_reaps_separate_anvil_group(self):
        import subprocess
        import time
        real_communicate = subprocess.Popen.communicate
        triggered = False

        def force_post_readiness_timeout(process, input=None, timeout=0.0):
            nonlocal triggered
            if triggered:
                return real_communicate(process, input=input, timeout=timeout)
            triggered = True
            deadline = time.monotonic() + 180
            while not self.identity_path.exists():
                if time.monotonic() >= deadline:
                    self.fail("public replay did not reach real Anvil readiness")
                try:
                    return real_communicate(process, input=input, timeout=0.1)
                except subprocess.TimeoutExpired:
                    if process.poll() is not None:
                        return real_communicate(process, input=input, timeout=0)
            raise subprocess.TimeoutExpired(process.args, timeout)

        with mock.patch.object(subprocess.Popen, "communicate", force_post_readiness_timeout):
            with self.assertRaisesRegex(vault_demo.VaultDemoError, "mutation CLI timed out"):
                vault_demo._run_mutation_cli(self.command("timeout"), timeout=180)
        self.assert_recorded_anvil_gone(self.identity())

    def test_descendant_inspection_failure_after_real_readiness_still_reaps_cli_and_anvil(self):
        import subprocess
        import time
        real_communicate = subprocess.Popen.communicate
        triggered = False

        def force_post_readiness_timeout(process, input=None, timeout=0.0):
            nonlocal triggered
            if triggered:
                return real_communicate(process, input=input, timeout=timeout)
            triggered = True
            deadline = time.monotonic() + 180
            while not self.identity_path.exists():
                if time.monotonic() >= deadline:
                    self.fail("public replay did not reach real Anvil readiness")
                try:
                    return real_communicate(process, input=input, timeout=0.1)
                except subprocess.TimeoutExpired:
                    if process.poll() is not None:
                        return real_communicate(process, input=input, timeout=0)
            raise subprocess.TimeoutExpired(process.args, timeout)

        with mock.patch.object(subprocess.Popen, "communicate", force_post_readiness_timeout):
            with mock.patch.object(
                vault_demo, "_process_table",
                side_effect=vault_demo.VaultDemoError("synthetic descendant process inspection failure"),
            ):
                with self.assertRaises(vault_demo.VaultDemoError) as caught:
                    vault_demo._run_mutation_cli(self.command("timeout"), timeout=180)
        record = self.identity()
        self.assertGreater(record["cliPid"], 1)
        self.assertEqual(record["cliProcessGroup"], record["cliPid"])
        self.assertEqual(record["cliSession"], record["cliPid"])
        self.assert_process_identity_gone(
            record["cliPid"], record["cliProcessGroup"], record["cliSession"], "recorded CLI"
        )
        self.assert_recorded_anvil_gone(record)
        self.assertIn("mutation CLI timed out", str(caught.exception))

    def test_descendant_reinspection_failure_after_real_readiness_preserves_timeout_and_reaps_owned_groups(self):
        import subprocess
        import time
        real_communicate = subprocess.Popen.communicate
        real_table = vault_demo._process_table
        triggered = False
        process_table_calls = 0

        def force_post_readiness_timeout(process, input=None, timeout=0.0):
            nonlocal triggered
            if triggered:
                return real_communicate(process, input=input, timeout=timeout)
            triggered = True
            deadline = time.monotonic() + 180
            while not self.identity_path.exists():
                if time.monotonic() >= deadline:
                    self.fail("public replay did not reach real Anvil readiness")
                try:
                    return real_communicate(process, input=input, timeout=0.1)
                except subprocess.TimeoutExpired:
                    if process.poll() is not None:
                        return real_communicate(process, input=input, timeout=0)
            raise subprocess.TimeoutExpired(process.args, timeout)

        def fail_second_process_table():
            nonlocal process_table_calls
            process_table_calls += 1
            if process_table_calls == 1:
                return real_table()
            raise vault_demo.VaultDemoError("synthetic descendant re-inspection failure")

        with mock.patch.object(subprocess.Popen, "communicate", force_post_readiness_timeout):
            with mock.patch.object(vault_demo, "_process_table", side_effect=fail_second_process_table):
                with self.assertRaises(vault_demo.VaultDemoError) as caught:
                    vault_demo._run_mutation_cli(self.command("timeout"), timeout=180)
        self.assertEqual(str(caught.exception), "mutation CLI timed out; owned process group terminated")
        self.assertEqual(process_table_calls, 2)
        record = self.identity()
        self.assertGreater(record["cliPid"], 1)
        self.assertEqual(record["cliProcessGroup"], record["cliPid"])
        self.assertEqual(record["cliSession"], record["cliPid"])
        self.assert_process_identity_gone(
            record["cliPid"], record["cliProcessGroup"], record["cliSession"], "recorded CLI"
        )
        self.assert_recorded_anvil_gone(record)

    def test_real_public_replay_normal_completion_has_no_survivors(self):
        stdout, stderr, returncode = vault_demo._run_mutation_cli(self.command("normal"), timeout=600)
        self.assertEqual(returncode, 0, stdout + stderr)
        report = json.loads((self.fresh.parent / "replay-report.json").read_text())
        self.assertEqual(report["status"], "success")
        self.assertTrue(report["ownedChainStarted"])
        self.assert_recorded_anvil_gone(self.identity())


class ForgeLogNormalizationRepair02Tests(unittest.TestCase):
    def gas_text(self):
        return """Ran 1 tests for test/integration/VaultDemoGas.t.sol:VaultDemoGasTest
[PASS] test_first() (gas: 123)
Logs:
  VAULT_DEMO_OP_GAS|label=inception|before=100|after=70|gas=30
Suite result: ok. 1 passed; 0 failed; 0 skipped; finished in 1ms (2ms CPU time)
Ran 1 test suite in 3ms (1ms CPU time): 1 tests passed, 0 failed, 0 skipped (1 total tests)
"""

    def negative_document(self):
        return {
            vault_demo.NEGATIVE_TEST_SUITE: {
                "duration": "16ms 419µs 875ns",
                "test_results": {
                    "test_sample()": {
                        "status": "Success", "reason": None, "counterexample": None,
                        "logs": [], "decoded_logs": [], "kind": {"Unit": {"gas": 893054}},
                        "traces": [], "labeled_addresses": {}, "duration": "270µs 541ns",
                        "breakpoints": {}, "gas_snapshots": {},
                    },
                },
                "warnings": [],
            },
        }

    def test_gas_parser_retains_normal_whole_test_gas(self):
        records = vault_demo.parse_forge_operation_gas(self.gas_text(), "normal")
        self.assertEqual(records[0]["wholeTestGas"], 123)

    def test_text_normalization_changes_only_explicit_wall_clock_durations(self):
        baseline = vault_demo.normalize_forge_text_log(self.gas_text())
        clock_only = self.gas_text().replace("finished in 1ms (2ms CPU time)", "finished in 9ms (8ms CPU time)").replace("in 3ms (1ms CPU time)", "in 7ms (6ms CPU time)")
        self.assertEqual(baseline, vault_demo.normalize_forge_text_log(clock_only))
        self.assertNotEqual(baseline, vault_demo.normalize_forge_text_log(self.gas_text().replace("(gas: 123)", "(gas: 124)")))
        self.assertNotEqual(baseline, vault_demo.normalize_forge_text_log(self.gas_text() + "arbitrary ignored content\n"))

    def test_negative_json_normalization_retains_gas_and_every_non_duration_field(self):
        document = self.negative_document()
        baseline = vault_demo.normalize_forge_json_log(document)
        clock_only = copy.deepcopy(document)
        suite = clock_only[vault_demo.NEGATIVE_TEST_SUITE]
        suite["duration"] = "1ns"
        suite["test_results"]["test_sample()"]["duration"] = "2ns"
        self.assertEqual(baseline, vault_demo.normalize_forge_json_log(clock_only))
        gas_mutation = copy.deepcopy(document)
        gas_mutation[vault_demo.NEGATIVE_TEST_SUITE]["test_results"]["test_sample()"]["kind"]["Unit"]["gas"] += 1
        self.assertNotEqual(baseline, vault_demo.normalize_forge_json_log(gas_mutation))
        arbitrary = copy.deepcopy(document)
        arbitrary[vault_demo.NEGATIVE_TEST_SUITE]["test_results"]["test_sample()"]["logs"].append("previously ignored")
        self.assertNotEqual(baseline, vault_demo.normalize_forge_json_log(arbitrary))

    def test_replay_projection_uses_field_normalized_hashes_not_placeholders(self):
        evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for command in evidence["commands"]:
            if command["label"] != "build":
                command["normalizedStdoutSha256"] = "normalized-" + command["label"]
        for item in evidence["operationGas"]:
            item["normalizedRawLogSha256"] = "normalized-" + item["mode"]
        for item in evidence["negativeResults"]:
            if item.get("lane") == "forge-fresh-evm":
                item["normalizedTextLogSha256"] = "normalized-text"
                item["normalizedJsonLogSha256"] = "normalized-json"
        projected = vault_demo._raw_projection(evidence)
        for command in projected["commands"]:
            if command["label"] != "build":
                self.assertEqual(command["stdoutSha256"], "normalized-" + command["label"])
        for item in projected["operationGas"]:
            self.assertEqual(item["rawLogSha256"], "normalized-" + item["mode"])
        for item in projected["negativeResults"]:
            if item.get("lane") == "forge-fresh-evm":
                self.assertEqual(item["textLogSha256"], "normalized-text")
                self.assertEqual(item["jsonLogSha256"], "normalized-json")


class FilesystemRepair02Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "demo" / "vault")
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_runner_rejects_preexisting_world_writable_output_root(self):
        output = self.root / "output"
        output.mkdir(mode=0o777)
        output.chmod(0o777)
        with self.assertRaisesRegex(vault_demo.VaultDemoError, "fresh owned 0700 output root"):
            vault_demo.Runner(output / "evidence.json")

    def test_public_replay_never_writes_into_rejected_preexisting_root(self):
        import subprocess
        import sys
        source = self.copy_evidence()
        output = self.root / "rejected-output"
        output.mkdir(mode=0o777)
        output.chmod(0o777)
        sentinel = output / "sentinel"
        sentinel.write_bytes(b"owned-sentinel")
        before = (sentinel.read_bytes(), sentinel.stat().st_mode, output.stat().st_mode)
        result = subprocess.run(
            [
                sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"),
                "replay", "--evidence", str(source / "evidence.json"),
                "--fresh-evidence", str(output / "evidence.json"),
            ],
            text=True, capture_output=True, timeout=180,
        )
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("fresh owned 0700 output root required; preexisting root rejected", result.stderr)
        self.assertEqual([path.name for path in output.iterdir()], ["sentinel"])
        self.assertEqual((sentinel.read_bytes(), sentinel.stat().st_mode, output.stat().st_mode), before)
        self.assertFalse((output / "replay-report.json").exists())
        self.assertFalse((output / "anvil-replay.log").exists())

    def test_replay_failure_before_anvil_startup_is_honestly_pre_chain(self):
        source = self.copy_evidence("pre-phase-input")
        fresh = self.root / "pre-phase-fresh" / "evidence.json"

        def fail_before_chain(runner):
            runner.ensure_output_root()
            raise vault_demo.VaultDemoError("synthetic pre-chain failure")

        with mock.patch.object(vault_demo.Runner, "run", fail_before_chain):
            with self.assertRaisesRegex(vault_demo.VaultDemoError, "synthetic pre-chain failure"):
                vault_demo.replay_evidence(source / "evidence.json", fresh)
        report = json.loads((fresh.parent / "replay-report.json").read_text())
        self.assertEqual(report["rejectionPhase"], "PRE_OWNED_CHAIN")
        self.assertFalse(report["ownedChainStarted"])
        self.assertEqual(report["ownedProcessCleanup"], {})

    def copy_evidence(self, name="input"):
        import subprocess
        import sys
        root = self.root / name
        root.mkdir()
        evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for relative in evidence["sources"]["files"]:
            if relative.startswith("tools/vault_demo/"):
                evidence["sources"]["files"][relative] = vault_demo.sha256_file(ROOT / relative)
        (root / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
        shutil.copytree(ROOT / "demo" / "vault" / "artifacts", root / "artifacts")
        shutil.copytree(ROOT / "demo" / "vault" / "logs", root / "logs")
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            shutil.copyfile(ROOT / "demo" / "vault" / filename, root / filename)
        return root

    def race_environment(self, parent, external, target):
        import os
        site = self.root / "site"
        site.mkdir(exist_ok=True)
        (site / "sitecustomize.py").write_text('''import os\nfrom pathlib import Path\n_original_open = os.open\n_done = False\ndef _raced_open(path, flags, *args, **kwargs):\n    global _done\n    name = os.fspath(path)\n    target = os.environ["RACE_TARGET"]\n    dir_fd = kwargs.get("dir_fd")\n    if dir_fd is None:\n        actual_parent = None\n        matched_name = name\n    else:\n        import fcntl\n        actual_parent = Path(os.fsdecode(fcntl.fcntl(dir_fd, 50, bytes(1024)).split(b"\\0", 1)[0]))\n        matched_name = str(actual_parent / name)\n    configured_parent = Path(os.environ["RACE_PARENT"])\n    external = Path(os.environ["RACE_EXTERNAL"])\n    parent = (actual_parent if actual_parent is not None else Path(name).parent) if target == "replacement" else configured_parent\n    in_parent = matched_name.startswith(str(configured_parent) + os.sep)\n    matched = in_parent and (name == target or name.endswith("/" + target) or (target == "replacement" and ".replace-" in name))\n    if not _done and matched:\n        if parent.is_dir() and not parent.is_symlink():\n            _done = True\n            with open(os.environ["RACE_LOG"], "a") as handle:\n                handle.write("triggered\\n")\n            resolved = os.path.realpath(name)\n            if resolved.startswith(str(external) + os.sep):\n                with open(os.environ["RACE_LOG"], "a") as handle:\n                    handle.write("external-open\\n")\n            parent.rename(parent.with_name(parent.name + "-held"))\n            parent.symlink_to(external, target_is_directory=True)\n    return _original_open(path, flags, *args, **kwargs)\nos.open = _raced_open\n''')
        env = dict(os.environ)
        env.update({
            "PYTHONPATH": str(site) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else ""),
            "RACE_PARENT": str(parent), "RACE_EXTERNAL": str(external), "RACE_TARGET": target,
            "RACE_LOG": str(self.root / "race.log"),
        })
        return env

    def test_public_verify_parent_swap_cannot_read_external_artifact(self):
        import subprocess
        import sys
        source = self.copy_evidence()
        external = self.root / "external"
        external.mkdir()
        shutil.copyfile(source / "artifacts" / "LocalVaultStateReader.json", external / "LocalVaultStateReader.json")
        env = self.race_environment(source / "artifacts", external, "LocalVaultStateReader.json")
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "verify", "--evidence", str(source / "evidence.json")],
            text=True, capture_output=True, env=env, timeout=180,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        race_log = (self.root / "race.log").read_text()
        self.assertIn("triggered", race_log)
        self.assertNotIn("external-open", race_log, "descriptor-relative read opened the external artifact")

    def test_public_run_parent_swap_cannot_write_external_artifact(self):
        import subprocess
        import sys
        output = self.root / "output"
        external = self.root / "external"
        external.mkdir()
        (external / "sentinel").write_bytes(b"owned-sentinel")
        env = self.race_environment(output / "artifacts", external, "ForecastValidation.json")
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "run", "--evidence", str(output / "evidence.json")],
            text=True, capture_output=True, env=env, timeout=180,
        )
        self.assertNotEqual(result.returncode, 0, "the later pathname use should reject the swapped tree")
        self.assertIn("triggered", (self.root / "race.log").read_text() if (self.root / "race.log").exists() else result.stderr)
        self.assertEqual((external / "sentinel").read_bytes(), b"owned-sentinel")
        self.assertFalse((external / "ForecastValidation.json").exists(), "parent swap redirected the artifact write externally")

    def test_public_mutation_parent_swap_cannot_write_external_replacement(self):
        import subprocess
        import sys
        source = self.copy_evidence()
        external = self.root / "external"
        external.mkdir()
        (external / "sentinel").write_bytes(b"owned-sentinel")
        env = self.race_environment(source, external, "replacement")
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "mutate", "--evidence", str(source / "evidence.json"), "--case", "rebuild-metadata-ForecastValidation", "--jobs", "1"],
            text=True, capture_output=True, env=env, timeout=180,
        )
        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertIn("triggered", (self.root / "race.log").read_text() if (self.root / "race.log").exists() else result.stderr)
        self.assertEqual((external / "sentinel").read_bytes(), b"owned-sentinel")
        self.assertEqual([path.name for path in external.iterdir()], ["sentinel"], "replacement temporary file escaped externally")


class CanonicalEvidenceTests(unittest.TestCase):
    def test_every_immutable_binding_is_explicit_and_independently_recomputed(self):
        evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        for runtime in evidence["runtimes"]:
            name = runtime["name"]
            artifact = json.loads((ROOT / "demo" / "vault" / "artifacts" / f"{name}.json").read_text())
            expected = vault_demo.bind_immutable_spans(
                name, artifact, evidence["deployments"], runtime["deployment"]["immutableSpans"]
            )
            self.assertEqual(runtime.get("immutableBindings"), expected, name)
            self.assertEqual(len(expected), len(runtime["deployment"]["immutableSpans"]), name)

    def test_raw_evidence_integrity_annotations_are_complete(self):
        evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
        self.assertTrue(all("rawTransactionSha256" in item for item in evidence["transactions"]))
        self.assertTrue(all("rawSha256" in item for item in evidence["receipts"]))
        self.assertTrue(all("rawSha256" in item and "decodedSha256" in item for item in evidence["logs"]))
        self.assertTrue(all("rawResponseSha256" in item and "expected" in item for item in evidence["readbacks"]))
        self.assertEqual(len(evidence["blockEvidenceSha256"]), len(evidence["blocks"]))
        for stage in evidence["stages"]:
            if stage["id"] in ("S16.g2.k1Partial", "S26.g3.k5Partial", "S18.e1.ownerRemoval", "S27.e2.closeRemove"):
                self.assertIn("preReadsRawSha256", stage["expected"])
                self.assertIn("postReadsRawSha256", stage["expected"])
        self.assertEqual(evidence["design"]["sha256"], "6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c")
        self.assertEqual(evidence["design"]["review03Sha256"], "f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51")
        self.assertTrue(evidence["canonical"])
        self.assertEqual(evidence["acceptance"], "IMPLEMENTED_PENDING_INDEPENDENT_REVIEW")
        self.assertEqual(evidence["deviations"], [])
        forge_negatives = [item for item in evidence["negativeResults"] if item.get("lane") == "forge-fresh-evm"]
        canonical_negatives = [item for item in evidence["negativeResults"] if item.get("lane") == "canonical-anvil"]
        self.assertEqual({item["label"] for item in forge_negatives}, vault_demo.REQUIRED_NEGATIVE_LABELS)
        self.assertEqual(len(canonical_negatives), len([item for item in evidence["transactions"] if item["expectedStatus"] == 0]))

    def test_canonical_evidence_and_mutation_report_when_present(self):
        path = ROOT / "demo" / "vault" / "evidence.json"
        if not path.exists():
            self.skipTest("canonical evidence has not been generated")
        evidence = vault_demo.load_validated(path)
        self.assertEqual(evidence["summary"]["stages"], 37)
        self.assertEqual(evidence["summary"]["libraries"], 6)
        normal_gas = vault_demo.parse_forge_operation_gas((path.parent / "forge-gas-normal.log").read_text(), "normal")
        self.assertEqual(evidence["summary"]["operationGasLabels"], 2 * len(normal_gas))
        self.assertEqual(len(evidence["operationGas"]), 2 * len(normal_gas))
        report_path = path.parent / "mutation-report.json"
        if report_path.exists():
            report = json.loads(report_path.read_text())
            self.assertEqual(report["status"], "success")
            self.assertEqual(len(report["cases"]), len(vault_demo.mutation_cases()))


if __name__ == "__main__":
    unittest.main()
