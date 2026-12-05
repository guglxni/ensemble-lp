"""Testnet lane runner for the EnsembleLP core lifecycle.

Runs the full commit/reveal -> allocate -> observe -> score -> remove lifecycle against a canonical Uniswap v4
PoolManager on a public test network (or on a local Anvil fork of one) and records the receipts.

Safety properties
-----------------
* Testnet chain IDs only (an allow-list; any other chain ID aborts before signing).
* Signing uses the encrypted Foundry keystores recorded in ``verification/testnet-wallets.json``.  Passwords are
  read from the macOS Keychain, written to ``0600`` files in a ``0700`` temporary directory for the lifetime of the
  run, and removed afterwards.  They are never placed on a command line, in the environment, or in any log.
* ``--fork`` first rehearses the identical code path on a local Anvil fork; ``--live`` sends real transactions.
* Progress is journaled in ``deployments/<lane>/state.json`` so an interrupted run resumes without re-sending.

Usage (from the repository root)::

    python3 -m tools.testnet_live.lane --lane ethereum-sepolia --fork     # rehearsal on a fork
    python3 -m tools.testnet_live.lane --lane ethereum-sepolia --live     # real testnet transactions
    python3 -m tools.testnet_live.lane --lane ethereum-sepolia --verify   # finality + readback of a finished run
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from tools.demo.local_demo import LIBRARIES, mine_hook, parse_bytes_label, parse_label

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = ROOT / "protocol"
WALLETS = ROOT / "verification" / "testnet-wallets.json"
CREATE2_FACTORY = "0x4e59b44847b379578588920cA78FbF26c0B4956C"
SCRIPT = "script/TestnetDemo.s.sol:TestnetDemo"
SCRIPT_FILE = "TestnetDemo.s.sol"

# Official Uniswap v4 PoolManager deployments (https://developers.uniswap.org/docs/protocols/v4/deployments),
# cross-checked against nonempty runtime code in verification/testnet-readiness/.
LANES = {
    "ethereum-sepolia": {
        "chainId": 11155111,
        "rpc": "https://ethereum-sepolia-rpc.publicnode.com",
        "poolManager": "0xE03A1074c86CFeDd5C142C4F04F1a1536e203543",
        "explorer": "https://sepolia.etherscan.io",
    },
    "unichain-sepolia": {
        "chainId": 1301,
        "rpc": "https://sepolia.unichain.org",
        "poolManager": "0x00B036B58a818B1BC34d502D3fE730Db729e62AC",
        "explorer": "https://sepolia.uniscan.xyz",
    },
    "base-sepolia": {
        "chainId": 84532,
        "rpc": "https://sepolia.base.org",
        "poolManager": "0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408",
        "explorer": "https://sepolia.basescan.org",
    },
}
# Additional v4 execution lane. Open-roster and keeper runners have separate capabilities.
CORE_LANES = {
    **LANES,
    "arbitrum-sepolia": {
        "chainId": 421614, "rpc": "https://sepolia-rollup.arbitrum.io/rpc",
        "poolManager": "0xFB3e0C6F74eB1a21CC1Da29aeC80D2Dfe6C9a317",
        "explorer": "https://sepolia.arbiscan.io",
    },
}
TESTNET_CHAIN_IDS = {lane["chainId"] for lane in LANES.values()}
MIN_ROLE_BALANCE_WEI = {"deployer": 5 * 10**15, "curatorA": 10**15, "curatorB": 10**15}
STATE_FIELDS = (
    "phase epoch generation openingReferenceTick openedAt commitDeadline revealDeadline activationDeadline "
    "fixedCloseCap observationInitialized observationStartedAt startingTick activePositionSetHash observationEndsAt "
    "gridHash rosterHash allocationHash configHash policyDigest lastObservedAt lastTick observationSwapCount "
    "elapsedSeconds validCohortLocked finalizeReason"
).split()
STATE_SIG = (
    "getState()((uint8,uint64,uint64,int24,uint64,uint64,uint64,uint64,uint64,bool,uint64,int24,bytes32,uint64,"
    "bytes32,bytes32,bytes32,bytes32,bytes32,uint64,int24,uint64,uint64[5],bool,uint8))"
)
PHASES = ["IDLE", "COMMIT", "REVEAL", "ACTIVE", "CLOSING", "FINALIZED"]


def split_tuple(text: str) -> list[str]:
    """Split ``cast call`` output ``(a, b, [c, d], e)`` into its top-level fields."""
    text = text.strip()
    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    values: list[str] = []
    depth, token = 0, ""
    for char in text:
        if char in "[(":
            depth += 1
        elif char in "])":
            depth -= 1
        if char == "," and depth == 0:
            values.append(token.strip())
            token = ""
        else:
            token += char
    values.append(token.strip())
    return values


class LaneError(RuntimeError):
    pass


def run(cmd: list[str], *, env: dict | None = None, cwd: Path = PROTOCOL, check: bool = True) -> subprocess.CompletedProcess:
    merged = os.environ.copy()
    if env:
        merged.update(env)
    process = subprocess.run(cmd, cwd=cwd, env=merged, text=True, capture_output=True)
    if check and process.returncode != 0:
        tail = (process.stdout + process.stderr)[-2500:]
        raise LaneError(f"command failed ({process.returncode}): {' '.join(cmd[:4])} ...\n{tail}")
    return process


class Rpc:
    def __init__(self, url: str):
        self.url = url

    def call(self, method: str, params: list | None = None):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params or []}).encode()
        request = urllib.request.Request(self.url, body, {"content-type": "application/json", "user-agent": "ensemblelp-lane/1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read())
        if "error" in payload:
            raise LaneError(f"{method}: {payload['error']}")
        return payload["result"]

    def chain_id(self) -> int:
        return int(self.call("eth_chainId"), 16)

    def timestamp(self) -> int:
        return int(self.call("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)

    def balance(self, address: str) -> int:
        return int(self.call("eth_getBalance", [address, "latest"]), 16)

    def receipt(self, tx_hash: str) -> dict | None:
        return self.call("eth_getTransactionReceipt", [tx_hash])

    def block(self, tag) -> dict:
        return self.call("eth_getBlockByNumber", [tag if isinstance(tag, str) else hex(tag), False])


class Wallets:
    """Keystore paths and Keychain-backed password files for the three testnet roles."""

    ROLES = ("deployer", "curatorA", "curatorB")

    def __init__(self):
        record = json.loads(WALLETS.read_text())
        self.entries = {row["role"]: row for row in record["wallets"]}
        self.dir = Path(tempfile.mkdtemp(prefix="ensemblelp-pw-"))
        os.chmod(self.dir, 0o700)
        self.password_files: dict[str, Path] = {}

    def unlock(self) -> None:
        for role in self.ROLES:
            entry = self.entries[role]
            keystore = Path(entry["keystore"])
            if not keystore.is_file():
                raise LaneError(f"missing keystore for {role}")
            if keystore.stat().st_mode & 0o077:
                raise LaneError(f"keystore for {role} is group/world accessible")
            secret = subprocess.run(
                ["security", "find-generic-password", "-s", entry["keychainService"], "-a", entry["keychainAccount"], "-w"],
                text=True, capture_output=True,
            )
            if secret.returncode != 0 or not secret.stdout.strip():
                raise LaneError(f"Keychain password unavailable for {role}")
            path = self.dir / f"{role}.pw"
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as handle:
                handle.write(secret.stdout.strip())
            self.password_files[role] = path

    def address(self, role: str) -> str:
        return self.entries[role]["address"]

    def forge_args(self) -> list[str]:
        args: list[str] = []
        for role in self.ROLES:
            args += ["--keystore", self.entries[role]["keystore"], "--password-file", str(self.password_files[role])]
        return args

    def deployer_args(self) -> list[str]:
        return ["--keystore", self.entries["deployer"]["keystore"], "--password-file", str(self.password_files["deployer"])]

    def cleanup(self) -> None:
        shutil.rmtree(self.dir, ignore_errors=True)


class _AnvilExit(Exception):
    pass


class Fork:
    """Owned local Anvil fork used for the rehearsal; terminated on exit.

    Public RPCs are load balanced and occasionally answer the fork-point block lookup with an error, which makes
    Anvil exit immediately; starting again is safe because nothing has been executed yet.
    """

    def __new__(cls, lane: dict):
        last: Exception | None = None
        for _ in range(6):
            try:
                instance = super().__new__(cls)
                instance._start(lane)
                return instance
            except _AnvilExit as error:
                last = error
                time.sleep(3)
        raise LaneError(f"Anvil fork failed to start: {last}")

    def __init__(self, lane: dict):
        pass

    def _start(self, lane: dict):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        self.url = f"http://127.0.0.1:{self.port}"
        self.process = subprocess.Popen(
            [shutil.which("anvil") or "anvil", "--fork-url", lane["rpc"], "--port", str(self.port), "--host", "127.0.0.1",
             "--silent"],
            stdin=subprocess.DEVNULL, stdout=open(os.devnull, "w"), stderr=open("/tmp/ensemblelp-anvil.err", "w"), start_new_session=True,
        )
        rpc = Rpc(self.url)
        for _ in range(240):
            if self.process.poll() is not None:
                raise _AnvilExit(self.process.returncode)
            try:
                rpc.chain_id()
                return
            except Exception:
                time.sleep(0.5)
        self.stop()
        raise LaneError("Anvil fork did not start")

    def stop(self) -> None:
        try:
            os.killpg(self.process.pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            self.process.terminate()


class Lane:
    # Subclasses (e.g. the Reactive runner) stage a different Foundry script; broadcast logs live under its file name.
    script_target = SCRIPT
    script_file = SCRIPT_FILE

    def __init__(self, name: str, *, live: bool, url: str, wallets: Wallets, output: Path):
        self.name, self.live, self.lane = name, live, CORE_LANES[name]
        self.rpc, self.url, self.wallets, self.output = Rpc(url), url, wallets, output
        self.is_fork = not live
        self.state_path = output / "state.json"
        self.state = json.loads(self.state_path.read_text()) if self.state_path.exists() else {"done": [], "env": {}, "libraries": {}, "txs": []}
        self.output.mkdir(parents=True, exist_ok=True)

    # -- journal ---------------------------------------------------------------------------------------------
    def save(self) -> None:
        self.state_path.write_text(json.dumps(self.state, indent=2, sort_keys=True) + "\n")

    def done(self, stage: str) -> bool:
        return stage in self.state["done"]

    def mark(self, stage: str) -> None:
        self.state["done"].append(stage)
        self.save()

    def log(self, message: str) -> None:
        print(f"[{self.name}{'' if self.live else ' fork'}] {message}", flush=True)

    # -- chain helpers ---------------------------------------------------------------------------------------
    def wait_until(self, timestamp: int) -> None:
        """Advance (fork) or wait for (live) the chain clock to reach ``timestamp``."""
        if self.rpc.timestamp() >= timestamp:
            return
        if self.is_fork:
            self.rpc.call("evm_setNextBlockTimestamp", [timestamp])
            self.rpc.call("evm_mine", [])
            return
        while self.rpc.timestamp() < timestamp:
            time.sleep(4)

    def epoch_state(self) -> dict:
        cast = shutil.which("cast") or "cast"
        out = run([cast, "call", self.state["env"]["LIVE_HOOK"], STATE_SIG, "--rpc-url", self.url]).stdout.strip()
        values = split_tuple(out)
        if len(values) != len(STATE_FIELDS):
            raise LaneError(f"unexpected getState field count {len(values)}")
        result = dict(zip(STATE_FIELDS, values))
        for key in ("phase", "epoch", "commitDeadline", "revealDeadline", "openedAt", "observationStartedAt", "observationEndsAt",
                    "observationSwapCount", "activationDeadline", "fixedCloseCap"):
            result[key] = int(re.match(r"-?\d+", result[key]).group())
        return result

    def wait_state(self, minimum_phase: int, *, swaps: int | None = None, timeout: int = 180) -> dict:
        """Read the epoch state, polling until a load-balanced RPC reflects the transaction that was just mined."""
        deadline = time.time() + timeout
        while True:
            state = self.epoch_state()
            if state["phase"] >= minimum_phase and (swaps is None or state["observationSwapCount"] >= swaps):
                return state
            if time.time() > deadline:
                raise LaneError(f"state did not reach phase>={minimum_phase} swaps>={swaps} within {timeout}s (saw {PHASES[state['phase']]})")
            time.sleep(5)

    def base_env(self) -> dict:
        env = {
            "LIVE_MANAGER": self.lane["poolManager"],
            "LIVE_OWNER": self.wallets.address("deployer"),
            "LIVE_ALICE": self.wallets.address("curatorA"),
            "LIVE_BOB": self.wallets.address("curatorB"),
        }
        env.update(self.state["env"])
        return env

    def library_args(self) -> list[str]:
        args: list[str] = []
        for library, contract in LIBRARIES.items():
            if library in self.state["libraries"]:
                args += ["--libraries", f"{contract}:{self.state['libraries'][library]}"]
        return args

    # -- stages ----------------------------------------------------------------------------------------------
    def preflight(self) -> None:
        chain_id = self.rpc.chain_id()
        if chain_id != CORE_LANES[self.name]["chainId"] or chain_id != self.lane["chainId"]:
            raise LaneError(f"wrong chain: expected {self.lane['chainId']}, got {chain_id}")
        code = self.rpc.call("eth_getCode", [self.lane["poolManager"], "latest"])
        if code in ("0x", ""):
            raise LaneError("canonical PoolManager has no code on this chain")
        if self.rpc.call("eth_getCode", [CREATE2_FACTORY, "latest"]) in ("0x", ""):
            raise LaneError("CREATE2 factory missing")
        for role in Wallets.ROLES:
            balance = self.rpc.balance(self.wallets.address(role))
            self.log(f"{role} {self.wallets.address(role)} balance {balance / 1e18:.6f} ETH")
            minimum = MIN_ROLE_BALANCE_WEI[role]
            if balance < minimum:
                raise LaneError(f"{role} balance below {minimum / 1e18} ETH; fund it first")
        self.state["chainId"] = chain_id
        self.save()

    def build(self) -> None:
        run([shutil.which("forge") or "forge", "build", "--offline"])

    def deploy_library(self, name: str) -> None:
        stage = f"library-{name}"
        if self.done(stage):
            return
        process = run([
            shutil.which("forge") or "forge", "create", LIBRARIES[name], "--broadcast", "--rpc-url", self.url, "--offline",
            "--json", *self.wallets.deployer_args(), *self.library_args(),
        ])
        result = json.loads(process.stdout)
        self.state["libraries"][name] = result["deployedTo"]
        self.state["txs"].append({"stage": stage, "hash": result["transactionHash"]})
        self.log(f"{name} -> {result['deployedTo']}")
        self.mark(stage)

    def script_stage(self, stage: str, signature: str, extra_env: dict | None = None, *, broadcast: bool = True) -> subprocess.CompletedProcess:
        env = self.base_env()
        env.update(extra_env or {})
        cmd = [shutil.which("forge") or "forge", "script", self.script_target, "--sig", signature, "--rpc-url", self.url, "--offline",
               "--color", "never", "-vv", *self.library_args()]
        if broadcast:
            # Let the node estimate gas per transaction: Forge's local EVM can underprice state creation relative to the
            # live chain (observed on Ethereum Sepolia: a 4 KB token deploy needs ~4.7M gas, local simulation says ~0.7M).
            cmd += ["--broadcast", "--slow", "--skip-simulation", "--gas-estimate-multiplier", "150", "--non-interactive", "--sender", self.wallets.address("deployer"), "--always-use-create-2-factory",
                    *self.wallets.forge_args()]
        if broadcast and self.live:
            # Public RPCs are load balanced: give the node serving Forge's simulation time to see the previous block,
            # otherwise it can simulate with a stale nonce or stale contract state.
            time.sleep(10)
        process = self.run_with_retry(cmd, env)
        if broadcast:
            function = signature.split("(", 1)[0]
            latest = PROTOCOL / "broadcast" / self.script_file / str(self.lane["chainId"]) / f"{function}-latest.json"
            if not latest.exists():
                raise LaneError(f"broadcast log missing for {stage}")
            directory = self.output / "broadcast"
            directory.mkdir(exist_ok=True)
            shutil.copyfile(latest, directory / f"{stage}.json")
            log = json.loads(latest.read_text())
            for receipt in log.get("receipts", []):
                if receipt.get("status") != "0x1":
                    raise LaneError(f"reverted transaction in {stage}: {receipt.get('transactionHash')}")
                self.state["txs"].append({"stage": stage, "hash": receipt["transactionHash"]})
        return process

    def run_with_retry(self, cmd: list[str], env: dict, attempts: int = 6) -> subprocess.CompletedProcess:
        """Retry only transient *read-side* RPC failures that occur before any transaction is sent.

        Public load-balanced RPCs sometimes answer ``block not found`` for a block another backend just served; Forge
        hits this while forking state for its local simulation, i.e. before broadcasting.  Any other failure is raised.
        """
        for attempt in range(1, attempts + 1):
            process = run(cmd, env=env, check=False)
            if process.returncode == 0:
                return process
            text = process.stdout + process.stderr
            transient = ("block not found" in text or "failed to get account" in text or "429" in text
                         or "nonce changed unexpectedly" in text)
            sent = "Transaction Failure" in text or "Sending transactions" in text
            if transient and not sent and attempt < attempts:
                self.log(f"transient RPC error before broadcast; retry {attempt}/{attempts - 1}")
                time.sleep(6)
                continue
            raise LaneError(f"command failed ({process.returncode}): {' '.join(cmd[:4])} ...\n{text[-2500:]}")
        raise LaneError("unreachable")

    def run(self) -> None:
        self.preflight()
        # No separate full `forge build`: `forge create` and `forge script` compile exactly what they need, which is
        # several minutes faster than compiling the whole project with via-IR.
        for library in LIBRARIES:
            self.deploy_library(library)

        if not self.done("core"):
            process = self.script_stage("core", "deployCore()")
            for label in ("LIVE_TOKEN_A", "LIVE_TOKEN_B", "LIVE_TOKEN0", "LIVE_TOKEN1", "LIVE_ROUTER", "LIVE_SCORING"):
                self.state["env"][label] = parse_label(process.stdout, label)
            self.mark("core")
            self.log(f"core: router {self.state['env']['LIVE_ROUTER']} scoring {self.state['env']['LIVE_SCORING']}")

        if not self.done("hook"):
            probe = self.script_stage("hook-initcode", "logHookInitCode()", broadcast=False)
            init_code = bytes.fromhex(parse_bytes_label(probe.stdout, "LIVE_HOOK_INITCODE").removeprefix("0x"))
            self.log("mining AFTER_SWAP-only hook salt (CREATE2)")
            salt, predicted, attempts = mine_hook(init_code)
            process = self.script_stage("hook", "deployHook()", {"LIVE_HOOK_SALT": salt, "LIVE_HOOK_PREDICTED": predicted})
            self.state["env"]["LIVE_HOOK"] = parse_label(process.stdout, "LIVE_HOOK")
            self.state["env"]["LIVE_SWAP_ROUTER"] = parse_label(process.stdout, "LIVE_SWAP_ROUTER")
            self.state["pool_id"] = parse_bytes_label(process.stdout, "LIVE_POOL_ID")
            self.state["hookMining"] = {"salt": salt, "predicted": predicted, "attempts": attempts, "factory": CREATE2_FACTORY}
            if self.state["env"]["LIVE_HOOK"].lower() != predicted.lower():
                raise LaneError("deployed hook differs from mined address")
            self.mark("hook")
            self.log(f"hook {self.state['env']['LIVE_HOOK']} poolId {self.state['pool_id']}")

        # Every dependent transaction is its own script call (see TestnetDemo.s.sol).
        for stage, signature in (("pool-init", "initializePool()"), ("open-epoch", "openEpoch()")):
            if not self.done(stage):
                self.script_stage(stage, signature)
                self.mark(stage)
        epoch = self.wait_state(1)
        self.log(f"phase {PHASES[epoch['phase']]} commitDeadline {epoch['commitDeadline']} revealDeadline {epoch['revealDeadline']}")
        for stage, signature in (("commit-alice", "commitAlice()"), ("commit-bob", "commitBob()"), ("mint-inventory", "mintInventory()")):
            if not self.done(stage):
                if self.rpc.timestamp() >= epoch["commitDeadline"] and stage.startswith("commit"):
                    raise LaneError(f"commit window closed before {stage}; start a --fresh run with a longer window")
                self.script_stage(stage, signature)
                self.mark(stage)

        self.wait_until(epoch["commitDeadline"])
        for stage, signature in (("begin-reveal", "beginReveal()"), ("reveal-alice", "revealAlice()"), ("reveal-bob", "revealBob()")):
            if not self.done(stage):
                if self.rpc.timestamp() >= epoch["revealDeadline"] and stage.startswith("reveal"):
                    raise LaneError(f"reveal window closed before {stage}; start a --fresh run with a longer window")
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
            self.state["allocation"] = {
                "activeSetHash": parse_bytes_label(process.stdout, "LIVE_ACTIVE_SET"),
                "evidenceHash": parse_bytes_label(process.stdout, "LIVE_ALLOCATION_EVIDENCE"),
            }
            self.mark("apply")
        active = self.wait_state(3)
        if active["phase"] != 3:
            raise LaneError(f"expected ACTIVE after allocation, got {PHASES[active['phase']]}")
        self.log(f"ACTIVE observation {active['observationStartedAt']} -> {active['observationEndsAt']}")

        if not self.done("swap-one"):
            self.wait_until(active["observationStartedAt"] + 15)
            self.script_stage("swap-one", "swapOne()")
            self.mark("swap-one")
        if not self.done("swap-two"):
            self.wait_until(active["observationStartedAt"] + 60)
            self.script_stage("swap-two", "swapTwo()")
            self.mark("swap-two")
        swapped = self.wait_state(3, swaps=2)
        if swapped["observationSwapCount"] != 2:
            raise LaneError(f"expected 2 observed swaps, got {swapped['observationSwapCount']}")

        if not self.done("close"):
            self.wait_until(active["observationEndsAt"])
            self.script_stage("close", "closeEpoch()")
            self.mark("close")
        if not self.done("finalize"):
            self.wait_until(active["observationEndsAt"] + 31)
            self.script_stage("finalize", "finalizeEpoch()")
            self.mark("finalize")
        final = self.wait_state(5)
        if final["phase"] != 5:
            raise LaneError(f"expected FINALIZED, got {PHASES[final['phase']]}")

        if not self.done("remove"):
            self.script_stage("remove", "removeAllocation()", {"LIVE_PLAN": self.state["env"]["LIVE_PLAN"]})
            self.mark("remove")
        self.log("lifecycle complete: " + ", ".join(self.state["done"]))
        self.write_summary()

    def write_summary(self) -> None:
        env = self.state["env"]
        summary = {
            "schema": "ensemblelp-testnet-lane/v1",
            "lane": self.name,
            "chainId": self.lane["chainId"],
            "mode": "live" if self.live else "fork-rehearsal",
            "explorer": self.lane["explorer"],
            "poolManager": self.lane["poolManager"],
            "roles": {role: self.wallets.address(role) for role in Wallets.ROLES},
            "contracts": {
                "libraries": self.state["libraries"],
                "tokens": {"token0": env["LIVE_TOKEN0"], "token1": env["LIVE_TOKEN1"]},
                "EnsembleRouter": env["LIVE_ROUTER"],
                "EnsembleScoring": env["LIVE_SCORING"],
                "EnsembleHook": env["LIVE_HOOK"],
                "SwapHelper": env["LIVE_SWAP_ROUTER"],
            },
            "poolId": self.state["pool_id"],
            "hookMining": self.state["hookMining"],
            "allocation": self.state["allocation"],
            "stages": self.state["done"],
            "transactions": self.state["txs"],
            "finalEpochState": self.epoch_state(),
        }
        (self.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

    # -- verification ----------------------------------------------------------------------------------------
    def verify(self) -> dict:
        """Re-read every recorded transaction and check it is at or below the finalized head."""
        finalized = self.rpc.block("finalized")
        finalized_number = int(finalized["number"], 16)
        rows, ok = [], True
        for item in self.state["txs"]:
            receipt = self.rpc.receipt(item["hash"])
            if receipt is None:
                rows.append({**item, "status": "MISSING"})
                ok = False
                continue
            number = int(receipt["blockNumber"], 16)
            block = self.rpc.block(number)
            row = {**item, "block": number, "blockHash": receipt["blockHash"], "gasUsed": int(receipt["gasUsed"], 16),
                   "status": "SUCCESS" if receipt["status"] == "0x1" else "REVERTED",
                   "finalized": number <= finalized_number and block["hash"] == receipt["blockHash"]}
            ok = ok and row["status"] == "SUCCESS" and row["finalized"]
            rows.append(row)
        state = self.epoch_state()
        report = {
            "lane": self.name, "chainId": self.rpc.chain_id(), "finalizedHead": finalized_number,
            "allFinalized": ok, "phase": PHASES[state["phase"]], "observationSwapCount": state["observationSwapCount"],
            "transactions": rows,
        }
        (self.output / "verify.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lane", choices=sorted(CORE_LANES), required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fork", action="store_true", help="rehearse on an owned local Anvil fork")
    group.add_argument("--live", action="store_true", help="send real testnet transactions")
    group.add_argument("--verify", action="store_true", help="check receipts/finality of a finished live run")
    parser.add_argument("--rpc-url", help="override the lane's public RPC URL")
    parser.add_argument("--fresh", action="store_true",
                        help="archive an unfinished journal under attempts/ and start a new lifecycle (deployed libraries are reused)")
    args = parser.parse_args(argv)

    lane = CORE_LANES[args.lane]
    base = ROOT / "deployments" / args.lane
    wallets = Wallets()
    fork = None
    try:
        wallets.unlock()
        if args.fork:
            fork = Fork({**lane, "rpc": args.rpc_url or lane["rpc"]})
            runner = Lane(args.lane, live=False, url=fork.url, wallets=wallets, output=base / "fork-rehearsal")
            if runner.state_path.exists():
                runner.state_path.unlink()
                runner.state = {"done": [], "env": {}, "libraries": {}, "txs": []}
            runner.run()
        elif args.live:
            runner = Lane(args.lane, live=True, url=args.rpc_url or lane["rpc"], wallets=wallets, output=base / "live")
            if args.fresh and runner.state_path.exists():
                attempts = base / "live" / "attempts"
                attempts.mkdir(parents=True, exist_ok=True)
                archive = attempts / f"attempt-{len(list(attempts.glob('attempt-*'))) + 1}"
                archive.mkdir()
                shutil.copy2(runner.state_path, archive / "state.json")
                libraries = runner.state["libraries"]
                libraries_done = [item for item in runner.state["done"] if item.startswith("library-")]
                libraries_txs = [tx for tx in runner.state["txs"] if tx["stage"].startswith("library-")]
                runner.state = {"done": libraries_done, "env": {}, "libraries": libraries, "txs": libraries_txs}
                runner.save()
            runner.run()
        else:
            runner = Lane(args.lane, live=True, url=args.rpc_url or lane["rpc"], wallets=wallets, output=base / "live")
            report = runner.verify()
            print(json.dumps({k: v for k, v in report.items() if k != "transactions"}, indent=2))
            return 0 if report["allFinalized"] else 3
        return 0
    except LaneError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    finally:
        if fork:
            fork.stop()
        wallets.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
