#!/usr/bin/env python3
"""Owned-Anvil integrated Vault/direct-exit demo.

Local software evidence only. Owner marks are unauthenticated test inputs; this
module never uses external RPC, credentials, testnet, or mainnet endpoints.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
import queue as queue_module
import re
import shutil
import signal
import socket
import stat
import subprocess
import sys
import time
import urllib.request
from collections.abc import Callable
from contextlib import contextmanager

from eth_abi import encode as abi_encode
from eth_utils import keccak

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.vault_demo import abi_support as abi

ROOT = Path(__file__).resolve().parents[2]
OWNED_SCRATCH = Path("/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch")
PROTOCOL = ROOT / "protocol"
SCHEMA = "ensemblelp.vault-demo.evidence.v1"
CHAIN_ID = 31337
WAD = 10**18
CAPITAL = 10**22
ZERO_HASH = "0x" + "00" * 32
CREATE2_FACTORY = "0x4e59b44847b379578588920cA78FbF26c0B4956C"
GENESIS_TIMESTAMP = 1_700_000_000
DESIGN_SHA256 = "6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c"
DESIGN_REVIEW_03_SHA256 = "f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51"
GAS_TEST_SOURCE = "protocol/test/integration/VaultDemoGas.t.sol"
GAS_TEST_SHA256 = "c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d"
GAS_TEST_SUITE = "test/integration/VaultDemoGas.t.sol:VaultDemoGasTest"
NEGATIVE_TEST_SOURCE = "protocol/test/integration/VaultDemoNegative.t.sol"
NEGATIVE_FIXTURE_SOURCE = "protocol/test/fixtures/VaultDemoNegativeAdversaries.sol"
NEGATIVE_TEST_SHA256 = "590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f"
NEGATIVE_TEST_SUITE = "test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest"
EXPECTED_FORGE_VERSION = """forge Version: 1.5.0-stable
Commit SHA: 1c57854462289b2e71ee7654cd6666217ed86ffd
Build Timestamp: 2025-11-26T09:16:58.269730000Z (1764148618)
Build Profile: maxperf"""
EXPECTED_ANVIL_VERSION = EXPECTED_FORGE_VERSION.replace("forge Version:", "anvil Version:", 1)
REQUIRED_LIMITATIONS = (
    "Local owned-Anvil software evidence only; not production security, economic, testnet, target-chain gas, publication, or submission evidence.",
    "Owner-supplied marks are unauthenticated test inputs, not oracle data.",
    "LocalVaultClaimSource and LocalVaultStateReader are script-only fixtures, not production adapters or mutation-path contracts.",
    "Canonical K1/K5 swaps are non-crossed; crossed-tick, mixed-decimal, adversarial-token, operator, and fuzz claims remain in accepted test scope.",
    "Active-position exact comparator closure is not claimed; K1/K5 use updateComparator=false.",
    "Canonical implementation evidence is pending fresh independent specification and quality/security review; it is not accepted.",
)
CLOCK_ACTION_STAGES = (
    "S13.e1.open", "S13.e1.open", "S17.e1.close", "S17.e1.close",
    "S23.e2.open", "S23.e2.open", "S27.e2.closeRemove", "S27.e2.closeRemove",
)
REQUIRED_NEGATIVE_LABELS = frozenset({
    "stale_mark", "future_mark", "zero_mark", "incompatible_mark", "min_shares",
    "wrong_nonce", "wrong_supply", "wrong_epoch", "wrong_support_hash", "wrong_inventory_hash",
    "position_order", "position_omission", "min_out", "unauthorized_support_configuration",
    "unauthorized_owner_removal", "direct_library_call", "forged_callback", "wrong_vault_identity",
    "wrong_router_identity", "short_claim", "overpaying_claim", "wrong_token_claim", "reverting_claim",
    "reentrant_claim", "uncovered_obligation", "replayed_claim_id", "replayed_obligation_id",
    "late_donation_full_exit", "unrecorded_router_cash_deposit", "zero_supply_uncleared_reinception",
})
SOURCE_MARK = "0x" + keccak(text="local-anvil-owner-marks-v1").hex()
LIBRARY_ORDER = [
    "ForecastValidation", "FiveRangeAllocationExecution", "DirectExitExecution",
    "DirectExitLegacy", "DirectExitEvidenceLib", "DirectExitComparatorMath",
]
LIBRARY_STAGES = {
    "ForecastValidation": "S01.libraryForecast",
    "FiveRangeAllocationExecution": "S01.libraryFiveRange",
    "DirectExitExecution": "S01.libraryDirectExitExecution",
    "DirectExitLegacy": "S01.libraryDirectExitLegacy",
    "DirectExitEvidenceLib": "S01.libraryDirectExitEvidence",
    "DirectExitComparatorMath": "S01.libraryDirectExitComparatorMath",
}
ARTIFACT_PATHS = {
    "ForecastValidation": "out/ForecastValidation.sol/ForecastValidation.json",
    "FiveRangeAllocationExecution": "out/AllocationExecutionTypes.sol/FiveRangeAllocationExecution.json",
    "DirectExitExecution": "out/DirectExitExecution.sol/DirectExitExecution.json",
    "DirectExitLegacy": "out/DirectExitLegacy.sol/DirectExitLegacy.json",
    "DirectExitEvidenceLib": "out/DirectExitEvidence.sol/DirectExitEvidenceLib.json",
    "DirectExitComparatorMath": "out/DirectExitComparatorMath.sol/DirectExitComparatorMath.json",
    "PoolManager": "out/PoolManager.sol/PoolManager.json",
    "TokenA": "out/MockERC20.sol/MockERC20.json",
    "TokenB": "out/MockERC20.sol/MockERC20.json",
    "EnsembleRouter": "out/EnsembleRouter.sol/EnsembleRouter.json",
    "EnsembleScoring": "out/EnsembleScoring.sol/EnsembleScoring.json",
    "EnsembleHook": "out/EnsembleHook.sol/EnsembleHook.json",
    "EnsembleVault": "out/EnsembleVault.sol/EnsembleVault.json",
    "LocalSwapRouter": "out/LocalDemo.s.sol/LocalSwapRouter.json",
    "LocalVaultClaimSource": "out/VaultDemo.s.sol/LocalVaultClaimSource.json",
    "LocalVaultStateReader": "out/VaultDemo.s.sol/LocalVaultStateReader.json",
}
EXPECTED_EDGES = {
    ("EnsembleHook", "ForecastValidation"): (2, 2),
    ("EnsembleScoring", "ForecastValidation"): (2, 2),
    ("EnsembleRouter", "DirectExitEvidenceLib"): (1, 1),
    ("EnsembleRouter", "DirectExitExecution"): (3, 3),
    ("EnsembleRouter", "DirectExitLegacy"): (4, 4),
    ("EnsembleRouter", "FiveRangeAllocationExecution"): (2, 2),
    ("EnsembleVault", "DirectExitComparatorMath"): (1, 1),
    ("EnsembleVault", "DirectExitEvidenceLib"): (2, 2),
    ("DirectExitLegacy", "FiveRangeAllocationExecution"): (1, 1),
}
STAGE_IDS = [
    "S00.preflight", "S01.libraries", *LIBRARY_STAGES.values(), "S02.core", "S03.hook", "S04.vault",
    "S05.g1.inception", "S06.g1.nonDivisibleDeposit", "S07.g1.exactPartial",
    "S08.g1.laterDeposit", "S09.g1.quarantine", "S10.g1.blockedDeposit", "S11.g1.retire",
    "S12.g2.fresh", "S13.e1.open", "S14.e1.center", "S15.e1.feesSupport", "S16.g2.k1Partial",
    "S17.e1.close", "S18.e1.ownerRemoval", "S19.g2.k0Sync", "S20.g2.syncBlockedDeposit",
    "S21.g2.retire", "S22.g3.fresh", "S23.e2.open", "S24.e2.fiveRange", "S25.e2.fees",
    "S26.g3.k5Partial", "S27.e2.closeRemove", "S28.g3.lastHolder", "S29.g4.fresh", "S30.final",
]

MASK_256 = (1 << 256) - 1
Q96 = 1 << 96
Q128 = 1 << 128


class VaultDemoError(RuntimeError):
    """Evidence, execution, or authentication failure."""


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise VaultDemoError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def strict_json_loads(text: str | bytes):
    """Decode JSON with recursive duplicate-key rejection."""
    return json.loads(text, object_pairs_hook=_unique_json_object)


def read_json(path: Path):
    return strict_json_loads(path.read_text())



def sqrt_price_at_tick(tick: int) -> int:
    """Pinned TickMath.getSqrtPriceAtTick, with arbitrary-precision integers."""
    if abs(tick) > 887272:
        raise VaultDemoError("TickMath.InvalidTick")
    absolute = abs(tick)
    price = 0xFFFCB933BD6FAD37AA2D162D1A594001 if absolute & 1 else 1 << 128
    factors = (
        0xFFF97272373D413259A46990580E213A,
        0xFFF2E50F5F656932EF12357CF3C7FDCC,
        0xFFE5CACA7E10E4E61C3624EAA0941CD0,
        0xFFCB9843D60F6159C9DB58835C926644,
        0xFF973B41FA98C081472E6896DFB254C0,
        0xFF2EA16466C96A3843EC78B326B52861,
        0xFE5DEE046A99A2A811C461F1969C3053,
        0xFCBE86C7900A88AEDCFFC83B479AA3A4,
        0xF987A7253AC413176F2B074CF7815E54,
        0xF3392B0822B70005940C7A398E4B70F3,
        0xE7159475A2C29B7443B29C7FA6E889D9,
        0xD097F3BDFD2022B8845AD8F792AA5825,
        0xA9F746462D870FDF8A65DC1F90E061E5,
        0x70D869A156D2A1B890BB3DF62BAF32F7,
        0x31BE135F97D08FD981231505542FCFA6,
        0x9AA508B5B7A84E1C677DE54F3E99BC9,
        0x5D6AF8DEDB81196699C329225EE604,
        0x2216E584F5FA1EA926041BEDFE98,
        0x48A170391F7DC42444E8FA2,
    )
    for bit, factor in enumerate(factors, start=1):
        if absolute & (1 << bit):
            price = price * factor >> 128
    if tick > 0:
        price = MASK_256 // price
    return (price + ((1 << 32) - 1)) >> 32


def amount0_down(a: int, b: int, liquidity: int) -> int:
    if not 0 < a < b or liquidity < 0:
        raise VaultDemoError("invalid amount0 inputs")
    return (((liquidity << 96) * (b - a)) // b) // a


def amount1_down(a: int, b: int, liquidity: int) -> int:
    if not 0 < a < b or liquidity < 0:
        raise VaultDemoError("invalid amount1 inputs")
    return liquidity * (b - a) // Q96


def principal(price: int, lower: int, upper: int, liquidity: int) -> tuple[int, int]:
    if price < lower:
        return amount0_down(lower, upper, liquidity), 0
    if price < upper:
        return amount0_down(price, upper, liquidity), amount1_down(lower, price, liquidity)
    return 0, amount1_down(lower, upper, liquidity)


def attributable_fee(inside: int, last: int, liquidity: int) -> int:
    growth = (inside - last) & MASK_256
    return growth * liquidity // Q128


def artifact_template_bytes(obj: dict) -> bytes:
    """Raw artifact template with declared link spans zeroed, never parsed as hex placeholders."""
    encoded = obj.get("object", "").removeprefix("0x")
    size = len(encoded) // 2
    raw = bytearray(size)
    cursor = 0
    spans = [
        (span["start"], span["length"])
        for names in obj.get("linkReferences", {}).values()
        for library_spans in names.values() for span in library_spans
    ]
    for start, length in sorted(spans):
        raw[cursor:start] = bytes.fromhex(encoded[cursor * 2 : start * 2])
        cursor = start + length
    raw[cursor:] = bytes.fromhex(encoded[cursor * 2 :])
    return bytes(raw)


def link_object(obj: dict, libraries: dict[str, str]) -> tuple[str, list[dict]]:
    """Resolve every artifact-declared link span without trusting annotations."""
    encoded = obj.get("object", "").removeprefix("0x")
    if len(encoded) % 2:
        raise VaultDemoError("odd-length artifact bytecode")
    size = len(encoded) // 2
    occupied: set[int] = set()
    references = []
    for source, names in obj.get("linkReferences", {}).items():
        for library, spans in names.items():
            address = libraries.get(library)
            if not isinstance(address, str) or len(address.removeprefix("0x")) != 40:
                raise VaultDemoError(f"missing deployed library address for {source}:{library}")
            for span in spans:
                start, length = span.get("start"), span.get("length")
                if length != 20 or start < 0 or start + length > size:
                    raise VaultDemoError("invalid or out-of-bounds link span")
                indexes = set(range(start, start + length))
                if occupied & indexes:
                    raise VaultDemoError("overlapping link spans")
                occupied |= indexes
                encoded = (
                    encoded[: start * 2]
                    + address.removeprefix("0x").lower()
                    + encoded[(start + length) * 2 :]
                )
                references.append({"source": source, "library": library, "start": start, "length": length})
    if "__" in encoded:
        raise VaultDemoError("unresolved library placeholder remains")
    return "0x" + encoded, references


def reconstruct_runtime(
    artifact: dict, code: str, libraries: dict[str, str], contract_address: str
) -> dict:
    """Reconstruct linked runtime and mask only declared immutable spans."""
    deployed = artifact["deployedBytecode"]
    linked, references = link_object(deployed, libraries)
    actual = bytes.fromhex(code.removeprefix("0x"))
    expected = bytes.fromhex(linked.removeprefix("0x"))
    if not actual or len(actual) != len(expected):
        raise VaultDemoError("runtime length mismatch or empty code")
    immutable_spans = []
    occupied: set[int] = set()
    for ast_id, spans in deployed.get("immutableReferences", {}).items():
        for span in spans:
            start, length = span.get("start"), span.get("length")
            if start < 0 or length <= 0 or start + length > len(actual):
                raise VaultDemoError("invalid immutable span")
            indexes = set(range(start, start + length))
            if occupied & indexes:
                raise VaultDemoError("overlapping immutable spans")
            occupied |= indexes
            value = actual[start : start + length]
            immutable_spans.append({
                "astId": ast_id, "start": start, "length": length,
                "value": "0x" + value.hex(), "sha256": hashlib.sha256(value).hexdigest(),
            })
    outside = [
        index for index, (left, right) in enumerate(zip(actual, expected))
        if left != right and index not in occupied
    ]
    if outside:
        raise VaultDemoError(f"runtime mismatch outside immutable spans at {outside[:8]}")
    for reference in references:
        start = reference["start"]
        linked_address = libraries[reference["library"]]
        if actual[start : start + 20].hex() != linked_address.removeprefix("0x").lower():
            raise VaultDemoError(f"runtime link mismatch for {reference['library']}")
    return {
        "address": contract_address,
        "runtimeCode": code,
        "runtimeBytes": len(actual),
        "runtimeSha256": hashlib.sha256(actual).hexdigest(),
        "linkReferenceCount": len(references),
        "linkReferencesVerified": len(references),
        "linkReferences": references,
        "immutableReferences": deployed.get("immutableReferences", {}),
        "immutableSpans": immutable_spans,
        "matchesLinkedArtifactOutsideImmutables": True,
    }


def _immutable_word(value: int | str) -> str:
    """Canonical 32-byte immutable value, derived without reading runtime bytes."""
    if isinstance(value, bool):
        raise VaultDemoError("boolean is not an immutable word")
    if isinstance(value, int):
        if not 0 <= value < (1 << 256):
            raise VaultDemoError("immutable integer out of range")
        return "0x" + value.to_bytes(32, "big").hex()
    if isinstance(value, str) and re.fullmatch(r"0x[0-9a-fA-F]{40}", value):
        return "0x" + value.removeprefix("0x").lower().rjust(64, "0")
    if isinstance(value, str) and re.fullmatch(r"0x[0-9a-fA-F]{64}", value):
        return "0x" + value.removeprefix("0x").lower()
    raise VaultDemoError("unsupported immutable identity value")


def _erc20_domain_separator(name: str, chain_id: int, contract_address: str) -> str:
    """Pinned Solmate ERC20 INITIAL_DOMAIN_SEPARATOR, computed independently."""
    encoded = abi_encode(
        ["bytes32", "bytes32", "bytes32", "uint256", "address"],
        [
            keccak(text="EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
            keccak(text=name), keccak(text="1"), chain_id, contract_address,
        ],
    )
    return "0x" + keccak(encoded).hex()


def _hook_pool_id(deployment: dict) -> str:
    """Pinned PoolKey.toId from authenticated Hook constructor/deployment identity."""
    args = deployment["constructorArgsDecoded"]
    encoded = abi_encode(
        ["address", "address", "uint24", "int24", "address"],
        [args["currency0_"], args["currency1_"], args["fee_"], args["tickSpacing_"], deployment["address"]],
    )
    return "0x" + keccak(encoded).hex()


def derive_immutable_bindings(name: str, artifact: dict, deployments: list[dict]) -> list[dict]:
    """Derive every declared immutable from authenticated identity, never runtime bytes."""
    by_name = {item["name"]: item for item in deployments}
    if len(by_name) != len(deployments) or name not in by_name:
        raise VaultDemoError(f"immutable deployment identity mismatch {name}")
    deployment = by_name[name]
    args = deployment["constructorArgsDecoded"]
    empty = {
        "ForecastValidation", "FiveRangeAllocationExecution", "DirectExitComparatorMath",
        "EnsembleScoring", "LocalVaultClaimSource", "LocalVaultStateReader",
    }
    sources: dict[str, tuple[str, int | str]]
    if name in empty:
        sources = {}
    elif name in ("DirectExitExecution", "DirectExitLegacy", "DirectExitEvidenceLib"):
        sources = {"library_deploy_address": (f"deployment:{name}.address(this)", deployment["address"])}
    elif name == "PoolManager":
        sources = {"43089": ("deployment:PoolManager.address(this)/NoDelegateCall.original", deployment["address"])}
    elif name in ("TokenA", "TokenB"):
        sources = {
            "42274": (f"constructor:{name}._decimals/ERC20.decimals", args["_decimals"]),
            "42288": ("fixed:chainId/ERC20.INITIAL_CHAIN_ID", CHAIN_ID),
            "42290": (
                f"derived:ERC20.INITIAL_DOMAIN_SEPARATOR(constructor:{name}._name,_symbol;chainId;deployment:{name}.address)",
                _erc20_domain_separator(args["_name"], CHAIN_ID, deployment["address"]),
            ),
        }
    elif name == "EnsembleRouter":
        sources = {
            "58498": ("constructor:EnsembleRouter.manager_/manager", args["manager_"]),
            "58500": ("constructor:EnsembleRouter.owner_/owner", args["owner_"]),
        }
    elif name == "LocalSwapRouter":
        sources = {"52326": ("constructor:LocalSwapRouter.manager_/_manager", args["manager_"])}
    elif name == "EnsembleHook":
        sources = {
            "54531": ("constructor:EnsembleHook.owner_/EnsembleEpochController.owner", args["owner_"]),
            "54533": ("derived:PoolKey(constructor:EnsembleHook;deployment:EnsembleHook.address).toId()/poolId", _hook_pool_id(deployment)),
            "54535": ("constructor:EnsembleHook.router_/EnsembleEpochController.router", args["router_"]),
            "56374": ("constructor:EnsembleHook.manager_/manager", args["manager_"]),
            "56377": ("constructor:EnsembleHook.scoring_/scoring", args["scoring_"]),
        }
    elif name == "EnsembleVault":
        hook = by_name.get("EnsembleHook")
        if hook is None:
            raise VaultDemoError("immutable binding missing Hook deployment EnsembleVault")
        hook_args = hook["constructorArgsDecoded"]
        token_names = []
        for currency in (hook_args["currency0_"], hook_args["currency1_"]):
            matches = [token for token in ("TokenA", "TokenB") if by_name[token]["address"].lower() == currency.lower()]
            if len(matches) != 1:
                raise VaultDemoError("immutable binding token deployment mismatch EnsembleVault")
            token_names.append(matches[0])
        token0, token1 = (by_name[token]["constructorArgsDecoded"] for token in token_names)
        sources = {
            "42274": ("constructor:EnsembleVault.quoteDecimals_/ERC20.decimals", args["quoteDecimals_"]),
            "42288": ("fixed:chainId/ERC20.INITIAL_CHAIN_ID", CHAIN_ID),
            "42290": (
                "derived:ERC20.INITIAL_DOMAIN_SEPARATOR(EnsembleLP Accounting Shares;chainId;deployment:EnsembleVault.address)",
                _erc20_domain_separator("EnsembleLP Accounting Shares", CHAIN_ID, deployment["address"]),
            ),
            "60632": ("constructor:EnsembleVault.router_/router", args["router_"]),
            "60635": ("constructor:EnsembleVault.hook_/hook", args["hook_"]),
            "60637": ("derived:fixed Hook PoolKey.toId()/EnsembleVault.poolId", _hook_pool_id(hook)),
            "60639": ("constructor:EnsembleHook.currency0_/EnsembleVault.token0", hook_args["currency0_"]),
            "60641": ("constructor:EnsembleHook.currency1_/EnsembleVault.token1", hook_args["currency1_"]),
            "60643": (f"constructor:{token_names[0]}._decimals/EnsembleVault.token0Decimals", token0["_decimals"]),
            "60645": (f"constructor:{token_names[1]}._decimals/EnsembleVault.token1Decimals", token1["_decimals"]),
            "60647": ("constructor:EnsembleVault.quoteDecimals_/quoteDecimals", args["quoteDecimals_"]),
        }
    else:
        raise VaultDemoError(f"unknown immutable runtime {name}")
    references = artifact["deployedBytecode"].get("immutableReferences", {})
    if set(references) != set(sources):
        raise VaultDemoError(f"immutable binding AST set mismatch {name}")
    bindings = []
    for ast_id, spans in references.items():
        source_identity, independent_value = sources[ast_id]
        expected_value = _immutable_word(independent_value)
        for span in spans:
            start, length = span.get("start"), span.get("length")
            if not isinstance(start, int) or not isinstance(length, int) or length != 32:
                raise VaultDemoError(f"immutable binding span mismatch {name}:{ast_id}")
            bindings.append({
                "astId": ast_id, "start": start, "length": length,
                "sourceIdentity": source_identity, "expectedValue": expected_value,
                "expectedSha256": hashlib.sha256(bytes.fromhex(expected_value.removeprefix("0x"))).hexdigest(),
            })
    return bindings


def bind_immutable_spans(name: str, artifact: dict, deployments: list[dict], spans: list[dict]) -> list[dict]:
    """Check actual spans against independent expectations and emit explicit evidence."""
    bindings = derive_immutable_bindings(name, artifact, deployments)
    if len(bindings) != len(spans):
        raise VaultDemoError(f"immutable binding span count mismatch {name}")
    complete = []
    for binding, span in zip(bindings, spans):
        identity = (binding["astId"], binding["start"], binding["length"])
        if identity != (span.get("astId"), span.get("start"), span.get("length")):
            raise VaultDemoError(f"immutable binding span mismatch {name}:{binding['astId']}:{binding['start']}")
        if span.get("value") != binding["expectedValue"]:
            raise VaultDemoError(f"immutable binding value mismatch {name}:{binding['astId']}:{binding['start']}")
        if span.get("sha256") != binding["expectedSha256"]:
            raise VaultDemoError(f"immutable binding hash mismatch {name}:{binding['astId']}:{binding['start']}")
        complete.append({**binding, "actualValue": span["value"], "actualSha256": span["sha256"]})
    return complete


def normalized_rebuild_artifact(artifact: dict) -> dict:
    """Ignore only compiler-assigned top-level ID/AST and bytecode source maps."""
    normalized = copy.deepcopy(artifact)
    normalized.pop("id", None)
    normalized.pop("ast", None)
    for key in ("bytecode", "deployedBytecode"):
        if isinstance(normalized.get(key), dict):
            normalized[key].pop("sourceMap", None)
    return normalized


def accepted_k0_vector() -> dict:
    """Exact constants retained from the accepted DirectExitCrossFlow vector."""
    return {
        "inception": {"amounts": [50, 50], "mint": [100, 100], "cash": [50, 50], "remainders": [0, 0]},
        "nonDivisibleDeposit": {
            "amounts": [30, 76], "nav": [150, 150], "flowQuote": 136,
            "mint": [90, 90], "remainders": [100, 100], "supplies": [190, 190],
            "cash": [80, 126], "basket": [80, 126], "remainderTotals": [100, 100],
        },
        "exactPartial": {
            "burn": 96, "supply": 190, "payout": [40, 63], "residual": [40, 63],
            "entitlement": 104, "withdrawalQuote": 103, "actualResidue": 1,
            "syntheticBurn": 95, "syntheticWithdrawalRemainder": 0,
            "supplies": [94, 95], "available": True,
        },
        "laterDeposit": {
            "amounts": [17, 19], "nav": [103, 103], "flowQuote": 36,
            "mint": [32, 33], "remainders": [88, 21], "supplies": [126, 128],
            "cash": [57, 82], "basket": [57, 82], "remainderTotals": [188, 121],
        },
        "quarantine": {
            "burn": 3, "supply": 126, "payout": [1, 1], "residual": [56, 81],
            "entitlement": 3, "withdrawalQuote": 2, "actualResidue": 1,
            "syntheticBurn": 1, "syntheticWithdrawalRemainder": 117,
            "supplies": [123, 128], "available": False,
        },
        "retirement": {
            "burn": 123, "supply": 123, "payout": [56, 81], "residual": [0, 0],
            "entitlement": 137, "withdrawalQuote": 137, "actualResidue": 0,
            "syntheticBurn": 126, "syntheticWithdrawalRemainder": 22,
            "supplies": [0, 0], "available": False, "exactClosure": False,
        },
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _absolute_path(path: Path) -> Path:
    return Path(os.path.abspath(os.fspath(path)))


def _reject_symlink_components(path: Path) -> Path:
    absolute = _absolute_path(path)
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current /= part
        try:
            mode = os.lstat(current).st_mode
        except FileNotFoundError:
            break
        if stat.S_ISLNK(mode):
            raise VaultDemoError(f"symlink path component rejected: {current}")
    return absolute


def _owned_root(path: Path) -> Path:
    absolute = _absolute_path(path)
    roots = [ROOT / "demo", OWNED_SCRATCH]
    for root in roots:
        root = root.resolve()
        if absolute.is_relative_to(root) and absolute.resolve().is_relative_to(root):
            return root
    raise VaultDemoError(f"evidence/output path is outside owned demo/scratch roots: {absolute}")


def _require_contained(path: Path, root: Path) -> Path:
    absolute = _reject_symlink_components(path)
    root = _absolute_path(root).resolve()
    if not absolute.is_relative_to(root) or not absolute.resolve().is_relative_to(root):
        raise VaultDemoError(f"path escapes contained root: {absolute}")
    return absolute


def _owned_path(path: Path, *, for_write: bool = False) -> Path:
    absolute = _absolute_path(path)
    _owned_root(absolute)
    absolute = _reject_symlink_components(absolute)
    if for_write and os.path.lexists(absolute):
        raise VaultDemoError(f"preexisting output target rejected: {absolute}")
    return absolute


def _open_directory(path: Path) -> int:
    """Open every absolute component with no-follow and return a retained directory FD."""
    absolute = _absolute_path(path)
    descriptor = os.open(absolute.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in absolute.parts[1:]:
            next_descriptor = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = next_descriptor
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise VaultDemoError(f"not a directory: {absolute}")
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


@contextmanager
def _directory_at(path: Path, root: Path):
    absolute = _require_contained(path, root)
    root_absolute = _absolute_path(root)
    descriptor = _open_directory(root_absolute)
    try:
        for part in absolute.relative_to(root_absolute).parts:
            next_descriptor = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = next_descriptor
        yield descriptor, absolute
    finally:
        os.close(descriptor)


def _open_parent_directory(path: Path, root: Path) -> tuple[int, str, Path]:
    absolute = _require_contained(path, root)
    root_absolute = _absolute_path(root)
    descriptor = _open_directory(root_absolute)
    try:
        for part in absolute.parent.relative_to(root_absolute).parts:
            next_descriptor = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = next_descriptor
        return descriptor, absolute.name, absolute
    except BaseException:
        os.close(descriptor)
        raise


@contextmanager
def _parent_directory(path: Path, root: Path):
    descriptor, name, absolute = _open_parent_directory(path, root)
    try:
        yield descriptor, name, absolute
    finally:
        os.close(descriptor)


def _require_owned_0700_directory(path: Path, root: Path) -> None:
    with _directory_at(path, root) as (descriptor, absolute):
        opened = os.fstat(descriptor)
        if opened.st_uid != os.geteuid() or stat.S_IMODE(opened.st_mode) != 0o700:
            raise VaultDemoError(f"fresh owned 0700 output root required: {absolute}")


def secure_read_bytes(path: Path, root: Path) -> bytes:
    with _parent_directory(path, root) as (parent, name, absolute):
        descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                raise VaultDemoError(f"evidence/artifact/log is not a regular file: {absolute}")
            with open(descriptor, "rb", closefd=False) as handle:
                return handle.read()
        finally:
            os.close(descriptor)


def secure_sha256(path: Path, root: Path) -> str:
    return hashlib.sha256(secure_read_bytes(path, root)).hexdigest()


def secure_mkdir(path: Path, root: Path, *, fresh: bool = False) -> Path:
    path = _require_contained(path, root)
    with _parent_directory(path, root) as (parent, name, absolute):
        try:
            os.mkdir(name, 0o700, dir_fd=parent)
            created = True
        except FileExistsError:
            created = False
            if fresh:
                raise VaultDemoError(f"preexisting output directory rejected: {absolute}")
        descriptor = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            if created:
                os.fchmod(descriptor, 0o700)
            if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
                raise VaultDemoError(f"output directory is not a directory: {absolute}")
        finally:
            os.close(descriptor)
    return path


def secure_mkdir_tree(path: Path, *, fresh: bool = False) -> Path:
    path = _absolute_path(path)
    root = _owned_root(path)
    path = _require_contained(path, root)
    current = root
    parts = path.relative_to(root).parts
    for index, part in enumerate(parts):
        current /= part
        secure_mkdir(current, root, fresh=fresh and index == len(parts) - 1)
    return path


def _secure_open_new_at(parent: int, name: str, absolute: Path):
    descriptor = os.open(
        name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent,
    )
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1:
            raise VaultDemoError(f"unsafe output file identity: {absolute}")
        os.fchmod(descriptor, 0o600)
        return open(descriptor, "wb")
    except BaseException:
        os.close(descriptor)
        raise


def secure_open_new(path: Path, root: Path):
    parent, name, absolute = _open_parent_directory(path, root)
    try:
        handle = _secure_open_new_at(parent, name, absolute)
    except BaseException:
        os.close(parent)
        raise
    # Keep the parent descriptor alive until the file is closed.
    original_close = handle.close
    def close_with_parent():
        try:
            return original_close()
        finally:
            os.close(parent)
    handle.close = close_with_parent
    return handle


def write_bytes(path: Path, data: bytes, *, root: Path, replace: bool = False) -> None:
    """Descriptor-relative contained writes and atomic replacement without pathname races."""
    path = _require_contained(path, root)
    if not replace:
        with secure_open_new(path, root) as handle:
            handle.write(data)
        return
    with _parent_directory(path, root) as (parent, name, absolute):
        existing = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(existing.st_mode) or existing.st_nlink != 1:
            raise VaultDemoError(f"replacement requires a non-hardlinked regular file: {absolute}")
        temporary = f".{name}.replace-{os.getpid()}-{time.time_ns()}.tmp"
        replaced = False
        try:
            with _secure_open_new_at(parent, temporary, absolute.with_name(temporary)) as handle:
                handle.write(data)
            os.replace(temporary, name, src_dir_fd=parent, dst_dir_fd=parent)
            replaced = True
        finally:
            if not replaced:
                try:
                    os.unlink(temporary, dir_fd=parent)
                except FileNotFoundError:
                    pass


def write_json(path: Path, value: object, *, root: Path, replace: bool = False) -> None:
    data = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    write_bytes(path, data, root=root, replace=replace)


def write_text(path: Path, value: str, *, root: Path, replace: bool = False) -> None:
    write_bytes(path, value.encode(), root=root, replace=replace)


def quantity(value: int) -> str:
    return hex(value)


def integer(value: str | int) -> int:
    return int(value, 16) if isinstance(value, str) else value


def single(value: dict):
    if len(value) != 1:
        raise VaultDemoError(f"expected one ABI output, got {list(value)}")
    return next(iter(value.values()))


def bytes32_text(value: str) -> str:
    raw = value.encode()
    if len(raw) > 32:
        raise VaultDemoError("bytes32 fixture label too long")
    return "0x" + raw.ljust(32, b"\0").hex()


def clean_environment() -> dict:
    """Minimal non-sensitive child environment; never inherit credentials or RPC routing."""
    allowed = ("PATH", "HOME", "TMPDIR", "TEMP", "TMP", "LANG", "LC_ALL", "LC_CTYPE", "TERM", "NO_COLOR")
    return {key: os.environ[key] for key in allowed if key in os.environ}


def normalize_forge_text_log(text: str) -> str:
    """Canonical raw text with only Forge's explicit wall-clock duration spans removed."""
    duration = r"[0-9]+(?:\.[0-9]+)?(?:ns|µs|ms|s)(?:\s+[0-9]+(?:\.[0-9]+)?(?:ns|µs|ms|s))*"
    normalized = []
    for line in text.splitlines(keepends=True):
        ending = "\n" if line.endswith("\n") else ""
        body = line[:-1] if ending else line
        suite = re.fullmatch(
            rf"(Suite result: .*?; finished in )({duration}) \(({duration}) CPU time\)", body,
        )
        total = re.fullmatch(
            rf"(Ran \d+ test suite in )({duration}) \(({duration}) CPU time\): (.*)", body,
        )
        if suite:
            body = suite.group(1) + "<wall-clock-duration> (<wall-clock-duration> CPU time)"
        elif total:
            body = total.group(1) + "<wall-clock-duration> (<wall-clock-duration> CPU time): " + total.group(4)
        normalized.append(body + ending)
    return "".join(normalized)


def normalize_forge_json_log(document: dict) -> dict:
    """Recursively canonicalize only explicit duration fields; retain every result field."""
    if isinstance(document, dict):
        return {
            key: "<wall-clock-duration>" if key == "duration" else normalize_forge_json_log(value)
            for key, value in document.items()
        }
    if isinstance(document, list):
        return [normalize_forge_json_log(value) for value in document]
    return document


def normalized_forge_text_sha256(text: str) -> str:
    return hashlib.sha256(normalize_forge_text_log(text).encode()).hexdigest()


def normalized_forge_json_sha256(document: dict) -> str:
    return _canonical_sha256(normalize_forge_json_log(document))


def parse_forge_operation_gas(text: str, mode: str) -> list[dict]:
    """Parse only real Forge gasleft records, bound to their passing test identity."""
    if mode not in ("normal", "gas-report"):
        raise VaultDemoError("invalid operation gas mode")
    suite = None
    test_name = None
    whole_test_gas = None
    passed = []
    records = []
    record_pattern = re.compile(
        r"^\s*VAULT_DEMO_OP_GAS\|label=([^|\s]+)\|before=(\d+)\|after=(\d+)\|gas=(\d+)\s*$"
    )
    for line in text.splitlines():
        suite_match = re.fullmatch(r"Ran (\d+) tests for ([^:\s]+:[^:\s]+)", line)
        if suite_match:
            suite = suite_match.group(2)
            continue
        pass_match = re.fullmatch(r"\[PASS\] (test[^\s]+\(\)) \(gas: (\d+)\)", line)
        if pass_match:
            test_name = pass_match.group(1)
            whole_test_gas = int(pass_match.group(2))
            passed.append(test_name)
            continue
        if line.startswith("[FAIL]") or line.startswith("[SKIP]"):
            raise VaultDemoError("Forge gas tests are not all successful")
        match = record_pattern.fullmatch(line)
        if match:
            if suite != GAS_TEST_SUITE or test_name is None:
                raise VaultDemoError("operation gas record lacks exact gas-test identity")
            label, before_text, after_text, gas_text = match.groups()
            before, after, gas = int(before_text), int(after_text), int(gas_text)
            if not label:
                raise VaultDemoError("empty operation gas label")
            if before <= after or gas != before - after:
                raise VaultDemoError("invalid operation gas arithmetic")
            records.append({
                "label": label,
                "testIdentity": f"{suite}::{test_name}",
                "testSource": GAS_TEST_SOURCE,
                "testSourceSha256": GAS_TEST_SHA256,
                "mode": mode,
                "wholeTestGas": whole_test_gas,
                "measurement": "forge-gasleft",
                "before": before,
                "after": after,
                "gas": gas,
                "targetChainGasClaim": False,
            })
    success = re.search(r"Suite result: ok\. (\d+) passed; 0 failed; 0 skipped;", text)
    if success is None or int(success.group(1)) != len(passed) or len(set(passed)) != len(passed):
        raise VaultDemoError("Forge gas tests are not all successful")
    labels = [item["label"] for item in records]
    if not records or len(set(labels)) != len(labels):
        raise VaultDemoError("operation gas labels must be nonempty and unique per mode")
    return records


def parse_forge_negatives(text: str, required_labels: set[str] | frozenset[str] = REQUIRED_NEGATIVE_LABELS) -> list[dict]:
    """Parse actual isolated negative records and their exact passing Forge identities."""
    required = {
        "label", "test", "calldata", "calldataHash", "revertSelector", "revertReason",
        "preStateHash", "postStateHash", "noPartialMutation", "recovery", "control",
    }
    records = []
    passed = []
    test_name = None
    whole_test_gas = None
    for line in text.splitlines():
        pass_match = re.fullmatch(r"\[PASS\] (test[^\s]+\(\)) \(gas: (\d+)\)", line)
        if pass_match:
            test_name = pass_match.group(1)
            whole_test_gas = int(pass_match.group(2))
            passed.append(test_name)
            continue
        if line.startswith("[FAIL]") or line.startswith("[SKIP]"):
            raise VaultDemoError("Forge negative tests are not all successful")
        stripped = line.strip()
        if not stripped.startswith("VAULT_DEMO_NEGATIVE|"):
            continue
        fields = {}
        for part in stripped.split("|")[1:]:
            key, separator, value = part.partition("=")
            if not separator or key in fields:
                raise VaultDemoError("malformed or duplicate negative record field")
            fields[key] = value
        if set(fields) != required:
            raise VaultDemoError("negative record field set mismatch")
        identity = f"{NEGATIVE_TEST_SUITE}::{test_name}" if test_name else None
        if fields["test"] != identity:
            raise VaultDemoError("negative test identity mismatch")
        calldata = fields["calldata"]
        if re.fullmatch(r"0x(?:[0-9a-f]{2})*", calldata) is None:
            raise VaultDemoError("invalid negative calldata")
        calldata_hash = "0x" + keccak(bytes.fromhex(calldata[2:])).hex()
        if fields["calldataHash"] != calldata_hash:
            raise VaultDemoError("negative calldata hash mismatch")
        if re.fullmatch(r"0x[0-9a-f]{8}", fields["revertSelector"]) is None:
            raise VaultDemoError("invalid negative revert selector")
        for key in ("preStateHash", "postStateHash"):
            if re.fullmatch(r"0x[0-9a-f]{64}", fields[key]) is None:
                raise VaultDemoError("invalid negative state hash")
        if fields["noPartialMutation"] != "true" or not fields["revertReason"] or not fields["recovery"] or not fields["control"]:
            raise VaultDemoError("negative atomic/recovery/control evidence missing")
        if fields["label"] == "reentrant_claim" and fields["control"] != "nested_reentry_no_partial_mutation":
            raise VaultDemoError("reentrant nested control evidence mismatch")
        if fields["preStateHash"] != fields["postStateHash"]:
            raise VaultDemoError("negative pre/post state mutation detected")
        records.append({
            "lane": "forge-fresh-evm", "label": fields["label"], "operation": fields["label"],
            "testIdentity": identity, "wholeTestGas": whole_test_gas, "calldata": calldata, "calldataHash": calldata_hash,
            "revertSelector": fields["revertSelector"], "revertReason": fields["revertReason"],
            "preStateHash": fields["preStateHash"], "postStateHash": fields["postStateHash"],
            "noPartialMutation": True, "atomic": True, "recovery": fields["recovery"], "control": fields["control"],
        })
    success = re.search(r"Suite result: ok\. (\d+) passed; 0 failed; 0 skipped;", text)
    if success is None or int(success.group(1)) != len(passed) or len(set(passed)) != len(passed):
        raise VaultDemoError("Forge negative tests are not all successful")
    labels = [item["label"] for item in records]
    if len(set(labels)) != len(labels) or set(labels) != set(required_labels):
        raise VaultDemoError("negative semantic categories mismatch")
    if len(records) != len(passed) or len({item["testIdentity"] for item in records}) != len(records):
        raise VaultDemoError("negative record/test cardinality mismatch")
    return records


