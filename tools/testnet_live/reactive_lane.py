"""Reactive keeper exercise on testnet (issue #6): Lasna Reactive contract + destination adapter on an LP lane.

What it does, in order (every step journaled in ``deployments/reactive/state.json`` so a re-run resumes):

1. Preflight: chain IDs, official faucet / callback-proxy runtime hashes, hook phase and owner, balances.
2. Fund the Lasna deployer with lREACT through the official Reactive faucet contract (``request(address)``).
3. Reset the already-FINALIZED epoch on the lane and open a NEW epoch, then drive commit -> reveal -> lock -> apply
   so the epoch is ACTIVE (the keeper spec requires an already-open, validated epoch before the RC is deployed).
4. Deploy the Reactive contract on Lasna, deploy the adapter on the lane, arm the RC (``setCallback``), fund both.
5. Wait for the Reactive Network to deliver the Cron100-driven callbacks. The runner NEVER calls ``requestClose`` or
   ``finalizeManual`` itself on the callback path; the manual fallback is a separate, explicitly labelled command.
6. Collect evidence (events, receipts, finality) into ``deployments/reactive/``.

Safety: testnet chain IDs only; signing uses the encrypted Foundry keystores via ``tools.testnet_live.lane.Wallets``
(passwords never touch a command line or the environment); lREACT purchases are capped far below the faucet's 5 ETH
limit; every faucet / proxy address is checked against the first-party documentation constants below AND the
runtime-code hash before any value is sent.

Usage (repository root)::

    python3 -m tools.testnet_live.reactive_lane --fork       # rehearse the lane side on an owned Anvil fork
    python3 -m tools.testnet_live.reactive_lane --live       # real testnet transactions (resumable)
    python3 -m tools.testnet_live.reactive_lane --verify     # receipts + finalized-head check, writes verify.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import signal
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import URLError

from tools.demo.local_demo import parse_bytes_label
from tools.testnet_live.lane import (
    LANES,
    PHASES,
    ROOT,
    Fork,
    Lane,
    LaneError,
    Rpc,
    Wallets,
    run,
)

OUTPUT = ROOT / "deployments" / "reactive"
SOURCE_LANE = "ethereum-sepolia"

# --- Frozen constants (docs/agents/REACTIVE-IMPLEMENTATION-02.md section 3.3; official Reactive docs) --------------------
LASNA = {
    "chainId": 5318007,
    "rpc": "https://lasna-rpc.rnk.dev/",
    "explorer": "https://lasna.reactscan.net",
    "system": "0x8888888888888888888888888888888888888888",
    "cronEmitter": "0x0000000000000000000000000000000000fffFfF",
    "cron100Topic0": "0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70",
    "systemRuntimeBytes": 239,
}
# https://dev.reactive.network/origins-and-destinations (callback proxies) and
# https://dev.reactive.network/reactive-mainnet ("Get Testnet REACT": faucet contracts).
# One Cron100 subscription. EnsembleEpochReactive requests the constructor lane plus up to two
# extra destinations from that same react(). Each destination still needs its own adapter.
# The three proxies share one 218-byte runtime (sha256 below). Unichain Sepolia has no faucet.
PROXY_RUNTIME_SHA256 = "f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3"
REACTIVE_LANES = {
    "ethereum-sepolia": {
        "callbackProxy": "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4",
        "callbackProxyRuntimeSha256": PROXY_RUNTIME_SHA256,
        "faucet": "0x9b9BB25f1A81078C544C829c5EB7822d747Cf434",
        "faucetRuntimeSha256": "873407a3732b034e94edc2a16c299158a4711dc4a1fb1d2adfc46adff8771b2b",
        "docs": ["https://dev.reactive.network/origins-and-destinations", "https://dev.reactive.network/reactive-mainnet"],
    },
    "base-sepolia": {
        "callbackProxy": "0x476F44b11F5C942c58f4c8E3d0300E5710743585",
        "callbackProxyRuntimeSha256": PROXY_RUNTIME_SHA256,
        "faucet": "0x2afaFD298b23b62760711756088F75B7409f5967",
        "faucetRuntimeSha256": "b9da04a64b51c5007ddc79ef286c6a37ca21d7e8fc821ca0c962ea7e4bf4de6f",
        "docs": ["https://dev.reactive.network/origins-and-destinations", "https://dev.reactive.network/reactive-mainnet"],
    },
    "unichain-sepolia": {
        "callbackProxy": "0x775c9B990ADe401060B78D0e98684eEf8d2466C1",
        "callbackProxyRuntimeSha256": PROXY_RUNTIME_SHA256,
        "docs": ["https://dev.reactive.network/origins-and-destinations"],
    },
}
KEEP_EPOCH_SIGNATURE = "keepEpoch(address,address,uint64,bytes32,bytes32)"
KEEP_EPOCH_SELECTOR = "0xeecbeb07"
POSTBACK_SIGNATURE = "getCallbacks(uint256)((uint256,address,uint256,uint256,uint256,bytes)[])"
CALLBACK_GAS_LIMIT = 2_550_000  # raised from 600000 by the 2026-12-03 owner decision (HOOK-10-REACTIVE-GAS-DESIGN-03)
# Node-side Ethereum Sepolia measurement behind the limit (Forge under-measures this path about 4x): with epoch 3's Hook state
# reconstructed from storage on the live node, the proxy's deliverCallback applied FINALIZE_MANUAL from this limit up and
# failed (CallbackFailure) just below it; bisected to within 500 (fails at 2,003,125; verification/reactive-gas-fix/prefinalize-state-simulation.json).
LIVE_PROXY_PATH_MIN_GAS = 2_003_515
LIVE_ADAPTER_FRAME_GAS = 1_736_968  # gas the adapter frame used for the same finalize (adapter-level simulation)
GAS_MARGIN_PERCENT = 25
CALLBACK_GAS_MINIMUM = 100_000  # Reactive documented minimum
DESTINATION_TX_GAS_CAP = 16_777_216  # EIP-7825 per-transaction cap
MAX_REQUESTS = 20
FAUCET_RATE = 100  # lREACT per ETH (official page)
FAUCET_DOC_MAX_WEI = 5 * 10**18  # official per-transaction maximum
FUND_WEI = 5 * 10**16  # 0.05 ETH -> 5 lREACT
FUND_CAP_WEI = 10**17  # this tool refuses anything above 0.1 ETH
RC_RESERVE_WEI = 5 * 10**17  # lREACT deposited as system reserves for the RC (run 01: 2.0, run 02: 1.0; a tick costs ~0.012)
ADAPTER_RESERVE_WEI = 5 * 10**15  # ETH deposited at the callback proxy for the adapter (a ~2.5M-gas callback costs far less at observed prices)
RC_RESERVE_CAP_WEI = 3 * 10**18
ADAPTER_RESERVE_CAP_WEI = 2 * 10**16
MIN_REUSE_LREACT_WEI = 3 * 10**17 + RC_RESERVE_WEI  # skip the faucet when the deployer already holds this much on Lasna
LEGACY_PARAMETERS = {"rcReserveWei": 2 * 10**18, "adapterReserveWei": 5 * 10**15, "callbackGasLimit": 600000}
OBSERVATION_SECONDS = 600

TOPIC_APPLIED = "0x9850d88c84f7dc0f50190ca2f801d1f974fa75ef4d8a945d72de35e18c064603"
TOPIC_IGNORED = "0x81b2f7c8cebdc5d079b4cc24bf549ae88e7723182f671ebb951f8b85a8046fea"
TOPIC_CALLBACK_REQUESTED = "0xf74a39c3a03f8992b9db59cd39c52e9664d94a3bd1d267e849a5d7a2844ed26f"
TOPIC_CALLBACK_FAILURE = "0xc8313f695443128e273f1edfcec40b94b7deea8dfbeafd0043290d6601d999db"  # CallbackFailure(address indexed,bytes)
ACTIONS = {0: "NONE", 1: "REQUEST_CLOSE", 2: "FINALIZE_MANUAL"}
OUTCOMES = {0: "DUPLICATE", 1: "NOT_DUE", 2: "PHASE_NOT_ACTIONABLE", 3: "ALREADY_SATISFIED"}


# --- pure helpers (unit-tested) ---------------------------------------------------------------------------------------
def lreact_for_wei(wei: int) -> int:
    """Faucet conversion: 1 ETH -> 100 lREACT, in wei units."""
    return wei * FAUCET_RATE


def check_funding_amount(wei: int) -> int:
    if not isinstance(wei, int) or wei <= 0:
        raise LaneError("funding amount must be a positive integer wei value")
    if wei > FUND_CAP_WEI:
        raise LaneError(f"funding amount {wei} wei exceeds this tool's {FUND_CAP_WEI} wei cap")
    if wei > FAUCET_DOC_MAX_WEI:
        raise LaneError("amount exceeds the faucet's documented 5 ETH per-transaction maximum")
    return wei


def required_callback_gas() -> int:
    """Smallest live callback limit that finalized through the proxy, plus the safety margin, rounded up."""
    return -(-LIVE_PROXY_PATH_MIN_GAS * (100 + GAS_MARGIN_PERCENT) // 100)


def check_callback_gas(limit: int) -> int:
    """Refuse to deploy an RC whose callback gas limit cannot cover the measured finalize path."""
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < CALLBACK_GAS_MINIMUM or limit > DESTINATION_TX_GAS_CAP:
        raise LaneError("callback gas limit outside Reactive's minimum and the destination per-transaction cap")
    if limit < required_callback_gas():
        raise LaneError(f"callback gas limit {limit} is below the measured requirement {required_callback_gas()}; stop")
    return limit


def merged_parameters(recorded: dict | None) -> dict:
    """Per-run parameters: what the run recorded at start, over the legacy values of runs that recorded nothing."""
    return {**LEGACY_PARAMETERS, **(recorded or {})}


REACTIVE_CALLBACK_SIGNER = "0xF9F61C1D3325E2D4ABB55DD9E0DB84F7A0D914B0"  # sender of every delivered callback in run 02
PROXY_RESERVED_GAS_ASSUMED = 200_000  # _extraGas + _maxChargeGas the margin analysis assumes (read from the proxy at preflight)
GRACE_SECONDS = 30  # callbackGracePeriod the ReactiveTestnet script opens epochs with (TestnetDemo._config default)
SIMULATION_GAS_PRICE_WEI = 991  # validator price observed in run 02; without a price the proxy skips its charge and gasUsed is ~22.5k low
GAS_PROBE_LIMITS = (600_000, 1_000_000, 1_500_000, 1_700_000, 1_750_000, 2_000_000, 2_010_000, 2_300_000, 2_550_000)


def check_proxy_overhead(extra_gas: int, max_charge_gas: int) -> int:
    """The gas analysis assumes the proxy withholds at most PROXY_RESERVED_GAS_ASSUMED; the proxy is upgradeable, so re-read it."""
    reserved = extra_gas + max_charge_gas
    if reserved > PROXY_RESERVED_GAS_ASSUMED:
        raise LaneError(f"callback proxy now withholds {reserved} gas (> {PROXY_RESERVED_GAS_ASSUMED} assumed); re-measure before deploying")
    return reserved


def classify_simulated_call(call: dict) -> str:
    """Name what an ``eth_simulateV1`` call did on the finalize path, from its status and logs (never from status alone)."""
    topics = [(log["topics"][0].lower(), log.get("data", "0x")) for log in call.get("logs", [])]
    if call.get("status") != "0x1":
        return "REVERT"
    for topic, data in topics:
        if topic == TOPIC_CALLBACK_FAILURE:
            return "CALLBACK_FAILURE"
    for topic, data in topics:
        if topic == TOPIC_APPLIED:
            words = [int(data[2 + i:2 + i + 64], 16) for i in range(0, len(data) - 2, 64)]
            return "APPLIED_" + ACTIONS.get(words[0], "UNKNOWN") if words else "APPLIED_UNKNOWN"
        if topic == TOPIC_IGNORED:
            words = [int(data[2 + i:2 + i + 64], 16) for i in range(0, len(data) - 2, 64)]
            return "IGNORED_" + OUTCOMES.get(words[0], "UNKNOWN") if words else "IGNORED_UNKNOWN"
    return "NO_LOG"


def bisect_threshold(probe, failing: int, passing: int, resolution: int = 1000, max_steps: int = 40) -> dict:
    """Bisect the smallest passing limit. ``probe(limit) -> bool``.

    Bisection narrows ``low < high`` by construction, so the recorded steps cannot reveal a non-monotone probe. The bracket
    ends are therefore re-probed once at the end: ``verified`` is true only if ``low`` still fails and ``high`` still passes.
    """
    steps = []
    low, high = failing, passing
    for _ in range(max_steps):
        if high - low <= resolution:
            break
        mid = (low + high) // 2
        ok = probe(mid)
        steps.append({"gasLimit": mid, "ok": ok})
        if ok:
            high = mid
        else:
            low = mid
    verified = (not probe(low)) and probe(high)
    return {"lowestFailing": low, "minimumPassing": high, "steps": steps, "verified": verified, "resolution": resolution}


def delivery_calldata(*, chain_id: int, recipient: str, gas_limit: int, payload: str) -> str:
    """The proxy's ``deliverCallback(uint8,bytes)`` calldata exactly as validators send it (verified against run 02)."""
    import subprocess as _subprocess

    config = _subprocess.run(["cast", "abi-encode", "f((uint256,address,uint64,bytes))", f"({chain_id},{recipient},{gas_limit},{payload})"],
                             capture_output=True, text=True, check=True).stdout.strip()
    return _subprocess.run(["cast", "calldata", "deliverCallback(uint8,bytes)", "0", config],
                           capture_output=True, text=True, check=True).stdout.strip()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def code_sha256(code_hex: str) -> str:
    return sha256_hex(bytes.fromhex(code_hex.removeprefix("0x")))


