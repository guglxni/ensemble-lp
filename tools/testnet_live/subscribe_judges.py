"""Subscribe one Lasna keeper to the three open judge epochs. Does not change their phases.

The epochs stay in COMMIT. This deploys one Reactive contract, three adapters, and the reserves.
It never calls reset, open, close, finalize, commit, or reveal.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tools.testnet_live.lane import LANES, PHASES, STATE_FIELDS, STATE_SIG, LaneError, Wallets, split_tuple
from tools.testnet_live.reactive_lane import (
    ADAPTER_RESERVE_WEI,
    OUTPUT,
    PROXY_RUNTIME_SHA256,
    REACTIVE_LANES,
    ReactiveRun,
    adapter_constructor_arg,
    code_sha256,
    rc_constructor_arg,
)

ROOT = Path(__file__).resolve().parents[2]
JUDGE_FILE = Path("/Users/aaryanguglani/Projects/ensemble-lp-open/deployments/judge-demo.json")
MAX_REQUESTS = 20_000
RC_RESERVE_WEI = 1_500_000_000_000_000_000  # 1.5 lREACT from the existing Lasna balance
FLOORS = {"ethereum-sepolia": 10**18, "base-sepolia": 3 * 10**16, "unichain-sepolia": 3 * 10**16}


def cast_out(*args: str) -> str:
    process = subprocess.run(["cast", *args], capture_output=True, text=True)
    if process.returncode != 0:
        raise LaneError(process.stderr[-500:])
    return process.stdout.strip()


def load_judges() -> list[dict]:
    document = json.loads(JUDGE_FILE.read_text())
    order = ("ethereum-sepolia", "base-sepolia", "unichain-sepolia")
    lanes = []
    for name in order:
        row = document["lanes"][name]
        epoch = row["judgeEpoch"]
        if row["chainId"] != LANES[name]["chainId"] or epoch["phase"] != "COMMIT" or epoch["epoch"] != 2:
            raise LaneError(f"{name} record is not epoch 2 COMMIT")
        if row["callbackProxy"] != REACTIVE_LANES[name]["callbackProxy"]:
            raise LaneError(f"{name} callback proxy is not the verified Omni proxy")
        lanes.append({
            "name": name,
            "chainId": row["chainId"],
            "rpc": LANES[name]["rpc"],
            "hook": row["hook"],
            "poolId": row["poolId"],
            "proxy": row["callbackProxy"],
            "epoch": epoch["epoch"],
            "configHash": epoch["configHash"],
            "commitDeadline": epoch["commitDeadline"],
        })
    return lanes


def chain_matches(lane: dict) -> None:
    raw = cast_out("call", lane["hook"], STATE_SIG, "--rpc-url", lane["rpc"])
    values = split_tuple(raw)
    if len(values) != len(STATE_FIELDS):
        raise LaneError(f"unexpected state shape for {lane['name']}")
    state = dict(zip(STATE_FIELDS, values))
    phase = int(state["phase"].split()[0])
    epoch = int(state["epoch"].split()[0])
    commit = int(state["commitDeadline"].split()[0])
    if PHASES[phase] != "COMMIT" or epoch != lane["epoch"] or commit != lane["commitDeadline"]:
        raise LaneError(f"{lane['name']} is not the recorded COMMIT epoch; not subscribing")
    if state["configHash"].lower() != lane["configHash"].lower():
        raise LaneError(f"{lane['name']} config hash changed; not subscribing")
    pool = cast_out("call", lane["hook"], "poolId()(bytes32)", "--rpc-url", lane["rpc"])
    if pool.lower() != lane["poolId"].lower():
        raise LaneError(f"{lane['name']} pool id changed; not subscribing")
    code = cast_out("code", lane["proxy"], "--rpc-url", lane["rpc"])
    if code_sha256(code) != PROXY_RUNTIME_SHA256:
        raise LaneError(f"{lane['name']} proxy runtime changed; not subscribing")
    if cast_out("codesize", lane["hook"], "--rpc-url", lane["rpc"]) in ("0", ""):
        raise LaneError(f"{lane['name']} hook has no code")


def use_lane(runner: ReactiveRun, lane: dict) -> None:
    runner.name = lane["name"]
    runner.lane = LANES[lane["name"]]
    runner.url = lane["rpc"]
    runner.rpc = type(runner.rpc)(lane["rpc"])


def balance(url: str, address: str) -> int:
    return int(cast_out("balance", address, "--rpc-url", url))


def subscribe(runner: ReactiveRun, judges: list[dict]) -> None:
    for lane in judges:
        chain_matches(lane)
    primary, *extras = judges
    deployer = runner.wallets.address("deployer")
    if not runner.done("deploy-rc"):
        result = runner.create(
            "deploy-rc",
            "src/reactive/EnsembleEpochReactive.sol:EnsembleEpochReactive",
            rc_constructor_arg(
                destination_chain_id=primary["chainId"], hook=primary["hook"], pool_id=primary["poolId"],
                epoch=primary["epoch"], config_hash=primary["configHash"], max_requests=MAX_REQUESTS,
            ),
            chain="lasna",
        )
        runner.reactive().setdefault("keeper", {})["rc"] = result["deployedTo"]
        runner.save()
        runner.mark("deploy-rc")
    rc = runner.reactive()["keeper"]["rc"]
    adapters = runner.reactive()["keeper"].setdefault("adapters", {})
    for lane in judges:
        stage = f"deploy-adapter-{lane['name']}"
        if runner.done(stage):
            continue
        use_lane(runner, lane)
        result = runner.create(
            stage,
            "src/reactive/EnsembleReactiveAdapter.sol:EnsembleReactiveAdapter",
            adapter_constructor_arg(
                destination_chain_id=lane["chainId"], callback_proxy=lane["proxy"], reactive=rc,
                hook=lane["hook"], pool_id=lane["poolId"], epoch=lane["epoch"], config_hash=lane["configHash"],
            ),
        )
        adapters[lane["name"]] = result["deployedTo"]
        runner.save()
        runner.mark(stage)
    if not runner.done("set-callback"):
        runner.send("set-callback", rc, "setCallback(address)", adapters[primary["name"]], chain="lasna")
        runner.mark("set-callback")
    for index, lane in enumerate(extras):
        stage = f"add-destination-{lane['name']}"
        if not runner.done(stage):
            arg = rc_constructor_arg(
                destination_chain_id=lane["chainId"], hook=lane["hook"], pool_id=lane["poolId"],
                epoch=lane["epoch"], config_hash=lane["configHash"], max_requests=MAX_REQUESTS,
            )
            runner.send(stage, rc, "addDestination((uint256,address,bytes32,uint64,bytes32,uint32))", arg, chain="lasna")
            runner.mark(stage)
    for index, lane in enumerate(extras):
        stage = f"set-extra-{lane['name']}"
        if not runner.done(stage):
            runner.send(stage, rc, "setExtraCallback(uint8,address)", str(index), adapters[lane["name"]], chain="lasna")
            runner.mark(stage)
    if not runner.done("fund-rc"):
        have = balance(runner.lasna.url, deployer)
        if have < RC_RESERVE_WEI + 2 * 10**17:
            raise LaneError("Lasna balance cannot fund the RC reserve and still pay gas")
        runner.send("fund-rc", "0x8888888888888888888888888888888888888888", "depositTo(address)", rc, value_wei=RC_RESERVE_WEI, chain="lasna")
        runner.mark("fund-rc")
    for lane in judges:
        stage = f"fund-adapter-{lane['name']}"
        if runner.done(stage):
            continue
        use_lane(runner, lane)
        before = balance(lane["rpc"], deployer)
        if before - ADAPTER_RESERVE_WEI < FLOORS[lane["name"]]:
            raise LaneError(f"{lane['name']} balance would fall below the floor")
        runner.send(stage, lane["proxy"], "depositTo(address)", adapters[lane["name"]], value_wei=ADAPTER_RESERVE_WEI)
        runner.mark(stage)
    for lane in judges:
        chain_matches(lane)
    print(json.dumps({"rc": rc, "adapters": adapters}, indent=2))


def main() -> int:
    judges = load_judges()
    wallets = Wallets()
    wallets.unlock()
    output = OUTPUT / "judge-subscribe"
    runner = ReactiveRun("ethereum-sepolia", live=True, url=LANES["ethereum-sepolia"]["rpc"], lasna_url="https://lasna-rpc.rnk.dev/", wallets=wallets, output=output)
    try:
        subscribe(runner, judges)
    finally:
        wallets.cleanup()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except LaneError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
