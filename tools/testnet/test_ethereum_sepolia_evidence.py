"""Offline evidence, reveal-secrecy, authorization, and CLI controls."""
from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

from eth_utils import keccak

from tools.testnet import artifacts as a
from tools.testnet import ethereum_sepolia as cli
from tools.testnet import evidence as e
from tools.testnet import journal as j
from tools.testnet import manifest as m
from tools.testnet import plan as p
from tools.testnet import rpc as r


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json"
MANIFEST_HASH = "11" * 32
NOW = datetime(2026, 12, 2, 2, 0, 0, tzinfo=timezone.utc)


class PublicEvidenceTests(unittest.TestCase):
    def test_public_json_rejects_private_fields_and_canaries_without_writing(self):
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            run = j.RunDirectory.create(Path(temp) / "run")
            try:
                canary = "synthetic-reveal-canary-never-public"
                for value in ({"salt": canary}, {"nested": {"note": canary}}, {"privateKey": "not-a-key"}, {"revealSalt": "0x" + "11" * 32}, {"raw_calldata": "0x1234"}):
                    with self.subTest(value=value), self.assertRaises(e.EvidenceError):
                        e.write_public_json(run, "evidence/public.json", value, canaries=[canary])
                self.assertFalse((run.path / "evidence/public.json").exists())
                digest = e.write_public_json(run, "evidence/public.json", {"ok": True}, canaries=[canary])
                raw = (run.path / "evidence/public.json").read_bytes()
                self.assertEqual(digest, m.sha256(raw))
                self.assertNotIn(canary.encode(), raw)
            finally:
                run.close()


class PrivateRevealTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch")
        self.run = j.RunDirectory.create(Path(self.temp.name) / "run")
        self.document = m.load_json(EXAMPLE)
        self.salts = {"curatorA": "0x" + "a1" * 32, "curatorB": "0x" + "b2" * 32}

    def tearDown(self):
        self.run.close()
        self.temp.cleanup()

    def test_private_reveal_binding_reuse_and_public_projection(self):
        private = e.PrivateReveals.create(
            self.run, self.document, manifest_sha256=MANIFEST_HASH, salts=self.salts
        )
        path = self.run.path / "private/reveals.json"
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        for role in ("curatorA", "curatorB"):
            self.assertEqual(private.salt(role), self.salts[role])
            public = private.public_record(role)
            self.assertEqual(public["binding"]["qHash"], p.compute_q_hash(self.document["lifecycle"]["forecastA" if role == "curatorA" else "forecastB"]["qWad"]))
            self.assertNotIn("salt", public)
            self.assertNotIn(self.salts[role][2:], json.dumps(public))
        reused = e.PrivateReveals.create(
            self.run, self.document, manifest_sha256=MANIFEST_HASH, salts=self.salts
        )
        self.assertEqual(reused.salt("curatorA"), self.salts["curatorA"])
        with self.assertRaises(e.EvidenceError):
            e.PrivateReveals.load(self.run, self.document, manifest_sha256="22" * 32)
        changed = copy.deepcopy(self.document)
        changed["pool"]["gridHash"] = "0x" + "00" * 32
        with self.assertRaises(e.EvidenceError):
            e.PrivateReveals.load(self.run, changed, manifest_sha256=MANIFEST_HASH)

    def test_private_reveal_file_requires_owned_0600_nofollow_regular_input(self):
        private = e.PrivateReveals.create(
            self.run, self.document, manifest_sha256=MANIFEST_HASH, salts=self.salts
        )
        path = self.run.path / "private/reveals.json"
        os.chmod(path, 0o640)
        with self.assertRaises(e.EvidenceError):
            e.PrivateReveals.load(self.run, self.document, manifest_sha256=MANIFEST_HASH)
        os.chmod(path, 0o600)
        os.link(path, self.run.path / "private/hard.json")
        with self.assertRaises(e.EvidenceError):
            e.read_private_json(self.run, "private/hard.json")
        (self.run.path / "private/alias.json").symlink_to(path)
        with self.assertRaises(e.EvidenceError):
            e.read_private_json(self.run, "private/alias.json")