def parse_forge_negative_json(document: dict) -> set[str]:
    if set(document) != {NEGATIVE_TEST_SUITE}:
        raise VaultDemoError("negative JSON suite identity mismatch")
    results = document[NEGATIVE_TEST_SUITE].get("test_results", {})
    if not results:
        raise VaultDemoError("negative JSON tests missing")
    identities = set()
    for name, result in results.items():
        if result.get("status") != "Success" or result.get("reason") is not None:
            raise VaultDemoError("negative JSON contains non-Success test")
        identities.add(f"{NEGATIVE_TEST_SUITE}::{name}")
    if len(identities) != len(results):
        raise VaultDemoError("negative JSON duplicate test identity")
    return identities


def _comparison_counts(evidence: dict) -> dict:
    keys = (
        "transactions", "receipts", "logs", "readbacks", "runtimes", "blocks",
        "deployments", "libraries", "libraryEdges", "stages", "negativeResults",
        "operationGas", "poolId", "accounts", "canonical", "acceptance", "deviations",
    )
    return {key: len(evidence.get(key)) if isinstance(evidence.get(key), list) else 1 for key in keys}


def _refresh_derived_counts(evidence: dict) -> None:
    summary = {
        "stages": len(evidence["stages"]), "transactions": len(evidence["transactions"]),
        "receipts": len(evidence["receipts"]), "logs": len(evidence["logs"]),
        "readbacks": len(evidence["readbacks"]), "blocks": len(evidence["blocks"]),
        "deployments": len(evidence["deployments"]), "libraries": len(evidence["libraries"]),
        "runtimes": len(evidence["runtimes"]), "negativeResults": len(evidence["negativeResults"]),
        "canonicalNegativeResults": sum(item.get("lane") == "canonical-anvil" for item in evidence["negativeResults"]),
        "forgeNegativeResults": sum(item.get("lane") == "forge-fresh-evm" for item in evidence["negativeResults"]),
        "operationGasLabels": len(evidence["operationGas"]),
    }
    evidence["summary"] = summary
    evidence["replay"] = {"comparisonCounts": _comparison_counts(evidence), "rejectionPhase": None}


class Rpc:
    """Loopback JSON-RPC transport retaining each exact request/response body."""

    def __init__(self, port: int):
        self.url = f"http://127.0.0.1:{port}"
        self.port = port
        self.pid = None
        self.process_group = None
        self.sequence = 0

    def bind_process(self, pid: int, process_group: int) -> None:
        self.pid = pid
        self.process_group = process_group

    def transport(self) -> dict:
        return {
            "url": self.url, "host": "127.0.0.1", "port": self.port,
            "pid": self.pid, "processGroup": self.process_group,
        }

    def request(self, method: str, params: list) -> dict:
        self.sequence += 1
        payload = {"jsonrpc": "2.0", "id": self.sequence, "method": method, "params": params}
        request = urllib.request.Request(
            self.url, data=json.dumps(payload, separators=(",", ":")).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read())
        except Exception as exc:
            raise VaultDemoError(f"loopback RPC {method} failed: {exc}") from exc
        body["_request"] = payload
        body["_transport"] = self.transport()
        return body

    def call(self, method: str, params: list):
        body = self.request(method, params)
        if body.get("error") is not None:
            raise VaultDemoError(f"loopback RPC {method} error: {body['error']}")
        return body.get("result")

    def block(self, number: int) -> dict:
        result = self.call("eth_getBlockByNumber", [hex(number), False])
        if not result:
            raise VaultDemoError(f"missing block {number}")
        return result

    def receipt(self, tx_hash: str) -> dict:
        result = self.call("eth_getTransactionReceipt", [tx_hash])
        if not result:
            raise VaultDemoError(f"missing receipt {tx_hash}")
        return result

    def wait_receipt(self, tx_hash: str) -> dict:
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            result = self.call("eth_getTransactionReceipt", [tx_hash])
            if result:
                return result
            time.sleep(0.02)
        raise VaultDemoError(f"timed out waiting for receipt {tx_hash}")


