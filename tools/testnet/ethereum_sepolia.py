"""Ethereum Sepolia runner CLI with strict offline-validatable boundaries.

Live transports, Forge dry-runs, fork execution, signers, and readback provers are
injectable interfaces.  The unit suite supplies only synthetic implementations;
this module never treats an example or proposed manifest as execution authority.
"""
from __future__ import annotations

import argparse
import copy
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import re
import sys
from typing import Any

from . import artifacts as artifact_support
from . import evidence
from . import keystore
from . import rpc
from .journal import Journal, JournalError, RunDirectory, RunLock, TERMINAL_STATES, reconcile_resume
from .manifest import (
    LoadedManifest, ManifestError, canonical_json, compact_json, load_manifest,
    parse_json, read_contained, require_accepted, sha256,
    validate_signer_metadata,
)
from .plan import PlanError, Planner, compute_gas_fees, require_role_budget, validate_freeze


EXIT_PASS = 0
EXIT_OTHER = 1
EXIT_BLOCKED = 2
EXIT_SIMULATION_MISMATCH = 3
EXIT_RECEIPT_READBACK = 4
EXIT_OUTCOME_UNKNOWN = 5


class RunnerError(ValueError):
    exit_code = EXIT_BLOCKED


class SimulationMismatch(RunnerError):
    exit_code = EXIT_SIMULATION_MISMATCH


class ReceiptReadbackError(RunnerError):
    exit_code = EXIT_RECEIPT_READBACK


