"""Strict offline evidence records and private reveal storage.

Public records are canonical JSON and are rejected, rather than redacted, when
private field names or caller-supplied synthetic canaries occur anywhere.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
import re
import secrets
from typing import Any

from .manifest import (
    ManifestError, canonical_json, compact_json, parse_hex, parse_json,
    parse_rfc3339, parse_uint, read_contained, read_contained_at, sha256,
    source_root,
)


class EvidenceError(ValueError):
    """An evidence, secrecy, freshness, or authorization invariant failed."""


_PRIVATE_KEYS = {
    "salt", "rawcalldata", "privatereveal", "password", "privatekey",
    "seed", "mnemonic", "secret",
}


def assert_public(value: Any, canaries: list[str] | tuple[str, ...] = ()) -> None:
    """Fail closed before a value can reach a public evidence stream."""
    def walk(item: Any) -> None:
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise EvidenceError("public evidence keys must be strings")
                normalized = re.sub(r"[^a-z]", "", key.lower())
                if normalized in _PRIVATE_KEYS or normalized.endswith("salt") or normalized in {"salts", "revealsalts"}:
                    raise EvidenceError("private field in public evidence")
                walk(child)
        elif isinstance(item, list):
            for child in item:
                walk(child)

    walk(value)
    try:
        raw = compact_json(value)
    except ManifestError as exc:
        raise EvidenceError("public evidence is not canonical JSON") from exc
    for canary in canaries:
        if not isinstance(canary, str) or not canary:
            raise EvidenceError("secret canaries must be nonempty strings")
        if canary.encode("utf-8") in raw:
            raise EvidenceError("secret canary in public evidence")


def public_json(value: Any, canaries: list[str] | tuple[str, ...] = ()) -> bytes:
    assert_public(value, canaries)
    return canonical_json(value)


def write_public_json(run, relative: str, value: Any, *, canaries=()) -> str:
    """Atomically write a canonical public record inside an owned run."""
    raw = public_json(value, canaries)
    # Serialize and check before opening the output.  RunDirectory performs the
    # descriptor-relative, no-follow atomic write and returns the same digest.
    digest = run.atomic_write_json(relative, value)
    if digest != sha256(raw):
        raise EvidenceError("public evidence digest mismatch")
    return digest


PRIVATE_REVEAL_SCHEMA = "ensemblelp.ethereum-sepolia.private-reveals.v1"
PUBLIC_REVEAL_SCHEMA = "ensemblelp.ethereum-sepolia.reveal-binding.v1"
PRIVATE_REVEAL_PATH = "private/reveals.json"


def read_private_json(run, relative: str) -> Any:
    """Read an owned 0600 JSON input beneath the held run descriptor."""
    try:
        raw = read_contained_at(
            run.fd, relative, max_bytes=1024 * 1024,
            require_owner=True, required_mode=0o600,
        )
        return parse_json(raw)
    except ManifestError as exc:
        raise EvidenceError("private input is unavailable or invalid") from None


def _private_expected(document: dict, manifest_sha256: str, salts: dict[str, str]) -> dict:
    from .plan import compute_commitment, compute_q_hash

    if not re.fullmatch(r"[0-9a-f]{64}", manifest_sha256 or ""):
        raise EvidenceError("invalid private reveal manifest binding")
    lifecycle = document["lifecycle"]
    pool = document["pool"]
    reveals = {}
    for role, label in (("curatorA", "forecastA"), ("curatorB", "forecastB")):
        forecast = lifecycle[label]
        if forecast["saltRef"] != PRIVATE_REVEAL_PATH + "#" + role:
            raise EvidenceError("private reveal saltRef drift")
        salt = salts.get(role)
        try:
            raw_salt = parse_hex(salt)
        except ManifestError:
            raise EvidenceError("private reveal salt encoding is invalid") from None
        if len(raw_salt) != 32:
            raise EvidenceError("private reveal salt length is invalid")
        reveals[role] = {
            "curator": document["signers"][role]["address"],
            "qHash": compute_q_hash(forecast["qWad"]),
            "commitment": compute_commitment(document, role, forecast["qWad"], salt),
            "salt": salt,
        }
    return {
        "schema": PRIVATE_REVEAL_SCHEMA,
        "manifestSha256": manifest_sha256,
        "chainId": document["chain"]["chainId"],
        "hook": document["deployments"]["EnsembleHook"]["address"],
        "poolId": pool["poolId"],
        "epoch": lifecycle["epoch"],
        "gridHash": pool["gridHash"],
        "rosterHash": pool["rosterHash"],
        "reveals": reveals,
    }


class PrivateReveals:
    """Descriptor-loaded salts whose public views contain hashes only."""

    def __init__(self, document: dict):
        self._document = document

    @classmethod
    def create(
        cls, run, document: dict, *, manifest_sha256: str,
        salts: dict[str, str] | None = None, random_bytes=secrets.token_bytes,
    ) -> "PrivateReveals":
        target = run.path / PRIVATE_REVEAL_PATH
        if os.path.lexists(target):
            loaded = cls.load(run, document, manifest_sha256=manifest_sha256)
            if salts is not None and any(loaded.salt(role) != salts.get(role) for role in ("curatorA", "curatorB")):
                raise EvidenceError("private reveal reuse salt mismatch")
            return loaded
        if salts is None:
            salts = {role: "0x" + random_bytes(32).hex() for role in ("curatorA", "curatorB")}
        if set(salts) != {"curatorA", "curatorB"}:
            raise EvidenceError("private reveal role set mismatch")
        expected = _private_expected(document, manifest_sha256, salts)
        run.atomic_write_json(PRIVATE_REVEAL_PATH, expected)
        return cls.load(run, document, manifest_sha256=manifest_sha256)

    @classmethod
    def load(cls, run, document: dict, *, manifest_sha256: str) -> "PrivateReveals":
        stored = read_private_json(run, PRIVATE_REVEAL_PATH)
        if not isinstance(stored, dict) or set(stored) != {
            "schema", "manifestSha256", "chainId", "hook", "poolId", "epoch",
            "gridHash", "rosterHash", "reveals",
        } or not isinstance(stored.get("reveals"), dict) or set(stored["reveals"]) != {"curatorA", "curatorB"}:
            raise EvidenceError("private reveal record shape")
        salts = {}
        for role, record in stored["reveals"].items():
            if not isinstance(record, dict) or set(record) != {"curator", "qHash", "commitment", "salt"}:
                raise EvidenceError("private reveal entry shape")
            salts[role] = record["salt"]
        expected = _private_expected(document, manifest_sha256, salts)
        if stored != expected:
            raise EvidenceError("private reveal binding mismatch")
        return cls(stored)

    def salt(self, role: str) -> str:
        if role not in ("curatorA", "curatorB"):
            raise EvidenceError("unknown curator role")
        return self._document["reveals"][role]["salt"]

    def public_record(self, role: str) -> dict:
        if role not in ("curatorA", "curatorB"):
            raise EvidenceError("unknown curator role")
        entry = {key: value for key, value in self._document["reveals"][role].items() if key != "salt"}
        result = {
            "schema": PUBLIC_REVEAL_SCHEMA,
            "manifestSha256": self._document["manifestSha256"],
            "chainId": self._document["chainId"],
            "hook": self._document["hook"],
            "poolId": self._document["poolId"],
            "epoch": self._document["epoch"],
            "gridHash": self._document["gridHash"],
            "rosterHash": self._document["rosterHash"],
            "role": role,
            "binding": entry,
        }
        assert_public(result, [self.salt(role), self.salt(role)[2:]])
        return result


SIMULATION_SCHEMA = "ensemblelp.ethereum-sepolia.simulation.v1"
AUTHORIZATION_SCHEMA = "ensemblelp.ethereum-sepolia.broadcast-authorization.v1"
SIMULATION_KEYS = {
    "schema", "manifestSha256", "sourceSetRootSha256", "artifactSetRootSha256",
    "stageId", "transaction", "pinnedBlock", "canonicalRuntime",
    "expectedReturnData", "expectedLogs", "preReadCalls", "postReadCalls",
    "gas", "createdAt", "expiresAt",
}
AUTHORIZATION_KEYS = {
    "schema", "chainId", "manifestPath", "manifestSha256", "runId",
    "forkEvidenceSha256", "preflightEvidenceSha256", "approvedStages",
    "notBefore", "expiresAt", "maxDeployerCostWei", "maxCuratorCostWei",
    "publicationApproved", "submissionApproved", "coordinatorModel", "userDirective",
}


def simulation_digest(record: dict) -> str:
    assert_public(record)
    return sha256(canonical_json(record))


def _time(value: Any) -> datetime:
    try:
        return parse_rfc3339(value)
    except ManifestError:
        raise EvidenceError("invalid evidence timestamp") from None


def _integer(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise EvidenceError("evidence integer is invalid")
    return value


def validate_simulation(
    record: dict, document: dict, *, manifest_sha256: str, stage_id: str,
    now: datetime | None = None, current_block: int,
) -> dict:
    """Validate the complete public simulation binding for one exact stage."""
    if document.get("status") != "ACCEPTED_FOR_EXECUTION":
        raise EvidenceError("simulation requires ACCEPTED_FOR_EXECUTION")
    if not isinstance(record, dict) or set(record) != SIMULATION_KEYS or record.get("schema") != SIMULATION_SCHEMA:
        raise EvidenceError("simulation record shape")
    if record["manifestSha256"] != manifest_sha256 or record["stageId"] != stage_id:
        raise EvidenceError("simulation manifest/stage mismatch")
    if record["sourceSetRootSha256"] != document["sources"]["executionRootHash"] or record["artifactSetRootSha256"] != document["reviewBinding"]["executionArtifactSetRootSha256"]:
        raise EvidenceError("simulation source/artifact root mismatch")
    stages = {stage["id"]: stage for stage in document["stages"]}
    if stage_id not in stages:
        raise EvidenceError("simulation stage is unknown")
    stage = stages[stage_id]
    transaction = {
        "chainId": document["chain"]["chainId"], "stageId": stage_id,
        "from": stage["from"], "to": stage["to"], "nonce": int(stage["nonce"]), "value": 0,
    }
    if stage["operation"] == "reveal":
        transaction["expectedCalldata"] = dict(stage["expectedCalldata"])
    else:
        transaction["data"] = stage["expectedCalldata"]["data"]
    if record["transaction"] != transaction:
        raise EvidenceError("simulation exact transaction mismatch")
    block = record["pinnedBlock"]
    if not isinstance(block, dict) or set(block) != {"number", "hash", "timestamp"}:
        raise EvidenceError("simulation pinned block shape")
    number = _integer(block["number"])
    _integer(block["timestamp"])
    try:
        if len(parse_hex(block["hash"])) != 32:
            raise EvidenceError("simulation pinned block hash length")
        parse_hex(record["expectedReturnData"])
    except ManifestError:
        raise EvidenceError("simulation hex evidence is invalid") from None
    current_block = _integer(current_block)
    validity = document["validity"]
    if current_block < number or current_block - number > validity["maxSimulationBlocks"]:
        raise EvidenceError("simulation block freshness mismatch")
    if record["canonicalRuntime"] != document["chain"]["canonical"]:
        raise EvidenceError("simulation canonical runtime mismatch")
    for key in ("expectedLogs", "preReadCalls", "postReadCalls"):
        if not isinstance(record[key], list):
            raise EvidenceError("simulation " + key + " must be an array")
    gas = record["gas"]
    gas_keys = {"estimatedGas", "gasLimit", "priorityFeePerGas", "maxFeePerGas", "maxPriorityFeePerGas", "worstCaseCostWei"}
    if not isinstance(gas, dict) or set(gas) != gas_keys:
        raise EvidenceError("simulation gas shape")
    values = {key: _integer(value) for key, value in gas.items()}
    if values["estimatedGas"] == 0:
        raise EvidenceError("simulation estimated gas is zero")
    policies = document["policies"]
    expected_limit = (values["estimatedGas"] * policies["gasLimitHeadroomBps"] + 9999) // 10000
    if values["gasLimit"] != expected_limit or values["gasLimit"] > parse_uint(policies["maxGasPerTransaction"]):
        raise EvidenceError("simulation gas limit mismatch")
    if values["priorityFeePerGas"] != values["maxPriorityFeePerGas"] or values["priorityFeePerGas"] > parse_uint(policies["absoluteMaxPriorityFeePerGasWei"]):
        raise EvidenceError("simulation priority fee mismatch")
    if values["maxFeePerGas"] > parse_uint(policies["absoluteMaxFeePerGasWei"]) or values["worstCaseCostWei"] != values["gasLimit"] * values["maxFeePerGas"]:
        raise EvidenceError("simulation fee/cost mismatch")
    observed = _time(record["createdAt"])
    expires = _time(record["expiresAt"])
    manifest_expires = _time(document["validity"]["expiresAt"])
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise EvidenceError("simulation current time requires an offset")
    if observed > current or (current - observed).total_seconds() > validity["maxSimulationAgeSeconds"]:
        raise EvidenceError("simulation is stale")
    if expires <= current or expires > manifest_expires:
        raise EvidenceError("simulation expiry is invalid")
    assert_public(record)
    return record


def validate_broadcast_authorization(
    record: dict, document: dict, *, manifest_sha256: str, manifest_path: str,
    run_id: str, stage_id: str, fork_evidence_sha256: str,
    preflight_evidence_sha256: str, now: datetime | None = None,
) -> dict:
    """Require a separate exact, scoped, unexpired broadcast authorization."""
    if document.get("status") != "ACCEPTED_FOR_EXECUTION":
        raise EvidenceError("authorization requires ACCEPTED_FOR_EXECUTION")
    if not isinstance(record, dict) or set(record) != AUTHORIZATION_KEYS or record.get("schema") != AUTHORIZATION_SCHEMA:
        raise EvidenceError("broadcast authorization shape")
    if record["chainId"] != 11155111 or record["manifestPath"] != manifest_path or record["manifestSha256"] != manifest_sha256:
        raise EvidenceError("broadcast authorization chain/manifest mismatch")
    if record["runId"] != run_id or not re.fullmatch(r"[A-Za-z0-9._-]+", run_id):
        raise EvidenceError("broadcast authorization run mismatch")
    if record["forkEvidenceSha256"] != fork_evidence_sha256 or record["preflightEvidenceSha256"] != preflight_evidence_sha256:
        raise EvidenceError("broadcast authorization evidence mismatch")
    for key in ("manifestSha256", "forkEvidenceSha256", "preflightEvidenceSha256"):
        if not isinstance(record[key], str) or not re.fullmatch(r"[0-9a-f]{64}", record[key]):
            raise EvidenceError("broadcast authorization digest shape")
    known = [stage["id"] for stage in document["stages"]]
    approved = record["approvedStages"]
    if not isinstance(approved, list) or not approved or len(approved) != len(set(approved)) or any(stage not in known for stage in approved) or stage_id not in approved:
        raise EvidenceError("broadcast authorization stage scope mismatch")
    current = now or datetime.now(timezone.utc)
    not_before = _time(record["notBefore"])
    expires = _time(record["expiresAt"])
    if current.tzinfo is None or not_before > current or expires <= current or expires > _time(document["validity"]["expiresAt"]):
        raise EvidenceError("broadcast authorization validity mismatch")
    try:
        deployer_cap = parse_uint(record["maxDeployerCostWei"])
        curator_cap = parse_uint(record["maxCuratorCostWei"])
        if deployer_cap > parse_uint(document["policies"]["maxDeployerCostWei"]) or curator_cap > parse_uint(document["policies"]["maxCuratorCostWei"]):
            raise EvidenceError("broadcast authorization cost cap exceeds manifest")
    except ManifestError:
        raise EvidenceError("broadcast authorization cost cap is invalid") from None
    if record["publicationApproved"] is not False or record["submissionApproved"] is not False:
        raise EvidenceError("publication and submission remain forbidden")
    if record["coordinatorModel"] != "Kimi K3.1 Pro" or record["userDirective"] != "Ethereum Sepolia testnet deployment only":
        raise EvidenceError("broadcast authorization model/directive mismatch")
    assert_public(record)
    return record


def source_snapshot(root: Path, paths: list[str] | tuple[str, ...]) -> dict:
    """Hash an exact path set through the shared contained-open primitive."""
    if not isinstance(paths, (list, tuple)) or not paths or len(paths) != len(set(paths)):
        raise EvidenceError("source snapshot paths must be nonempty and unique")
    files = {}
    try:
        for path in paths:
            files[path] = sha256(read_contained(root, path))
        return {"files": files, "rootSha256": source_root(files)}
    except (ManifestError, TypeError):
        raise EvidenceError("source snapshot is unavailable or invalid") from None


def artifact_snapshot(root: Path, declared: dict[str, dict]) -> dict:
    """Recompute exact file, ABI, template, and artifact-set identities."""
    from .artifacts import (
        ARTIFACT_ROOT_FIELDS, ArtifactError, abi_sha256, artifact_set_root,
        load_artifact_bytes, zero_linked_template,
    )

    if not isinstance(declared, dict) or not declared:
        raise EvidenceError("artifact snapshot requires named records")
    records = {}
    try:
        for name, record in declared.items():
            raw = read_contained(root, record["path"])
            artifact = load_artifact_bytes(raw)
            actual = {
                "path": record["path"],
                "sha256": sha256(raw),
                "abiSha256": abi_sha256(artifact),
                "creationTemplateSha256": sha256(zero_linked_template(artifact["bytecode"])),
                "runtimeTemplateSha256": sha256(zero_linked_template(artifact["deployedBytecode"])),
            }
            if any(record.get(field) != actual[field] for field in ARTIFACT_ROOT_FIELDS):
                raise EvidenceError("artifact snapshot mismatch: " + name)
            records[name] = actual
        return {"records": records, "rootSha256": artifact_set_root(records)}
    except (ManifestError, ArtifactError, KeyError, TypeError):
        raise EvidenceError("artifact snapshot is unavailable or invalid") from None


def validate_stage_timing(document: dict, stage_id: str, proof: dict) -> None:
    """Recompute exact time predicates from authenticated receipt/readback data."""
    from .plan import PlanError, validate_observation

    if not isinstance(proof, dict):
        raise EvidenceError("receipt timing proof must be an object")
    if stage_id == "S32.applyFiveRange":
        try:
            validate_observation(document["lifecycle"]["config"], proof)
        except (PlanError, KeyError, TypeError):
            raise EvidenceError("actual observation is not exactly 900 seconds") from None
        return
    predicates = {
        "S28.beginReveal": ("commitDeadline", 0),
        "S31.lockCohort": ("revealDeadline", 0),
        "S36.requestClose": ("observationEndsAt", 0),
        "S37.finalize": ("observationEndsAt", document["lifecycle"]["config"]["callbackGracePeriod"]),
    }
    if stage_id not in predicates:
        return
    field, grace = predicates[stage_id]
    try:
        timestamp = _integer(proof["blockTimestamp"])
        threshold = _integer(proof[field])
    except KeyError:
        raise EvidenceError("receipt timing proof is incomplete") from None
    if timestamp < threshold + grace:
        raise EvidenceError("receipt time predicate is not satisfied")
