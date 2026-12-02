"""Strict manifest-v5 parsing, exact-byte roots, and one-way review bindings."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from typing import Any

import jsonschema
from eth_utils import keccak


CHAIN_ID = 11155111
DESIGN06_PATH = "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-06.md"
DESIGN06_SHA256 = "cec38d115897b5fb20c99e6d47be9e0955116a4af638fb54aaa0a03098dcb6e3"
DESIGN_REVIEW_PATH = "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-REVIEW-06.md"
DESIGN_REVIEW_SHA256 = "899decb939e1973d968267d8bc7d61eb0a0d8391f1a9a00a5b48f6230817446c"
DESIGN_FREEZE_ROOT = "2325dba672fca82d346430b2bb6a39a8cd78f9a4f3685dc57785f824d9ee6e78"
EXAMPLE06_PATH = "verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json"
DESIGN_BASE = "verification/testnet-readiness/ethereum-sepolia/router-abi/design-06"
SCHEMA_PATH = DESIGN_BASE + "/manifest-schema.json"
INVENTORY_PATH = DESIGN_BASE + "/source-inventory.json"
ACCEPTED_PRODUCTION_PATH = "verification/HOOK-5B-REVIEW-MANIFEST-03.json"
ROUTER_ABI_PATH = "verification/HOOK-7-UNIVERSAL-ROUTER-ABI.md"
ROUTER_ABI_SHA256 = "c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6"
REVIEW_ROLES = ("runnerSpec", "runnerQuality", "soliditySpec", "solidityQuality")
WRITER_A_PATHS = tuple(
    "tools/testnet/" + name
    for name in (
        "README.md", "__init__.py", "artifacts.py", "ethereum_sepolia.py", "evidence.py",
        "journal.py", "keystore.py", "manifest.py", "plan.py", "rpc.py",
        "test_ethereum_sepolia_evidence.py", "test_ethereum_sepolia_journal.py",
        "test_ethereum_sepolia_keystore.py", "test_ethereum_sepolia_manifest.py",
        "test_ethereum_sepolia_plan.py", "test_ethereum_sepolia_rpc.py",
    )
)
WRITER_B_PATHS = (
    "protocol/script/DeployEthereumSepolia.s.sol",
    "protocol/script/VerifyEthereumSepolia.s.sol",
    "protocol/test/testnet/EthereumSepoliaDeployment.t.sol",
    "protocol/test/testnet/EthereumSepoliaForkLifecycle.t.sol",
    "protocol/test/testnet/EthereumSepoliaNegative.t.sol",
)
WRITER_PATHS = tuple(sorted(WRITER_A_PATHS + WRITER_B_PATHS, key=lambda value: value.encode("utf-8")))
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
HEX_RE = re.compile(r"^0x(?:[0-9a-fA-F]{2})*$")
UINT_RE = re.compile(r"^(0|[1-9][0-9]*)$")


class ManifestError(ValueError):
    """A manifest, binding, or contained-file invariant failed."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ManifestError("duplicate JSON key: " + key)
        result[key] = value
    return result


def _invalid_constant(value):
    raise ManifestError("non-finite JSON number: " + value)


def _invalid_float(value):
    raise ManifestError("JSON floats are not permitted")


def parse_json(data: bytes | str) -> Any:
    try:
        text = data.decode("utf-8") if isinstance(data, bytes) else data
        if text.startswith("\ufeff"):
            raise ManifestError("UTF-8 BOM is not permitted")
        return json.loads(
            text,
            object_pairs_hook=_unique_pairs,
            parse_constant=_invalid_constant,
            parse_float=_invalid_float,
        )
    except ManifestError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestError("invalid strict UTF-8 JSON") from exc


def load_json(path: Path | str) -> Any:
    try:
        return parse_json(Path(path).read_bytes())
    except OSError as exc:
        raise ManifestError("JSON file is unavailable") from exc


def compact_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ManifestError("value is not canonical JSON") from exc


def canonical_json(value: Any) -> bytes:
    return compact_json(value) + b"\n"