def accepted_document():
    document = m.load_json(EXAMPLE)
    document["status"] = "ACCEPTED_FOR_EXECUTION"
    document["sources"]["executionRootHash"] = "aa" * 32
    document["reviewBinding"]["executionArtifactSetRootSha256"] = "bb" * 32
    return document


def simulation_record(stage_id="S01.libraryForecast"):
    document = accepted_document()
    stage = next(row for row in document["stages"] if row["id"] == stage_id)
    transaction = {
        "chainId": 11155111,
        "stageId": stage_id,
        "from": stage["from"],
        "to": stage["to"],
        "nonce": int(stage["nonce"]),
        "value": 0,
    }
    if stage["operation"] == "reveal":
        transaction["expectedCalldata"] = dict(stage["expectedCalldata"])
    else:
        transaction["data"] = stage["expectedCalldata"]["data"]
    return {
        "schema": "ensemblelp.ethereum-sepolia.simulation.v1",
        "manifestSha256": MANIFEST_HASH,
        "sourceSetRootSha256": document["sources"]["executionRootHash"],
        "artifactSetRootSha256": document["reviewBinding"]["executionArtifactSetRootSha256"],
        "stageId": stage_id,
        "transaction": transaction,
        "pinnedBlock": {"number": 100, "hash": "0x" + "ab" * 32, "timestamp": 1_700_000_000},
        "canonicalRuntime": copy.deepcopy(document["chain"]["canonical"]),
        "expectedReturnData": "0x",
        "expectedLogs": [],
        "preReadCalls": [],
        "postReadCalls": [],
        "gas": {
            "estimatedGas": 100_000,
            "gasLimit": 120_000,
            "priorityFeePerGas": 6,
            "maxFeePerGas": 38,
            "maxPriorityFeePerGas": 6,
            "worstCaseCostWei": 4_560_000,
        },
        "createdAt": "2026-12-02T01:59:00Z",
        "expiresAt": "2026-12-02T02:01:00Z",
    }


class SimulationEvidenceTests(unittest.TestCase):
    def test_simulation_binds_exact_transaction_roots_block_and_expiry(self):
        document = accepted_document()
        record = simulation_record()
        validated = e.validate_simulation(
            record, document, manifest_sha256=MANIFEST_HASH,
            stage_id="S01.libraryForecast", now=NOW, current_block=102,
        )
        self.assertEqual(validated["stageId"], "S01.libraryForecast")
        self.assertEqual(e.simulation_digest(record), m.sha256(m.canonical_json(record)))
        for label, mutate in (
            ("root", lambda r: r.__setitem__("sourceSetRootSha256", "00" * 32)),
            ("calldata", lambda r: r["transaction"].__setitem__("data", "0x")),
            ("stage", lambda r: r.__setitem__("stageId", "S02.libraryFiveRange")),
            ("stale", lambda r: r.__setitem__("createdAt", "2026-12-02T01:50:00Z")),
            ("expired", lambda r: r.__setitem__("expiresAt", "2026-12-02T01:59:59Z")),
            ("unknown", lambda r: r.__setitem__("unexpected", True)),
        ):
            with self.subTest(label=label):
                mutant = copy.deepcopy(record)
                mutate(mutant)
                with self.assertRaises(e.EvidenceError):
                    e.validate_simulation(
                        mutant, document, manifest_sha256=MANIFEST_HASH,
                        stage_id="S01.libraryForecast", now=NOW, current_block=102,
                    )
        with self.assertRaises(e.EvidenceError):
            e.validate_simulation(record, document, manifest_sha256=MANIFEST_HASH, stage_id="S01.libraryForecast", now=NOW, current_block=109)

    def test_reveal_simulation_contains_only_domain_hashes(self):
        document = accepted_document()
        record = simulation_record("S29.revealA")
        e.validate_simulation(
            record, document, manifest_sha256=MANIFEST_HASH,
            stage_id="S29.revealA", now=NOW, current_block=100,
        )
        self.assertNotIn("data", record["transaction"])
        self.assertNotIn("salt", json.dumps(record).lower())
        mutant = copy.deepcopy(record)
        mutant["transaction"]["data"] = "0x1234"
        with self.assertRaises(e.EvidenceError):
            e.validate_simulation(mutant, document, manifest_sha256=MANIFEST_HASH, stage_id="S29.revealA", now=NOW, current_block=100)


