"""Deploy and verify ``EnsemblePublicSwapRouter`` on a testnet lane.

The router is hook-agnostic and stateless, so one deployment per chain serves every hook version (v1 fixed roster and the
open-roster hooks).  The journal and summary live in ``deployments/<lane>/public-router/``.

    python3 -m tools.testnet_live.public_router --lane base-sepolia --fork     # rehearsal on an owned Anvil fork
    python3 -m tools.testnet_live.public_router --lane base-sepolia --live     # real transaction
    python3 -m tools.testnet_live.public_router --lane base-sepolia --verify   # receipts, finality, code/manager readback
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

from tools.demo.local_demo import parse_label
from tools.testnet_live.lane import LANES, ROOT, Fork, LaneError, Wallets, run
from tools.testnet_live.public_epoch import ScriptLane

SCRIPT = "script/DeployPublicSwapRouter.s.sol:DeployPublicSwapRouter"
STAGE = "deploy-public-router"
ZERO_WORD = "0x" + "0" * 64


def normalize_address(value: str) -> str:
    return "0x" + value.lower().removeprefix("0x").zfill(40)[-40:]


def readback(url: str, router: str, manager: str) -> dict:
    """Read the deployed code and the ``manager`` immutable straight from the chain."""
    cast = shutil.which("cast") or "cast"
    code = run([cast, "code", router, "--rpc-url", url]).stdout.strip()
    if code in ("", "0x"):
        raise LaneError("public router has no code")
    reported = normalize_address(run([cast, "call", router, "manager()(address)", "--rpc-url", url]).stdout.strip())
    codehash = run([cast, "keccak", code]).stdout.strip()
    return {
        "codeBytes": (len(code) - 2) // 2,
        "codeHash": codehash,
        "manager": reported,
        "managerMatchesLane": reported == normalize_address(manager),
    }


def deploy(lane: ScriptLane) -> dict:
    lane.preflight()
    if not lane.done(STAGE):
        process = lane.script_stage(STAGE, "deploy()")
        lane.state["env"]["LIVE_PUBLIC_ROUTER"] = parse_label(process.stdout, "LIVE_PUBLIC_ROUTER")
        lane.mark(STAGE)
    router = lane.state["env"]["LIVE_PUBLIC_ROUTER"]
    info = readback(lane.url, router, lane.lane["poolManager"])
    if not info["managerMatchesLane"]:
        raise LaneError(f"router manager {info['manager']} differs from lane PoolManager {lane.lane['poolManager']}")
    summary = {
        "schema": "ensemblelp-public-router/v1",
        "lane": lane.name,
        "chainId": lane.lane["chainId"],
        "mode": "live" if lane.live else "fork-rehearsal",
        "explorer": lane.lane["explorer"],
        "poolManager": lane.lane["poolManager"],
        "publicSwapRouter": router,
        "deployer": lane.wallets.address("deployer"),
        "readback": info,
        "transactions": lane.state["txs"],
        "notes": "Unaudited demo helper. Hook-agnostic, stateless, ERC20-only exact-input router.",
    }
    (lane.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return summary


def verify(lane: ScriptLane) -> dict:
    report = lane.verify_receipts()
    router = lane.state["env"]["LIVE_PUBLIC_ROUTER"]
    report["readback"] = readback(lane.url, router, lane.lane["poolManager"])
    report["publicSwapRouter"] = router
    report["ok"] = report["allFinalized"] and report["readback"]["managerMatchesLane"]
    (lane.output / "verify.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lane", choices=sorted(LANES), required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fork", action="store_true")
    group.add_argument("--live", action="store_true")
    group.add_argument("--verify", action="store_true")
    parser.add_argument("--rpc-url")
    args = parser.parse_args(argv)
    lane_cfg = LANES[args.lane]
    base = ROOT / "deployments" / args.lane / "public-router"
    wallets = Wallets()
    fork = None
    try:
        wallets.unlock()
        env = {}
        if args.fork:
            fork = Fork({**lane_cfg, "rpc": args.rpc_url or lane_cfg["rpc"]})
            output = base / "fork-rehearsal"
            if (output / "state.json").exists():
                (output / "state.json").unlink()
            lane = ScriptLane(args.lane, live=False, url=fork.url, wallets=wallets, output=output, script=SCRIPT, env=env)
            print(json.dumps(deploy(lane)["readback"], indent=2))
            return 0
        lane = ScriptLane(args.lane, live=True, url=args.rpc_url or lane_cfg["rpc"], wallets=wallets, output=base,
                          script=SCRIPT, env=env)
        if args.live:
            print(json.dumps(deploy(lane)["readback"], indent=2))
            return 0
        report = verify(lane)
        print(json.dumps({k: v for k, v in report.items() if k != "transactions"}, indent=2))
        return 0 if report["ok"] else 3
    except LaneError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    finally:
        if fork:
            fork.stop()
        wallets.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
