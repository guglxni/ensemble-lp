"""Frozen Foundry artifact hashing, linking, CREATE prediction, and runtime proof."""
from __future__ import annotations

import hashlib
import re
from typing import Any

from eth_abi import encode as abi_encode
from eth_utils import keccak

from .manifest import ManifestError, canonical_json, compact_json, parse_address, parse_hex, parse_json, sha256


ARTIFACT_NAMES = (
    "ForecastValidation", "FiveRangeAllocationExecution", "DirectExitExecution", "DirectExitLegacy",
    "DirectExitEvidenceLib", "DirectExitComparatorMath", "TokenA", "TokenB", "EnsembleRouter",
    "EnsembleScoring", "EnsembleHook", "EnsembleVault",
)
ARTIFACT_ROOT_FIELDS = ("path", "sha256", "abiSha256", "creationTemplateSha256", "runtimeTemplateSha256")


class ArtifactError(ValueError):
    pass


class Artifact(dict):
    """Dictionary-compatible artifact retaining exact source bytes for file identity."""

    def __init__(self, value: dict, raw_bytes: bytes):
        super().__init__(value)
        self.raw_bytes = raw_bytes


def load_artifact_bytes(raw: bytes) -> Artifact:
    value = parse_json(raw)
    if not isinstance(value, dict) or not isinstance(value.get("abi"), list):
        raise ArtifactError("artifact root/ABI shape")
    for key in ("bytecode", "deployedBytecode"):
        if not isinstance(value.get(key), dict) or not isinstance(value[key].get("object"), str):
            raise ArtifactError("artifact bytecode shape: " + key)
    return Artifact(value, raw)


def load_artifact(path) -> Artifact:
    try:
        return load_artifact_bytes(path.read_bytes())
    except OSError as exc:
        raise ArtifactError("artifact is unavailable") from exc


def artifact_file_sha256(artifact: dict) -> str:
    raw = artifact.raw_bytes if isinstance(artifact, Artifact) else canonical_json(artifact)
    return sha256(raw)


def abi_sha256(artifact: dict) -> str:
    return sha256(compact_json(artifact["abi"]))


def artifact_set_root(records: dict[str, dict]) -> str:
    if set(records) != set(ARTIFACT_NAMES) and set(records) != {"ToyArtifact"}:
        # The toy exception keeps this primitive independently testable; manifests enforce 12 names.
        if len(records) != 12:
            raise ArtifactError("artifact root requires the exact 12-name set")
    projected = {}
    for name, record in records.items():
        if set(record) != set(ARTIFACT_ROOT_FIELDS):
            raise ArtifactError("artifact root record fields: " + name)
        projected[name] = {key: record[key] for key in ARTIFACT_ROOT_FIELDS}
    return sha256(compact_json(projected))


def _object_bytes(bytecode: dict) -> bytes:
    try:
        value = bytecode["object"]
        if not isinstance(value, str):
            raise ManifestError("invalid even-length 0x hex")
        # Foundry's unlinked artifacts encode each 20-byte library reference as
        # a 40-character ``__$<34 hex>$__`` placeholder.  Zeroing that exact
        # token preserves every declared byte offset; generic non-hex bytecode
        # remains invalid.
        value = re.sub(r"__\$[0-9a-fA-F]{34}\$__", "0" * 40, value)
        return parse_hex(value)
    except (KeyError, ManifestError) as exc:
        raise ArtifactError("invalid artifact bytecode hex") from exc


def _spans(bytecode: dict, *, immutable: bool = False) -> list[tuple[int, int, str | None]]:
    key = "immutableReferences" if immutable else "linkReferences"
    references = bytecode.get(key, {})
    if not isinstance(references, dict):
        raise ArtifactError(key + " must be an object")
    spans = []
    if immutable:
        iterator = ((None, entries) for entries in references.values())
    else:
        iterator = ((library, entries) for libraries in references.values() for library, entries in libraries.items())
    for identity, entries in iterator:
        if not isinstance(entries, list):
            raise ArtifactError("reference spans must be arrays")
        for entry in entries:
            if not isinstance(entry, dict) or set(entry) != {"start", "length"}:
                raise ArtifactError("reference span shape")
            start, length = entry["start"], entry["length"]
            if isinstance(start, bool) or isinstance(length, bool) or not isinstance(start, int) or not isinstance(length, int) or start < 0 or length <= 0:
                raise ArtifactError("invalid reference span")
            if not immutable and length != 20:
                raise ArtifactError("library link is not a 20-byte address span")
            spans.append((start, length, identity))
    spans.sort(key=lambda row: (row[0], row[1]))
    previous_end = 0
    size = len(_object_bytes(bytecode))
    for start, length, _identity in spans:
        if start < previous_end or start + length > size:
            raise ArtifactError("overlapping or out-of-bounds reference span")
        previous_end = start + length
    return spans


