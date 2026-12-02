#!/usr/bin/env python3
"""Run and replay the EnsembleLP demo on an owned, loopback-only Anvil chain.

Python standard library only. No signing keys, external RPC, or credentials are used.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "protocol"
DEFAULT_EVIDENCE = ROOT / "demo" / "local" / "evidence.json"
SCHEMA = "ensemblelp-local-anvil-evidence/v1"
CHAIN_ID = 31337
CREATE2_FACTORY = "0x4e59b44847b379578588920cA78FbF26c0B4956C"
MASK_256 = (1 << 256) - 1
WAD = 10**18
EXPECTED_STAGES = {
    "library-forecast": 1,
    "library-five-range": 1,
    "library-direct-exit-execution": 1,
    "library-direct-exit-legacy": 1,
    "library-direct-exit-evidence": 1,
    "core": 5,
    "hook": 3,
    "open-commit": 4,
    "reveal": 3,
    "lock": 1,
    "apply": 5,
    "swap-one": 1,
    "swap-two": 1,
    "close": 1,
    "finalize": 1,
    "remove": 1,
    "reset-reopen": 2,
}
LIBRARIES = {
    "ForecastValidation": "src/libraries/ForecastValidation.sol:ForecastValidation",
    "FiveRangeAllocationExecution": "src/types/AllocationExecutionTypes.sol:FiveRangeAllocationExecution",
    "DirectExitExecution": "src/libraries/DirectExitExecution.sol:DirectExitExecution",
    "DirectExitLegacy": "src/libraries/DirectExitLegacy.sol:DirectExitLegacy",
    "DirectExitEvidenceLib": "src/libraries/DirectExitEvidence.sol:DirectExitEvidenceLib",
}
LIBRARY_STAGES = {
    "ForecastValidation": "library-forecast",
    "FiveRangeAllocationExecution": "library-five-range",
    "DirectExitExecution": "library-direct-exit-execution",
    "DirectExitLegacy": "library-direct-exit-legacy",
    "DirectExitEvidenceLib": "library-direct-exit-evidence",
}
ARTIFACTS = {
    "ForecastValidation": "out/ForecastValidation.sol/ForecastValidation.json",
    "FiveRangeAllocationExecution": "out/AllocationExecutionTypes.sol/FiveRangeAllocationExecution.json",
    "DirectExitExecution": "out/DirectExitExecution.sol/DirectExitExecution.json",
    "DirectExitLegacy": "out/DirectExitLegacy.sol/DirectExitLegacy.json",
    "DirectExitEvidenceLib": "out/DirectExitEvidence.sol/DirectExitEvidenceLib.json",
    "PoolManager": "out/PoolManager.sol/PoolManager.json",
    "TokenA": "out/MockERC20.sol/MockERC20.json",
    "TokenB": "out/MockERC20.sol/MockERC20.json",
    "EnsembleRouter": "out/EnsembleRouter.sol/EnsembleRouter.json",
    "EnsembleScoring": "out/EnsembleScoring.sol/EnsembleScoring.json",
    "EnsembleHook": "out/EnsembleHook.sol/EnsembleHook.json",
    "LocalSwapRouter": "out/LocalDemo.s.sol/LocalSwapRouter.json",
}
SECRET_ENV = {
    "PRIVATE_KEY", "DEPLOYER_PRIVATE_KEY", "ETH_PRIVATE_KEY", "MNEMONIC", "ETH_MNEMONIC",
    "ETH_KEYSTORE", "ETH_KEYSTORES", "ETH_KEYSTORE_ACCOUNT", "ETH_PASSWORD", "ETH_PASSWORD_FILE",
    "AWS_KMS_KEY_ID", "AWS_KMS_KEY_IDS", "TURNKEY_API_PRIVATE_KEY", "ETH_RPC_URL",
}


class DemoError(RuntimeError):
    pass


# Minimal Keccak-256 (not NIST SHA3-256), implemented with stdlib only.
_KECCAK_RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
_KECCAK_ROTC = [1, 3, 6, 10, 15, 21, 28, 36, 45, 55, 2, 14, 27, 41, 56, 8, 25, 43, 62, 18, 39, 61, 20, 44]
_KECCAK_PILN = [10, 7, 11, 17, 18, 3, 5, 16, 8, 21, 24, 4, 15, 23, 19, 13, 12, 2, 20, 14, 22, 9, 6, 1]


def _rotl64(value: int, count: int) -> int:
    if count == 0:
        return value
    return ((value << count) | (value >> (64 - count))) & ((1 << 64) - 1)


def _keccak_f(state: list[int]) -> None:
    for rc in _KECCAK_RC:
        c = [state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20] for x in range(5)]
        d = [c[(x - 1) % 5] ^ _rotl64(c[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] ^= d[x]
        current = state[1]
        for i in range(24):
            index = _KECCAK_PILN[i]
            saved = state[index]
            state[index] = _rotl64(current, _KECCAK_ROTC[i])
            current = saved
        for y in range(5):
            row = state[5 * y:5 * y + 5]
            for x in range(5):
                state[x + 5 * y] = row[x] ^ ((~row[(x + 1) % 5]) & row[(x + 2) % 5])
        state[0] ^= rc


def keccak256(data: bytes) -> bytes:
    rate = 136
    padded = bytearray(data)
    padded.append(0x01)
    while len(padded) % rate:
        padded.append(0)
    padded[-1] ^= 0x80
    state = [0] * 25
    for offset in range(0, len(padded), rate):
        block = padded[offset:offset + rate]
        for i in range(rate // 8):
            state[i] ^= int.from_bytes(block[i * 8:(i + 1) * 8], "little")
        _keccak_f(state)
    return b"".join(word.to_bytes(8, "little") for word in state)[:32]


assert keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def word(value: int) -> bytes:
    return (value % (1 << 256)).to_bytes(32, "big")


def address_word(address: str) -> bytes:
    return word(int(address, 16))


def bytes32(value: str) -> bytes:
    raw = bytes.fromhex(value.removeprefix("0x"))
    if len(raw) != 32:
        raise DemoError(f"expected bytes32, got {value}")
    return raw


def selector(signature: str) -> bytes:
    return keccak256(signature.encode())[:4]


def words(data: str) -> list[bytes]:
    raw = bytes.fromhex(data.removeprefix("0x"))
    if len(raw) % 32:
        raise DemoError("ABI response is not word aligned")
    return [raw[i:i + 32] for i in range(0, len(raw), 32)]


def uint(item: bytes) -> int:
    return int.from_bytes(item, "big")


def sint(item: bytes, bits: int = 256) -> int:
    value = uint(item) & ((1 << bits) - 1)
    return value - (1 << bits) if value & (1 << (bits - 1)) else value


def boolean(item: bytes) -> bool:
    value = uint(item)
    if value not in (0, 1):
        raise DemoError(f"invalid ABI bool {value}")
    return bool(value)


def address(item: bytes) -> str:
    return "0x" + item[-20:].hex()


def hash32(item: bytes) -> str:
    return "0x" + item.hex()


def decode_state(data: str) -> dict:
    w = words(data)
    if len(w) != 29:
        raise DemoError(f"EpochState expected 29 words, got {len(w)}")
    names = [
        "phase", "epoch", "generation", "openingReferenceTick", "openedAt", "commitDeadline",
        "revealDeadline", "activationDeadline", "fixedCloseCap", "observationInitialized",
        "observationStartedAt", "startingTick", "activePositionSetHash", "observationEndsAt",
        "gridHash", "rosterHash", "allocationHash", "configHash", "policyDigest", "lastObservedAt",
        "lastTick", "observationSwapCount",
    ]
    result = {}
    for i, name in enumerate(names):
        if name in {"openingReferenceTick", "startingTick", "lastTick"}:
            result[name] = sint(w[i], 24)
        elif name == "observationInitialized":
            result[name] = boolean(w[i])
        elif name.endswith("Hash") or name in {"rosterHash", "gridHash", "policyDigest", "activePositionSetHash"}:
            result[name] = hash32(w[i])
        else:
            result[name] = uint(w[i])
    result["elapsedSeconds"] = [uint(item) for item in w[22:27]]
    result["validCohortLocked"] = boolean(w[27])
    result["finalizeReason"] = uint(w[28])
    return result


def decode_config(data: str) -> dict:
    w = words(data)
    if len(w) != 10:
        raise DemoError("EpochConfig word count mismatch")
    names = [
        "commitDuration", "revealDuration", "observationDuration", "activationDeadline", "fixedCloseCap",
        "callbackGracePeriod", "tickSpacing", "centralHalfWidth", "passiveAnchorWad", "tickSecondsPackingSafety",
    ]
    result = {name: uint(w[i]) for i, name in enumerate(names)}
    result["tickSpacing"] = sint(w[6], 24)
    result["centralHalfWidth"] = sint(w[7], 24)
    return result


def decode_policy(data: str) -> dict:
    w = words(data)
    if len(w) != 10:
        raise DemoError("PolicyRecord word count mismatch")
    return {
        "aggregateQWad": [uint(item) for item in w[:5]],
        "gridHash": hash32(w[5]), "rosterHash": hash32(w[6]),
        "predictorScoreSetHash": hash32(w[7]), "allocationHash": hash32(w[8]),
        "reason": uint(w[9]),
    }


def decode_forecast(data: str) -> dict:
    w = words(data)
    if len(w) != 9:
        raise DemoError("Forecast word count mismatch")
    return {
        "commitment": hash32(w[0]), "qWad": [uint(item) for item in w[1:6]],
        "revealed": boolean(w[6]), "valid": boolean(w[7]), "scored": boolean(w[8]),
    }


def decode_roster(data: str) -> dict:
    w = words(data)
    if len(w) != 5:
        raise DemoError("roster word count mismatch")
    return {
        "curators": [address(w[0]), address(w[1])], "weights": [uint(w[2]), uint(w[3])],
        "hash": hash32(w[4]),
    }


def decode_epoch_score(data: str) -> dict:
    w = words(data)
    if len(w) != 8:
        raise DemoError("EpochScoreRecord word count mismatch")
    return {
        "available": boolean(w[0]), "yWad": [uint(item) for item in w[1:6]],
        "priorRosterHash": hash32(w[6]), "scoreSetHash": hash32(w[7]),
    }


def decode_curator_score(data: str) -> dict:
    w = words(data)
    if len(w) != 4:
        raise DemoError("CuratorScoreRecord word count mismatch")
    return {"available": boolean(w[0]), "score": sint(w[1]), "oldWeight": uint(w[2]), "newWeight": uint(w[3])}


def decode_pool_key(data: str) -> dict:
    w = words(data)
    if len(w) != 5:
        raise DemoError("PoolKey word count mismatch")
    return {
        "currency0": address(w[0]), "currency1": address(w[1]), "fee": uint(w[2]),
        "tickSpacing": sint(w[3], 24), "hooks": address(w[4]),
    }


def decode_plan(data: str) -> dict:
    w = words(data)
    if len(w) != 53:
        raise DemoError(f"AllocationPlan expected 53 words, got {len(w)}")
    legs = []
    for i in range(5):
        offset = i * 8
        legs.append({
            "position": {
                "salt": hash32(w[offset]), "lower": sint(w[offset + 1], 24),
                "upper": sint(w[offset + 2], 24), "liquidity": uint(w[offset + 3]),
            },
            "probeLiquidity": uint(w[offset + 4]), "amount0": uint(w[offset + 5]),
            "amount1": uint(w[offset + 6]), "quoteValue": uint(w[offset + 7]),
        })
    names = [
        "lambdaWad", "totalAmount0", "totalAmount1", "quoteBudget", "quoteSpend", "quoteResidual",
        "token0Residual", "token1Residual", "sqrtPriceX96", "applicationTick", "reserved0", "reserved1",
        "sourceIdentity",
    ]
    result = {"legs": legs}
    for i, name in enumerate(names, start=40):
        result[name] = hash32(w[i]) if name == "sourceIdentity" else uint(w[i])
    result["applicationTick"] = sint(w[49], 24)
    return result


def decode_request(data: str) -> dict:
    w = words(data)
    if len(w) != 16:
        raise DemoError(f"AllocationRequest expected 16 words, got {len(w)}")
    return {
        "qWad": [uint(item) for item in w[:5]], "available0": uint(w[5]), "available1": uint(w[6]),
        "reserved0": uint(w[7]), "reserved1": uint(w[8]), "mark0": uint(w[9]), "mark1": uint(w[10]),
        "markDecimals": uint(w[11]), "quoteDecimals": uint(w[12]), "markTimestamp": uint(w[13]),
        "maxMarkAge": uint(w[14]), "sourceIdentity": hash32(w[15]),
    }


class Rpc:
    def __init__(self, port: int):
        self.url = f"http://127.0.0.1:{port}"
        self.sequence = 0

    def call(self, method: str, params: list) -> object:
        self.sequence += 1
        payload = json.dumps({"jsonrpc": "2.0", "id": self.sequence, "method": method, "params": params}).encode()
        request = urllib.request.Request(self.url, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read())
        except Exception as exc:
            raise DemoError(f"loopback RPC {method} failed: {exc}") from exc
        if "error" in body:
            raise DemoError(f"loopback RPC {method} error: {body['error']}")
        return body.get("result")

    def block_number(self) -> int:
        return int(self.call("eth_blockNumber", []), 16)

    def block(self, number: int) -> dict:
        result = self.call("eth_getBlockByNumber", [hex(number), False])
        if not result:
            raise DemoError(f"missing block {number}")
        return result

    def receipt(self, tx_hash: str) -> dict:
        result = self.call("eth_getTransactionReceipt", [tx_hash])
        if not result:
            raise DemoError(f"missing receipt {tx_hash}")
        return result

    def wait_receipt(self, tx_hash: str) -> dict:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            result = self.call("eth_getTransactionReceipt", [tx_hash])
            if result:
                return result
            time.sleep(0.05)
        raise DemoError(f"timed out waiting for receipt {tx_hash}")

    def transaction(self, tx_hash: str) -> dict:
        result = self.call("eth_getTransactionByHash", [tx_hash])
        if not result:
            raise DemoError(f"missing transaction {tx_hash}")
        return result

    def eth_call(self, to: str, data: str, block_number: int) -> str:
        return self.call("eth_call", [{"to": to, "data": data}, hex(block_number)])


class Anvil:
    def __init__(self, output: Path, label: str, genesis_timestamp: int | None = None):
        self.output = output
        self.label = label
        self.genesis_timestamp = genesis_timestamp
        self.process = None
        self.port = self._free_port()
        self.rpc = Rpc(self.port)
        self.log_handle = None

    @staticmethod
    def _free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            return sock.getsockname()[1]

    def __enter__(self) -> "Anvil":
        try:
            self.output.mkdir(parents=True, exist_ok=True)
            command = [
                shutil.which("anvil") or "anvil", "--host", "127.0.0.1", "--port", str(self.port),
                "--chain-id", str(CHAIN_ID), "--hardfork", "cancun", "--quiet", "--disable-console-log",
            ]
            if self.genesis_timestamp is not None:
                command.extend(["--timestamp", str(self.genesis_timestamp)])
            self.log_handle = (self.output / f"anvil-{self.label}.log").open("w")
            self.process = subprocess.Popen(
                command, cwd=ROOT, stdout=self.log_handle, stderr=subprocess.STDOUT, start_new_session=True,
                env=clean_env(),
            )
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                if self.process.poll() is not None:
                    raise DemoError(f"Anvil exited with {self.process.returncode}; see anvil-{self.label}.log")
                try:
                    if int(self.rpc.call("eth_chainId", []), 16) == CHAIN_ID:
                        return self
                except DemoError:
                    time.sleep(0.05)
            raise DemoError("owned Anvil did not become ready")
        except BaseException:
            # Python does not call __exit__ when __enter__ raises.
            self.__exit__(None, None, None)
            raise

    def __exit__(self, exc_type, exc, tb) -> None:
        if self.process and self.process.poll() is None:
            try:
                os.killpg(self.process.pid, signal.SIGTERM)
                self.process.wait(timeout=10)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                try:
                    os.killpg(self.process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self.process.wait(timeout=10)
        if self.log_handle:
            self.log_handle.close()


def clean_env() -> dict:
    env = os.environ.copy()
    for key in list(env):
        if key in SECRET_ENV or "PRIVATE_KEY" in key or "MNEMONIC" in key:
            env.pop(key, None)
    return env


def parse_label(output: str, label: str) -> str:
    match = re.search(rf"^\s*{re.escape(label)}:?\s+(0x[0-9a-fA-F]+|[0-9]+)\s*$", output, re.MULTILINE)
    if not match:
        raise DemoError(f"missing script output label {label}")
    return match.group(1)


def parse_bytes_label(output: str, label: str) -> str:
    lines = output.splitlines()
    for i, line in enumerate(lines):
        if line.strip().rstrip(":") == label:
            for following in lines[i + 1:]:
                value = following.strip()
                if re.fullmatch(r"0x[0-9a-fA-F]*", value):
                    return value
                if value:
                    break
    raise DemoError(f"missing script bytes label {label}")


def load_artifact(name: str, artifact_dir: Path | None = None) -> dict:
    path = (artifact_dir / f"{name}.json") if artifact_dir else (PROTOCOL / ARTIFACTS[name])
    return json.loads(path.read_text())


def link_object(obj: dict, libraries: dict[str, str]) -> tuple[str, int]:
    encoded = obj.get("object", "").removeprefix("0x")
    count = 0
    references = []
    for source, names in obj.get("linkReferences", {}).items():
        for library, spans in names.items():
            if library not in libraries:
                raise DemoError(f"missing deployed library address for {source}:{library}")
            for span in spans:
                start, length = span["start"], span["length"]
                if length != 20:
                    raise DemoError("unexpected link reference length")
                encoded = encoded[:start * 2] + libraries[library].removeprefix("0x").lower() + encoded[(start + length) * 2:]
                count += 1
                references.append({"source": source, "library": library, "start": start, "length": length})
    if "__" in encoded:
        raise DemoError("unresolved library placeholder remains")
    return "0x" + encoded, count


def runtime_check(name: str, contract_address: str, code: str, libraries: dict[str, str],
                  artifact_dir: Path) -> dict:
    artifact = load_artifact(name, artifact_dir)
    deployed = artifact["deployedBytecode"]
    linked, link_count = link_object(deployed, libraries)
    actual = bytes.fromhex(code.removeprefix("0x"))
    expected = bytes.fromhex(linked.removeprefix("0x"))
    if len(actual) != len(expected):
        raise DemoError(f"{name} runtime length mismatch")
    allowed = set()
    for spans in deployed.get("immutableReferences", {}).values():
        for span in spans:
            allowed.update(range(span["start"], span["start"] + span["length"]))
    differences = [i for i, (a, b) in enumerate(zip(actual, expected)) if a != b]
    outside = [i for i in differences if i not in allowed]
    if outside:
        raise DemoError(f"{name} runtime mismatch outside immutables at {outside[:8]}")
    for source, names in deployed.get("linkReferences", {}).items():
        for library, spans in names.items():
            for span in spans:
                start = span["start"]
                actual_link = "0x" + actual[start:start + 20].hex()
                if actual_link.lower() != libraries[library].lower():
                    raise DemoError(f"{name} runtime link mismatch for {library}")
    return {
        "address": contract_address, "runtimeCode": code, "runtimeBytes": len(actual),
        "runtimeSha256": hashlib.sha256(actual).hexdigest(), "linkReferenceCount": link_count,
        "linkReferencesVerified": link_count, "immutableReferencesMasked": len(allowed),
        "matchesLinkedArtifactOutsideImmutables": True,
    }


def hook_constructor_args(manager: str, router: str, scoring: str, token0: str, token1: str,
                          owner: str, alice: str, bob: str) -> bytes:
    static = [
        address_word(manager), address_word(router), address_word(scoring), address_word(token0),
        address_word(token1), word(3000), word(60), address_word(owner), word(320), word(416),
    ]
    curators = word(2) + address_word(alice) + address_word(bob)
    weights = word(2) + word(WAD // 2) + word(WAD // 2)
    return b"".join(static) + curators + weights


def mine_hook(init_code: bytes, factory: str = CREATE2_FACTORY) -> tuple[str, str, int]:
    init_hash = keccak256(init_code)
    factory_bytes = bytes.fromhex(factory.removeprefix("0x"))
    for attempt in range(100000):
        salt = word(attempt)
        predicted = keccak256(b"\xff" + factory_bytes + salt + init_hash)[-20:]
        if int.from_bytes(predicted, "big") & 0x3FFF == 0x40:
            return "0x" + salt.hex(), "0x" + predicted.hex(), attempt + 1
    raise DemoError("failed to mine AFTER_SWAP-only hook salt")


def position_slot(pool_id: str, router: str, position: dict) -> str:
    packed = (
        bytes.fromhex(router.removeprefix("0x"))
        + position["lower"].to_bytes(3, "big", signed=True)
        + position["upper"].to_bytes(3, "big", signed=True)
        + bytes32(position["salt"])
    )
    position_key = keccak256(packed)
    pool_state_slot = keccak256(bytes32(pool_id) + word(6))
    positions_mapping_slot = word((uint(pool_state_slot) + 6) & MASK_256)
    return "0x" + keccak256(position_key + positions_mapping_slot).hex()


class Reader:
    def __init__(self, rpc: Rpc, evidence: dict):
        self.rpc = rpc
        self.evidence = evidence

    def call(self, stage: str, name: str, to: str, signature: str, args: bytes = b"",
             decoder=lambda data: hash32(words(data)[0])) -> object:
        data = "0x" + (selector(signature) + args).hex()
        block_number = self.rpc.block_number()
        result = self.rpc.eth_call(to, data, block_number)
        self.evidence["readbacks"].append({
            "stage": stage, "name": name, "to": to, "data": data,
            "blockNumber": block_number, "result": result,
        })
        decoded = decoder(result)
        self.evidence["stageReadbacks"].setdefault(stage, {})[name] = decoded
        return decoded

    def state(self, stage: str, hook: str, name: str = "state") -> dict:
        return self.call(stage, name, hook, "getState()", decoder=decode_state)

    def config(self, stage: str, hook: str) -> dict:
        return self.call(stage, "config", hook, "getConfig()", decoder=decode_config)

    def policy(self, stage: str, hook: str, epoch: int, name: str = "policy") -> dict:
        return self.call(stage, name, hook, "getPolicy(uint64)", word(epoch), decode_policy)

    def forecast(self, stage: str, hook: str, epoch: int, curator: str, label: str) -> dict:
        return self.call(stage, f"forecast-{label}", hook, "getForecast(uint64,address)",
                         word(epoch) + address_word(curator), decode_forecast)

    def balance(self, stage: str, token: str, holder: str, label: str) -> int:
        return self.call(stage, label, token, "balanceOf(address)", address_word(holder), lambda d: uint(words(d)[0]))

    def position(self, stage: str, manager: str, pool_id: str, router: str, position: dict, index: int,
                 label: str) -> dict:
        slot = position_slot(pool_id, router, position)
        liquidity = self.call(stage, label, manager, "extsload(bytes32)", bytes32(slot),
                              lambda data: uint(words(data)[0]) & ((1 << 128) - 1))
        return {"index": index, "position": position, "positionStorageSlot": slot, "liquidity": liquidity}

    def slot0(self, stage: str, manager: str, pool_id: str, label: str = "slot0") -> dict:
        pool_state_slot = "0x" + keccak256(bytes32(pool_id) + word(6)).hex()

        def decode(data: str) -> dict:
            value = uint(words(data)[0])
            return {
                "sqrtPriceX96": value & ((1 << 160) - 1), "tick": sint(word((value >> 160) & 0xFFFFFF), 24),
                "protocolFee": (value >> 184) & 0xFFFFFF, "lpFee": (value >> 208) & 0xFFFFFF,
                "poolStateSlot": pool_state_slot,
            }

        return self.call(stage, label, manager, "extsload(bytes32)", bytes32(pool_state_slot), decode)


class Runner:
    def __init__(self, evidence_path: Path):
        self.evidence_path = evidence_path
        self.output = evidence_path.parent
        self.broadcast_dir = self.output / "broadcast"
        self.log_dir = self.output / "logs"
        self.artifact_dir = self.output / "artifacts"
        self.command_index = 0
        self.evidence = {
            "schemaVersion": SCHEMA, "status": "running", "chainId": CHAIN_ID,
            "executionScope": "owned-loopback-anvil-only", "accounts": {}, "contracts": {},
            "libraries": {}, "transactions": [], "commands": [], "failedSteps": [],
            "readbacks": [], "stageReadbacks": {}, "events": {}, "limitations": [
                "Vault, deposit, and exit are pending and were not simulated.",
                "Owner-supplied marks are demo inputs, not an oracle or forecast calibration claim.",
                "MockERC20 tokens provide publicly minted local demo capital; PoolManager and all protocol contracts are real pinned sources.",
                "The second swap uses positive amountSpecified (exact output) to exercise the opposite direction across the grid.",
                "Local Anvil execution is not testnet deployment, production security approval, economic performance, publication, or submission evidence.",
            ],
            "pending": {"vault": True, "deposit": True, "exit": True, "testnet": True, "submission": True},
        }
        self.base_env = {}
        self.rpc = None
        self.library_addresses = {}

    def record_command(self, argv: list[str], env: dict, label: str) -> subprocess.CompletedProcess:
        self.command_index += 1
        safe_env = clean_env()
        safe_env.update(env)
        process = subprocess.run(
            argv, cwd=PROTOCOL, env=safe_env, text=True, capture_output=True, timeout=1200,
        )
        stem = f"{self.command_index:02d}-{label}"
        self.log_dir.mkdir(parents=True, exist_ok=True)
        stdout_path = self.log_dir / f"{stem}.stdout.log"
        stderr_path = self.log_dir / f"{stem}.stderr.log"
        stdout_path.write_text(process.stdout)
        stderr_path.write_text(process.stderr)
        public_env = {key: value for key, value in env.items() if key.startswith("LOCAL_")}
        record = {
            "label": label, "argv": argv, "cwd": "protocol", "publicEnv": public_env,
            "exitCode": process.returncode, "stdout": str(stdout_path.relative_to(ROOT)),
            "stderr": str(stderr_path.relative_to(ROOT)),
        }
        self.evidence["commands"].append(record)
        if process.returncode:
            raise DemoError(
                f"{label} failed with {process.returncode}: {(process.stderr or process.stdout)[-5000:]}"
            )
        return process

    def capture_hashes(self, stage: str, hashes: list[str]) -> None:
        if len(hashes) != EXPECTED_STAGES[stage]:
            raise DemoError(f"{stage} expected {EXPECTED_STAGES[stage]} receipts, got {len(hashes)}")
        for tx_hash in hashes:
            transaction = self.rpc.transaction(tx_hash)
            receipt = self.rpc.receipt(tx_hash)
            if receipt.get("status") != "0x1":
                raise DemoError(f"reverted transaction {tx_hash} in {stage}")
            if receipt.get("transactionHash") != tx_hash:
                raise DemoError(f"transaction hash mismatch in {stage}")
            self.evidence["transactions"].append({"stage": stage, "transaction": transaction, "receipt": receipt})

    def deploy_library(self, stage: str, library: str) -> str:
        contract = LIBRARIES[library]
        library_args = []
        for dependency, dependency_contract in LIBRARIES.items():
            if dependency in self.library_addresses:
                library_args.extend(["--libraries", f"{dependency_contract}:{self.library_addresses[dependency]}"])
        process = self.record_command([
            shutil.which("forge") or "forge", "create", contract, "--broadcast", "--unlocked",
            "--from", self.base_env["LOCAL_OWNER"], "--rpc-url", self.rpc.url, "--offline", "--json",
            *library_args,
        ], self.base_env, stage)
        try:
            result = json.loads(process.stdout)
        except json.JSONDecodeError as exc:
            raise DemoError(f"could not parse forge create JSON for {library}: {process.stdout[-1000:]}") from exc
        tx_hash = result.get("transactionHash")
        deployed = result.get("deployedTo")
        if not tx_hash or not deployed:
            raise DemoError(f"forge create omitted hash/address for {library}")
        self.capture_hashes(stage, [tx_hash])
        receipt = self.rpc.receipt(tx_hash)
        if receipt.get("contractAddress", "").lower() != deployed.lower():
            raise DemoError(f"library receipt address mismatch for {library}")
        self.library_addresses[library] = deployed
        self.evidence["libraries"][library] = {"contract": contract, "address": deployed, "transactionHash": tx_hash}
        return deployed

    def run_stage(self, stage: str, signature: str, extra_env: dict | None = None) -> subprocess.CompletedProcess:
        env = self.base_env.copy()
        if extra_env:
            env.update(extra_env)
        library_args = []
        for library, contract in LIBRARIES.items():
            library_args.extend(["--libraries", f"{contract}:{self.library_addresses[library]}"])
        process = self.record_command([
            shutil.which("forge") or "forge", "script", "script/LocalDemo.s.sol:LocalDemo",
            "--sig", signature, "--rpc-url", self.rpc.url, "--broadcast", "--unlocked",
            "--sender", self.base_env["LOCAL_OWNER"], "--slow", "--always-use-create-2-factory",
            "--non-interactive", "--offline", "--color", "never", "-vv", *library_args,
        ], env, stage)
        function_name = signature.split("(", 1)[0]
        latest = PROTOCOL / "broadcast" / "LocalDemo.s.sol" / str(CHAIN_ID) / f"{function_name}-latest.json"
        if not latest.exists():
            raise DemoError(f"Forge broadcast log missing after {stage}")
        broadcast = json.loads(latest.read_text())
        self.broadcast_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(latest, self.broadcast_dir / f"{stage}.json")
        hashes = [item.get("transactionHash") for item in broadcast.get("receipts", [])]
        if not hashes:
            hashes = [item.get("hash") for item in broadcast.get("transactions", [])]
        if not all(hashes):
            raise DemoError(f"Forge broadcast omitted transaction hashes for {stage}")
        self.capture_hashes(stage, hashes)
        return process

    def mine_at(self, timestamp: int) -> None:
        latest = self.rpc.block(self.rpc.block_number())
        if int(latest["timestamp"], 16) < timestamp:
            self.rpc.call("evm_setNextBlockTimestamp", [timestamp])
            self.rpc.call("evm_mine", [])

    def stage_transactions(self, stage: str) -> list[dict]:
        return [item for item in self.evidence["transactions"] if item["stage"] == stage]

    def collect_events(self, stage: str, signature: str, emitter: str) -> list[dict]:
        topic = "0x" + keccak256(signature.encode()).hex()
        collected = []
        for item in self.stage_transactions(stage):
            receipt = item["receipt"]
            for log in receipt["logs"]:
                if log["address"].lower() == emitter.lower() and log["topics"] and log["topics"][0] == topic:
                    collected.append({
                        "transactionHash": receipt["transactionHash"], "logIndex": log["logIndex"],
                        "address": log["address"], "topics": log["topics"], "data": log["data"],
                    })
        self.evidence["events"][f"{stage}:{signature}"] = collected
        return collected

    def verify_snapshot(self) -> dict:
        manifest = ROOT / "snapshot.sha256"
        if not manifest.exists():
            return {"available": False, "matched": 0}
        count = 0
        for line in manifest.read_text().splitlines():
            if not line.strip():
                continue
            expected, filename = line.split("  ", 1)
            path = Path(filename)
            if PROTOCOL not in path.parents:
                raise DemoError(f"snapshot manifest path escapes protocol: {path}")
            if sha256_file(path) != expected:
                raise DemoError(f"immutable snapshot mismatch: {path}")
            count += 1
        return {"available": True, "matched": count, "manifestSha256": sha256_file(manifest)}

    def source_hashes(self) -> dict:
        paths = list((PROTOCOL / "src").rglob("*.sol"))
        paths += [PROTOCOL / name for name in ["foundry.toml", "dependencies.lock.json", "remappings.txt"]]
        paths += [PROTOCOL / "script" / "LocalDemo.s.sol"]
        paths += list((ROOT / "tools" / "demo").glob("*.py"))
        paths += list((ROOT / "tools" / "demo").glob("*.md"))
        return {str(path.relative_to(ROOT)): sha256_file(path) for path in sorted(set(paths))}

    def capture_code(self) -> None:
        block_number = self.rpc.block_number()
        for name in ARTIFACTS:
            if name in LIBRARIES:
                contract_address = self.library_addresses[name]
            else:
                contract_address = self.evidence["contracts"][name]
            code = self.rpc.call("eth_getCode", [contract_address, hex(block_number)])
            if code == "0x":
                raise DemoError(f"empty runtime for {name}")
            check = runtime_check(name, contract_address, code, self.library_addresses, self.artifact_dir)
            check["blockNumber"] = block_number
            self.evidence.setdefault("codeReadbacks", []).append({"name": name, **check})
        for name in ["EnsembleRouter", "EnsembleHook"]:
            readback = next(item for item in self.evidence["codeReadbacks"] if item["name"] == name)
            deployed = load_artifact(name, self.artifact_dir)["deployedBytecode"]
            expected_links = sum(
                len(spans)
                for libraries in deployed.get("linkReferences", {}).values()
                for spans in libraries.values()
            )
            if readback["linkReferenceCount"] != expected_links or readback["linkReferencesVerified"] != expected_links:
                raise DemoError(f"{name} does not have all {expected_links} artifact-declared library links verified")

    def capture_blocks(self) -> None:
        latest = self.rpc.block_number()
        genesis = self.rpc.block(0)
        self.evidence["genesis"] = {
            "number": 0, "hash": genesis["hash"], "parentHash": genesis["parentHash"],
            "timestamp": int(genesis["timestamp"], 16),
        }
        blocks = []
        for number in range(1, latest + 1):
            block = self.rpc.block(number)
            blocks.append({
                "number": number, "hash": block["hash"], "parentHash": block["parentHash"],
                "timestamp": int(block["timestamp"], 16), "transactionHashes": block["transactions"],
            })
        self.evidence["blocks"] = blocks
        self.evidence["finalBlockNumber"] = latest

    def execute(self) -> dict:
        self.output.mkdir(parents=True, exist_ok=True)
        self.evidence["snapshotBefore"] = self.verify_snapshot()
        with Anvil(self.output, "run") as anvil:
            self.rpc = anvil.rpc
            accounts = self.rpc.call("eth_accounts", [])
            if len(accounts) < 3:
                raise DemoError("Anvil did not expose three unlocked public test accounts")
            owner, alice, bob = accounts[:3]
            self.base_env = {"LOCAL_OWNER": owner, "LOCAL_ALICE": alice, "LOCAL_BOB": bob}
            self.evidence["accounts"] = {"owner": owner, "alice": alice, "bob": bob, "unlocked": True}
            self.evidence["anvil"] = {"host": "127.0.0.1", "port": anvil.port, "ownedProcessGroup": True}
            self.record_command([shutil.which("forge") or "forge", "build", "--offline", "--force"], self.base_env, "build")
            self.artifact_dir.mkdir(parents=True, exist_ok=True)
            for artifact_name, relative in ARTIFACTS.items():
                shutil.copyfile(PROTOCOL / relative, self.artifact_dir / f"{artifact_name}.json")
            self.evidence["artifactHashes"] = {
                name: sha256_file(self.artifact_dir / f"{name}.json") for name in ARTIFACTS
            }
            self.deploy_library("library-forecast", "ForecastValidation")
            self.deploy_library("library-five-range", "FiveRangeAllocationExecution")
            self.deploy_library("library-direct-exit-execution", "DirectExitExecution")
            self.deploy_library("library-direct-exit-legacy", "DirectExitLegacy")
            self.deploy_library("library-direct-exit-evidence", "DirectExitEvidenceLib")

            process = self.run_stage("core", "deployCore()")
            for label, key in [
                ("LOCAL_MANAGER", "PoolManager"), ("LOCAL_TOKEN_A", "TokenA"), ("LOCAL_TOKEN_B", "TokenB"),
                ("LOCAL_TOKEN0", "token0"), ("LOCAL_TOKEN1", "token1"),
                ("LOCAL_ROUTER", "EnsembleRouter"), ("LOCAL_SCORING", "EnsembleScoring"),
            ]:
                value = parse_label(process.stdout, label)
                self.base_env[label] = value
                self.evidence["contracts"][key] = value
            manager = self.base_env["LOCAL_MANAGER"]
            router = self.base_env["LOCAL_ROUTER"]
            scoring = self.base_env["LOCAL_SCORING"]
            token0 = self.base_env["LOCAL_TOKEN0"]
            token1 = self.base_env["LOCAL_TOKEN1"]
            if int(token0, 16) >= int(token1, 16):
                raise DemoError("token currencies are not ordered")
            router_artifact = load_artifact("EnsembleRouter", self.artifact_dir)
            router_creation, router_creation_links = link_object(router_artifact["bytecode"], self.library_addresses)
            router_constructor_args = address_word(manager) + address_word(owner)
            router_deploys = [
                item for item in self.stage_transactions("core")
                if item["receipt"].get("contractAddress", "").lower() == router.lower()
            ]
            expected_router_creation_links = sum(
                len(spans)
                for libraries in router_artifact["bytecode"].get("linkReferences", {}).values()
                for spans in libraries.values()
            )
            if len(router_deploys) != 1 or router_creation_links != expected_router_creation_links:
                raise DemoError(
                    f"Router deployment or {expected_router_creation_links} artifact-declared creation links missing"
                )
            router_input = router_deploys[0]["transaction"]["input"]
            if router_input != router_creation + router_constructor_args.hex():
                raise DemoError("Router creation transaction does not match linked bytecode and constructor args")
            self.evidence["routerLinking"] = {
                "creationLinkReferences": router_creation_links, "verified": True,
                "creationTransactionHash": router_deploys[0]["receipt"]["transactionHash"],
                "creationBytecodeSha256": hashlib.sha256(bytes.fromhex(router_creation.removeprefix("0x"))).hexdigest(),
                "constructorArgs": "0x" + router_constructor_args.hex(),
            }
            reader = Reader(self.rpc, self.evidence)
            reader.call("core", "router-manager", router, "manager()", decoder=lambda d: address(words(d)[0]))
            reader.call("core", "router-owner", router, "owner()", decoder=lambda d: address(words(d)[0]))

            library_args = []
            for library, contract in LIBRARIES.items():
                library_args.extend(["--libraries", f"{contract}:{self.library_addresses[library]}"])
            probe = self.record_command([
                shutil.which("forge") or "forge", "script", "script/LocalDemo.s.sol:LocalDemo",
                "--sig", "logHookInitCode()", "--offline", "--color", "never", "-vv", *library_args,
            ], self.base_env, "hook-initcode")
            init_code = bytes.fromhex(parse_bytes_label(probe.stdout, "LOCAL_HOOK_INITCODE").removeprefix("0x"))
            hook_artifact = load_artifact("EnsembleHook", self.artifact_dir)
            _, hook_creation_links = link_object(hook_artifact["bytecode"], self.library_addresses)
            constructor_args = hook_constructor_args(manager, router, scoring, token0, token1, owner, alice, bob)
            if not init_code.endswith(constructor_args):
                raise DemoError("Solidity hook constructor arguments differ from runner encoding")
            linked_creation_bytes = init_code[:-len(constructor_args)]
            factory_code = self.rpc.call("eth_getCode", [CREATE2_FACTORY, "latest"])
            if factory_code == "0x":
                raise DemoError("Anvil default CREATE2 factory is unavailable")
            salt, predicted, attempts = mine_hook(init_code)
            init_path = self.output / "hook-initcode.txt"
            init_path.write_text("0x" + init_code.hex() + "\n")
            self.evidence["hookMining"] = {
                "factory": CREATE2_FACTORY, "factoryCode": factory_code, "salt": salt,
                "predictedAddress": predicted, "attempts": attempts, "creationLinkReferences": hook_creation_links,
                "creationBytecodeSha256": hashlib.sha256(linked_creation_bytes).hexdigest(),
                "constructorArgs": "0x" + constructor_args.hex(), "initCodeHash": "0x" + keccak256(init_code).hex(),
                "initCodeSha256": hashlib.sha256(init_code).hexdigest(), "initCodeFile": str(init_path.relative_to(ROOT)),
            }
            process = self.run_stage("hook", "deployHook()", {
                "LOCAL_HOOK_SALT": salt, "LOCAL_HOOK_PREDICTED": predicted,
            })
            hook = parse_label(process.stdout, "LOCAL_HOOK")
            swap_router = parse_label(process.stdout, "LOCAL_SWAP_ROUTER")
            pool_id = parse_bytes_label(process.stdout, "LOCAL_POOL_ID")
            hook_factory_txs = [
                item for item in self.stage_transactions("hook")
                if (item["transaction"].get("to") or "").lower() == CREATE2_FACTORY.lower()
            ]
            expected_factory_input = "0x" + salt.removeprefix("0x") + init_code.hex()
            if len(hook_factory_txs) != 1 or hook_factory_txs[0]["transaction"]["input"] != expected_factory_input:
                raise DemoError("hook CREATE2 transaction does not match mined salt and actual initcode")
            self.evidence["hookMining"]["factoryTransactionHash"] = hook_factory_txs[0]["receipt"]["transactionHash"]
            self.evidence["hookMining"]["factoryInputVerified"] = True
            if hook.lower() != predicted.lower():
                raise DemoError("deployed hook differs from mined address")
            self.base_env.update({"LOCAL_HOOK": hook, "LOCAL_SWAP_ROUTER": swap_router})
            self.evidence["contracts"].update({"EnsembleHook": hook, "LocalSwapRouter": swap_router})
            self.evidence["poolId"] = pool_id
            self.evidence["hookMining"]["deployedAddress"] = hook
            self.evidence["hookMining"]["addressFlags"] = int(hook, 16) & 0x3FFF
            key = reader.call("hook", "poolKey", hook, "poolKey()", decoder=decode_pool_key)
            if key["hooks"].lower() != hook.lower() or key["currency0"].lower() != token0.lower():
                raise DemoError("hook PoolKey mismatch")
            computed_pool_id = "0x" + keccak256(
                address_word(token0) + address_word(token1) + word(3000) + word(60) + address_word(hook)
            ).hex()
            if computed_pool_id != pool_id:
                raise DemoError("PoolId does not match actual PoolKey")
            reader.call("hook", "router-hook", router, "hook()", decoder=lambda d: address(words(d)[0]))
            reader.call("hook", "hook-scoring", hook, "scoring()", decoder=lambda d: address(words(d)[0]))

            self.run_stage("open-commit", "openAndCommit()")
            opened = reader.state("open-commit", hook)
            reader.config("open-commit", hook)
            forecast_a = reader.forecast("open-commit", hook, 1, alice, "alice")
            forecast_b = reader.forecast("open-commit", hook, 1, bob, "bob")
            slot0 = reader.slot0("open-commit", manager, pool_id)
            if opened["phase"] != 1 or opened["epoch"] != 1 or slot0["tick"] != -120:
                raise DemoError("real pool/open phase mismatch")
            if not forecast_a["commitment"].strip("0x0") or not forecast_b["commitment"].strip("0x0"):
                raise DemoError("missing commitments")
            self.collect_events("open-commit", "Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)", manager)

            self.mine_at(opened["commitDeadline"])
            self.run_stage("reveal", "beginRevealAndReveal()")
            revealed_a = reader.forecast("reveal", hook, 1, alice, "alice")
            revealed_b = reader.forecast("reveal", hook, 1, bob, "bob")
            if not all([revealed_a["valid"], revealed_a["revealed"], revealed_b["valid"], revealed_b["revealed"]]):
                raise DemoError("forecast reveal failed")

            self.mine_at(opened["revealDeadline"])
            self.run_stage("lock", "lockCohort()")
            locked = reader.state("lock", hook)
            policy = reader.policy("lock", hook, 1)
            roster = reader.call("lock", "roster", hook, "getRoster()", decoder=decode_roster)
            if not locked["validCohortLocked"] or locked["phase"] != 2 or policy["reason"] != 3:
                raise DemoError("two-valid cohort was not locked")
            if roster["weights"] != [WAD // 2, WAD // 2]:
                raise DemoError("unexpected initial roster weights")

            self.mine_at(opened["revealDeadline"] + 1)
            process = self.run_stage("apply", "applyAllocation()")
            request_hex = parse_bytes_label(process.stdout, "LOCAL_REQUEST")
            plan_hex = parse_bytes_label(process.stdout, "LOCAL_PLAN")
            request = decode_request(request_hex)
            plan = decode_plan(plan_hex)
            active_set = parse_bytes_label(process.stdout, "LOCAL_ACTIVE_SET")
            allocation_evidence = parse_bytes_label(process.stdout, "LOCAL_ALLOCATION_EVIDENCE")
            self.evidence["allocation"] = {
                "ownerSuppliedMarks": {"mark0": request["mark0"], "mark1": request["mark1"],
                                       "markDecimals": request["markDecimals"], "quoteDecimals": request["quoteDecimals"],
                                       "markTimestamp": request["markTimestamp"], "sourceIdentity": request["sourceIdentity"]},
                "requestAbi": request_hex, "request": request, "planAbi": plan_hex, "plan": plan,
                "activePositionSetHash": active_set, "allocationEvidenceHash": allocation_evidence,
            }
            active = reader.state("apply", hook)
            applied_policy = reader.policy("apply", hook, 1)
            reader.call("apply", "five-active", router, "fiveRangeAllocationActive(uint64)", word(1),
                        lambda d: boolean(words(d)[0]))
            reader.call("apply", "five-set-hash", router, "fiveRangePositionSetHash(uint64)", word(1))
            reader.call("apply", "five-evidence-hash", router, "fiveRangeAllocationEvidenceHash(uint64)", word(1))
            reader.balance("apply", token0, router, "router-token0")
            reader.balance("apply", token1, router, "router-token1")
            positions = []
            for i, leg in enumerate(plan["legs"]):
                positions.append(reader.position("apply", manager, pool_id, router, leg["position"], i, f"position-{i}"))
            self.evidence["positionReadsAfterApply"] = positions
            if active["phase"] != 3 or active["activePositionSetHash"] != active_set:
                raise DemoError("allocation did not enter ACTIVE with expected set")
            if active["allocationHash"] != allocation_evidence or applied_policy["allocationHash"] != allocation_evidence:
                raise DemoError("allocation evidence hash mismatch")
            if any(item["liquidity"] != item["position"]["liquidity"] or item["liquidity"] == 0 for item in positions):
                raise DemoError("five real position readback mismatch")
            evidence_events = self.collect_events(
                "apply", "FiveRangeAllocationEvidence(bytes32,bytes32,uint64,bytes32,bytes32)", router,
            )
            applied_events = self.collect_events(
                "apply", "ALLOCATION_APPLIED(bytes32,uint64,bytes32,bytes32,bytes32,int24,uint64,uint64)", hook,
            )
            if len(evidence_events) != 1 or len(applied_events) != 1:
                raise DemoError("missing real allocation events")
            event_words = words(evidence_events[0]["data"])
            if [hash32(item) for item in event_words] != [active_set, allocation_evidence]:
                raise DemoError("allocation event data mismatch")

            self.mine_at(active["observationStartedAt"] + 10)
            self.run_stage("swap-one", "swapOne()")
            swap_one_state = reader.state("swap-one", hook)
            swap_one_slot0 = reader.slot0("swap-one", manager, pool_id)
            swap_one_events = self.collect_events("swap-one", "SwapObserved(bytes32,uint64,int24,int24,address)", hook)
            if len(swap_one_events) != 1 or swap_one_state["observationSwapCount"] != 1:
                raise DemoError("first real swap observation missing")
            first_data = words(swap_one_events[0]["data"])
            first_previous, first_current = sint(first_data[0], 24), sint(first_data[1], 24)
            if first_previous != -120 or first_current != swap_one_slot0["tick"] or swap_one_state["lastTick"] != first_current:
                raise DemoError("first swap tick chain mismatch")
            self.evidence["events"]["swap-one:SwapObserved(bytes32,uint64,int24,int24,address)"][0]["decoded"] = {
                "previousTick": first_previous, "currentTick": first_current, "sender": address(first_data[2]),
            }

            self.mine_at(active["observationStartedAt"] + 30)
            self.run_stage("swap-two", "swapTwo()")
            swap_two_state = reader.state("swap-two", hook)
            swap_two_slot0 = reader.slot0("swap-two", manager, pool_id)
            swap_two_events = self.collect_events("swap-two", "SwapObserved(bytes32,uint64,int24,int24,address)", hook)
            if len(swap_two_events) != 1 or swap_two_state["observationSwapCount"] != 2:
                raise DemoError("second real swap observation missing")
            second_data = words(swap_two_events[0]["data"])
            second_previous, second_current = sint(second_data[0], 24), sint(second_data[1], 24)
            if second_previous != first_current or second_current != swap_two_slot0["tick"]:
                raise DemoError("opposite-direction swap tick chain mismatch")
            if second_current <= first_current:
                raise DemoError("second swap did not move tick in opposite direction")
            self.evidence["events"]["swap-two:SwapObserved(bytes32,uint64,int24,int24,address)"][0]["decoded"] = {
                "previousTick": second_previous, "currentTick": second_current, "sender": address(second_data[2]),
            }

            self.mine_at(active["observationEndsAt"])
            self.run_stage("close", "closeEpoch()")
            closed = reader.state("close", hook)
            close_events = self.collect_events("close", "ObservationFlushed(bytes32,uint64,uint64,uint64,int24,uint8,uint64,uint64)", hook)
            if closed["phase"] != 4 or closed["lastObservedAt"] != closed["observationEndsAt"]:
                raise DemoError("observation did not close at exclusive end")
            if sum(closed["elapsedSeconds"]) != closed["observationEndsAt"] - closed["observationStartedAt"]:
                raise DemoError("occupancy elapsed sum mismatch")
            if not close_events:
                raise DemoError("missing occupancy flush event")

            config = reader.config("close", hook)
            self.mine_at(active["observationEndsAt"] + config["callbackGracePeriod"])
            self.run_stage("finalize", "finalizeEpoch()")
            finalized = reader.state("finalize", hook)
            epoch_score = reader.call("finalize", "epoch-score", hook, "getEpochScore(uint64)", word(1), decode_epoch_score)
            score_a = reader.call("finalize", "score-alice", hook, "getCuratorScore(uint64,address)",
                                  word(1) + address_word(alice), decode_curator_score)
            score_b = reader.call("finalize", "score-bob", hook, "getCuratorScore(uint64,address)",
                                  word(1) + address_word(bob), decode_curator_score)
            final_roster = reader.call("finalize", "roster", hook, "getRoster()", decoder=decode_roster)
            reader.policy("finalize", hook, 1)
            reader.forecast("finalize", hook, 1, alice, "alice")
            reader.forecast("finalize", hook, 1, bob, "bob")
            curator_events = self.collect_events(
                "finalize", "CuratorScored(bytes32,uint64,address,int256,uint256,uint256)", hook,
            )
            epoch_events = self.collect_events(
                "finalize", "EpochScored(bytes32,uint64,bytes32,bytes32,bytes32,uint256[5],uint256[2])", hook,
            )
            if finalized["phase"] != 5 or not epoch_score["available"] or not score_a["available"] or not score_b["available"]:
                raise DemoError("finalization/scoring readback unavailable")
            if sum(epoch_score["yWad"]) != WAD or sum(final_roster["weights"]) != WAD:
                raise DemoError("score or roster sums are invalid")
            if len(curator_events) != 2 or len(epoch_events) != 1:
                raise DemoError("missing scoring events")

            self.run_stage("remove", "removeAllocation()", {"LOCAL_PLAN": plan_hex})
            removed_state = reader.state("remove", hook)
            reader.call("remove", "five-active", router, "fiveRangeAllocationActive(uint64)", word(1),
                        lambda d: boolean(words(d)[0]))
            reader.balance("remove", token0, router, "router-token0")
            reader.balance("remove", token1, router, "router-token1")
            removed_positions = []
            for i, leg in enumerate(plan["legs"]):
                removed_positions.append(reader.position("remove", manager, pool_id, router, leg["position"], i, f"position-{i}"))
            self.evidence["positionReadsAfterRemoval"] = removed_positions
            removal_events = self.collect_events("remove", "ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)", manager)
            if removed_state["phase"] != 5 or any(item["liquidity"] != 0 for item in removed_positions):
                raise DemoError("five-range inventory was not fully removed")
            if self.evidence["stageReadbacks"]["remove"]["five-active"]:
                raise DemoError("router still marks five-range allocation active")
            if len(removal_events) != 5:
                raise DemoError("expected five real ModifyLiquidity removal events")

            self.run_stage("reset-reopen", "resetAndReopen()")
            reopened = reader.state("reset-reopen", hook)
            historical = reader.call("reset-reopen", "historical-epoch-1", hook, "getHistoricalState(uint64)",
                                     word(1), decode_state)
            reader.call("reset-reopen", "epoch-1-score", hook, "getEpochScore(uint64)", word(1), decode_epoch_score)
            reader.call("reset-reopen", "epoch-1-set-hash", router, "fiveRangePositionSetHash(uint64)", word(1))
            reader.call("reset-reopen", "epoch-1-evidence-hash", router, "fiveRangeAllocationEvidenceHash(uint64)", word(1))
            if reopened["phase"] != 1 or reopened["epoch"] != 2 or reopened["activePositionSetHash"] != "0x" + "00" * 32:
                raise DemoError("reset/reopen did not create fresh epoch 2")
            if historical["phase"] != 5 or historical["epoch"] != 1 or historical["allocationHash"] != allocation_evidence:
                raise DemoError("finalized historical evidence was not preserved")

            self.capture_code()
            self.capture_blocks()
            self.evidence["snapshotAfter"] = self.verify_snapshot()
            self.evidence["sourceHashes"] = self.source_hashes()
            self.evidence["receiptCount"] = len(self.evidence["transactions"])
            self.evidence["receiptCountsByStage"] = {
                stage: len(self.stage_transactions(stage)) for stage in EXPECTED_STAGES
            }
            self.evidence["status"] = "success"
            self.evidence["completedAtUnix"] = int(time.time())
        write_json(self.evidence_path, self.evidence)
        validate_evidence(self.evidence, check_sources=True, artifact_dir=self.artifact_dir)
        return self.evidence

    def run(self) -> dict:
        try:
            return self.execute()
        except Exception as exc:
            self.evidence["status"] = "failed"
            self.evidence["failedSteps"].append({"error": str(exc), "atUnix": int(time.time())})
            if self.rpc:
                self.evidence["receiptCount"] = len(self.evidence["transactions"])
            write_json(self.evidence_path, self.evidence)
            raise


def normalize_receipt(receipt: dict) -> dict:
    fields = [
        "transactionHash", "transactionIndex", "blockNumber", "blockHash", "from", "to", "contractAddress",
        "gasUsed", "cumulativeGasUsed", "effectiveGasPrice", "status", "logs", "logsBloom", "type",
    ]
    return {field: receipt.get(field) for field in fields}


def decode_single_word(data: str) -> bytes:
    decoded = words(data)
    if len(decoded) != 1:
        raise DemoError(f"single-word ABI response expected, got {len(decoded)} words")
    return decoded[0]


def decode_slot0_readback(data: str, pool_id: str) -> dict:
    value = uint(decode_single_word(data))
    return {
        "sqrtPriceX96": value & ((1 << 160) - 1),
        "tick": sint(word((value >> 160) & 0xFFFFFF), 24),
        "protocolFee": (value >> 184) & 0xFFFFFF,
        "lpFee": (value >> 208) & 0xFFFFFF,
        "poolStateSlot": "0x" + keccak256(bytes32(pool_id) + word(6)).hex(),
    }


def decode_recorded_readback(readback: dict, evidence: dict) -> object:
    data = readback["data"]
    function_selector = data[:10].lower()
    if function_selector == "0x" + selector("extsload(bytes32)").hex():
        if readback["name"] == "slot0":
            return decode_slot0_readback(readback["result"], evidence["poolId"])
        if readback["name"].startswith("position-"):
            return uint(decode_single_word(readback["result"])) & ((1 << 128) - 1)
        raise DemoError(f"unknown extsload annotation: {readback['stage']}:{readback['name']}")
    decoders = {
        "getState()": decode_state,
        "getHistoricalState(uint64)": decode_state,
        "getConfig()": decode_config,
        "getPolicy(uint64)": decode_policy,
        "getForecast(uint64,address)": decode_forecast,
        "getRoster()": decode_roster,
        "getEpochScore(uint64)": decode_epoch_score,
        "getCuratorScore(uint64,address)": decode_curator_score,
        "poolKey()": decode_pool_key,
        "balanceOf(address)": lambda result: uint(decode_single_word(result)),
        "fiveRangeAllocationActive(uint64)": lambda result: boolean(decode_single_word(result)),
        "fiveRangePositionSetHash(uint64)": lambda result: hash32(decode_single_word(result)),
        "fiveRangeAllocationEvidenceHash(uint64)": lambda result: hash32(decode_single_word(result)),
        "manager()": lambda result: address(decode_single_word(result)),
        "owner()": lambda result: address(decode_single_word(result)),
        "hook()": lambda result: address(decode_single_word(result)),
        "scoring()": lambda result: address(decode_single_word(result)),
    }
    for signature, decoder in decoders.items():
        if function_selector == "0x" + selector(signature).hex():
            return decoder(readback["result"])
    raise DemoError(f"no decoder for recorded readback: {readback['stage']}:{readback['name']}")


def recompute_stage_readbacks(evidence: dict) -> dict:
    recomputed = {}
    seen = set()
    for readback in evidence.get("readbacks", []):
        key = (readback["stage"], readback["name"])
        if key in seen:
            raise DemoError(f"duplicate raw readback: {key[0]}:{key[1]}")
        seen.add(key)
        recomputed.setdefault(key[0], {})[key[1]] = decode_recorded_readback(readback, evidence)
    if evidence.get("stageReadbacks") != recomputed:
        raise DemoError("decoded stage annotations do not match every raw eth_call result")
    return recomputed


EVENT_EMITTERS = {
    "open-commit:Initialize(bytes32,address,address,uint24,int24,address,uint160,int24)": "PoolManager",
    "apply:FiveRangeAllocationEvidence(bytes32,bytes32,uint64,bytes32,bytes32)": "EnsembleRouter",
    "apply:ALLOCATION_APPLIED(bytes32,uint64,bytes32,bytes32,bytes32,int24,uint64,uint64)": "EnsembleHook",
    "swap-one:SwapObserved(bytes32,uint64,int24,int24,address)": "EnsembleHook",
    "swap-two:SwapObserved(bytes32,uint64,int24,int24,address)": "EnsembleHook",
    "close:ObservationFlushed(bytes32,uint64,uint64,uint64,int24,uint8,uint64,uint64)": "EnsembleHook",
    "finalize:CuratorScored(bytes32,uint64,address,int256,uint256,uint256)": "EnsembleHook",
    "finalize:EpochScored(bytes32,uint64,bytes32,bytes32,bytes32,uint256[5],uint256[2])": "EnsembleHook",
    "remove:ModifyLiquidity(bytes32,address,int24,int24,int256,bytes32)": "PoolManager",
}


def recompute_collected_events(evidence: dict) -> dict:
    recomputed = {}
    for key, contract_name in EVENT_EMITTERS.items():
        stage, signature = key.split(":", 1)
        topic = "0x" + keccak256(signature.encode()).hex()
        emitter = evidence["contracts"][contract_name]
        collected = []
        for item in evidence["transactions"]:
            if item["stage"] != stage:
                continue
            receipt = item["receipt"]
            for log in receipt["logs"]:
                if log["address"].lower() != emitter.lower() or not log["topics"] or log["topics"][0] != topic:
                    continue
                event = {
                    "transactionHash": receipt["transactionHash"], "logIndex": log["logIndex"],
                    "address": log["address"], "topics": log["topics"], "data": log["data"],
                }
                if signature == "SwapObserved(bytes32,uint64,int24,int24,address)":
                    event_words = words(log["data"])
                    if len(event_words) != 3:
                        raise DemoError("SwapObserved event data word count mismatch")
                    event["decoded"] = {
                        "previousTick": sint(event_words[0], 24), "currentTick": sint(event_words[1], 24),
                        "sender": address(event_words[2]),
                    }
                collected.append(event)
        recomputed[key] = collected
    if evidence.get("events") != recomputed:
        raise DemoError("collected event annotations do not match raw receipt logs")
    return recomputed


def recompute_allocation(evidence: dict, stages: dict, events: dict) -> dict:
    allocation = evidence["allocation"]
    request = decode_request(allocation["requestAbi"])
    plan = decode_plan(allocation["planAbi"])
    apply = stages["apply"]
    active_set = apply["five-set-hash"]
    evidence_hash = apply["five-evidence-hash"]
    expected_marks = {
        key: request[key] for key in ["mark0", "mark1", "markDecimals", "quoteDecimals", "markTimestamp", "sourceIdentity"]
    }
    expected = {
        "ownerSuppliedMarks": expected_marks, "requestAbi": allocation["requestAbi"], "request": request,
        "planAbi": allocation["planAbi"], "plan": plan,
        "activePositionSetHash": active_set, "allocationEvidenceHash": evidence_hash,
    }
    if allocation != expected:
        raise DemoError("allocation request/plan/hash annotations do not match ABI and Router readbacks")
    if apply["state"]["activePositionSetHash"] != active_set or apply["state"]["allocationHash"] != evidence_hash:
        raise DemoError("Hook active-set/allocation hashes do not match Router readbacks")
    if apply["policy"]["allocationHash"] != evidence_hash or stages["finalize"]["policy"]["allocationHash"] != evidence_hash:
        raise DemoError("PolicyRecord allocation hash does not match Router readbacks")
    historical = stages["reset-reopen"]["historical-epoch-1"]
    if historical["activePositionSetHash"] != active_set or historical["allocationHash"] != evidence_hash:
        raise DemoError("historical Hook allocation hashes do not match Router readbacks")
    if stages["reset-reopen"]["epoch-1-set-hash"] != active_set or \
            stages["reset-reopen"]["epoch-1-evidence-hash"] != evidence_hash:
        raise DemoError("historical Router allocation hashes do not match apply readbacks")

    router_events = events["apply:FiveRangeAllocationEvidence(bytes32,bytes32,uint64,bytes32,bytes32)"]
    hook_events = events["apply:ALLOCATION_APPLIED(bytes32,uint64,bytes32,bytes32,bytes32,int24,uint64,uint64)"]
    if len(router_events) != 1 or len(hook_events) != 1:
        raise DemoError("allocation evidence events are incomplete")
    router_event = router_events[0]
    router_data = words(router_event["data"])
    if len(router_data) != 2 or [hash32(item) for item in router_data] != [active_set, evidence_hash]:
        raise DemoError("Router allocation event hashes do not match readbacks")
    if len(router_event["topics"]) != 4 or router_event["topics"][2].lower() != evidence["poolId"].lower() or \
            uint(bytes32(router_event["topics"][3])) != 1:
        raise DemoError("Router allocation event pool/epoch binding mismatch")
    hook_event = hook_events[0]
    hook_data = words(hook_event["data"])
    if len(hook_data) != 6 or hash32(hook_data[2]) != active_set:
        raise DemoError("Hook allocation event active-set hash does not match readbacks")
    if hash32(hook_data[0]) != apply["state"]["gridHash"] or hash32(hook_data[1]) != apply["state"]["policyDigest"] or \
            sint(hook_data[3], 24) != apply["state"]["startingTick"] or \
            uint(hook_data[4]) != apply["state"]["observationStartedAt"] or \
            uint(hook_data[5]) != apply["state"]["observationEndsAt"]:
        raise DemoError("Hook allocation event state binding mismatch")
    if len(hook_event["topics"]) != 3 or hook_event["topics"][1].lower() != evidence["poolId"].lower() or \
            uint(bytes32(hook_event["topics"][2])) != 1:
        raise DemoError("Hook allocation event pool/epoch binding mismatch")
    return plan


def recompute_position_annotations(evidence: dict, stages: dict, plan: dict) -> None:
    manager = evidence["contracts"]["PoolManager"]
    router = evidence["contracts"]["EnsembleRouter"]
    for stage, annotation_key in [("apply", "positionReadsAfterApply"), ("remove", "positionReadsAfterRemoval")]:
        expected = []
        for index, leg in enumerate(plan["legs"]):
            position = leg["position"]
            name = f"position-{index}"
            slot = position_slot(evidence["poolId"], router, position)
            raw = next(
                (item for item in evidence["readbacks"] if item["stage"] == stage and item["name"] == name), None,
            )
            expected_data = "0x" + (selector("extsload(bytes32)") + bytes32(slot)).hex()
            if raw is None or raw["to"].lower() != manager.lower() or raw["data"].lower() != expected_data.lower():
                raise DemoError(f"raw position call mismatch: {stage}:{name}")
            expected.append({
                "index": index, "position": position, "positionStorageSlot": slot,
                "liquidity": stages[stage][name],
            })
        if evidence.get(annotation_key) != expected:
            raise DemoError(f"position annotations do not match plan and raw calls: {stage}")


def recompute_scoring(evidence: dict, stages: dict, events: dict) -> None:
    finalized = stages["finalize"]
    epoch_score = finalized["epoch-score"]
    roster = finalized["roster"]
    if not epoch_score["available"] or sum(epoch_score["yWad"]) != WAD:
        raise DemoError("recomputed epoch outcome is unavailable or does not sum to WAD")
    if sum(roster["weights"]) != WAD:
        raise DemoError("recomputed final roster weights do not sum to WAD")
    epoch_events = events["finalize:EpochScored(bytes32,uint64,bytes32,bytes32,bytes32,uint256[5],uint256[2])"]
    if len(epoch_events) != 1:
        raise DemoError("final epoch scoring event is incomplete")
    event_words = words(epoch_events[0]["data"])
    if len(event_words) != 10:
        raise DemoError("EpochScored event data word count mismatch")
    event_outcome = [uint(item) for item in event_words[3:8]]
    event_weights = [uint(item) for item in event_words[8:10]]
    if event_outcome != epoch_score["yWad"] or event_weights != roster["weights"]:
        raise DemoError("EpochScored event does not match recomputed score and roster")
    if hash32(event_words[0]) != epoch_score["priorRosterHash"] or hash32(event_words[1]) != roster["hash"] or \
            hash32(event_words[2]) != epoch_score["scoreSetHash"]:
        raise DemoError("EpochScored event hash binding mismatch")
    if sum(event_outcome) != WAD or sum(event_weights) != WAD:
        raise DemoError("EpochScored event outcome or roster weights do not sum to WAD")


def recompute_evidence_annotations(evidence: dict) -> None:
    stages = recompute_stage_readbacks(evidence)
    events = recompute_collected_events(evidence)
    plan = recompute_allocation(evidence, stages, events)
    recompute_position_annotations(evidence, stages, plan)
    recompute_scoring(evidence, stages, events)


def validate_chain_bindings(evidence: dict) -> None:
    genesis = evidence.get("genesis", {})
    if genesis.get("number") != 0:
        raise DemoError("genesis number mismatch")
    bytes32(genesis.get("hash", ""))
    blocks = evidence.get("blocks", [])
    if not blocks or evidence.get("finalBlockNumber") != len(blocks):
        raise DemoError("final block number and block evidence count mismatch")
    transactions = {item["transaction"]["hash"]: item for item in evidence["transactions"]}
    seen = set()
    previous_hash = genesis["hash"]
    previous_timestamp = genesis["timestamp"]
    for index, block in enumerate(blocks, start=1):
        if block.get("number") != index:
            raise DemoError(f"block number linkage mismatch at {index}")
        bytes32(block.get("hash", ""))
        bytes32(block.get("parentHash", ""))
        if block["parentHash"].lower() != previous_hash.lower():
            raise DemoError(f"block parent hash mismatch at {index}")
        if block["timestamp"] < previous_timestamp:
            raise DemoError(f"block timestamp linkage mismatch at {index}")
        for transaction_index, tx_hash in enumerate(block["transactionHashes"]):
            if tx_hash in seen or tx_hash not in transactions:
                raise DemoError(f"duplicate or missing block transaction {tx_hash}")
            seen.add(tx_hash)
            item = transactions[tx_hash]
            transaction = item["transaction"]
            receipt = item["receipt"]
            for record in (transaction, receipt):
                if int(record["blockNumber"], 16) != index or int(record["transactionIndex"], 16) != transaction_index:
                    raise DemoError(f"transaction block number/index mismatch: {tx_hash}")
                if record["blockHash"].lower() != block["hash"].lower():
                    raise DemoError(f"transaction/receipt block hash mismatch: {tx_hash}")
        previous_hash = block["hash"]
        previous_timestamp = block["timestamp"]
    if seen != set(transactions):
        raise DemoError("not every receipt appears exactly once in recorded block order")


def declared_link_count(obj: dict) -> int:
    return sum(
        len(spans)
        for libraries in obj.get("linkReferences", {}).values()
        for spans in libraries.values()
    )


def validate_artifact_hashes(evidence: dict, artifact_dir: Path) -> None:
    artifact_hashes = evidence.get("artifactHashes", {})
    if not isinstance(artifact_hashes, dict) or set(artifact_hashes) != set(ARTIFACTS):
        raise DemoError("captured artifact hash evidence is incomplete or unexpected")
    for name in ARTIFACTS:
        path = artifact_dir / f"{name}.json"
        expected = artifact_hashes[name]
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise DemoError(f"invalid captured artifact SHA-256 annotation: {name}")
        if not path.is_file() or sha256_file(path) != expected:
            raise DemoError(f"captured artifact hash mismatch: {name}")


def validate_library_and_runtime_artifacts(
        evidence: dict, artifact_dir: Path) -> tuple[dict[str, str], dict[str, dict]]:
    libraries = evidence.get("libraries", {})
    if not isinstance(libraries, dict) or set(libraries) != set(LIBRARIES):
        raise DemoError("deployed library evidence is incomplete or unexpected")
    library_addresses = {}
    for name, contract in LIBRARIES.items():
        record = libraries[name]
        if record.get("contract") != contract or not isinstance(record.get("address"), str):
            raise DemoError(f"library contract/address annotation mismatch: {name}")
        library_addresses[name] = record["address"]

    runtime_records = evidence.get("codeReadbacks", [])
    runtime_names = [item.get("name") for item in runtime_records]
    if len(runtime_names) != len(set(runtime_names)) or set(runtime_names) != set(ARTIFACTS):
        raise DemoError("runtime evidence must contain exactly one record for every expected artifact")
    runtimes_by_name = {item["name"]: item for item in runtime_records}
    for record in runtime_records:
        name = record["name"]
        check = runtime_check(
            name, record.get("address"), record.get("runtimeCode"), library_addresses, artifact_dir,
        )
        expected = {"name": name, **check, "blockNumber": record.get("blockNumber")}
        if record != expected:
            raise DemoError(f"named runtime metadata does not match captured artifact: {name}")

    transactions = evidence.get("transactions", [])
    for name, stage in LIBRARY_STAGES.items():
        record = libraries[name]
        deployments = [item for item in transactions if item.get("stage") == stage]
        if len(deployments) != 1:
            raise DemoError(f"expected exactly one named deployment stage receipt for {name}")
        deployment = deployments[0]
        transaction = deployment["transaction"]
        receipt = deployment["receipt"]
        if record.get("transactionHash") != receipt.get("transactionHash"):
            raise DemoError(f"library transaction hash/stage mismatch: {name}")
        contract_address = receipt.get("contractAddress")
        if not isinstance(contract_address, str) or contract_address.lower() != record["address"].lower():
            raise DemoError(f"library receipt address mismatch: {name}")
        artifact = load_artifact(name, artifact_dir)
        linked_creation, creation_links = link_object(artifact["bytecode"], library_addresses)
        if creation_links != declared_link_count(artifact["bytecode"]):
            raise DemoError(f"library creation link count mismatch: {name}")
        if transaction.get("input") != linked_creation:
            raise DemoError(f"library creation input does not match captured linked artifact: {name}")
        runtime = runtimes_by_name[name]
        if runtime["address"].lower() != record["address"].lower():
            raise DemoError(f"same-named library runtime address mismatch: {name}")
    return library_addresses, runtimes_by_name


def validate_router_creation(
        evidence: dict, artifact_dir: Path, library_addresses: dict[str, str],
        runtimes_by_name: dict[str, dict]) -> None:
    artifact = load_artifact("EnsembleRouter", artifact_dir)
    linked_creation, creation_links = link_object(artifact["bytecode"], library_addresses)
    declared_creation_links = declared_link_count(artifact["bytecode"])
    declared_runtime_links = declared_link_count(artifact["deployedBytecode"])
    router_runtime = runtimes_by_name["EnsembleRouter"]
    if (
        declared_creation_links == 0
        or creation_links != declared_creation_links
        or declared_runtime_links != declared_creation_links
        or router_runtime["linkReferenceCount"] != declared_runtime_links
        or router_runtime["linkReferencesVerified"] != declared_runtime_links
    ):
        raise DemoError(
            "Router artifact must declare and verify matching nonzero creation/runtime links: "
            f"creation={declared_creation_links}, runtime={declared_runtime_links}"
        )

    router_address = evidence["contracts"]["EnsembleRouter"]
    router_deploys = [
        item for item in evidence["transactions"]
        if item.get("stage") == "core"
        and (item["receipt"].get("contractAddress") or "").lower() == router_address.lower()
    ]
    if len(router_deploys) != 1:
        raise DemoError("expected exactly one core Router deployment receipt at the recorded address")
    deployment = router_deploys[0]
    constructor_args = address_word(evidence["contracts"]["PoolManager"]) + address_word(evidence["accounts"]["owner"])
    if deployment["transaction"].get("input") != linked_creation + constructor_args.hex():
        raise DemoError("Router creation input does not match captured linked artifact and constructor args")
    expected = {
        "creationLinkReferences": declared_creation_links,
        "verified": True,
        "creationTransactionHash": deployment["receipt"]["transactionHash"],
        "creationBytecodeSha256": hashlib.sha256(bytes.fromhex(linked_creation.removeprefix("0x"))).hexdigest(),
        "constructorArgs": "0x" + constructor_args.hex(),
    }
    if evidence.get("routerLinking") != expected:
        raise DemoError("Router creation transaction/hash/constructor annotations do not match raw evidence")


def validate_evidence(evidence: dict, check_sources: bool = True,
                      artifact_dir: Path | None = None) -> None:
    if evidence.get("schemaVersion") != SCHEMA:
        raise DemoError("evidence schema version mismatch")
    if evidence.get("status") != "success" or evidence.get("chainId") != CHAIN_ID:
        raise DemoError("evidence is not a successful chain-31337 run")
    if evidence.get("failedSteps"):
        raise DemoError("evidence contains failed steps")
    transactions = evidence.get("transactions", [])
    if not transactions or evidence.get("receiptCount") != len(transactions):
        raise DemoError("missing transactions or receipt count mismatch")
    hashes = [item["receipt"]["transactionHash"] for item in transactions]
    if len(set(hashes)) != len(hashes):
        raise DemoError("duplicate transaction hashes")
    for item in transactions:
        if item["receipt"].get("status") != "0x1":
            raise DemoError(f"reverted receipt {item['receipt'].get('transactionHash')}")
        if item["transaction"].get("hash") != item["receipt"].get("transactionHash"):
            raise DemoError("transaction/receipt hash mismatch")
    for stage, expected in EXPECTED_STAGES.items():
        actual = len([item for item in transactions if item["stage"] == stage])
        if actual != expected or evidence["receiptCountsByStage"].get(stage) != expected:
            raise DemoError(f"stage {stage} receipt count {actual}, expected {expected}")
    if not evidence.get("readbacks") or not evidence.get("blocks") or not evidence.get("codeReadbacks"):
        raise DemoError("missing readbacks, blocks, or runtime code evidence")
    validate_chain_bindings(evidence)
    recompute_evidence_annotations(evidence)
    if len(evidence.get("positionReadsAfterApply", [])) != 5 or len(evidence.get("positionReadsAfterRemoval", [])) != 5:
        raise DemoError("five-position evidence is incomplete")
    if any(item["liquidity"] == 0 for item in evidence["positionReadsAfterApply"]):
        raise DemoError("zero liquidity after apply")
    if any(item["liquidity"] != 0 for item in evidence["positionReadsAfterRemoval"]):
        raise DemoError("nonzero liquidity after removal")
    if not all(evidence.get("pending", {}).get(key) for key in ["vault", "deposit", "exit"]):
        raise DemoError("pending vault/deposit/exit limitations were altered")
    artifact_dir = artifact_dir or DEFAULT_EVIDENCE.parent / "artifacts"
    validate_artifact_hashes(evidence, artifact_dir)
    library_addresses, runtimes_by_name = validate_library_and_runtime_artifacts(evidence, artifact_dir)
    validate_router_creation(evidence, artifact_dir, library_addresses, runtimes_by_name)
    if not evidence.get("hookMining", {}).get("factoryInputVerified") or evidence["hookMining"].get("addressFlags") != 0x40:
        raise DemoError("hook initcode or AFTER_SWAP flag evidence is incomplete")
    if len(evidence["events"].get("swap-one:SwapObserved(bytes32,uint64,int24,int24,address)", [])) != 1:
        raise DemoError("first swap event missing")
    if len(evidence["events"].get("swap-two:SwapObserved(bytes32,uint64,int24,int24,address)", [])) != 1:
        raise DemoError("second swap event missing")
    if check_sources:
        source_hashes = evidence.get("sourceHashes", {})
        if not source_hashes or "protocol/script/LocalDemo.s.sol" not in source_hashes or "tools/demo/local_demo.py" not in source_hashes:
            raise DemoError("source hash evidence is incomplete")
        for relative, expected in source_hashes.items():
            path = ROOT / relative
            if not path.is_file() or sha256_file(path) != expected:
                raise DemoError(f"source hash mismatch: {relative}")


def replay_transaction(rpc: Rpc, transaction: dict) -> str:
    fields = ["from", "to", "input", "gas", "value", "nonce", "chainId", "accessList"]
    request = {field: transaction[field] for field in fields if transaction.get(field) is not None}
    if transaction.get("maxFeePerGas") is not None:
        request["maxFeePerGas"] = transaction["maxFeePerGas"]
        request["maxPriorityFeePerGas"] = transaction["maxPriorityFeePerGas"]
    elif transaction.get("gasPrice") is not None:
        request["gasPrice"] = transaction["gasPrice"]
    return rpc.call("eth_sendTransaction", [request])


def replay(evidence_path: Path) -> dict:
    evidence = json.loads(evidence_path.read_text())
    output = evidence_path.parent
    validate_evidence(evidence, check_sources=True, artifact_dir=output / "artifacts")
    transactions = {item["transaction"]["hash"]: item for item in evidence["transactions"]}
    matched = 0
    with Anvil(output, "replay", evidence["genesis"]["timestamp"]) as anvil:
        rpc = anvil.rpc
        accounts = rpc.call("eth_accounts", [])
        expected_accounts = evidence["accounts"]
        if accounts[:3] != [expected_accounts["owner"], expected_accounts["alice"], expected_accounts["bob"]]:
            raise DemoError("replay unlocked account addresses mismatch")
        if int(rpc.call("eth_chainId", []), 16) != CHAIN_ID:
            raise DemoError("replay chain ID mismatch")
        expected_genesis = evidence["genesis"]
        actual_genesis = rpc.block(0)
        if int(actual_genesis["number"], 16) != expected_genesis["number"] or \
                actual_genesis["hash"].lower() != expected_genesis["hash"].lower() or \
                actual_genesis["parentHash"].lower() != expected_genesis["parentHash"].lower() or \
                int(actual_genesis["timestamp"], 16) != expected_genesis["timestamp"]:
            raise DemoError("replayed genesis hash/number/parent/timestamp mismatch")
        previous_hash = actual_genesis["hash"]
        for expected_block in evidence["blocks"]:
            rpc.call("evm_setNextBlockTimestamp", [expected_block["timestamp"]])
            hashes = expected_block["transactionHashes"]
            if not hashes:
                rpc.call("evm_mine", [])
            for expected_hash in hashes:
                if expected_hash not in transactions:
                    raise DemoError(f"block references missing transaction {expected_hash}")
                actual_hash = replay_transaction(rpc, transactions[expected_hash]["transaction"])
                if actual_hash != expected_hash:
                    raise DemoError(f"replayed transaction hash mismatch: {expected_hash} -> {actual_hash}")
                actual_receipt = rpc.wait_receipt(actual_hash)
                expected_receipt = transactions[expected_hash]["receipt"]
                if normalize_receipt(actual_receipt) != normalize_receipt(expected_receipt):
                    raise DemoError(f"replayed receipt mismatch for {expected_hash}")
                matched += 1
            actual_block = rpc.block(expected_block["number"])
            if int(actual_block["number"], 16) != expected_block["number"]:
                raise DemoError(f"replayed block number mismatch at {expected_block['number']}")
            if actual_block["hash"].lower() != expected_block["hash"].lower():
                raise DemoError(f"replayed block hash mismatch at {expected_block['number']}")
            if actual_block["parentHash"].lower() != expected_block["parentHash"].lower() or \
                    actual_block["parentHash"].lower() != previous_hash.lower():
                raise DemoError(f"replayed block parent hash mismatch at {expected_block['number']}")
            if int(actual_block["timestamp"], 16) != expected_block["timestamp"]:
                raise DemoError(f"replayed block timestamp mismatch at {expected_block['number']}")
            if actual_block["transactions"] != hashes:
                raise DemoError(f"replayed block transaction list mismatch at {expected_block['number']}")
            previous_hash = actual_block["hash"]
        if rpc.block_number() != evidence["finalBlockNumber"]:
            raise DemoError("replay final block number mismatch")
        for readback in evidence["readbacks"]:
            actual = rpc.eth_call(readback["to"], readback["data"], readback["blockNumber"])
            if actual != readback["result"]:
                raise DemoError(f"readback mismatch: {readback['stage']}:{readback['name']}")
        for code in evidence["codeReadbacks"]:
            actual = rpc.call("eth_getCode", [code["address"], hex(code["blockNumber"])])
            if actual != code["runtimeCode"]:
                raise DemoError(f"runtime code replay mismatch: {code['name']}")
    report = {
        "schemaVersion": "ensemblelp-local-anvil-replay/v1", "status": "success",
        "evidence": str(evidence_path), "chainId": CHAIN_ID, "replayedReceipts": matched,
        "verifiedReadbacks": len(evidence["readbacks"]), "verifiedRuntimeContracts": len(evidence["codeReadbacks"]),
        "verifiedBlocks": len(evidence["blocks"]), "verifiedGenesis": True, "externalRpcUsed": False,
    }
    write_json(output / "replay-report.json", report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="execute the real demo on a newly owned Anvil")
    run_parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    verify_parser = subparsers.add_parser("verify", help="validate evidence and current source hashes without a chain")
    verify_parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    replay_parser = subparsers.add_parser("replay", help="replay every receipt on a fresh owned Anvil")
    replay_parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    args = parser.parse_args()
    try:
        if args.command == "run":
            evidence = Runner(args.evidence.resolve()).run()
            print(json.dumps({
                "status": evidence["status"], "chainId": evidence["chainId"],
                "receipts": evidence["receiptCount"], "poolId": evidence["poolId"],
                "hook": evidence["contracts"]["EnsembleHook"], "evidence": str(args.evidence.resolve()),
            }, indent=2))
        elif args.command == "verify":
            evidence_path = args.evidence.resolve()
            evidence = json.loads(evidence_path.read_text())
            validate_evidence(evidence, check_sources=True, artifact_dir=evidence_path.parent / "artifacts")
            print(json.dumps({"status": "success", "receipts": evidence["receiptCount"],
                              "readbacks": len(evidence["readbacks"])}, indent=2))
        else:
            print(json.dumps(replay(args.evidence.resolve()), indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
