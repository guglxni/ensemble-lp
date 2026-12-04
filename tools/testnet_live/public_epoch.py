"""Configuration-driven runner for long-lived public demo epochs (and shared script-stage plumbing).

The runner is deliberately **hook-version agnostic**: the hook, router, tokens, lifecycle script, stage list, windows
and ``getState()`` layout all come from a JSON configuration, nothing is hard-coded to the v1 fixed-roster hook.
Resuming Part B (live epochs) on the open-roster hook therefore means writing a config, not editing this module.

Safety
------
* Testnet chain IDs only (same allow-list as :mod:`tools.testnet_live.lane`).
* ``--live`` refuses to run unless the configuration carries ``"ownerApproved": true``.
* Stages may declare ``expectPhase`` so a run never touches a hook that is mid-lifecycle for another worker.
* Passwords are handled exactly as in the lane runner (Keychain -> 0600 temp files, never argv/env/log).

Usage::

    python3 -m tools.testnet_live.public_epoch --config deployments/base-sepolia/public-demo/config.json --plan
    python3 -m tools.testnet_live.public_epoch --config ... --fork
    python3 -m tools.testnet_live.public_epoch --config ... --live      # needs "ownerApproved": true
    python3 -m tools.testnet_live.public_epoch --config ... --verify
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from tools.demo.local_demo import parse_bytes_label, parse_label
from tools.testnet_live.lane import (
    LANES, PHASES, PROTOCOL, ROOT, STATE_FIELDS, STATE_SIG, TESTNET_CHAIN_IDS, Fork, Lane, LaneError, Wallets, run,
    split_tuple,
)

CONFIG_SCHEMA = "ensemblelp-public-epoch-config/v1"
DEMO_SCHEMA = "ensemblelp-public-demo/v1"
ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")
BYTES32 = re.compile(r"^0x[0-9a-fA-F]{64}$")
WAIT_EXPR = re.compile(r"^([A-Za-z]+)(?:\+(\d+))?$")
WAITABLE = {"commitDeadline", "revealDeadline", "activationDeadline", "fixedCloseCap", "openedAt",
            "observationStartedAt", "observationEndsAt"}
LIVE_WINDOW_ENV = {
    "commit": "LIVE_COMMIT_SECONDS", "reveal": "LIVE_REVEAL_SECONDS", "activation": "LIVE_ACTIVATION_SECONDS",
    "observation": "LIVE_OBSERVATION_SECONDS", "closeCap": "LIVE_CLOSE_CAP_SECONDS", "grace": "LIVE_GRACE_SECONDS",
}
DEFAULT_WINDOWS = {"commit": 300, "reveal": 300, "activation": 1800, "observation": 864000, "closeCap": 950400, "grace": 30}
DEFAULT_FAUCET = {"mint": "mint(address,uint256)", "maxPerCallWei": "1000000000000000000000"}


class ConfigError(ValueError):
    pass


@dataclass
class Stage:
    name: str
    signature: str
    script: str | None = None
    wait_until: str | None = None      # "<stateField>[+seconds]", waited for before the stage is sent
    before: str | None = None          # state field that must still be in the future when the stage is sent
    expect_phase: list[int] | None = None
    min_phase: int | None = None       # poll the state until the phase reaches this after the stage
    env: dict = field(default_factory=dict)
    capture: dict = field(default_factory=dict)  # {"ENV_NAME": "label"} or {"ENV_NAME": "bytes:label"}


@dataclass
class PublicEpochConfig:
    lane: str
    hook: str
    router: str
    token0: str
    token1: str
    pool_id: str
    public_swap_router: str
    script: str
    stages: list[Stage]
    hook_version: str = "unspecified"
    owner_approved: bool = False
    windows: dict = field(default_factory=lambda: dict(DEFAULT_WINDOWS))
    libraries: dict = field(default_factory=dict)
    extra_env: dict = field(default_factory=dict)
    state_signature: str = STATE_SIG
    state_fields: list[str] = field(default_factory=lambda: list(STATE_FIELDS))
    faucet: dict = field(default_factory=lambda: dict(DEFAULT_FAUCET))
    notes: str = ""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ConfigError(message)


def parse_wait(expression: str) -> tuple[str, int]:
    match = WAIT_EXPR.match(expression)
    _require(bool(match) and match.group(1) in WAITABLE, f"bad wait expression {expression!r}")
    return match.group(1), int(match.group(2) or 0)


def parse_config(raw: dict) -> PublicEpochConfig:
    _require(raw.get("schema") == CONFIG_SCHEMA, f"schema must be {CONFIG_SCHEMA}")
    _require(raw.get("lane") in LANES, f"unknown lane {raw.get('lane')!r}")
    for key in ("hook", "router", "token0", "token1", "publicSwapRouter"):
        _require(bool(ADDRESS.match(str(raw.get(key, "")))), f"{key} must be an address")
    _require(bool(BYTES32.match(str(raw.get("poolId", "")))), "poolId must be bytes32")
    _require(raw["token0"].lower() < raw["token1"].lower(), "token0 must sort below token1")
    script = raw.get("script", "")
    _require(bool(re.fullmatch(r"script/[A-Za-z0-9_]+\.s\.sol:[A-Za-z0-9_]+", script)), "script must be script/<file>.s.sol:<Contract>")
    windows = {**DEFAULT_WINDOWS, **raw.get("windows", {})}
    _require(set(windows) == set(DEFAULT_WINDOWS), "windows keys must be " + ",".join(DEFAULT_WINDOWS))
    commit, reveal = windows["commit"], windows["reveal"]
    _require(0 < commit and 0 < reveal, "commit/reveal windows must be positive")
    _require(commit + reveal < windows["activation"] <= windows["closeCap"], "need commit+reveal < activation <= closeCap")
    _require(0 < windows["observation"] <= windows["closeCap"], "observation must fit inside closeCap")
    fields = list(raw.get("stateFields", STATE_FIELDS))
    for needed in ("phase", "epoch", "commitDeadline", "revealDeadline", "openedAt", "observationStartedAt",
                   "observationEndsAt", "observationSwapCount", "activationDeadline", "fixedCloseCap"):
        _require(needed in fields, f"stateFields must include {needed}")
    stages = []
    names: set[str] = set()
    for item in raw.get("stages", []):
        stage = Stage(
            name=item["name"], signature=item["signature"], script=item.get("script"), wait_until=item.get("waitUntil"),
            before=item.get("before"), expect_phase=item.get("expectPhase"), min_phase=item.get("minPhase"),
            env=dict(item.get("env", {})), capture=dict(item.get("capture", {})),
        )
        _require(stage.name not in names, f"duplicate stage {stage.name}")
        names.add(stage.name)
        _require(bool(re.fullmatch(r"[A-Za-z0-9_]+\(\)", stage.signature)), f"stage {stage.name}: signature must be name()")
        if stage.script:
            _require(bool(re.fullmatch(r"script/[A-Za-z0-9_]+\.s\.sol:[A-Za-z0-9_]+", stage.script)), f"stage {stage.name}: bad script")
        if stage.wait_until:
            parse_wait(stage.wait_until)
        if stage.before:
            _require(stage.before in WAITABLE, f"stage {stage.name}: bad 'before'")
        for phase in (stage.expect_phase or []) + ([stage.min_phase] if stage.min_phase is not None else []):
            _require(isinstance(phase, int) and 0 <= phase <= 5, f"stage {stage.name}: phase out of range")
        stages.append(stage)
    _require(bool(stages), "at least one stage is required")
    return PublicEpochConfig(
        lane=raw["lane"], hook=raw["hook"], router=raw["router"], token0=raw["token0"], token1=raw["token1"],
        pool_id=raw["poolId"], public_swap_router=raw["publicSwapRouter"], script=script, stages=stages,
        hook_version=raw.get("hookVersion", "unspecified"), owner_approved=raw.get("ownerApproved") is True,
        windows=windows, libraries=dict(raw.get("libraries", {})), extra_env=dict(raw.get("extraEnv", {})),
        state_signature=raw.get("stateSignature", STATE_SIG), state_fields=fields,
        faucet={**DEFAULT_FAUCET, **raw.get("faucet", {})}, notes=raw.get("notes", ""),
    )


def load_config(path: Path) -> PublicEpochConfig:
    return parse_config(json.loads(Path(path).read_text()))


def resolve_wait(expression: str, state: dict) -> int:
    field_name, offset = parse_wait(expression)
    return int(state[field_name]) + offset


def render_public_demo(config: PublicEpochConfig, state: dict) -> dict:
    """The exact ``ensemblelp-public-demo/v1`` document the frontend reads."""
    return {
        "schema": DEMO_SCHEMA,
        "chainId": LANES[config.lane]["chainId"],
        "publicSwapRouter": config.public_swap_router,
        "hook": config.hook,
        "router": config.router,
        "poolId": config.pool_id,
        "token0": config.token0,
        "token1": config.token1,
        "epoch": int(state["epoch"]),
        "openedAt": int(state["openedAt"]),
        "observationStartedAt": int(state["observationStartedAt"]),
        "observationEndsAt": int(state["observationEndsAt"]),
        "fixedCloseCap": int(state["fixedCloseCap"]),
        "faucet": dict(config.faucet),
        "notes": config.notes,
    }


class ScriptLane(Lane):
    """A :class:`Lane` whose Forge script is configurable and whose preflight only needs the roles in use."""

    def __init__(self, name: str, *, live: bool, url: str, wallets: Wallets, output: Path, script: str,
                 env: dict | None = None, libraries: dict | None = None, state_signature: str = STATE_SIG,
                 state_fields: list[str] | None = None, roles: tuple[str, ...] = ("deployer",)):
        super().__init__(name, live=live, url=url, wallets=wallets, output=output)
        self.script = script
        self.roles = roles
        self.state_signature = state_signature
        self.state_fields = state_fields or list(STATE_FIELDS)
        self.state["env"].update(env or {})
        self.state["libraries"].update(libraries or {})

    def preflight(self) -> None:
        chain_id = self.rpc.chain_id()
        if chain_id != self.lane["chainId"] or chain_id not in TESTNET_CHAIN_IDS:
            raise LaneError(f"wrong chain: expected {self.lane['chainId']}, got {chain_id}")
        if self.rpc.call("eth_getCode", [self.lane["poolManager"], "latest"]) in ("0x", ""):
            raise LaneError("canonical PoolManager has no code on this chain")
        for role in self.roles:
            balance = self.rpc.balance(self.wallets.address(role))
            self.log(f"{role} {self.wallets.address(role)} balance {balance / 1e18:.6f} ETH")
            if balance < (5 * 10**15 if role == "deployer" else 10**15):
                raise LaneError(f"{role} balance too low; stop and report instead of bridging")
        self.state["chainId"] = chain_id
        self.save()

    def epoch_state(self) -> dict:
        cast = shutil.which("cast") or "cast"
        out = run([cast, "call", self.state["env"]["LIVE_HOOK"], self.state_signature, "--rpc-url", self.url]).stdout.strip()
        values = split_tuple(out)
        if len(values) != len(self.state_fields):
            raise LaneError(f"unexpected getState field count {len(values)} (expected {len(self.state_fields)})")
        result = dict(zip(self.state_fields, values))
        for key in ("phase", "epoch", "commitDeadline", "revealDeadline", "openedAt", "observationStartedAt",
                    "observationEndsAt", "observationSwapCount", "activationDeadline", "fixedCloseCap"):
            result[key] = int(re.match(r"-?\d+", result[key]).group())
        return result

    def script_stage(self, stage: str, signature: str, extra_env: dict | None = None, *, broadcast: bool = True,
                     script: str | None = None):  # type: ignore[override]
        script = script or self.script
        env = self.base_env()
        env.update(extra_env or {})
        cmd = [shutil.which("forge") or "forge", "script", script, "--sig", signature, "--rpc-url", self.url, "--offline",
               "--color", "never", "-vv", *self.library_args()]
        if broadcast:
            cmd += ["--broadcast", "--slow", "--skip-simulation", "--gas-estimate-multiplier", "150", "--non-interactive",
                    "--sender", self.wallets.address("deployer"), "--always-use-create-2-factory", *self.wallets.forge_args()]
            if self.live:
                time.sleep(10)  # let a load-balanced node see the previous block before it simulates
        process = self.run_with_retry(cmd, env)
        if broadcast:
            file_name = Path(script.split(":")[0]).name
            function = signature.split("(", 1)[0]
            latest = PROTOCOL / "broadcast" / file_name / str(self.lane["chainId"]) / f"{function}-latest.json"
            if not latest.exists():
                raise LaneError(f"broadcast log missing for {stage}")
            directory = self.output / "broadcast"
            directory.mkdir(exist_ok=True)
            shutil.copyfile(latest, directory / f"{stage}.json")
            for receipt in json.loads(latest.read_text()).get("receipts", []):
                if receipt.get("status") != "0x1":
                    raise LaneError(f"reverted transaction in {stage}: {receipt.get('transactionHash')}")
                self.state["txs"].append({"stage": stage, "hash": receipt["transactionHash"]})
        return process

    def verify_receipts(self) -> dict:
        """Receipt/finality check (same rule as :meth:`Lane.verify`) without needing a v1 ``getState`` layout."""
        finalized_number = int(self.rpc.block("finalized")["number"], 16)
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
        return {"lane": self.name, "chainId": self.rpc.chain_id(), "finalizedHead": finalized_number,
                "allFinalized": ok, "transactions": rows}


class PublicEpochRun:
    """Drives the configured stage list on a :class:`ScriptLane`, resumably."""

    def __init__(self, config: PublicEpochConfig, lane: ScriptLane):
        self.config, self.lane = config, lane

    @staticmethod
    def env_for(config: PublicEpochConfig) -> dict:
        env = {
            "LIVE_HOOK": config.hook, "LIVE_ROUTER": config.router, "LIVE_TOKEN0": config.token0,
            "LIVE_TOKEN1": config.token1, "LIVE_PUBLIC_ROUTER": config.public_swap_router,
        }
        env.update({LIVE_WINDOW_ENV[key]: str(value) for key, value in config.windows.items()})
        env.update({key: str(value) for key, value in config.extra_env.items()})
        return env

    def run(self) -> None:
        lane, config = self.lane, self.config
        lane.preflight()
        state: dict | None = None
        for stage in config.stages:
            if lane.done(stage.name):
                continue
            needs_state = stage.wait_until or stage.before or stage.expect_phase
            if needs_state or state is None:
                state = lane.epoch_state()
            if stage.expect_phase is not None and state["phase"] not in stage.expect_phase:
                raise LaneError(f"stage {stage.name}: hook is in {PHASES[state['phase']]}, expected one of "
                                f"{[PHASES[p] for p in stage.expect_phase]}; refusing to touch it")
            if stage.before and lane.rpc.timestamp() >= state[stage.before]:
                raise LaneError(f"stage {stage.name}: {stage.before} already passed; start a fresh run with longer windows")
            if stage.wait_until:
                lane.wait_until(resolve_wait(stage.wait_until, state))
            process = lane.script_stage(stage.name, stage.signature, {k: str(v) for k, v in stage.env.items()}, script=stage.script)
            for name, label in stage.capture.items():
                lane.state["env"][name] = (parse_bytes_label(process.stdout, label[6:]) if label.startswith("bytes:")
                                           else parse_label(process.stdout, label))
            lane.mark(stage.name)
            if stage.min_phase is not None:
                state = lane.wait_state(stage.min_phase)
                lane.log(f"{stage.name}: phase {PHASES[state['phase']]} epoch {state['epoch']}")
            else:
                state = None
        self.write_outputs()

    def write_outputs(self) -> None:
        state = self.lane.epoch_state()
        demo = render_public_demo(self.config, state)
        # A fork rehearsal must never overwrite the file the frontend reads.
        target = (ROOT / "deployments" / self.config.lane / "public-demo.json" if self.lane.live
                  else self.lane.output / "public-demo.fork.json")
        target.write_text(json.dumps(demo, indent=2) + "\n")
        summary = {
            "schema": "ensemblelp-public-demo-run/v1", "lane": self.config.lane, "hookVersion": self.config.hook_version,
            "stages": self.lane.state["done"], "transactions": self.lane.state["txs"], "epochState": state,
        }
        (self.lane.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

    def verify(self) -> dict:
        report = self.lane.verify_receipts()
        state = self.lane.epoch_state()
        report.update({"phase": PHASES[state["phase"]], "epoch": state["epoch"],
                       "observationSwapCount": state["observationSwapCount"],
                       "observationEndsAt": state["observationEndsAt"]})
        (self.lane.output / "verify.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        return report


def plan_lines(config: PublicEpochConfig) -> list[str]:
    lines = [f"lane {config.lane} hook {config.hook} ({config.hook_version}) script {config.script}"]
    for index, stage in enumerate(config.stages, 1):
        bits = [stage.signature]
        if stage.script:
            bits.append(f"script={stage.script}")
        if stage.expect_phase is not None:
            bits.append("expect=" + "/".join(PHASES[p] for p in stage.expect_phase))
        if stage.wait_until:
            bits.append(f"wait>={stage.wait_until}")
        if stage.before:
            bits.append(f"before {stage.before}")
        if stage.min_phase is not None:
            bits.append(f"then phase>={PHASES[stage.min_phase]}")
        lines.append(f"{index:2d}. {stage.name}: " + " ".join(bits))
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", required=True, type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--plan", action="store_true", help="validate the config and print the stage plan")
    group.add_argument("--fork", action="store_true")
    group.add_argument("--live", action="store_true")
    group.add_argument("--verify", action="store_true")
    parser.add_argument("--rpc-url")
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
    except (ConfigError, KeyError, json.JSONDecodeError) as error:
        print(f"ERROR: invalid config: {error}", file=sys.stderr)
        return 2
    if args.plan:
        print("\n".join(plan_lines(config)))
        return 0
    if args.live and not config.owner_approved:
        print("ERROR: refusing --live: config does not set \"ownerApproved\": true", file=sys.stderr)
        return 2

    lane_cfg = LANES[config.lane]
    wallets = Wallets()
    fork = None
    try:
        wallets.unlock()
        if args.fork:
            fork = Fork({**lane_cfg, "rpc": args.rpc_url or lane_cfg["rpc"]})
            url, live = fork.url, False
            output = ROOT / "deployments" / config.lane / "public-demo" / "fork-rehearsal"
            if (output / "state.json").exists():
                (output / "state.json").unlink()
        else:
            url, live = args.rpc_url or lane_cfg["rpc"], True
            output = ROOT / "deployments" / config.lane / "public-demo"
        lane = ScriptLane(config.lane, live=live, url=url, wallets=wallets, output=output, script=config.script,
                          env=PublicEpochRun.env_for(config), libraries=config.libraries,
                          state_signature=config.state_signature, state_fields=config.state_fields,
                          roles=Wallets.ROLES)
        runner = PublicEpochRun(config, lane)
        if args.verify:
            report = runner.verify()
            print(json.dumps({k: v for k, v in report.items() if k != "transactions"}, indent=2))
            return 0 if report["allFinalized"] else 3
        runner.run()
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