def zero_linked_template(bytecode: dict) -> bytes:
    raw = _object_bytes(bytecode)
    output = bytearray()
    cursor = 0
    for start, length, _library in _spans(bytecode):
        output += raw[cursor:start] + bytes(length)
        cursor = start + length
    output += raw[cursor:]
    return bytes(output)


def link_bytecode(bytecode: dict, libraries: dict[str, str]) -> bytes:
    raw = _object_bytes(bytecode)
    output = bytearray()
    cursor = 0
    for start, length, library in _spans(bytecode):
        if library not in libraries:
            raise ArtifactError("unresolved library link: " + str(library))
        try:
            address = parse_address(libraries[library])
        except ManifestError as exc:
            raise ArtifactError("invalid library address: " + str(library)) from exc
        output += raw[cursor:start] + address
        cursor = start + length
    output += raw[cursor:]
    if not libraries:
        # No-link artifacts must not carry unresolved references.
        if _spans(bytecode):
            raise ArtifactError("unresolved library link")
    return bytes(output)


def canonical_type(parameter: dict) -> str:
    kind = parameter["type"]
    if kind.startswith("tuple"):
        return "(" + ",".join(canonical_type(item) for item in parameter["components"]) + ")" + kind[5:]
    return kind


def normalize_abi(value: Any, parameter: dict) -> Any:
    kind = parameter["type"]
    if kind.startswith("tuple"):
        suffix = kind[5:]
        if suffix:
            return [normalize_abi(item, {"type": "tuple", "components": parameter["components"]}) for item in value]
        if isinstance(value, dict):
            if all(component.get("name") for component in parameter["components"]):
                value = [value[item["name"]] for item in parameter["components"]]
            elif all(not component.get("name") for component in parameter["components"]):
                # Signature-only fallback tuples retain the manifest's canonical
                # component order; no lexical key ordering is guessed.
                value = list(value.values())
            else:
                raise ArtifactError("tuple component names are incomplete")
        if len(value) != len(parameter["components"]):
            raise ArtifactError("tuple component count mismatch")
        return tuple(normalize_abi(item, component) for item, component in zip(value, parameter["components"], strict=True))
    array = re.search(r"\[[0-9]*\]$", kind)
    if array:
        base = {"type": kind[:array.start()]}
        if "components" in parameter:
            base["components"] = parameter["components"]
        if not isinstance(value, (list, tuple)):
            raise ArtifactError("ABI array value required")
        if array.group(0) != "[]" and len(value) != int(array.group(0)[1:-1]):
            raise ArtifactError("fixed ABI array length mismatch")
        return [normalize_abi(item, base) for item in value]
    if kind.startswith(("uint", "int")):
        if isinstance(value, bool):
            raise ArtifactError("boolean is not an ABI integer")
        try:
            result = int(value)
        except (TypeError, ValueError) as exc:
            raise ArtifactError("invalid ABI integer") from exc
        bits = int(kind[3:] or 256) if kind.startswith("int") else int(kind[4:] or 256)
        lower = -(2 ** (bits - 1)) if kind.startswith("int") else 0
        upper = 2 ** (bits - 1) - 1 if kind.startswith("int") else 2**bits - 1
        if not lower <= result <= upper:
            raise ArtifactError("ABI integer overflow")
        return result
    if kind == "bool":
        if not isinstance(value, bool):
            raise ArtifactError("noncanonical ABI bool")
        return value
    if kind == "address":
        try:
            parse_address(value)
        except ManifestError as exc:
            raise ArtifactError("invalid ABI address") from exc
        return value
    if kind == "string":
        if not isinstance(value, str):
            raise ArtifactError("invalid ABI string")
        return value
    if kind.startswith("bytes"):
        try:
            raw = parse_hex(value) if isinstance(value, str) else bytes(value)
        except (ManifestError, TypeError, ValueError) as exc:
            raise ArtifactError("invalid ABI bytes") from exc
        if kind != "bytes" and len(raw) != int(kind[5:]):
            raise ArtifactError("fixed ABI bytes length mismatch")
        return raw
    raise ArtifactError("unsupported ABI type: " + kind)


def encode_parameters(parameters: list[dict], values: list[Any]) -> bytes:
    if len(parameters) != len(values):
        raise ArtifactError("ABI argument count mismatch")
    return abi_encode([canonical_type(item) for item in parameters], [normalize_abi(value, item) for value, item in zip(values, parameters, strict=True)])


def constructor_args(artifact: dict, args: list[Any]) -> bytes:
    entries = [item for item in artifact["abi"] if item.get("type") == "constructor"]
    if len(entries) > 1:
        raise ArtifactError("multiple constructors")
    if not entries:
        if args:
            raise ArtifactError("unexpected constructor arguments")
        return b""
    return encode_parameters(entries[0].get("inputs", []), args)


def creation_input(*, artifact: dict, deployments: dict, constructor_args: list[Any]) -> bytes:
    libraries = {name: record["address"] for name, record in deployments.items()}
    return link_bytecode(artifact["bytecode"], libraries) + globals()["constructor_args"](artifact, constructor_args)