class BroadcastAuthorizationTests(unittest.TestCase):
    def record(self):
        document = accepted_document()
        return {
            "schema": "ensemblelp.ethereum-sepolia.broadcast-authorization.v1",
            "chainId": 11155111,
            "manifestPath": "verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json",
            "manifestSha256": MANIFEST_HASH,
            "runId": "run-1",
            "forkEvidenceSha256": "33" * 32,
            "preflightEvidenceSha256": "44" * 32,
            "approvedStages": ["S01.libraryForecast"],
            "notBefore": "2026-12-02T01:00:00Z",
            "expiresAt": "2026-12-02T02:30:00Z",
            "maxDeployerCostWei": document["policies"]["maxDeployerCostWei"],
            "maxCuratorCostWei": document["policies"]["maxCuratorCostWei"],
            "publicationApproved": False,
            "submissionApproved": False,
            "coordinatorModel": "Kimi K3.1 Pro",
            "userDirective": "Ethereum Sepolia testnet deployment only",
        }

    def validate(self, record):
        return e.validate_broadcast_authorization(
            record, accepted_document(), manifest_sha256=MANIFEST_HASH,
            manifest_path="verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json",
            run_id="run-1", stage_id="S01.libraryForecast",
            fork_evidence_sha256="33" * 32, preflight_evidence_sha256="44" * 32,
            now=NOW,
        )

    def test_authorization_is_exact_scoped_unexpired_and_nonpublishing(self):
        self.assertEqual(self.validate(self.record())["runId"], "run-1")
        for label, mutate in (
            ("unknown", lambda r: r.__setitem__("extra", True)),
            ("wildcard", lambda r: r.__setitem__("approvedStages", ["*"])),
            ("wrong-stage", lambda r: r.__setitem__("approvedStages", ["S02.libraryFiveRange"])),
            ("expired", lambda r: r.__setitem__("expiresAt", "2026-12-02T01:59:59Z")),
            ("fork", lambda r: r.__setitem__("forkEvidenceSha256", "00" * 32)),
            ("cap", lambda r: r.__setitem__("maxDeployerCostWei", str(int(r["maxDeployerCostWei"]) + 1))),
            ("publication", lambda r: r.__setitem__("publicationApproved", True)),
            ("model", lambda r: r.__setitem__("coordinatorModel", "other")),
        ):
            with self.subTest(label=label):
                mutant = self.record()
                mutate(mutant)
                with self.assertRaises(e.EvidenceError):
                    self.validate(mutant)


class SourceArtifactEvidenceTests(unittest.TestCase):
    def test_source_snapshot_uses_exact_contained_bytes_and_root(self):
        document = m.load_json(EXAMPLE)
        paths = ["MATH.md", "protocol/foundry.toml"]
        snapshot = e.source_snapshot(ROOT, paths)
        expected = {path: m.sha256(m.read_contained(ROOT, path)) for path in paths}
        self.assertEqual(snapshot["files"], expected)
        self.assertEqual(snapshot["rootSha256"], m.source_root(expected))
        with self.assertRaises(e.EvidenceError):
            e.source_snapshot(ROOT, [paths[0], paths[0]])
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            root = Path(temp)
            (root / "target").write_bytes(b"target")
            (root / "alias").symlink_to(root / "target")
            with self.assertRaises(e.EvidenceError):
                e.source_snapshot(root, ["alias"])

    def test_current_artifact_snapshot_recomputes_all_five_fields_and_set_root(self):
        document = m.load_json(EXAMPLE)
        declared = {name: record["retained"] for name, record in document["artifacts"].items()}
        snapshot = e.artifact_snapshot(ROOT, declared)
        self.assertEqual(snapshot["rootSha256"], document["reviewBinding"]["retainedArtifactSetRootSha256"])
        self.assertEqual(len(snapshot["records"]), 12)
        mutant = copy.deepcopy(declared)
        mutant["EnsembleRouter"]["sha256"] = "00" * 32
        with self.assertRaises(e.EvidenceError):
            e.artifact_snapshot(ROOT, mutant)