class OutcomeUnknown(RunnerError):
    exit_code = EXIT_OUTCOME_UNKNOWN


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _rfc3339(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _public_copy(value: Any) -> Any:
    return parse_json(compact_json(value))


class SepoliaRunner:
    """One manifest/run binding with explicit external-trust adapters."""

    def __init__(
        self, root: Path, manifest_path: Path, run_dir: Path, *,
        loaded: LoadedManifest | None = None, artifacts: dict | None = None,
        verify_files: bool = True, rpc_factory=None, resolver=None,
        dry_run=None, fork_backend=None, signer=None, readback=None,
        resume_reconciler=None,
    ):
        self.root = Path(root).absolute()
        self.manifest_path = Path(manifest_path)
        if not self.manifest_path.is_absolute():
            self.manifest_path = self.root / self.manifest_path
        self.run_dir = Path(run_dir).absolute()
        self._loaded = loaded
        self._artifacts = artifacts
        self.verify_files = verify_files
        self.rpc_factory = rpc_factory
        self.resolver = resolver
        self.dry_run = dry_run
        self.fork_backend = fork_backend
        self.signer = signer
        self.readback = readback
        self.resume_reconciler = resume_reconciler

    def loaded(self) -> LoadedManifest:
        if self._loaded is None:
            self._loaded = load_manifest(
                self.manifest_path, self.root, allow_example=True,
                verify_files=self.verify_files,
            )
        validate_signer_metadata(self._loaded.document, self.root)
        return self._loaded

    def accepted(self, operation: str) -> LoadedManifest:
        loaded = self.loaded()
        require_accepted(loaded, operation=operation)
        return loaded

    def artifacts(self, loaded: LoadedManifest) -> dict:
        if self._artifacts is None:
            self._artifacts = {}
            for name, record in loaded.document["artifacts"].items():
                current = record["execution"]
                raw = read_contained(self.root, current["path"])
                artifact = artifact_support.load_artifact_bytes(raw)
                if sha256(raw) != current["sha256"]:
                    raise RunnerError("current artifact exact-byte drift")
                self._artifacts[name] = artifact
        validate_freeze(loaded.document, self._artifacts)
        return self._artifacts

    def _client(self, loaded: LoadedManifest, rpc_url: str | None):
        endpoint = rpc.validate_rpc_url(
            loaded.document["chain"]["rpcUrl"], expected=rpc.RPC_URL,
            source="manifest", resolver=self.resolver,
        )
        if rpc_url is not None:
            endpoint = rpc.validate_rpc_url(
                rpc_url, expected=endpoint, source="override", resolver=self.resolver,
            )
        if self.rpc_factory is not None:
            return self.rpc_factory(endpoint)
        return rpc.JsonRpcClient(endpoint, resolver=self.resolver)

    def _check_canonical(self, client, loaded: LoadedManifest, block_hash: str) -> dict:
        result = {}
        for name, record in loaded.document["chain"]["canonical"].items():
            code = client.code(record["address"], block_hash)
            result[name] = rpc.validate_runtime(
                "0x" + code.hex(), expected_sha256=record["runtimeSha256"],
                expected_keccak256=record["runtimeKeccak256"],
            )
        return result

    @contextmanager
    def _locked_run(self, loaded: LoadedManifest, *, create: bool, fresh: bool = False):
        if fresh:
            run = RunDirectory.create(self.run_dir)
        elif create and not os.path.lexists(self.run_dir):
            run = RunDirectory.create(self.run_dir)
        else:
            run = RunDirectory.open(self.run_dir)
        try:
            with RunLock(run):
                try:
                    journal = Journal.load(run, manifest_sha256=loaded.sha256)
                except JournalError:
                    if not create or os.path.lexists(run.path / "journal.json"):
                        raise
                    journal = Journal.create(
                        run, run_id=run.path.name, manifest_sha256=loaded.sha256,
                        stage_ids=[stage["id"] for stage in loaded.document["stages"]],
                    )
                yield run, journal
        finally:
            run.close()

    def _stage(self, loaded: LoadedManifest, stage_id: str) -> dict:
        matches = [stage for stage in loaded.document["stages"] if stage["id"] == stage_id]
        if len(matches) != 1:
            raise RunnerError("unknown or duplicate stage")
        return matches[0]

    def _require_next(self, loaded: LoadedManifest, journal: Journal, stage_id: str, *, simulate: bool) -> dict:
        stage = self._stage(loaded, stage_id)
        record = journal.record(stage_id)
        if record["state"] in TERMINAL_STATES:
            return stage
        if simulate and record["state"] != "PENDING":
            raise RunnerError("simulate requires the next PENDING stage")
        for dependency in stage["dependsOn"]:
            if journal.record(dependency)["state"] not in TERMINAL_STATES:
                raise RunnerError("stage predecessor is not readback verified")
        return stage

    def _manifest_bytes(self, loaded: LoadedManifest) -> bytes:
        try:
            relative = self.manifest_path.relative_to(self.root).as_posix()
            raw = read_contained(self.root, relative)
        except (ValueError, ManifestError):
            candidate = self.manifest_path.absolute()
            raw = read_contained(Path(candidate.anchor), candidate.relative_to(candidate.anchor).as_posix())
        if sha256(raw) != loaded.sha256:
            raise RunnerError("manifest exact-byte drift")
        return raw

    def preflight(self, *, through: str, rpc_url: str | None = None) -> dict:
        loaded = self.accepted("preflight")
        stage_ids = [stage["id"] for stage in loaded.document["stages"]]
        if through not in stage_ids:
            raise RunnerError("preflight through-stage is unknown")
        artifacts = self.artifacts(loaded)
        with self._locked_run(loaded, create=True) as (run, journal):
            run.atomic_write_bytes("manifest.json", self._manifest_bytes(loaded))
            for name, artifact in artifacts.items():
                run.atomic_write_bytes("artifacts/" + name + ".json", artifact.raw_bytes)
            client = self._client(loaded, rpc_url)
            if client.chain_id() != 11155111:
                raise RunnerError("preflight chain mismatch")
            block = client.block("latest")
            canonical = self._check_canonical(client, loaded, block["hash"])
            roles = {}
            balances = {}
            for role, signer in loaded.document["signers"].items():
                nonce = client.transaction_count(signer["address"], block["hash"])
                balance = client.balance(signer["address"], block["hash"])
                role_stages = [stage for stage in loaded.document["stages"] if stage["senderRole"] == role]
                unresolved = [stage for stage in role_stages if journal.record(stage["id"])["state"] not in TERMINAL_STATES]
                expected_nonce = int(unresolved[0]["nonce"]) if unresolved else int(role_stages[-1]["nonce"]) + 1
                if nonce != expected_nonce:
                    raise RunnerError("unexpected role nonce: " + role)
                require_role_budget(role, balance, 0, loaded.document["policies"])
                balances[role] = balance
                roles[role] = {"address": signer["address"], "nonce": nonce, "balanceWei": str(balance)}
            unfunded = [role for role in ("curatorA", "curatorB") if balances[role] == 0]
            lifecycle_required = stage_ids.index(through) >= stage_ids.index("S26.commitA")
            if lifecycle_required and unfunded:
                raise RunnerError("curator funding is insufficient for requested lifecycle")
            lifecycle_status = "LIFECYCLE_BLOCKED_UNFUNDED_CURATORS" if unfunded else "CURATORS_FUNDED_AT_PINNED_BLOCK"
            hook_vacant = None
            if journal.record("S11.hook")["state"] == "PENDING":
                hook_vacant = client.code(loaded.document["hook"]["predictedAddress"], block["hash"]) == b""
                if not hook_vacant:
                    raise RunnerError("Hook prediction is occupied")
            report = {
                "schema": "ensemblelp.ethereum-sepolia.preflight.v1",
                "status": "PASS",
                "manifestSha256": loaded.sha256,
                "sourceSetRootSha256": loaded.document["sources"]["executionRootHash"],
                "artifactSetRootSha256": loaded.document["reviewBinding"]["executionArtifactSetRootSha256"],
                "chainId": 11155111,
                "pinnedBlock": {key: block[key] for key in ("number", "hash", "timestamp")},
                "canonicalRuntime": canonical,
                "roles": roles,
                "through": through,
                "hookVacant": hook_vacant,
                "lifecycleStatus": lifecycle_status,
                "budget": "EXACT_REMAINING_SIMULATION_COST_REQUIRED_BEFORE_BROADCAST",
            }
            evidence.write_public_json(run, "evidence/preflight.json", report)
            return report

    def fork_rehearsal(self, *, rpc_url: str | None = None) -> dict:
        loaded = self.accepted("fork-rehearsal")
        if self.fork_backend is None:
            raise RunnerError("fork rehearsal requires an explicit isolated backend")
        artifacts = self.artifacts(loaded)
        with self._locked_run(loaded, create=True, fresh=True) as (run, _journal):
            result = self.fork_backend(
                document=loaded.document, artifacts=artifacts, run=run, rpc_url=rpc_url,
            )
            if not isinstance(result, dict):
                raise RunnerError("fork backend returned invalid evidence")
            evidence.write_public_json(run, "evidence/fork.json", result)
            return result

    def _private_calldata(self, loaded: LoadedManifest, run: RunDirectory, stage: dict, planner: Planner) -> tuple[str, list[str]]:
        if stage["operation"] != "reveal":
            return stage["expectedCalldata"]["data"], []
        private = evidence.PrivateReveals.load(run, loaded.document, manifest_sha256=loaded.sha256)
        salt = private.salt(stage["senderRole"])
        data = planner.build_private_reveal(stage["id"], salt)
        return data, [salt, salt[2:], data, data[2:]]

    @staticmethod
    def _rpc_transaction(transaction: dict, data: str) -> dict:
        return {
            "from": transaction["from"], "to": transaction["to"],
            "nonce": rpc.quantity(transaction["nonce"]),
            "value": rpc.quantity(transaction["value"]), "data": data,
        }

    def simulate(self, *, stage_id: str, rpc_url: str | None = None) -> dict:
        loaded = self.accepted("simulate")
        if self.dry_run is None:
            raise RunnerError("simulation requires an explicit isolated dry-run backend")
        artifacts = self.artifacts(loaded)
        planner = Planner(loaded.document, artifacts)
        with self._locked_run(loaded, create=False) as (run, journal):
            stage = self._stage(loaded, stage_id)
            if journal.record(stage_id)["state"] in TERMINAL_STATES:
                return journal.completed_noop(stage_id)
            self._require_next(loaded, journal, stage_id, simulate=True)
            client = self._client(loaded, rpc_url)
            if client.chain_id() != 11155111:
                raise RunnerError("simulation chain mismatch")
            block = client.block("latest")
            self._check_canonical(client, loaded, block["hash"])
            public = planner.public_transaction(stage_id)
            data, canaries = self._private_calldata(loaded, run, stage, planner)
            call = self._rpc_transaction(public, data)
            returned = client.eth_call(call, block["hash"])
            estimated = client.estimate_gas(call, block["hash"])
            fees = compute_gas_fees(
                estimated_gas=estimated, base_fee=block["baseFeePerGas"],
                suggested_priority_fee=client.max_priority_fee(),
                block_gas_limit=block["gasLimit"], policies=loaded.document["policies"],
            )
            dry = self.dry_run(
                transaction=public, calldata=data, block=block, run=run,
            )
            if not isinstance(dry, dict) or set(dry) != {"returnData", "logs", "preReadCalls", "postReadCalls"}:
                raise SimulationMismatch("dry-run evidence shape mismatch")
            expected_return = "0x" + returned.hex()
            if dry["returnData"] != expected_return:
                raise SimulationMismatch("direct and dry-run return data differ")
            now = _utcnow()
            expiry = min(
                now + timedelta(seconds=loaded.document["validity"]["maxSimulationAgeSeconds"]),
                evidence._time(loaded.document["validity"]["expiresAt"]),
            )
            record = {
                "schema": evidence.SIMULATION_SCHEMA,
                "manifestSha256": loaded.sha256,
                "sourceSetRootSha256": loaded.document["sources"]["executionRootHash"],
                "artifactSetRootSha256": loaded.document["reviewBinding"]["executionArtifactSetRootSha256"],
                "stageId": stage_id,
                "transaction": public,
                "pinnedBlock": {key: block[key] for key in ("number", "hash", "timestamp")},
                "canonicalRuntime": copy.deepcopy(loaded.document["chain"]["canonical"]),
                "expectedReturnData": expected_return,
                "expectedLogs": dry["logs"],
                "preReadCalls": dry["preReadCalls"],
                "postReadCalls": dry["postReadCalls"],
                "gas": {"estimatedGas": estimated, **fees},
                "createdAt": _rfc3339(now),
                "expiresAt": _rfc3339(expiry),
            }
            evidence.validate_simulation(
                record, loaded.document, manifest_sha256=loaded.sha256,
                stage_id=stage_id, now=now, current_block=block["number"],
            )
            digest = evidence.write_public_json(
                run, "simulations/" + stage_id + ".json", record, canaries=canaries,
            )
            journal.transition(stage_id, "SIMULATED", simulation_sha256=digest, canaries=canaries)
            return record

    def _authorization(self, loaded: LoadedManifest, run: RunDirectory, stage_id: str, path: Path) -> dict:
        candidate = path if path.is_absolute() else self.root / path
        raw = read_contained(Path(candidate.anchor), candidate.absolute().relative_to(candidate.anchor).as_posix())
        authorization = parse_json(raw)
        fork = run.read_json("evidence/fork.json")
        preflight = run.read_json("evidence/preflight.json")
        evidence.validate_broadcast_authorization(
            authorization, loaded.document, manifest_sha256=loaded.sha256,
            manifest_path=loaded.document["broadcastAuthorizationPath"].replace("BROADCAST-AUTHORIZATION.json", "MANIFEST.json"),
            run_id=run.path.name, stage_id=stage_id,
            fork_evidence_sha256=sha256(canonical_json(fork)),
            preflight_evidence_sha256=sha256(canonical_json(preflight)),
        )
        return authorization

    def broadcast(self, stage_id: str, *, authorization_path: Path, rpc_url: str | None = None) -> dict:
        loaded = self.accepted("broadcast")
        with self._locked_run(loaded, create=False) as (run, journal):
            record = journal.record(stage_id)
            if record["state"] in TERMINAL_STATES:
                return journal.completed_noop(stage_id)
            stage = self._require_next(loaded, journal, stage_id, simulate=False)
            if record["state"] in ("SIGNING", "SUBMITTED"):
                if self.resume_reconciler is None:
                    raise OutcomeUnknown("resume requires exact transaction reconciliation")
                decision = self.resume_reconciler(stage_id=stage_id, record=record, run=run)
                if decision != "RECONCILE_RECEIPT":
                    journal.transition(stage_id, "OUTCOME_UNKNOWN")
                    raise OutcomeUnknown("manual reconciliation is required")
            elif record["state"] != "SIMULATED":
                raise RunnerError("broadcast requires a matching SIMULATED stage")
            artifacts = self.artifacts(loaded)
            planner = Planner(loaded.document, artifacts)
            client = self._client(loaded, rpc_url)
            current = client.block("latest")
            simulation = run.read_json("simulations/" + stage_id + ".json")
            evidence.validate_simulation(
                simulation, loaded.document, manifest_sha256=loaded.sha256,
                stage_id=stage_id, current_block=current["number"],
            )
            authorization = self._authorization(loaded, run, stage_id, authorization_path)
            public = planner.public_transaction(stage_id)
            data, canaries = self._private_calldata(loaded, run, stage, planner)
            if record["state"] == "SIMULATED":
                if self.signer is None:
                    raise RunnerError("broadcast requires an encrypted-account signer")
                journal.transition(
                    stage_id, "SIGNING", simulation_sha256=evidence.simulation_digest(simulation),
                    evidence={"authorizationSha256": sha256(canonical_json(authorization))}, canaries=canaries,
                )
                submitted = self.signer(
                    stage_id=stage_id, transaction=public, calldata=data,
                    simulation=simulation, run=run,
                )
                if not isinstance(submitted, dict):
                    raise OutcomeUnknown("signer returned no transaction identity")
                transaction_hash = submitted.get("transactionHash")
                journal.transition(
                    stage_id, "SUBMITTED", transaction_hash=transaction_hash,
                    simulation_sha256=evidence.simulation_digest(simulation), canaries=canaries,
                )
            transaction_hash = journal.record(stage_id)["transactionHash"]
            transaction = client.transaction(transaction_hash)
            receipt = client.receipt(transaction_hash)
            expected = dict(public)
            expected["data"] = data
            if public["to"] is None:
                expected["contractAddress"] = loaded.document["deployments"][stage["typedOperation"]["artifact"]]["address"]
            validated = rpc.validate_receipt(
                receipt, transaction, expected=expected,
                gas_limit=simulation["gas"]["gasLimit"],
            )
            journal.transition(
                stage_id, "INCLUDED", transaction_hash=transaction_hash,
                simulation_sha256=evidence.simulation_digest(simulation),
                evidence={"receipt": validated}, canaries=canaries,
            )
            if self.readback is None:
                raise ReceiptReadbackError("receipt is included but readback proof is unavailable")
            proof = self.readback(
                stage_id=stage_id, receipt=validated, simulation=simulation, block=current,
            )
            if not isinstance(proof, dict):
                raise ReceiptReadbackError("readback proof is invalid")
            evidence.validate_stage_timing(loaded.document, stage_id, proof)
            evidence.assert_public(proof, canaries)
            return journal.transition(
                stage_id, "READBACK_VERIFIED", transaction_hash=transaction_hash,
                simulation_sha256=evidence.simulation_digest(simulation),
                evidence={"receipt": validated, "readback": proof}, canaries=canaries,
            )

    def verify(self, *, rpc_url: str | None = None, require_finalized: bool = False) -> dict:
        loaded = self.accepted("verify")
        self.artifacts(loaded)
        with self._locked_run(loaded, create=False) as (run, journal):
            client = self._client(loaded, rpc_url)
            if client.chain_id() != 11155111:
                raise ReceiptReadbackError("verification chain mismatch")
            latest = client.block("latest")
            self._check_canonical(client, loaded, latest["hash"])
            finalized = client.block("finalized") if require_finalized else None
            verified = []
            for stage in loaded.document["stages"]:
                stage_id = stage["id"]
                record = journal.record(stage_id)
                if not record["transactionHash"]:
                    continue
                simulation = run.read_json("simulations/" + stage_id + ".json")
                planner = Planner(loaded.document, self._artifacts)
                data, canaries = self._private_calldata(loaded, run, stage, planner)
                expected = planner.public_transaction(stage_id)
                expected["data"] = data
                if expected["to"] is None:
                    expected["contractAddress"] = loaded.document["deployments"][stage["typedOperation"]["artifact"]]["address"]
                receipt = rpc.validate_receipt(
                    client.receipt(record["transactionHash"]), client.transaction(record["transactionHash"]),
                    expected=expected, gas_limit=simulation["gas"]["gasLimit"],
                )
                if require_finalized:
                    receipt_block = client.block(receipt["blockNumber"])
                    rpc.require_finalized(receipt, finalized_block=finalized, receipt_block=receipt_block)
                if self.readback is not None:
                    proof = self.readback(stage_id=stage_id, receipt=receipt, simulation=simulation, block=latest)
                    if not isinstance(proof, dict):
                        raise ReceiptReadbackError("readback proof is invalid")
                    evidence.validate_stage_timing(loaded.document, stage_id, proof)
                    evidence.assert_public(proof, canaries)
                    if record["state"] == "INCLUDED":
                        journal.transition(stage_id, "READBACK_VERIFIED", evidence={"receipt": receipt, "readback": proof}, canaries=canaries)
                if require_finalized and journal.record(stage_id)["state"] == "READBACK_VERIFIED":
                    journal.transition(stage_id, "FINALIZED", evidence={"receipt": receipt}, canaries=canaries)
                verified.append(receipt)
            return {
                "schema": "ensemblelp.ethereum-sepolia.verification.v1",
                "status": "PASS", "manifestSha256": loaded.sha256,
                "verifiedReceipts": len(verified), "finalized": require_finalized,
                "receipts": verified,
            }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ethereum_sepolia.py")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("preflight", "fork-rehearsal", "simulate", "broadcast", "verify"):
        command = commands.add_parser(name)
        command.add_argument("--manifest", required=True, type=Path)
        command.add_argument("--run-dir", required=True, type=Path)
        command.add_argument("--rpc-url")
        if name == "preflight":
            command.add_argument("--through", default="S39.fullExit")
        if name in ("simulate", "broadcast"):
            command.add_argument("--stage", required=True)
        if name == "broadcast":
            command.add_argument("--authorization", required=True, type=Path)
        if name == "verify":
            command.add_argument("--require-finalized", action="store_true")
    return parser


def main(argv: list[str] | None = None, *, runner_factory=None, stdout=None, stderr=None) -> int:
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr
    args = build_parser().parse_args(argv)
    try:
        if runner_factory is None:
            runner = SepoliaRunner(Path.cwd(), args.manifest, args.run_dir)
        else:
            runner = runner_factory(args)
        if args.command == "preflight":
            result = runner.preflight(through=args.through, rpc_url=args.rpc_url)
        elif args.command == "fork-rehearsal":
            result = runner.fork_rehearsal(rpc_url=args.rpc_url)
        elif args.command == "simulate":
            result = runner.simulate(stage_id=args.stage, rpc_url=args.rpc_url)
        elif args.command == "broadcast":
            result = runner.broadcast(args.stage, authorization_path=args.authorization, rpc_url=args.rpc_url)
        else:
            result = runner.verify(rpc_url=args.rpc_url, require_finalized=args.require_finalized)
        stdout.write(compact_json(result).decode("utf-8") + "\n")
        return EXIT_PASS
    except RunnerError as exc:
        stderr.write("ERROR: " + str(exc) + "\n")
        return exc.exit_code
    except (ManifestError, PlanError, artifact_support.ArtifactError, JournalError, evidence.EvidenceError, keystore.KeystoreError, rpc.RpcError) as exc:
        if isinstance(exc, rpc.RpcError) and str(exc).startswith("RPC_URL_REJECTED:"):
            message = str(exc)
        elif isinstance(exc, JournalError) and str(exc) == "LOCK_HELD":
            message = "LOCK_HELD"
        else:
            labels = {
                ManifestError: "MANIFEST_REJECTED", PlanError: "PLAN_REJECTED",
                artifact_support.ArtifactError: "ARTIFACT_REJECTED",
                JournalError: "JOURNAL_REJECTED", evidence.EvidenceError: "EVIDENCE_REJECTED",
                keystore.KeystoreError: "KEYSTORE_REJECTED", rpc.RpcError: "RPC_REJECTED",
            }
            message = next(label for kind, label in labels.items() if isinstance(exc, kind))
        stderr.write("ERROR: " + message + "\n")
        return EXIT_BLOCKED
    except Exception:
        stderr.write("ERROR: OTHER_FAIL_CLOSED_ERROR\n")
        return EXIT_OTHER


if __name__ == "__main__":
    raise SystemExit(main())