def source_root(mapping: dict[str, str]) -> str:
    if not isinstance(mapping, dict):
        raise ManifestError("source root input must be a map")
    framed = bytearray()
    for path in sorted(mapping, key=lambda value: value.encode("utf-8")):
        digest = mapping[path]
        if not isinstance(path, str) or not isinstance(digest, str):
            raise ManifestError("source root entries must be strings")
        framed += path.encode("utf-8") + b"\0" + digest.encode("ascii") + b"\n"
    return sha256(bytes(framed))


def pending_writer_root(paths: list[str] | tuple[str, ...]) -> str:
    if len(paths) != len(set(paths)):
        raise ManifestError("pending writer paths are not unique")
    return source_root({path: "PENDING_WRITER_IMPLEMENTATION" for path in paths})


def parse_uint(value: Any, *, maximum: int = 2**256 - 1) -> int:
    if isinstance(value, bool) or not isinstance(value, str) or not UINT_RE.fullmatch(value):
        raise ManifestError("invalid canonical decimal uint")
    result = int(value)
    if result > maximum:
        raise ManifestError("uint overflow")
    return result


def parse_hex(value: Any) -> bytes:
    if not isinstance(value, str) or not HEX_RE.fullmatch(value):
        raise ManifestError("invalid even-length 0x hex")
    return bytes.fromhex(value[2:])


def parse_address(value: Any) -> bytes:
    if not isinstance(value, str) or not ADDRESS_RE.fullmatch(value):
        raise ManifestError("invalid address")
    body = value[2:]
    if body != body.lower() and body != body.upper():
        digest = keccak(text=body.lower()).hex()
        for index, char in enumerate(body):
            if char.isalpha() and (char.isupper() != (int(digest[index], 16) >= 8)):
                raise ManifestError("mixed-case address fails EIP-55")
    return bytes.fromhex(body)


