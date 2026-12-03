"""Deploy the open-roster judge demo on Ethereum, Base, and Unichain Sepolia.

One deployer nonce stream: lanes run in order, and every broadcast waits for its receipt before the next one
starts. Ethereum Sepolia keeps a 1.2 ETH reserve for the Reactive keeper worker. Each L2 keeps 0.04 ETH.
The runner refuses to broadcast once ``deployments/DEMO-DEPLOYMENTS-READY`` exists.

    python3 -m tools.testnet_live.open_roster
"""
from __future__ import annotations

import hashlib
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

from tools.demo.local_demo import mine_hook, parse_bytes_label, parse_label
from tools.testnet_live.lane import (
    CREATE2_FACTORY, LANES, PHASES, PROTOCOL, ROOT, STATE_FIELDS, Wallets, LaneError, Rpc, run, split_tuple,
)

SCRIPT = "script/DeployOpenRoster.s.sol:DeployOpenRoster"
ROUTER_SCRIPT = "script/DeployPublicSwapRouter.s.sol:DeployPublicSwapRouter"
ORDER = ("base-sepolia", "unichain-sepolia", "ethereum-sepolia")
READY = ROOT / "deployments" / "DEMO-DEPLOYMENTS-READY"
ABI_DIR = PROTOCOL / "abi" / "open"
SCHEMA = "ensemblelp-open-roster/v1"
DEMO_SCHEMA = "ensemblelp-judge-demo/v1"
PROXY_SHA256 = "f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3"
PROXIES = {
    11155111: "0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4",
    84532: "0x476F44b11F5C942c58f4c8E3d0300E5710743585",
    1301: "0x775c9B990ADe401060B78D0e98684eEf8d2466C1",
}
RESERVE_WEI = {11155111: 1_200_000_000_000_000_000, 84532: 40_000_000_000_000_000, 1301: 40_000_000_000_000_000}
BASE_PUBLIC_ROUTER = "0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7"
BASE_PUBLIC_ROUTER_TX = "0xd1946c56f0c0e0d9e00fab0892210357f10c5786e29f706458e02ff95b2a927c"
JUDGE_COMMIT_DEADLINE = 1797004800  # 2026-12-11 16:00:00 UTC
JUDGE_REVEAL_DEADLINE = 1797019200  # 2026-12-11 20:00:00 UTC
JUDGE_ACTIVATION_DEADLINE = 1797026400  # 2026-12-11 22:00:00 UTC
JUDGE_CLOSE_CAP = 1797055200  # 2026-12-12 06:00:00 UTC
JUDGE_OBSERVATION = 10 * 3600
JUDGE_GRACE = 120
MAX_COMMIT = 30 * 86400
MAX_REVEAL = 30 * 86400
MAX_OBSERVATION = 30 * 86400
MAX_GRACE = 7 * 86400
REHEARSAL = {"commit": 300, "reveal": 240, "gap": 180, "tail": 240, "observation": 120, "grace": 60}
STATE_SIG = (
    "getState()((uint8,uint64,uint64,int24,uint64,uint64,uint64,uint64,uint64,bool,uint64,int24,bytes32,uint64,"
    "bytes32,bytes32,bytes32,bytes32,bytes32,uint64,int24,uint64,uint64[5],bool,uint8))"
)