class ReceiptTimingTests(unittest.TestCase):
    def test_exact_observation_and_time_predicates_at_receipt(self):
        document = accepted_document()
        config = document["lifecycle"]["config"]
        apply = config["activationDeadline"]
        observation = {
            "applyTimestamp": apply,
            "observationStartedAt": apply,
            "observationEndsAt": apply + 900,
        }
        e.validate_stage_timing(document, "S32.applyFiveRange", observation)
        for field in observation:
            with self.subTest(field=field):
                mutant = dict(observation)
                mutant[field] += 1
                with self.assertRaises(e.EvidenceError):
                    e.validate_stage_timing(document, "S32.applyFiveRange", mutant)
        cases = (
            ("S28.beginReveal", "commitDeadline"),
            ("S31.lockCohort", "revealDeadline"),
            ("S36.requestClose", "observationEndsAt"),
        )
        for stage_id, field in cases:
            with self.subTest(stage=stage_id):
                proof = {"blockTimestamp": 1000, field: 1000}
                e.validate_stage_timing(document, stage_id, proof)
                proof["blockTimestamp"] = 999
                with self.assertRaises(e.EvidenceError):
                    e.validate_stage_timing(document, stage_id, proof)
        finalize = {"blockTimestamp": apply + 1020, "observationEndsAt": apply + 900}
        e.validate_stage_timing(document, "S37.finalize", finalize)
        finalize["blockTimestamp"] -= 1
        with self.assertRaises(e.EvidenceError):
            e.validate_stage_timing(document, "S37.finalize", finalize)


def retained_artifacts():
    result = {}
    for name in a.ARTIFACT_NAMES:
        candidates = [
            ROOT / "demo/vault/artifacts" / (name + ".json"),
            ROOT / "demo/local/artifacts" / (name + ".json"),
            Path("/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-05-resumed/public-candidate/demo/vault/artifacts") / (name + ".json"),
        ]
        path = next((candidate for candidate in candidates if candidate.exists()), None)
        if path is None:
            raise AssertionError("missing retained artifact: " + name)
        result[name] = a.load_artifact(path)
    return result


class CliGateTests(unittest.TestCase):
    def test_nonexecutable_example_is_rejected_before_run_creation_or_network(self):
        commands = (
            ["preflight"],
            ["fork-rehearsal"],
            ["simulate", "--stage", "S01.libraryForecast"],
            ["broadcast", "--stage", "S01.libraryForecast", "--authorization", "missing.json"],
            ["verify"],
        )
        for command in commands:
            with self.subTest(command=command[0]), tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
                run_dir = Path(temp) / "run"
                argv = [command[0], "--manifest", str(EXAMPLE), "--run-dir", str(run_dir), *command[1:]]
                stderr = io.StringIO()
                self.assertEqual(cli.main(argv, stderr=stderr), 2)
                self.assertFalse(run_dir.exists())
                self.assertNotIn("Traceback", stderr.getvalue())

    def test_cli_errors_never_echo_rejected_credentialed_rpc_url(self):
        secret_url = "https://user:synthetic-password@ethereum-sepolia-rpc.publicnode.com"
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            stderr = io.StringIO()
            result = cli.main([
                "preflight", "--manifest", str(EXAMPLE),
                "--run-dir", str(Path(temp) / "run"), "--rpc-url", secret_url,
            ], stderr=stderr)
            self.assertEqual(result, 2)
            self.assertNotIn(secret_url, stderr.getvalue())
            self.assertNotIn("synthetic-password", stderr.getvalue())

    def test_cli_sanitizes_known_parser_and_manifest_errors(self):
        class FailingRunner:
            def preflight(self, **_kwargs):
                raise m.ManifestError("synthetic-password in nested parser value")

        stderr = io.StringIO()
        result = cli.main(
            ["preflight", "--manifest", "manifest.json", "--run-dir", "/tmp/unused"],
            runner_factory=lambda _args: FailingRunner(), stderr=stderr,
        )
        self.assertEqual(result, 2)
        self.assertNotIn("synthetic-password", stderr.getvalue())
        self.assertEqual(stderr.getvalue(), "ERROR: MANIFEST_REJECTED\n")


class RunnerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch")
        self.run = j.RunDirectory.create(Path(self.temp.name) / "run")
        self.document = accepted_document()
        for record in self.document["chain"]["canonical"].values():
            record["runtimeSha256"] = m.sha256(b"\x01")
            record["runtimeKeccak256"] = "0x" + keccak(b"\x01").hex()
        self.loaded = m.LoadedManifest(self.document, EXAMPLE, MANIFEST_HASH, {})
        self.journal = j.Journal.create(
            self.run, run_id=self.run.path.name, manifest_sha256=MANIFEST_HASH,
            stage_ids=[stage["id"] for stage in self.document["stages"]],
        )

    def tearDown(self):
        self.run.close()
        self.temp.cleanup()

    def test_completed_broadcast_is_locked_noop_with_zero_signer_or_rpc_calls(self):
        for state in ("SIMULATED", "SIGNING", "SUBMITTED", "INCLUDED", "READBACK_VERIFIED"):
            self.journal.transition("S01.libraryForecast", state, simulation_sha256="22" * 32, transaction_hash="0x" + "33" * 32 if state in ("SUBMITTED", "INCLUDED", "READBACK_VERIFIED") else None)
        calls = []
        runner = cli.SepoliaRunner(
            ROOT, EXAMPLE, self.run.path, loaded=self.loaded,
            rpc_factory=lambda *_args: calls.append("rpc"),
            signer=lambda *_args: calls.append("signer"),
        )
        result = runner.broadcast("S01.libraryForecast", authorization_path=Path("missing.json"))
        self.assertEqual(result["state"], "READBACK_VERIFIED")
        self.assertEqual(calls, [])

    def test_verify_revalidates_receipt_readback_and_finalized_block(self):
        tx_hash = "0x" + "33" * 32
        for state in ("SIMULATED", "SIGNING", "SUBMITTED", "INCLUDED", "READBACK_VERIFIED"):
            self.journal.transition("S01.libraryForecast", state, simulation_sha256="22" * 32, transaction_hash=tx_hash if state in ("SUBMITTED", "INCLUDED", "READBACK_VERIFIED") else None)
        simulation = simulation_record()
        simulation["canonicalRuntime"] = copy.deepcopy(self.document["chain"]["canonical"])
        self.run.atomic_write_json("simulations/S01.libraryForecast.json", simulation)
        stage = self.document["stages"][0]
        block_hash = "0x" + "ab" * 32
        final_hash = "0x" + "ef" * 32
        transaction = {
            "hash": tx_hash, "from": stage["from"], "to": stage["to"],
            "nonce": "0x3e8", "value": "0x0", "input": stage["expectedCalldata"]["data"],
            "gas": "0x1d4c0", "blockHash": block_hash, "blockNumber": "0x64", "transactionIndex": "0x0",
        }
        receipt = {
            "transactionHash": tx_hash, "transactionIndex": "0x0", "from": stage["from"], "to": stage["to"],
            "contractAddress": stage["to"] is None and stage["from"] or None,
            "status": "0x1", "blockHash": block_hash, "blockNumber": "0x64", "gasUsed": "0x100", "logs": [],
        }
        if stage["to"] is None:
            receipt["contractAddress"] = self.document["deployments"]["ForecastValidation"]["address"]

        class FakeRpc:
            def chain_id(self):
                return 11155111

            def block(self, tag="latest"):
                number = 100 if isinstance(tag, int) else 101
                digest = block_hash if number == 100 else final_hash
                raw = {"number": hex(number), "hash": digest, "timestamp": "0x64", "gasLimit": "0x100000", "baseFeePerGas": "0x8"}
                return r.validate_block(raw)

            def code(self, address, block_hash):
                return b"\x01"

            def transaction(self, digest):
                return transaction

            def receipt(self, digest):
                return receipt

        artifacts = retained_artifacts()
        runner = cli.SepoliaRunner(
            ROOT, EXAMPLE, self.run.path, loaded=self.loaded, artifacts=artifacts,
            rpc_factory=lambda _endpoint: FakeRpc(), resolver=lambda _host: ["93.184.216.34"],
            readback=lambda **_kwargs: {"stateProof": "exact"},
        )
        report = runner.verify(require_finalized=True)
        self.assertEqual(report["verifiedReceipts"], 1)
        self.assertTrue(report["finalized"])
        reloaded = j.Journal.load(self.run, manifest_sha256=MANIFEST_HASH)
        self.assertEqual(reloaded.record("S01.libraryForecast")["state"], "FINALIZED")

    def test_cli_simulate_executes_offline_rpc_and_dry_run_doubles(self):
        artifacts = retained_artifacts()

        class FakeRpc:
            def chain_id(self):
                return 11155111

            def block(self, tag="latest"):
                return {"number": 100, "hash": "0x" + "ab" * 32, "timestamp": 1_700_000_000, "gasLimit": 200_000_000, "baseFeePerGas": 8}

            def code(self, address, block_hash):
                return b"\x01"

            def eth_call(self, transaction, block_hash):
                return b""

            def estimate_gas(self, transaction, block_hash):
                return 100_000

            def max_priority_fee(self):
                return 2

        def dry_run(**kwargs):
            return {"returnData": "0x", "logs": [], "preReadCalls": [], "postReadCalls": []}

        runner = cli.SepoliaRunner(
            ROOT, EXAMPLE, self.run.path, loaded=self.loaded, artifacts=artifacts,
            rpc_factory=lambda _endpoint: FakeRpc(), dry_run=dry_run,
            resolver=lambda _host: ["93.184.216.34"],
        )
        stdout = io.StringIO()
        result = cli.main([
            "simulate", "--manifest", str(EXAMPLE), "--run-dir", str(self.run.path),
            "--stage", "S01.libraryForecast",
        ], runner_factory=lambda _args: runner, stdout=stdout)
        self.assertEqual(result, 0)
        reloaded = j.Journal.load(self.run, manifest_sha256=MANIFEST_HASH)
        self.assertEqual(reloaded.record("S01.libraryForecast")["state"], "SIMULATED")
        simulation = self.run.read_json("simulations/S01.libraryForecast.json")
        self.assertEqual(simulation["transaction"]["data"], self.document["stages"][0]["expectedCalldata"]["data"])
        self.assertNotIn("salt", stdout.getvalue().lower())

    def test_authorized_broadcast_signs_once_and_completed_retry_is_noop(self):
        tx_hash = "0x" + "44" * 32
        stage = self.document["stages"][0]
        block_hash = "0x" + "ab" * 32
        transaction = {
            "hash": tx_hash, "from": stage["from"], "to": stage["to"],
            "nonce": "0x3e8", "value": "0x0", "input": stage["expectedCalldata"]["data"],
            "gas": "0x1d4c0", "blockHash": block_hash, "blockNumber": "0x64", "transactionIndex": "0x0",
        }
        receipt = {
            "transactionHash": tx_hash, "transactionIndex": "0x0", "from": stage["from"], "to": None,
            "contractAddress": self.document["deployments"]["ForecastValidation"]["address"],
            "status": "0x1", "blockHash": block_hash, "blockNumber": "0x64", "gasUsed": "0x100", "logs": [],
        }

        class FakeRpc:
            def chain_id(self):
                return 11155111

            def block(self, tag="latest"):
                return {"number": 100, "hash": block_hash, "timestamp": 1_700_000_000, "gasLimit": 200_000_000, "baseFeePerGas": 8}

            def code(self, address, pinned):
                return b"\x01"

            def eth_call(self, call, pinned):
                return b""

            def estimate_gas(self, call, pinned):
                return 100_000

            def max_priority_fee(self):
                return 2

            def transaction(self, digest):
                return transaction

            def receipt(self, digest):
                return receipt

        signer_calls = []
        runner = cli.SepoliaRunner(
            ROOT, EXAMPLE, self.run.path, loaded=self.loaded, artifacts=retained_artifacts(),
            rpc_factory=lambda _endpoint: FakeRpc(), resolver=lambda _host: ["93.184.216.34"],
            dry_run=lambda **_kwargs: {"returnData": "0x", "logs": [], "preReadCalls": [], "postReadCalls": []},
            signer=lambda **kwargs: signer_calls.append(kwargs) or {"transactionHash": tx_hash},
            readback=lambda **_kwargs: {"stateProof": "exact"},
        )
        runner.simulate(stage_id="S01.libraryForecast")
        e.write_public_json(self.run, "evidence/fork.json", {"schema": "synthetic.fork.v1", "status": "PASS"})
        e.write_public_json(self.run, "evidence/preflight.json", {"schema": "synthetic.preflight.v1", "status": "PASS"})
        authorization = BroadcastAuthorizationTests().record()
        authorization["runId"] = self.run.path.name
        authorization["notBefore"] = "2026-12-02T01:00:00Z"
        authorization["expiresAt"] = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat().replace("+00:00", "Z")
        authorization["forkEvidenceSha256"] = m.sha256(m.canonical_json(self.run.read_json("evidence/fork.json")))
        authorization["preflightEvidenceSha256"] = m.sha256(m.canonical_json(self.run.read_json("evidence/preflight.json")))
        authorization_path = Path(self.temp.name) / "authorization.json"
        authorization_path.write_bytes(m.canonical_json(authorization))
        os.chmod(authorization_path, 0o600)
        result = runner.broadcast("S01.libraryForecast", authorization_path=authorization_path)
        self.assertEqual(result["state"], "READBACK_VERIFIED")
        self.assertEqual(len(signer_calls), 1)
        again = runner.broadcast("S01.libraryForecast", authorization_path=authorization_path)
        self.assertEqual(again["state"], "READBACK_VERIFIED")
        self.assertEqual(len(signer_calls), 1)


class PreflightIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch")
        self.base = Path(self.temp.name)
        self.document = accepted_document()
        for record in self.document["chain"]["canonical"].values():
            record["runtimeSha256"] = m.sha256(b"\x01")
            record["runtimeKeccak256"] = "0x" + keccak(b"\x01").hex()
        self.manifest_path = self.base / "manifest.json"
        raw = m.canonical_json(self.document)
        self.manifest_path.write_bytes(raw)
        os.chmod(self.manifest_path, 0o600)
        self.loaded = m.LoadedManifest(self.document, self.manifest_path, m.sha256(raw), {})
        self.artifacts = retained_artifacts()
        self.counter = 0

    def tearDown(self):
        self.temp.cleanup()

    def runner(self, *, balances, nonces=None):
        self.counter += 1
        nonces = nonces or {}
        document = self.document

        class FakeRpc:
            def chain_id(self):
                return 11155111

            def block(self, tag="latest"):
                return {"number": 100, "hash": "0x" + "ab" * 32, "timestamp": 1_700_000_000, "gasLimit": 200_000_000, "baseFeePerGas": 8}

            def code(self, address, block_hash):
                return b"" if address == document["hook"]["predictedAddress"] else b"\x01"

            def transaction_count(self, address, block_hash):
                return nonces.get(address, int(next(s["startNonce"] for s in document["signers"].values() if s["address"] == address)))

            def balance(self, address, block_hash):
                return balances.get(address, 0)

        run_dir = self.base / ("run-" + str(self.counter))
        return cli.SepoliaRunner(
            ROOT, self.manifest_path, run_dir, loaded=self.loaded,
            artifacts=self.artifacts, rpc_factory=lambda _endpoint: FakeRpc(),
            resolver=lambda _host: ["93.184.216.34"],
        ), run_dir

    def test_deployment_prefix_reports_unfunded_curators_but_lifecycle_prefix_blocks(self):
        balances = {self.document["signers"]["deployer"]["address"]: 10**18}
        runner, run_dir = self.runner(balances=balances)
        report = runner.preflight(through="S25.openEpoch")
        self.assertEqual(report["lifecycleStatus"], "LIFECYCLE_BLOCKED_UNFUNDED_CURATORS")
        self.assertEqual((run_dir / "manifest.json").read_bytes(), self.manifest_path.read_bytes())
        runner, _ = self.runner(balances=balances)
        with self.assertRaisesRegex(cli.RunnerError, "curator"):
            runner.preflight(through="S26.commitA")

    def test_preflight_rejects_unexpected_role_nonce(self):
        deployer = self.document["signers"]["deployer"]["address"]
        runner, _ = self.runner(balances={deployer: 10**18}, nonces={deployer: 999})
        with self.assertRaisesRegex(cli.RunnerError, "nonce"):
            runner.preflight(through="S01.libraryForecast")


if __name__ == "__main__":
    unittest.main()