def tuple_arg(values: list) -> str:
    """Render a Solidity struct constructor argument for ``forge create --constructor-args``."""
    return "(" + ",".join(str(value) for value in values) + ")"


def rc_constructor_arg(*, destination_chain_id: int, hook: str, pool_id: str, epoch: int, config_hash: str,
                       max_requests: int = MAX_REQUESTS) -> str:
    """``ReactiveLaneConfig`` field order from ReactiveKeeperTypes.sol."""
    return tuple_arg([destination_chain_id, hook, pool_id, epoch, config_hash, max_requests])


def adapter_constructor_arg(*, destination_chain_id: int, callback_proxy: str, reactive: str, hook: str, pool_id: str,
                            epoch: int, config_hash: str) -> str:
    """``AdapterLaneConfig`` field order from ReactiveKeeperTypes.sol."""
    return tuple_arg([destination_chain_id, callback_proxy, reactive, hook, pool_id, epoch, config_hash])


def word(value: str) -> str:
    return "0x" + value.removeprefix("0x").rjust(64, "0")


def decode_adapter_log(log: dict) -> dict | None:
    """Decode an ``EpochKeepApplied`` / ``EpochKeepIgnored`` log (indexed requestKey, hook, epoch)."""
    topics = log.get("topics") or []
    if len(topics) != 4:
        return None
    data = log.get("data", "0x").removeprefix("0x")
    words = [int(data[i:i + 64], 16) for i in range(0, len(data), 64)]
    base = {
        "requestKey": topics[1],
        "hook": "0x" + topics[2][-40:],
        "epoch": int(topics[3], 16),
        "transactionHash": log["transactionHash"],
        "blockNumber": int(log["blockNumber"], 16) if isinstance(log["blockNumber"], str) else log["blockNumber"],
        "logIndex": int(log["logIndex"], 16) if isinstance(log["logIndex"], str) else log["logIndex"],
    }
    if topics[0].lower() == TOPIC_APPLIED and len(words) == 4:
        return {**base, "event": "EpochKeepApplied", "action": ACTIONS.get(words[0], str(words[0])),
                "priorPhase": PHASES[words[1]], "resultingPhase": PHASES[words[2]], "expectedConfigHash": word(hex(words[3]))}
    if topics[0].lower() == TOPIC_IGNORED and len(words) == 2:
        return {**base, "event": "EpochKeepIgnored", "outcome": OUTCOMES.get(words[0], str(words[0])),
                "observedPhase": PHASES[words[1]]}
    return None


def decode_callback_requested(log: dict) -> dict | None:
    """Decode the RC's ``EpochCallbackRequested`` log (indexed requestKey, callback, hook)."""
    topics = log.get("topics") or []
    if len(topics) != 4 or topics[0].lower() != TOPIC_CALLBACK_REQUESTED:
        return None
    data = log.get("data", "0x").removeprefix("0x")
    words = [int(data[i:i + 64], 16) for i in range(0, len(data), 64)]
    if len(words) != 9:
        return None
    return {
        "requestKey": topics[1],
        "callback": "0x" + topics[2][-40:],
        "hook": "0x" + topics[3][-40:],
        "epoch": words[0],
        "expectedConfigHash": word(hex(words[1])),
        "destinationChainId": words[2],
        "cronBlockNumber": words[3],
        "cronBlockHash": word(hex(words[4])),
        "cronTxHash": word(hex(words[5])),
        "cronLogIndex": words[6],
        "gasLimit": words[7],
        "remainingRequests": words[8],
        "transactionHash": log["transactionHash"],
        "blockNumber": int(log["blockNumber"], 16) if isinstance(log["blockNumber"], str) else log["blockNumber"],
    }


def decode_callback_failure(log: dict) -> dict | None:
    """Decode the callback proxy's ``CallbackFailure(address indexed recipient, bytes payload)`` log."""
    topics = log.get("topics") or []
    if len(topics) != 2 or topics[0].lower() != TOPIC_CALLBACK_FAILURE:
        return None
    data = bytes.fromhex(log.get("data", "0x").removeprefix("0x"))
    if len(data) < 64 or int.from_bytes(data[:32], "big") != 32:
        return None
    length = int.from_bytes(data[32:64], "big")
    payload = data[64:64 + length]
    if len(payload) != length or length != 164 or payload[:4].hex() != KEEP_EPOCH_SELECTOR.removeprefix("0x"):
        return None
    return {
        "recipient": "0x" + topics[1][-40:],
        "requestKey": "0x" + payload[-32:].hex(),
        "injectedReactive": "0x" + payload[16:36].hex(),
        "transactionHash": log["transactionHash"],
        "blockNumber": int(log["blockNumber"], 16) if isinstance(log["blockNumber"], str) else log["blockNumber"],
    }


def spend(before: int, after: int) -> int:
    return before - after