def utc(timestamp: int) -> str:
    return datetime.fromtimestamp(int(timestamp), timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def judge_config(now: int) -> dict:
    """Absolute Demo Day deadlines. Durations are whatever remains, and must fit the contract caps."""
    if now + 60 >= JUDGE_COMMIT_DEADLINE:
        raise ValueError("commit deadline is no longer far enough ahead of the chain clock")
    commit = JUDGE_COMMIT_DEADLINE - now
    reveal = JUDGE_REVEAL_DEADLINE - JUDGE_COMMIT_DEADLINE
    if not (0 < commit <= MAX_COMMIT and 0 < reveal <= MAX_REVEAL):
        raise ValueError("judge commit/reveal duration exceeds the contract cap")
    if not (JUDGE_REVEAL_DEADLINE < JUDGE_ACTIVATION_DEADLINE <= JUDGE_CLOSE_CAP):
        raise ValueError("judge activation/close ordering is wrong")
    if not (0 < JUDGE_OBSERVATION <= MAX_OBSERVATION and 0 < JUDGE_GRACE <= MAX_GRACE):
        raise ValueError("judge observation or grace exceeds the contract cap")
    return {
        "commitDeadline": JUDGE_COMMIT_DEADLINE,
        "revealDeadline": JUDGE_REVEAL_DEADLINE,
        "activationDeadline": JUDGE_ACTIVATION_DEADLINE,
        "fixedCloseCap": JUDGE_CLOSE_CAP,
        "observationDuration": JUDGE_OBSERVATION,
        "callbackGracePeriod": JUDGE_GRACE,
        "commitDuration": commit,
        "revealDuration": reveal,
        "commitDeadlineUtc": utc(JUDGE_COMMIT_DEADLINE),
        "revealDeadlineUtc": utc(JUDGE_REVEAL_DEADLINE),
        "activationDeadlineUtc": utc(JUDGE_ACTIVATION_DEADLINE),
        "fixedCloseCapUtc": utc(JUDGE_CLOSE_CAP),
    }


def within_reserve(chain_id: int, balance: int, gas_price: int, gas_ceiling: int = 15_000_000) -> bool:
    """True when paying ``gas_ceiling`` at ``gas_price``, twice, still leaves the chain reserve."""
    if balance <= RESERVE_WEI[chain_id]:
        return False
    return balance - gas_price * gas_ceiling * 2 >= RESERVE_WEI[chain_id]


def explorer_address(base: str, address: str) -> str:
    return f"{base.rstrip('/')}/address/{address}"


def explorer_tx(base: str, tx_hash: str) -> str:
    return f"{base.rstrip('/')}/tx/{tx_hash}"


def load_abi(name: str) -> list:
    return json.loads((ABI_DIR / f"{name}.json").read_text())


def parse_init_code(output: str) -> bytes:
    text = parse_bytes_label(output, "LIVE_HOOK_INITCODE")
    lines = output.splitlines()
    chunks: list[str] = []
    capture = False
    for line in lines:
        stripped = line.strip()
        if stripped.rstrip(":") == "LIVE_HOOK_INITCODE":
            capture = True
            continue
        if not capture:
            continue
        if stripped.startswith("0x") or (chunks and stripped and all(c in "0123456789abcdefABCDEF" for c in stripped)):
            chunks.append(stripped[2:] if stripped.startswith("0x") else stripped)
            if stripped.startswith("0x"):
                text = stripped
                break
        elif chunks:
            break
    if chunks and not text.startswith("0x"):
        text = "0x" + "".join(chunks)
    return bytes.fromhex(text.removeprefix("0x"))


class OpenRosterRun:
    def __init__(self, name: str, wallets: Wallets):
        if name not in ORDER:
            raise LaneError(f"{name} is not an open-roster lane")
        self.name = name
        self.lane = LANES[name]
        self.wallets = wallets
        self.url = self.lane["rpc"]
        self.rpc = Rpc(self.url)
        self.output = ROOT / "deployments" / name / "open-roster"
        self.output.mkdir(parents=True, exist_ok=True)
        self.state_path = self.output / "state.json"
        self.state = {"done": [], "failed": {}, "env": {}, "txs": [], "hookMining": {}}
        if self.state_path.exists():
            self.state = json.loads(self.state_path.read_text())
        self.reserve = RESERVE_WEI[self.lane["chainId"]]

    def log(self, message: str) -> None:
        print(f"[{self.name}] {message}", flush=True)

    def save(self) -> None:
        self.state_path.write_text(json.dumps(self.state, indent=2, sort_keys=True) + "\n")

    def done(self, stage: str) -> bool:
        return stage in self.state["done"]

    def base_env(self) -> dict:
        env = {
            "LIVE_OWNER": self.wallets.address("deployer"),
            "LIVE_MANAGER": self.lane["poolManager"],
        }
        env.update(self.state["env"])
        return env

    def preflight(self) -> None:
        chain_id = self.rpc.chain_id()
        if chain_id != self.lane["chainId"] or chain_id not in PROXIES:
            raise LaneError(f"wrong chain: expected {self.lane['chainId']}, got {chain_id}")
        for label, address in (("manager", self.lane["poolManager"]), ("factory", CREATE2_FACTORY)):
            code = self.rpc.call("eth_getCode", [address, "latest"])
            if code in ("0x", "0x0", None) or len(code) <= 2:
                raise LaneError(f"{label} has no code")
        proxy = PROXIES[chain_id]
        proxy_code = self.rpc.call("eth_getCode", [proxy, "latest"])
        digest = hashlib.sha256(bytes.fromhex(proxy_code[2:])).hexdigest()
        if digest != PROXY_SHA256:
            raise LaneError(f"callback proxy code hash {digest} does not match the verified proxy")
        self.state["callbackProxy"] = {"address": proxy, "sha256": digest, "codeBytes": (len(proxy_code) - 2) // 2}
        self._assert_reserve()
        self.save()
        self.log(f"preflight ok, deployer {self._eth(self.rpc.balance(self.wallets.address('deployer')))} ETH")

    def _eth(self, wei: int) -> str:
        return f"{wei / 1e18:.6f}"

    def _gas_price(self) -> int:
        price = int(self.rpc.call("eth_gasPrice"), 16)
        block = self.rpc.block("latest")
        base = int(block.get("baseFeePerGas") or "0x0", 16)
        return max(price, base)

    def _assert_reserve(self) -> None:
        balance = self.rpc.balance(self.wallets.address("deployer"))
        if not within_reserve(self.lane["chainId"], balance, self._gas_price()):
            raise LaneError(
                f"refusing broadcast; deployer balance {balance} would breach the {self.reserve} wei reserve"
            )

    def script(self, stage: str, signature: str, *, script: str = SCRIPT, extra_env: dict | None = None,
               broadcast: bool = True) -> str:
        if self.state["failed"].get(stage):
            raise LaneError(f"{stage} already reverted: {self.state['failed'][stage]}")
        if broadcast and any(tx.get("stage") == stage for tx in self.state["txs"]):
            raise LaneError(f"{stage} already has a broadcast; not sending it again")
        if broadcast:
            self._assert_reserve()
            time.sleep(8)
        env = self.base_env()
        env.update(extra_env or {})
        cmd = [shutil.which("forge") or "forge", "script", script, "--sig", signature, "--rpc-url", self.url,
               "--offline", "--color", "never", "-vv"]
        if broadcast:
            cmd += ["--broadcast", "--slow", "--skip-simulation", "--gas-estimate-multiplier", "150",
                    "--non-interactive", "--sender", self.wallets.address("deployer"),
                    "--always-use-create-2-factory", *self.wallets.forge_args()]
        process = self._retry(cmd, env)
        if broadcast:
            self._record_receipts(stage, signature, script)
            balance = self.rpc.balance(self.wallets.address("deployer"))
            if balance < self.reserve:
                raise LaneError(f"deployer balance {balance} fell below the reserve {self.reserve}")
        return process.stdout

    def _retry(self, cmd: list[str], env: dict):
        for attempt in range(1, 5):
            process = run(cmd, env=env, check=False)
            if process.returncode == 0:
                return process
            text = process.stdout + process.stderr
            sent = "Transaction Failure" in text or "ONCHAIN EXECUTION COMPLETE" in text or "Sending transactions" in text
            transient = any(token in text for token in ("block not found", "429", "nonce changed unexpectedly", "failed to get account", "timed out"))
            if sent:
                self._note_failed_broadcast(text)
                raise LaneError(f"broadcast failed and will not be retried\n{text[-2000:]}")
            if transient and attempt < 4:
                self.log(f"transient RPC error before broadcast; retry {attempt}")
                time.sleep(6)
                continue
            raise LaneError(f"command failed ({process.returncode})\n{text[-2000:]}")
        raise LaneError("unreachable")

    def _note_failed_broadcast(self, text: str) -> None:
        marker = "0x"
        # The receipt parser records the hash when the broadcast file exists. Keep the tail for the report.
        self.state.setdefault("failedBroadcastTail", text[-1500:])
        if marker in text:
            self.save()

    def _record_receipts(self, stage: str, signature: str, script: str) -> None:
        function = signature.split("(", 1)[0]
        file_name = script.split(":", 1)[0].split("/")[-1]
        latest = PROTOCOL / "broadcast" / file_name / str(self.lane["chainId"]) / f"{function}-latest.json"
        if not latest.exists():
            raise LaneError(f"broadcast log missing for {stage}")
        directory = self.output / "broadcast"
        directory.mkdir(exist_ok=True)
        shutil.copyfile(latest, directory / f"{stage}.json")
        log = json.loads(latest.read_text())
        for receipt in log.get("receipts", []):
            tx_hash = receipt.get("transactionHash")
            if receipt.get("status") != "0x1":
                self.state["failed"][stage] = tx_hash
                self.save()
                raise LaneError(f"reverted transaction in {stage}: {tx_hash}")
            self.state["txs"].append({"stage": stage, "hash": tx_hash})
        self.save()

    def mark(self, stage: str) -> None:
        if stage not in self.state["done"]:
            self.state["done"].append(stage)
        self.save()

    def ensure_public_router(self) -> None:
        if self.done("public-router"):
            return
        if self.name == "base-sepolia" and self._base_router_matches():
            self.state["env"]["LIVE_PUBLIC_ROUTER"] = BASE_PUBLIC_ROUTER
            self.state["publicRouter"] = {
                "address": BASE_PUBLIC_ROUTER,
                "transaction": BASE_PUBLIC_ROUTER_TX,
                "reused": True,
            }
            self.mark("public-router")
            self.log(f"reusing Base public router {BASE_PUBLIC_ROUTER}")
            return
        output = self.script("public-router", "deploy()", script=ROUTER_SCRIPT)
        router = parse_label(output, "LIVE_PUBLIC_ROUTER")
        self.state["env"]["LIVE_PUBLIC_ROUTER"] = router
        self.state["publicRouter"] = {"address": router, "transaction": self.state["txs"][-1]["hash"], "reused": False}
        self.mark("public-router")
        self.log(f"public router {router}")

    def _base_router_matches(self) -> bool:
        artifact = json.loads((PROTOCOL / "out" / "EnsemblePublicSwapRouter.sol" / "EnsemblePublicSwapRouter.json").read_text())
        local = bytearray.fromhex(artifact["deployedBytecode"]["object"][2:])
        remote_hex = self.rpc.call("eth_getCode", [BASE_PUBLIC_ROUTER, "latest"])
        remote = bytearray.fromhex(remote_hex[2:])
        if len(local) != len(remote):
            return False
        for group in artifact["deployedBytecode"].get("immutableReferences", {}).values():
            for span in group:
                start, length = span["start"], span["length"]
                local[start:start + length] = b"\x00" * length
                remote[start:start + length] = b"\x00" * length
        if local != remote:
            return False
        reported = run([shutil.which("cast") or "cast", "call", BASE_PUBLIC_ROUTER, "manager()(address)",
                        "--rpc-url", self.url]).stdout.strip()
        return reported.lower() == self.lane["poolManager"].lower()

    def deploy_core(self) -> None:
        if not self.done("token-a"):
            output = self.script("token-a", "deployTokenA()")
            self.state["env"]["LIVE_TOKEN_A"] = parse_label(output, "LIVE_TOKEN_A")
            self.mark("token-a")
        if not self.done("token-b"):
            output = self.script("token-b", "deployTokenB()")
            self.state["env"]["LIVE_TOKEN_B"] = parse_label(output, "LIVE_TOKEN_B")
            self.mark("token-b")
        token_a = self.state["env"]["LIVE_TOKEN_A"]
        token_b = self.state["env"]["LIVE_TOKEN_B"]
        token0, token1 = (token_a, token_b) if int(token_a, 16) < int(token_b, 16) else (token_b, token_a)
        self.state["env"]["LIVE_TOKEN0"] = token0
        self.state["env"]["LIVE_TOKEN1"] = token1
        if not self.done("scoring"):
            output = self.script("scoring", "deployScoring()")
            self.state["env"]["LIVE_SCORING"] = parse_label(output, "LIVE_SCORING")
            self.mark("scoring")
        if not self.done("activator"):
            output = self.script("activator", "deployActivator()")
            self.state["env"]["LIVE_ACTIVATOR"] = parse_label(output, "LIVE_ACTIVATOR")
            self.mark("activator")
        self.save()

    def deploy_hook(self) -> None:
        if self.done("hook"):
            return
        probe = self.script("hook-initcode", "logHookInitCode()", broadcast=False)
        init_code = parse_init_code(probe)
        self.log("mining AFTER_SWAP-only hook salt")
        salt, predicted, attempts = mine_hook(init_code)
        output = self.script("hook", "deployHook()", extra_env={"LIVE_HOOK_SALT": salt, "LIVE_HOOK_PREDICTED": predicted})
        hook = parse_label(output, "LIVE_HOOK")
        pool_id = parse_bytes_label(output, "LIVE_POOL_ID")
        if hook.lower() != predicted.lower():
            raise LaneError("deployed hook differs from mined address")
        flags = int(hook, 16) & 0x3FFF
        if flags != 0x40:
            raise LaneError(f"hook flags {flags:#x} are not AFTER_SWAP only")
        self.state["env"]["LIVE_HOOK"] = hook
        self.state["poolId"] = pool_id
        self.state["hookMining"] = {"salt": salt, "predicted": predicted, "attempts": attempts, "factory": CREATE2_FACTORY}
        self.mark("hook")
        self.log(f"hook {hook} pool {pool_id}")
        if not self.done("set-hook"):
            self.script("set-hook", "setHook()")
            self.mark("set-hook")
        if not self.done("initialize-pool"):
            self.script("initialize-pool", "initializePool()")
            self.mark("initialize-pool")

    def rehearse(self) -> None:
        env = {
            "LIVE_COMMIT_SECONDS": str(REHEARSAL["commit"]),
            "LIVE_REVEAL_SECONDS": str(REHEARSAL["reveal"]),
            "LIVE_ACTIVATION_GAP": str(REHEARSAL["gap"]),
            "LIVE_CLOSE_TAIL": str(REHEARSAL["tail"]),
            "LIVE_OBSERVATION_SECONDS": str(REHEARSAL["observation"]),
            "LIVE_GRACE_SECONDS": str(REHEARSAL["grace"]),
        }
        if not self.done("open-rehearsal"):
            output = self.script("open-rehearsal", "openRehearsal()", extra_env=env)
            self.state["rehearsal"] = _window_from_output(output)
            self.mark("open-rehearsal")
        self._fund_curators()
        deadline = int(self.read_epoch()["commitDeadline"])
        for stage, signature in (("commit-deployer", "commitDeployer()"), ("commit-alice", "commitAlice()"),
                                  ("commit-bob", "commitBob()")):
            if self.done(stage):
                continue
            if self.rpc.timestamp() + 15 >= deadline:
                raise LaneError(f"commit window closes before {stage}")
            self.script(stage, signature)
            self.mark(stage)
        self._wait(deadline)
        if not self.done("begin-reveal"):
            self.script("begin-reveal", "beginReveal()")
            self.mark("begin-reveal")
        reveal_deadline = int(self.read_epoch()["revealDeadline"])
        for stage, signature in (("reveal-deployer", "revealDeployer()"), ("reveal-alice", "revealAlice()"),
                                  ("reveal-bob", "revealBob()")):
            if self.done(stage):
                continue
            if self.rpc.timestamp() + 15 >= reveal_deadline:
                raise LaneError(f"reveal window closes before {stage}")
            self.script(stage, signature)
            self.mark(stage)
        self._wait(reveal_deadline)
        if not self.done("lock"):
            self.script("lock", "lockCohort()")
            self.mark("lock")
        activation = int(self.read_epoch()["activationDeadline"])
        self._wait(activation)
        if not self.done("expire"):
            self.script("expire", "expireAllocation()")
            self.mark("expire")
        if not self.done("reset"):
            self.script("reset", "resetEpoch()")
            self.mark("reset")
        phase = int(self.read_epoch()["phase"])
        if phase != 0:
            raise LaneError(f"rehearsal did not return to IDLE, phase {PHASES[phase]}")
        self.log("rehearsal committed, revealed, expired, and reset")

    def open_judge(self) -> None:
        if self.done("open-judge"):
            return
        now = self.rpc.timestamp()
        config = judge_config(now)
        env = {
            "LIVE_COMMIT_DEADLINE": str(config["commitDeadline"]),
            "LIVE_REVEAL_DEADLINE": str(config["revealDeadline"]),
            "LIVE_ACTIVATION_DEADLINE": str(config["activationDeadline"]),
            "LIVE_CLOSE_CAP": str(config["fixedCloseCap"]),
            "LIVE_OBSERVATION_SECONDS": str(config["observationDuration"]),
            "LIVE_GRACE_SECONDS": str(config["callbackGracePeriod"]),
        }
        output = self.script("open-judge", "openJudge()", extra_env=env)
        self.state["judge"] = _window_from_output(output)
        self.state["judge"]["planned"] = config
        self.mark("open-judge")
        epoch = self.read_epoch()
        if int(epoch["phase"]) != 1 or int(epoch["epoch"]) != int(self.state["judge"]["epoch"]):
            raise LaneError("judge epoch did not open into COMMIT")
        for field, planned in (
            ("commitDeadline", config["commitDeadline"]),
            ("revealDeadline", config["revealDeadline"]),
            ("activationDeadline", config["activationDeadline"]),
            ("fixedCloseCap", config["fixedCloseCap"]),
        ):
            actual = int(epoch[field])
            # The mined block can be a few seconds after the script read block.timestamp.
            if abs(actual - planned) > 180:
                raise LaneError(f"{field} {actual} is more than 180s from planned {planned}")
        self.log(f"judge epoch {epoch['epoch']} commit until {utc(int(epoch['commitDeadline']))}")

    def _fund_curators(self) -> None:
        for role in ("curatorA", "curatorB"):
            address = self.wallets.address(role)
            balance = self.rpc.balance(address)
            if balance >= 10**15:
                continue
            self._assert_reserve()
            value = 2 * 10**15
            if self.rpc.balance(self.wallets.address("deployer")) - value < self.reserve:
                raise LaneError(f"cannot fund {role} without breaching the reserve")
            self.log(f"funding {role} with 0.002 ETH")
            cmd = [shutil.which("cast") or "cast", "send", address, "--value", str(value), "--rpc-url", self.url,
                   "--keystore", self.wallets.entries["deployer"]["keystore"],
                   "--password-file", str(self.wallets.password_files["deployer"])]
            process = self._retry(cmd, {})
            tx_hash = ""
            for line in (process.stdout + process.stderr).splitlines():
                if line.strip().startswith("0x") and len(line.strip()) == 66:
                    tx_hash = line.strip()
            if tx_hash:
                self._await_success(tx_hash, f"fund-{role}")
            self.state["txs"].append({"stage": f"fund-{role}", "hash": tx_hash})
            self.save()

    def _await_success(self, tx_hash: str, stage: str) -> None:
        for _ in range(40):
            receipt = self.rpc.receipt(tx_hash)
            if receipt:
                if receipt.get("status") != "0x1":
                    self.state["failed"][stage] = tx_hash
                    self.save()
                    raise LaneError(f"reverted transaction in {stage}: {tx_hash}")
                return
            time.sleep(3)
        raise LaneError(f"no receipt for {tx_hash}")

    def _wait(self, timestamp: int) -> None:
        while self.rpc.timestamp() < timestamp:
            remaining = timestamp - self.rpc.timestamp()
            self.log(f"waiting {remaining}s for timestamp {timestamp}")
            time.sleep(min(20, max(2, remaining)))

    def read_epoch(self) -> dict:
        output = run([shutil.which("cast") or "cast", "call", self.state["env"]["LIVE_HOOK"], STATE_SIG,
                      "--rpc-url", self.url]).stdout
        values = [item.split()[0] for item in split_tuple(output)]
        if len(values) != len(STATE_FIELDS):
            raise LaneError(f"state field count {len(values)} != {len(STATE_FIELDS)}")
        return dict(zip(STATE_FIELDS, values))

    def write_deployment(self) -> dict:
        env = self.state["env"]
        epoch = self.read_epoch()
        config_hash = run([shutil.which("cast") or "cast", "call", env["LIVE_HOOK"],
                           "getConfigHash(uint64)(bytes32)", epoch["epoch"], "--rpc-url", self.url]).stdout.strip().split()[0]
        explorer = self.lane["explorer"]
        hook = env["LIVE_HOOK"]
        router = env["LIVE_ACTIVATOR"]
        public_router = env["LIVE_PUBLIC_ROUTER"]
        document = {
            "schema": SCHEMA,
            "lane": self.name,
            "chainId": self.lane["chainId"],
            "rpc": self.url,
            "explorer": explorer,
            "poolManager": self.lane["poolManager"],
            "create2Factory": CREATE2_FACTORY,
            "deployer": self.wallets.address("deployer"),
            "hook": hook,
            "router": router,
            "publicSwapRouter": public_router,
            "scoring": env["LIVE_SCORING"],
            "token0": env["LIVE_TOKEN0"],
            "token1": env["LIVE_TOKEN1"],
            "poolId": self.state["poolId"],
            "fee": 3000,
            "tickSpacing": 60,
            "hookPermissions": "AFTER_SWAP",
            "hookMining": self.state.get("hookMining", {}),
            "callbackProxy": self.state["callbackProxy"]["address"],
            "callbackProxyCodeSha256": self.state["callbackProxy"]["sha256"],
            "explorers": {
                "hook": explorer_address(explorer, hook),
                "router": explorer_address(explorer, router),
                "publicSwapRouter": explorer_address(explorer, public_router),
                "poolManager": explorer_address(explorer, self.lane["poolManager"]),
                "callbackProxy": explorer_address(explorer, self.state["callbackProxy"]["address"]),
            },
            "rehearsal": self.state.get("rehearsal", {}),
            "judgeEpoch": {
                "epoch": int(epoch["epoch"]),
                "phase": PHASES[int(epoch["phase"])],
                "openedAt": int(epoch["openedAt"]),
                "commitDeadline": int(epoch["commitDeadline"]),
                "revealDeadline": int(epoch["revealDeadline"]),
                "activationDeadline": int(epoch["activationDeadline"]),
                "fixedCloseCap": int(epoch["fixedCloseCap"]),
                "observationDuration": JUDGE_OBSERVATION,
                "callbackGracePeriod": JUDGE_GRACE,
                "configHash": config_hash,
                "rosterHash": epoch["rosterHash"],
                "openedAtUtc": utc(int(epoch["openedAt"])),
                "commitDeadlineUtc": utc(int(epoch["commitDeadline"])),
                "revealDeadlineUtc": utc(int(epoch["revealDeadline"])),
                "activationDeadlineUtc": utc(int(epoch["activationDeadline"])),
                "fixedCloseCapUtc": utc(int(epoch["fixedCloseCap"])),
            },
            "transactions": self.state["txs"],
            "abi": {name: load_abi(name) for name in ("EnsembleOpenHook", "EnsembleOpenActivator", "EnsembleOpenScoring")},
            "limits": {
                "cohortCap": 32,
                "commitBond": False,
                "maxCommitDuration": MAX_COMMIT,
                "maxRevealDuration": MAX_REVEAL,
                "maxObservationDuration": MAX_OBSERVATION,
                "maxCallbackGrace": MAX_GRACE,
                "audited": False,
            },
        }
        path = self.output / "deployment.json"
        path.write_text(json.dumps(document, indent=2) + "\n")
        self.log(f"wrote {path}")
        return document


def _window_from_output(output: str) -> dict:
    return {
        "epoch": int(parse_label(output, "LIVE_EPOCH")),
        "openedAt": int(parse_label(output, "LIVE_OPENED_AT")),
        "commitDeadline": int(parse_label(output, "LIVE_COMMIT_DEADLINE")),
        "revealDeadline": int(parse_label(output, "LIVE_REVEAL_DEADLINE")),
        "activationDeadline": int(parse_label(output, "LIVE_ACTIVATION_DEADLINE")),
        "fixedCloseCap": int(parse_label(output, "LIVE_CLOSE_CAP")),
        "configHash": parse_bytes_label(output, "LIVE_CONFIG_HASH"),
        "rosterHash": parse_bytes_label(output, "LIVE_ROSTER_HASH"),
    }


def deploy_lane(name: str, wallets: Wallets) -> dict:
    run_ = OpenRosterRun(name, wallets)
    if "open-judge" in run_.state.get("done", []):
        run_.preflight()
        epoch = run_.read_epoch()
        if int(epoch["phase"]) != 1 or int(epoch["epoch"]) != 2:
            raise LaneError(f"judge epoch is phase {epoch['phase']} epoch {epoch['epoch']}, expected COMMIT epoch 2")
        return run_.write_deployment()
    run_.preflight()
    run_.ensure_public_router()
    run_.deploy_core()
    run_.deploy_hook()
    run_.rehearse()
    run_.open_judge()
    return run_.write_deployment()


def ready_lanes(documents: dict[str, dict]) -> dict:
    lanes = {}
    for name, document in documents.items():
        judge = document["judgeEpoch"]
        lanes[name] = {
            "chainId": document["chainId"],
            "hook": document["hook"],
            "router": document["router"],
            "publicSwapRouter": document["publicSwapRouter"],
            "poolId": document["poolId"],
            "epoch": judge["epoch"],
            "commitDeadlineUtc": judge["commitDeadlineUtc"],
            "revealDeadlineUtc": judge["revealDeadlineUtc"],
            "activationDeadlineUtc": judge["activationDeadlineUtc"],
            "fixedCloseCapUtc": judge["fixedCloseCapUtc"],
        }
    return lanes


def write_demo_config(documents: dict[str, dict]) -> None:
    demo = {"schema": DEMO_SCHEMA, "lanes": {name: {
        "chainId": documents[name]["chainId"],
        "rpc": documents[name]["rpc"],
        "explorer": documents[name]["explorer"],
        "explorers": documents[name]["explorers"],
        "hook": documents[name]["hook"],
        "router": documents[name]["router"],
        "publicSwapRouter": documents[name]["publicSwapRouter"],
        "scoring": documents[name]["scoring"],
        "token0": documents[name]["token0"],
        "token1": documents[name]["token1"],
        "poolId": documents[name]["poolId"],
        "poolManager": documents[name]["poolManager"],
        "callbackProxy": documents[name]["callbackProxy"],
        "judgeEpoch": documents[name]["judgeEpoch"],
    } for name in ORDER}}
    (ROOT / "deployments" / "judge-demo.json").write_text(json.dumps(demo, indent=2) + "\n")


def write_ready_marker(documents: dict[str, dict]) -> None:
    READY.write_text(json.dumps(
        {"schema": "ensemblelp-demo-deployments-ready/v1", "lanes": ready_lanes(documents)}, indent=2
    ) + "\n")


def main() -> int:
    if READY.exists():
        print("refusing to broadcast: deployments/DEMO-DEPLOYMENTS-READY exists")
        return 2
    wallets = Wallets()
    documents = {}
    failures = {}
    try:
        wallets.unlock()
        for name in ORDER:
            try:
                documents[name] = deploy_lane(name, wallets)
            except LaneError as error:
                failures[name] = str(error)
                print(f"STOP {name}: {error}")
        if len(documents) == len(ORDER) and not failures:
            write_demo_config(documents)
            print("deployment json written; marker withheld until the judge-epoch record exists")
            return 0
        print(json.dumps({"completed": list(documents), "failed": failures}, indent=2))
        return 1
    finally:
        wallets.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