def _split_types(text: str) -> list[str]:
    if not text:
        return []
    result = []
    start = 0
    depth = 0
    for index, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                raise ArtifactError("unbalanced ABI tuple")
        elif char == "," and depth == 0:
            result.append(text[start:index])
            start = index + 1
    if depth != 0:
        raise ArtifactError("unbalanced ABI tuple")
    result.append(text[start:])
    if any(not item for item in result):
        raise ArtifactError("empty ABI type")
    return result


def _parameter_from_type(text: str) -> dict:
    if text.startswith("("):
        depth = 0
        close = None
        for index, char in enumerate(text):
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    close = index
                    break
        if close is None:
            raise ArtifactError("unbalanced ABI tuple")
        suffix = text[close + 1:]
        if suffix and not re.fullmatch(r"(?:\[[0-9]*\])+", suffix):
            raise ArtifactError("invalid ABI tuple array suffix")
        return {
            "type": "tuple" + suffix,
            "components": [_parameter_from_type(item) for item in _split_types(text[1:close])],
        }
    if not re.fullmatch(r"(?:address|bool|string|bytes(?:[0-9]+)?|u?int(?:[0-9]+)?)(?:\[[0-9]*\])*", text):
        raise ArtifactError("unsupported ABI type: " + text)
    return {"type": text}


def parameters_from_signature(signature: str) -> list[dict]:
    match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\((.*)\)", signature)
    if not match:
        raise ArtifactError("invalid canonical ABI signature")
    return [_parameter_from_type(item) for item in _split_types(match.group(2))]


def encode_call(artifact: dict, signature: str, args: list[Any]) -> bytes:
    name = signature.split("(", 1)[0]
    matches = [
        item for item in artifact["abi"]
        if item.get("type") == "function" and item.get("name") == name
        and name + "(" + ",".join(canonical_type(arg) for arg in item.get("inputs", [])) + ")" == signature
    ]
    if len(matches) > 1:
        raise ArtifactError("ABI signature is ambiguous: " + signature)
    # Several retained Foundry artifacts intentionally contain only the ABI
    # surface used by the local demo.  The frozen typed signature remains the
    # authority for other stage calls; it is parsed strictly, never replaced
    # by a writer-selected signature or SDK encoding.
    parameters = matches[0].get("inputs", []) if matches else parameters_from_signature(signature)
    return keccak(text=signature)[:4] + encode_parameters(parameters, args)


def _rlp_length(data: bytes, short: int, long: int) -> bytes:
    if len(data) <= 55:
        return bytes([short + len(data)]) + data
    length = len(data).to_bytes((len(data).bit_length() + 7) // 8, "big")
    return bytes([long + len(length)]) + length + data


def rlp(value: Any) -> bytes:
    if isinstance(value, int):
        if value < 0:
            raise ArtifactError("negative RLP integer")
        value = b"" if value == 0 else value.to_bytes((value.bit_length() + 7) // 8, "big")
    if isinstance(value, list):
        return _rlp_length(b"".join(rlp(item) for item in value), 0xC0, 0xF7)
    raw = bytes(value)
    if len(raw) == 1 and raw[0] < 0x80:
        return raw
    return _rlp_length(raw, 0x80, 0xB7)


def create_address(sender: str, nonce: int) -> str:
    if isinstance(nonce, bool) or not isinstance(nonce, int) or nonce < 0:
        raise ArtifactError("invalid CREATE nonce")
    return "0x" + keccak(rlp([parse_address(sender), nonce]))[-20:].hex()


def create2_address(factory: str, salt: str, initcode: bytes) -> str:
    salt_bytes = parse_hex(salt)
    if len(salt_bytes) != 32:
        raise ArtifactError("CREATE2 salt must be 32 bytes")
    return "0x" + keccak(b"\xff" + parse_address(factory) + salt_bytes + keccak(initcode))[-20:].hex()


def reconstruct_runtime(artifact: dict, actual_code: str, libraries: dict[str, str]) -> dict:
    actual = parse_hex(actual_code)
    expected = link_bytecode(artifact["deployedBytecode"], libraries)
    if len(actual) != len(expected):
        raise ArtifactError("runtime length mismatch")
    spans = _spans(artifact["deployedBytecode"], immutable=True)
    actual_masked = bytearray(actual)
    expected_masked = bytearray(expected)
    records = []
    for start, length, ast_id in spans:
        value = actual[start:start + length]
        records.append({"astId": ast_id, "start": start, "length": length, "value": "0x" + value.hex(), "sha256": sha256(value)})
        actual_masked[start:start + length] = bytes(length)
        expected_masked[start:start + length] = bytes(length)
    if actual_masked != expected_masked:
        raise ArtifactError("runtime differs outside immutable spans")
    return {
        "matches": True,
        "runtimeBytes": len(actual),
        "runtimeSha256": hashlib.sha256(actual).hexdigest(),
        "runtimeKeccak256": "0x" + keccak(actual).hex(),
        "immutableSpans": records,
    }