class ReactiveRun(Lane):
    """Reactive keeper stages layered on the existing lane runner (same signing, retry and settle-delay behavior)."""

    script_target = "script/ReactiveTestnet.s.sol:ReactiveTestnet"
    script_file = "ReactiveTestnet.s.sol"

    def __init__(self, name: str, *, live: bool, url: str, lasna_url: str | None, wallets: Wallets, output: Path):
        super().__init__(name, live=live, url=url, wallets=wallets, output=output)
        self.reactive_lane = REACTIVE_LANES[name]
        self.lasna = Rpc(lasna_url) if lasna_url else None
        self.state.setdefault("reactive", {})
        self.state.setdefault("lasnaTxs", [])

    # -- plumbing ---------------------------------------------------------------------------------------------------
    def reactive(self) -> dict:
        return self.state["reactive"]

    def load_lane_environment(self) -> None:
        """Use the retained, finalized lane record as the source of the hook and its dependencies."""
        source = json.loads((ROOT / "deployments" / self.name / "live" / "summary.json").read_text())
        if source["chainId"] != self.lane["chainId"] or source["finalEpochState"]["phase"] != 5:
            raise LaneError("expected the retained finalized deployment for this lane")
        contracts = source["contracts"]
        if self.state["env"].get("LIVE_HOOK"):
            if (self.state["env"]["LIVE_HOOK"].lower() != contracts["EnsembleHook"].lower()
                    or self.state["pool_id"].lower() != source["poolId"].lower()):
                raise LaneError("this journal targets a different hook or pool; preserve it and use a fresh --run")
            return
        self.state["chainId"] = source["chainId"]
        self.state["env"] = {
            "LIVE_HOOK": contracts["EnsembleHook"],
            "LIVE_ROUTER": contracts["EnsembleRouter"],
            "LIVE_SCORING": contracts["EnsembleScoring"],
            "LIVE_SWAP_ROUTER": contracts["SwapHelper"],
            "LIVE_TOKEN0": contracts["tokens"]["token0"],
            "LIVE_TOKEN1": contracts["tokens"]["token1"],
        }
        self.state["libraries"] = dict(contracts["libraries"])
        self.state["pool_id"] = source["poolId"]
        self.save()

    def record_tx(self, stage: str, tx_hash: str, chain: str = "lane", **extra) -> None:
        item = {"stage": stage, "hash": tx_hash, "chain": chain, **extra}
        (self.state["lasnaTxs"] if chain == "lasna" else self.state["txs"]).append(item)
        self.save()

    def cast(self, args: list[str], *, url: str, signer: bool = False, attempts: int = 4) -> str:
        """Run ``cast``. Reads retry; signing calls NEVER retry here (see ``guarded_signing``)."""
        cmd = [shutil.which("cast") or "cast", *args, "--rpc-url", url]
        if signer:
            cmd += self.wallets.deployer_args()
            attempts = 1
        for attempt in range(1, attempts + 1):
            process = run(cmd, check=False)
            if process.returncode == 0:
                return process.stdout.strip()
            text = process.stdout + process.stderr
            if attempt < attempts:
                time.sleep(4)
                continue
            raise LaneError(f"cast {' '.join(args[:2])} failed ({process.returncode}): {text[-1500:]}")
        raise LaneError("unreachable")

    def pending_nonce(self, rpc: Rpc) -> int:
        return int(rpc.call("eth_getTransactionCount", [self.wallets.address("deployer"), "pending"]), 16)

    def begin_inflight(self, stage: str, chain: str, rpc: Rpc) -> None:
        """Journal the intent to sign BEFORE signing. A leftover entry means a previous attempt may have been broadcast."""
        pending = self.reactive().get("inflight")
        if pending:
            raise LaneError(f"a previous signing attempt ({pending['stage']} on {pending['chain']}, pending nonce {pending['nonceBefore']}) may have "
                            "been broadcast and was never confirmed. Inspect the deployer's transactions, then run with --clear-inflight")
        self.reactive()["inflight"] = {"stage": stage, "chain": chain, "nonceBefore": self.pending_nonce(rpc), "wall": int(time.time())}
        self.save()

    def end_inflight_unless_broadcast(self, error: LaneError) -> None:
        """Failures proven not to have been broadcast release the journal entry; possible broadcasts keep it."""
        if "NOT retrying" not in str(error):
            self.reactive().pop("inflight", None)
            self.save()

    def guarded_signing(self, rpc: Rpc, attempt_fn, label: str, attempts: int = 4):
        """Retry a signing command only when it provably sent nothing.

        A failure that happens after broadcast (for example a 429 while waiting for the receipt) must not be retried: a
        second attempt would use the next nonce and send the value-moving call twice. After every failure we wait for the
        load-balanced RPC to settle and retry only if the deployer's pending nonce did not move.
        """
        transient = ("nonce too low", "block not found", "429", "timed out", "connection")
        for attempt in range(1, attempts + 1):
            before = self.pending_nonce(rpc)
            try:
                return attempt_fn()
            except LaneError as error:
                text = str(error)
                time.sleep(15)
                moved = self.pending_nonce(rpc) != before
                if moved:
                    raise LaneError(f"{label}: the transaction may have been broadcast (nonce moved); NOT retrying. "
                                    f"Inspect the account before re-running. Original error: {text[-800:]}") from error
                if any(token in text.lower() for token in transient) and attempt < attempts:
                    self.log(f"{label}: transient RPC error with no broadcast; retry {attempt}/{attempts - 1}")
                    continue
                raise

    def view(self, address: str, signature: str, *args: str, url: str | None = None) -> str:
        return self.cast(["call", address, signature, *args], url=url or self.url)

    def settle_nonce(self, rpc: Rpc, address: str, timeout: int = 120) -> None:
        """Wait until the node has no pending transaction from ``address`` (stale-nonce lesson from the lane runner)."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            latest = int(rpc.call("eth_getTransactionCount", [address, "latest"]), 16)
            pending = int(rpc.call("eth_getTransactionCount", [address, "pending"]), 16)
            if latest == pending:
                time.sleep(4)
                return
            time.sleep(4)
        raise LaneError(f"pending transaction from {address} did not settle")

    def send(self, stage: str, to: str, signature: str, *args: str, value_wei: int = 0, chain: str = "lane") -> dict:
        rpc, url = (self.lasna, self.lasna.url) if chain == "lasna" else (self.rpc, self.url)
        self.expect_chain(rpc, chain)
        self.settle_nonce(rpc, self.wallets.address("deployer"))
        command = ["send", to, signature, *args, "--json", "--value", str(value_wei)]
        self.begin_inflight(stage, chain, rpc)
        try:
            receipt = json.loads(self.guarded_signing(rpc, lambda: self.cast(command, url=url, signer=True), stage))
        except LaneError as error:
            self.end_inflight_unless_broadcast(error)
            raise
        self.reactive().pop("inflight", None)
        if receipt.get("status") not in ("0x1", 1, "1"):
            raise LaneError(f"{stage} reverted: {receipt.get('transactionHash')}")
        self.record_tx(stage, receipt["transactionHash"], chain, gasUsed=int(receipt["gasUsed"], 16) if isinstance(receipt["gasUsed"], str) else receipt["gasUsed"])
        self.log(f"{stage}: {receipt['transactionHash']}")
        return receipt

    def create(self, stage: str, contract: str, constructor_arg: str, *, chain: str = "lane", value_wei: int = 0) -> dict:
        rpc, url = (self.lasna, self.lasna.url) if chain == "lasna" else (self.rpc, self.url)
        self.expect_chain(rpc, chain)
        self.settle_nonce(rpc, self.wallets.address("deployer"))
        cmd = [shutil.which("forge") or "forge", "create", contract, "--broadcast", "--rpc-url", url, "--offline", "--json",
               "--value", str(value_wei), *self.wallets.deployer_args(), "--constructor-args", constructor_arg]

        def attempt() -> dict:
            process = run(cmd, check=False)
            if process.returncode != 0:
                raise LaneError(f"forge create {contract} failed: {(process.stdout + process.stderr)[-2000:]}")
            return json.loads(process.stdout)

        self.begin_inflight(stage, chain, rpc)
        try:
            result = self.guarded_signing(rpc, attempt, stage)
        except LaneError as error:
            self.end_inflight_unless_broadcast(error)
            raise
        receipt = rpc.receipt(result["transactionHash"])
        deadline = time.time() + 120
        while receipt is None and time.time() < deadline:
            time.sleep(3)
            receipt = rpc.receipt(result["transactionHash"])
        if receipt is None or receipt["status"] != "0x1":
            raise LaneError(f"{stage} deployment did not succeed: {result['transactionHash']}")
        self.reactive().pop("inflight", None)
        self.record_tx(stage, result["transactionHash"], chain, gasUsed=int(receipt["gasUsed"], 16), contractAddress=result["deployedTo"])
        self.log(f"{stage}: {result['deployedTo']} ({result['transactionHash']})")
        return {**result, "receipt": receipt}

    def script_stage(self, stage: str, signature: str, extra_env: dict | None = None, *, broadcast: bool = True):
        if broadcast:
            self.expect_chain(self.rpc, "lane")
        return super().script_stage(stage, signature, extra_env, broadcast=broadcast)

    def expect_chain(self, rpc: Rpc, chain: str) -> None:
        expected = LASNA["chainId"] if chain == "lasna" else self.lane["chainId"]
        actual = rpc.chain_id()
        if actual != expected:
            raise LaneError(f"wrong chain for {chain}: expected {expected}, got {actual}")

    # -- stages -----------------------------------------------------------------------------------------------------
    def keeper_preflight(self) -> None:
        self.preflight()
        check_callback_gas(CALLBACK_GAS_LIMIT)
        info = self.reactive_lane
        checks = [("callback proxy", info["callbackProxy"], info["callbackProxyRuntimeSha256"])]
        if "faucet" in info:
            checks.insert(0, ("faucet", info["faucet"], info["faucetRuntimeSha256"]))
        for label, address, expected in checks:
            code = self.rpc.call("eth_getCode", [address, "latest"])
            if code in ("0x", "") or code_sha256(code) != expected:
                raise LaneError(f"{label} {address} runtime code does not match the reviewed hash; stop")
        proxy = info["callbackProxy"]
        extra = int(self.view(proxy, "_extraGas()(uint256)").split()[0])
        max_charge = int(self.view(proxy, "_maxChargeGas()(uint256)").split()[0])
        coeff = int(self.view(proxy, "_gasPriceCoeffPer1000()(uint256)").split()[0])
        check_proxy_overhead(extra, max_charge)
        self.reactive()["proxyParameters"] = {"_extraGas": extra, "_maxChargeGas": max_charge, "_gasPriceCoeffPer1000": coeff}
        if self.lasna is not None:
            if self.lasna.chain_id() != LASNA["chainId"]:
                raise LaneError("Lasna RPC reports the wrong chain ID")
            system = self.lasna.call("eth_getCode", [LASNA["system"], "latest"])
            if (len(system) - 2) // 2 != LASNA["systemRuntimeBytes"]:
                raise LaneError("Lasna system contract runtime size changed; stop")
            if self.lasna.call("eth_getCode", [LASNA["cronEmitter"], "latest"]) in ("0x", ""):
                raise LaneError("Lasna cron emitter has no code")
        hook = self.state["env"]["LIVE_HOOK"]
        owner = self.view(hook, "owner()(address)").lower()
        if owner != self.wallets.address("deployer").lower():
            raise LaneError("hook owner is not the deployer role")
        self.log("preflight ok: faucet/proxy runtime hashes, Lasna system contract, hook owner")

    def fund_lasna(self) -> None:
        if self.done("fund-lasna"):
            return
        deployer = self.wallets.address("deployer")
        before_lasna = self.lasna.balance(deployer)
        funding = self.reactive().setdefault("funding", {})
        if not funding.get("transaction") and before_lasna >= MIN_REUSE_LREACT_WEI:
            funding.update({"reused": True, "lasnaBalanceWei": before_lasna,
                            "note": "existing Lasna balance covers this run; no faucet request was sent"})
            self.log(f"Lasna balance {before_lasna / 1e18:.4f} lREACT is enough; not calling the faucet")
            self.save()
            self.mark("fund-lasna")
            return
        faucet = self.reactive_lane.get("faucet")
        if not faucet:
            raise LaneError("Lasna balance is short and this lane has no Reactive faucet; stop")
        amount = check_funding_amount(FUND_WEI)
        if not funding.get("transaction"):
            before_l1 = self.rpc.balance(deployer)
            receipt = self.send("fund-lasna", faucet, "request(address)", deployer, value_wei=amount)
            # Journal the broadcast immediately: a resume must wait for the credit, never request twice.
            funding.update({"faucet": faucet, "transaction": receipt["transactionHash"], "valueWei": amount,
                            "expectedLreactWei": lreact_for_wei(amount), "lasnaBalanceBeforeWei": before_lasna,
                            "l1BalanceBeforeWei": before_l1})
            self.save()
        amount = funding["valueWei"]
        expected = funding["lasnaBalanceBeforeWei"] + lreact_for_wei(amount)
        deadline = time.time() + 1500
        while True:
            now = self.lasna.balance(deployer)
            if now >= expected:
                break
            if time.time() > deadline:
                raise LaneError(f"lREACT did not arrive within 25 minutes (have {now}, expected {expected}); stop and report")
            time.sleep(10)
        after_l1 = self.rpc.balance(deployer)
        funding.update({"lasnaBalanceAfterWei": now, "lasnaDeltaWei": now - funding["lasnaBalanceBeforeWei"],
                        "l1BalanceAfterWei": after_l1, "l1SpentWeiIncludingGas": spend(funding["l1BalanceBeforeWei"], after_l1)})
        self.save()
        if funding["lasnaDeltaWei"] != lreact_for_wei(amount):
            raise LaneError(f"unexpected lREACT delta {funding['lasnaDeltaWei']} for {amount} wei; stop and report")
        self.mark("fund-lasna")

    def retire_expired_commit(self, state: dict) -> dict:
        """Retire an expired, unobserved v1 epoch through its normal lifecycle."""
        recovery = self.reactive().get("expiredCommit")
        if recovery is None and state["phase"] != 1:
            raise LaneError("expired COMMIT recovery requires the hook in COMMIT")
        if (state["phase"] not in (1, 2, 5) or state["observationInitialized"] != "false"
                or self.rpc.timestamp() < max(state["revealDeadline"], state["fixedCloseCap"])):
            raise LaneError("recovery requires a fully expired epoch without an observation")
        if recovery is None:
            recovery = {"epoch": state["epoch"], "configHash": state["configHash"]}
            self.reactive()["expiredCommit"] = recovery
            self.save()
        if state["epoch"] != recovery["epoch"] or state["configHash"] != recovery["configHash"]:
            raise LaneError("epoch identity changed during expired COMMIT recovery")

        hook = self.state["env"]["LIVE_HOOK"]
        if state["phase"] == 1:
            self.send("retire-expired-begin-reveal", hook, "beginReveal()")
            state = self.wait_state(2)
        if state["phase"] == 2:
            self.send("retire-expired-lock-cohort", hook, "lockCohort()")
            state = self.wait_state(5)
        if (state["phase"] != 5 or state["epoch"] != recovery["epoch"]
                or state["configHash"] != recovery["configHash"] or state["finalizeReason"].split()[0] != "1"):
            raise LaneError("expired epoch did not finalize without an applied forecast")
        self.log(f"Retired expired epoch {state['epoch']} without an applied forecast")
        return state

    def open_epoch_two(self, *, recover_expired_commit: bool = False) -> dict:
        hook = self.state["env"]["LIVE_HOOK"]
        current = self.epoch_state()
        if not self.done("reset-epoch"):
            if recover_expired_commit and (current["phase"] != 5 or self.reactive().get("expiredCommit")):
                current = self.retire_expired_commit(current)
            if PHASES[current["phase"]] != "FINALIZED":
                raise LaneError(f"expected FINALIZED before reset, got {PHASES[current['phase']]}")
            self.reactive()["priorEpoch"] = current
            self.save()
            self.script_stage("reset-epoch", "resetEpochStage()")
            self.mark("reset-epoch")
        if not self.done("open-epoch"):
            self.script_stage("open-epoch", "openNextEpoch()", {"LIVE_OBSERVATION_SECONDS": str(OBSERVATION_SECONDS)})
            self.mark("open-epoch")
        state = self.wait_state(1)
        if state["phase"] != 1 or state["epoch"] != self.reactive()["priorEpoch"]["epoch"] + 1:
            raise LaneError(f"unexpected state after opening a new epoch: {PHASES[state['phase']]} epoch {state['epoch']}")
        self.reactive()["epoch"] = {"hook": hook, "epoch": state["epoch"], "configHash": state["configHash"],
                                    "openedAt": state["openedAt"], "commitDeadline": state["commitDeadline"],
                                    "revealDeadline": state["revealDeadline"]}
        self.save()
        return state

    def drive_to_active(self, epoch: dict) -> dict:
        token = self.state["env"]["LIVE_TOKEN0"]
        router = self.state["env"]["LIVE_ROUTER"]
        for stage, signature in (("commit-alice", "commitAlice()"), ("commit-bob", "commitBob()")):
            if not self.done(stage):
                if self.rpc.timestamp() >= epoch["commitDeadline"]:
                    raise LaneError(f"commit window closed before {stage}")
                self.script_stage(stage, signature)
                self.mark(stage)
        if not self.done("mint-inventory"):
            balance = int(self.view(token, "balanceOf(address)(uint256)", router).split()[0])
            if balance < 5 * 10**21:
                self.script_stage("mint-inventory", "mintInventory()")
            self.mark("mint-inventory")
        self.wait_until(epoch["commitDeadline"])
        for stage, signature in (("begin-reveal", "beginReveal()"), ("reveal-alice", "revealAlice()"), ("reveal-bob", "revealBob()")):
            if not self.done(stage):
                if self.rpc.timestamp() >= epoch["revealDeadline"] and stage.startswith("reveal"):
                    raise LaneError(f"reveal window closed before {stage}")
                self.script_stage(stage, signature)
                self.mark(stage)
        if not self.done("lock"):
            self.wait_until(epoch["revealDeadline"])
            self.script_stage("lock", "lockCohort()")
            self.mark("lock")
        if not self.done("apply"):
            self.wait_until(epoch["revealDeadline"] + 1)
            process = self.script_stage("apply", "applyAllocation()")
            self.state["env"]["LIVE_PLAN"] = parse_bytes_label(process.stdout, "LIVE_PLAN")
            self.mark("apply")
        active = self.wait_state(3)
        if active["phase"] != 3:
            raise LaneError(f"expected ACTIVE, got {PHASES[active['phase']]}")
        self.reactive()["active"] = {key: active[key] for key in ("observationStartedAt", "observationEndsAt", "configHash", "epoch")}
        self.save()
        self.log(f"ACTIVE epoch {active['epoch']}: observation {active['observationStartedAt']} -> {active['observationEndsAt']}")
        return active

    def arm_keeper(self, epoch: dict) -> None:
        """Validate -> deploy RC (Lasna) -> deploy adapter (lane) -> setCallback -> fund both. Spec order, no deviation."""
        hook = self.state["env"]["LIVE_HOOK"]
        info = self.reactive_lane
        keeper = self.reactive().setdefault("keeper", {})
        # Fresh destination validation immediately before construction (the RC's constructor subscribes at once).
        state = self.epoch_state()
        if state["phase"] != 3 or state["epoch"] != epoch["epoch"] or state["configHash"] != epoch["configHash"]:
            raise LaneError("destination epoch is not the validated ACTIVE epoch; refusing to deploy the RC")
        if self.view(hook, "poolId()(bytes32)") != self.state["pool_id"]:
            raise LaneError("hook pool ID differs from the lane record")
        stored = self.view(hook, "getConfigHash(uint64)(bytes32)", str(epoch["epoch"]))
        if stored != epoch["configHash"]:
            raise LaneError("stored config hash differs from the opened epoch")

        if not self.done("deploy-rc"):
            result = self.create("deploy-rc", "src/reactive/EnsembleEpochReactive.sol:EnsembleEpochReactive",
                                 rc_constructor_arg(destination_chain_id=self.lane["chainId"], hook=hook, pool_id=self.state["pool_id"],
                                                    epoch=epoch["epoch"], config_hash=epoch["configHash"]), chain="lasna")
            keeper["rc"] = {"address": result["deployedTo"], "transaction": result["transactionHash"],
                            "block": int(result["receipt"]["blockNumber"], 16), "gasUsed": int(result["receipt"]["gasUsed"], 16)}
            self.save()
            self.mark("deploy-rc")
        rc = keeper["rc"]["address"]
        # Reserves first: the constructor subscribed at once and Cron100 ticks are billed whether or not react() acts.
        if not self.done("fund-rc-reserves"):
            if not 0 < RC_RESERVE_WEI <= RC_RESERVE_CAP_WEI:
                raise LaneError("RC reserve amount outside the reviewed cap")
            receipt = self.send("fund-rc-reserves", LASNA["system"], "depositTo(address)", rc, value_wei=RC_RESERVE_WEI, chain="lasna")
            keeper["rcReserveTransaction"] = receipt["transactionHash"]
            self.save()
            self.mark("fund-rc-reserves")
        if not self.done("deploy-adapter"):
            result = self.create("deploy-adapter", "src/reactive/EnsembleReactiveAdapter.sol:EnsembleReactiveAdapter",
                                 adapter_constructor_arg(destination_chain_id=self.lane["chainId"], callback_proxy=info["callbackProxy"],
                                                         reactive=rc, hook=hook, pool_id=self.state["pool_id"], epoch=epoch["epoch"],
                                                         config_hash=epoch["configHash"]))
            keeper["adapter"] = {"address": result["deployedTo"], "transaction": result["transactionHash"],
                                 "block": int(result["receipt"]["blockNumber"], 16), "gasUsed": int(result["receipt"]["gasUsed"], 16)}
            self.save()
            self.mark("deploy-adapter")
        adapter = keeper["adapter"]["address"]
        if not self.done("set-callback"):
            receipt = self.send("set-callback", rc, "setCallback(address)", adapter, chain="lasna")
            keeper["setCallback"] = {"transaction": receipt["transactionHash"], "block": int(receipt["blockNumber"], 16)}
            self.save()
            self.mark("set-callback")
        self.assert_cross_binding(rc, adapter, epoch)
        if not self.done("fund-adapter-reserves"):
            if not 0 < ADAPTER_RESERVE_WEI <= ADAPTER_RESERVE_CAP_WEI:
                raise LaneError("adapter reserve amount outside the reviewed cap")
            receipt = self.send("fund-adapter-reserves", info["callbackProxy"], "depositTo(address)", adapter, value_wei=ADAPTER_RESERVE_WEI)
            keeper["adapterReserveTransaction"] = receipt["transactionHash"]
            self.save()
            self.mark("fund-adapter-reserves")
        keeper["readback"] = self.readback(rc, adapter)
        self.save()

    def assert_cross_binding(self, rc: str, adapter: str, epoch: dict) -> None:
        """Stop before funding the adapter unless the on-chain immutables match the validated lane exactly."""
        hook, proxy = self.state["env"]["LIVE_HOOK"], self.reactive_lane["callbackProxy"]
        lasna = self.lasna.url
        low = lambda value: value.lower()  # noqa: E731
        checks = {
            "rc.callback": (low(self.view(rc, "callback()(address)", url=lasna).split()[0]), low(adapter)),
            "rc.subscribed": (self.view(rc, "subscribed()(bool)", url=lasna).split()[0], "true"),
            "rc.HOOK": (low(self.view(rc, "HOOK()(address)", url=lasna).split()[0]), low(hook)),
            "rc.POOL_ID": (self.view(rc, "POOL_ID()(bytes32)", url=lasna).split()[0], self.state["pool_id"]),
            "rc.EPOCH": (self.view(rc, "EPOCH()(uint64)", url=lasna).split()[0], str(epoch["epoch"])),
            "rc.EXPECTED_CONFIG_HASH": (self.view(rc, "EXPECTED_CONFIG_HASH()(bytes32)", url=lasna).split()[0], epoch["configHash"]),
            "rc.DESTINATION_CHAIN_ID": (self.view(rc, "DESTINATION_CHAIN_ID()(uint256)", url=lasna).split()[0], str(self.lane["chainId"])),
            "adapter._CALLBACK_SENDER": (low(self.view(adapter, "_CALLBACK_SENDER()(address)").split()[0]), low(rc)),
            "adapter._SERVICE_PROVIDER": (low(self.view(adapter, "_SERVICE_PROVIDER()(address)").split()[0]), low(proxy)),
            "adapter.HOOK": (low(self.view(adapter, "HOOK()(address)").split()[0]), low(hook)),
            "adapter.POOL_ID": (self.view(adapter, "POOL_ID()(bytes32)").split()[0], self.state["pool_id"]),
            "adapter.EPOCH": (self.view(adapter, "EPOCH()(uint64)").split()[0], str(epoch["epoch"])),
            "adapter.EXPECTED_CONFIG_HASH": (self.view(adapter, "EXPECTED_CONFIG_HASH()(bytes32)").split()[0], epoch["configHash"]),
        }
        bad = {name: pair for name, pair in checks.items() if pair[0] != pair[1]}
        if bad:
            raise LaneError(f"cross-binding mismatch, not funding the adapter: {bad}")
        self.log("cross-binding verified on chain (RC <-> adapter <-> proxy <-> hook/pool/epoch/config)")

    def readback(self, rc: str, adapter: str) -> dict:
        lasna = self.lasna.url
        out = {"rc": {}, "adapter": {}}
        for label, signature in (("owner", "owner()(address)"), ("DESTINATION_CHAIN_ID", "DESTINATION_CHAIN_ID()(uint256)"),
                                 ("HOOK", "HOOK()(address)"), ("POOL_ID", "POOL_ID()(bytes32)"), ("EPOCH", "EPOCH()(uint64)"),
                                 ("EXPECTED_CONFIG_HASH", "EXPECTED_CONFIG_HASH()(bytes32)"), ("MAX_REQUESTS", "MAX_REQUESTS()(uint32)"),
                                 ("callback", "callback()(address)"), ("remainingRequests", "remainingRequests()(uint256)"),
                                 ("subscribed", "subscribed()(bool)")):
            out["rc"][label] = self.view(rc, signature, url=lasna).split()[0]
        for label, signature in (("DESTINATION_CHAIN_ID", "DESTINATION_CHAIN_ID()(uint256)"), ("HOOK", "HOOK()(address)"),
                                 ("POOL_ID", "POOL_ID()(bytes32)"), ("EPOCH", "EPOCH()(uint64)"),
                                 ("EXPECTED_CONFIG_HASH", "EXPECTED_CONFIG_HASH()(bytes32)"),
                                 ("_SERVICE_PROVIDER", "_SERVICE_PROVIDER()(address)"), ("_CALLBACK_SENDER", "_CALLBACK_SENDER()(address)")):
            out["adapter"][label] = self.view(adapter, signature).split()[0]
        out["rc"]["runtimeSha256"] = code_sha256(self.lasna.call("eth_getCode", [rc, "latest"]))
        out["adapter"]["runtimeSha256"] = code_sha256(self.rpc.call("eth_getCode", [adapter, "latest"]))
        out["rc"]["systemReserves"] = self.view(LASNA["system"], "reserves(address)(uint256)", rc, url=lasna).split()[0]
        out["rc"]["systemDebt"] = self.view(LASNA["system"], "debt(address)(uint256)", rc, url=lasna).split()[0]
        proxy = self.reactive_lane["callbackProxy"]
        out["adapter"]["proxyReserves"] = self.view(proxy, "reserves(address)(uint256)", adapter).split()[0]
        out["adapter"]["proxyDebt"] = self.view(proxy, "debt(address)(uint256)", adapter).split()[0]
        return out

    def observe_swaps(self, active: dict) -> None:
        if not self.done("swap-one"):
            self.wait_until(active["observationStartedAt"] + 15)
            if self.rpc.timestamp() < active["observationEndsAt"] - 20:
                self.script_stage("swap-one", "swapOne()")
            self.mark("swap-one")
        if not self.done("swap-two"):
            self.wait_until(active["observationStartedAt"] + 60)
            if self.rpc.timestamp() < active["observationEndsAt"] - 20:
                self.script_stage("swap-two", "swapTwo()")
            self.mark("swap-two")

    def await_callbacks(self, active: dict, timeout: int = 1800) -> dict:
        """Poll the hook until the callbacks finalize the epoch. Never sends requestClose/finalizeManual."""
        deadline = time.time() + timeout
        last = None
        while True:
            state = self.epoch_state()
            phase = PHASES[state["phase"]]
            if phase != last:
                self.log(f"hook phase {phase} (chain time {self.rpc.timestamp()}, observation end {active['observationEndsAt']})")
                last = phase
                self.reactive().setdefault("phaseObservations", []).append({"phase": phase, "chainTime": self.rpc.timestamp(), "wall": int(time.time())})
                self.save()
            if phase == "FINALIZED":
                return state
            if time.time() > deadline:
                raise LaneError(f"no Reactive callback finalized the epoch within {timeout}s (hook is {phase}); diagnose with tools.reactive "
                                "and the Reactive MCP before any manual fallback")
            time.sleep(15)

    # -- evidence ---------------------------------------------------------------------------------------------------
    def get_logs(self, rpc: Rpc, address: str, topic0s: list[str], from_block: int, step: int = 2000) -> list[dict]:
        logs: list[dict] = []
        head = int(rpc.call("eth_blockNumber"), 16)
        start = from_block
        while start <= head:
            end = min(start + step - 1, head)
            logs += rpc.call("eth_getLogs", [{"address": address, "fromBlock": hex(start), "toBlock": hex(end), "topics": [topic0s]}])
            start = end + 1
        return logs

    def collect(self) -> dict:
        """Gather callback evidence from both chains and update the run journal."""
        keeper = self.reactive()["keeper"]
        rc, adapter = keeper["rc"]["address"], keeper["adapter"]["address"]
        epoch = self.reactive()["epoch"]
        requests = [item for item in (decode_callback_requested(log) for log in
                    self.get_logs(self.lasna, rc, [TOPIC_CALLBACK_REQUESTED], keeper["rc"]["block"], 500)) if item]
        applied = [item for item in (decode_adapter_log(log) for log in
                   self.get_logs(self.rpc, adapter, [TOPIC_APPLIED, TOPIC_IGNORED], keeper["adapter"]["block"])) if item]
        destination = []
        for item in applied:
            receipt = self.rpc.receipt(item["transactionHash"])
            transaction = self.rpc.call("eth_getTransactionByHash", [item["transactionHash"]])
            block = self.rpc.block(int(receipt["blockNumber"], 16))
            destination.append({**item, "status": receipt["status"], "gasUsed": int(receipt["gasUsed"], 16),
                                "blockHash": receipt["blockHash"], "blockTimestamp": int(block["timestamp"], 16),
                                "from": transaction["from"], "to": transaction["to"]})
        proxy = self.reactive_lane["callbackProxy"]
        adapter_topic = "0x" + adapter.removeprefix("0x").lower().rjust(64, "0")
        failures = []
        for log in self.rpc.call("eth_getLogs", [{"address": proxy, "fromBlock": hex(keeper["adapter"]["block"]), "toBlock": "latest",
                                                  "topics": [TOPIC_CALLBACK_FAILURE, adapter_topic]}]):
            decoded = decode_callback_failure(log)
            if decoded:
                receipt = self.rpc.receipt(log["transactionHash"])
                transaction = self.rpc.call("eth_getTransactionByHash", [log["transactionHash"]])
                decoded.update({"gasUsed": int(receipt["gasUsed"], 16), "txGasLimit": int(transaction["gas"], 16),
                                "from": transaction["from"], "to": transaction["to"], "status": receipt["status"]})
                failures.append(decoded)
        by_key = {item["requestKey"]: item for item in requests}
        for failure in failures:
            failure["rcRequest"] = by_key.get(failure["requestKey"])
        for item in destination:
            item["rcRequest"] = by_key.get(item["requestKey"])
        final = self.epoch_state()
        hook = self.state["env"]["LIVE_HOOK"]
        roster = self.view(hook, "getRoster()(address[2],uint256[2],bytes32)")
        keeper["finalReadback"] = {"state": final, "roster": roster, "adapterConsumed": {}}
        for item in destination:
            if item["event"] == "EpochKeepApplied" or item.get("outcome") == "ALREADY_SATISFIED":
                keeper["finalReadback"]["adapterConsumed"][item["requestKey"]] = self.view(adapter, "consumed(bytes32)(bool)", item["requestKey"])
        expected_gas = merged_parameters(self.reactive().get("parameters"))["callbackGasLimit"]
        keeper["rcRequestGasLimitsMatchConfiguration"] = all(item["gasLimit"] == expected_gas for item in requests)
        if not keeper["rcRequestGasLimitsMatchConfiguration"]:
            self.log(f"WARNING: an RC callback request carries a gas limit other than the configured {expected_gas}")
        keeper["rcRequests"] = requests
        keeper["destinationEvents"] = destination
        keeper["proxyCallbackFailures"] = failures
        keeper["finalReadback"]["rcStatus"] = {
            label: self.view(rc, signature, url=self.lasna.url).split()[0]
            for label, signature in (("remainingRequests", "remainingRequests()(uint256)"), ("subscribed", "subscribed()(bool)"),
                                     ("callback", "callback()(address)"))}
        self.save()
        if not keeper["rcRequestGasLimitsMatchConfiguration"]:
            raise LaneError(f"an RC callback request carries a gas limit other than the configured {expected_gas}; evidence saved, investigate")
        return keeper

    def gas_probe(self) -> dict:
        """Node-side gas evidence for the finalize path, taken while the Hook is CLOSING past grace (nothing is sent).

        Every call is an ``eth_simulateV1`` on the live node, so the live gas schedule applies and the logs say what the
        call actually did (``EpochKeepApplied FINALIZE_MANUAL`` versus a no-op, a revert or the proxy's ``CallbackFailure``).
        Adapter level: ``keepEpoch`` as the proxy at fixed limits plus a recorded bisection. Proxy level: the validator's
        ``deliverCallback`` at 600000 and at the configured limit with the gas the whole path used.
        """
        keeper = self.reactive()["keeper"]
        adapter, epoch = keeper["adapter"]["address"], self.reactive()["epoch"]
        hook, proxy = self.state["env"]["LIVE_HOOK"], self.reactive_lane["callbackProxy"]
        self.expect_chain(self.rpc, "lane")
        state = self.epoch_state()
        if PHASES[state["phase"]] != "CLOSING":
            raise LaneError(f"gas probe needs the Hook in CLOSING, found {PHASES[state['phase']]}")
        self.wait_until(state["observationEndsAt"] + GRACE_SECONDS + 1)
        key = "0x" + "7f" * 32
        keep_args = ["0x" + keeper["rc"]["address"].removeprefix("0x"), hook, str(epoch["epoch"]), epoch["configHash"], key]
        keep_input = run([shutil.which("cast") or "cast", "calldata", KEEP_EPOCH_SIGNATURE, *keep_args]).stdout.strip()

        def simulate(sender: str, to: str, data: str, limit: int) -> dict:
            request = {"blockStateCalls": [{"calls": [{"from": sender, "to": to, "input": data, "gas": hex(limit), "gasPrice": hex(SIMULATION_GAS_PRICE_WEI)}]}],
                       "validation": False}
            call = self.rpc.call("eth_simulateV1", [request, "latest"])[0]["calls"][0]
            return {"classification": classify_simulated_call(call), "status": call.get("status"), "gasUsed": int(call["gasUsed"], 16),
                    "error": call.get("error")}

        def adapter_applied(limit: int) -> bool:
            return simulate(proxy, adapter, keep_input, limit)["classification"] == "APPLIED_FINALIZE_MANUAL"

        ceiling = simulate(proxy, adapter, keep_input, 3_000_000)
        if ceiling["classification"] != "APPLIED_FINALIZE_MANUAL":
            raise LaneError(f"probe precondition failed: at 3,000,000 gas the adapter did {ceiling['classification']} "
                            "(not a finalizable CLOSING state); nothing to measure")
        fixed = [{"gasLimit": limit, **simulate(proxy, adapter, keep_input, limit)} for limit in GAS_PROBE_LIMITS]
        failing = [row["gasLimit"] for row in fixed if row["classification"] != "APPLIED_FINALIZE_MANUAL"]
        passing = [row["gasLimit"] for row in fixed if row["classification"] == "APPLIED_FINALIZE_MANUAL"]
        bisection = None
        if failing and passing:
            bisection = bisect_threshold(adapter_applied, max(limit for limit in failing if limit < min(passing)), min(passing))
        proxy_level = []
        for limit in sorted({600_000, CALLBACK_GAS_LIMIT}):
            data = delivery_calldata(chain_id=self.lane["chainId"], recipient=adapter, gas_limit=limit, payload=keep_input)
            proxy_level.append({"callbackGasLimit": limit, **simulate(REACTIVE_CALLBACK_SIGNER, proxy, data, limit)})
        after = PHASES[self.epoch_state()["phase"]]
        report = {"schema": "ensemblelp-reactive-gas-probe/v2", "adapter": adapter, "hookPhaseBefore": "CLOSING", "hookPhaseAfter": after,
                  "valid": after == "CLOSING", "adapterCeilingAt3M": ceiling, "adapterLevelFixed": fixed, "adapterLevelBisection": bisection,
                  "proxyLevelSimulation": proxy_level, "configuredCallbackGasLimit": CALLBACK_GAS_LIMIT,
                  "note": "eth_simulateV1 only; nothing was sent. valid=false means the finalize tick landed during the probe."}
        (self.output / "diagnosis-gas-probe.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        return report

    def pause_keeper(self) -> None:
        """Stop Cron100 billing after the epoch is finalized (owner action; not part of the callback proof)."""
        if self.done("pause-rc"):
            return
        rc = self.reactive()["keeper"]["rc"]["address"]
        receipt = self.send("pause-rc", rc, "pause()", chain="lasna")
        self.reactive()["keeper"]["pause"] = {"transaction": receipt["transactionHash"], "block": int(receipt["blockNumber"], 16),
                                              "subscribedAfter": self.view(rc, "subscribed()(bool)", url=self.lasna.url)}
        self.save()
        self.mark("pause-rc")

    def fallback_manual(self) -> None:
        """LABELLED FALLBACK, only after a documented callback failure: the permissionless manual close and finalize.

        Not part of the Reactive proof. Stages are prefixed ``fallback-`` everywhere they are recorded.
        """
        active = self.reactive()["active"]
        phase = PHASES[self.epoch_state()["phase"]]
        if not self.done("fallback-close"):
            if phase == "ACTIVE":
                self.wait_until(active["observationEndsAt"])
                self.script_stage("fallback-close", "closeEpoch()")
                self.mark("fallback-close")
            elif phase == "CLOSING":
                # A real Reactive callback already performed requestClose(); do not repeat or mislabel it.
                self.log("hook is already CLOSING (closed by a callback): no manual close")
                self.reactive()["closeBy"] = "reactive-callback"
                self.save()
        if not self.done("fallback-finalize"):
            self.wait_until(active["observationEndsAt"] + 31)
            self.script_stage("fallback-finalize", "finalizeEpoch()")
            self.mark("fallback-finalize")
        final = self.wait_state(5)
        self.reactive()["finalState"] = final
        self.reactive()["fallback"] = {"reason": "the Reactive callback cycle did not complete (see the retained events and diagnosis)", "manual": True}
        self.save()

    def write_summary(self) -> dict:
        """Write the retained ``summary.json`` (all addresses, hashes, blocks, gas) from the journal."""
        reactive = self.reactive()
        keeper = reactive["keeper"]
        monitor_index = self.output / "monitor" / "index.json"
        txs = [*self.state["txs"], *self.state["lasnaTxs"]]
        summary = {
            "schema": "ensemblelp-reactive-keeper/v1",
            "issue": "https://github.com/guglxni/ensemble-lp/issues/6",
            "lane": self.name,
            "laneChainId": self.lane["chainId"],
            "lasnaChainId": LASNA["chainId"],
            "explorers": {"lane": self.lane["explorer"], "lasna": LASNA["explorer"]},
            "reactiveNetwork": {"system": LASNA["system"], "cronEmitter": LASNA["cronEmitter"], "cron100Topic0": LASNA["cron100Topic0"],
                                "callbackProxy": self.reactive_lane["callbackProxy"], "faucet": self.reactive_lane.get("faucet"),
                                "docs": self.reactive_lane["docs"]},
            "roles": {role: self.wallets.address(role) for role in Wallets.ROLES},
            "hook": self.state["env"]["LIVE_HOOK"],
            "poolId": self.state["pool_id"],
            "parameters": {"maxRequests": MAX_REQUESTS, "observationSeconds": OBSERVATION_SECONDS,
                           "callbackSelector": KEEP_EPOCH_SELECTOR, "callbackSignature": KEEP_EPOCH_SIGNATURE,
                           **merged_parameters(reactive.get("parameters"))},
            "funding": reactive.get("funding"),
            "epoch": reactive["epoch"],
            "priorEpoch": reactive.get("priorEpoch"),
            "active": reactive.get("active"),
            "keeper": keeper,
            "phaseObservations": reactive.get("phaseObservations", []),
            "transactions": txs,
            "stages": self.state["done"],
            "monitor": json.loads(monitor_index.read_text()) if monitor_index.exists() else None,
        }
        (self.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        return summary

    def verify(self, *, callbacks_only: bool = False) -> dict:
        """Check canonical finalized receipts for the full journal or the decisive callback pair."""
        rows, ok, heads = [], True, {}
        keeper = self.reactive().get("keeper", {})
        events = keeper.get("destinationEvents", [])
        requests = keeper.get("rcRequests", [])
        lane_txs, lasna_txs = self.state["txs"], self.state["lasnaTxs"]
        if callbacks_only:
            events = [event for event in events if event.get("event") == "EpochKeepApplied"]
            if len(events) != 2 or {event["action"] for event in events} != {"REQUEST_CLOSE", "FINALIZE_MANUAL"}:
                raise LaneError("collect a matching close and finalize callback pair before verifying")
            request_keys = {event["requestKey"] for event in events}
            requests = [request for request in requests if request["requestKey"] in request_keys]
            if len(requests) != 2 or {request["requestKey"] for request in requests} != request_keys:
                raise LaneError("collect the matching Lasna request for each callback before verifying")
            lane_txs, lasna_txs = [], []
        destination_txs = [
            {"stage": f"callback-{event.get('action') or event.get('outcome')}", "hash": event["transactionHash"]}
            for event in events
        ]
        request_txs = [
            {"stage": "callback-request", "hash": tx_hash}
            for tx_hash in dict.fromkeys(request["transactionHash"] for request in requests)
        ]
        for chain, rpc, txs in (
            ("lane", self.rpc, [*lane_txs, *destination_txs]),
            ("lasna", self.lasna, [*lasna_txs, *request_txs]),
        ):
            self.expect_chain(rpc, chain)
            finalized = rpc.block("finalized")
            finalized_number = int(finalized["number"], 16)
            heads[chain] = {"number": finalized_number, "hash": finalized["hash"], "observedAt": int(time.time())}
            for item in txs:
                receipt = rpc.receipt(item["hash"])
                if receipt is None:
                    rows.append({**item, "chain": chain, "status": "MISSING"})
                    ok = False
                    continue
                number = int(receipt["blockNumber"], 16)
                block = rpc.block(number)
                row = {**item, "chain": chain, "block": number, "blockHash": receipt["blockHash"], "gasUsed": int(receipt["gasUsed"], 16),
                       "status": "SUCCESS" if receipt["status"] == "0x1" else "REVERTED", "finalizedHead": finalized_number,
                       "finalized": number <= finalized_number and block["hash"] == receipt["blockHash"]}
                ok = ok and row["status"] == "SUCCESS" and row["finalized"]
                rows.append(row)
        state = self.epoch_state()
        if callbacks_only and (state["phase"] != 5 or state["epoch"] != self.reactive()["epoch"]["epoch"]):
            raise LaneError("the recorded hook is not finalized at the target epoch")
        report = {"lane": self.name, "chainId": self.lane["chainId"], "lasnaChainId": LASNA["chainId"],
                  "allFinalized": ok, "phase": PHASES[state["phase"]], "finalizedObservations": heads,
                  "transactions": rows}
        path = self.output / ("callback-verify.json" if callbacks_only else "verify.json")
        path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        return report

    def observe_postback(self) -> dict:
        """Check what the finalized Lasna system contract has posted for each verified request."""
        saved = self.output / "callback-verify.json"
        if not saved.is_file():
            raise LaneError("verify the canonical callback pair before collecting post-back evidence")
        proof = json.loads(saved.read_text())
        if (not proof.get("allFinalized") or proof.get("lane") != self.name
                or proof.get("chainId") != self.lane["chainId"] or proof.get("lasnaChainId") != LASNA["chainId"]):
            raise LaneError("callback verification is incomplete or belongs to another chain")
        requests = [row for row in proof["transactions"] if row["chain"] == "lasna" and row["stage"] == "callback-request"]
        if len(requests) != 2 or len({row["hash"] for row in requests}) != 2:
            raise LaneError("expected two distinct Lasna request receipts")
        self.expect_chain(self.lasna, "lasna")
        block = self.lasna.block("finalized")
        observed_at = int(time.time())
        cast = shutil.which("cast") or "cast"
        rows = []
        for request in requests:
            tx_hash = request["hash"]
            if not re.fullmatch(r"0x[0-9a-fA-F]{64}", tx_hash):
                raise LaneError("invalid Lasna request hash")
            receipt = self.lasna.receipt(tx_hash)
            if (not receipt or receipt.get("blockHash") != request["blockHash"] or receipt.get("status") != "0x1"
                    or int(receipt["blockNumber"], 16) > int(block["number"], 16)):
                raise LaneError("saved Lasna request no longer matches the finalized receipt")
            data = run([cast, "calldata", "getCallbacks(uint256)", str(int(tx_hash, 16))]).stdout.strip()
            raw = self.lasna.call("eth_call", [{"to": LASNA["system"], "data": data}, block["number"]])
            if not isinstance(raw, str) or len(raw) > 65538 or not re.fullmatch(r"0x(?:[0-9a-fA-F]{2})+", raw):
                raise LaneError("invalid getCallbacks response")
            decoded = json.loads(run([cast, "decode-abi", "--json", POSTBACK_SIGNATURE, raw]).stdout)
            if not isinstance(decoded, list) or len(decoded) != 1 or not isinstance(decoded[0], list):
                raise LaneError("unexpected getCallbacks ABI")
            rows.append({"requestHash": tx_hash, "entries": len(decoded[0]),
                         "status": "returned-unmatched" if decoded[0] else "not-posted-at-check", "raw": raw})
        if self.lasna.block(int(block["number"], 16))["hash"] != block["hash"]:
            raise LaneError("Lasna finalized block changed during post-back collection")
        report = {"schema": 1, "lane": self.name, "lasnaChainId": LASNA["chainId"],
                  "observedAt": observed_at, "block": int(block["number"], 16), "blockHash": block["hash"],
                  "requests": rows}
        (self.output / "callback-postback.json").write_text(json.dumps(report, indent=2) + "\n")
        return report

    # -- run --------------------------------------------------------------------------------------------------------
    def run_live(self, *, recover_expired_commit: bool = False) -> None:
        self.load_lane_environment()
        self.reactive().setdefault("parameters", {"rcReserveWei": RC_RESERVE_WEI, "adapterReserveWei": ADAPTER_RESERVE_WEI,
                                                  "callbackGasLimit": CALLBACK_GAS_LIMIT})
        self.save()
        self.keeper_preflight()
        self.fund_lasna()
        state = self.open_epoch_two(recover_expired_commit=recover_expired_commit)
        epoch = self.reactive()["epoch"]
        active = self.drive_to_active(epoch)
        self.arm_keeper(epoch)
        self.observe_swaps(active)
        final = self.await_callbacks(active)
        self.reactive()["finalState"] = final
        self.save()
        self.log("epoch FINALIZED by callbacks; collecting evidence")

    # -- fork rehearsal (lane side only; Lasna cannot be forked meaningfully) -------------------------------------
    def run_fork(self) -> None:
        """Rehearse epoch 2 + adapter against a fork, impersonating the callback proxy for the three actions."""
        self.load_lane_environment()
        self.preflight()
        state = self.open_epoch_two()
        epoch = self.reactive()["epoch"]
        active = self.drive_to_active(epoch)
        hook = self.state["env"]["LIVE_HOOK"]
        proxy = self.reactive_lane["callbackProxy"]
        fake_rc = self.wallets.address("curatorB")  # stands in for the Lasna RC address on the fork
        deployed = self.create("fork-deploy-adapter", "src/reactive/EnsembleReactiveAdapter.sol:EnsembleReactiveAdapter",
                               adapter_constructor_arg(destination_chain_id=self.lane["chainId"], callback_proxy=proxy, reactive=fake_rc,
                                                       hook=hook, pool_id=self.state["pool_id"], epoch=epoch["epoch"],
                                                       config_hash=epoch["configHash"]))
        adapter = deployed["deployedTo"]
        self.rpc.call("anvil_impersonateAccount", [proxy])
        self.rpc.call("anvil_setBalance", [proxy, hex(10**18)])
        # Impersonating a contract account needs its code cleared on the fork (EIP-3607); fork only.
        self.rpc.call("anvil_setCode", [proxy, "0x"])
        results = []

        def keep(label: str, key_suffix: int) -> None:
            key = "0x" + f"{key_suffix:064x}"
            out = self.cast(["send", adapter, KEEP_EPOCH_SIGNATURE, fake_rc, hook, str(epoch["epoch"]), epoch["configHash"], key,
                             "--from", proxy, "--unlocked", "--json"], url=self.url)
            receipt = json.loads(out)
            logs = [decode_adapter_log(log) for log in receipt["logs"]]
            results.append({"label": label, "key": key, "logs": [log for log in logs if log]})
            self.log(f"{label}: {[(log.get('action') or log.get('outcome')) for log in logs if log]}")

        self.observe_swaps(active)
        keep("before-end", 1)
        self.wait_until(active["observationEndsAt"])
        keep("close", 2)
        keep("close-duplicate", 2)
        keep("early-finalize", 3)
        self.wait_until(active["observationEndsAt"] + 31)
        keep("finalize", 4)
        keep("after-finalized", 5)
        final = self.wait_state(5)
        self.reactive()["fork"] = {"results": results, "finalPhase": PHASES[final["phase"]]}
        self.save()
        self.script_stage("remove", "removeCurrentAllocation()", {"LIVE_PLAN": self.state["env"]["LIVE_PLAN"]})
        self.log("fork rehearsal complete")


def _warn_if_subscribed(runner) -> None:
    keeper = runner.state.get("reactive", {}).get("keeper", {}) if runner is not None else {}
    if keeper.get("rc") and not runner.done("pause-rc"):
        print(f"WARNING: RC {keeper['rc']['address']} is deployed and may still be subscribed (Cron100 billing continues). "
              "Run `python3 -m tools.testnet_live.reactive_lane --finish` (with the same --run) to pause it.", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fork", action="store_true", help="rehearse the lane side on an owned Anvil fork (no Lasna)")
    group.add_argument("--live", action="store_true", help="send real testnet transactions (resumable)")
    group.add_argument("--collect", action="store_true", help="gather callback evidence from both chains into state.json")
    group.add_argument("--fallback", action="store_true", help="LABELLED manual close/finalize after a documented callback failure")
    group.add_argument("--clear-inflight", action="store_true", help="after inspecting the deployer's transactions, drop an unconfirmed signing intent")
    group.add_argument("--gas-probe", action="store_true", help="read-only finalize-path gas probe while the Hook is CLOSING (nothing is sent)")
    group.add_argument("--pause", action="store_true", help="owner pause() of the RC only (stops Cron100 billing and further callbacks)")
    group.add_argument("--finish", action="store_true", help="pause the RC (stops Cron100 billing) and remove the epoch's positions")
    group.add_argument("--summary", action="store_true", help="write summary.json from the journal")
    group.add_argument("--verify", action="store_true", help="receipts + finalized-head check; writes verify.json")
    group.add_argument("--verify-callbacks", action="store_true",
                       help="read-only finality check for the close/finalize pair and their Lasna requests; writes callback-verify.json")
    group.add_argument("--preflight", action="store_true", help="check lane readiness and live balances without signing")
    group.add_argument("--postback", action="store_true", help="read finalized Lasna result postings for a verified callback pair")
    parser.add_argument("--lane", default=SOURCE_LANE, choices=sorted(REACTIVE_LANES))
    parser.add_argument("--run", help="retention sub-directory under deployments/reactive/ (for example run-02); default is the first run's root")
    parser.add_argument("--rpc-url", help="override the lane's public RPC URL")
    parser.add_argument("--recover-expired-commit", action="store_true",
                        help="retire a fully expired v1 COMMIT epoch through beginReveal and lockCohort before the fresh proof")
    args = parser.parse_args(argv)
    if args.recover_expired_commit and not args.live:
        parser.error("--recover-expired-commit requires --live")

    lane = LANES[args.lane]
    wallets = Wallets()
    fork = None
    runner = None
    completed = False

    def _terminate(signum, frame):  # noqa: ANN001 - signal handler signature
        raise SystemExit(128 + signum)  # lets the finally block delete the 0600 password files

    signal.signal(signal.SIGTERM, _terminate)
    signal.signal(signal.SIGINT, _terminate)
    signal.signal(signal.SIGHUP, _terminate)
    try:
        # Read-only commands never need the keystore passwords, so they never touch the Keychain.
        if args.live or args.fork or args.pause or args.finish or args.fallback:
            wallets.unlock()
        if args.preflight:
            with tempfile.TemporaryDirectory(prefix="ensemblelp-keeper-preflight-") as temp:
                runner = ReactiveRun(args.lane, live=True, url=args.rpc_url or lane["rpc"], lasna_url=LASNA["rpc"], wallets=wallets, output=Path(temp))
                runner.load_lane_environment()
                runner.keeper_preflight()
                print(json.dumps({"lane": args.lane, "phase": PHASES[runner.epoch_state()["phase"]],
                                  "lasnaBalanceWei": str(runner.lasna.balance(wallets.address("deployer")))}, indent=2))
        elif args.fork:
            fork = Fork({**lane, "rpc": args.rpc_url or lane["rpc"]})
            output = OUTPUT / "fork-rehearsal"
            state_file = output / "state.json"
            if state_file.exists():
                state_file.unlink()
            runner = ReactiveRun(args.lane, live=False, url=fork.url, lasna_url=None, wallets=wallets, output=output)
            runner.run_fork()
        else:
            output = OUTPUT / args.run if args.run else OUTPUT
            if args.run and not re.fullmatch(r"[A-Za-z0-9._-]{1,32}", args.run):
                raise LaneError("--run must be a short plain directory name")
            runner = ReactiveRun(args.lane, live=True, url=args.rpc_url or lane["rpc"], lasna_url=LASNA["rpc"], wallets=wallets, output=output)
            if args.live:
                runner.run_live(recover_expired_commit=args.recover_expired_commit)
            elif args.collect:
                runner.collect()
            elif args.postback:
                report = runner.observe_postback()
                print(json.dumps(report, indent=2))
            elif args.summary:
                runner.write_summary()
            elif args.clear_inflight:
                dropped = runner.reactive().pop("inflight", None)
                runner.save()
                print(f"dropped: {dropped}")
            elif args.gas_probe:
                print(json.dumps({k: v for k, v in runner.gas_probe().items() if k in ("valid", "hookPhaseAfter", "proxyLevelSimulation")}, indent=1))
            elif args.pause:
                runner.pause_keeper()
            elif args.fallback:
                runner.fallback_manual()
            elif args.finish:
                runner.pause_keeper()
                if not runner.done("remove"):
                    runner.script_stage("remove", "removeCurrentAllocation()", {"LIVE_PLAN": runner.state["env"]["LIVE_PLAN"]})
                    runner.mark("remove")
            else:
                report = runner.verify(callbacks_only=args.verify_callbacks)
                print(json.dumps({k: v for k, v in report.items() if k != "transactions"}, indent=2))
                completed = True
                return 0 if report["allFinalized"] else 3
        completed = True
        return 0
    except LaneError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    except URLError:
        print("ERROR: RPC endpoint unavailable", file=sys.stderr)
        return 2
    except Exception as error:  # noqa: BLE001 - reported below; re-raised so the traceback is kept
        print(f"UNEXPECTED ERROR ({type(error).__name__}): {error}", file=sys.stderr)
        raise
    finally:
        if not completed:  # LaneError, any other exception, and SIGTERM/SIGHUP/SIGINT (SystemExit) all land here
            _warn_if_subscribed(runner)
        if fork:
            fork.stop()
        wallets.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