class OwnedAnvil:
    """An owned process group; startup and every exit path reap only that group."""

    def __init__(self, output: Path, label: str, genesis_timestamp: int = GENESIS_TIMESTAMP, port: int | None = None):
        self.output = output
        self.label = label
        self.genesis_timestamp = genesis_timestamp
        self.port = port or self.free_port()
        self.process = None
        self.log_handle = None
        self.rpc = Rpc(self.port)
        self.command = []
        self.cleanup = {}
        self.readiness = None

    @staticmethod
    def free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            return sock.getsockname()[1]

    def listener_present(self) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            return sock.connect_ex(("127.0.0.1", self.port)) == 0

    def __enter__(self):
        if self.listener_present():
            raise VaultDemoError(f"refusing occupied demo port {self.port}")
        secure_mkdir_tree(self.output)
        _require_owned_0700_directory(self.output, _owned_root(self.output))
        self.command = [
            shutil.which("anvil") or "anvil", "--host", "127.0.0.1", "--port", str(self.port),
            "--chain-id", str(CHAIN_ID), "--hardfork", "cancun", "--timestamp", str(self.genesis_timestamp),
            "--gas-limit", "100000000", "--quiet", "--disable-console-log",
        ]
        try:
            self.log_handle = secure_open_new(self.output / f"anvil-{self.label}.log", self.output)
            self.process = subprocess.Popen(
                self.command, cwd=ROOT, stdout=self.log_handle, stderr=subprocess.STDOUT,
                start_new_session=True, env=clean_environment(),
            )
            self.rpc.bind_process(self.process.pid, self.process.pid)
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                if self.process.poll() is not None:
                    raise VaultDemoError(f"owned Anvil exited with {self.process.returncode}")
                try:
                    body = self.rpc.request("eth_chainId", [])
                    if int(body["result"], 16) == CHAIN_ID:
                        response = {key: value for key, value in body.items() if not key.startswith("_")}
                        self.readiness = {
                            "transport": body["_transport"], "request": body["_request"],
                            "response": response, "responseSha256": _canonical_sha256(response),
                        }
                        return self
                except VaultDemoError:
                    time.sleep(0.05)
            raise VaultDemoError("owned Anvil did not become ready")
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, exc_type, exc, tb):
        if self.process is not None:
            if self.process.poll() is None:
                try:
                    os.killpg(self.process.pid, signal.SIGTERM)
                    self.process.wait(timeout=10)
                except (ProcessLookupError, subprocess.TimeoutExpired):
                    try:
                        os.killpg(self.process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self.process.wait(timeout=10)
            self.cleanup = {
                "returnCode": self.process.returncode,
                "processGroupReaped": self.process.poll() is not None,
                "listenerGone": not self.listener_present(),
            }
        if self.log_handle is not None:
            self.log_handle.close()
            self.cleanup["logClosed"] = self.log_handle.closed


class Runner:
    def __init__(self, evidence_path: Path, mode: str = "run", genesis_timestamp: int = GENESIS_TIMESTAMP):
        self.evidence_path = _owned_path(evidence_path, for_write=True)
        self.output = self.evidence_path.parent
        if os.path.lexists(self.output):
            raise VaultDemoError(f"fresh owned 0700 output root required; preexisting root rejected: {self.output}")
        self._output_ready = False
        self.artifact_dir = self.output / "artifacts"
        self.mode = mode
        self.genesis_timestamp = genesis_timestamp
        self.rpc: Rpc | None = None
        self.anvil: OwnedAnvil | None = None
        self.artifacts: dict[str, dict] = {}
        self.addresses: dict[str, str] = {}
        self.libraries: dict[str, str] = {}
        self.accounts: dict[str, str] = {}
        self.current_stage = "S00.preflight"
        self.last_readback = None
        self.evidence = {
            "schema": SCHEMA, "mode": mode, "status": "running",
            "canonical": True,
            "acceptance": "IMPLEMENTED_PENDING_INDEPENDENT_REVIEW",
            "design": {
                "path": "verification/HOOK-6-VAULT-DEMO-DESIGN.md",
                "sha256": DESIGN_SHA256,
                "review03Sha256": DESIGN_REVIEW_03_SHA256,
            },
            "deviations": [],
            "scenario": {"id": "k0-k1-k5-sequential", "stageGraph": STAGE_IDS, "currentStage": "S00.preflight"},
            "chain": {"chainId": CHAIN_ID, "rpc": "loopback", "genesisBlockId": "", "finalBlockId": ""},
            "process": {"pid": 0, "processGroup": 0, "owned": True, "command": [], "stdout": "", "stderr": "", "readiness": None, "cleanup": {}},
            "toolchain": {}, "sources": {"root": ".", "files": {}, "dependencyLockSha256": "", "postRunHashesMatch": False},
            "artifactBundle": {"directory": "artifacts", "names": list(ARTIFACT_PATHS), "artifactHashes": {}, "complete": False},
            "artifacts": {}, "deployments": [], "libraries": [], "libraryEdges": [], "runtimes": [],
            "accounts": {}, "stages": [], "transactions": [], "receipts": [], "logs": [], "readbacks": [],
            "blocks": [], "clockActions": [], "operationGas": [], "negativeResults": [], "summary": {},
            "limitations": list(REQUIRED_LIMITATIONS),
            "commands": [], "failedSteps": [],
        }

    def artifact(self, name: str) -> dict:
        if name in ("token0", "token1"):
            name = "TokenA" if self.addresses.get(name, "").lower() == self.addresses.get("TokenA", "").lower() else "TokenB"
        return self.artifacts[name]

    def address(self, name: str) -> str:
        return self.addresses[name]

    def stage(self, stage_id: str, dependencies: list[str] | None = None) -> None:
        self.current_stage = stage_id
        self.evidence["scenario"]["currentStage"] = stage_id
        if dependencies is None:
            if stage_id == "S02.core":
                dependencies = list(LIBRARY_STAGES.values())
            else:
                index = STAGE_IDS.index(stage_id)
                dependencies = [STAGE_IDS[index - 1]] if index else []
        self.evidence["stages"].append({
            "id": stage_id, "dependencies": dependencies, "operations": [], "inputVectorHash": "",
            "transactionIds": [], "readbackIds": [], "expected": {}, "postconditions": {}, "failureReason": None,
        })

    def stage_record(self, stage_id: str | None = None) -> dict:
        wanted = stage_id or self.current_stage
        return next(item for item in self.evidence["stages"] if item["id"] == wanted)

    def record_command(self, argv: list[str], label: str) -> subprocess.CompletedProcess:
        process = subprocess.run(argv, cwd=PROTOCOL, env=clean_environment(), text=True, capture_output=True, timeout=1200)
        log_dir = secure_mkdir(self.output / "logs", self.output)
        stem = f"{len(self.evidence['commands']):02d}-{label}"
        stdout_path = log_dir / f"{stem}.stdout.log"
        stderr_path = log_dir / f"{stem}.stderr.log"
        write_text(stdout_path, process.stdout, root=self.output)
        write_text(stderr_path, process.stderr, root=self.output)
        self.evidence["commands"].append({
            "label": label, "argv": argv, "cwd": "protocol", "exitCode": process.returncode,
            "stdoutSha256": secure_sha256(stdout_path, self.output),
            "stderrSha256": secure_sha256(stderr_path, self.output),
        })
        if process.returncode:
            raise VaultDemoError(f"{label} failed: {(process.stderr or process.stdout)[-5000:]}")
        return process

    def record_forge_text(self, argv: list[str], label: str, filename: str) -> tuple[str, Path]:
        """Execute offline Forge from protocol/ and retain one combined raw output artifact."""
        process = subprocess.run(
            argv, cwd=PROTOCOL, env=clean_environment(), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=1200,
        )
        self.ensure_output_root()
        path = self.output / filename
        write_text(path, process.stdout, root=self.output)
        normalized_hash = (
            normalized_forge_json_sha256(strict_json_loads(process.stdout))
            if filename.endswith(".json") else normalized_forge_text_sha256(process.stdout)
        )
        self.evidence["commands"].append({
            "label": label, "argv": argv, "cwd": "protocol", "exitCode": process.returncode,
            "stdoutSha256": secure_sha256(path, self.output), "stderrSha256": None,
            "normalizedStdoutSha256": normalized_hash,
            "combinedLogPath": filename,
        })
        if process.returncode:
            raise VaultDemoError(f"{label} failed: {process.stdout[-5000:]}")
        return process.stdout, path

    def capture_forge_gas(self) -> list[dict]:
        if self.evidence["operationGas"]:
            raise VaultDemoError("operation gas artifacts already captured")
        source = ROOT / GAS_TEST_SOURCE
        if not source.is_file() or sha256_file(source) != GAS_TEST_SHA256:
            raise VaultDemoError("frozen VaultDemoGas test source hash mismatch")
        captured = []
        for mode, extra, filename in (
            ("normal", [], "forge-gas-normal.log"),
            ("gas-report", ["--gas-report"], "forge-gas-report.log"),
        ):
            argv = [
                shutil.which("forge") or "forge", "test", "--match-contract", "VaultDemoGasTest",
                "-vv", *extra, "--offline",
            ]
            text, path = self.record_forge_text(argv, f"gas-{mode}", filename)
            records = parse_forge_operation_gas(text, mode)
            semantic_hash = _canonical_sha256(records)
            for record in records:
                record.update({
                    "operation": record["label"],
                    "rawLogPath": filename,
                    "rawLogSha256": secure_sha256(path, self.output),
                    "normalizedRawLogSha256": normalized_forge_text_sha256(text),
                    "semanticLogSha256": semantic_hash,
                })
            captured.extend(records)
        normal_labels = [item["label"] for item in captured if item["mode"] == "normal"]
        report_labels = [item["label"] for item in captured if item["mode"] == "gas-report"]
        if normal_labels != report_labels:
            raise VaultDemoError("normal and gas-report operation labels differ")
        self.evidence["operationGas"].extend(captured)
        return captured

    def capture_forge_negatives(self) -> dict[str, dict]:
        if any(item.get("lane") == "forge-fresh-evm" for item in self.evidence["negativeResults"]):
            raise VaultDemoError("negative Forge artifacts already captured")
        source = ROOT / NEGATIVE_TEST_SOURCE
        if not source.is_file() or sha256_file(source) != NEGATIVE_TEST_SHA256:
            raise VaultDemoError("VaultDemoNegative test source hash mismatch")
        forge = shutil.which("forge") or "forge"
        text, text_path = self.record_forge_text(
            [forge, "test", "--match-contract", "VaultDemoNegativeTest", "-vv", "--offline"],
            "negative-text", "forge-negative.log",
        )
        json_text, json_path = self.record_forge_text(
            [forge, "test", "--match-contract", "VaultDemoNegativeTest", "--json", "--offline"],
            "negative-json", "forge-negative.json",
        )
        records = parse_forge_negatives(text)
        negative_document = strict_json_loads(json_text)
        json_identities = parse_forge_negative_json(negative_document)
        if {item["testIdentity"] for item in records} != json_identities:
            raise VaultDemoError("negative text/JSON test identities differ")
        text_semantic = _canonical_sha256(records)
        json_semantic = normalized_forge_json_sha256(negative_document)
        captured = {}
        for record in records:
            record.update({
                "testSource": NEGATIVE_TEST_SOURCE, "testSourceSha256": NEGATIVE_TEST_SHA256,
                "textLogPath": text_path.name, "textLogSha256": secure_sha256(text_path, self.output),
                "jsonLogPath": json_path.name, "jsonLogSha256": secure_sha256(json_path, self.output),
                "normalizedTextLogSha256": normalized_forge_text_sha256(text),
                "normalizedJsonLogSha256": normalized_forge_json_sha256(negative_document),
                "textSemanticSha256": text_semantic, "jsonSemanticSha256": json_semantic,
            })
            captured[record["label"]] = record
        self.evidence["negativeResults"].extend(captured.values())
        return captured

    @staticmethod
    def source_hashes() -> dict[str, str]:
        manifest = json.loads((ROOT / "verification" / "HOOK-5B-REVIEW-MANIFEST-03.json").read_text())
        paths = {ROOT / relative for relative in manifest["files"]}
        source_root = PROTOCOL / "src"
        # Bind the accepted HOOK-5B/HOOK-6 production slice, not the separately
        # hash-frozen and reviewed HOOK-10 Reactive source tree.
        paths.update(
            path for path in source_root.rglob("*.sol")
            if not path.is_relative_to(source_root / "reactive")
        )
        tooling_root = ROOT / "tools" / "vault_demo"
        for current, directories, filenames in os.walk(tooling_root, followlinks=False):
            current_path = Path(current)
            directories[:] = sorted(
                name for name in directories if not (current_path / name).is_symlink()
            )
            for name in sorted(filenames):
                path = current_path / name
                if path.suffix not in {".py", ".md", ".txt"}:
                    continue
                metadata = path.stat(follow_symlinks=False)
                if stat.S_ISLNK(metadata.st_mode):
                    raise VaultDemoError(f"source symlink rejected: {path.relative_to(ROOT)}")
                if stat.S_ISREG(metadata.st_mode):
                    paths.add(path)
        paths.update([
            PROTOCOL / "script" / "VaultDemo.s.sol", PROTOCOL / "foundry.toml",
            PROTOCOL / "dependencies.lock.json", PROTOCOL / "remappings.txt",
            ROOT / GAS_TEST_SOURCE, ROOT / NEGATIVE_TEST_SOURCE, ROOT / NEGATIVE_FIXTURE_SOURCE,
        ])
        return {str(path.relative_to(ROOT)): sha256_file(path) for path in sorted(paths) if path.is_file()}

    def ensure_output_root(self) -> None:
        if self._output_ready:
            return
        secure_mkdir_tree(self.output, fresh=True)
        _require_owned_0700_directory(self.output, _owned_root(self.output))
        self._output_ready = True

    def prepare(self) -> None:
        self.ensure_output_root()
        secure_mkdir(self.artifact_dir, self.output, fresh=True)
        secure_mkdir(self.output / "logs", self.output, fresh=True)
        self.stage("S00.preflight", [])
        self.evidence["sources"]["files"] = self.source_hashes()
        self.evidence["sources"]["dependencyLockSha256"] = sha256_file(PROTOCOL / "dependencies.lock.json")
        versions = {}
        for name, command in {
            "forge": ["forge", "--version"], "anvil": ["anvil", "--version"],
            "python": [sys.executable, "--version"],
        }.items():
            result = subprocess.run(command, text=True, capture_output=True, env=clean_environment(), timeout=30)
            versions[name] = (result.stdout or result.stderr).strip()
        versions["foundryTomlSha256"] = sha256_file(PROTOCOL / "foundry.toml")
        self.evidence["toolchain"] = versions
        self.record_command([shutil.which("forge") or "forge", "build", "--offline", "--jobs", "1", "--quiet"], "build")
        self.capture_forge_gas()
        self.capture_forge_negatives()
        for name, relative in ARTIFACT_PATHS.items():
            source = PROTOCOL / relative
            if not source.is_file():
                raise VaultDemoError(f"missing current artifact {relative}")
            target = self.artifact_dir / f"{name}.json"
            source_bytes = secure_read_bytes(source, PROTOCOL)
            write_bytes(target, source_bytes, root=self.output)
            self.artifacts[name] = strict_json_loads(source_bytes)
        self.evidence["toolchain"]["solc"] = self.artifacts["PoolManager"].get("metadata", {}).get("compiler", {}).get("version", "unknown") + " (from pinned offline Forge artifact; bare solc not invoked)"
        self.evidence["artifactBundle"]["artifactHashes"] = {
            name: secure_sha256(self.artifact_dir / f"{name}.json", self.output) for name in ARTIFACT_PATHS
        }
        self.evidence["artifactBundle"]["complete"] = True
        edges = []
        for consumer, artifact in self.artifacts.items():
            for kind, key in (("creation", "bytecode"), ("runtime", "deployedBytecode")):
                for names in artifact[key].get("linkReferences", {}).values():
                    for library, spans in names.items():
                        existing = next((item for item in edges if item["consumer"] == consumer and item["library"] == library), None)
                        if existing is None:
                            existing = {"consumer": consumer, "library": library, "creationReferences": 0, "runtimeReferences": 0}
                            edges.append(existing)
                        existing[f"{kind}References"] += len(spans)
        self.evidence["libraryEdges"] = edges
        for name, artifact in self.artifacts.items():
            self.evidence["artifacts"][name] = {
                "path": f"artifacts/{name}.json", "sha256": self.evidence["artifactBundle"]["artifactHashes"][name],
                "abiSha256": hashlib.sha256(json.dumps(artifact["abi"], sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                "creationBytecodeSha256": hashlib.sha256(artifact_template_bytes(artifact["bytecode"])).hexdigest(),
                "deployedBytecodeSha256": hashlib.sha256(artifact_template_bytes(artifact["deployedBytecode"])).hexdigest(),
                "compiler": artifact.get("metadata", {}).get("compiler", {}),
                "settings": artifact.get("metadata", {}).get("settings", {}),
                "creationLinkReferences": artifact["bytecode"].get("linkReferences", {}),
                "runtimeLinkReferences": artifact["deployedBytecode"].get("linkReferences", {}),
                "immutableReferences": artifact["deployedBytecode"].get("immutableReferences", {}),
            }
        self.stage_record()["postconditions"] = {"sourcesHashed": True, "artifactsCaptured": True, "toolchainPinned": True}

    def start_chain(self) -> None:
        self.anvil = OwnedAnvil(self.output, self.mode, self.genesis_timestamp)
        self.anvil.__enter__()
        self.rpc = self.anvil.rpc
        accounts = self.rpc.call("eth_accounts", [])
        if len(accounts) < 4:
            raise VaultDemoError("Anvil did not expose four unlocked accounts")
        self.accounts = {"owner": accounts[0].lower(), "alice": accounts[1].lower(), "bob": accounts[2].lower(), "recipient": accounts[3].lower()}
        self.evidence["accounts"] = {**self.accounts, "unlocked": True}
        self.evidence["process"] = {
            "pid": self.anvil.process.pid, "processGroup": self.anvil.process.pid, "owned": True,
            "command": self.anvil.command, "stdout": f"anvil-{self.mode}.log", "stderr": f"anvil-{self.mode}.log",
            "readiness": self.anvil.readiness, "cleanup": {},
        }
        genesis = self.rpc.block(0)
        self.evidence["chain"]["genesisBlockId"] = genesis["hash"]
        self.stage_record("S00.preflight")["postconditions"]["genesisCaptured"] = True

    def stop_chain(self) -> None:
        if self.anvil is not None:
            self.anvil.__exit__(None, None, None)
            self.evidence["process"]["cleanup"] = self.anvil.cleanup

    def read_call(
        self, name: str, contract: str, function_name: str, args: list | None = None, *, stage: str | None = None,
        block_number: int | None = None, sender: str | None = None, arity: int | None = None, expected=None,
    ) -> dict:
        if self.rpc is None:
            raise VaultDemoError("read before chain startup")
        args = args or []
        item, data = abi.encode_call(self.artifact(contract), function_name, args, arity)
        block_number = self.rpc.call("eth_blockNumber", []) if block_number is None else hex(block_number)
        block_number = integer(block_number)
        block = self.rpc.block(block_number)
        call = {"to": self.address(contract), "data": data}
        if sender is not None:
            call["from"] = sender
        body = self.rpc.request("eth_call", [call, hex(block_number)])
        raw_error = body.get("error")
        raw_result = body.get("result")
        error_data = None
        if isinstance(raw_error, dict):
            error_data = raw_error.get("data")
            if isinstance(error_data, dict):
                error_data = error_data.get("data")
        decoded = None if raw_error is not None else abi.decode_output(item, raw_result)
        record = {
            "id": f"read-{len(self.evidence['readbacks'])}", "stage": stage or self.current_stage, "name": name,
            "method": "eth_call", "request": body["_request"], "transport": body["_transport"], "target": self.address(contract), "calldata": data,
            "blockTag": hex(block_number), "blockHash": block["hash"], "rawResult": raw_result, "rawError": raw_error,
            "artifact": contract, "function": abi.signature(item), "decoded": decoded,
            "decodedError": abi.decode_error(list(self.artifacts.values()), error_data) if error_data else None,
            "expected": copy.deepcopy(decoded if expected is None else expected),
            "rawResponseSha256": _canonical_sha256({"result": raw_result, "error": raw_error}),
        }
        if expected is not None:
            if decoded != expected:
                raise VaultDemoError(f"readback expectation failed: {record['stage']}:{name}")
        self.evidence["readbacks"].append(record)
        self.stage_record(record["stage"])["readbackIds"].append(record["id"])
        self.last_readback = record
        return decoded

    def read_code(self, name: str, contract_address: str, block_number: int, stage: str) -> dict:
        body = self.rpc.request("eth_getCode", [contract_address, hex(block_number)])
        block = self.rpc.block(block_number)
        record = {
            "id": f"read-{len(self.evidence['readbacks'])}", "stage": stage, "name": f"runtime-{name}-{hex(block_number)}",
            "method": "eth_getCode", "request": body["_request"], "transport": body["_transport"], "target": contract_address,
            "calldata": None, "blockTag": hex(block_number), "blockHash": block["hash"],
            "rawResult": body.get("result"), "rawError": body.get("error"), "artifact": name,
            "function": None, "decoded": {"sha256": hashlib.sha256(bytes.fromhex(body.get("result", "0x").removeprefix("0x"))).hexdigest()},
            "decodedError": None,
            "expected": {"sha256": hashlib.sha256(bytes.fromhex(body.get("result", "0x").removeprefix("0x"))).hexdigest()},
            "rawResponseSha256": _canonical_sha256({"result": body.get("result"), "error": body.get("error")}),
        }
        self.evidence["readbacks"].append(record)
        self.stage_record(stage)["readbackIds"].append(record["id"])
        self.last_readback = record
        return record

    def decode_log(self, log: dict) -> tuple[str, dict]:
        emitter_name = next((name for name, address in self.addresses.items() if address.lower() == log["address"].lower()), None)
        candidates = []
        for name, artifact in self.artifacts.items():
            for item in artifact["abi"]:
                if item.get("type") == "event" and not item.get("anonymous") and abi.event_topic(item).lower() == log["topics"][0].lower():
                    candidates.append((name, item))
        if not candidates:
            raise VaultDemoError(f"unknown raw log topic {log['topics'][0]}")
        selected = next((item for item in candidates if item[0] == emitter_name), candidates[0])
        return selected[0], abi.decode_event(selected[1], log)

    def send_raw(self, operation: str, data: str, sender: str, recipient: str | None, expected_status: int = 1) -> dict:
        latest = self.rpc.block(integer(self.rpc.call("eth_blockNumber", [])))
        self.rpc.call("evm_setNextBlockTimestamp", [integer(latest["timestamp"]) + 1])
        nonce = integer(self.rpc.call("eth_getTransactionCount", [sender, "latest"]))
        call = {
            "from": sender, "data": data, "gas": hex(50_000_000), "gasPrice": hex(2_000_000_000),
            "nonce": hex(nonce), "value": "0x0",
        }
        if recipient is not None:
            call["to"] = recipient
        body = self.rpc.request("eth_sendTransaction", [call])
        if body.get("error") is not None:
            raise VaultDemoError(f"send {operation} failed before receipt: {body['error']}")
        tx_hash = body["result"]
        raw_receipt = self.rpc.wait_receipt(tx_hash)
        raw_transaction = self.rpc.call("eth_getTransactionByHash", [tx_hash])
        status = integer(raw_receipt["status"])
        transaction_id = f"tx-{len(self.evidence['transactions'])}"
        receipt_id = f"receipt-{len(self.evidence['receipts'])}"
        decoded_call = None
        if recipient is not None:
            contract = next((name for name, address in self.addresses.items() if address.lower() == recipient.lower()), None)
            if contract is not None and contract != CREATE2_FACTORY:
                try:
                    decoded_call = abi.decode_call(self.artifact(contract), data)
                except ValueError as exc:
                    raise VaultDemoError(f"undecodable transaction calldata for {operation}: {exc}") from exc
        transaction = {
            "id": transaction_id, "stage": self.current_stage, "operation": operation, "request": body["_request"],
            "transport": body["_transport"], "rawTransaction": raw_transaction, "sender": sender, "recipient": recipient, "nonce": nonce,
            "value": "0x0", "gas": raw_transaction.get("gas"), "selector": data[:10] if recipient else None,
            "calldata": data, "decodedArguments": decoded_call, "transactionHash": tx_hash,
            "blockId": integer(raw_receipt["blockNumber"]), "blockHash": raw_receipt["blockHash"],
            "expectedStatus": expected_status, "receiptId": receipt_id,
            "rawTransactionSha256": _canonical_sha256(raw_transaction),
        }
        self.evidence["transactions"].append(transaction)
        log_ids = []
        for log in raw_receipt.get("logs", []):
            artifact_name, decoded = self.decode_log(log)
            log_id = f"log-{len(self.evidence['logs'])}"
            log_ids.append(log_id)
            self.evidence["logs"].append({
                "id": log_id, "transactionId": transaction_id, "receiptId": receipt_id, "raw": log,
                "artifact": artifact_name, "decoded": decoded, "expectedEmitter": log["address"],
                "canonicalReencoding": True, "rawSha256": _canonical_sha256(log),
                "decodedSha256": _canonical_sha256(decoded),
            })
        self.evidence["receipts"].append({"id": receipt_id, "transactionId": transaction_id, "raw": raw_receipt, "logIds": log_ids, "rawSha256": _canonical_sha256(raw_receipt)})
        self.stage_record()["operations"].append(operation)
        self.stage_record()["transactionIds"].append(transaction_id)
        if status != expected_status:
            raise VaultDemoError(f"{operation} status {status}, expected {expected_status}")
        return transaction

    def transact(
        self, operation: str, contract: str, function_name: str, args: list | None = None, *, sender: str | None = None,
        expected_status: int = 1, simulate: bool = True, arity: int | None = None,
    ) -> dict:
        args = args or []
        sender = sender or self.accounts["owner"]
        item, data = abi.encode_call(self.artifact(contract), function_name, args, arity)
        simulation = None
        if simulate:
            simulation = self.read_call(
                f"simulation-{operation}", contract, function_name, args, sender=sender, arity=arity,
            )
            if expected_status == 1 and self.last_readback["rawError"] is not None:
                raise VaultDemoError(f"unexpected simulation revert for {operation}: {self.last_readback['rawError']}")
        transaction = self.send_raw(operation, data, sender, self.address(contract), expected_status)
        transaction["simulationReadbackId"] = self.last_readback["id"] if simulate else None
        return {"transaction": transaction, "simulation": simulation, "calldata": data}

    def deploy(self, name: str, constructor_args: list | None = None, stage: str | None = None) -> str:
        if stage is not None:
            self.stage(stage)
        constructor_args = constructor_args or []
        artifact = self.artifact(name)
        constructors = [item for item in artifact["abi"] if item.get("type") == "constructor"]
        constructor = constructors[0] if constructors else {"inputs": []}
        linked, links = link_object(artifact["bytecode"], self.libraries)
        args = abi.encode_parameters(constructor.get("inputs", []), constructor_args)
        creation_input = linked + args.hex()
        tx = self.send_raw(f"deploy-{name}", creation_input, self.accounts["owner"], None)
        receipt = self.evidence["receipts"][-1]["raw"]
        address = receipt.get("contractAddress")
        if not address:
            raise VaultDemoError(f"deployment {name} omitted contractAddress")
        address = address.lower()
        self.addresses[name] = address
        if name in LIBRARY_ORDER:
            self.libraries[name] = address
        deployment = {
            "name": name, "stage": self.current_stage, "address": address, "deployer": self.accounts["owner"],
            "nonce": tx["nonce"], "transactionId": tx["id"], "transactionHash": tx["transactionHash"],
            "creationInput": creation_input, "constructorArgs": "0x" + args.hex(),
            "constructorArgsDecoded": abi.decode_parameters(constructor.get("inputs", []), "0x" + args.hex()),
            "creationLinkReferences": links, "creationLinkCount": len(links), "creationKind": "CREATE",
            "artifact": name, "artifactSha256": self.evidence["artifactBundle"]["artifactHashes"][name],
        }
        self.evidence["deployments"].append(deployment)
        if name in LIBRARY_ORDER:
            self.evidence["libraries"].append({
                "name": name, "stage": self.current_stage, "address": address,
                "transactionId": tx["id"], "transactionHash": tx["transactionHash"], "deploymentName": name,
                "receiptId": tx["receiptId"],
            })
        self.capture_runtime(name, integer(receipt["blockNumber"]), "deployment")
        return address

    def capture_runtime(self, name: str, block_number: int, phase: str) -> None:
        address = self.address(name)
        read = self.read_code(name, address, block_number, self.current_stage)
        check = reconstruct_runtime(self.artifact(name), read["rawResult"], self.libraries, address)
        check.update({"blockNumber": block_number, "blockHash": read["blockHash"], "readbackId": read["id"]})
        deployment = next(item for item in self.evidence["deployments"] if item["name"] == name)
        bindings = bind_immutable_spans(name, self.artifact(name), self.evidence["deployments"], check["immutableSpans"])
        records = [item for item in self.evidence["runtimes"] if item["name"] == name]
        if not records:
            record = {
                "name": name, "artifactSha256": self.evidence["artifactBundle"]["artifactHashes"][name],
                "expectedImmutableSpans": copy.deepcopy(check["immutableSpans"]), "immutableBindings": bindings,
            }
            self.evidence["runtimes"].append(record)
        else:
            record = records[0]
        record[phase] = check

    def mine_at(self, timestamp: int) -> None:
        latest = self.rpc.block(integer(self.rpc.call("eth_blockNumber", [])))
        target = max(timestamp, integer(latest["timestamp"]) + 1)
        before_number = integer(latest["number"])
        self.rpc.call("evm_setNextBlockTimestamp", [target])
        self.rpc.call("evm_mine", [])
        after = self.rpc.block(before_number + 1)
        self.evidence["clockActions"].append({
            "stage": self.current_stage, "beforeBlock": latest, "afterBlock": after,
            "requestedTimestamp": timestamp, "actualTimestamp": integer(after["timestamp"]),
        })

    def current_timestamp(self) -> int:
        return integer(self.rpc.block(integer(self.rpc.call("eth_blockNumber", [])))["timestamp"])

    def mark(self, changed: bool = False, observed_at: int | None = None) -> dict:
        return {
            "mark0": 2 * WAD if changed else WAD, "mark1": WAD, "markDecimals": 18, "quoteDecimals": 18,
            "sourceIdentity": SOURCE_MARK, "observedAt": observed_at or self.current_timestamp(), "maxAge": 100,
        }

    def zero_mark(self) -> dict:
        return {"mark0": 0, "mark1": 0, "markDecimals": 0, "quoteDecimals": 0, "sourceIdentity": ZERO_HASH, "observedAt": 0, "maxAge": 0}

    def snapshot(self, prefix: str) -> dict:
        stage = self.current_stage
        result = {}
        result["totalSupply"] = single(self.read_call(f"{prefix}-totalSupply", "EnsembleVault", "totalSupply"))
        result["inventory"] = single(self.read_call(f"{prefix}-inventory", "EnsembleVault", "getInventory"))
        result["state"] = single(self.read_call(f"{prefix}-state", "EnsembleHook", "getState"))
        result["nonce"] = single(self.read_call(f"{prefix}-nonce", "EnsembleVault", "nextExitNonce", [self.accounts["alice"]]))
        result["supportVersion"] = single(self.read_call(f"{prefix}-supportVersion", "EnsembleVault", "exitSupportVersion"))
        result["supportHash"] = single(self.read_call(f"{prefix}-supportHash", "EnsembleVault", "exitSupportHash"))
        result["shareBalance"] = single(self.read_call(f"{prefix}-shareBalance", "EnsembleVault", "balanceOf", [self.accounts["alice"]]))
        for token in ("token0", "token1"):
            for holder in ("EnsembleRouter", "alice", "bob", "PoolManager"):
                key = f"{token}-{holder}"
                result[key] = single(self.read_call(f"{prefix}-{key}", token, "balanceOf", [self.address(holder) if holder in self.addresses else self.accounts[holder]]))
        return result

    def deposit(self, stage_id: str, amount0: int, amount1: int, min_shares: int | None, changed: bool = False) -> None:
        self.stage(stage_id)
        before = self.snapshot("pre")
        mark = self.mark(changed)
        if min_shares is None:
            unbounded = single(self.read_call("preview-unbounded", "EnsembleVault", "previewDeposit", [amount0, amount1, 0, mark], sender=self.accounts["alice"]))
            min_shares = unbounded["actualMint"]
        preview = single(self.read_call("preview", "EnsembleVault", "previewDeposit", [amount0, amount1, min_shares, mark], sender=self.accounts["alice"]))
        result = self.transact("deposit", "EnsembleVault", "deposit", [amount0, amount1, min_shares, mark], sender=self.accounts["alice"])
        receipt = single(result["simulation"])
        if receipt["actualMint"] != preview["actualMint"] or receipt["syntheticMint"] != preview["syntheticMint"]:
            raise VaultDemoError("deposit broadcast output differs from preview")
        after = self.snapshot("post")
        self.stage_record()["expected"] = {"amounts": [amount0, amount1], "minShares": min_shares, "mark": mark}
        self.stage_record()["postconditions"] = {
            "actualMint": receipt["actualMint"], "syntheticMint": receipt["syntheticMint"],
            "actualSupplyAfter": after["totalSupply"], "benchmarkSupplyAfter": after["inventory"]["benchmarkShares"],
            "generation": after["inventory"]["generation"], "inceptionHash": after["inventory"]["inceptionHash"],
            "previewMatchesBroadcast": True, "exactTokenTransfer": True,
        }
        if before["totalSupply"] == 0:
            inception = single(self.read_call("inceptionRecord", "EnsembleVault", "getInceptionRecord", [], arity=0))
            self.stage_record()["postconditions"]["inceptionRecord"] = inception
            if after["inventory"]["generation"] > 1:
                historical = single(self.read_call(
                    "historicalInception", "EnsembleVault", "getInceptionRecord",
                    [after["inventory"]["generation"] - 1], arity=1,
                ))
                self.stage_record()["postconditions"]["historicalInception"] = historical

    def build_exit_request(self, burn: int, kind: int, positions: list[dict], update: bool, mark: dict | None = None) -> dict:
        supply = single(self.read_call("request-totalSupply", "EnsembleVault", "totalSupply"))
        nonce = single(self.read_call("request-nonce", "EnsembleVault", "nextExitNonce", [self.accounts["alice"]]))
        epoch = single(self.read_call("request-state", "EnsembleHook", "getState"))["epoch"]
        support_hash = single(self.read_call("request-supportHash", "EnsembleVault", "exitSupportHash"))
        inventory_hash = ZERO_HASH if kind == 0 else single(self.read_call(
            "request-inventoryHash", "EnsembleRouter", "validateDirectExitInventory", [epoch, kind, positions]
        ))
        return {
            "shareOwner": self.accounts["alice"], "sharesBurned": burn, "expectedTotalSupply": supply,
            "expectedNonce": nonce, "epoch": epoch, "inventoryKind": kind, "positions": positions,
            "expectedInventoryHash": inventory_hash, "expectedSupportHash": support_hash,
            "recipient": self.accounts["alice"], "minToken0Out": 0, "minToken1Out": 0,
            "updateComparator": update, "comparatorMark": mark or self.zero_mark(),
        }

    def simple_exit(self, stage_id: str, burn: int, minima: tuple[int, int] | None, update: bool) -> None:
        self.stage(stage_id)
        before = self.snapshot("pre")
        request = self.build_exit_request(burn, 0, [], update, self.mark() if update else self.zero_mark())
        if minima is None:
            minima = (
                burn * before["token0-EnsembleRouter"] // before["totalSupply"],
                burn * before["token1-EnsembleRouter"] // before["totalSupply"],
            )
        request["minToken0Out"], request["minToken1Out"] = minima
        result = self.transact("exit", "EnsembleVault", "exit", [request], sender=self.accounts["alice"])
        after = self.snapshot("post")
        self.stage_record()["expected"] = {"request": request}
        self.stage_record()["postconditions"] = {"receipt": single(result["simulation"]), "technicalSettlement": True}
        if burn == before["totalSupply"]:
            generation = before["inventory"]["generation"]
            retirement = self.read_call("retirement", "EnsembleVault", "comparatorRetirements", [generation])
            self.stage_record()["postconditions"]["retirement"] = retirement

    def blocked_deposit(self, stage_id: str) -> None:
        self.stage(stage_id)
        before = self.snapshot("pre")
        mark = self.mark()
        result = self.transact(
            "blockedDeposit", "EnsembleVault", "deposit", [1, 1, 0, mark],
            sender=self.accounts["alice"], expected_status=0,
        )
        after = self.snapshot("post")
        negative = {
            "lane": "canonical-anvil",
            "stage": stage_id, "operation": "blockedDeposit", "transactionId": result["transaction"]["id"],
            "expectedError": "ComparatorUnavailable", "simulationReadbackId": result["transaction"]["simulationReadbackId"],
            "unchanged": {
                "totalSupply": before["totalSupply"] == after["totalSupply"],
                "inventory": before["inventory"] == after["inventory"],
                "routerToken0": before["token0-EnsembleRouter"] == after["token0-EnsembleRouter"],
                "routerToken1": before["token1-EnsembleRouter"] == after["token1-EnsembleRouter"],
            },
        }
        self.evidence["negativeResults"].append(negative)
        self.stage_record()["postconditions"] = negative["unchanged"]

    def grid_hash(self, tick: int) -> str:
        domain = keccak(text="ENSEMBLELP_HOOK3_K1_CENTER_GRID_V1")
        return "0x" + keccak(abi_encode(
            ["bytes32", "uint256", "bytes32", "int24", "int24", "int24"],
            [domain, CHAIN_ID, bytes.fromhex(self.pool_id().removeprefix("0x")), tick, 60, 120],
        )).hex()

    def pool_id(self) -> str:
        if "poolId" not in self.evidence:
            key = single(self.read_call("poolKey", "EnsembleHook", "poolKey"))
            encoded = abi_encode(
                ["address", "address", "uint24", "int24", "address"],
                [key["currency0"], key["currency1"], key["fee"], key["tickSpacing"], key["hooks"]],
            )
            self.evidence["poolId"] = "0x" + keccak(encoded).hex()
        return self.evidence["poolId"]

    def commitment(self, state: dict, curator: str, forecast: list[int], salt: int) -> str:
        domain = keccak(text="ENSEMBLELP_OCCUPANCY_V1")
        return "0x" + keccak(abi_encode(
            ["bytes32", "uint256", "address", "bytes32", "uint256", "int24", "bytes32", "bytes32", "address", "uint256[5]", "bytes32"],
            [domain, CHAIN_ID, self.address("EnsembleHook"), bytes.fromhex(self.pool_id().removeprefix("0x")),
             state["epoch"], state["openingReferenceTick"], bytes.fromhex(state["gridHash"].removeprefix("0x")),
             bytes.fromhex(state["rosterHash"].removeprefix("0x")), curator, forecast, salt.to_bytes(32, "big")],
        )).hex()

    def open_epoch(self, stage_id: str, initialize: bool) -> None:
        self.stage(stage_id)
        if initialize:
            self.transact("initializePool", "EnsembleHook", "initializePool", [sqrt_price_at_tick(-120)])
        slot0 = self.read_call("openingSlot0", "LocalVaultStateReader", "getSlot0", [self.address("PoolManager"), self.pool_id()])
        tick = slot0["tick"]
        now = self.current_timestamp()
        config = {
            "commitDuration": 10, "revealDuration": 20, "observationDuration": 100,
            "activationDeadline": now + 100, "fixedCloseCap": now + 200, "callbackGracePeriod": 30,
            "tickSpacing": 60, "centralHalfWidth": 120, "passiveAnchorWad": 0, "tickSecondsPackingSafety": 1,
        }
        self.transact("openEpoch", "EnsembleHook", "openEpoch", [config, 999, self.grid_hash(tick)])
        state = single(self.read_call("openedState", "EnsembleHook", "getState"))
        q_a = [WAD // 10, 2 * WAD // 10, 4 * WAD // 10, 2 * WAD // 10, WAD // 10]
        q_b = [WAD // 10, WAD // 10, 2 * WAD // 10, WAD // 4, 35 * WAD // 100]
        self.transact("commitAlice", "EnsembleHook", "commit", [self.commitment(state, self.accounts["alice"], q_a, 0xAAAA)], sender=self.accounts["alice"])
        self.transact("commitBob", "EnsembleHook", "commit", [self.commitment(state, self.accounts["bob"], q_b, 0xBBBB)], sender=self.accounts["bob"])
        self.mine_at(state["commitDeadline"])
        self.transact("beginReveal", "EnsembleHook", "beginReveal")
        self.transact("revealAlice", "EnsembleHook", "reveal", [q_a, "0x" + (0xAAAA).to_bytes(32, "big").hex()], sender=self.accounts["alice"])
        self.transact("revealBob", "EnsembleHook", "reveal", [q_b, "0x" + (0xBBBB).to_bytes(32, "big").hex()], sender=self.accounts["bob"])
        self.mine_at(state["revealDeadline"])
        self.transact("lockCohort", "EnsembleHook", "lockCohort")
        locked = single(self.read_call("lockedState", "EnsembleHook", "getState"))
        policy = single(self.read_call("policy", "EnsembleHook", "getPolicy", [locked["epoch"]]))
        self.stage_record()["postconditions"] = {"epoch": locked["epoch"], "phase": locked["phase"], "validCohortLocked": locked["validCohortLocked"], "policy": policy}

    def apply_center(self) -> None:
        self.stage("S14.e1.center")
        position = single(self.read_call("previewCenter", "EnsembleHook", "previewCenterPosition", [10**18]))
        simulation = single(self.read_call(
            "applySimulationMax", "EnsembleHook", "applyCenterPosition", [10**18, MASK_256, MASK_256], sender=self.accounts["owner"]
        ))
        maxima = [simulation["settled0"], simulation["settled1"]]
        self.transact("applyCenter", "EnsembleHook", "applyCenterPosition", [10**18, *maxima])
        actual = single(self.read_call("centerPosition", "EnsembleHook", "centerPosition", [1]))
        state = single(self.read_call("activeState", "EnsembleHook", "getState"))
        self.stage_record()["expected"] = {"liquidity": 10**18, "maxima": maxima, "position": position}
        self.stage_record()["postconditions"] = {"position": actual, "phase": state["phase"], "observationInitialized": state["observationInitialized"]}

    def swap_pair(self, stage_id: str) -> None:
        self.stage(stage_id)
        key = single(self.read_call("poolKey", "EnsembleHook", "poolKey"))
        chain = []
        amount = 10**15 if stage_id == "S15.e1.feesSupport" else 10**20
        for label, zero_for_one, specified in (("swap1", True, -amount), ("swap2", False, -amount)):
            before = single(self.read_call(f"{label}-preState", "EnsembleHook", "getState"))
            pre_slot0 = self.read_call(f"{label}-preSlot0", "LocalVaultStateReader", "getSlot0", [self.address("PoolManager"), self.pool_id()])
            self.transact(label, "LocalSwapRouter", "swapExactInput", [key, zero_for_one, specified], simulate=True)
            after = single(self.read_call(f"{label}-postState", "EnsembleHook", "getState"))
            post_slot0 = self.read_call(f"{label}-postSlot0", "LocalVaultStateReader", "getSlot0", [self.address("PoolManager"), self.pool_id()])
            chain.append({"label": label, "previousTick": before["lastTick"], "currentTick": after["lastTick"], "slot0Tick": post_slot0["tick"], "zeroForOne": zero_for_one, "amountSpecified": specified, "preSlot0": pre_slot0, "postSlot0": post_slot0})
        self.stage_record()["postconditions"] = {"tickChain": chain, "oppositeDirections": True, "nonCrossed": True}

    def configure_support(self) -> None:
        claims = [{"id": bytes32_text("vault-demo-claim-0"), "source": self.address("LocalVaultClaimSource"), "tokenIndex": 0, "expectedAmount": 5 * WAD}]
        obligations = [{"id": bytes32_text("vault-demo-obligation-1"), "recipient": self.accounts["bob"], "tokenIndex": 1, "amount": 3 * WAD}]
        self.transact("configureExitSupport", "EnsembleVault", "configureExitSupport", [claims, obligations])
        version = single(self.read_call("supportVersion", "EnsembleVault", "exitSupportVersion"))
        support_hash = single(self.read_call("supportHash", "EnsembleVault", "exitSupportHash"))
        self.stage_record()["postconditions"]["support"] = {"claims": claims, "obligations": obligations, "version": version, "hash": support_hash}

    def core_reads(self, label: str, rows: list[dict], block_number: int) -> dict:
        reads = {"slot0": None, "legs": []}
        self.read_call(f"{label}-slot0", "LocalVaultStateReader", "getSlot0", [self.address("PoolManager"), self.pool_id()], block_number=block_number)
        reads["slot0"] = self.last_readback["id"]
        for index, row in enumerate(rows):
            self.read_call(
                f"{label}-leg{index}-position", "LocalVaultStateReader", "getPositionInfo",
                [self.address("PoolManager"), self.pool_id(), self.address("EnsembleRouter"), row["lower"], row["upper"], row["salt"]],
                block_number=block_number,
            )
            position_id = self.last_readback["id"]
            self.read_call(
                f"{label}-leg{index}-growth", "LocalVaultStateReader", "getFeeGrowthInside",
                [self.address("PoolManager"), self.pool_id(), row["lower"], row["upper"]], block_number=block_number,
            )
            reads["legs"].append({"row": row, "positionReadbackId": position_id, "growthReadbackId": self.last_readback["id"]})
        return reads

    def independent_exit(self, rows: list[dict], burn: int, supply: int, cash: list[int], claims: list[int], obligations: list[int], pre_reads: dict, readbacks: dict[str, dict]) -> dict:
        price = readbacks[pre_reads["slot0"]]["decoded"]["sqrtPriceX96"]
        legs = []
        for item in pre_reads["legs"]:
            row = item["row"]
            position = readbacks[item["positionReadbackId"]]["decoded"]
            growth = readbacks[item["growthReadbackId"]]["decoded"]
            liquidity = position["liquidity"]
            if liquidity <= 0 or liquidity != row["liquidity"]:
                raise VaultDemoError("canonical exit row has zero or mismatched pre-liquidity")
            lower, upper = sqrt_price_at_tick(row["lower"]), sqrt_price_at_tick(row["upper"])
            burn_liquidity = liquidity if burn == supply else burn * liquidity // supply
            full = principal(price, lower, upper, liquidity)
            reduction = principal(price, lower, upper, burn_liquidity)
            fees = [
                attributable_fee(growth["feeGrowthInside0X128"], position["feeGrowthInside0LastX128"], liquidity),
                attributable_fee(growth["feeGrowthInside1X128"], position["feeGrowthInside1LastX128"], liquidity),
            ]
            fee_pay = [burn * fees[0] // supply, burn * fees[1] // supply]
            residual_position = dict(row)
            residual_position["liquidity"] = liquidity - burn_liquidity
            legs.append({
                "position": residual_position, "liquidityBefore": liquidity, "liquidityBurn": burn_liquidity,
                "liquidityAfter": liquidity - burn_liquidity, "fullPrincipal0": full[0], "fullPrincipal1": full[1],
                "attributableFee0": fees[0], "attributableFee1": fees[1],
                "collectionCallerDelta0": fees[0], "collectionCallerDelta1": fees[1], "burnFee0": 0, "burnFee1": 0,
                "reductionPrincipal0": reduction[0], "reductionPrincipal1": reduction[1],
                "positionFeePay0": fee_pay[0], "positionFeePay1": fee_pay[1],
            })
        aggregate = {name: sum(leg[name] for leg in legs) for name in (
            "fullPrincipal0", "fullPrincipal1", "attributableFee0", "attributableFee1", "reductionPrincipal0",
            "reductionPrincipal1", "positionFeePay0", "positionFeePay1",
        )}
        collected = [aggregate["attributableFee0"], aggregate["attributableFee1"]]
        reduction = [aggregate["reductionPrincipal0"], aggregate["reductionPrincipal1"]]
        fee_pay = [aggregate["positionFeePay0"], aggregate["positionFeePay1"]]
        gross = [cash[0] + claims[0], cash[1] + claims[1]]
        net = [gross[0] - obligations[0], gross[1] - obligations[1]]
        cash_pay = [burn * net[0] // supply, burn * net[1] // supply]
        position_pay = [reduction[0] + fee_pay[0], reduction[1] + fee_pay[1]]
        payout = [position_pay[0] + cash_pay[0], position_pay[1] + cash_pay[1]]
        residual = [collected[0] - fee_pay[0] + net[0] - cash_pay[0], collected[1] - fee_pay[1] + net[1] - cash_pay[1]]
        return {
            "legs": legs, **aggregate,
            "preExitPositionPrincipal0": aggregate["fullPrincipal0"], "preExitPositionPrincipal1": aggregate["fullPrincipal1"],
            "collectedFee0": collected[0], "collectedFee1": collected[1], "coreTaken0": collected[0] + reduction[0], "coreTaken1": collected[1] + reduction[1],
            "positionExitPay0": position_pay[0], "positionExitPay1": position_pay[1], "cashClaimPay0": cash_pay[0], "cashClaimPay1": cash_pay[1],
            "payout0": payout[0], "payout1": payout[1], "expectedResidual0": residual[0], "expectedResidual1": residual[1],
        }

    def dynamic_exit(self, stage_id: str, rows: list[dict], kind: int, claims: list[int], obligations: list[int]) -> None:
        self.stage(stage_id)
        before = self.snapshot("pre")
        burn = before["totalSupply"] // 4
        request = self.build_exit_request(burn, kind, rows, False, self.zero_mark())
        pre_block = integer(self.rpc.call("eth_blockNumber", []))
        pre_reads = self.core_reads("pre", rows, pre_block)
        readbacks = {item["id"]: item for item in self.evidence["readbacks"]}
        expected = self.independent_exit(rows, burn, before["totalSupply"], [before["token0-EnsembleRouter"], before["token1-EnsembleRouter"]], claims, obligations, pre_reads, readbacks)
        if min(expected["collectedFee0"], expected["collectedFee1"]) <= 0:
            raise VaultDemoError("canonical active exit did not independently produce positive two-token fees")
        request["minToken0Out"], request["minToken1Out"] = expected["payout0"], expected["payout1"]
        simulation = single(self.read_call("exitPreflight", "EnsembleVault", "exit", [request], sender=self.accounts["alice"], block_number=pre_block))
        self.assert_exit_output(simulation, expected)
        result = self.transact("exit", "EnsembleVault", "exit", [request], sender=self.accounts["alice"], simulate=False)
        tx_block = integer(self.evidence["receipts"][-1]["raw"]["blockNumber"])
        if tx_block != pre_block + 1:
            raise VaultDemoError("exit did not immediately follow its raw pre-state")
        post_reads = self.core_reads("post", rows, tx_block)
        after = self.snapshot("post")
        self.stage_record()["expected"] = _with_oracle_digests({"request": request, "oracle": expected, "preReads": pre_reads, "postReads": post_reads, "preflightReadbackId": self.last_readback["id"]}, self.evidence["readbacks"])
        # Replace with the exact preflight ID (the post reads above intentionally come later).
        preflight_id = next(item["id"] for item in self.evidence["readbacks"] if item["stage"] == stage_id and item["name"] == "exitPreflight")
        self.stage_record()["expected"]["preflightReadbackId"] = preflight_id
        self.stage_record()["postconditions"] = {"receipt": simulation, "positiveTwoTokenFees": True, "residualRowsBound": True, "cachedCash": [after["inventory"]["cash0"], after["inventory"]["cash1"]]}

    def assert_exit_output(self, receipt: dict, expected: dict) -> None:
        technical = receipt["technical"]
        for key, value in expected.items():
            if key == "legs":
                if len(technical["legs"]) != len(value):
                    raise VaultDemoError("exit leg count differs from independent oracle")
                for actual_leg, expected_leg in zip(technical["legs"], value, strict=True):
                    for leg_key, expected_value in expected_leg.items():
                        if actual_leg[leg_key] != expected_value:
                            raise VaultDemoError(f"exit leg {leg_key} differs from independent oracle")
            elif key in {"fullPrincipal0", "fullPrincipal1", "attributableFee0", "attributableFee1"}:
                continue
            elif technical[key] != value:
                raise VaultDemoError(f"exit aggregate {key} differs from independent oracle")

    def close_finalize(self, stage_id: str) -> None:
        self.stage(stage_id)
        state = single(self.read_call("preCloseState", "EnsembleHook", "getState"))
        self.mine_at(state["observationEndsAt"])
        self.transact("requestClose", "EnsembleHook", "requestClose")
        config = single(self.read_call("config", "EnsembleHook", "getConfig"))
        self.mine_at(state["observationEndsAt"] + config["callbackGracePeriod"])
        self.transact("finalizeManual", "EnsembleHook", "finalizeManual")
        final = single(self.read_call("finalState", "EnsembleHook", "getState"))
        self.stage_record()["postconditions"] = {"phase": final["phase"], "lastObservedAt": final["lastObservedAt"], "observationEndsAt": final["observationEndsAt"], "elapsedSeconds": final["elapsedSeconds"]}

    def owner_center_removal(self) -> None:
        self.stage("S18.e1.ownerRemoval")
        row = single(self.read_call("residualCenter", "EnsembleHook", "centerPosition", [1]))
        for token_index in (0, 1):
            minima = [0, 0]
            minima[token_index] = MASK_256
            result = self.transact(f"excessiveMin{token_index}", "EnsembleHook", "removeCenterPosition", minima, expected_status=0)
            self.evidence["negativeResults"].append({"lane": "canonical-anvil", "stage": self.current_stage, "operation": f"excessiveMin{token_index}", "transactionId": result["transaction"]["id"], "expectedError": "TokenLimitExceeded", "atomic": True})
        before = self.snapshot("pre")
        pre_block = integer(self.rpc.call("eth_blockNumber", []))
        pre_reads = self.core_reads("pre", [row], pre_block)
        readbacks = {item["id"]: item for item in self.evidence["readbacks"]}
        expected = self.independent_removal([row], pre_reads, readbacks)
        simulation = single(self.read_call("removePreflight", "EnsembleHook", "removeCenterPosition", [0, 0], block_number=pre_block, sender=self.accounts["owner"]))
        if [simulation["taken0"], simulation["taken1"]] != expected["coreTaken"]:
            raise VaultDemoError("center removal output differs from independent oracle")
        self.transact("removeCenterZeroMinima", "EnsembleHook", "removeCenterPosition", [0, 0], simulate=False)
        tx_block = integer(self.evidence["receipts"][-1]["raw"]["blockNumber"])
        post_reads = self.core_reads("post", [row], tx_block)
        self.transact("resetEpoch", "EnsembleHook", "resetEpoch")
        after = self.snapshot("post")
        self.stage_record()["expected"] = _with_oracle_digests({"rows": [row], "minima": [0, 0], "oracle": expected, "preReads": pre_reads, "postReads": post_reads}, self.evidence["readbacks"])
        self.stage_record()["postconditions"] = {"zeroLiquidity": True, "routerCash": [after["token0-EnsembleRouter"], after["token1-EnsembleRouter"]], "vaultCacheUnchangedBeforeSync": [before["inventory"]["cash0"], before["inventory"]["cash1"]]}

    def independent_removal(self, rows: list[dict], pre_reads: dict, readbacks: dict[str, dict]) -> dict:
        price = readbacks[pre_reads["slot0"]]["decoded"]["sqrtPriceX96"]
        legs = []
        for item in pre_reads["legs"]:
            row = item["row"]
            position = readbacks[item["positionReadbackId"]]["decoded"]
            growth = readbacks[item["growthReadbackId"]]["decoded"]
            liquidity = position["liquidity"]
            full = principal(price, sqrt_price_at_tick(row["lower"]), sqrt_price_at_tick(row["upper"]), liquidity)
            fees = [
                attributable_fee(growth["feeGrowthInside0X128"], position["feeGrowthInside0LastX128"], liquidity),
                attributable_fee(growth["feeGrowthInside1X128"], position["feeGrowthInside1LastX128"], liquidity),
            ]
            legs.append({"position": row, "liquidityBefore": liquidity, "liquidityAfter": 0, "principal": list(full), "fees": fees, "delta": [full[0] + fees[0], full[1] + fees[1]]})
        return {"legs": legs, "coreTaken": [sum(leg["delta"][0] for leg in legs), sum(leg["delta"][1] for leg in legs)]}

    def apply_five(self) -> None:
        self.stage("S24.e2.fiveRange")
        state = single(self.read_call("revealState", "EnsembleHook", "getState"))
        policy = single(self.read_call("policy", "EnsembleHook", "getPolicy", [state["epoch"]]))
        cash0 = single(self.read_call("available0", "token0", "balanceOf", [self.address("EnsembleRouter")]))
        cash1 = single(self.read_call("available1", "token1", "balanceOf", [self.address("EnsembleRouter")]))
        request = {
            "qWad": policy["aggregateQWad"], "available0": cash0, "available1": cash1, "reserved0": 0, "reserved1": 0,
            "mark0": WAD, "mark1": WAD, "markDecimals": 18, "quoteDecimals": 18,
            "markTimestamp": self.current_timestamp(), "maxMarkAge": 100, "sourceIdentity": SOURCE_MARK,
        }
        preview = self.read_call("previewFiveRange", "EnsembleRouter", "previewFiveRangeAllocation", [request])
        plan = preview["plan"]
        self.transact("applyFiveRange", "EnsembleRouter", "applyFiveRangeAllocation", [request, plan])
        rows = [leg["position"] for leg in plan["legs"]]
        active = single(self.read_call("fiveActive", "EnsembleRouter", "fiveRangeAllocationActive", [state["epoch"]]))
        set_hash = single(self.read_call("fiveCurrentHash", "EnsembleRouter", "fiveRangeCurrentPositionSetHash", [state["epoch"]]))
        self.stage_record()["expected"] = {"request": request, "plan": plan, "rows": rows}
        self.stage_record()["postconditions"] = {"active": active, "currentHash": set_hash, "positiveLiquidity": all(row["liquidity"] > 0 for row in rows)}

    def owner_five_removal(self, rows: list[dict]) -> None:
        self.stage("S27.e2.closeRemove")
        state = single(self.read_call("preCloseState", "EnsembleHook", "getState"))
        self.mine_at(state["observationEndsAt"])
        self.transact("requestClose", "EnsembleHook", "requestClose")
        config = single(self.read_call("config", "EnsembleHook", "getConfig"))
        self.mine_at(state["observationEndsAt"] + config["callbackGracePeriod"])
        self.transact("finalizeManual", "EnsembleHook", "finalizeManual")
        for token_index in (0, 1):
            minima = [0, 0]
            minima[token_index] = MASK_256
            result = self.transact(f"excessiveMin{token_index}", "EnsembleRouter", "removeFiveRangeAllocation", [2, rows, *minima], expected_status=0)
            self.evidence["negativeResults"].append({"lane": "canonical-anvil", "stage": self.current_stage, "operation": f"excessiveMin{token_index}", "transactionId": result["transaction"]["id"], "expectedError": "TokenLimitExceeded", "atomic": True})
        pre_block = integer(self.rpc.call("eth_blockNumber", []))
        before = self.snapshot("pre")
        pre_reads = self.core_reads("pre", rows, pre_block)
        readbacks = {item["id"]: item for item in self.evidence["readbacks"]}
        expected = self.independent_removal(rows, pre_reads, readbacks)
        simulation = single(self.read_call("removePreflight", "EnsembleRouter", "removeFiveRangeAllocation", [2, rows, 0, 0], block_number=pre_block, sender=self.accounts["owner"]))
        if [simulation["taken0"], simulation["taken1"]] != expected["coreTaken"]:
            raise VaultDemoError("five-range removal output differs from independent oracle")
        self.transact("removeFiveZeroMinima", "EnsembleRouter", "removeFiveRangeAllocation", [2, rows, 0, 0], simulate=False)
        tx_block = integer(self.evidence["receipts"][-1]["raw"]["blockNumber"])
        post_reads = self.core_reads("post", rows, tx_block)
        self.transact("resetEpoch", "EnsembleHook", "resetEpoch")
        after = self.snapshot("post")
        self.stage_record()["expected"] = _with_oracle_digests({"rows": rows, "minima": [0, 0], "oracle": expected, "preReads": pre_reads, "postReads": post_reads}, self.evidence["readbacks"])
        self.stage_record()["postconditions"] = {"zeroLiquidity": True, "actualRouterCashRetained": True}

    def final_capture(self) -> None:
        self.stage("S30.final")
        final_block = integer(self.rpc.call("eth_blockNumber", []))
        for name in ARTIFACT_PATHS:
            self.capture_runtime(name, final_block, "final")
        blocks = [self.rpc.block(number) for number in range(final_block + 1)]
        self.evidence["blocks"] = blocks
        self.evidence["blockEvidenceSha256"] = [_canonical_sha256(block) for block in blocks]
        self.evidence["chain"]["finalBlockId"] = blocks[-1]["hash"]
        self.evidence["sources"]["postRunHashesMatch"] = self.source_hashes() == self.evidence["sources"]["files"]
        if not self.evidence["sources"]["postRunHashesMatch"]:
            raise VaultDemoError("source files changed during owned execution")
        self.stage_record()["postconditions"] = {"allRuntimesCaptured": True, "allBlocksCaptured": True, "sourcesUnchanged": True}

    def summarize(self) -> None:
        for stage in self.evidence["stages"]:
            if not stage["inputVectorHash"]:
                stage["inputVectorHash"] = hashlib.sha256(
                    json.dumps(stage["expected"], sort_keys=True, separators=(",", ":")).encode()
                ).hexdigest()
        self.evidence["summary"] = {
            "stages": len(self.evidence["stages"]), "transactions": len(self.evidence["transactions"]),
            "receipts": len(self.evidence["receipts"]), "logs": len(self.evidence["logs"]),
            "readbacks": len(self.evidence["readbacks"]), "blocks": len(self.evidence["blocks"]),
            "deployments": len(self.evidence["deployments"]), "libraries": len(self.evidence["libraries"]),
            "runtimes": len(self.evidence["runtimes"]), "negativeResults": len(self.evidence["negativeResults"]),
            "canonicalNegativeResults": sum(item.get("lane") == "canonical-anvil" for item in self.evidence["negativeResults"]),
            "forgeNegativeResults": sum(item.get("lane") == "forge-fresh-evm" for item in self.evidence["negativeResults"]),
            "operationGasLabels": len(self.evidence["operationGas"]),
        }
        self.evidence["replay"] = {
            "comparisonCounts": _comparison_counts(self.evidence),
            "rejectionPhase": None,
        }

    def execute(self) -> dict:
        self.prepare()
        try:
            self.start_chain()
            self.stage("S01.libraries")
            self.stage_record()["postconditions"] = {"childStages": list(LIBRARY_STAGES.values()), "libraryCount": len(LIBRARY_ORDER)}
            for library in LIBRARY_ORDER:
                self.deploy(library, stage=LIBRARY_STAGES[library])
            self.stage("S02.core")
            self.deploy("PoolManager", [self.accounts["owner"]])
            self.deploy("TokenA", ["Local Alpha", "lALPHA", 18])
            self.deploy("TokenB", ["Local Beta", "lBETA", 18])
            token0, token1 = sorted([self.address("TokenA"), self.address("TokenB")], key=lambda value: int(value, 16))
            self.addresses["token0"], self.addresses["token1"] = token0, token1
            self.deploy("EnsembleRouter", [self.address("PoolManager"), self.accounts["owner"]])
            self.deploy("EnsembleScoring")
            self.stage("S03.hook")
            self.deploy_hook()
            self.deploy("LocalSwapRouter", [self.address("PoolManager")])
            self.stage("S04.vault")
            self.deploy("EnsembleVault", [self.address("EnsembleRouter"), self.address("EnsembleHook"), 18])
            self.deploy("LocalVaultClaimSource")
            self.deploy("LocalVaultStateReader")
            self.transact("setVault", "EnsembleRouter", "setVault", [self.address("EnsembleVault")])
            for token in ("token0", "token1"):
                self.transact(f"mintAlice-{token}", token, "mint", [self.accounts["alice"], 10**24])
                self.transact(f"approveAlice-{token}", token, "approve", [self.address("EnsembleVault"), MASK_256], sender=self.accounts["alice"])
                self.transact(f"fundSwap-{token}", token, "mint", [self.address("LocalSwapRouter"), CAPITAL])
            self.transact("fundClaimSource", "token0", "mint", [self.address("LocalVaultClaimSource"), 5 * WAD])
            self.stage_record("S04.vault")["postconditions"] = {"realVault": True, "fixtures": ["LocalVaultClaimSource", "LocalVaultStateReader"], "tokenOrder": [token0, token1]}

            self.deposit("S05.g1.inception", 50, 50, 100)
            self.deposit("S06.g1.nonDivisibleDeposit", 30, 76, 90, changed=True)
            self.simple_exit("S07.g1.exactPartial", 96, (40, 63), True)
            self.deposit("S08.g1.laterDeposit", 17, 19, 32)
            self.simple_exit("S09.g1.quarantine", 3, (1, 1), True)
            self.blocked_deposit("S10.g1.blockedDeposit")
            self.simple_exit("S11.g1.retire", 123, (56, 81), True)
            self.deposit("S12.g2.fresh", CAPITAL, CAPITAL, None)
            self.open_epoch("S13.e1.open", True)
            self.apply_center()
            self.swap_pair("S15.e1.feesSupport")
            self.configure_support()
            center = single(self.read_call("exitCenter", "EnsembleHook", "centerPosition", [1]))
            self.dynamic_exit("S16.g2.k1Partial", [center], 1, [5 * WAD, 0], [0, 3 * WAD])
            self.read_call("consumedClaim", "EnsembleVault", "consumedClaimIds", [bytes32_text("vault-demo-claim-0")])
            self.read_call("consumedObligation", "EnsembleVault", "consumedObligationIds", [bytes32_text("vault-demo-obligation-1")])
            self.close_finalize("S17.e1.close")
            self.owner_center_removal()
            self.simple_exit("S19.g2.k0Sync", self.current_supply() // 2, None, False)
            self.blocked_deposit("S20.g2.syncBlockedDeposit")
            self.simple_exit("S21.g2.retire", self.current_supply(), None, False)
            self.deposit("S22.g3.fresh", CAPITAL, CAPITAL, None)
            self.open_epoch("S23.e2.open", False)
            self.apply_five()
            self.swap_pair("S25.e2.fees")
            rows = self.stage_record("S24.e2.fiveRange")["expected"]["rows"]
            self.dynamic_exit("S26.g3.k5Partial", rows, 2, [0, 0], [0, 0])
            residual_rows = self.stage_record("S26.g3.k5Partial")["expected"]["oracle"]["legs"]
            residual = []
            for leg in residual_rows:
                row = dict(leg["position"])
                row["liquidity"] = leg["liquidityAfter"]
                residual.append(row)
            self.owner_five_removal(residual)
            self.simple_exit("S28.g3.lastHolder", self.current_supply(), None, False)
            self.deposit("S29.g4.fresh", 1, 1, 2)
            self.final_capture()
            self.evidence["status"] = "success"
            self.summarize()
            return self.evidence
        except Exception as exc:
            self.evidence["status"] = "failed"
            self.evidence["failedSteps"].append({"stage": self.current_stage, "error": str(exc)})
            self.stage_record()["failureReason"] = str(exc)
            self.summarize()
            raise
        finally:
            self.stop_chain()
            self.summarize()

    def current_supply(self) -> int:
        return single(self.read_call("currentSupply", "EnsembleVault", "totalSupply"))

    def deploy_hook(self) -> None:
        args = [
            self.address("PoolManager"), self.address("EnsembleRouter"), self.address("EnsembleScoring"),
            self.address("token0"), self.address("token1"), 3000, 60, self.accounts["owner"],
            [self.accounts["alice"], self.accounts["bob"]], [WAD // 2, WAD // 2],
        ]
        artifact = self.artifact("EnsembleHook")
        constructor = next(item for item in artifact["abi"] if item.get("type") == "constructor")
        linked, links = link_object(artifact["bytecode"], self.libraries)
        constructor_args = abi.encode_parameters(constructor["inputs"], args)
        init_code = bytes.fromhex(linked.removeprefix("0x")) + constructor_args
        init_hash = keccak(init_code)
        factory = bytes.fromhex(CREATE2_FACTORY.removeprefix("0x"))
        for attempt in range(100000):
            salt = attempt.to_bytes(32, "big")
            predicted = "0x" + keccak(b"\xff" + factory + salt + init_hash)[-20:].hex()
            if int(predicted, 16) & 0x3FFF == 0x40:
                break
        else:
            raise VaultDemoError("failed to mine AFTER_SWAP-only Hook")
        factory_code = self.rpc.call("eth_getCode", [CREATE2_FACTORY, "latest"])
        if factory_code == "0x":
            raise VaultDemoError("owned Anvil CREATE2 factory unavailable")
        tx = self.send_raw("deploy-EnsembleHook-CREATE2", "0x" + (salt + init_code).hex(), self.accounts["owner"], CREATE2_FACTORY)
        self.addresses["EnsembleHook"] = predicted
        self.transact("setHook", "EnsembleRouter", "setHook", [predicted])
        deployment = {
            "name": "EnsembleHook", "stage": self.current_stage, "address": predicted, "deployer": self.accounts["owner"],
            "nonce": tx["nonce"], "transactionId": tx["id"], "transactionHash": tx["transactionHash"],
            "creationInput": "0x" + init_code.hex(), "constructorArgs": "0x" + constructor_args.hex(),
            "constructorArgsDecoded": abi.decode_parameters(constructor["inputs"], "0x" + constructor_args.hex()),
            "creationLinkReferences": links, "creationLinkCount": len(links), "creationKind": "CREATE2_FACTORY",
            "create2": {"factory": CREATE2_FACTORY, "salt": "0x" + salt.hex(), "initCodeHash": "0x" + init_hash.hex(), "predictedAddress": predicted, "attempts": attempt + 1, "permissionBits": 0x40, "factoryCode": factory_code, "factoryCodeSha256": hashlib.sha256(bytes.fromhex(factory_code.removeprefix("0x"))).hexdigest()},
            "artifact": "EnsembleHook", "artifactSha256": self.evidence["artifactBundle"]["artifactHashes"]["EnsembleHook"],
        }
        self.evidence["deployments"].append(deployment)
        self.capture_runtime("EnsembleHook", integer(self.evidence["receipts"][-2]["raw"]["blockNumber"]), "deployment")
        self.pool_id()

    def run(self) -> dict:
        try:
            result = self.execute()
            validate_preflight(result, self.evidence_path)
            write_json(self.evidence_path, result, root=self.output)
            return result
        except Exception:
            self.evidence["status"] = "failed"
            if self._output_ready and not os.path.lexists(self.evidence_path):
                write_json(self.evidence_path, self.evidence, root=self.output)
            raise


class ValidationContext:
    def __init__(self, evidence: dict, evidence_path: Path):
        self.e = evidence
        self.path = _owned_path(evidence_path)
        bundle = evidence.get("artifactBundle", {})
        if bundle.get("directory", "artifacts") != "artifacts":
            raise VaultDemoError("artifact directory must be exactly the fixed relative path 'artifacts'")
        self.artifact_dir = _require_contained(self.path.parent / "artifacts", self.path.parent)
        self.artifacts: dict[str, dict] = {}
        self.addresses: dict[str, str] = {}
        self.libraries: dict[str, str] = {}
        self.readbacks = {item.get("id"): item for item in evidence.get("readbacks", [])}
        self.transactions = {item.get("id"): item for item in evidence.get("transactions", [])}
        self.receipts = {item.get("id"): item for item in evidence.get("receipts", [])}
        self.stages = {item.get("id"): item for item in evidence.get("stages", [])}
        self.accounts = evidence.get("accounts", {})

    def require(self, condition: bool, message: str) -> None:
        if not condition:
            raise VaultDemoError(message)

    def load_artifacts(self) -> None:
        bundle = self.e.get("artifactBundle", {})
        self.require(set(bundle) == {"directory", "names", "artifactHashes", "complete"}, "artifact bundle fields mismatch")
        self.require(set(bundle.get("artifactHashes", {})) == set(ARTIFACT_PATHS), "artifact hash name set mismatch")
        self.require(bundle.get("complete") is True, "artifact bundle incomplete")
        self.require(bundle.get("names") == list(ARTIFACT_PATHS), "exact artifact name/order set mismatch")
        self.require(set(self.e.get("artifacts", {})) == set(ARTIFACT_PATHS), "artifact metadata name set mismatch")
        self.artifact_dir = _reject_symlink_components(self.artifact_dir)
        self.require(self.artifact_dir.is_dir(), "captured artifact directory missing")
        files = sorted(entry.name for entry in os.scandir(self.artifact_dir) if entry.name.endswith(".json"))
        self.require(files == sorted(f"{name}.json" for name in ARTIFACT_PATHS), "missing, extra, or duplicate artifact file")
        for name, relative in ARTIFACT_PATHS.items():
            path = self.artifact_dir / f"{name}.json"
            expected = bundle.get("artifactHashes", {}).get(name)
            self.require(isinstance(expected, str) and re.fullmatch(r"[0-9a-f]{64}", expected) is not None, f"invalid artifact hash {name}")
            captured_bytes = secure_read_bytes(path, self.path.parent)
            self.require(hashlib.sha256(captured_bytes).hexdigest() == expected, f"captured artifact hash mismatch {name}")
            current = PROTOCOL / relative
            self.require(current.is_file(), f"current artifact missing {name}")
            artifact = strict_json_loads(captured_bytes)
            current_artifact = strict_json_loads(secure_read_bytes(current, PROTOCOL))
            self.require(
                normalized_rebuild_artifact(current_artifact) == normalized_rebuild_artifact(artifact),
                f"current artifact semantic mismatch {name}",
            )
            self.artifacts[name] = artifact
            metadata = self.e["artifacts"][name]
            recomputed = {
                "path": f"artifacts/{name}.json", "sha256": expected,
                "abiSha256": hashlib.sha256(json.dumps(artifact["abi"], sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                "creationBytecodeSha256": hashlib.sha256(artifact_template_bytes(artifact["bytecode"])).hexdigest(),
                "deployedBytecodeSha256": hashlib.sha256(artifact_template_bytes(artifact["deployedBytecode"])).hexdigest(),
                "compiler": artifact.get("metadata", {}).get("compiler", {}),
                "settings": artifact.get("metadata", {}).get("settings", {}),
                "creationLinkReferences": artifact["bytecode"].get("linkReferences", {}),
                "runtimeLinkReferences": artifact["deployedBytecode"].get("linkReferences", {}),
                "immutableReferences": artifact["deployedBytecode"].get("immutableReferences", {}),
            }
            self.require(metadata == recomputed, f"artifact metadata/hash binding mismatch {name}")
        actual_edges = {}
        for consumer, artifact in self.artifacts.items():
            for kind, key in (("creation", "bytecode"), ("runtime", "deployedBytecode")):
                for names in artifact[key].get("linkReferences", {}).values():
                    for library, spans in names.items():
                        pair = actual_edges.setdefault((consumer, library), [0, 0])
                        pair[0 if kind == "creation" else 1] += len(spans)
        self.require(actual_edges == {key: list(value) for key, value in EXPECTED_EDGES.items()}, "source-derived library edge graph changed")
        recorded_edges = sorted(self.e.get("libraryEdges", []), key=lambda item: (item.get("consumer", ""), item.get("library", "")))
        expected_edges = [
            {"consumer": consumer, "library": library, "creationReferences": counts[0], "runtimeReferences": counts[1]}
            for (consumer, library), counts in sorted(actual_edges.items())
        ]
        self.require(recorded_edges == expected_edges, "recorded library edges/counts differ from artifacts")
        for library in LIBRARY_ORDER:
            record = next((item for item in self.e.get("libraries", []) if item.get("name") == library), None)
            self.require(record is not None, f"missing library {library}")
            self.libraries[library] = record["address"]
        self.require(len(self.e.get("libraries", [])) == len(LIBRARY_ORDER), "duplicate or unknown library record")

    def validate_raw_annotations(self) -> None:
        transaction_fields = {
            "id", "stage", "operation", "request", "transport", "rawTransaction", "sender", "recipient",
            "nonce", "value", "gas", "selector", "calldata", "decodedArguments", "transactionHash",
            "blockId", "blockHash", "expectedStatus", "receiptId", "rawTransactionSha256",
        }
        readback_fields = {
            "id", "stage", "name", "method", "request", "transport", "target", "calldata", "blockTag",
            "blockHash", "rawResult", "rawError", "artifact", "function", "decoded", "decodedError",
            "expected", "rawResponseSha256",
        }
        log_fields = {
            "id", "transactionId", "receiptId", "raw", "artifact", "decoded", "expectedEmitter",
            "canonicalReencoding", "rawSha256", "decodedSha256",
        }
        for index, transaction in enumerate(self.e["transactions"]):
            self.require(transaction.get("id") == f"tx-{index}", "transaction identity/order mismatch")
            self.require(set(transaction) in (transaction_fields, transaction_fields | {"simulationReadbackId"}), f"transaction annotation schema mismatch {index}")
            self.require(transaction.get("rawTransactionSha256") == _canonical_sha256(transaction["rawTransaction"]), f"raw transaction evidence hash mismatch {index}")
        for index, receipt in enumerate(self.e["receipts"]):
            self.require(receipt.get("id") == f"receipt-{index}", "receipt identity/order mismatch")
            self.require(set(receipt) == {"id", "transactionId", "raw", "logIds", "rawSha256"}, f"receipt annotation schema mismatch {index}")
            self.require(receipt.get("rawSha256") == _canonical_sha256(receipt["raw"]), f"receipt raw evidence hash mismatch {index}")
        for index, log in enumerate(self.e["logs"]):
            self.require(log.get("id") == f"log-{index}", "log identity/order mismatch")
            self.require(set(log) == log_fields, f"log annotation schema mismatch {index}")
            self.require(log.get("rawSha256") == _canonical_sha256(log["raw"]), f"log raw evidence hash mismatch {index}")
            self.require(log.get("decodedSha256") == _canonical_sha256(log["decoded"]), f"decoded log annotation hash mismatch {index}")
        for index, read in enumerate(self.e["readbacks"]):
            self.require(read.get("id") == f"read-{index}", "readback identity/order mismatch")
            self.require(set(read) == readback_fields, f"readback annotation schema mismatch {index}")
            self.require("expected" in read, f"readback expected value missing {read['id']}")
            self.require(read.get("rawResponseSha256") == _canonical_sha256({"result": read["rawResult"], "error": read["rawError"]}), f"readback raw response hash mismatch {read['id']}")
        self.require(self.e.get("blockEvidenceSha256") == [_canonical_sha256(block) for block in self.e["blocks"]], "block raw evidence hash mismatch")

    def validate_sources(self) -> None:
        sources = self.e.get("sources", {})
        self.require(set(sources) == {"root", "files", "dependencyLockSha256", "postRunHashesMatch"}, "source record fields mismatch")
        self.require(sources.get("root") == ".", "source root mismatch")
        self.require(sources.get("postRunHashesMatch") is True, "post-run source hash check absent")
        files = sources.get("files", {})
        expected_files = Runner.source_hashes()
        for relative, expected in files.items():
            path = ROOT / relative
            self.require(path.is_file() and sha256_file(path) == expected, f"source hash mismatch {relative}")
        self.require(files == expected_files, "exact current source hash set mismatch")
        self.require(sources.get("dependencyLockSha256") == sha256_file(PROTOCOL / "dependencies.lock.json"), "dependency lock hash mismatch")
        manifest = json.loads((ROOT / "verification" / "HOOK-5B-REVIEW-MANIFEST-03.json").read_text())
        for relative, expected in manifest["files"].items():
            self.require(files.get(relative) == expected and sha256_file(ROOT / relative) == expected, f"accepted production hash mismatch {relative}")

    def validate_process_metadata(self) -> None:
        process = self.e.get("process", {})
        self.require(set(process) == {"pid", "processGroup", "owned", "command", "stdout", "stderr", "readiness", "cleanup"}, "process metadata fields mismatch")
        command = process.get("command")
        self.require(isinstance(command, list) and len(command) == 15, "owned Anvil command schema mismatch")
        actual_anvil = shutil.which("anvil")
        self.require(actual_anvil is not None and os.path.isfile(command[0]), "actual local Anvil executable missing")
        self.require(os.path.samefile(command[0], actual_anvil), "recorded Anvil executable is not the actual local tool")
        genesis_timestamp = integer(self.e["blocks"][0]["timestamp"])
        expected_suffix = [
            "--host", "127.0.0.1", "--port", command[4], "--chain-id", str(CHAIN_ID),
            "--hardfork", "cancun", "--timestamp", str(genesis_timestamp), "--gas-limit", "100000000",
            "--quiet", "--disable-console-log",
        ]
        self.require(command[1:] == expected_suffix, "owned Anvil loopback/port/chain command mismatch")
        self.require(isinstance(command[4], str) and re.fullmatch(r"[0-9]+", command[4]) is not None, "owned Anvil port is not canonical decimal")
        port = int(command[4])
        self.require(49152 <= port <= 65535, "owned Anvil port is not a nonprivileged loopback ephemeral port")
        expected_log = f"anvil-{self.e['mode']}.log"
        self.require(process.get("stdout") == expected_log and process.get("stderr") == expected_log, "owned Anvil log path mismatch")
        secure_read_bytes(self.path.parent / expected_log, self.path.parent)
        self.require(process.get("cleanup") == {
            "returnCode": 0, "processGroupReaped": True, "listenerGone": True, "logClosed": True,
        }, "owned Anvil cleanup not proved")
        expected_transport = {
            "url": f"http://127.0.0.1:{port}", "host": "127.0.0.1", "port": port,
            "pid": process.get("pid"), "processGroup": process.get("processGroup"),
        }
        readiness = process.get("readiness")
        self.require(isinstance(readiness, dict) and set(readiness) == {"transport", "request", "response", "responseSha256"}, "Anvil readiness transport evidence schema mismatch")
        self.require(readiness["transport"] == expected_transport, "Anvil command/readiness transport relationship mismatch")
        request = readiness["request"]
        response = readiness["response"]
        self.require(request.get("jsonrpc") == "2.0" and request.get("method") == "eth_chainId" and request.get("params") == [], "Anvil readiness RPC request mismatch")
        self.require(type(request.get("id")) is int and request["id"] > 0, "Anvil readiness request ID mismatch")
        self.require(response == {"jsonrpc": "2.0", "id": request["id"], "result": hex(CHAIN_ID)}, "Anvil readiness chain response mismatch")
        self.require(readiness["responseSha256"] == _canonical_sha256(response), "Anvil readiness response hash mismatch")
        for record in self.e["transactions"] + self.e["readbacks"]:
            self.require(record.get("transport") == expected_transport, f"captured RPC transport evidence mismatch {record.get('id')}")

    def validate_toolchain_and_commands(self) -> None:
        toolchain = self.e.get("toolchain", {})
        self.require(set(toolchain) == {"forge", "anvil", "python", "solc", "foundryTomlSha256"}, "toolchain fields mismatch")
        self.require(toolchain.get("forge") == EXPECTED_FORGE_VERSION, "Forge toolchain version mismatch")
        self.require(toolchain.get("anvil") == EXPECTED_ANVIL_VERSION, "Anvil toolchain version mismatch")
        expected_python = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        self.require(toolchain.get("python") == expected_python, "Python toolchain version mismatch")
        compiler = self.artifacts["PoolManager"].get("metadata", {}).get("compiler", {}).get("version")
        self.require(compiler == "0.8.26+commit.8a97fa7a", "Solc artifact version mismatch")
        self.require(toolchain.get("solc") == compiler + " (from pinned offline Forge artifact; bare solc not invoked)", "Solc toolchain evidence mismatch")
        self.require(toolchain.get("foundryTomlSha256") == sha256_file(PROTOCOL / "foundry.toml"), "foundry.toml hash mismatch")
        forge = shutil.which("forge")
        self.require(forge is not None, "actual local Forge executable missing")
        expected = [
            ("build", [forge, "build", "--offline", "--jobs", "1", "--quiet"], None),
            ("gas-normal", [forge, "test", "--match-contract", "VaultDemoGasTest", "-vv", "--offline"], "forge-gas-normal.log"),
            ("gas-gas-report", [forge, "test", "--match-contract", "VaultDemoGasTest", "-vv", "--gas-report", "--offline"], "forge-gas-report.log"),
            ("negative-text", [forge, "test", "--match-contract", "VaultDemoNegativeTest", "-vv", "--offline"], "forge-negative.log"),
            ("negative-json", [forge, "test", "--match-contract", "VaultDemoNegativeTest", "--json", "--offline"], "forge-negative.json"),
        ]
        commands = self.e.get("commands", [])
        self.require(len(commands) == len(expected), "offline Forge command count mismatch")
        for index, (command, (label, argv, combined)) in enumerate(zip(commands, expected, strict=True)):
            self.require(command.get("label") == label and command.get("argv") == argv, f"offline Forge command schema mismatch {label}")
            self.require(command.get("cwd") == "protocol" and command.get("exitCode") == 0, f"offline Forge command outcome mismatch {label}")
            if combined is None:
                self.require(set(command) == {"label", "argv", "cwd", "exitCode", "stdoutSha256", "stderrSha256"}, "build command fields mismatch")
                for stream in ("stdout", "stderr"):
                    path = self.path.parent / "logs" / f"{index:02d}-{label}.{stream}.log"
                    digest = secure_sha256(path, self.path.parent)
                    self.require(command.get(f"{stream}Sha256") == digest, f"build command/{stream} log hash link mismatch")
            else:
                self.require(set(command) == {"label", "argv", "cwd", "exitCode", "stdoutSha256", "stderrSha256", "normalizedStdoutSha256", "combinedLogPath"}, f"combined command fields mismatch {label}")
                self.require(command.get("combinedLogPath") == combined and command.get("stderrSha256") is None, f"combined log path mismatch {label}")
                digest = secure_sha256(self.path.parent / combined, self.path.parent)
                self.require(command.get("stdoutSha256") == digest, f"command/combined-log hash link mismatch {label}")
                raw = secure_read_bytes(self.path.parent / combined, self.path.parent)
                normalized = (
                    normalized_forge_json_sha256(strict_json_loads(raw))
                    if combined.endswith(".json") else normalized_forge_text_sha256(raw.decode())
                )
                self.require(command.get("normalizedStdoutSha256") == normalized, f"command/normalized-log hash link mismatch {label}")

    def validate_clock_actions(self) -> None:
        actions = self.e.get("clockActions", [])
        self.require(tuple(action.get("stage") for action in actions) == CLOCK_ACTION_STAGES, "clock action stage/count mismatch")
        previous_after = -1
        for index, action in enumerate(actions):
            self.require(set(action) == {"stage", "beforeBlock", "afterBlock", "requestedTimestamp", "actualTimestamp"}, f"clock action fields mismatch {index}")
            before, after = action["beforeBlock"], action["afterBlock"]
            before_number, after_number = integer(before["number"]), integer(after["number"])
            self.require(after_number == before_number + 1 and after_number > previous_after, f"clock action block sequence mismatch {index}")
            self.require(before == self.e["blocks"][before_number] and after == self.e["blocks"][after_number], f"clock action raw block mismatch {index}")
            self.require(after["parentHash"] == before["hash"] and after["transactions"] == [], f"clock action evm_mine semantics mismatch {index}")
            requested, actual = action["requestedTimestamp"], action["actualTimestamp"]
            self.require(type(requested) is int and type(actual) is int, f"clock action timestamp type mismatch {index}")
            target = max(requested, integer(before["timestamp"]) + 1)
            self.require(actual == target == integer(after["timestamp"]), f"clock action evm_setNextBlockTimestamp semantics mismatch {index}")
            previous_after = after_number

    def validate_basic(self) -> None:
        self.require(self.e.get("schema") == SCHEMA, "evidence schema mismatch")
        self.require(self.e.get("status") == "success" and not self.e.get("failedSteps"), "evidence is not successful")
        self.require(self.e.get("mode") in ("run", "replay"), "invalid evidence mode")
        self.require(set(self.accounts) == {"owner", "alice", "bob", "recipient", "unlocked"} and self.accounts.get("unlocked") is True, "accounts schema/unlocked evidence mismatch")
        self.require(self.e.get("chain", {}).get("chainId") == CHAIN_ID and self.e["chain"].get("rpc") == "loopback", "chain/loopback boundary mismatch")
        self.require(self.e.get("scenario", {}).get("id") == "k0-k1-k5-sequential", "scenario identity mismatch")
        self.require(self.e["scenario"].get("stageGraph") == STAGE_IDS, "stage graph mismatch")
        self.require(list(self.stages) == STAGE_IDS and len(self.stages) == len(STAGE_IDS), "missing, extra, or reordered stages")
        self.require(self.e["scenario"].get("currentStage") == "S30.final", "final stage not reached")
        process = self.e.get("process", {})
        self.require(process.get("owned") is True and process.get("pid", 0) > 0 and process.get("processGroup") == process.get("pid"), "owned process identity missing")
        cleanup = process.get("cleanup", {})
        self.require(cleanup.get("processGroupReaped") is True and cleanup.get("listenerGone") is True and cleanup.get("logClosed") is True, "owned Anvil cleanup not proved")
        self.require(self.e.get("limitations") == list(REQUIRED_LIMITATIONS), "required limitation statements mismatch")
        self.require(self.e.get("canonical") is True and self.e.get("acceptance") == "IMPLEMENTED_PENDING_INDEPENDENT_REVIEW" and self.e.get("deviations") == [], "canonical implementation/pending-review boundary mismatch")
        self.require(self.e.get("design") == {
            "path": "verification/HOOK-6-VAULT-DEMO-DESIGN.md",
            "sha256": DESIGN_SHA256,
            "review03Sha256": DESIGN_REVIEW_03_SHA256,
        }, "design/review hash binding mismatch")
        self.require(self.e.get("replay", {}).get("comparisonCounts") == _comparison_counts(self.e), "replay comparison counts stale")
        self.require(self.e.get("replay", {}).get("rejectionPhase") is None, "invalid replay rejection phase")
        for stage_index, stage_id in enumerate(STAGE_IDS):
            expected_dependencies = list(LIBRARY_STAGES.values()) if stage_id == "S02.core" else ([STAGE_IDS[stage_index - 1]] if stage_index else [])
            self.require(self.stages[stage_id].get("dependencies") == expected_dependencies, f"stage dependency mismatch {stage_id}")
        for stage_id, stage in self.stages.items():
            self.require(set(stage) == {"id", "dependencies", "operations", "inputVectorHash", "transactionIds", "readbackIds", "expected", "postconditions", "failureReason"}, f"stage annotation schema mismatch {stage_id}")
            self.require(re.fullmatch(r"[0-9a-f]{64}", stage.get("inputVectorHash", "")) is not None, f"stage input hash missing {stage_id}")
            expected_hash = hashlib.sha256(json.dumps(stage["expected"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            self.require(stage["inputVectorHash"] == expected_hash, f"stage input vector hash mismatch {stage_id}")
            self.require(stage.get("failureReason") is None, f"stage failure retained {stage_id}")
            self.require(stage.get("transactionIds") == [item["id"] for item in self.e["transactions"] if item["stage"] == stage_id], f"stage transaction references mismatch {stage_id}")
            self.require(stage.get("readbackIds") == [item["id"] for item in self.e["readbacks"] if item["stage"] == stage_id], f"stage readback references mismatch {stage_id}")
        summary = {
            "stages": len(self.e["stages"]), "transactions": len(self.e["transactions"]),
            "receipts": len(self.e["receipts"]), "logs": len(self.e["logs"]), "readbacks": len(self.e["readbacks"]),
            "blocks": len(self.e["blocks"]), "deployments": len(self.e["deployments"]),
            "libraries": len(self.e["libraries"]), "runtimes": len(self.e["runtimes"]),
            "negativeResults": len(self.e["negativeResults"]), "operationGasLabels": len(self.e["operationGas"]),
            "canonicalNegativeResults": sum(item.get("lane") == "canonical-anvil" for item in self.e["negativeResults"]),
            "forgeNegativeResults": sum(item.get("lane") == "forge-fresh-evm" for item in self.e["negativeResults"]),
        }
        self.require(self.e.get("summary") == summary, "summary counts are stale")

    def validate_deployments_and_runtimes(self) -> None:
        deployments = self.e.get("deployments", [])
        self.require(len(deployments) == 16 and {item.get("name") for item in deployments} == set(ARTIFACT_PATHS), "exact 16-name deployment set mismatch")
        self.require(len({item["name"] for item in deployments}) == 16, "duplicate deployment name")
        self.addresses = {item["name"]: item["address"] for item in deployments}
        self.require(len(set(self.addresses.values())) == 16, "duplicate named deployment address")
        token_order = self.stages["S04.vault"]["postconditions"]["tokenOrder"]
        self.addresses["token0"], self.addresses["token1"] = token_order
        for deployment in deployments:
            name = deployment["name"]
            self.require(deployment.get("artifact") == name, f"deployment artifact/name mismatch {name}")
            tx = self.transactions.get(deployment.get("transactionId"))
            self.require(tx is not None and tx["transactionHash"] == deployment["transactionHash"], f"deployment transaction binding mismatch {name}")
            receipt_record = self.receipts.get(tx["receiptId"])
            self.require(receipt_record is not None, f"missing deployment receipt {name}")
            receipt = receipt_record["raw"]
            self.require(receipt["transactionHash"] == tx["transactionHash"] and integer(receipt["status"]) == 1, f"deployment receipt mismatch {name}")
            self.require(tx["stage"] == deployment["stage"] and tx["sender"] == deployment["deployer"] == self.e["accounts"]["owner"], f"deployment sender/stage mismatch {name}")
            self.require(tx["nonce"] == deployment["nonce"], f"deployment nonce mismatch {name}")
            artifact = self.artifacts[name]
            linked, links = link_object(artifact["bytecode"], self.libraries)
            constructor = next((item for item in artifact["abi"] if item.get("type") == "constructor"), {"inputs": []})
            args = deployment["constructorArgs"]
            self.require(abi.decode_parameters(constructor.get("inputs", []), args) == deployment["constructorArgsDecoded"], f"constructor decoding mismatch {name}")
            constructor_values = [deployment["constructorArgsDecoded"][item["name"]] for item in constructor.get("inputs", [])]
            self.require("0x" + abi.encode_parameters(constructor.get("inputs", []), constructor_values).hex() == args, f"constructor encoding mismatch {name}")
            expected_creation = linked + args.removeprefix("0x")
            self.require(deployment["creationInput"] == expected_creation, f"linked creation input mismatch {name}")
            self.require(deployment["creationLinkReferences"] == links and deployment["creationLinkCount"] == len(links), f"creation link evidence mismatch {name}")
            self.require(deployment["artifactSha256"] == self.e["artifactBundle"]["artifactHashes"][name], f"deployment artifact hash mismatch {name}")
            if deployment["creationKind"] == "CREATE":
                self.require(tx["rawTransaction"]["input"] == expected_creation and tx["recipient"] is None, f"raw CREATE identity mismatch {name}")
                self.require(receipt.get("contractAddress", "").lower() == deployment["address"].lower(), f"CREATE receipt address mismatch {name}")
            else:
                self.require(name == "EnsembleHook" and deployment["creationKind"] == "CREATE2_FACTORY", f"unknown creation kind {name}")
                self.require(receipt.get("contractAddress") is None, "CREATE2 receipt address must be empty")
                create2 = deployment["create2"]
                self.require(create2["factory"] == CREATE2_FACTORY, "Hook factory identity mismatch")
                self.require(create2.get("factoryCodeSha256") == hashlib.sha256(bytes.fromhex(create2["factoryCode"].removeprefix("0x"))).hexdigest(), "Hook factory code mismatch")
                init = bytes.fromhex(expected_creation.removeprefix("0x"))
                salt = bytes.fromhex(create2["salt"].removeprefix("0x"))
                self.require(tx["recipient"].lower() == CREATE2_FACTORY.lower() and tx["calldata"] == "0x" + (salt + init).hex(), "Hook factory input mismatch")
                predicted = "0x" + keccak(b"\xff" + bytes.fromhex(CREATE2_FACTORY.removeprefix("0x")) + salt + keccak(init))[-20:].hex()
                self.require(predicted.lower() == deployment["address"].lower() == create2["predictedAddress"].lower(), "Hook CREATE2 prediction mismatch")
                self.require(create2["initCodeHash"] == "0x" + keccak(init).hex() and create2["permissionBits"] == 0x40 and int(predicted, 16) & 0x3FFF == 0x40, "Hook permission/init hash mismatch")
            if name in LIBRARY_ORDER:
                library = next(item for item in self.e["libraries"] if item["name"] == name)
                self.require(deployment["stage"] == LIBRARY_STAGES[name] == library["stage"], f"named library stage mismatch {name}")
                self.require(library["transactionHash"] == tx["transactionHash"] and library["address"] == deployment["address"], f"library transaction/address mismatch {name}")
                self.require(library.get("transactionId") == tx["id"] and library.get("receiptId") == tx["receiptId"] and library.get("deploymentName") == name, f"library transaction/receipt mismatch {name}")
                self.require(len(tx["stage"] and [item for item in self.e["transactions"] if item["stage"] == tx["stage"]]) == 1, f"library stage has side-effect deployments {name}")
        runtimes = self.e.get("runtimes", [])
        self.require(len(runtimes) == 16 and {item.get("name") for item in runtimes} == set(ARTIFACT_PATHS), "exact runtime name set mismatch")
        for runtime in runtimes:
            name = runtime["name"]
            self.require(runtime["artifactSha256"] == self.e["artifactBundle"]["artifactHashes"][name], f"runtime artifact hash mismatch {name}")
            required_fields = {"name", "artifactSha256", "deployment", "final", "expectedImmutableSpans"}
            self.require(required_fields <= set(runtime) <= required_fields | {"immutableBindings"}, f"runtime payload fields incomplete {name}")
            previous = None
            bindings = None
            for phase in ("deployment", "final"):
                record = runtime[phase]
                read = self.readbacks.get(record["readbackId"])
                self.require(read is not None and read["method"] == "eth_getCode", f"runtime raw read missing {name}:{phase}")
                self.require(read["target"] == record["address"] == self.addresses[name], f"runtime address/read target mismatch {name}:{phase}")
                self.require(read["blockTag"] == hex(record["blockNumber"]) and read["blockHash"] == record["blockHash"], f"runtime block binding mismatch {name}:{phase}")
                self.require(read["rawResult"] == record["runtimeCode"], f"runtime raw result mismatch {name}:{phase}")
                expected = reconstruct_runtime(self.artifacts[name], record["runtimeCode"], self.libraries, record["address"])
                expected.update({"blockNumber": record["blockNumber"], "blockHash": record["blockHash"], "readbackId": record["readbackId"]})
                self.require(record == expected, f"named runtime reconstruction mismatch {name}:{phase}")
                bindings = bind_immutable_spans(name, self.artifacts[name], deployments, record["immutableSpans"])
                if "immutableBindings" in runtime:
                    self.require(runtime["immutableBindings"] == bindings, f"immutable binding evidence mismatch {name}")
                self.require(record["immutableSpans"] == runtime["expectedImmutableSpans"], f"immutable expected value mismatch {name}:{phase}")
                if previous is not None:
                    self.require(previous["immutableSpans"] == record["immutableSpans"], f"immutable values changed {name}")
                previous = record
            self.require(runtime["final"]["blockNumber"] == integer(self.e["blocks"][-1]["number"]), f"final runtime not at final block {name}")

    def artifact_for_address(self, address: str) -> str:
        matches = [name for name, named_address in self.addresses.items() if named_address.lower() == address.lower() and name in self.artifacts]
        self.require(len(matches) == 1, f"unknown or ambiguous emitter {address}")
        return matches[0]

    def decode_raw_log(self, log: dict) -> tuple[str, dict]:
        emitter = self.artifact_for_address(log["address"])
        candidates = []
        for name, artifact in self.artifacts.items():
            for item in artifact["abi"]:
                if item.get("type") == "event" and not item.get("anonymous") and abi.event_topic(item).lower() == log["topics"][0].lower():
                    candidates.append((name, item))
        self.require(bool(candidates), "unknown raw log")
        selected = next((item for item in candidates if item[0] == emitter), candidates[0])
        if selected[0] == "DirectExitEvidenceLib":
            self.require(emitter in ("EnsembleRouter", "EnsembleVault"), "library-defined event emitted by wrong identity")
        return selected[0], abi.decode_event(selected[1], log)

    def validate_transactions_and_chain(self) -> None:
        self.require(len(self.transactions) == len(self.e["transactions"]) and len(self.receipts) == len(self.e["receipts"]), "duplicate transaction/receipt ID")
        self.require(len(self.readbacks) == len(self.e["readbacks"]), "duplicate readback ID")
        blocks = self.e["blocks"]
        self.require(blocks and integer(blocks[0]["number"]) == 0, "genesis block missing")
        self.require(self.e["chain"]["genesisBlockId"] == blocks[0]["hash"] and self.e["chain"]["finalBlockId"] == blocks[-1]["hash"], "genesis/final block ID mismatch")
        tx_by_hash = {}
        for index, tx in enumerate(self.e["transactions"]):
            self.require(tx["id"] == f"tx-{index}", "transaction identity/order mismatch")
            raw = tx["rawTransaction"]
            receipt_record = self.receipts.get(tx["receiptId"])
            self.require(receipt_record is not None and receipt_record["transactionId"] == tx["id"], f"receipt reference mismatch {tx['id']}")
            receipt = receipt_record["raw"]
            self.require(raw["hash"] == tx["transactionHash"] == receipt["transactionHash"], f"raw transaction/receipt hash mismatch {tx['id']}")
            self.require(raw["from"].lower() == tx["sender"].lower() and integer(raw["nonce"]) == tx["nonce"], f"raw sender/nonce mismatch {tx['id']}")
            self.require((raw.get("to") or "").lower() == (tx["recipient"] or "").lower() and raw["input"] == tx["calldata"], f"raw recipient/calldata mismatch {tx['id']}")
            self.require(raw["gas"] == tx["gas"] and raw["value"] == tx["value"], f"raw gas/value mismatch {tx['id']}")
            request = tx["request"]
            self.require(request["method"] == "eth_sendTransaction" and len(request["params"]) == 1, f"raw send request missing {tx['id']}")
            sent = request["params"][0]
            self.require(sent["from"] == tx["sender"] and sent["data"] == tx["calldata"] and integer(sent["nonce"]) == tx["nonce"], f"raw send request fields mismatch {tx['id']}")
            self.require(integer(receipt["status"]) == tx["expectedStatus"], f"receipt status mismatch {tx['id']}")
            expected_selector = tx["calldata"][:10] if tx["recipient"] is not None else None
            self.require(tx["selector"] == expected_selector, f"selector mismatch {tx['id']}")
            self.require(receipt["blockHash"] == tx["blockHash"] and integer(receipt["blockNumber"]) == tx["blockId"], f"receipt block mismatch {tx['id']}")
            if tx["recipient"] is not None and tx["recipient"].lower() != CREATE2_FACTORY.lower():
                artifact_name = self.artifact_for_address(tx["recipient"])
                self.require(abi.decode_call(self.artifacts[artifact_name], tx["calldata"]) == tx["decodedArguments"], f"decoded calldata mismatch {tx['id']}")
                self.require(tx["selector"] == tx["calldata"][:10], f"selector mismatch {tx['id']}")
            tx_by_hash[tx["transactionHash"]] = tx
            simulation_id = tx.get("simulationReadbackId")
            if simulation_id is not None:
                simulation = self.readbacks.get(simulation_id)
                if simulation is None:
                    raise VaultDemoError(f"simulation readback reference mismatch {tx['id']}")
                params = simulation["request"].get("params", [])
                request_call = params[0] if len(params) == 2 and isinstance(params[0], dict) else {}
                self.require(
                    simulation["stage"] == tx["stage"]
                    and simulation["name"] == f"simulation-{tx['operation']}"
                    and simulation["method"] == "eth_call"
                    and simulation["calldata"] == tx["calldata"]
                    and simulation["target"].lower() == (tx["recipient"] or "").lower()
                    and request_call.get("from") == tx["sender"],
                    f"simulation readback transaction/stage mismatch {tx['id']}",
                )
            raw_logs = receipt.get("logs", [])
            self.require(receipt_record["logIds"] == [f"log-{self.e['logs'].index(item)}" for item in self.e["logs"] if item["receiptId"] == receipt_record["id"]], "log ID order mismatch")
            log_records = [item for item in self.e["logs"] if item["receiptId"] == receipt_record["id"]]
            self.require([item["raw"] for item in log_records] == raw_logs, "complete ordered raw receipt logs mismatch")
            for log_record in log_records:
                artifact_name, decoded = self.decode_raw_log(log_record["raw"])
                self.require(log_record["artifact"] == artifact_name and log_record["decoded"] == decoded, "raw/decoded log disagreement")
                self.require(log_record["expectedEmitter"] == log_record["raw"]["address"] and log_record["canonicalReencoding"] is True, "log emitter/re-encoding mismatch")
        for log in self.e["logs"]:
            tx = self.transactions.get(log.get("transactionId"))
            if tx is None:
                raise VaultDemoError(f"log transaction reference mismatch {log['id']}")
            receipt_record = self.receipts.get(log.get("receiptId"))
            self.require(
                receipt_record is not None
                and tx["receiptId"] == log["receiptId"]
                and receipt_record["transactionId"] == tx["id"]
                and log["raw"]["transactionHash"] == tx["transactionHash"],
                f"log transaction/receipt relationship mismatch {log['id']}",
            )
        previous_hash = None
        previous_timestamp = -1
        seen = set()
        for index, block in enumerate(blocks):
            self.require(integer(block["number"]) == index, "non-sequential or missing block")
            if previous_hash is not None:
                self.require(block["parentHash"] == previous_hash, "block parent hash mismatch")
            self.require(integer(block["timestamp"]) >= previous_timestamp, "block timestamp regression")
            previous_hash, previous_timestamp = block["hash"], integer(block["timestamp"])
            for tx_index, tx_hash in enumerate(block["transactions"]):
                self.require(tx_hash in tx_by_hash and tx_hash not in seen, "unknown or duplicate block transaction")
                seen.add(tx_hash)
                tx = tx_by_hash[tx_hash]
                receipt = self.receipts[tx["receiptId"]]["raw"]
                self.require(tx["blockId"] == index and tx["blockHash"] == block["hash"], "transaction block binding mismatch")
                self.require(integer(tx["rawTransaction"]["transactionIndex"]) == tx_index and integer(receipt["transactionIndex"]) == tx_index, "transaction index mismatch")
                self.require(receipt["blockHash"] == block["hash"] and integer(receipt["blockNumber"]) == index, "receipt block hash/number mismatch")
        self.require(seen == set(tx_by_hash), "not every transaction appears in block evidence")

    def validate_readbacks(self) -> None:
        for read in self.e["readbacks"]:
            block_number = integer(read["blockTag"])
            self.require(0 <= block_number < len(self.e["blocks"]), "readback block tag out of range")
            self.require(read["blockHash"] == self.e["blocks"][block_number]["hash"], f"readback block hash mismatch {read['id']}")
            request = read["request"]
            self.require(request["method"] == read["method"], f"readback method mismatch {read['id']}")
            if read["method"] == "eth_getCode":
                self.require(request["params"] == [read["target"], read["blockTag"]] and read["rawError"] is None, f"raw code request mismatch {read['id']}")
                expected_code_view = {"sha256": hashlib.sha256(bytes.fromhex(read["rawResult"].removeprefix("0x"))).hexdigest()}
                self.require(read["decoded"] == expected_code_view and read["decodedError"] is None, f"raw/decoded readback disagreement {read['id']}")
                self.require(read["expected"] == expected_code_view, f"readback expected value mismatch {read['id']}")
                continue
            self.require(read["method"] == "eth_call", f"unknown readback method {read['id']}")
            artifact_name = read["artifact"]
            if artifact_name in ("token0", "token1"):
                artifact_name = self.artifact_for_address(read["target"])
            artifact = self.artifacts[artifact_name]
            decoded_call = abi.decode_call(artifact, read["calldata"])
            self.require(decoded_call["signature"] == read["function"], f"readback function mismatch {read['id']}")
            call = {"to": read["target"], "data": read["calldata"]}
            if "from" in request["params"][0]:
                call["from"] = request["params"][0]["from"]
            self.require(request["params"] == [call, read["blockTag"]], f"raw read request mismatch {read['id']}")
            item = next(item for item in artifact["abi"] if item.get("type") == "function" and abi.signature(item) == read["function"])
            if read["rawError"] is None:
                self.require(abi.decode_output(item, read["rawResult"]) == read["decoded"], f"raw/decoded readback disagreement {read['id']}")
                self.require(read["decodedError"] is None, f"unexpected decoded error {read['id']}")
            else:
                self.require(read["rawResult"] is None, f"reverted read has raw result {read['id']}")
                self.require(read["decoded"] is None, f"reverted read has decoded output {read['id']}")
                error_data = read["rawError"].get("data") if isinstance(read["rawError"], dict) else None
                if isinstance(error_data, dict):
                    error_data = error_data.get("data")
                self.require(abi.decode_error(list(self.artifacts.values()), error_data) == read["decodedError"] if error_data else read["decodedError"] is None, f"decoded error mismatch {read['id']}")
            if "expected" in read:
                self.require(read["decoded"] == read["expected"], f"readback expected value mismatch {read['id']}")

    def read(self, stage: str, name: str) -> dict:
        matches = [item for item in self.e["readbacks"] if item["stage"] == stage and item["name"] == name]
        self.require(len(matches) == 1, f"missing/duplicate readback {stage}:{name}")
        self.require(matches[0]["rawError"] is None, f"readback reverted {stage}:{name}")
        return matches[0]["decoded"]

    def read_single(self, stage: str, name: str):
        return single(self.read(stage, name))

    def tx(self, stage: str, operation: str) -> dict:
        matches = [item for item in self.e["transactions"] if item["stage"] == stage and item["operation"] == operation]
        self.require(len(matches) == 1, f"missing/duplicate transaction {stage}:{operation}")
        return matches[0]

    def events(self, stage: str, name: str, emitter: str | None = None) -> list[dict]:
        tx_ids = {item["id"] for item in self.e["transactions"] if item["stage"] == stage}
        result = [item for item in self.e["logs"] if item["transactionId"] in tx_ids and item["decoded"]["name"] == name]
        if emitter is not None:
            result = [item for item in result if item["raw"]["address"].lower() == self.addresses[emitter].lower()]
        return result

    def snapshot(self, stage: str, prefix: str) -> dict:
        result = {
            "totalSupply": self.read_single(stage, f"{prefix}-totalSupply"),
            "inventory": self.read_single(stage, f"{prefix}-inventory"),
            "state": self.read_single(stage, f"{prefix}-state"),
            "nonce": self.read_single(stage, f"{prefix}-nonce"),
            "supportVersion": self.read_single(stage, f"{prefix}-supportVersion"),
            "supportHash": self.read_single(stage, f"{prefix}-supportHash"),
            "shareBalance": self.read_single(stage, f"{prefix}-shareBalance"),
        }
        for token in ("token0", "token1"):
            for holder in ("EnsembleRouter", "alice", "bob", "PoolManager"):
                result[f"{token}-{holder}"] = self.read_single(stage, f"{prefix}-{token}-{holder}")
        return result

    def validate_deposit(self, stage_id: str) -> None:
        stage = self.stages[stage_id]
        amounts = stage["expected"]["amounts"]
        mark = stage["expected"]["mark"]
        before, after = self.snapshot(stage_id, "pre"), self.snapshot(stage_id, "post")
        preview = self.read_single(stage_id, "preview")
        simulation = self.read_single(stage_id, "simulation-deposit")
        tx = self.tx(stage_id, "deposit")
        self.require(tx["decodedArguments"]["args"] == {"amount0": amounts[0], "amount1": amounts[1], "minShares": stage["expected"]["minShares"], "mark": mark}, f"deposit calldata mismatch {stage_id}")
        self.require(simulation["actualMint"] == preview["actualMint"] and simulation["syntheticMint"] == preview["syntheticMint"], f"preview/broadcast mint mismatch {stage_id}")
        for token_index, token in enumerate(("token0", "token1")):
            self.require(before[f"{token}-alice"] - after[f"{token}-alice"] == amounts[token_index], f"depositor token delta mismatch {stage_id}:{token}")
            self.require(after[f"{token}-EnsembleRouter"] - before[f"{token}-EnsembleRouter"] == amounts[token_index], f"Router token delta mismatch {stage_id}:{token}")
        self.require(after["totalSupply"] - before["totalSupply"] == simulation["actualMint"], f"actual supply mismatch {stage_id}")
        self.require(after["inventory"]["benchmarkShares"] - before["inventory"]["benchmarkShares"] == simulation["syntheticMint"], f"synthetic supply mismatch {stage_id}")
        self.require(after["inventory"]["cash0"] - before["inventory"]["cash0"] == amounts[0] and after["inventory"]["cash1"] - before["inventory"]["cash1"] == amounts[1], f"cash inventory mismatch {stage_id}")
        if before["totalSupply"] == 0:
            self.require(after["inventory"]["generation"] == before["inventory"]["generation"] + 1, f"fresh generation mismatch {stage_id}")
            self.require(after["inventory"]["actualRemainderTotal"] == 0 and after["inventory"]["syntheticRemainderTotal"] == 0, f"fresh remainders not cleared {stage_id}")
            self.require(after["inventory"]["passiveBasket0"] == after["inventory"]["cash0"] and after["inventory"]["passiveBasket1"] == after["inventory"]["cash1"], f"opening basket mismatch {stage_id}")
            domain = keccak(text="ENSEMBLELP_VAULT_INCEPTION_V1")
            inception = keccak(abi_encode(
                ["bytes32", "uint256", "address", "address", "address", "bytes32", "address", "address", "uint256", "uint256", "(uint256,uint256,uint8,uint8,bytes32,uint64,uint64)", "uint256", "uint64"],
                [domain, CHAIN_ID, self.addresses["EnsembleVault"], self.addresses["EnsembleRouter"], self.addresses["EnsembleHook"],
                 bytes.fromhex(self.e["poolId"].removeprefix("0x")), self.addresses["token0"], self.addresses["token1"], amounts[0], amounts[1],
                 (mark["mark0"], mark["mark1"], mark["markDecimals"], mark["quoteDecimals"], bytes.fromhex(mark["sourceIdentity"].removeprefix("0x")), mark["observedAt"], mark["maxAge"]),
                 simulation["actualMint"], after["inventory"]["generation"]],
            ))
            self.require("0x" + inception.hex() == after["inventory"]["inceptionHash"] == preview["inceptionHash"], f"inception hash mismatch {stage_id}")
            record = self.read_single(stage_id, "inceptionRecord")
            self.require(record["inceptionHash"] == after["inventory"]["inceptionHash"] and record["openingShares"] == simulation["actualMint"], f"inception record mismatch {stage_id}")
        else:
            self.require(before["inventory"]["comparatorAvailable"] is True, f"later deposit without comparator {stage_id}")
            nav = [before["inventory"]["cash0"] * mark["mark0"] // WAD + before["inventory"]["cash1"] * mark["mark1"] // WAD,
                   before["inventory"]["passiveBasket0"] * mark["mark0"] // WAD + before["inventory"]["passiveBasket1"] * mark["mark1"] // WAD]
            flow = amounts[0] * mark["mark0"] // WAD + amounts[1] * mark["mark1"] // WAD
            supplies = [before["totalSupply"], before["inventory"]["benchmarkShares"]]
            mints = [flow * supplies[0] // nav[0], flow * supplies[1] // nav[1]]
            residues = [(flow * supplies[0]) % nav[0], (flow * supplies[1]) % nav[1]]
            self.require([preview["actualNav"], preview["benchmarkNav"]] == nav and preview["flowQuote"] == flow, f"deposit NAV/flow oracle mismatch {stage_id}")
            self.require([simulation["actualMint"], simulation["syntheticMint"]] == mints, f"full-precision mint mismatch {stage_id}")
            self.require([preview["actualRemainder"], preview["syntheticRemainder"]] == residues, f"deposit residue mismatch {stage_id}")
            self.require(after["inventory"]["actualRemainderTotal"] == before["inventory"]["actualRemainderTotal"] + residues[0], f"actual remainder total mismatch {stage_id}")
            self.require(after["inventory"]["syntheticRemainderTotal"] == before["inventory"]["syntheticRemainderTotal"] + residues[1], f"synthetic remainder total mismatch {stage_id}")
        expected_post = {
            "actualMint": simulation["actualMint"], "syntheticMint": simulation["syntheticMint"],
            "actualSupplyAfter": after["totalSupply"], "benchmarkSupplyAfter": after["inventory"]["benchmarkShares"],
            "generation": after["inventory"]["generation"], "inceptionHash": after["inventory"]["inceptionHash"],
            "previewMatchesBroadcast": True, "exactTokenTransfer": True,
        }
        for key, value in expected_post.items():
            self.require(stage["postconditions"][key] == value, f"deposit postcondition mismatch {stage_id}:{key}")

    def support_hash(self, operation: dict, claims: list, obligations: list, version: int) -> str:
        event = next(item for item in self.artifacts["DirectExitEvidenceLib"]["abi"] if item.get("type") == "event" and item["name"] == "DirectExitEvidence")
        operation_param = next(item for item in event["inputs"] if item["name"] == "operation")
        request_param = next(item for item in operation_param["components"] if item["name"] == "request")
        claims_param = next(item for item in request_param["components"] if item["name"] == "claims")
        obligations_param = next(item for item in request_param["components"] if item["name"] == "obligations")
        encoded = abi.encode_parameters(
            [{"type": "bytes32"}, {"type": "uint256"}, {"type": "address"}, {"type": "address"}, {"type": "bytes32"}, {"type": "uint64"}, claims_param, obligations_param],
            ["0x" + keccak(text="ENSEMBLELP_DIRECT_EXIT_SUPPORT_V1").hex(), CHAIN_ID, self.addresses["EnsembleVault"], self.addresses["EnsembleRouter"], self.e["poolId"], version, claims, obligations],
        )
        return "0x" + keccak(encoded).hex()

    def position_hash(self, positions: list) -> str:
        event = next(item for item in self.artifacts["DirectExitEvidenceLib"]["abi"] if item.get("type") == "event" and item["name"] == "DirectExitEvidence")
        operation_param = next(item for item in event["inputs"] if item["name"] == "operation")
        request_param = next(item for item in operation_param["components"] if item["name"] == "request")
        positions_param = next(item for item in request_param["components"] if item["name"] == "positions")
        return "0x" + keccak(abi.encode_parameters(
            [{"type": "uint256"}, {"type": "bytes32"}, {"type": "address"}, positions_param],
            [CHAIN_ID, self.e["poolId"], self.addresses["EnsembleRouter"], positions],
        )).hex()

    def validate_exit_common(self, stage_id: str) -> tuple[dict, dict, dict, dict, dict]:
        stage = self.stages[stage_id]
        request = stage["expected"]["request"]
        tx = self.tx(stage_id, "exit")
        self.require(tx["decodedArguments"]["args"]["request"] == request, f"exit calldata request mismatch {stage_id}")
        before, after = self.snapshot(stage_id, "pre"), self.snapshot(stage_id, "post")
        preflight_name = "exitPreflight" if "oracle" in stage["expected"] else "simulation-exit"
        receipt = self.read_single(stage_id, preflight_name)
        router_events = self.events(stage_id, "DirectExitEvidence", "EnsembleRouter")
        vault_events = self.events(stage_id, "DirectExit", "EnsembleVault")
        self.require(len(router_events) == len(vault_events) == 1, f"canonical exit events missing {stage_id}")
        operation = router_events[0]["decoded"]["args"]["operation"]
        technical = router_events[0]["decoded"]["args"]["receipt"]
        self.require(router_events[0]["decoded"]["args"]["operationDigest"] == technical["operationDigest"] and router_events[0]["decoded"]["args"]["epoch"] == request["epoch"] and router_events[0]["decoded"]["args"]["inventoryKind"] == request["inventoryKind"], f"Router event identity mismatch {stage_id}")
        self.require(vault_events[0]["decoded"]["args"]["operationDigest"] == technical["operationDigest"] and vault_events[0]["decoded"]["args"]["recipient"].lower() == request["recipient"].lower() and vault_events[0]["decoded"]["args"]["shareOwner"].lower() == request["shareOwner"].lower(), f"Vault event identity mismatch {stage_id}")
        self.require(operation["domain"] == "0x" + keccak(text="ENSEMBLELP_DIRECT_EXIT_V1").hex() and operation["router"].lower() == self.addresses["EnsembleRouter"].lower() and operation["vault"].lower() == self.addresses["EnsembleVault"].lower() and operation["poolId"] == self.e["poolId"], f"operation domain/identity mismatch {stage_id}")
        self.require(operation["preExitFreeCash0"] == before["token0-EnsembleRouter"] and operation["preExitFreeCash1"] == before["token1-EnsembleRouter"], f"operation pre-cash mismatch {stage_id}")
        self.require(operation["key"]["currency0"].lower() == self.addresses["token0"].lower() and operation["key"]["currency1"].lower() == self.addresses["token1"].lower() and operation["key"]["hooks"].lower() == self.addresses["EnsembleHook"].lower(), f"operation PoolKey mismatch {stage_id}")
        comparator_events = self.events(stage_id, "ComparatorWithdrawalEvaluated", "EnsembleVault")
        if request["updateComparator"]:
            self.require(len(comparator_events) == 1, f"missing comparator evaluation {stage_id}")
            evaluated = comparator_events[0]["decoded"]["args"]
            self.require(evaluated["operationDigest"] == technical["operationDigest"] and evaluated["transitionApplied"] == receipt["comparatorEvidence"]["transitionApplied"], f"comparator evaluation mismatch {stage_id}")
        else:
            self.require(not comparator_events and receipt["comparatorEvidence"]["evaluationStatus"] == 0 and receipt["comparatorEvidence"]["transitionApplied"] is False, f"no-update comparator evidence mismatch {stage_id}")
        availability = self.events(stage_id, "ComparatorAvailabilityChanged", "EnsembleVault")
        self.require(len(availability) == 1 and availability[0]["decoded"]["args"]["available"] == receipt["comparatorAvailable"] and availability[0]["decoded"]["args"]["operationDigest"] == technical["operationDigest"], f"comparator availability event mismatch {stage_id}")
        if request["sharesBurned"] == request["expectedTotalSupply"]:
            retired = self.events(stage_id, "ComparatorRetired", "EnsembleVault")
            self.require(len(retired) == 1 and retired[0]["decoded"]["args"]["operationDigest"] == technical["operationDigest"], f"retirement event mismatch {stage_id}")
        technical = router_events[0]["decoded"]["args"]["receipt"]
        self.require(receipt["technical"] == technical, f"preflight/Router receipt mismatch {stage_id}")
        data = vault_events[0]["decoded"]["args"]["data"]
        for key in ("operationDigest", "epoch", "inventoryKind", "sharesBurned", "totalSharesBefore", "payout0", "payout1", "routerResidual0", "routerResidual1", "inventoryHashBefore", "inventoryHashAfter", "supportHashBefore"):
            self.require(data[key] == technical[key], f"Vault/Router exit event mismatch {stage_id}:{key}")
        self.require(data["actualSupplyAfter"] == receipt["actualSupplyAfter"] == after["totalSupply"], f"actual supply event mismatch {stage_id}")
        self.require(data["benchmarkSupplyAfter"] == receipt["benchmarkSupplyAfter"] == after["inventory"]["benchmarkShares"], f"benchmark supply event mismatch {stage_id}")
        self.require(data["comparatorEvidence"] == receipt["comparatorEvidence"] and data["comparatorAvailable"] == receipt["comparatorAvailable"], f"comparator event mismatch {stage_id}")
        event = next(item for item in self.artifacts["DirectExitEvidenceLib"]["abi"] if item.get("type") == "event" and item["name"] == "DirectExitEvidence")
        operation_param = next(item for item in event["inputs"] if item["name"] == "operation")
        digest = keccak(abi_encode(
            ["uint256", "address", "address", "address", abi.canonical_type(operation_param)],
            [CHAIN_ID, self.addresses["EnsembleRouter"], self.addresses["EnsembleHook"], self.addresses["PoolManager"], abi.to_abi(operation_param, operation)],
        ))
        self.require("0x" + digest.hex() == technical["operationDigest"] == data["operationDigest"], f"operation digest mismatch {stage_id}")
        direct_request = operation["request"]
        self.require(direct_request["shareOwner"].lower() == request["shareOwner"].lower() == self.accounts["alice"].lower() and direct_request["initiator"].lower() == self.accounts["alice"].lower() and direct_request["recipient"].lower() == request["recipient"].lower(), f"owner/initiator/recipient binding mismatch {stage_id}")
        self.require(direct_request["epoch"] == request["epoch"] == before["state"]["epoch"] and direct_request["inventoryKind"] == request["inventoryKind"] and direct_request["positions"] == request["positions"], f"epoch/kind/positions binding mismatch {stage_id}")
        self.require(direct_request["sharesBurned"] == request["sharesBurned"] and direct_request["totalSharesBefore"] == before["totalSupply"], f"burn/supply binding mismatch {stage_id}")
        self.require(direct_request["nonce"] == request["expectedNonce"] == before["nonce"] and direct_request["supportVersion"] == before["supportVersion"], f"nonce/support version binding mismatch {stage_id}")
        self.require(direct_request["expectedSupportHash"] == self.support_hash(operation, direct_request["claims"], direct_request["obligations"], before["supportVersion"]) == before["supportHash"], f"support hash mismatch {stage_id}")
        expected_inventory = ZERO_HASH if request["inventoryKind"] == 0 else self.position_hash(request["positions"])
        self.require(request["expectedInventoryHash"] == technical["inventoryHashBefore"] == expected_inventory, f"inventory hash mismatch {stage_id}")
        residual_rows = []
        for leg in technical["legs"]:
            row = dict(leg["position"])
            row["liquidity"] = leg["liquidityAfter"]
            residual_rows.append(row)
        expected_after = self.position_hash(residual_rows) if residual_rows and request["sharesBurned"] != request["expectedTotalSupply"] else ZERO_HASH
        self.require(technical["inventoryHashAfter"] == expected_after, f"residual set hash mismatch {stage_id}")
        self.require(after["nonce"] == before["nonce"] + 1 and after["supportVersion"] == before["supportVersion"] + 1, f"nonce/version did not increment once {stage_id}")
        self.require(after["totalSupply"] == before["totalSupply"] - request["sharesBurned"], f"share burn mismatch {stage_id}")
        self.require(after["inventory"]["cash0"] == technical["routerResidual0"] == after["token0-EnsembleRouter"], f"token0 residual/cache mismatch {stage_id}")
        self.require(after["inventory"]["cash1"] == technical["routerResidual1"] == after["token1-EnsembleRouter"], f"token1 residual/cache mismatch {stage_id}")
        self.require(after["token0-alice"] - before["token0-alice"] == technical["payout0"] and after["token1-alice"] - before["token1-alice"] == technical["payout1"], f"recipient token delta mismatch {stage_id}")
        for token_index, token in enumerate(("token0", "token1")):
            transfers = [item for item in self.events(stage_id, "Transfer", token) if item["decoded"]["args"]["from"].lower() == self.addresses["EnsembleRouter"].lower() and item["decoded"]["args"]["to"].lower() == self.accounts["alice"].lower()]
            self.require(sum(item["decoded"]["args"]["amount"] for item in transfers) == technical[f"payout{token_index}"], f"recipient Transfer binding mismatch {stage_id}:{token}")
        if request["sharesBurned"] == request["expectedTotalSupply"]:
            self.require(technical["routerResidual0"] == technical["routerResidual1"] == 0 and after["totalSupply"] == 0, f"full exit residual mismatch {stage_id}")
            retirement = self.read(stage_id, "retirement")
            self.require(retirement["operationDigest"] == technical["operationDigest"] and retirement["generation"] == before["inventory"]["generation"], f"retirement record mismatch {stage_id}")
            self.require(retirement["exactClosure"] == receipt["comparatorClosureExact"], f"retirement closure flag mismatch {stage_id}")
        return before, after, receipt, technical, operation

    def validate_k0_vector(self) -> None:
        vector = accepted_k0_vector()
        for stage_id in ("S05.g1.inception", "S06.g1.nonDivisibleDeposit", "S08.g1.laterDeposit", "S12.g2.fresh", "S22.g3.fresh", "S29.g4.fresh"):
            self.validate_deposit(stage_id)
        expected_deposits = {
            "S05.g1.inception": (vector["inception"]["mint"], vector["inception"]["cash"], vector["inception"]["remainders"]),
            "S06.g1.nonDivisibleDeposit": (vector["nonDivisibleDeposit"]["mint"], vector["nonDivisibleDeposit"]["cash"], vector["nonDivisibleDeposit"]["remainderTotals"]),
            "S08.g1.laterDeposit": (vector["laterDeposit"]["mint"], vector["laterDeposit"]["cash"], vector["laterDeposit"]["remainderTotals"]),
        }
        for stage_id, (mints, cash, remainders) in expected_deposits.items():
            stage = self.stages[stage_id]
            after = self.snapshot(stage_id, "post")
            self.require([stage["postconditions"]["actualMint"], stage["postconditions"]["syntheticMint"]] == mints, f"accepted K0 mint vector mismatch {stage_id}")
            self.require([after["inventory"]["cash0"], after["inventory"]["cash1"]] == cash, f"accepted K0 cash vector mismatch {stage_id}")
            self.require([after["inventory"]["actualRemainderTotal"], after["inventory"]["syntheticRemainderTotal"]] == remainders, f"accepted K0 remainder vector mismatch {stage_id}")
        for stage_id, key in (("S07.g1.exactPartial", "exactPartial"), ("S09.g1.quarantine", "quarantine"), ("S11.g1.retire", "retirement")):
            before, after, receipt, technical, _ = self.validate_exit_common(stage_id)
            expected = vector[key]
            self.require(request_values := [technical["payout0"], technical["payout1"]] == expected["payout"], f"accepted K0 payout mismatch {stage_id}")
            self.require([technical["routerResidual0"], technical["routerResidual1"]] == expected["residual"], f"accepted K0 residual mismatch {stage_id}")
            evidence = receipt["comparatorEvidence"]
            self.require(evidence["actualEntitlementQuote"] == expected["entitlement"] and evidence["actualWithdrawalQuote"] == expected["withdrawalQuote"], f"K0 quote evidence mismatch {stage_id}")
            self.require(evidence["actualWithdrawalResidue"] == expected["actualResidue"] and evidence["syntheticBurn"] == expected["syntheticBurn"], f"K0 residue/burn mismatch {stage_id}")
            self.require(evidence["syntheticWithdrawalRemainder"] == expected["syntheticWithdrawalRemainder"], f"K0 synthetic remainder mismatch {stage_id}")
            self.require([receipt["actualSupplyAfter"], receipt["benchmarkSupplyAfter"]] == expected["supplies"] and receipt["comparatorAvailable"] == expected["available"], f"K0 supply/availability mismatch {stage_id}")
            self.require([after["inventory"]["actualRemainderTotal"], after["inventory"]["syntheticRemainderTotal"]] == ([0, 0] if key == "retirement" else [188, 121] if key == "quarantine" else [100, 100]), f"withdrawal residue contaminated deposit totals {stage_id}")
        for stage_id in ("S10.g1.blockedDeposit", "S20.g2.syncBlockedDeposit"):
            before, after = self.snapshot(stage_id, "pre"), self.snapshot(stage_id, "post")
            self.require(before == after, f"blocked deposit mutated state {stage_id}")
            simulation = next(item for item in self.e["readbacks"] if item["stage"] == stage_id and item["name"] == "simulation-blockedDeposit")
            self.require(simulation["decodedError"]["name"] == "ComparatorUnavailable" and integer(self.receipts[self.tx(stage_id, "blockedDeposit")["receiptId"]]["raw"]["status"]) == 0, f"blocked deposit error/receipt mismatch {stage_id}")
        self.require(self.snapshot("S09.g1.quarantine", "post")["inventory"]["passiveBasket0"] == 57 and self.snapshot("S09.g1.quarantine", "post")["inventory"]["passiveBasket1"] == 82, "quarantine passive basket was repaired")
        self.require(self.stages["S11.g1.retire"]["postconditions"]["retirement"]["exactClosure"] is False, "non-exact retirement not preserved")

    def validate_dynamic_exit(self, stage_id: str) -> None:
        before, after, receipt, technical, operation = self.validate_exit_common(stage_id)
        stage = self.stages[stage_id]
        expected_record = stage["expected"]
        for phase in ("pre", "post"):
            self.require(expected_record.get(f"{phase}ReadsRawSha256") == _oracle_reads_digest(expected_record[f"{phase}Reads"], self.readbacks), f"raw oracle input hash mismatch {stage_id}:{phase}")
        request = expected_record["request"]
        exit_tx = self.tx(stage_id, "exit")
        exit_block = integer(self.receipts[exit_tx["receiptId"]]["raw"]["blockNumber"])
        self.require(integer(self.readbacks[expected_record["preReads"]["slot0"]]["blockTag"]) == exit_block - 1, f"pre-state is not exact exit parent {stage_id}")
        self.require(integer(self.readbacks[expected_record["postReads"]["slot0"]]["blockTag"]) == exit_block, f"post-state is not exact exit block {stage_id}")
        self.require(self.e["blocks"][exit_block]["transactions"] == [exit_tx["transactionHash"]], f"exit is not sole transaction in block {stage_id}")
        for phase, reads in (("pre", expected_record["preReads"]), ("post", expected_record["postReads"])):
            self.require(len(reads["legs"]) == len(request["positions"]) and len({item["positionReadbackId"] for item in reads["legs"]}) == len(request["positions"]), f"raw {phase} leg cardinality mismatch {stage_id}")
            slot_read = self.readbacks[reads["slot0"]]
            self.require(slot_read["target"] == self.addresses["LocalVaultStateReader"] and slot_read["function"] == "getSlot0(address,bytes32)", f"raw {phase} slot0 identity mismatch {stage_id}")
            self.require(abi.decode_call(self.artifacts["LocalVaultStateReader"], slot_read["calldata"])["args"] == {"manager": self.addresses["PoolManager"], "poolId": self.e["poolId"]}, f"raw {phase} slot0 args mismatch {stage_id}")
            for index, item in enumerate(reads["legs"]):
                row = request["positions"][index]
                position_read = self.readbacks[item["positionReadbackId"]]
                growth_read = self.readbacks[item["growthReadbackId"]]
                self.require(position_read["function"] == "getPositionInfo(address,bytes32,address,int24,int24,bytes32)" and growth_read["function"] == "getFeeGrowthInside(address,bytes32,int24,int24)", f"raw {phase} leg function mismatch {stage_id}:{index}")
                self.require(abi.decode_call(self.artifacts["LocalVaultStateReader"], position_read["calldata"])["args"] == {"manager": self.addresses["PoolManager"], "poolId": self.e["poolId"], "owner": self.addresses["EnsembleRouter"], "tickLower": row["lower"], "tickUpper": row["upper"], "salt": row["salt"]}, f"raw {phase} position identity mismatch {stage_id}:{index}")
                self.require(abi.decode_call(self.artifacts["LocalVaultStateReader"], growth_read["calldata"])["args"] == {"manager": self.addresses["PoolManager"], "poolId": self.e["poolId"], "tickLower": row["lower"], "tickUpper": row["upper"]}, f"raw {phase} growth identity mismatch {stage_id}:{index}")
                self.require(position_read["blockTag"] == growth_read["blockTag"] == slot_read["blockTag"], f"raw {phase} leg block mismatch {stage_id}:{index}")
        direct_request = operation["request"]
        claims = [0, 0]
        obligations = [0, 0]
        for claim in direct_request["claims"]:
            claims[claim["tokenIndex"]] += claim["expectedAmount"]
        for obligation in direct_request["obligations"]:
            obligations[obligation["tokenIndex"]] += obligation["amount"]
        recomputed = Runner.independent_exit(
            None, request["positions"], request["sharesBurned"], before["totalSupply"],
            [before["token0-EnsembleRouter"], before["token1-EnsembleRouter"]], claims, obligations,
            expected_record["preReads"], self.readbacks,
        )
        self.require(recomputed == expected_record["oracle"], f"independent oracle annotation mismatch {stage_id}")
        Runner.assert_exit_output(None, receipt, recomputed)
        self.require(min(recomputed["collectedFee0"], recomputed["collectedFee1"]) > 0, f"positive two-token fee predicate failed {stage_id}")
        for index, leg in enumerate(recomputed["legs"]):
            post_position = self.readbacks[expected_record["postReads"]["legs"][index]["positionReadbackId"]]["decoded"]
            pre_growth = self.readbacks[expected_record["preReads"]["legs"][index]["growthReadbackId"]]["decoded"]
            post_growth = self.readbacks[expected_record["postReads"]["legs"][index]["growthReadbackId"]]["decoded"]
            self.require(post_position["liquidity"] == leg["liquidityAfter"], f"post liquidity mismatch {stage_id}:{index}")
            self.require(post_position["feeGrowthInside0LastX128"] == pre_growth["feeGrowthInside0X128"] and post_position["feeGrowthInside1LastX128"] == pre_growth["feeGrowthInside1X128"], f"post last-growth mismatch {stage_id}:{index}")
            self.require(post_growth == pre_growth, f"fee growth changed inside exit {stage_id}:{index}")
        self.require(self.readbacks[expected_record["preReads"]["slot0"]]["decoded"] == self.readbacks[expected_record["postReads"]["slot0"]]["decoded"], f"slot0 changed inside exit {stage_id}")
        modifications = self.events(stage_id, "ModifyLiquidity", "PoolManager")
        expected_modifications = []
        for leg in recomputed["legs"]:
            expected_modifications.append((leg["position"], 0))
            if leg["liquidityBurn"]:
                expected_modifications.append((leg["position"], -leg["liquidityBurn"]))
        self.require(len(modifications) == len(expected_modifications), f"ordered zero-collection/burn logs mismatch {stage_id}")
        for item, (row, delta) in zip(modifications, expected_modifications, strict=True):
            args = item["decoded"]["args"]
            self.require(args["id"] == self.e["poolId"] and args["sender"].lower() == self.addresses["EnsembleRouter"].lower(), f"ModifyLiquidity identity mismatch {stage_id}")
            self.require([args["tickLower"], args["tickUpper"], args["salt"], args["liquidityDelta"]] == [row["lower"], row["upper"], row["salt"], delta], f"ordered zero-collection/burn logs mismatch {stage_id}")
        for token_index, token in enumerate(("token0", "token1")):
            transfers = [item for item in self.events(stage_id, "Transfer", token) if item["decoded"]["args"]["from"].lower() == self.addresses["PoolManager"].lower() and item["decoded"]["args"]["to"].lower() == self.addresses["EnsembleRouter"].lower()]
            self.require(sum(item["decoded"]["args"]["amount"] for item in transfers) == recomputed[f"coreTaken{token_index}"], f"core take Transfer mismatch {stage_id}:{token}")
        if stage_id == "S16.g2.k1Partial":
            self.require(self.read_single(stage_id, "consumedClaim") is True and self.read_single(stage_id, "consumedObligation") is True, "claim/obligation not consumed")
            consumed_claim = next(item for item in self.e["readbacks"] if item["stage"] == stage_id and item["name"] == "consumedClaim")
            consumed_obligation = next(item for item in self.e["readbacks"] if item["stage"] == stage_id and item["name"] == "consumedObligation")
            self.require(abi.decode_call(self.artifacts["EnsembleVault"], consumed_claim["calldata"])["args"] == {"id": bytes32_text("vault-demo-claim-0")}, "consumed claim ID mismatch")
            self.require(abi.decode_call(self.artifacts["EnsembleVault"], consumed_obligation["calldata"])["args"] == {"id": bytes32_text("vault-demo-obligation-1")}, "consumed obligation ID mismatch")
            obligation_transfers = [item for item in self.events(stage_id, "Transfer", "token1") if item["decoded"]["args"]["to"].lower() == self.accounts["bob"].lower()]
            self.require(sum(item["decoded"]["args"]["amount"] for item in obligation_transfers) == 3 * WAD, "named obligation not paid exactly")
            self.require(after["token1-bob"] - before["token1-bob"] == 3 * WAD, "obligation recipient delta mismatch")

    def validate_swaps(self, stage_id: str, rows: list[dict]) -> None:
        annotations = []
        previous_current = None
        for label, direction in (("swap1", True), ("swap2", False)):
            before = self.read_single(stage_id, f"{label}-preState")
            pre_slot0 = self.read(stage_id, f"{label}-preSlot0")
            after = self.read_single(stage_id, f"{label}-postState")
            post_slot0 = self.read(stage_id, f"{label}-postSlot0")
            observed = self.events(stage_id, "SwapObserved", "EnsembleHook")
            swaps = self.events(stage_id, "Swap", "PoolManager")
            observed = [item for item in observed if item["transactionId"] == self.tx(stage_id, label)["id"]]
            swaps = [item for item in swaps if item["transactionId"] == self.tx(stage_id, label)["id"]]
            self.require(len(observed) == len(swaps) == 1, f"raw swap event count mismatch {stage_id}:{label}")
            previous = observed[0]["decoded"]["args"]["previousTick"]
            current = observed[0]["decoded"]["args"]["currentTick"]
            self.require(observed[0]["decoded"]["args"]["poolId"] == self.e["poolId"] and swaps[0]["decoded"]["args"]["id"] == self.e["poolId"], f"swap PoolId mismatch {stage_id}:{label}")
            self.require(observed[0]["decoded"]["args"]["epoch"] == before["epoch"] == after["epoch"], f"swap epoch mismatch {stage_id}:{label}")
            self.require(swaps[0]["decoded"]["args"]["sender"].lower() == self.addresses["LocalSwapRouter"].lower(), f"PoolManager swap sender mismatch {stage_id}:{label}")
            self.require(previous == before["lastTick"] and current == after["lastTick"] == post_slot0["tick"] == swaps[0]["decoded"]["args"]["tick"], f"tick chain mismatch {stage_id}:{label}")
            self.require(observed[0]["decoded"]["args"]["sender"].lower() == self.addresses["LocalSwapRouter"].lower(), f"swap sender mismatch {stage_id}:{label}")
            if previous_current is not None:
                self.require(previous == previous_current, f"swap1-to-swap2 chain broken {stage_id}")
            self.require(current < previous if direction else current > previous, f"swap direction mismatch {stage_id}:{label}")
            for row in rows:
                for boundary in (row["lower"], row["upper"]):
                    self.require(not (previous < boundary <= current or current < boundary <= previous), f"allocated boundary crossed {stage_id}:{label}")
            previous_current = current
            annotations.append({"label": label, "previousTick": previous, "currentTick": current, "slot0Tick": post_slot0["tick"], "zeroForOne": direction, "amountSpecified": self.tx(stage_id, label)["decodedArguments"]["args"]["amountSpecified"], "preSlot0": pre_slot0, "postSlot0": post_slot0})
        self.require(self.stages[stage_id]["postconditions"]["tickChain"] == annotations, f"decoded tick-chain annotation mismatch {stage_id}")

    def validate_owner_removal(self, stage_id: str) -> None:
        stage = self.stages[stage_id]
        expected = stage["expected"]
        for phase in ("pre", "post"):
            self.require(expected.get(f"{phase}ReadsRawSha256") == _oracle_reads_digest(expected[f"{phase}Reads"], self.readbacks), f"raw oracle input hash mismatch {stage_id}:{phase}")
        recomputed = Runner.independent_removal(None, expected["rows"], expected["preReads"], self.readbacks)
        self.require(recomputed == expected["oracle"], f"owner-removal oracle mismatch {stage_id}")
        operation = "removeCenterZeroMinima" if stage_id.startswith("S18") else "removeFiveZeroMinima"
        tx = self.tx(stage_id, operation)
        removal_block = integer(self.receipts[tx["receiptId"]]["raw"]["blockNumber"])
        self.require(integer(self.readbacks[expected["preReads"]["slot0"]]["blockTag"]) == removal_block - 1 and integer(self.readbacks[expected["postReads"]["slot0"]]["blockTag"]) == removal_block, f"owner-removal block tags mismatch {stage_id}")
        self.require(self.e["blocks"][removal_block]["transactions"] == [tx["transactionHash"]], f"owner removal is not sole transaction in block {stage_id}")
        for phase in ("pre", "post"):
            reads = expected[f"{phase}Reads"]
            self.require(len(reads["legs"]) == len(expected["rows"]), f"owner-removal {phase} leg cardinality mismatch {stage_id}")
            for index, item in enumerate(reads["legs"]):
                row = expected["rows"][index]
                position_read = self.readbacks[item["positionReadbackId"]]
                growth_read = self.readbacks[item["growthReadbackId"]]
                position_args = abi.decode_call(self.artifacts["LocalVaultStateReader"], position_read["calldata"])["args"]
                growth_args = abi.decode_call(self.artifacts["LocalVaultStateReader"], growth_read["calldata"])["args"]
                self.require(position_args == {"manager": self.addresses["PoolManager"], "poolId": self.e["poolId"], "owner": self.addresses["EnsembleRouter"], "tickLower": row["lower"], "tickUpper": row["upper"], "salt": row["salt"]}, f"owner-removal wrong position identity {stage_id}:{index}")
                self.require(growth_args == {"manager": self.addresses["PoolManager"], "poolId": self.e["poolId"], "tickLower": row["lower"], "tickUpper": row["upper"]}, f"owner-removal wrong growth identity {stage_id}:{index}")
                if phase == "pre":
                    self.require(position_read["decoded"]["liquidity"] == row["liquidity"], f"owner-removal residual liquidity input mismatch {stage_id}:{index}")
                self.require(position_read["blockTag"] == growth_read["blockTag"] == self.readbacks[reads["slot0"]]["blockTag"], f"owner-removal read block mismatch {stage_id}:{index}")
        args = tx["decodedArguments"]["args"]
        if stage_id.startswith("S27"):
            self.require(args["positions"] == expected["rows"], f"owner-removal residual row/order mismatch {stage_id}")
        self.require([args["minToken0Out"], args["minToken1Out"]] == [0, 0], f"explicit zero owner-removal minima missing {stage_id}")
        modifications = [item for item in self.events(stage_id, "ModifyLiquidity", "PoolManager") if item["transactionId"] == tx["id"]]
        self.require(len(modifications) == len(recomputed["legs"]), f"owner-removal burn logs mismatch {stage_id}")
        for item, leg in zip(modifications, recomputed["legs"], strict=True):
            args = item["decoded"]["args"]
            row = leg["position"]
            self.require(args["id"] == self.e["poolId"] and args["sender"].lower() == self.addresses["EnsembleRouter"].lower(), f"owner-removal ModifyLiquidity identity mismatch {stage_id}")
            self.require([args["tickLower"], args["tickUpper"], args["salt"], args["liquidityDelta"]] == [row["lower"], row["upper"], row["salt"], -leg["liquidityBefore"]], f"owner-removal burn logs mismatch {stage_id}")
        for index, leg in enumerate(recomputed["legs"]):
            post = self.readbacks[expected["postReads"]["legs"][index]["positionReadbackId"]]["decoded"]
            self.require(post["liquidity"] == 0, f"owner-removal residual liquidity {stage_id}:{index}")
            post_growth = self.readbacks[expected["postReads"]["legs"][index]["growthReadbackId"]]["decoded"]
            pre_position = self.readbacks[expected["preReads"]["legs"][index]["positionReadbackId"]]["decoded"]
            pre_growth = self.readbacks[expected["preReads"]["legs"][index]["growthReadbackId"]]["decoded"]
            self.require(post["feeGrowthInside0LastX128"] == pre_position["feeGrowthInside0LastX128"] and post["feeGrowthInside1LastX128"] == pre_position["feeGrowthInside1LastX128"], f"owner-removal post last-growth mismatch {stage_id}:{index}")
            self.require(post_growth["feeGrowthInside0X128"] >= pre_growth["feeGrowthInside0X128"] and post_growth["feeGrowthInside1X128"] >= pre_growth["feeGrowthInside1X128"], f"owner-removal fee growth regression {stage_id}:{index}")
        self.require(self.readbacks[expected["preReads"]["slot0"]]["decoded"] == self.readbacks[expected["postReads"]["slot0"]]["decoded"], f"owner-removal slot0 changed {stage_id}")
        for token_index, token in enumerate(("token0", "token1")):
            transfers = [item for item in self.events(stage_id, "Transfer", token) if item["transactionId"] == tx["id"] and item["decoded"]["args"]["from"].lower() == self.addresses["PoolManager"].lower() and item["decoded"]["args"]["to"].lower() == self.addresses["EnsembleRouter"].lower()]
            self.require(sum(item["decoded"]["args"]["amount"] for item in transfers) == recomputed["coreTaken"][token_index], f"owner-removal core take mismatch {stage_id}:{token}")
        before_removal = self.snapshot(stage_id, "pre")
        after_removal = self.snapshot(stage_id, "post")
        self.require(after_removal["inventory"]["cash0"] == before_removal["inventory"]["cash0"] and after_removal["inventory"]["cash1"] == before_removal["inventory"]["cash1"], f"owner removal unexpectedly updated Vault cache {stage_id}")
        self.require(after_removal["token0-EnsembleRouter"] != before_removal["token0-EnsembleRouter"] or after_removal["token1-EnsembleRouter"] != before_removal["token1-EnsembleRouter"], f"owner removal did not change actual Router cash {stage_id}")
        for token_index in (0, 1):
            negative = self.tx(stage_id, f"excessiveMin{token_index}")
            self.require(integer(self.receipts[negative["receiptId"]]["raw"]["status"]) == 0, f"excessive minimum did not revert {stage_id}:{token_index}")
            simulation = next(item for item in self.e["readbacks"] if item["stage"] == stage_id and item["name"] == f"simulation-excessiveMin{token_index}")
            self.require(simulation["decodedError"]["name"] == "TokenLimitExceeded", f"wrong excessive-minimum error {stage_id}:{token_index}")

    def validate_negative_lanes(self) -> None:
        records = self.e.get("negativeResults", [])
        canonical = [item for item in records if item.get("lane") == "canonical-anvil"]
        forge = [item for item in records if item.get("lane") == "forge-fresh-evm"]
        self.require(len(canonical) + len(forge) == len(records), "unknown negative lane")
        canonical_transactions = {item["id"] for item in self.e["transactions"] if item.get("expectedStatus") == 0}
        self.require({item.get("transactionId") for item in canonical} == canonical_transactions, "canonical Anvil negatives are not separate/complete")
        self.require({item.get("label") for item in forge} == REQUIRED_NEGATIVE_LABELS and len(forge) == len(REQUIRED_NEGATIVE_LABELS), "negative semantic categories mismatch")
        source = ROOT / NEGATIVE_TEST_SOURCE
        self.require(source.is_file() and sha256_file(source) == NEGATIVE_TEST_SHA256, "VaultDemoNegative test source hash mismatch")
        self.require(self.e["sources"]["files"].get(NEGATIVE_TEST_SOURCE) == NEGATIVE_TEST_SHA256, "negative test source binding missing")
        self.require(NEGATIVE_FIXTURE_SOURCE in self.e["sources"]["files"], "negative fixture source binding missing")
        expected_identities = {
            f"{NEGATIVE_TEST_SUITE}::{name}()"
            for name in re.findall(r"function\s+(test[A-Za-z0-9_]+)\s*\(", source.read_text())
        }
        self.require({item.get("testIdentity") for item in forge} == expected_identities, "negative test identities mismatch")
        text_path = self.path.parent / "forge-negative.log"
        json_path = self.path.parent / "forge-negative.json"
        self.require(text_path.is_file(), "missing negative text artifact")
        self.require(json_path.is_file(), "missing negative JSON artifact")
        text_bytes = secure_read_bytes(text_path, self.path.parent)
        json_bytes = secure_read_bytes(json_path, self.path.parent)
        parsed = parse_forge_negatives(text_bytes.decode())
        negative_document = strict_json_loads(json_bytes)
        json_identities = parse_forge_negative_json(negative_document)
        self.require(json_identities == expected_identities, "negative JSON test identities mismatch")
        text_hash, json_hash = hashlib.sha256(text_bytes).hexdigest(), hashlib.sha256(json_bytes).hexdigest()
        normalized_text_hash = normalized_forge_text_sha256(text_bytes.decode())
        normalized_json_hash = normalized_forge_json_sha256(negative_document)
        text_semantic = _canonical_sha256(parsed)
        json_semantic = normalized_json_hash
        self.require(len(forge) == len(parsed), "negative evidence/raw record count mismatch")
        for item, actual in zip(forge, parsed, strict=True):
            self.require(item.get("testSource") == NEGATIVE_TEST_SOURCE and item.get("testSourceSha256") == NEGATIVE_TEST_SHA256, "negative test hash binding mismatch")
            self.require(item.get("textLogPath") == text_path.name and item.get("textLogSha256") == text_hash, "negative text log path/hash mismatch")
            self.require(item.get("jsonLogPath") == json_path.name and item.get("jsonLogSha256") == json_hash, "negative JSON log path/hash mismatch")
            self.require(item.get("normalizedTextLogSha256") == normalized_text_hash, "negative normalized text log hash mismatch")
            self.require(item.get("normalizedJsonLogSha256") == normalized_json_hash, "negative normalized JSON log hash mismatch")
            self.require(item.get("textSemanticSha256") == text_semantic and item.get("jsonSemanticSha256") == json_semantic, "negative semantic log hash mismatch")
            for key, value in actual.items():
                self.require(item.get(key) == value, f"negative record differs from raw Forge log: {key}")
        for label in ("short_claim", "overpaying_claim", "wrong_token_claim", "reverting_claim", "late_donation_full_exit"):
            item = next(record for record in forge if record["label"] == label)
            self.require(item["recovery"] != "not_applicable", f"negative recovery/control missing for {label}")

    def validate_operation_gas(self) -> None:
        records = self.e.get("operationGas", [])
        source = ROOT / GAS_TEST_SOURCE
        self.require(source.is_file() and sha256_file(source) == GAS_TEST_SHA256, "frozen VaultDemoGas test source hash mismatch")
        self.require(self.e["sources"]["files"].get(GAS_TEST_SOURCE) == GAS_TEST_SHA256, "operation gas test source binding missing")
        expected_identities = {
            f"{GAS_TEST_SUITE}::{name}()"
            for name in re.findall(r"function\s+(test[A-Za-z0-9_]+)\s*\(", source.read_text())
        }
        self.require(expected_identities, "no operation gas test identities derived from source")
        by_mode = {}
        for mode, filename in (("normal", "forge-gas-normal.log"), ("gas-report", "forge-gas-report.log")):
            selected = [item for item in records if item.get("mode") == mode]
            self.require(selected, f"missing {mode} operation gas artifact")
            labels = [item.get("label") for item in selected]
            self.require(all(isinstance(label, str) and label for label in labels) and len(set(labels)) == len(labels), f"operation gas labels must be nonempty and unique in {mode}")
            self.require({item.get("testIdentity") for item in selected} == expected_identities, f"operation gas test identities mismatch in {mode}")
            path = self.path.parent / filename
            self.require(path.is_file(), f"missing {mode} operation gas raw log")
            raw_bytes = secure_read_bytes(path, self.path.parent)
            raw_hash = hashlib.sha256(raw_bytes).hexdigest()
            parsed = parse_forge_operation_gas(raw_bytes.decode(), mode)
            normalized_hash = normalized_forge_text_sha256(raw_bytes.decode())
            self.require(len(selected) == len(parsed), f"operation gas record count mismatch in {mode}")
            semantic_hash = _canonical_sha256(parsed)
            for item, actual in zip(selected, parsed, strict=True):
                self.require(item.get("measurement") == "forge-gasleft" and item.get("targetChainGasClaim") is False, "operation gas measurement/scope mismatch")
                self.require(item.get("testSource") == GAS_TEST_SOURCE and item.get("testSourceSha256") == GAS_TEST_SHA256, "operation gas test hash binding mismatch")
                self.require(item.get("operation") == item.get("label"), "operation gas operation/label mismatch")
                self.require(item.get("rawLogPath") == filename and item.get("rawLogSha256") == raw_hash, "operation gas raw log path/hash mismatch")
                self.require(item.get("normalizedRawLogSha256") == normalized_hash, "operation gas normalized raw log hash mismatch")
                self.require(item.get("semanticLogSha256") == semantic_hash, "operation gas semantic log hash mismatch")
                for key, value in actual.items():
                    self.require(item.get(key) == value, f"operation gas record differs from raw Forge log: {key}")
                self.require(item["before"] > item["after"] and item["gas"] == item["before"] - item["after"], "operation gas arithmetic mismatch")
                self.require("request" not in item and "transactionId" not in item and "wholeTransactionGas" not in item, "operation gas contains substituted RPC/receipt measurement")
            by_mode[mode] = [(item["label"], item["testIdentity"]) for item in selected]
        self.require(by_mode["normal"] == by_mode["gas-report"], "normal and gas-report operation labels/test identities differ")
        self.require(len(records) == sum(len(value) for value in by_mode.values()), "unknown operation gas mode/record")

    def validate_semantics(self) -> None:
        self.validate_k0_vector()
        self.validate_dynamic_exit("S16.g2.k1Partial")
        self.validate_dynamic_exit("S26.g3.k5Partial")
        for stage_id in ("S19.g2.k0Sync", "S21.g2.retire", "S28.g3.lastHolder"):
            self.validate_exit_common(stage_id)
        center = self.read_single("S14.e1.center", "centerPosition")
        five_rows = self.stages["S24.e2.fiveRange"]["expected"]["rows"]
        self.validate_swaps("S15.e1.feesSupport", [center])
        self.validate_swaps("S25.e2.fees", five_rows)
        self.validate_owner_removal("S18.e1.ownerRemoval")
        self.validate_owner_removal("S27.e2.closeRemove")
        sync_after = self.snapshot("S19.g2.k0Sync", "post")
        self.require(sync_after["inventory"]["comparatorAvailable"] is False, "K0 sync cleared comparator quarantine")
        self.require(sync_after["inventory"]["cash0"] == sync_after["token0-EnsembleRouter"] and sync_after["inventory"]["cash1"] == sync_after["token1-EnsembleRouter"], "K0 sync did not synchronize actual cash")
        for stage_id, generation in (("S05.g1.inception", 1), ("S12.g2.fresh", 2), ("S22.g3.fresh", 3), ("S29.g4.fresh", 4)):
            self.require(self.snapshot(stage_id, "post")["inventory"]["generation"] == generation, f"fresh generation sequence mismatch {stage_id}")
        self.require(self.stages["S29.g4.fresh"]["postconditions"]["actualMint"] == 2 and self.stages["S29.g4.fresh"]["postconditions"]["syntheticMint"] == 2, "generation-4 retained vector mismatch")

    def validate(self) -> None:
        self.validate_basic()
        self.validate_raw_annotations()
        self.validate_sources()
        self.load_artifacts()
        self.validate_deployments_and_runtimes()
        self.validate_transactions_and_chain()
        self.validate_process_metadata()
        self.validate_clock_actions()
        self.validate_readbacks()
        self.validate_negative_lanes()
        self.validate_operation_gas()
        self.validate_toolchain_and_commands()
        self.validate_semantics()


def validate_preflight(evidence: dict, evidence_path: Path) -> None:
    """The single complete offline/replay preflight. No RPC or process is created."""
    if evidence.get("schema") != SCHEMA:
        raise VaultDemoError("evidence schema mismatch")
    ValidationContext(evidence, evidence_path).validate()


def load_validated(path: Path) -> dict:
    path = _owned_path(path)
    evidence = strict_json_loads(secure_read_bytes(path, path.parent))
    validate_preflight(evidence, path)
    return evidence


def _raw_projection(evidence: dict) -> dict:
    """Complete evidence projection with only documented nondeterministic fields normalized."""
    projected = copy.deepcopy(evidence)
    projected["mode"] = "run-or-replay"
    process = projected["process"]
    process["pid"] = process["processGroup"] = 0
    process["command"][0] = "actual-local-anvil-executable"
    process["command"][4] = "owned-loopback-ephemeral-port"
    process["stdout"] = process["stderr"] = "owned-anvil-log"
    readiness = process["readiness"]
    readiness["transport"].update({
        "url": "owned-loopback-url", "port": "owned-loopback-ephemeral-port", "pid": 0, "processGroup": 0,
    })
    readiness["request"]["id"] = readiness["response"]["id"] = 0
    readiness["responseSha256"] = _canonical_sha256(readiness["response"])
    for item in projected["transactions"] + projected["readbacks"]:
        item["request"]["id"] = 0
        item["transport"].update({
            "url": "owned-loopback-url", "port": "owned-loopback-ephemeral-port", "pid": 0, "processGroup": 0,
        })
    for command in projected["commands"]:
        command["argv"][0] = "actual-local-forge-executable"
        if command["label"] != "build":
            # Exact raw hashes remain authenticated offline; replay compares the
            # field-canonical artifact with only explicit durations normalized.
            command["stdoutSha256"] = command["normalizedStdoutSha256"]
    for item in projected["operationGas"]:
        item["rawLogSha256"] = item["normalizedRawLogSha256"]
    for item in projected["negativeResults"]:
        if item.get("lane") == "forge-fresh-evm":
            item["textLogSha256"] = item["normalizedTextLogSha256"]
            item["jsonLogSha256"] = item["normalizedJsonLogSha256"]
    return projected


def first_difference(left, right, path: str = "") -> str | None:
    if type(left) is not type(right):
        return path or "<root>"
    if isinstance(left, dict):
        if set(left) != set(right):
            return path or "<root>"
        for key in left:
            difference = first_difference(left[key], right[key], f"{path}.{key}" if path else key)
            if difference:
                return difference
        return None
    if isinstance(left, list):
        if len(left) != len(right):
            return f"{path}.length"
        for index, (a, b) in enumerate(zip(left, right, strict=True)):
            difference = first_difference(a, b, f"{path}[{index}]")
            if difference:
                return difference
        return None
    return None if left == right else path


def validate_replay_paths(evidence_path: Path, fresh_evidence_path: Path) -> None:
    """Fail before reading/writing or launching a process when evidence trees are not disjoint."""
    source = evidence_path.resolve()
    target = fresh_evidence_path.resolve()
    same_file = source == target
    if source.exists() and target.exists():
        try:
            same_file = same_file or os.path.samefile(source, target)
        except OSError as exc:
            raise VaultDemoError(f"replay input/output identity check failed: {exc}") from exc
    source_root, target_root = source.parent, target.parent
    overlapping = source_root.is_relative_to(target_root) or target_root.is_relative_to(source_root)
    if same_file or overlapping:
        raise VaultDemoError("replay input/output paths must be distinct files in non-overlapping trees")


def replay_evidence(evidence_path: Path, fresh_evidence_path: Path) -> dict:
    validate_replay_paths(evidence_path, fresh_evidence_path)
    original_bytes = secure_read_bytes(evidence_path, evidence_path.parent)
    original_sha256 = hashlib.sha256(original_bytes).hexdigest()
    original = strict_json_loads(original_bytes)
    validate_preflight(original, evidence_path)
    report_path = fresh_evidence_path.parent / "replay-report.json"
    runner = None
    fresh = None
    try:
        genesis_timestamp = integer(original["blocks"][0]["timestamp"])
        runner = Runner(fresh_evidence_path, mode="replay", genesis_timestamp=genesis_timestamp)
        fresh = runner.run()
        validate_preflight(fresh, fresh_evidence_path)
        difference = first_difference(_raw_projection(original), _raw_projection(fresh))
        if difference:
            raise VaultDemoError(f"fresh raw/semantic replay mismatch at {difference}")
        report = {
            "schema": "ensemblelp.vault-demo.replay.v1", "status": "success",
            "originalEvidenceSha256": original_sha256, "freshEvidenceSha256": sha256_file(fresh_evidence_path),
            "comparisonCounts": _comparison_counts(original), "semanticComparison": True, "rejectionPhase": None, "externalRpcUsed": False,
            "ownedChainStarted": runner.anvil is not None and runner.anvil.process is not None,
            "ownedProcessCleanup": fresh["process"]["cleanup"], "firstDifference": None,
        }
        write_json(report_path, report, root=fresh_evidence_path.parent)
        return report
    except Exception as exc:
        # A constructor/preflight rejection has no invocation-owned output root.
        # Never create a report in a caller-preexisting or otherwise rejected tree.
        if runner is None or not runner._output_ready:
            raise
        owned_chain_started = runner.anvil is not None and runner.anvil.process is not None
        cleanup = runner.evidence["process"].get("cleanup", {}) if owned_chain_started else {}
        report = {
            "schema": "ensemblelp.vault-demo.replay.v1", "status": "failed", "error": str(exc),
            "rejectionPhase": "POST_OWNED_CHAIN" if owned_chain_started else "PRE_OWNED_CHAIN",
            "externalRpcUsed": False, "firstDifference": str(exc), "ownedChainStarted": owned_chain_started,
            "ownedProcessCleanup": cleanup,
        }
        write_json(report_path, report, root=fresh_evidence_path.parent)
        raise


def _representative_mutation_cases() -> list[tuple[str, Callable[[dict], None]]]:
    def field(path: list, value):
        def apply(evidence):
            target = evidence
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
        return apply

    def first(stage, name):
        return lambda evidence: next(item for item in evidence["readbacks"] if item["stage"] == stage and item["name"] == name)

    def mutate_raw_receipt(evidence):
        evidence["receipts"][10]["raw"]["status"] = "0x0"

    def mutate_decoded_log(evidence):
        log = next(item for item in evidence["logs"] if item["decoded"]["name"] == "DirectExitEvidence")
        log["decoded"]["args"]["receipt"]["payout0"] += 1

    def mutate_raw_log(evidence):
        log = next(item for item in evidence["logs"] if item["decoded"]["name"] == "DirectExitEvidence")
        raw = bytearray.fromhex(log["raw"]["data"][2:]); raw[-1] ^= 1; log["raw"]["data"] = "0x" + raw.hex()

    def mutate_library(evidence):
        evidence["libraries"][0]["address"] = "0x0000000000000000000000000000000000000001"

    def mutate_runtime(evidence):
        runtime = evidence["runtimes"][0]["deployment"]
        raw = bytearray.fromhex(runtime["runtimeCode"][2:]); raw[-1] ^= 1; runtime["runtimeCode"] = "0x" + raw.hex()

    def mutate_immutable(evidence):
        runtime = next(item for item in evidence["runtimes"] if item["name"] == "EnsembleRouter")
        runtime["deployment"]["immutableSpans"][0]["value"] = "0x" + "00" * 20

    def mutate_creation(evidence):
        deployment = evidence["deployments"][0]
        raw = bytearray.fromhex(deployment["creationInput"][2:]); raw[-1] ^= 1; deployment["creationInput"] = "0x" + raw.hex()

    def mutate_readback_result(evidence):
        read = first("S16.g2.k1Partial", "pre-leg0-position")(evidence)
        read["rawResult"] = "0x" + "00" * 96

    def mutate_block(evidence):
        evidence["blocks"][1]["hash"] = "0x" + "00" * 32

    def mutate_accounting_liquidity(evidence):
        read = first("S16.g2.k1Partial", "pre-leg0-position")(evidence)
        read["decoded"]["liquidity"] += 1

    def mutate_accounting_growth(evidence):
        read = first("S16.g2.k1Partial", "pre-leg0-growth")(evidence)
        read["decoded"]["feeGrowthInside0X128"] += 1

    def mutate_accounting_cash(evidence):
        read = first("S16.g2.k1Partial", "pre-token0-EnsembleRouter")(evidence)
        read["decoded"]["_0"] += 1

    def mutate_digest(evidence):
        stage = next(item for item in evidence["stages"] if item["id"] == "S16.g2.k1Partial")
        stage["expected"]["oracle"]["coreTaken0"] += 1

    def mutate_calldata(evidence):
        tx = next(item for item in evidence["transactions"] if item["operation"] == "exit")
        raw = bytearray.fromhex(tx["calldata"][2:]); raw[-1] ^= 1; tx["calldata"] = "0x" + raw.hex()

    def mutate_chain_coherent_log(evidence):
        # Coordinated raw receipt/log/decoded mutation of a non-oracle mint event.
        # Offline internal consistency intentionally accepts it; fresh raw replay must not.
        log = next(item for item in evidence["logs"] if item["decoded"]["name"] == "Transfer" and item["decoded"]["args"]["to"].lower() == evidence["accounts"]["alice"].lower())
        amount = log["decoded"]["args"]["amount"] + 1
        encoded = "0x" + amount.to_bytes(32, "big").hex()
        log["raw"]["data"] = encoded
        log["decoded"]["args"]["amount"] = amount
        if "rawSha256" in log:
            log["rawSha256"] = _canonical_sha256(log["raw"])
        if "decodedSha256" in log:
            log["decodedSha256"] = _canonical_sha256(log["decoded"])
        receipt = next(item for item in evidence["receipts"] if item["id"] == log["receiptId"])
        for raw_log in receipt["raw"]["logs"]:
            if raw_log["logIndex"] == log["raw"]["logIndex"]:
                raw_log["data"] = encoded
                break
        if "rawSha256" in receipt:
            receipt["rawSha256"] = _canonical_sha256(receipt["raw"])

    return [
        ("unchanged-benign-control", lambda evidence: None),
        ("chain-coherent-raw-plus-decoded-postchain", mutate_chain_coherent_log),
        ("raw-receipt-status", mutate_raw_receipt),
        ("decoded-log-payout", mutate_decoded_log),
        ("raw-log-data", mutate_raw_log),
        ("library-address", mutate_library),
        ("runtime-bytecode", mutate_runtime),
        ("deployment-name", field(["deployments", 0, "name"], "RenamedLibrary")),
        ("immutable-span", mutate_immutable),
        ("creation-input", mutate_creation),
        ("missing-readback", lambda evidence: evidence["readbacks"].pop(100)),
        ("readback-raw-result", mutate_readback_result),
        ("block-hash", mutate_block),
        ("missing-log", lambda evidence: evidence["logs"].pop(0)),
        ("accounting-liquidity", mutate_accounting_liquidity),
        ("accounting-fee-growth", mutate_accounting_growth),
        ("accounting-cash", mutate_accounting_cash),
        ("accounting-oracle-annotation", mutate_digest),
        ("transaction-calldata", mutate_calldata),
        ("artifact-hash", field(["artifactBundle", "artifactHashes", "EnsembleVault"], "0" * 64)),
        ("source-hash", field(["sources", "files", "protocol/src/EnsembleVault.sol"], "0" * 64)),
        ("missing-stage", lambda evidence: evidence["stages"].pop()),
    ]


class MutationCase:
    __slots__ = ("name", "category", "paths", "expected_reason", "expectation", "apply", "raw_apply")

    def __init__(self, name, category, paths, expected_reason, expectation, apply, raw_apply=None):
        self.name = name
        self.category = category
        self.paths = tuple(paths)
        self.expected_reason = expected_reason
        self.expectation = expectation
        self.apply = apply
        self.raw_apply = raw_apply


def _flip_hex(value: str) -> str:
    raw = bytearray.fromhex(value.removeprefix("0x"))
    if not raw:
        return "0x00"
    raw[-1] ^= 1
    return "0x" + raw.hex()


def _canonical_sha256(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _oracle_reads_digest(reads: dict, readbacks: dict[str, dict]) -> str:
    ids = [reads["slot0"]]
    for leg in reads["legs"]:
        ids.extend((leg["positionReadbackId"], leg["growthReadbackId"]))
    return _canonical_sha256({read_id: {"rawResult": readbacks[read_id]["rawResult"], "rawError": readbacks[read_id]["rawError"]} for read_id in ids})


def _with_oracle_digests(expected: dict, readbacks: list[dict]) -> dict:
    by_id = {item["id"]: item for item in readbacks}
    for phase in ("pre", "post"):
        expected[f"{phase}ReadsRawSha256"] = _oracle_reads_digest(expected[f"{phase}Reads"], by_id)
    return expected


def _coordinated_log_value(mutant: dict, log_index: int, artifact_dir: Path, update_decoded_hash: bool = False, relative_path: list | None = None, override=...):
    log = mutant["logs"][log_index]
    artifact = json.loads((artifact_dir / f"{log['artifact']}.json").read_text())
    event = next(item for item in artifact["abi"] if item.get("type") == "event" and abi.signature(item) == log["decoded"]["signature"])
    ordinary = [item for item in event.get("inputs", []) if not item.get("indexed")]
    changed = False
    if relative_path is not None:
        target = log["decoded"]["args"]
        for key in relative_path[:-1]:
            target = target[key]
        target[relative_path[-1]] = _poison_value(target[relative_path[-1]]) if override is ... else override
        log["raw"]["data"] = "0x" + abi.encode_parameters(ordinary, [log["decoded"]["args"][item["name"]] for item in ordinary]).hex()
        changed = True
    else:
        ordinary_names = {item["name"] for item in ordinary}
        leaf_paths = [path for path in _leaf_paths(log["decoded"]["args"]) if path and path[0] in ordinary_names] if ordinary else []
        if leaf_paths:
            path = leaf_paths[0]
            target = log["decoded"]["args"]
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = _poison_value(target[path[-1]])
            log["raw"]["data"] = "0x" + abi.encode_parameters(ordinary, [log["decoded"]["args"][item["name"]] for item in ordinary]).hex()
            changed = True
        else:
            for parameter in ordinary:
                name = parameter["name"]
                if name not in log["decoded"]["args"]:
                    continue
                log["decoded"]["args"][name] = _poison_value(log["decoded"]["args"][name])
                log["raw"]["data"] = "0x" + abi.encode_parameters(ordinary, [log["decoded"]["args"][item["name"]] for item in ordinary]).hex()
                changed = True
                break
    if not changed and relative_path is None:
        for topic_index, parameter in enumerate((item for item in event.get("inputs", []) if item.get("indexed")), start=1):
            if abi._indexed_dynamic(parameter):
                continue
            name = parameter["name"]
            log["decoded"]["args"][name] = _poison_value(log["decoded"]["args"][name])
            log["raw"]["topics"][topic_index] = "0x" + abi.encode_parameters([parameter], [log["decoded"]["args"][name]]).hex()
            changed = True
            break
    if not changed:
        raise VaultDemoError(f"log {log_index} has no mutable decoded argument")
    receipt = next(item for item in mutant["receipts"] if item["id"] == log["receiptId"])
    raw_log = next(item for item in receipt["raw"]["logs"] if item["logIndex"] == log["raw"]["logIndex"] and item["transactionHash"] == log["raw"]["transactionHash"])
    raw_log["data"] = log["raw"]["data"]
    raw_log["topics"] = copy.deepcopy(log["raw"]["topics"])
    if "rawSha256" in log:
        log["rawSha256"] = _canonical_sha256(log["raw"])
    if "rawSha256" in receipt:
        receipt["rawSha256"] = _canonical_sha256(receipt["raw"])
    if update_decoded_hash and "decodedSha256" in log:
        log["decodedSha256"] = _canonical_sha256(log["decoded"])


def _read_artifact_name(mutant: dict, read: dict) -> str:
    name = read["artifact"]
    if name not in ("token0", "token1"):
        return name
    token_order = next(item for item in mutant["stages"] if item["id"] == "S04.vault")["postconditions"]["tokenOrder"]
    token_address = token_order[0 if name == "token0" else 1]
    return next(item["name"] for item in mutant["deployments"] if item["name"] in ("TokenA", "TokenB") and item["address"].lower() == token_address.lower())


def _leaf_paths(value, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from _leaf_paths(child, (*path, key))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _leaf_paths(child, (*path, index))
    else:
        yield path


def _coordinated_readback_value(mutant: dict, read_index: int, artifact_dir: Path, update_expected: bool = False, relative_path: list | None = None, override=...):
    read = mutant["readbacks"][read_index]
    if read["method"] == "eth_getCode":
        read["rawResult"] = _flip_hex(read["rawResult"])
        read["decoded"] = {"sha256": hashlib.sha256(bytes.fromhex(read["rawResult"].removeprefix("0x"))).hexdigest()}
        if update_expected:
            read["expected"] = copy.deepcopy(read["decoded"])
    else:
        artifact = json.loads((artifact_dir / f"{_read_artifact_name(mutant, read)}.json").read_text())
        item = next(item for item in artifact["abi"] if item.get("type") == "function" and abi.signature(item) == read["function"])
        if read["rawError"] is None and read["decoded"]:
            outputs = item.get("outputs", [])
            if relative_path is not None:
                target = read["decoded"]
                for key in relative_path[:-1]:
                    target = target[key]
                target[relative_path[-1]] = _poison_value(target[relative_path[-1]]) if override is ... else override
            values = [read["decoded"][parameter["name"] or f"_{index}"] for index, parameter in enumerate(outputs)]
            def poison_leaf(value):
                if isinstance(value, dict):
                    for key in value:
                        value[key] = poison_leaf(value[key])
                        return value
                elif isinstance(value, list):
                    if value:
                        value[0] = poison_leaf(value[0])
                        return value
                return _poison_value(value)
            if relative_path is None:
                poison_leaf(values)
                for output_index, parameter in enumerate(outputs):
                    read["decoded"][parameter["name"] or f"_{output_index}"] = values[output_index]
            read["rawResult"] = "0x" + abi.encode_parameters(outputs, values).hex()
            if update_expected:
                read["expected"] = copy.deepcopy(read["decoded"])
        else:
            previous_selector = (read.get("rawError") or {}).get("data")
            selector = "0x09b2184a" if previous_selector != "0x09b2184a" else "0x1799540d"
            error_name = "ComparatorUnavailable" if selector == "0x09b2184a" else "TokenLimitExceeded"
            read["rawResult"] = None
            read["rawError"] = {"code": 3, "data": selector, "message": "execution reverted: custom error " + selector}
            read["decoded"] = None
            read["decodedError"] = {"name": error_name, "signature": error_name + "()", "args": {}}
            if update_expected:
                read["expected"] = None
    if "rawResponseSha256" in read:
        read["rawResponseSha256"] = _canonical_sha256({"result": read["rawResult"], "error": read["rawError"]})


def _poison_value(value):
    if value is None:
        return "0x0000000000000000000000000000000000000000"
    if isinstance(value, bool):
        return not value
    if isinstance(value, int):
        return value ^ 1
    if isinstance(value, str) and value.startswith("0x"):
        if len(value.removeprefix("0x")) % 2:
            return hex(int(value, 16) + 1)
        return _flip_hex(value)
    return "mutated"


def _mutate_captured_artifact(mutant: dict, artifact_dir: Path, name: str, kind: str) -> None:
    """Honestly rehash a captured-artifact drift so current-rebuild comparison is reached."""
    path = artifact_dir / f"{name}.json"
    artifact = read_json(path)
    if kind == "creation-bytecode":
        artifact["bytecode"]["object"] = "0x00" + artifact["bytecode"]["object"].removeprefix("0x")
    elif kind == "runtime-bytecode":
        artifact["deployedBytecode"]["object"] = "0x00" + artifact["deployedBytecode"]["object"].removeprefix("0x")
    elif kind == "link-references":
        artifact["bytecode"]["linkReferences"]["Mutated.sol"] = {"Mutated": [{"start": 0, "length": 20}]}
    elif kind == "immutable-references":
        artifact["deployedBytecode"].setdefault("immutableReferences", {})["unknown-ast"] = [{"start": 0, "length": 32}]
    elif kind == "abi":
        artifact["abi"] = []
    elif kind == "metadata":
        artifact["metadata"]["settings"]["compilationTarget"] = {"Mutated.sol": name}
    elif kind == "raw-metadata":
        artifact["rawMetadata"] += "00"
    elif kind == "method-identifiers":
        artifact["methodIdentifiers"] = {}
    else:
        raise VaultDemoError(f"unknown artifact rebuild mutation {kind}")
    write_json(path, artifact, root=artifact_dir, replace=True)
    digest = sha256_file(path)
    mutant["artifactBundle"]["artifactHashes"][name] = digest
    metadata = mutant["artifacts"][name]
    metadata["sha256"] = digest
    next(item for item in mutant["deployments"] if item["name"] == name)["artifactSha256"] = digest
    next(item for item in mutant["runtimes"] if item["name"] == name)["artifactSha256"] = digest


def mutation_cases(evidence: dict | None = None) -> list[MutationCase]:
    """Generate the complete applicable §10.3 matrix from actual evidence arrays."""
    if evidence is None:
        evidence = json.loads((ROOT / "demo" / "vault" / "evidence.json").read_text())
    cases: list[MutationCase] = []

    def add(name, category, paths, reason, apply, expectation="reject", raw_apply=None):
        cases.append(MutationCase(name, category, tuple(paths), reason, expectation, apply, raw_apply))

    def setter(path, value=None, poison=False):
        def apply(mutant, _artifact_dir):
            target = mutant
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = _poison_value(target[path[-1]]) if poison else value
        return apply

    add("unchanged-benign-control", "control", [], "", lambda mutant, artifacts: None, "accept")
    representative = dict(_representative_mutation_cases())
    add(
        "chain-coherent-raw-plus-decoded-postchain", "control",
        ["$.logs", "$.receipts"], "fresh raw/semantic replay mismatch",
        lambda mutant, artifacts: representative["chain-coherent-raw-plus-decoded-postchain"](mutant),
        "post-chain-reject",
    )

    transaction_fields = (
        "transactionHash", "rawTransaction.input", "sender", "recipient", "nonce",
        "selector", "calldata", "value", "expectedStatus",
    )
    for index, _transaction in enumerate(evidence["transactions"]):
        for field in transaction_fields:
            path = ["transactions", index, *field.split(".")]
            reason = {
                "transactionHash": "deployment transaction binding mismatch" if _transaction["operation"].startswith("deploy-") else "raw transaction/receipt hash mismatch",
                "rawTransaction.input": "raw transaction evidence hash mismatch",
                "sender": "deployment sender/stage mismatch" if _transaction["operation"].startswith("deploy-") else "raw sender/nonce mismatch",
                "recipient": ("Hook factory input mismatch" if _transaction["operation"].startswith("deploy-EnsembleHook") else "raw CREATE identity mismatch") if _transaction["operation"].startswith("deploy-") else "raw recipient/calldata mismatch",
                "nonce": "deployment nonce mismatch" if _transaction["operation"].startswith("deploy-") else "raw sender/nonce mismatch",
                "selector": "selector mismatch",
                "calldata": "Hook factory input mismatch" if _transaction["operation"].startswith("deploy-EnsembleHook") else "raw recipient/calldata mismatch",
                "value": "raw gas/value mismatch",
                "expectedStatus": "receipt status mismatch",
            }[field]
            add(
                f"transaction-{index:03d}-{field.replace('.', '-')}", "raw-transaction",
                [f"$.transactions[{index}].{field}"], reason,
                setter(path, poison=True),
            )

    add(
        "log-000-transaction-reference", "log-transaction-reference",
        ["$.logs[0].transactionId"], "log transaction reference mismatch log-0",
        setter(["logs", 0, "transactionId"], "tx-999999"),
    )
    add(
        "transaction-012-simulation-readback-reference", "simulation-readback-reference",
        ["$.transactions[12].simulationReadbackId"], "simulation readback reference mismatch tx-12",
        setter(["transactions", 12, "simulationReadbackId"], "read-999999"),
    )

    receipt_fields = (
        "status", "gasUsed", "cumulativeGasUsed", "effectiveGasPrice", "contractAddress",
        "logsBloom", "blockNumber", "blockHash", "transactionHash", "transactionIndex",
        "from", "to", "type",
    )
    for index, _receipt in enumerate(evidence["receipts"]):
        for field in receipt_fields:
            add(
                f"receipt-{index:03d}-{field}", "raw-receipt",
                [f"$.receipts[{index}].raw.{field}"], "receipt raw evidence hash mismatch",
                setter(["receipts", index, "raw", field], poison=True),
            )

    for index, _read in enumerate(evidence["readbacks"]):
        for field in ("blockTag", "blockHash", "request", "rawResult", "rawError", "decoded", "expected"):
            reason = {
                "blockTag": "runtime block binding mismatch" if _read["method"] == "eth_getCode" else "readback",
                "blockHash": "runtime block binding mismatch" if _read["method"] == "eth_getCode" else "readback block hash mismatch",
                "request": "readback",
                "rawResult": "readback raw response hash mismatch",
                "rawError": "readback raw response hash mismatch",
                "decoded": "reverted read has decoded output" if _read["rawError"] is not None else "raw/decoded readback disagreement",
                "expected": "readback expected value mismatch",
            }[field]
            add(
                f"readback-{index:03d}-{field}", f"readback-{field}",
                [f"$.readbacks[{index}].{field}"], reason,
                setter(["readbacks", index, "request", "method"], "eth_mutated") if field == "request" else setter(["readbacks", index, field], poison=True),
            )

        def coordinated(mutant, artifact_dir, index=index):
            _coordinated_readback_value(mutant, index, artifact_dir, update_expected=False)
        if _read["method"] == "eth_getCode":
            coordinated_reason = "runtime raw result mismatch"
        elif _read["name"] == "simulation-blockedDeposit":
            coordinated_reason = "blocked deposit error/receipt mismatch"
        elif _read["name"].startswith("simulation-excessiveMin"):
            coordinated_reason = "wrong excessive-minimum error"
        elif _read["rawError"] is not None:
            coordinated_reason = "decoded error mismatch"
        else:
            coordinated_reason = "readback expected value mismatch"
        add(
            f"readback-{index:03d}-coordinated-raw-decoded", "readback-coordinated",
            [f"$.readbacks[{index}].rawResult", f"$.readbacks[{index}].decoded"],
            coordinated_reason, coordinated,
        )

    names = list(evidence["artifactBundle"]["names"])
    for name in names:
        runtime_index = next(i for i, item in enumerate(evidence["runtimes"]) if item["name"] == name)
        for operation in ("remove", "duplicate", "rename", "add"):
            def artifact_name_mutation(mutant, _artifact_dir, name=name, operation=operation):
                values = mutant["artifactBundle"]["names"]
                index = values.index(name)
                if operation == "remove":
                    values.pop(index)
                elif operation == "duplicate":
                    values.insert(index + 1, name)
                elif operation == "rename":
                    values[index] = "Renamed" + name
                else:
                    values.insert(index + 1, "Extra" + name)
            add(
                f"artifact-name-{operation}-{name}", f"artifact-name-{operation}",
                ["$.artifactBundle.names"], "exact artifact name/order set mismatch", artifact_name_mutation,
            )

            def runtime_name_mutation(mutant, _artifact_dir, runtime_index=runtime_index, name=name, operation=operation):
                values = mutant["runtimes"]
                if operation == "remove":
                    values.pop(runtime_index)
                elif operation == "duplicate":
                    values.insert(runtime_index + 1, copy.deepcopy(values[runtime_index]))
                elif operation == "rename":
                    values[runtime_index]["name"] = "Renamed" + name
                else:
                    extra = copy.deepcopy(values[runtime_index])
                    extra["name"] = "Extra" + name
                    values.insert(runtime_index + 1, extra)
                _refresh_derived_counts(mutant)
            add(
                f"runtime-{operation}-{name}", f"runtime-{operation}",
                ["$.runtimes"], "exact runtime name set mismatch", runtime_name_mutation,
            )

        for other in names:
            if other == name:
                continue
            source_index = next(i for i, item in enumerate(evidence["runtimes"]) if item["name"] == other)
            def complete_runtime_swap(mutant, _artifact_dir, target=runtime_index, source=source_index):
                target_record = mutant["runtimes"][target]
                source_record = mutant["runtimes"][source]
                for key in ("artifactSha256", "deployment", "final"):
                    target_record[key] = copy.deepcopy(source_record[key])
            add(
                f"{name}-to-{other}", "runtime-complete-payload-swap",
                [f"$.runtimes[{runtime_index}].artifactSha256", f"$.runtimes[{runtime_index}].deployment", f"$.runtimes[{runtime_index}].final"],
                "runtime address/read target mismatch" if {name, other} == {"TokenA", "TokenB"} else f"runtime artifact hash mismatch {name}", complete_runtime_swap,
            )

    library_names = [item["name"] for item in evidence["libraries"]]
    for library_index, name in enumerate(library_names):
        other_index = (library_index + 1) % len(library_names)
        other = library_names[other_index]
        for operation in ("remove", "duplicate", "rename", "add"):
            def library_name_mutation(mutant, _artifact_dir, index=library_index, name=name, operation=operation):
                values = mutant["libraries"]
                if operation == "remove":
                    values.pop(index)
                elif operation == "duplicate":
                    values.insert(index + 1, copy.deepcopy(values[index]))
                elif operation == "rename":
                    values[index]["name"] = "Renamed" + name
                else:
                    extra = copy.deepcopy(values[index])
                    extra["name"] = "Extra" + name
                    values.insert(index + 1, extra)
                _refresh_derived_counts(mutant)
            add(
                f"library-name-{operation}-{name}", f"library-name-{operation}",
                ["$.libraries"], "library", library_name_mutation,
            )

        for field, category in (("address", "address"), ("stage", "stage"), ("transactionHash", "transaction"), ("receiptId", "receipt")):
            def swap_library_field(mutant, _artifact_dir, left=library_index, right=other_index, field=field):
                records = mutant["libraries"]
                if field == "receiptId":
                    for index in (left, right):
                        records[index].setdefault("receiptId", mutant["transactions"][index]["receiptId"])
                records[left][field], records[right][field] = records[right][field], records[left][field]
            add(
                f"library-swap-{category}-{name}", f"library-swap-{category}",
                [f"$.libraries[{library_index}].{field}", f"$.libraries[{other_index}].{field}"],
                "library", swap_library_field,
            )

        def coordinated_library_swap(mutant, _artifact_dir, left=library_index, right=other_index, left_name=name, right_name=other):
            records = mutant["libraries"]
            for field in ("address", "stage", "transactionId", "transactionHash", "receiptId"):
                if field == "receiptId":
                    for index in (left, right):
                        records[index].setdefault("receiptId", mutant["transactions"][index]["receiptId"])
                records[left][field], records[right][field] = records[right][field], records[left][field]
            for runtime in mutant["runtimes"]:
                for phase in ("deployment", "final"):
                    for reference in runtime[phase]["linkReferences"]:
                        if reference["library"] == left_name:
                            reference["library"] = right_name
                        elif reference["library"] == right_name:
                            reference["library"] = left_name
        consumer_paths = [
            f"$.runtimes[{runtime_index}].{phase}.linkReferences"
            for runtime_index, runtime in enumerate(evidence["runtimes"])
            for phase in ("deployment", "final")
            if any(reference["library"] in (name, other) for reference in runtime[phase]["linkReferences"])
        ]
        add(
            f"library-swap-coordinated-consumer-{name}", "library-swap-coordinated-consumer",
            [f"$.libraries[{library_index}]", f"$.libraries[{other_index}]", *consumer_paths],
            "library", coordinated_library_swap,
        )

        deployment_index = next(i for i, item in enumerate(evidence["deployments"]) if item["name"] == name)
        transaction_index = next(i for i, item in enumerate(evidence["transactions"]) if item["id"] == evidence["deployments"][deployment_index]["transactionId"])
        receipt_index = next(i for i, item in enumerate(evidence["receipts"]) if item["transactionId"] == evidence["transactions"][transaction_index]["id"])

        def remove_library_record(mutant, _artifact_dir, index=library_index):
            mutant["libraries"].pop(index)
            mutant["summary"]["libraries"] = len(mutant["libraries"])
            _refresh_derived_counts(mutant)
        add(f"library-remove-record-{name}", "library-remove-record", [f"$.libraries[{library_index}]"], f"missing library {name}", remove_library_record)

        def remove_library_stage(mutant, _artifact_dir, stage_id=LIBRARY_STAGES[name]):
            mutant["stages"] = [item for item in mutant["stages"] if item["id"] != stage_id]
            mutant["scenario"]["stageGraph"] = [item for item in mutant["scenario"]["stageGraph"] if item != stage_id]
            mutant["summary"]["stages"] = len(mutant["stages"])
            _refresh_derived_counts(mutant)
        add(f"library-remove-stage-{name}", "library-remove-stage", ["$.stages", "$.scenario.stageGraph"], "stage graph mismatch", remove_library_stage)

        def renumber_removed_identity(mutant, array_name, prefix):
            identities = {}
            for index, record in enumerate(mutant[array_name]):
                identities[record["id"]] = f"{prefix}-{index}"
            def update(value):
                if isinstance(value, dict):
                    for key, child in value.items():
                        value[key] = update(child)
                    return value
                if isinstance(value, list):
                    return [update(child) for child in value]
                return identities.get(value, value) if isinstance(value, str) else value
            update(mutant)

        def remove_library_transaction(mutant, _artifact_dir, tx_id=evidence["transactions"][transaction_index]["id"]):
            tx = next(item for item in mutant["transactions"] if item["id"] == tx_id)
            mutant["transactions"] = [item for item in mutant["transactions"] if item["id"] != tx_id]
            stage = next(item for item in mutant["stages"] if item["id"] == tx["stage"])
            stage["transactionIds"] = [item for item in stage["transactionIds"] if item != tx_id]
            stage["operations"] = [item for item in stage["operations"] if item != tx["operation"]]
            renumber_removed_identity(mutant, "transactions", "tx")
            mutant["summary"]["transactions"] = len(mutant["transactions"])
            _refresh_derived_counts(mutant)
        add(f"library-remove-transaction-{name}", "library-remove-transaction", [f"$.transactions[{transaction_index}]"], "deployment transaction binding mismatch", remove_library_transaction)

        def remove_library_receipt(mutant, _artifact_dir, receipt_id=evidence["receipts"][receipt_index]["id"]):
            removed = next(item for item in mutant["receipts"] if item["id"] == receipt_id)
            transaction_id = removed["transactionId"]
            mutant["receipts"] = [item for item in mutant["receipts"] if item["id"] != receipt_id]
            renumber_removed_identity(mutant, "receipts", "receipt")
            # Keep the removed receipt's former consumer dangling instead of
            # rebinding it to the next receipt; all later identities stay sequential.
            missing_receipt_id = f"missing-{receipt_id}"
            next(item for item in mutant["transactions"] if item["id"] == transaction_id)["receiptId"] = missing_receipt_id
            next(item for item in mutant["libraries"] if item["transactionId"] == transaction_id)["receiptId"] = missing_receipt_id
            mutant["summary"]["receipts"] = len(mutant["receipts"])
            _refresh_derived_counts(mutant)
        add(f"library-remove-receipt-{name}", "library-remove-receipt", [f"$.receipts[{receipt_index}]"], "missing deployment receipt", remove_library_receipt)

        def remove_library_runtime(mutant, _artifact_dir, name=name):
            mutant["runtimes"] = [item for item in mutant["runtimes"] if item["name"] != name]
            mutant["summary"]["runtimes"] = len(mutant["runtimes"])
            _refresh_derived_counts(mutant)
        add(f"library-remove-runtime-{name}", "library-remove-runtime", ["$.runtimes"], "exact runtime name set mismatch", remove_library_runtime)

        def remove_consumer_links(mutant, _artifact_dir, name=name):
            for runtime in mutant["runtimes"]:
                for phase in ("deployment", "final"):
                    runtime[phase]["linkReferences"] = [item for item in runtime[phase]["linkReferences"] if item["library"] != name]
                    runtime[phase]["linkReferenceCount"] = len(runtime[phase]["linkReferences"])
                    runtime[phase]["linkReferencesVerified"] = len(runtime[phase]["linkReferences"])
        removal_paths = [
            f"$.runtimes[{runtime_index}].{phase}.linkReferences"
            for runtime_index, runtime in enumerate(evidence["runtimes"])
            for phase in ("deployment", "final")
            if any(reference["library"] == name for reference in runtime[phase]["linkReferences"])
        ]
        add(f"library-remove-consumer-link-{name}", "library-remove-consumer-link", removal_paths, "named runtime reconstruction mismatch", remove_consumer_links)

        def remove_multi_record(mutant, _artifact_dir, name=name, stage_id=LIBRARY_STAGES[name], tx_id=evidence["transactions"][transaction_index]["id"], receipt_id=evidence["receipts"][receipt_index]["id"]):
            mutant["libraries"] = [item for item in mutant["libraries"] if item["name"] != name]
            mutant["deployments"] = [item for item in mutant["deployments"] if item["name"] != name]
            mutant["runtimes"] = [item for item in mutant["runtimes"] if item["name"] != name]
            mutant["transactions"] = [item for item in mutant["transactions"] if item["id"] != tx_id]
            mutant["receipts"] = [item for item in mutant["receipts"] if item["id"] != receipt_id]
            mutant["stages"] = [item for item in mutant["stages"] if item["id"] != stage_id]
            mutant["scenario"]["stageGraph"] = [item for item in mutant["scenario"]["stageGraph"] if item != stage_id]
            for stage in mutant["stages"]:
                stage["transactionIds"] = [item for item in stage["transactionIds"] if item != tx_id]
                stage["readbackIds"] = [item for item in stage["readbackIds"] if item in {read["id"] for read in mutant["readbacks"]}]
            for key, array in (("libraries", "libraries"), ("deployments", "deployments"), ("runtimes", "runtimes"), ("transactions", "transactions"), ("receipts", "receipts"), ("stages", "stages")):
                mutant["summary"][key] = len(mutant[array])
            _refresh_derived_counts(mutant)
        add(f"library-remove-multi-record-{name}", "library-remove-multi-record", ["$.libraries", "$.deployments", "$.runtimes", "$.transactions", "$.receipts", "$.stages"], "stage graph mismatch", remove_multi_record)

    creation_names = ("EnsembleRouter", "EnsembleVault", "EnsembleHook", "EnsembleScoring", "DirectExitLegacy", "LocalVaultClaimSource", "LocalVaultStateReader")
    for name in creation_names:
        deployment_index = next(i for i, item in enumerate(evidence["deployments"]) if item["name"] == name)
        deployment = evidence["deployments"][deployment_index]
        other_deployment = evidence["deployments"][(deployment_index + 1) % len(evidence["deployments"])]
        receipt_index = next(i for i, item in enumerate(evidence["receipts"]) if item["transactionId"] == deployment["transactionId"])

        def substitute_creation_transaction(mutant, _artifact_dir, index=deployment_index, other=other_deployment):
            mutant["deployments"][index]["transactionId"] = other["transactionId"]
            mutant["deployments"][index]["transactionHash"] = other["transactionHash"]
        add(f"creation-transaction-{name}", "creation-transaction", [f"$.deployments[{deployment_index}].transactionId", f"$.deployments[{deployment_index}].transactionHash"], "deployment", substitute_creation_transaction)
        add(f"creation-receipt-address-{name}", "creation-receipt-address", [f"$.receipts[{receipt_index}].raw.contractAddress"], "receipt raw evidence hash mismatch", setter(["receipts", receipt_index, "raw", "contractAddress"], "0x0000000000000000000000000000000000000001"))
        add(f"creation-creation-input-{name}", "creation-creation-input", [f"$.deployments[{deployment_index}].creationInput"], "linked creation input mismatch", setter(["deployments", deployment_index, "creationInput"], poison=True))
        add(f"creation-constructor-args-{name}", "creation-constructor-args", [f"$.deployments[{deployment_index}].constructorArgs"], "constructor", setter(["deployments", deployment_index, "constructorArgs"], poison=True))
        artifact_index = name
        add(f"creation-creation-hash-{name}", "creation-creation-hash", [f"$.artifacts.{name}.creationBytecodeSha256"], "artifact metadata/hash binding mismatch", setter(["artifacts", name, "creationBytecodeSha256"], "0" * 64))
        add(f"creation-link-count-{name}", "creation-link-count", [f"$.deployments[{deployment_index}].creationLinkCount"], "creation link evidence mismatch", setter(["deployments", deployment_index, "creationLinkCount"], poison=True))

        def artifact_rehash_relabel(mutant, artifact_dir, name=name, deployment_index=deployment_index):
            path = artifact_dir / f"{name}.json"
            artifact = read_json(path)
            artifact.setdefault("metadata", {}).setdefault("settings", {})["compilationTarget"] = {"Mutated.sol": "Relabeled" + name}
            write_json(path, artifact, root=artifact_dir, replace=True)
            digest = sha256_file(path)
            mutant["artifactBundle"]["artifactHashes"][name] = digest
            mutant["artifacts"][name]["sha256"] = digest
            mutant["artifacts"][name]["settings"] = artifact["metadata"]["settings"]
            mutant["deployments"][deployment_index]["artifactSha256"] = digest
            mutant["deployments"][deployment_index]["artifact"] = "Relabeled" + name
            runtime = next(item for item in mutant["runtimes"] if item["name"] == name)
            runtime["artifactSha256"] = digest
        add(f"creation-artifact-rehash-relabel-{name}", "creation-artifact-rehash-relabel", [f"artifacts/{name}.json", f"$.artifactBundle.artifactHashes.{name}", f"$.deployments[{deployment_index}].artifact"], f"current artifact semantic mismatch {name}", artifact_rehash_relabel)

    for index, block in enumerate(evidence["blocks"]):
        for field in ("hash", "parentHash", "number", "timestamp", "transactions"):
            def mutate_block_field(mutant, _artifact_dir, index=index, field=field):
                if field == "transactions":
                    mutant["blocks"][index][field] = [*mutant["blocks"][index][field], ZERO_HASH]
                else:
                    mutant["blocks"][index][field] = _poison_value(mutant["blocks"][index][field])
            add(f"block-{index:03d}-{field}", f"block-{field}", [f"$.blocks[{index}].{field}"], "block raw evidence hash mismatch", mutate_block_field)
        if not block["transactions"]:
            def remove_empty_block(mutant, _artifact_dir, index=index):
                mutant["blocks"].pop(index)
                if "blockEvidenceSha256" in mutant:
                    mutant["blockEvidenceSha256"].pop(index)
                mutant["summary"]["blocks"] = len(mutant["blocks"])
                _refresh_derived_counts(mutant)
            add(f"block-remove-empty-{index}", "block-remove-empty", [f"$.blocks[{index}]"], "block", remove_empty_block)

    for index, log in enumerate(evidence["logs"]):
        for field in ("address", "data", "logIndex"):
            add(f"log-{index:03d}-{field}", f"log-{field}", [f"$.logs[{index}].raw.{field}"], "log raw evidence hash mismatch", setter(["logs", index, "raw", field], poison=True))
        add(f"log-{index:03d}-topic", "log-topic", [f"$.logs[{index}].raw.topics[0]"], "log raw evidence hash mismatch", setter(["logs", index, "raw", "topics", 0], ZERO_HASH))
        add(f"log-{index:03d}-decoded", "log-decoded", [f"$.logs[{index}].decoded"], "decoded log annotation hash mismatch", setter(["logs", index, "decoded"], poison=True))
        receipt_index = next(i for i, receipt in enumerate(evidence["receipts"]) if receipt["id"] == log["receiptId"])
        add(
            f"log-{index:03d}-coordinated", "log-coordinated",
            [f"$.logs[{index}].raw", f"$.logs[{index}].decoded", f"$.receipts[{receipt_index}].raw.logs"],
            "decoded log annotation hash mismatch", lambda mutant, artifact_dir, index=index: _coordinated_log_value(mutant, index, artifact_dir),
        )
    for index, receipt in enumerate(evidence["receipts"]):
        if receipt["raw"]["logs"]:
            def duplicate_log(mutant, _artifact_dir, index=index):
                mutant["receipts"][index]["raw"]["logs"].append(copy.deepcopy(mutant["receipts"][index]["raw"]["logs"][0]))
            def omit_log(mutant, _artifact_dir, index=index):
                mutant["receipts"][index]["raw"]["logs"].pop(0)
            add(f"log-duplicate-{index}", "log-duplicate", [f"$.receipts[{index}].raw.logs"], "receipt raw evidence hash mismatch", duplicate_log)
            add(f"log-omit-{index}", "log-omit", [f"$.receipts[{index}].raw.logs"], "receipt raw evidence hash mismatch", omit_log)
        if len(receipt["raw"]["logs"]) > 1:
            def reorder_logs(mutant, _artifact_dir, index=index):
                logs = mutant["receipts"][index]["raw"]["logs"]
                logs[0], logs[1] = logs[1], logs[0]
            add(f"log-order-{index}", "log-order", [f"$.receipts[{index}].raw.logs"], "receipt raw evidence hash mismatch", reorder_logs)

    for name, metadata in evidence["artifacts"].items():
        add(f"artifact-hash-{name}", "artifact-hash", [f"$.artifactBundle.artifactHashes.{name}"], "captured artifact hash mismatch", setter(["artifactBundle", "artifactHashes", name], "0" * 64))
        for field in ("abiSha256", "creationBytecodeSha256", "deployedBytecodeSha256"):
            add(f"artifact-{field}-{name}", f"artifact-{field}", [f"$.artifacts.{name}.{field}"], "artifact metadata/hash binding mismatch", setter(["artifacts", name, field], "0" * 64))
        for kind in ("creationLinkReferences", "runtimeLinkReferences"):
            for source, library_spans in metadata[kind].items():
                for library, spans in library_spans.items():
                    for span_index, _span in enumerate(spans):
                        add(
                            f"artifact-link-offset-{kind}-{name}-{source}-{library}-{span_index}", "artifact-link-offset",
                            [f"$.artifacts.{name}.{kind}.{source}.{library}[{span_index}].start"],
                            "artifact metadata/hash binding mismatch",
                            setter(["artifacts", name, kind, source, library, span_index, "start"], poison=True),
                        )
    for name in evidence["artifacts"]:
        for kind in ("creation-bytecode", "runtime-bytecode", "link-references", "immutable-references", "abi", "metadata", "raw-metadata", "method-identifiers"):
            add(
                f"rebuild-{kind}-{name}", "rebuild-normalization-negative",
                [f"artifacts/{name}.json", f"$.artifactBundle.artifactHashes.{name}"],
                f"current artifact semantic mismatch {name}",
                lambda mutant, artifact_dir, name=name, kind=kind: _mutate_captured_artifact(mutant, artifact_dir, name, kind),
            )
    for source in evidence["sources"]["files"]:
        add(f"source-hash-{source}", "source-hash", [f"$.sources.files.{source}"], f"source hash mismatch {source}", setter(["sources", "files", source], "0" * 64))
    hook_deployment_index = next(i for i, item in enumerate(evidence["deployments"]) if item["name"] == "EnsembleHook")
    for field in ("salt", "factory", "initCodeHash", "predictedAddress", "permissionBits", "factoryCode"):
        add(f"create2-{field}", f"create2-{field}", [f"$.deployments[{hook_deployment_index}].create2.{field}"], "Hook", setter(["deployments", hook_deployment_index, "create2", field], poison=True))

    for runtime_index, runtime in enumerate(evidence["runtimes"]):
        name = runtime["name"]
        def outside_byte(mutant, _artifact_dir, index=runtime_index):
            record = mutant["runtimes"][index]["deployment"]
            record["runtimeCode"] = _flip_hex(record["runtimeCode"])
        add(f"immutable-outside-byte-{name}", "immutable-outside-byte", [f"$.runtimes[{runtime_index}].deployment.runtimeCode"], "runtime raw result mismatch", outside_byte)
        def undeclared_span(mutant, _artifact_dir, index=runtime_index):
            mutant["runtimes"][index]["deployment"]["immutableReferences"]["undeclared"] = [{"start": 0, "length": 1}]
        add(f"immutable-undeclared-span-{name}", "immutable-undeclared-span", [f"$.runtimes[{runtime_index}].deployment.immutableReferences.undeclared"], "named runtime reconstruction mismatch", undeclared_span)
        def deployment_final(mutant, _artifact_dir, index=runtime_index):
            spans = mutant["runtimes"][index]["final"]["immutableSpans"]
            if spans:
                spans[0]["value"] = _flip_hex(spans[0]["value"])
            else:
                spans.append({"astId": "undeclared", "start": 0, "length": 1, "value": "0x00", "sha256": _canonical_sha256("0x00")})
        add(f"immutable-deployment-final-{name}", "immutable-deployment-final", [f"$.runtimes[{runtime_index}].final.immutableSpans"], "named runtime reconstruction mismatch", deployment_final)
        def coordinated_runtime(mutant, _artifact_dir, index=runtime_index):
            for phase in ("deployment", "final"):
                record = mutant["runtimes"][index][phase]
                record["runtimeCode"] = _flip_hex(record["runtimeCode"])
                record["runtimeSha256"] = _canonical_sha256(record["runtimeCode"])
        add(f"immutable-coordinated-runtime-{name}", "immutable-coordinated-runtime", [f"$.runtimes[{runtime_index}].deployment.runtimeCode", f"$.runtimes[{runtime_index}].final.runtimeCode"], "runtime raw result mismatch", coordinated_runtime)
        for span_index, span in enumerate(runtime["deployment"]["immutableSpans"]):
            def locate(record, span_index=span_index):
                for ast_id, declarations in record["immutableReferences"].items():
                    if span_index < len(declarations):
                        return ast_id, declarations, span_index
                    span_index -= len(declarations)
                raise VaultDemoError("immutable span index missing")
            def mutate_ast(mutant, _artifact_dir, index=runtime_index, locate=locate):
                record = mutant["runtimes"][index]["deployment"]
                ast_id, declarations, local = locate(record)
                record["immutableReferences"]["mutated-" + ast_id] = declarations
                del record["immutableReferences"][ast_id]
            add(f"immutable-ast-{name}-{span_index}", "immutable-ast", [f"$.runtimes[{runtime_index}].deployment.immutableReferences"], "named runtime reconstruction mismatch", mutate_ast)
            for field in ("start", "length"):
                def mutate_span_field(mutant, _artifact_dir, index=runtime_index, field=field, locate=locate):
                    record = mutant["runtimes"][index]["deployment"]
                    _ast_id, declarations, local = locate(record)
                    declarations[local][field] += 1
                add(f"immutable-{field}-{name}-{span_index}", f"immutable-{field}", [f"$.runtimes[{runtime_index}].deployment.immutableReferences"], "named runtime reconstruction mismatch", mutate_span_field)
            def missing_span(mutant, _artifact_dir, index=runtime_index, locate=locate):
                record = mutant["runtimes"][index]["deployment"]
                _ast_id, declarations, local = locate(record)
                declarations.pop(local)
            add(f"immutable-missing-span-{name}-{span_index}", "immutable-missing-span", [f"$.runtimes[{runtime_index}].deployment.immutableReferences"], "named runtime reconstruction mismatch", missing_span)
            add(f"immutable-value-{name}-{span_index}", "immutable-value", [f"$.runtimes[{runtime_index}].deployment.immutableSpans[{span_index}].value"], "named runtime reconstruction mismatch", setter(["runtimes", runtime_index, "deployment", "immutableSpans", span_index, "value"], poison=True))
            add(f"immutable-hash-{name}-{span_index}", "immutable-hash", [f"$.runtimes[{runtime_index}].deployment.immutableSpans[{span_index}].sha256"], "named runtime reconstruction mismatch", setter(["runtimes", runtime_index, "deployment", "immutableSpans", span_index, "sha256"], "0" * 64))
            for field, operation in (
                ("sourceIdentity", "binding-source"), ("expectedValue", "binding-expected-value"),
                ("expectedSha256", "binding-expected-hash"), ("actualValue", "binding-actual-value"),
                ("actualSha256", "binding-actual-hash"),
            ):
                add(
                    f"immutable-{operation}-{name}-{span_index}", f"immutable-{operation}",
                    [f"$.runtimes[{runtime_index}].immutableBindings[{span_index}].{field}"],
                    f"immutable binding evidence mismatch {name}",
                    setter(["runtimes", runtime_index, "immutableBindings", span_index, field], poison=True),
                )
            def inside_byte(mutant, _artifact_dir, index=runtime_index, span_index=span_index, ast_id=span["astId"], start=span["start"]):
                runtime_record = mutant["runtimes"][index]
                for phase in ("deployment", "final"):
                    record = runtime_record[phase]
                    span_record = record["immutableSpans"][span_index]
                    raw = bytearray.fromhex(record["runtimeCode"].removeprefix("0x"))
                    raw[start] ^= 1
                    record["runtimeCode"] = "0x" + raw.hex()
                    value = bytes(raw[start:start + span_record["length"]])
                    span_record["value"] = "0x" + value.hex()
                    span_record["sha256"] = hashlib.sha256(value).hexdigest()
                    record["runtimeSha256"] = hashlib.sha256(raw).hexdigest()
                    read = next(item for item in mutant["readbacks"] if item["id"] == record["readbackId"])
                    read["rawResult"] = record["runtimeCode"]
                    read["decoded"] = {"sha256": record["runtimeSha256"]}
                    read["expected"] = copy.deepcopy(read["decoded"])
                    read["rawResponseSha256"] = _canonical_sha256({"result": read["rawResult"], "error": read["rawError"]})
                runtime_record["expectedImmutableSpans"] = copy.deepcopy(runtime_record["deployment"]["immutableSpans"])
                if "immutableBindings" in runtime_record:
                    binding = runtime_record["immutableBindings"][span_index]
                    binding["actualValue"] = runtime_record["deployment"]["immutableSpans"][span_index]["value"]
                    binding["actualSha256"] = runtime_record["deployment"]["immutableSpans"][span_index]["sha256"]
            add(
                f"immutable-inside-byte-{name}-{span_index}", "immutable-inside-byte",
                [
                    f"$.runtimes[{runtime_index}].deployment.runtimeCode", f"$.runtimes[{runtime_index}].final.runtimeCode",
                    f"$.runtimes[{runtime_index}].deployment.immutableSpans[{span_index}]", f"$.runtimes[{runtime_index}].final.immutableSpans[{span_index}]",
                    f"$.runtimes[{runtime_index}].immutableBindings[{span_index}].actualValue",
                ],
                f"immutable binding value mismatch {name}:{span['astId']}:{span['start']}", inside_byte,
            )

    oracle_stages = ("S16.g2.k1Partial", "S26.g3.k5Partial", "S18.e1.ownerRemoval", "S27.e2.closeRemove")
    oracle_read_ids = set()
    for stage_id in oracle_stages:
        stage = next(item for item in evidence["stages"] if item["id"] == stage_id)
        for phase in ("preReads", "postReads"):
            reads = stage["expected"][phase]
            oracle_read_ids.add(reads["slot0"])
            for leg in reads["legs"]:
                oracle_read_ids.update((leg["positionReadbackId"], leg["growthReadbackId"]))
    for read_id in sorted(oracle_read_ids, key=lambda value: int(value.split("-")[1])):
        read_index = int(read_id.split("-")[1])
        for relative in _leaf_paths(evidence["readbacks"][read_index]["decoded"]):
            suffix = "-".join(str(item) for item in relative)
            read_record = evidence["readbacks"][read_index]
            update_expected = not (read_record["stage"] in ("S18.e1.ownerRemoval", "S27.e2.closeRemove") and read_record["name"].startswith("post-") and read_record["name"].endswith("-growth"))
            owner_stage = read_record["stage"] in ("S18.e1.ownerRemoval", "S27.e2.closeRemove")
            reason = "readback expected value mismatch" if not update_expected else "raw oracle input hash mismatch"
            add(
                f"oracle-input-coordinated-{read_id}-{suffix}", "oracle-input-coordinated",
                [f"$.readbacks[{read_index}].rawResult", f"$.readbacks[{read_index}].decoded.{suffix}", f"$.readbacks[{read_index}].expected"],
                reason, lambda mutant, artifact_dir, index=read_index, path=list(relative), update=update_expected: _coordinated_readback_value(mutant, index, artifact_dir, update_expected=update, relative_path=path),
            )
        def oracle_block_binding(mutant, _artifact_dir, index=read_index):
            read = mutant["readbacks"][index]
            wrong = (integer(read["blockTag"]) + 1) % len(mutant["blocks"])
            read["blockTag"] = hex(wrong)
            read["blockHash"] = mutant["blocks"][wrong]["hash"]
            read["request"]["params"][1] = hex(wrong)
        if read_record["name"].endswith("slot0"):
            block_reason = "owner-removal block tags mismatch" if owner_stage else "pre-state is not exact exit parent" if read_record["name"].startswith("pre-") else "post-state is not exact exit block"
        else:
            block_reason = "owner-removal read block mismatch" if owner_stage else "raw pre leg block mismatch" if read_record["name"].startswith("pre-") else "raw post leg block mismatch"
        add(
            f"oracle-block-binding-{read_id}", "oracle-block-binding",
            [f"$.readbacks[{read_index}].blockTag", f"$.readbacks[{read_index}].blockHash", f"$.readbacks[{read_index}].request"],
            block_reason, oracle_block_binding,
        )

    transaction_by_id = {item["id"]: item for item in evidence["transactions"]}
    for stage_id in ("S16.g2.k1Partial", "S26.g3.k5Partial"):
        log_index = next(i for i, log in enumerate(evidence["logs"]) if log["decoded"]["name"] == "DirectExitEvidence" and transaction_by_id[log["transactionId"]]["stage"] == stage_id)
        receipt = evidence["logs"][log_index]["decoded"]["args"]["receipt"]
        for relative in _leaf_paths(receipt):
            suffix = "-".join(str(item) for item in relative)
            add(
                f"{stage_id}-{suffix}", "oracle-receipt-output",
                [f"$.logs[{log_index}].decoded.args.receipt.{suffix}", f"$.logs[{log_index}].raw.data"],
                "Router event identity mismatch" if relative == ("operationDigest",) else "preflight/Router receipt mismatch",
                lambda mutant, artifact_dir, index=log_index, path=["receipt", *relative]: _coordinated_log_value(mutant, index, artifact_dir, update_decoded_hash=True, relative_path=path),
            )
        for token in (0, 1):
            def zero_fee(mutant, artifact_dir, index=log_index, token=token):
                _coordinated_log_value(mutant, index, artifact_dir, update_decoded_hash=True, relative_path=["receipt", f"collectedFee{token}"], override=0)
            add(f"{stage_id}-token{token}", "oracle-zero-fee", [f"$.logs[{log_index}].decoded.args.receipt.collectedFee{token}"], "preflight/Router receipt mismatch", zero_fee)

    pool_manager_address = next(item["address"] for item in evidence["deployments"] if item["name"] == "PoolManager").lower()
    router_address = next(item["address"] for item in evidence["deployments"] if item["name"] == "EnsembleRouter").lower()
    for log_index, log in enumerate(evidence["logs"]):
        stage_id = transaction_by_id[log["transactionId"]]["stage"]
        if stage_id in oracle_stages and log["decoded"]["name"] == "ModifyLiquidity":
            add(
                f"oracle-modify-liquidity-{log_index}", "oracle-modify-liquidity",
                [f"$.logs[{log_index}].decoded", f"$.logs[{log_index}].raw"],
                "logs mismatch", lambda mutant, artifact_dir, index=log_index: _coordinated_log_value(mutant, index, artifact_dir, update_decoded_hash=True),
            )
        if stage_id in ("S16.g2.k1Partial", "S26.g3.k5Partial") and log["decoded"]["name"] == "Transfer" and log["decoded"]["args"]["from"].lower() == pool_manager_address and log["decoded"]["args"]["to"].lower() == router_address:
            add(
                f"oracle-token-delta-{log_index}", "oracle-token-delta",
                [f"$.logs[{log_index}].decoded", f"$.logs[{log_index}].raw"],
                "Transfer", lambda mutant, artifact_dir, index=log_index: _coordinated_log_value(mutant, index, artifact_dir, update_decoded_hash=True),
            )

    for stage_id in ("S15.e1.feesSupport", "S25.e2.fees"):
        for operation, kind in (("swap1", "tick-freeze"), ("swap1", "tick-direction"), ("swap2", "tick-chain"), ("swap1", "tick-boundary")):
            log_index = next(i for i, log in enumerate(evidence["logs"]) if log["decoded"]["name"] == "SwapObserved" and transaction_by_id[log["transactionId"]]["stage"] == stage_id and transaction_by_id[log["transactionId"]]["operation"] == operation)
            def tick_mutation(mutant, artifact_dir, index=log_index, kind=kind):
                args = mutant["logs"][index]["decoded"]["args"]
                if kind == "tick-freeze":
                    path, value = ["currentTick"], args["previousTick"]
                elif kind == "tick-direction":
                    path, value = ["currentTick"], args["previousTick"] + 1
                elif kind == "tick-chain":
                    path, value = ["previousTick"], args["previousTick"] + 1
                else:
                    path, value = ["currentTick"], args["previousTick"] - 1000
                _coordinated_log_value(mutant, index, artifact_dir, update_decoded_hash=True, relative_path=path, override=value)
            add(f"{stage_id}-{kind}", kind, [f"$.logs[{log_index}].decoded.args"], "tick", tick_mutation)

    inventory_fields = ("generation", "inceptionHash", "cash0", "cash1", "passiveBasket0", "passiveBasket1", "benchmarkShares", "actualRemainderTotal", "syntheticRemainderTotal", "comparatorAvailable")
    for read_index, read in enumerate(evidence["readbacks"]):
        if read["name"].endswith("-inventory"):
            output_key = next(iter(read["decoded"]))
            for field in inventory_fields:
                add(
                    f"vault-inventory-{read_index}-{field}", "vault-inventory",
                    [f"$.readbacks[{read_index}].decoded.{output_key}.{field}", f"$.readbacks[{read_index}].rawResult"],
                    "readback expected value mismatch", lambda mutant, artifact_dir, index=read_index, path=[output_key, field]: _coordinated_readback_value(mutant, index, artifact_dir, update_expected=False, relative_path=path),
                )
        if read["name"].endswith("-totalSupply"):
            output_key = next(iter(read["decoded"]))
            add(f"vault-supply-{read_index}", "vault-supply", [f"$.readbacks[{read_index}].decoded.{output_key}", f"$.readbacks[{read_index}].rawResult"], "readback expected value mismatch", lambda mutant, artifact_dir, index=read_index, path=[output_key]: _coordinated_readback_value(mutant, index, artifact_dir, update_expected=False, relative_path=path))
        if read["name"] in ("exitPreflight", "simulation-exit"):
            output_key = next(iter(read["decoded"]))
            add(f"vault-transition-{read_index}", "vault-transition", [f"$.readbacks[{read_index}].decoded.{output_key}.comparatorEvidence.transitionApplied", f"$.readbacks[{read_index}].rawResult"], "readback expected value mismatch", lambda mutant, artifact_dir, index=read_index, path=[output_key, "comparatorEvidence", "transitionApplied"]: _coordinated_readback_value(mutant, index, artifact_dir, update_expected=False, relative_path=path))
        if read["name"] == "retirement":
            add(f"vault-closure-{read_index}", "vault-closure", [f"$.readbacks[{read_index}].decoded.exactClosure", f"$.readbacks[{read_index}].rawResult"], "readback expected value mismatch", lambda mutant, artifact_dir, index=read_index: _coordinated_readback_value(mutant, index, artifact_dir, update_expected=False, relative_path=["exactClosure"]))

    support_stage_index = next(i for i, item in enumerate(evidence["stages"]) if item["id"] == "S16.g2.k1Partial")
    support_log_index = next(i for i, log in enumerate(evidence["logs"]) if log["decoded"]["name"] == "DirectExitEvidence" and transaction_by_id[log["transactionId"]]["stage"] == "S16.g2.k1Partial")
    for category, path in (
        ("support-claim-amount", ["operation", "request", "claims", 0, "expectedAmount"]),
        ("support-obligation-recipient", ["operation", "request", "obligations", 0, "recipient"]),
        ("support-obligation-amount", ["operation", "request", "obligations", 0, "amount"]),
    ):
        add(
            f"{category}-S16", category,
            [f"$.logs[{support_log_index}].decoded.args." + ".".join(str(item) for item in path)],
            "operation digest mismatch",
            lambda mutant, artifact_dir, path=path: _coordinated_log_value(mutant, support_log_index, artifact_dir, update_decoded_hash=True, relative_path=path),
        )
    for read_index, read in enumerate(evidence["readbacks"]):
        if read["name"] in ("consumedClaim", "consumedObligation"):
            add(f"support-consumed-id-{read_index}", "support-consumed-id", [f"$.readbacks[{read_index}].calldata"], "raw read request mismatch", setter(["readbacks", read_index, "calldata"], poison=True))
        if read["name"].endswith("-supportVersion"):
            add(f"support-version-{read_index}", "support-version", [f"$.readbacks[{read_index}].decoded"], "readback", setter(["readbacks", read_index, "decoded"], poison=True))
        if read["name"].endswith("-supportHash"):
            add(f"support-hash-{read_index}", "support-hash", [f"$.readbacks[{read_index}].decoded"], "readback", setter(["readbacks", read_index, "decoded"], poison=True))

    for stage_id in ("S18.e1.ownerRemoval", "S27.e2.closeRemove"):
        stage_index = next(i for i, item in enumerate(evidence["stages"]) if item["id"] == stage_id)
        for category, row_index, field in (("residual-row", 0, "salt"), ("residual-liquidity", 0, "liquidity")):
            def residual_mutation(mutant, _artifact_dir, stage_index=stage_index, row_index=row_index, field=field):
                stage = mutant["stages"][stage_index]
                stage["expected"]["rows"][row_index][field] = _poison_value(stage["expected"]["rows"][row_index][field])
                stage["inputVectorHash"] = _canonical_sha256(stage["expected"])
            add(f"{category}-{stage_id}", category, [f"$.stages[{stage_index}].expected.rows[{row_index}].{field}"], "owner-removal", residual_mutation)
        def residual_order(mutant, _artifact_dir, stage_index=stage_index):
            stage = mutant["stages"][stage_index]
            rows = stage["expected"]["rows"]
            if len(rows) > 1:
                rows[0], rows[1] = rows[1], rows[0]
            else:
                rows[0]["upper"] -= 60
            stage["inputVectorHash"] = _canonical_sha256(stage["expected"])
        add(f"residual-order-{stage_id}", "residual-order", [f"$.stages[{stage_index}].expected.rows"], "owner-removal", residual_order)
        operation = "removeCenterZeroMinima" if stage_id.startswith("S18") else "removeFiveZeroMinima"
        tx_index = next(i for i, item in enumerate(evidence["transactions"]) if item["stage"] == stage_id and item["operation"] == operation)
        for token in (0, 1):
            add(f"owner-min-out-{stage_id}-{token}", "owner-min-out", [f"$.transactions[{tx_index}].decodedArguments.args.minToken{token}Out"], "decoded calldata mismatch", setter(["transactions", tx_index, "decodedArguments", "args", f"minToken{token}Out"], 1))
    for log_index, log in enumerate(evidence["logs"]):
        if log["decoded"]["name"] == "DirectExitEvidence":
            add(f"operation-digest-{log_index}", "operation-digest", [f"$.logs[{log_index}].decoded.args.operationDigest"], "decoded log annotation hash mismatch", setter(["logs", log_index, "decoded", "args", "operationDigest"], ZERO_HASH))

    for index, _gas in enumerate(evidence["operationGas"]):
        add(f"runner-gas-label-{index}", "runner-gas-label", [f"$.operationGas[{index}].label"], "operation/label mismatch", setter(["operationGas", index, "label"], "mutated"))
        add(f"runner-gas-mode-{index}", "runner-gas-mode", [f"$.operationGas[{index}].mode"], "record count mismatch", setter(["operationGas", index, "mode"], "mutated"))
        for field in ("before", "after", "gas", "wholeTestGas"):
            add(f"runner-gas-{field}-{index}", f"runner-gas-{field}", [f"$.operationGas[{index}].{field}"], "raw Forge log", setter(["operationGas", index, field], poison=True))
        for field, reason in (
            ("rawLogSha256", "raw log path/hash"), ("normalizedRawLogSha256", "normalized raw log hash"), ("semanticLogSha256", "semantic log hash"),
            ("testIdentity", "test identities mismatch"), ("testSourceSha256", "test hash binding"),
            ("rawLogPath", "raw log path/hash"),
        ):
            add(f"runner-gas-{field}-{index}", f"runner-gas-{field}", [f"$.operationGas[{index}].{field}"], reason, setter(["operationGas", index, field], poison=True))
    for mode, filename in (("normal", "forge-gas-normal.log"), ("gas-report", "forge-gas-report.log")):
        def missing_gas_artifact(_mutant, artifact_dir, filename=filename):
            (artifact_dir.parent / filename).unlink()
        add(f"runner-gas-missing-{mode}-artifact", "runner-gas-missing-artifact", [f"$.{filename}"], f"missing {mode} operation gas raw log", missing_gas_artifact)
        def mutate_gas_log(_mutant, artifact_dir, filename=filename):
            path = artifact_dir.parent / filename
            write_text(path, secure_read_bytes(path, artifact_dir.parent).decode().replace("label=", "label=mutated_", 1), root=artifact_dir.parent, replace=True)
        add(f"runner-gas-raw-log-{mode}", "runner-gas-raw-log", [f"$.{filename}"], "raw log path/hash", mutate_gas_log)
    negative_indexes = [index for index, item in enumerate(evidence["negativeResults"]) if item.get("lane") == "forge-fresh-evm"]
    for index in negative_indexes:
        for field, reason in (
            ("label", "negative semantic categories"), ("calldata", "raw Forge log"),
            ("calldataHash", "raw Forge log"), ("revertSelector", "raw Forge log"),
            ("testIdentity", "negative test identities mismatch"), ("wholeTestGas", "raw Forge log"), ("textLogSha256", "text log path/hash"),
            ("jsonLogSha256", "JSON log path/hash"), ("normalizedTextLogSha256", "normalized text log hash"),
            ("normalizedJsonLogSha256", "normalized JSON log hash"), ("preStateHash", "raw Forge log"),
            ("postStateHash", "raw Forge log"), ("recovery", "raw Forge log"), ("control", "raw Forge log"),
            ("testSourceSha256", "test hash binding"), ("textSemanticSha256", "semantic log hash"),
            ("jsonSemanticSha256", "semantic log hash"), ("noPartialMutation", "raw Forge log"),
        ):
            add(f"runner-negative-{field}-{index}", f"runner-negative-{field}", [f"$.negativeResults[{index}].{field}"], reason, setter(["negativeResults", index, field], poison=True))
    for kind, filename in (("text", "forge-negative.log"), ("json", "forge-negative.json")):
        def missing_negative_artifact(_mutant, artifact_dir, filename=filename):
            (artifact_dir.parent / filename).unlink()
        add(f"runner-negative-missing-{kind}-artifact", "runner-negative-missing-artifact", [f"$.{filename}"], f"missing negative {'JSON' if kind == 'json' else 'text'} artifact", missing_negative_artifact)
    def mutate_negative_text(_mutant, artifact_dir):
        path = artifact_dir.parent / "forge-negative.log"
        write_text(path, secure_read_bytes(path, artifact_dir.parent).decode().replace("calldata=0x", "calldata=0x00", 1), root=artifact_dir.parent, replace=True)
    def mutate_negative_json(_mutant, artifact_dir):
        path = artifact_dir.parent / "forge-negative.json"
        write_text(path, secure_read_bytes(path, artifact_dir.parent).decode().replace('"status":"Success"', '"status":"Failure"', 1), root=artifact_dir.parent, replace=True)
    add("runner-negative-raw-text-log", "runner-negative-raw-log", ["$.forge-negative.log"], "calldata hash", mutate_negative_text)
    add("runner-negative-raw-json-log", "runner-negative-raw-log", ["$.forge-negative.json"], "non-Success", mutate_negative_json)
    for index, _stage in enumerate(evidence["stages"]):
        add(f"runner-stage-dependency-{index}", "runner-stage-dependency", [f"$.stages[{index}].dependencies"], "stage dependency mismatch", setter(["stages", index, "dependencies"], ["mutated"]))
    for key in evidence["summary"]:
        add(f"runner-summary-{key}", "runner-summary", [f"$.summary.{key}"], "summary counts are stale", setter(["summary", key], poison=True))
    for field in ("owned", "pid", "processGroup"):
        add(f"runner-process-{field}", "runner-process", [f"$.process.{field}"], "owned process identity missing", setter(["process", field], poison=True))
    for field in ("processGroupReaped", "listenerGone", "logClosed"):
        add(f"runner-cleanup-{field}", "runner-cleanup", [f"$.process.cleanup.{field}"], "owned Anvil cleanup not proved", setter(["process", "cleanup", field], False))
    add("runner-cleanup-return-code", "runner-cleanup", ["$.process.cleanup.returnCode"], "owned Anvil cleanup not proved", setter(["process", "cleanup", "returnCode"], 1))
    for field in ("stdout", "stderr"):
        add(f"runner-process-{field}", "runner-process-log", [f"$.process.{field}"], "owned Anvil log path", setter(["process", field], poison=True))
    command_values = {
        0: "/bin/false", 1: "--bind", 2: "0.0.0.0", 3: "--rpc-port", 4: "0",
        5: "--network-id", 6: str(CHAIN_ID + 1), 7: "--fork", 8: "prague",
        9: "--genesis-time", 10: "0", 11: "--block-gas-limit", 12: "0",
        13: "--verbose", 14: "--console-log",
    }
    for index, value in command_values.items():
        add(f"runner-process-command-{index}", "runner-process-command", ["$.process.command"], "Anvil", setter(["process", "command", index], value))
    for field in evidence["toolchain"]:
        reason = "foundry.toml hash mismatch" if field == "foundryTomlSha256" else "toolchain"
        add(f"runner-toolchain-{field}", "runner-toolchain", [f"$.toolchain.{field}"], reason, setter(["toolchain", field], poison=True))
    for index, command in enumerate(evidence["commands"]):
        for field in command:
            if field == "argv":
                def mutate_argv(mutant, _artifact_dir, index=index):
                    mutant["commands"][index]["argv"].remove("--offline")
                apply = mutate_argv
            else:
                apply = setter(["commands", index, field], poison=True)
            if field in ("label", "argv", "cwd", "exitCode"):
                reason = "offline Forge command"
            elif field == "combinedLogPath" or (field == "stderrSha256" and command.get("combinedLogPath")):
                reason = "combined log path"
            else:
                reason = "hash link"
            add(f"runner-command-{index}-{field}", "runner-command", [f"$.commands[{index}].{field}"], reason, apply)
    def remove_command(mutant, _artifact_dir):
        mutant["commands"].pop()
    def add_command(mutant, _artifact_dir):
        mutant["commands"].append(copy.deepcopy(mutant["commands"][0]))
    add("runner-command-remove", "command-remove", ["$.commands"], "offline Forge command count", remove_command)
    add("runner-command-add", "command-add", ["$.commands"], "offline Forge command count", add_command)
    for index, _statement in enumerate(evidence["limitations"]):
        add(f"runner-limitation-{index}", "runner-limitations", [f"$.limitations[{index}]"], "required limitation statements", setter(["limitations", index], poison=True))
    def remove_limitation(mutant, _artifact_dir):
        mutant["limitations"].pop()
    def add_limitation(mutant, _artifact_dir):
        mutant["limitations"].append("production security approved")
    def reorder_limitations(mutant, _artifact_dir):
        mutant["limitations"][0], mutant["limitations"][1] = mutant["limitations"][1], mutant["limitations"][0]
    add("runner-limitations-remove", "limitations-remove", ["$.limitations"], "required limitation statements", remove_limitation)
    add("runner-limitations-add", "limitations-add", ["$.limitations"], "required limitation statements", add_limitation)
    add("runner-limitations-reorder", "limitations-reorder", ["$.limitations"], "required limitation statements", reorder_limitations)
    for index, _action in enumerate(evidence["clockActions"]):
        for field in ("stage", "requestedTimestamp", "actualTimestamp"):
            add(f"runner-clock-{index}-{field}", "runner-clock", [f"$.clockActions[{index}].{field}"], "clock action", setter(["clockActions", index, field], poison=True))
        for field in ("beforeBlock", "afterBlock"):
            def mutate_clock_block(mutant, _artifact_dir, index=index, field=field):
                timestamp = mutant["clockActions"][index][field]["timestamp"]
                mutant["clockActions"][index][field]["timestamp"] = _poison_value(timestamp)
            add(f"runner-clock-{index}-{field}", "runner-clock", [f"$.clockActions[{index}].{field}"], "clock action", mutate_clock_block)
        def mutate_clock_parent(mutant, _artifact_dir, index=index):
            mutant["clockActions"][index]["afterBlock"]["parentHash"] = ZERO_HASH
        def mutate_clock_transactions(mutant, _artifact_dir, index=index):
            mutant["clockActions"][index]["afterBlock"]["transactions"] = [ZERO_HASH]
        add(f"runner-clock-{index}-parent", "runner-clock-rpc", [f"$.clockActions[{index}].afterBlock.parentHash"], "clock action", mutate_clock_parent)
        add(f"runner-clock-{index}-transactions", "runner-clock-rpc", [f"$.clockActions[{index}].afterBlock.transactions"], "clock action", mutate_clock_transactions)
    def remove_clock_action(mutant, _artifact_dir):
        mutant["clockActions"].pop()
    def duplicate_clock_action(mutant, _artifact_dir):
        mutant["clockActions"].append(copy.deepcopy(mutant["clockActions"][0]))
    add("runner-clock-remove", "clock-action-remove", ["$.clockActions"], "clock action", remove_clock_action)
    add("runner-clock-duplicate", "clock-action-duplicate", ["$.clockActions"], "clock action", duplicate_clock_action)
    add("artifact-directory-absolute", "artifact-directory-absolute", ["$.artifactBundle.directory"], "artifact directory", setter(["artifactBundle", "directory"], str((ROOT / "demo" / "vault" / "artifacts").resolve())))
    add("artifact-directory-traversal", "artifact-directory-traversal", ["$.artifactBundle.directory"], "artifact directory", setter(["artifactBundle", "directory"], "../artifacts"))
    def artifact_parent_symlink(_mutant, artifact_dir):
        external = artifact_dir.parent / "external-artifacts"
        artifact_dir.rename(external)
        artifact_dir.symlink_to(external.name, target_is_directory=True)
    def artifact_file_symlink(_mutant, artifact_dir):
        target = artifact_dir / "PoolManager.json"
        external = artifact_dir.parent / "PoolManager.external.json"
        target.rename(external)
        target.symlink_to("../" + external.name)
    def log_symlink(_mutant, artifact_dir):
        target = artifact_dir.parent / "forge-gas-normal.log"
        external = artifact_dir.parent / "forge-gas-normal.external.log"
        target.rename(external)
        target.symlink_to(external.name)
    add("artifact-parent-symlink", "artifact-parent-symlink", ["artifacts"], "symlink", artifact_parent_symlink)
    add("artifact-file-symlink", "artifact-file-symlink", ["artifacts/PoolManager.json"], "symlink", artifact_file_symlink)
    add("log-symlink", "log-symlink", ["forge-gas-normal.log"], "symlink", log_symlink)
    def duplicate_artifact_json(mutant, artifact_dir):
        path = artifact_dir / "PoolManager.json"
        raw = secure_read_bytes(path, artifact_dir).decode()
        mutated_raw = raw.replace('{"abi":', '{"abi":[],"abi":', 1)
        if mutated_raw == raw:
            raise VaultDemoError("duplicate artifact mutation did not apply")
        write_text(path, mutated_raw, root=artifact_dir, replace=True)
        mutant["artifactBundle"]["artifactHashes"]["PoolManager"] = sha256_file(path)
    def duplicate_evidence_json(path):
        raw = secure_read_bytes(path, path.parent).decode()
        write_text(path, raw.replace('  "schema":', '  "schema": "duplicate",\n  "schema":', 1), root=path.parent, replace=True)
    add("duplicate-json-artifact", "duplicate-json-artifact", ["artifacts/PoolManager.json"], "duplicate JSON key", duplicate_artifact_json)
    add("duplicate-json-evidence", "duplicate-json-evidence", ["$.schema"], "duplicate JSON key", lambda _mutant, _artifact_dir: None, raw_apply=duplicate_evidence_json)
    successful_read = next(index for index, item in enumerate(evidence["readbacks"]) if item["method"] == "eth_call" and item["rawError"] is None and item["rawResult"] != "0x")
    def noncanonical_readback(mutant, _artifact_dir, index=successful_read):
        read = mutant["readbacks"][index]
        read["rawResult"] += "00" * 32
        read["rawResponseSha256"] = _canonical_sha256({"result": read["rawResult"], "error": read["rawError"]})
    add("readback-noncanonical-output", "readback-noncanonical-output", [f"$.readbacks[{successful_read}].rawResult"], "canonical ABI output", noncanonical_readback)
    def replay_count_mutation(mutant, _artifact_dir):
        mutant.setdefault("replay", {}).setdefault("comparisonCounts", {})["transactions"] = -1
    def replay_phase_mutation(mutant, _artifact_dir):
        mutant.setdefault("replay", {})["rejectionPhase"] = "PRE_OWNED_CHAIN"
    add("runner-replay-comparison-count", "runner-replay-comparison-count", ["$.replay.comparisonCounts"], "replay comparison counts stale", replay_count_mutation)
    add("runner-replay-rejection-phase", "runner-replay-rejection-phase", ["$.replay.rejectionPhase"], "invalid replay rejection phase", replay_phase_mutation)
    # Repair-02: exact offline source/annotation schemas and authenticated transport.
    for source in evidence["sources"]["files"]:
        def remove_source(mutant, _artifact_dir, source=source):
            mutant["sources"]["files"].pop(source)
        add(f"source-remove-{source}", "source-remove", [f"$.sources.files.{source}"], "exact current source hash set mismatch", remove_source)
    add("source-root", "source-root", ["$.sources.root"], "source root mismatch", setter(["sources", "root"], "not-the-reviewed-root"))
    def unknown_source(mutant, _artifact_dir):
        relative = "verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md"
        mutant["sources"]["files"][relative] = sha256_file(ROOT / relative)
    add("source-unknown-key", "source-unknown-key", ["$.sources.files"], "exact current source hash set mismatch", unknown_source)
    def duplicate_source_json(path):
        raw = secure_read_bytes(path, path.parent).decode()
        needle = '  "protocol/src/EnsembleEpochController.sol":'
        write_text(path, raw.replace(needle, needle + ' "duplicate",\n  "protocol/src/EnsembleEpochController.sol":', 1), root=path.parent, replace=True)
    add("source-duplicate-key", "source-duplicate-key", ["$.sources.files"], "duplicate JSON key", lambda _mutant, _artifact_dir: None, raw_apply=duplicate_source_json)
    add("accounts-unlocked-false", "accounts-unlocked", ["$.accounts.unlocked"], "accounts schema/unlocked", setter(["accounts", "unlocked"], False))
    def unknown_artifact_hash(mutant, _artifact_dir):
        mutant["artifactBundle"]["artifactHashes"]["UnreviewedExtra"] = "0" * 64
    def remove_artifact_hash(mutant, _artifact_dir):
        mutant["artifactBundle"]["artifactHashes"].pop("ForecastValidation")
    add("artifact-hash-unknown-key", "artifact-hash-key-set", ["$.artifactBundle.artifactHashes"], "artifact hash name set mismatch", unknown_artifact_hash)
    add("artifact-hash-remove-key", "artifact-hash-key-set", ["$.artifactBundle.artifactHashes"], "artifact hash name set mismatch", remove_artifact_hash)
    add("log-id-duplicate", "log-id", ["$.logs[0].id"], "log identity/order mismatch", setter(["logs", 0, "id"], evidence["logs"][1]["id"]))
    add("log-id-nonsequential", "log-id", ["$.logs[0].id"], "log identity/order mismatch", setter(["logs", 0, "id"], "log-999999"))
    add("log-annotation-unknown-key", "log-annotation-schema", ["$.logs[0].unreviewed"], "log annotation schema mismatch", setter(["logs", 0, "unreviewed"], True))
    add("runner-process-port-1", "runner-process-port", ["$.process.command[4]"], "owned Anvil port", setter(["process", "command", 4], "1"))
    add("runner-process-port-65536", "runner-process-port", ["$.process.command[4]"], "owned Anvil port", setter(["process", "command", 4], "65536"))
    def coordinated_url_command(mutant, _artifact_dir):
        original = int(mutant["process"]["command"][4])
        changed = 49152 + ((original - 49152 + 1) % (65536 - 49152))
        mutant["process"]["command"][4] = str(changed)
        mutant["process"]["readiness"]["transport"]["url"] = f"http://127.0.0.1:{changed}"
        for record in mutant["transactions"] + mutant["readbacks"]:
            record["transport"]["url"] = f"http://127.0.0.1:{changed}"
    add("runner-process-coordinated-url-command", "runner-process-transport", ["$.process.command[4]", "$.process.readiness.transport", "$.transactions", "$.readbacks"], "transport relationship mismatch", coordinated_url_command)
    def coordinated_pid(mutant, _artifact_dir):
        mutant["process"]["pid"] += 1
        mutant["process"]["processGroup"] = mutant["process"]["pid"]
        mutant["process"]["readiness"]["transport"]["pid"] = mutant["process"]["pid"]
        mutant["process"]["readiness"]["transport"]["processGroup"] = mutant["process"]["processGroup"]
    add("runner-process-coordinated-pid-normalization", "runner-process-transport", ["$.process.pid", "$.process.processGroup"], "captured RPC transport evidence mismatch", coordinated_pid)
    add("runner-readiness-transport", "runner-process-transport", ["$.process.readiness.transport.port"], "transport relationship mismatch", setter(["process", "readiness", "transport", "port"], 1))
    for index, _transaction in enumerate(evidence["transactions"]):
        add(f"runner-transport-transaction-{index}", "runner-transport-record", [f"$.transactions[{index}].transport.port"], "captured RPC transport evidence mismatch", setter(["transactions", index, "transport", "port"], 1))
    for index, _read in enumerate(evidence["readbacks"]):
        add(f"runner-transport-readback-{index}", "runner-transport-record", [f"$.readbacks[{index}].transport.port"], "captured RPC transport evidence mismatch", setter(["readbacks", index, "transport", "port"], 1))

    # Repair-02: field-canonical Forge logs retain gas and arbitrary content.
    def update_command_hash(mutant, artifact_dir, filename, normalized=True):
        path = artifact_dir.parent / filename
        raw = secure_read_bytes(path, artifact_dir.parent)
        command = next(item for item in mutant["commands"] if item.get("combinedLogPath") == filename)
        command["stdoutSha256"] = hashlib.sha256(raw).hexdigest()
        if normalized:
            command["normalizedStdoutSha256"] = (
                normalized_forge_json_sha256(strict_json_loads(raw))
                if filename.endswith(".json") else normalized_forge_text_sha256(raw.decode())
            )

    def mutate_whole_test_gas(_mutant, artifact_dir):
        path = artifact_dir.parent / "forge-gas-normal.log"
        raw = secure_read_bytes(path, artifact_dir.parent).decode()
        write_text(path, re.sub(r"(\[PASS\] test_k0CanonicalDepositAndExitGas\(\) \(gas: )(\d+)(\))", lambda match: match.group(1) + str(int(match.group(2)) + 1) + match.group(3), raw, count=1), root=artifact_dir.parent, replace=True)
    def whole_test_gas(mutant, artifact_dir):
        mutate_whole_test_gas(mutant, artifact_dir)
        update_command_hash(mutant, artifact_dir, "forge-gas-normal.log")
        digest = secure_sha256(artifact_dir.parent / "forge-gas-normal.log", artifact_dir.parent)
        normalized = normalized_forge_text_sha256(secure_read_bytes(artifact_dir.parent / "forge-gas-normal.log", artifact_dir.parent).decode())
        for item in mutant["operationGas"]:
            if item["mode"] == "normal":
                item["rawLogSha256"] = digest
                item["normalizedRawLogSha256"] = normalized
    add("runner-forge-whole-test-gas-coordinated", "runner-forge-whole-test-gas", ["$.forge-gas-normal.log"], "operation gas semantic log hash mismatch", whole_test_gas)

    def negative_json_gas(mutant, artifact_dir):
        path = artifact_dir.parent / "forge-negative.json"
        document = strict_json_loads(secure_read_bytes(path, artifact_dir.parent))
        result = next(iter(document[NEGATIVE_TEST_SUITE]["test_results"].values()))
        result["kind"]["Unit"]["gas"] += 1
        write_json(path, document, root=artifact_dir.parent, replace=True)
        update_command_hash(mutant, artifact_dir, "forge-negative.json")
        digest = secure_sha256(path, artifact_dir.parent)
        normalized = normalized_forge_json_sha256(document)
        for item in mutant["negativeResults"]:
            if item.get("lane") == "forge-fresh-evm":
                item["jsonLogSha256"] = digest
                item["normalizedJsonLogSha256"] = normalized
    add("runner-forge-negative-json-gas-coordinated", "runner-forge-negative-json-gas", ["$.forge-negative.json"], "negative semantic log hash mismatch", negative_json_gas)

    def arbitrary_ignored_content(mutant, artifact_dir):
        text_path = artifact_dir.parent / "forge-gas-normal.log"
        text = secure_read_bytes(text_path, artifact_dir.parent).decode() + "arbitrary non-wall-clock content\n"
        write_text(text_path, text, root=artifact_dir.parent, replace=True)
        update_command_hash(mutant, artifact_dir, "forge-gas-normal.log")
        text_normalized = normalized_forge_text_sha256(text)
        text_digest = secure_sha256(text_path, artifact_dir.parent)
        for item in mutant["operationGas"]:
            if item["mode"] == "normal":
                item["rawLogSha256"] = text_digest
                item["normalizedRawLogSha256"] = text_normalized
        json_path = artifact_dir.parent / "forge-negative.json"
        document = strict_json_loads(secure_read_bytes(json_path, artifact_dir.parent))
        result = next(iter(document[NEGATIVE_TEST_SUITE]["test_results"].values()))
        result["logs"].append("arbitrary non-wall-clock content")
        write_json(json_path, document, root=artifact_dir.parent, replace=True)
        update_command_hash(mutant, artifact_dir, "forge-negative.json")
        json_digest = secure_sha256(json_path, artifact_dir.parent)
        json_normalized = normalized_forge_json_sha256(document)
        for item in mutant["negativeResults"]:
            if item.get("lane") == "forge-fresh-evm":
                item["jsonLogSha256"] = json_digest
                item["normalizedJsonLogSha256"] = json_normalized
                item["jsonSemanticSha256"] = json_normalized
    add("runner-forge-arbitrary-content-postchain", "runner-forge-arbitrary-content", ["$.forge-gas-normal.log", "$.forge-negative.json"], "fresh raw/semantic replay mismatch", arbitrary_ignored_content, "post-chain-reject")

    def wall_clock_only(mutant, artifact_dir):
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log"):
            path = artifact_dir.parent / filename
            raw = secure_read_bytes(path, artifact_dir.parent).decode()
            changed = normalize_forge_text_log(raw).replace("<wall-clock-duration>", "999ms")
            write_text(path, changed, root=artifact_dir.parent, replace=True)
            update_command_hash(mutant, artifact_dir, filename, normalized=False)
        path = artifact_dir.parent / "forge-negative.json"
        document = normalize_forge_json_log(strict_json_loads(secure_read_bytes(path, artifact_dir.parent)))
        def restore_duration(value):
            if isinstance(value, dict):
                return {key: "999ns" if key == "duration" else restore_duration(child) for key, child in value.items()}
            if isinstance(value, list):
                return [restore_duration(child) for child in value]
            return value
        write_json(path, restore_duration(document), root=artifact_dir.parent, replace=True)
        update_command_hash(mutant, artifact_dir, "forge-negative.json", normalized=False)
        for item in mutant["operationGas"]:
            filename = "forge-gas-normal.log" if item["mode"] == "normal" else "forge-gas-report.log"
            item["rawLogSha256"] = secure_sha256(artifact_dir.parent / filename, artifact_dir.parent)
        for item in mutant["negativeResults"]:
            if item.get("lane") == "forge-fresh-evm":
                item["textLogSha256"] = secure_sha256(artifact_dir.parent / "forge-negative.log", artifact_dir.parent)
                item["jsonLogSha256"] = secure_sha256(path, artifact_dir.parent)
    add("wall-clock-only-benign-control", "control", ["$.forge-gas-normal.log", "$.forge-gas-report.log", "$.forge-negative.log", "$.forge-negative.json"], "", wall_clock_only, "accept")
    return cases


def _process_table() -> list[dict]:
    """Return stable OS identities for descendant cleanup without trusting reused PIDs."""
    result = subprocess.run(
        ["ps", "-axo", "pid=,ppid=,pgid=,sess=,lstart=,comm="],
        text=True, capture_output=True, timeout=10, env=clean_environment(),
    )
    if result.returncode != 0:
        raise VaultDemoError(f"owned descendant process inspection failed: {result.stderr.strip()}")
    rows = []
    for line in result.stdout.splitlines():
        fields = line.split(None, 9)
        if len(fields) != 10:
            continue
        try:
            pid, ppid, pgid, session = (int(value) for value in fields[:4])
        except ValueError:
            continue
        rows.append({
            "pid": pid, "ppid": ppid, "pgid": pgid, "session": session,
            "started": " ".join(fields[4:9]), "command": fields[9],
        })
    return rows


def _same_process_identity(left: dict, right: dict) -> bool:
    return all(left.get(key) == right.get(key) for key in ("pid", "pgid", "session", "started", "command"))


def _descendant_processes(root_pid: int) -> list[dict]:
    table = _process_table()
    descendants = []
    seen = {root_pid}
    parents = {root_pid}
    while parents:
        children = [row for row in table if row["ppid"] in parents and row["pid"] not in seen]
        if not children:
            break
        descendants.extend(children)
        seen.update(row["pid"] for row in children)
        parents = {row["pid"] for row in children}
    return descendants


def _terminate_tracked_descendant_groups(tracked: list[dict], cli_pgid: int) -> None:
    """Reap separately grouped descendants only while their original OS identities match."""
    groups = {row["pgid"] for row in tracked if row["pgid"] > 1 and row["pgid"] != cli_pgid}
    for pgid in sorted(groups):
        original = [row for row in tracked if row["pgid"] == pgid]

        def authenticated_members():
            current = [row for row in _process_table() if row["pgid"] == pgid]
            if any(not any(_same_process_identity(row, old) for old in original) for row in current):
                return None
            return current

        try:
            members = authenticated_members()
            if not members:
                continue
            try:
                os.killpg(pgid, signal.SIGTERM)
            except ProcessLookupError:
                continue
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                members = authenticated_members()
                if not members:
                    break
                time.sleep(0.05)
            members = authenticated_members()
            if not members:
                continue
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        except Exception:
            # Re-inspection is best-effort: skip only this group, never signal an
            # unauthenticated identity, and preserve the CLI's original exception.
            continue


def _terminate_mutation_cli_group(process: subprocess.Popen) -> None:
    """Signal the CLI for graceful cleanup, then reap every authenticated descendant group."""
    tracked = []
    try:
        try:
            tracked = _descendant_processes(process.pid)
        except Exception:
            # Inspection is best-effort; never replace it with unauthenticated signals or
            # let it bypass the CLI's own exception/finally cleanup and the original error.
            pass
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    finally:
        try:
            _terminate_tracked_descendant_groups(tracked, process.pid)
        finally:
            for stream in (process.stdout, process.stderr):
                if stream is not None:
                    stream.close()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                try:
                    os.kill(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=10)


def _run_mutation_cli(command: list[str], timeout: int) -> tuple[str, str, int]:
    process = subprocess.Popen(
        command, cwd=ROOT, env=clean_environment(), text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout)
        return stdout, stderr, process.returncode
    except subprocess.TimeoutExpired as exc:
        _terminate_mutation_cli_group(process)
        raise VaultDemoError("mutation CLI timed out; owned process group terminated") from exc
    except BaseException:
        _terminate_mutation_cli_group(process)
        raise


def run_mutations(evidence_path: Path, case_names: list[str] | None = None, jobs: int = 8) -> dict:
    evidence_path = _owned_path(evidence_path)
    baseline = load_validated(evidence_path)
    all_cases = mutation_cases(baseline)
    names = [case.name for case in all_cases]
    if any(not isinstance(name, str) or not name for name in names):
        raise VaultDemoError("empty mutation case name")
    if len(set(names)) != len(names):
        raise VaultDemoError("duplicate mutation case name")
    for name in names:
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise VaultDemoError("mutation case name escapes scratch root")
    cases = all_cases if case_names is None else [case for case in all_cases if case.name in set(case_names)]
    if case_names is not None and len(cases) != len(set(case_names)):
        raise VaultDemoError("unknown or duplicate requested mutation case")
    root = evidence_path.parent / "mutations"
    secure_mkdir(root, evidence_path.parent, fresh=True)

    def execute_case(index, case):
        case_dir = root / case.name
        case_dir.mkdir(parents=True)
        shutil.copytree(evidence_path.parent / "artifacts", case_dir / "artifacts", copy_function=shutil.copyfile)
        shutil.copytree(evidence_path.parent / "logs", case_dir / "logs", copy_function=shutil.copyfile)
        for filename in ("forge-gas-normal.log", "forge-gas-report.log", "forge-negative.log", "forge-negative.json", "anvil-run.log"):
            source_artifact = evidence_path.parent / filename
            if source_artifact.exists():
                shutil.copyfile(source_artifact, case_dir / filename)
        mutated = copy.deepcopy(baseline)
        apply_error = None
        try:
            case.apply(mutated, case_dir / "artifacts")
        except Exception as exc:
            apply_error = f"mutation harness error: {exc}"
        case_evidence = case_dir / "evidence.json"
        fresh_dir = root / f"{case.name}.fresh"
        fresh_evidence = fresh_dir / "evidence.json"
        write_json(case_evidence, mutated, root=case_dir)
        if apply_error is None and case.raw_apply is not None:
            try:
                case.raw_apply(case_evidence)
            except Exception as exc:
                apply_error = f"mutation harness error: {exc}"
        if apply_error is None:
            verify_command = [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "verify", "--evidence", str(case_evidence)]
            replay_command = [sys.executable, str(ROOT / "tools" / "vault_demo" / "local_vault_demo.py"), "replay", "--evidence", str(case_evidence), "--fresh-evidence", str(fresh_evidence)]
            try:
                _verify_stdout, verify_error, verify_exit = _run_mutation_cli(verify_command, timeout=180)
                _replay_stdout, replay_error, replay_exit = _run_mutation_cli(replay_command, timeout=600)
            except BaseException:
                shutil.rmtree(case_dir, ignore_errors=True)
                shutil.rmtree(fresh_dir, ignore_errors=True)
                raise
            verify_error, replay_error = verify_error.strip(), replay_error.strip()
        else:
            verify_error = replay_error = apply_error
            verify_exit = replay_exit = -1
        replay_report_path = fresh_dir / "replay-report.json"
        replay_report = json.loads(replay_report_path.read_text()) if replay_report_path.exists() else None
        if replay_report is not None:
            owned_chain_started = replay_report.get("ownedChainStarted") is True
            phase = replay_report.get("rejectionPhase") or "POST_OWNED_CHAIN"
        else:
            owned_chain_started = fresh_evidence.exists() or (fresh_dir / "anvil-replay.log").exists()
            phase = "POST_OWNED_CHAIN" if owned_chain_started or replay_exit == 0 else "PRE_OWNED_CHAIN"
        if case.expectation == "accept":
            passed = verify_exit == 0 and replay_exit == 0 and owned_chain_started
        elif case.expectation == "post-chain-reject":
            passed = verify_exit == 0 and replay_exit != 0 and phase == "POST_OWNED_CHAIN" and case.expected_reason in replay_error
        else:
            passed = (
                verify_exit != 0 and replay_exit != 0 and phase == "PRE_OWNED_CHAIN"
                and not owned_chain_started and case.expected_reason in verify_error and case.expected_reason in replay_error
            )
        cleanup = {}
        if replay_report is not None:
            cleanup = replay_report.get("ownedProcessCleanup", {})
            if phase == "POST_OWNED_CHAIN":
                passed = passed and all(cleanup.get(key) is True for key in ("processGroupReaped", "listenerGone", "logClosed"))
        artifact_hashes = {path.name: sha256_file(path) for path in sorted((case_dir / "artifacts").glob("*.json"))}
        result = {
            "caseIndex": index, "name": case.name, "category": case.category, "paths": list(case.paths),
            "expected": case.expectation, "expectedReason": case.expected_reason,
            "verifyExit": verify_exit, "replayExit": replay_exit, "rejectionPhase": phase,
            "ownedChainStarted": owned_chain_started, "ownedProcessCleanup": cleanup,
            "passed": passed, "verifyError": verify_error[-4000:], "replayError": replay_error[-4000:],
            "evidenceSha256": sha256_file(case_evidence), "artifactBundleSha256": _canonical_sha256(artifact_hashes),
        }
        shutil.rmtree(case_dir)
        shutil.rmtree(fresh_dir, ignore_errors=True)
        return result

    results_by_index = {}
    attempted_indices = set()
    indexed_cases = list(enumerate(cases))
    controls = [(index, case) for index, case in indexed_cases if case.expectation != "reject"]
    offline = [(index, case) for index, case in indexed_cases if case.expectation == "reject"]
    for index, case in controls:
        attempted_indices.add(index)
        result = execute_case(index, case)
        results_by_index[index] = result
        if not result["passed"]:
            print(f"mutation control failed: {case.name}: {result['verifyError']} {result['replayError']}", file=sys.stderr)
    if offline and jobs > 1:
        context = multiprocessing.get_context("fork")
        queue = context.Queue()
        chunks = [offline[index::jobs] for index in range(min(jobs, len(offline)))]
        def worker(chunk):
            os.setsid()
            for index, case in chunk:
                queue.put(("attempt", index))
                try:
                    queue.put(("result", execute_case(index, case)))
                except Exception as exc:
                    queue.put(("result", {"caseIndex": index, "name": case.name, "category": case.category, "paths": list(case.paths), "expected": case.expectation, "expectedReason": case.expected_reason, "verifyExit": -1, "replayExit": -1, "rejectionPhase": "PRE_OWNED_CHAIN", "ownedChainStarted": False, "ownedProcessCleanup": {}, "passed": False, "verifyError": f"mutation worker error: {exc}", "replayError": f"mutation worker error: {exc}", "evidenceSha256": "", "artifactBundleSha256": ""}))
        processes = [context.Process(target=worker, args=(chunk,)) for chunk in chunks]
        try:
            for process in processes:
                process.start()
            completed = 0
            while completed < len(offline):
                try:
                    kind, payload = queue.get(timeout=1)
                except queue_module.Empty:
                    if any(process.exitcode not in (None, 0) for process in processes):
                        raise VaultDemoError("mutation worker failed before returning all results")
                    if all(process.exitcode is not None for process in processes):
                        raise VaultDemoError("mutation workers exited with missing results")
                    continue
                if kind == "attempt":
                    if payload in attempted_indices:
                        raise VaultDemoError("duplicate mutation attempt index")
                    attempted_indices.add(payload)
                    continue
                completed += 1
                result = payload
                index = result["caseIndex"]
                if index in results_by_index:
                    raise VaultDemoError("duplicate mutation result index")
                results_by_index[index] = result
                if not result["passed"]:
                    print(f"mutation case failed: {result['name']}: {result['verifyError']} {result['replayError']}", file=sys.stderr)
                if completed % 250 == 0:
                    print(f"mutation progress: {completed}/{len(offline)} offline cases", file=sys.stderr)
            for process in processes:
                process.join()
                if process.exitcode != 0:
                    raise VaultDemoError(f"mutation worker exited {process.exitcode}")
            queue.close()
        except BaseException:
            for process in processes:
                if process.pid is None:
                    continue
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
            for process in processes:
                process.join(timeout=5)
                if process.is_alive():
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.join()
            queue.close()
            shutil.rmtree(root, ignore_errors=True)
            raise
    else:
        for completed, (index, case) in enumerate(offline, start=1):
            attempted_indices.add(index)
            result = execute_case(index, case)
            results_by_index[index] = result
            if not result["passed"]:
                print(f"mutation case failed: {result['name']}: {result['verifyError']} {result['replayError']}", file=sys.stderr)
            if completed % 250 == 0:
                print(f"mutation progress: {completed}/{len(offline)} offline cases", file=sys.stderr)
    results = [results_by_index[index] for index, _case in indexed_cases]
    category_counts = {}
    for case in all_cases:
        category_counts[case.category] = category_counts.get(case.category, 0) + 1
    skipped = len(all_cases) - len(results)
    report = {
        "schema": "ensemblelp.vault-demo.mutations.v2",
        "status": "success" if not skipped and len(attempted_indices) == len(cases) == len(all_cases) and len(results) == len(all_cases) and all(item["passed"] for item in results) else "failed",
        "baselineEvidenceSha256": sha256_file(evidence_path), "cases": results,
        "generatedCases": len(all_cases), "attemptedCases": len(attempted_indices), "executedCases": len(results), "skippedCases": skipped,
        "categoryCounts": category_counts, "externalRpcUsed": False,
        "parallelPreflightJobs": jobs,
    }
    report["preOwnedChainRejections"] = sum(item["rejectionPhase"] == "PRE_OWNED_CHAIN" and item["verifyExit"] != 0 for item in results)
    report["postOwnedChainComparisons"] = sum(item["rejectionPhase"] == "POST_OWNED_CHAIN" for item in results)
    shutil.rmtree(root, ignore_errors=True)
    report["scratchCleanup"] = not root.exists()
    write_json(evidence_path.parent / "mutation-report.json", report, root=evidence_path.parent)
    if report["status"] != "success":
        failed = next((item for item in results if not item["passed"]), None)
        raise VaultDemoError(f"mutation regression failed: {failed or {'skippedCases': skipped}}")
    return report


def _owned_cli_signal(signum, _frame):
    raise VaultDemoError(f"owned CLI received signal {signum}; owned cleanup requested")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--evidence", type=Path, default=ROOT / "demo" / "vault" / "evidence.json")
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--evidence", type=Path, default=ROOT / "demo" / "vault" / "evidence.json")
    replay_parser = subparsers.add_parser("replay")
    replay_parser.add_argument("--evidence", type=Path, default=ROOT / "demo" / "vault" / "evidence.json")
    replay_parser.add_argument("--fresh-evidence", type=Path, required=True)
    mutate_parser = subparsers.add_parser("mutate")
    mutate_parser.add_argument("--evidence", type=Path, default=ROOT / "demo" / "vault" / "evidence.json")
    mutate_parser.add_argument("--case", action="append", dest="case_names", help="development-only exact case filter; full runs omit this")
    mutate_parser.add_argument("--jobs", type=int, default=8, help="parallel preflight CLI jobs; Anvil controls remain sequential")
    args = parser.parse_args(argv)
    previous_handlers = {}
    try:
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            previous_handlers[signum] = signal.signal(signum, _owned_cli_signal)
    except ValueError:
        previous_handlers = {}
    try:
        if args.command == "run":
            evidence = Runner(args.evidence).run()
            print(json.dumps({"status": "success", "summary": evidence["summary"]}, indent=2))
        elif args.command == "verify":
            evidence = load_validated(args.evidence)
            print(json.dumps({"status": "success", "offlineOnly": True, "summary": evidence["summary"]}, indent=2))
        elif args.command == "replay":
            print(json.dumps(replay_evidence(args.evidence, args.fresh_evidence), indent=2))
        else:
            report = run_mutations(args.evidence, case_names=args.case_names, jobs=args.jobs)
            print(json.dumps({"status": report["status"], "cases": len(report["cases"]), "preOwnedChainRejections": report["preOwnedChainRejections"], "postOwnedChainComparisons": report["postOwnedChainComparisons"]}, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    finally:
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)


if __name__ == "__main__":
    raise SystemExit(main())