def parse_rfc3339(value: Any) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})", value):
        raise ManifestError("invalid RFC3339 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ManifestError("invalid RFC3339 timestamp") from exc
    if parsed.utcoffset() is None:
        raise ManifestError("RFC3339 timestamp requires an offset")
    return parsed


def _safe_parts(relative: str) -> list[str]:
    if not isinstance(relative, str) or not relative or relative.startswith(("/", "\\")):
        raise ManifestError("unsafe relative path")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or any(part in ("", ".", "..") for part in pure.parts) or "\\" in relative:
        raise ManifestError("unsafe relative path")
    return list(pure.parts)


def _read_contained_at(root_fd: int, relative: str, *, max_bytes: int, require_owner: bool, required_mode: int | None) -> bytes:
    parts = _safe_parts(relative)
    descriptors = []
    try:
        current = root_fd
        for part in parts[:-1]:
            current = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current)
            descriptors.append(current)
        flags = os.O_RDONLY | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        file_fd = os.open(parts[-1], flags, dir_fd=current)
        descriptors.append(file_fd)
        before = os.fstat(file_fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise ManifestError("contained input must be a non-hardlinked regular file")
        if require_owner and hasattr(os, "getuid") and before.st_uid != os.getuid():
            raise ManifestError("contained input is not owned by the current user")
        if required_mode is not None and stat.S_IMODE(before.st_mode) != required_mode:
            raise ManifestError("contained input has unsafe permissions")
        if before.st_size > max_bytes:
            raise ManifestError("contained input exceeds size limit")
        chunks = []
        remaining = max_bytes + 1
        while remaining:
            chunk = os.read(file_fd, min(remaining, 1024 * 1024))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        data = b"".join(chunks)
        after = os.fstat(file_fd)
        if len(data) > max_bytes or (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ManifestError("contained input changed during read")
        return data
    except ManifestError:
        raise
    except OSError as exc:
        raise ManifestError("contained input is missing, symlinked, or inaccessible") from exc
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def read_contained_at(root_fd: int, relative: str, *, max_bytes: int = 16 * 1024 * 1024, require_owner: bool = False, required_mode: int | None = None) -> bytes:
    """Read beneath an already-open root descriptor without following links."""
    return _read_contained_at(root_fd, relative, max_bytes=max_bytes, require_owner=require_owner, required_mode=required_mode)


def read_contained(root: Path, relative: str, *, max_bytes: int = 16 * 1024 * 1024, require_owner: bool = False, required_mode: int | None = None) -> bytes:
    """Read one regular non-hardlinked file using no-follow descriptor traversal."""
    _safe_parts(relative)
    try:
        root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    except OSError as exc:
        raise ManifestError("contained root is unavailable") from exc
    try:
        return _read_contained_at(root_fd, relative, max_bytes=max_bytes, require_owner=require_owner, required_mode=required_mode)
    finally:
        os.close(root_fd)


def _binding_from_bytes(data: bytes, schema: str) -> dict:
    text = data.decode("utf-8")
    candidates = []
    for match in re.finditer(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL):
        try:
            value = parse_json(match.group(1))
        except ManifestError:
            continue
        if isinstance(value, dict) and value.get("schema") == schema:
            candidates.append(value)
    if not candidates:
        value = parse_json(data)
        if isinstance(value, dict) and value.get("schema") == schema:
            candidates.append(value)
    if len(candidates) != 1:
        raise ManifestError("expected exactly one review binding block")
    return candidates[0]


def load_design_review(path: Path, root: Path | None = None) -> dict:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ManifestError("design review is unavailable") from exc
    review = _binding_from_bytes(data, "ensemblelp.ethereum-sepolia.design-review-binding.v5")
    expected_keys = {
        "schema", "verdict", "review", "designFreezeRootSha256", "design06Path", "design06Sha256",
        "example06Sha256", "schemaSha256", "sourceInventorySha256", "validatorSha256",
        "validationReportSha256", "validationReportRerunSha256", "existingSourceSetRootSha256",
        "retainedArtifactSetRootSha256", "routerAbiResolutionSha256", "pendingWriterFilesRootSha256",
        "bindsProposedManifest", "proposedManifestSha256", "bindsFinalExecutionManifest",
        "finalExecutionManifestSha256",
    }
    if set(review) != expected_keys or review["verdict"] != "PASS" or review["review"] != "design":
        raise ManifestError("design review shape or verdict")
    if review["design06Path"] != DESIGN06_PATH or review["design06Sha256"] != DESIGN06_SHA256:
        raise ManifestError("design review design binding")
    if review["designFreezeRootSha256"] != DESIGN_FREEZE_ROOT or review["routerAbiResolutionSha256"] != ROUTER_ABI_SHA256:
        raise ManifestError("design review freeze/router binding")
    if review["bindsProposedManifest"] is not False or review["proposedManifestSha256"] is not None:
        raise ManifestError("design review has a forward proposed binding")
    if review["bindsFinalExecutionManifest"] is not False or review["finalExecutionManifestSha256"] is not None:
        raise ManifestError("design review has a forward final binding")
    if root is not None:
        if sha256(data) != DESIGN_REVIEW_SHA256:
            raise ManifestError("design review exact-byte hash drift")
        bindings = {
            DESIGN06_PATH: DESIGN06_SHA256,
            EXAMPLE06_PATH: review["example06Sha256"],
            SCHEMA_PATH: review["schemaSha256"],
            INVENTORY_PATH: review["sourceInventorySha256"],
            DESIGN_BASE + "/validate_design06.py": review["validatorSha256"],
            DESIGN_BASE + "/validation-report.json": review["validationReportSha256"],
            DESIGN_BASE + "/validation-report-rerun.json": review["validationReportRerunSha256"],
            ROUTER_ABI_PATH: ROUTER_ABI_SHA256,
        }
        for relative, expected in bindings.items():
            if sha256(read_contained(root, relative)) != expected:
                raise ManifestError("design review member hash drift: " + relative)
        if review["validationReportSha256"] != review["validationReportRerunSha256"]:
            raise ManifestError("design static reports differ")
    return review


@dataclass(frozen=True)
class LoadedManifest:
    document: dict
    path: Path
    sha256: str
    inventory: dict


def _schema_errors(schema: dict, document: dict) -> list[str]:
    validator = jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())
    return [error.json_path + ": " + error.message for error in validator.iter_errors(document)]


def _validate_retained_artifacts(document: dict, root: Path, verify_files: bool) -> None:
    from .artifacts import abi_sha256, load_artifact_bytes, zero_linked_template

    records = {}
    for name, record in document["artifacts"].items():
        retained = record["retained"]
        records[name] = {key: retained[key] for key in ("path", "sha256", "abiSha256", "creationTemplateSha256", "runtimeTemplateSha256")}
        if retained.get("provenance") != "RETAINED_DEMO_ARTIFACT_NONCURRENT_BUILD":
            raise ManifestError("retained artifact provenance")
        if verify_files:
            raw = read_contained(root, retained["path"])
            artifact = load_artifact_bytes(raw)
            if sha256(raw) != retained["sha256"] or abi_sha256(artifact) != retained["abiSha256"]:
                raise ManifestError("retained artifact file/ABI hash mismatch: " + name)
            if sha256(zero_linked_template(artifact["bytecode"])) != retained["creationTemplateSha256"]:
                raise ManifestError("retained creation template mismatch: " + name)
            if sha256(zero_linked_template(artifact["deployedBytecode"])) != retained["runtimeTemplateSha256"]:
                raise ManifestError("retained runtime template mismatch: " + name)
    from .artifacts import artifact_set_root
    if artifact_set_root(records) != document["reviewBinding"]["retainedArtifactSetRootSha256"]:
        raise ManifestError("retained artifact set root mismatch")


def _validate_real_sources(document: dict, inventory: dict, root: Path, verify_files: bool) -> None:
    sources = document["sources"]
    if "pendingWriterFiles" in sources or "pendingWriterFilesRootSha256" in sources:
        raise ManifestError("real manifest contains pending writer placeholders")
    writers = sources.get("writerFiles")
    if not isinstance(writers, dict) or set(writers) != set(WRITER_PATHS):
        raise ManifestError("writer implementation assertion: exact actual 21 paths required")
    expected_owners = {row["path"]: row["owner"] for row in inventory["pendingWriterFiles"]}
    writer_hashes = {}
    for path, record in writers.items():
        if set(record) != {"owner", "path", "sha256", "status"} or record["path"] != path:
            raise ManifestError("writer record shape/path: " + path)
        if record["owner"] != expected_owners[path] or record["status"] != "IMPLEMENTED" or not SHA256_RE.fullmatch(record["sha256"]):
            raise ManifestError("writer implementation assertion: " + path)
        if verify_files and sha256(read_contained(root, path)) != record["sha256"]:
            raise ManifestError("writer file hash mismatch: " + path)
        writer_hashes[path] = record["sha256"]
    if sources.get("writerFilesRootSha256") != source_root(writer_hashes):
        raise ManifestError("writer source root mismatch")
    existing = {row["path"]: row["sha256"] for row in inventory["files"]}
    if set(existing) & set(writer_hashes):
        raise ManifestError("existing/writer source overlap")
    if sources.get("executionRootHash") != source_root({**existing, **writer_hashes}):
        raise ManifestError("235-file execution source root mismatch")


def _validate_current_artifacts(document: dict, root: Path, verify_files: bool) -> None:
    from .artifacts import abi_sha256, artifact_set_root, load_artifact_bytes, zero_linked_template
    records = {}
    for name, record in document["artifacts"].items():
        current = record["execution"]
        if current.get("status") != "CURRENT_BUILD_VALIDATED":
            raise ManifestError("current artifact is not validated: " + name)
        if any(current.get(key) is None for key in ("path", "sha256", "abiSha256", "creationTemplateSha256", "runtimeTemplateSha256")):
            raise ManifestError("current artifact has a pending hash: " + name)
        if verify_files:
            raw = read_contained(root, current["path"])
            artifact = load_artifact_bytes(raw)
            if sha256(raw) != current["sha256"] or abi_sha256(artifact) != current["abiSha256"]:
                raise ManifestError("current artifact file/ABI mismatch: " + name)
            if sha256(zero_linked_template(artifact["bytecode"])) != current["creationTemplateSha256"] or sha256(zero_linked_template(artifact["deployedBytecode"])) != current["runtimeTemplateSha256"]:
                raise ManifestError("current artifact template mismatch: " + name)
        records[name] = {key: current[key] for key in ("path", "sha256", "abiSha256", "creationTemplateSha256", "runtimeTemplateSha256")}
    if document["reviewBinding"].get("executionArtifactSetRootSha256") != artifact_set_root(records):
        raise ManifestError("execution artifact set root mismatch")


def _validate_real_reviews(document: dict, root: Path, verify_files: bool) -> None:
    binding = document["reviewBinding"]
    design = binding["designReview"]
    if design["status"] != "PASS" or design["sha256"] != DESIGN_REVIEW_SHA256 or design["path"] != DESIGN_REVIEW_PATH:
        raise ManifestError("real design review binding mismatch")
    if verify_files:
        if sha256(read_contained(root, design["path"])) != design["sha256"]:
            raise ManifestError("design review path/hash mismatch")
        load_design_review(root / design["path"], root)
    hook6 = binding["hook6Acceptance"]
    if hook6["status"] != "ACCEPTED" or hook6["sha256"] is None:
        raise ManifestError("HOOK-6 final integrated acceptance is absent")
    if verify_files:
        raw = read_contained(root, hook6["path"])
        if sha256(raw) != hook6["sha256"]:
            raise ManifestError("HOOK-6 acceptance hash mismatch")
        text = raw.decode("utf-8").lower()
        if "accepted" not in text or "final" not in text or "integrated" not in text:
            raise ManifestError("HOOK-6 acceptance is not final and integrated")
    if document["status"] == "PROPOSED_FREEZE":
        if binding.get("finalizedFrom") is not None or "writerReviews" in binding or "finalExecutionBindings" in binding:
            raise ManifestError("proposed freeze contains forward final/review bindings")
        return
    reviews = binding.get("writerReviews")
    if not isinstance(reviews, dict) or tuple(reviews) != REVIEW_ROLES:
        raise ManifestError("four writer reviews are required in role order")
    paths = [reviews[role]["path"] for role in REVIEW_ROLES]
    if binding.get("reviewPaths") != paths or len(set(paths)) != 4:
        raise ManifestError("writer review path order/uniqueness")
    finalized = binding.get("finalizedFrom")
    if not finalized:
        raise ManifestError("accepted manifest lacks finalizedFrom")
    if verify_files and sha256(read_contained(root, finalized["proposedManifestPath"])) != finalized["proposedManifestSha256"]:
        raise ManifestError("accepted manifest proposed-byte binding")
    expected_keys = {
        "schema", "status", "verdict", "review", "design06Sha256", "proposedManifestPath",
        "proposedManifestSha256", "sourceSetRootSha256", "artifactSetRootSha256",
        "routerAbiResolutionSha256", "bindsFinalExecutionManifest", "finalExecutionManifestSha256",
    }
    for role, record in reviews.items():
        if set(record) != {"path", "status"} or record["status"] != "PASS":
            raise ManifestError("writer review manifest shape: " + role)
        if not verify_files:
            continue
        review = _binding_from_bytes(read_contained(root, record["path"]), "ensemblelp.ethereum-sepolia.review-binding.v5")
        if set(review) != expected_keys or review["review"] != role or review["status"] != "PASS" or review["verdict"] != "PASS":
            raise ManifestError("writer review document shape/verdict: " + role)
        if review["design06Sha256"] != DESIGN06_SHA256 or review["routerAbiResolutionSha256"] != ROUTER_ABI_SHA256:
            raise ManifestError("writer review design/router drift: " + role)
        if review["proposedManifestPath"] != finalized["proposedManifestPath"] or review["proposedManifestSha256"] != finalized["proposedManifestSha256"]:
            raise ManifestError("writer review proposed drift: " + role)
        if review["sourceSetRootSha256"] != document["sources"]["executionRootHash"] or review["artifactSetRootSha256"] != binding["executionArtifactSetRootSha256"]:
            raise ManifestError("writer review source/artifact root drift: " + role)
        if review["bindsFinalExecutionManifest"] is not False or review["finalExecutionManifestSha256"] is not None:
            raise ManifestError("writer review has forward final binding: " + role)
    expected_final = {
        "chainId": CHAIN_ID,
        "executionSourceSetRootSha256": document["sources"]["executionRootHash"],
        "executionArtifactSetRootSha256": binding["executionArtifactSetRootSha256"],
        "routerAbiResolutionSha256": ROUTER_ABI_SHA256,
    }
    if binding.get("finalExecutionBindings") != expected_final:
        raise ManifestError("final execution bindings mismatch")


def validate_manifest(document: dict, root: Path, *, allow_example: bool, verify_files: bool = True) -> dict:
    if not isinstance(document, dict):
        raise ManifestError("manifest root must be an object")
    schema = parse_json(read_contained(root, SCHEMA_PATH))
    errors = _schema_errors(schema, document)
    if errors:
        raise ManifestError("manifest schema: " + "; ".join(errors[:8]))
    if document["status"] == "PROPOSED_EXAMPLE_NON_EXECUTABLE" and not allow_example:
        raise ManifestError("non-executable example is forbidden")
    if document["status"] != "PROPOSED_EXAMPLE_NON_EXECUTABLE" and any("SYNTHETIC NON-EXECUTABLE" in item for item in document["limitations"]):
        raise ManifestError("synthetic fixture cannot be a real manifest")
    inventory = parse_json(read_contained(root, INVENTORY_PATH))
    sources = document["sources"]
    if sources["inventorySha256"] != sha256(read_contained(root, INVENTORY_PATH)):
        raise ManifestError("source inventory hash drift")
    files = inventory["files"]
    existing = {row["path"]: row["sha256"] for row in files}
    if len(files) != 214 or len(existing) != 214 or sources["existingRootHash"] != source_root(existing):
        raise ManifestError("214-file existing source inventory/root mismatch")
    accepted = parse_json(read_contained(root, ACCEPTED_PRODUCTION_PATH))
    if sources["acceptedProductionManifest"]["sha256"] != sha256(read_contained(root, ACCEPTED_PRODUCTION_PATH)):
        raise ManifestError("accepted production manifest hash drift")
    for path, expected in accepted["files"].items():
        if existing.get(path) != expected:
            raise ManifestError("accepted-47 omission/hash mismatch: " + path)
    if verify_files:
        for row in files:
            raw = read_contained(root, row["path"])
            if len(raw) != row["bytes"] or sha256(raw) != row["sha256"]:
                raise ManifestError("existing source byte/hash mismatch: " + row["path"])
    pending = inventory["pendingWriterFiles"]
    if [row["path"] for row in pending] != list(WRITER_PATHS) or pending_writer_root([row["path"] for row in pending]) != inventory["pendingWriterFilesRootSha256"]:
        raise ManifestError("inventory pending writer set/root mismatch")
    if document["reviewBinding"]["design06"] != {"path": DESIGN06_PATH, "sha256": DESIGN06_SHA256}:
        raise ManifestError("design06 binding mismatch")
    if sha256(read_contained(root, ROUTER_ABI_PATH)) != ROUTER_ABI_SHA256 or document["universalRouter"]["abiResolutionSha256"] != ROUTER_ABI_SHA256:
        raise ManifestError("router ABI resolution drift")
    _validate_retained_artifacts(document, root, verify_files)
    if document["status"] == "PROPOSED_EXAMPLE_NON_EXECUTABLE":
        if sources.get("pendingWriterFiles") != pending:
            raise ManifestError("example pending writer ordered path/owner mismatch")
        if sources.get("pendingWriterFilesRootSha256") != pending_writer_root([row["path"] for row in pending]):
            raise ManifestError("example pending writer root mismatch")
        if sources.get("executionRootHash") is not None or document["reviewBinding"].get("executionArtifactSetRootSha256") is not None:
            raise ManifestError("pending example has a non-null execution root")
        return inventory
    _validate_real_sources(document, inventory, root, verify_files)
    _validate_current_artifacts(document, root, verify_files)
    _validate_real_reviews(document, root, verify_files)
    return inventory


def load_manifest(path: Path, root: Path, *, allow_example: bool = False, verify_files: bool = True) -> LoadedManifest:
    raw = path.read_bytes()
    document = parse_json(raw)
    inventory = validate_manifest(document, root, allow_example=allow_example, verify_files=verify_files)
    return LoadedManifest(document=document, path=path, sha256=sha256(raw), inventory=inventory)


def require_accepted(loaded: LoadedManifest, *, operation: str = "execution") -> None:
    if loaded.document["status"] != "ACCEPTED_FOR_EXECUTION":
        raise ManifestError(operation + " requires ACCEPTED_FOR_EXECUTION; example/proposed input is forbidden")


def design_freeze_root(members: list[dict]) -> str:
    if not isinstance(members, list):
        raise ManifestError("design freeze members must be an array")
    paths = []
    for member in members:
        if not isinstance(member, dict) or set(member) != {"path", "sha256"}:
            raise ManifestError("design freeze member shape")
        path = member["path"]
        if not isinstance(path, str) or not SHA256_RE.fullmatch(member["sha256"]):
            raise ManifestError("design freeze member path/hash")
        _safe_parts(path)
        paths.append(path)
    if paths != sorted(paths, key=lambda value: value.encode("utf-8")) or len(paths) != len(set(paths)):
        raise ManifestError("design freeze member ordering/uniqueness")
    return sha256(compact_json(members))


def verify_design_freeze(root: Path) -> dict:
    relative = DESIGN_BASE + "/design-freeze-06.json"
    raw = read_contained(root, relative)
    document = parse_json(raw)
    expected_keys = {"schema", "status", "synthetic", "executable", "algorithm", "members", "designFreezeRootSha256"}
    if set(document) != expected_keys:
        raise ManifestError("design freeze record shape")
    if document["schema"] != "ensemblelp.ethereum-sepolia.design-freeze.v5" or document["status"] != "DESIGN_FREEZE":
        raise ManifestError("design freeze schema/status")
    if document["synthetic"] is not False or document["executable"] is not False:
        raise ManifestError("design freeze must be real and non-executable")
    if raw != canonical_json(document):
        raise ManifestError("design freeze is not canonical JSON plus one LF")
    forbidden = {relative, DESIGN_BASE + "/freeze-validation-report.json"}
    if forbidden & {member["path"] for member in document["members"]}:
        raise ManifestError("design freeze contains self/report member")
    if design_freeze_root(document["members"]) != document["designFreezeRootSha256"]:
        raise ManifestError("design freeze root mismatch")
    if document["designFreezeRootSha256"] != DESIGN_FREEZE_ROOT:
        raise ManifestError("design freeze root is not the reviewed design-06 root")
    for member in document["members"]:
        if sha256(read_contained(root, member["path"])) != member["sha256"]:
            raise ManifestError("design freeze member hash drift: " + member["path"])
    return document


def validate_signer_metadata(document: dict, root: Path) -> None:
    registry = parse_json(read_contained(root, "verification/testnet-wallets.json"))
    wallets = {row["role"]: row for row in registry["wallets"]}
    if set(wallets) != {"deployer", "curatorA", "curatorB"}:
        raise ManifestError("wallet registry role set")
    for role, signer in document["signers"].items():
        wallet = wallets.get(role)
        if wallet is None:
            raise ManifestError("unknown signer role")
        expected = {
            "address": wallet["address"],
            "foundryAccount": wallet["name"],
            "keystore": wallet["keystore"],
            "keychainService": wallet["keychainService"],
            "keychainAccount": wallet["keychainAccount"],
        }
        for key, value in expected.items():
            if signer[key] != value:
                raise ManifestError("signer wallet metadata mismatch: " + role + "." + key)
        parse_uint(signer["startNonce"])
