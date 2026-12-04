"""Arm one Lasna keeper for the three open-roster judge hooks, then pause it.

The judge epochs stay in their long commit windows. This does not open, close, or finalize them.
The constructor subscribes to Cron100 immediately, so the keeper is paused at the end: a week of
ticks cannot be funded from the Lasna balance, and the subscription matches every Cron100 log.
Resume is a separate later step, before the December 11 close window.

No broadcast unless this file is executed. Resumable via deployments/reactive/judge-hooks/journal.json.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from tools.testnet_live.lane import ROOT, Wallets, run
from tools.testnet_live.reactive_lane import (
    ADAPTER_RESERVE_WEI,
    LASNA,
    RC_RESERVE_WEI,
    REACTIVE_LANES,
    adapter_constructor_arg,
    code_sha256,
    rc_constructor_arg,
)

MARKER = Path("/Users/aaryanguglani/Projects/ensemble-lp-open/deployments/DEMO-DEPLOYMENTS-READY")
OUTPUT = ROOT / "deployments" / "reactive" / "judge-hooks"
JOURNAL = OUTPUT / "journal.json"
MAX_REQUESTS = 48
ETH_FLOOR = 10**18
L2_FLOOR = 3 * 10**16
PRIMARY = "ethereum-sepolia"
EXTRAS = ("base-sepolia", "unichain-sepolia")


def cast_rpc(url: str, *args: str) -> str:
    return run([shutil.which("cast") or "cast", *args, "--rpc-url", url], cwd=ROOT).stdout.strip()


def nonce(url: str, address: str, block: str = "latest") -> int:
    extra = ["--block", block] if block != "latest" else []
    return int(cast_rpc(url, "nonce", address, *extra).split()[0])


def balance(url: str, address: str) -> int:
    return int(cast_rpc(url, "balance", address).split()[0])


def code(url: str, address: str) -> str:
    return cast_rpc(url, "code", address)


def require_settled(url: str, address: str, label: str) -> int:
    latest, pending = nonce(url, address), nonce(url, address, "pending")
    if latest != pending:
        raise SystemExit(f"{label} nonce not settled: latest {latest} pending {pending}")
    return latest


def cast_call(url: str, address: str, signature: str, *args: str) -> str:
    command = [shutil.which("cast") or "cast", "call", address, signature, *args, "--rpc-url", url]
    return run(command, cwd=ROOT).stdout.strip().split()[0]


def send(url: str, wallets: Wallets, to: str, signature: str, *args: str, value: int = 0) -> dict:
    before = require_settled(url, wallets.address("deployer"), signature)
    command = [
        shutil.which("cast") or "cast", "send", to, signature, *args,
        "--rpc-url", url, "--json", "--value", str(value), *wallets.deployer_args(),
    ]
    process = run(command, cwd=ROOT, check=False)
    if process.returncode != 0:
        after = nonce(url, wallets.address("deployer"), "pending")
        tail = (process.stdout + process.stderr)[-1500:]
        if after != before:
            raise SystemExit(f"send may have been broadcast (nonce {before}->{after}). NOT retrying.\n{tail}")
        raise SystemExit(f"send failed before a nonce move. NOT retrying.\n{tail}")
    receipt = json.loads(process.stdout)
    if receipt.get("status") not in ("0x1", 1, "1"):
        raise SystemExit(f"reverted: {receipt.get('transactionHash')}")
    return receipt


def create(url: str, wallets: Wallets, contract: str, constructor_arg: str) -> dict:
    before = require_settled(url, wallets.address("deployer"), contract)
    command = [
        shutil.which("forge") or "forge", "create", contract, "--broadcast", "--rpc-url", url, "--offline", "--json",
        *wallets.deployer_args(), "--constructor-args", constructor_arg,
    ]
    process = run(command, check=False)
    if process.returncode != 0:
        after = nonce(url, wallets.address("deployer"), "pending")
        tail = (process.stdout + process.stderr)[-2000:]
        if after != before:
            raise SystemExit(f"create may have been broadcast (nonce {before}->{after}). NOT retrying.\n{tail}")
        raise SystemExit(f"create failed before a nonce move. NOT retrying.\n{tail}")
    result = json.loads(process.stdout)
    receipt_text = None
    deadline = time.time() + 180
    while time.time() < deadline:
        process = run([shutil.which("cast") or "cast", "receipt", result["transactionHash"], "--rpc-url", url, "--json"], cwd=ROOT, check=False)
        if process.returncode == 0 and process.stdout.strip():
            receipt_text = process.stdout
            break
        time.sleep(3)
    if not receipt_text:
        raise SystemExit(f"deploy receipt missing: {result['transactionHash']}")
    receipt = json.loads(receipt_text)
    if receipt.get("status") != "0x1":
        raise SystemExit(f"deploy did not succeed: {result['transactionHash']}")
    result["gasUsed"] = int(receipt["gasUsed"], 16)
    result["blockNumber"] = int(receipt["blockNumber"], 16)
    return result


def load() -> dict:
    if JOURNAL.exists():
        return json.loads(JOURNAL.read_text())
    return {"stages": {}, "lanes": {}}


def save(journal: dict) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    JOURNAL.write_text(json.dumps(journal, indent=2, sort_keys=True) + "\n")


def lane_arg(lane: dict) -> str:
    return rc_constructor_arg(
        destination_chain_id=lane["chainId"], hook=lane["hook"], pool_id=lane["poolId"],
        epoch=lane["epoch"], config_hash=lane["configHash"], max_requests=MAX_REQUESTS,
    )


def main() -> None:
    marker = json.loads(MARKER.read_text())
    lanes = {}
    for name in (PRIMARY, *EXTRAS):
        item = dict(marker["lanes"][name])
        info = REACTIVE_LANES[name]
        url = {"ethereum-sepolia": "https://ethereum-sepolia-rpc.publicnode.com",
               "base-sepolia": "https://sepolia.base.org",
               "unichain-sepolia": "https://sepolia.unichain.org"}[name]
        item["url"] = url
        item["proxy"] = info["callbackProxy"]
        runtime = code(url, info["callbackProxy"])
        if code_sha256(runtime) != info["callbackProxyRuntimeSha256"]:
            raise SystemExit(f"{name} proxy runtime does not match the verified hash")
        pool = cast_call(url, item["hook"], "poolId()(bytes32)")
        if pool.lower() != item["poolId"].lower():
            raise SystemExit(f"{name} pool id mismatch")
        phase_epoch = run([shutil.which("cast") or "cast", "call", item["hook"], "getState()(uint8,uint64)", "--rpc-url", url], cwd=ROOT).stdout.split()
        if int(phase_epoch[0]) != 1 or int(phase_epoch[1]) != item["epoch"]:
            raise SystemExit(f"{name} is not COMMIT epoch {item['epoch']}")
        item["configHash"] = cast_call(url, item["hook"], "getConfigHash(uint64)(bytes32)", str(item["epoch"]))
        lanes[name] = item

    wallets = Wallets()
    wallets.unlock()
    deployer = wallets.address("deployer")
    journal = load()
    journal["lanes"] = {name: {key: lanes[name][key] for key in ("chainId", "hook", "poolId", "epoch", "configHash", "proxy")} for name in lanes}
    journal["balancesBefore"] = {
        "ethereum": balance(lanes[PRIMARY]["url"], deployer),
        "base": balance(lanes["base-sepolia"]["url"], deployer),
        "unichain": balance(lanes["unichain-sepolia"]["url"], deployer),
        "lasna": balance(LASNA["rpc"], deployer),
    }
    save(journal)
    try:
        if "deploy-rc" not in journal["stages"]:
            result = create(
                LASNA["rpc"], wallets, "src/reactive/EnsembleEpochReactive.sol:EnsembleEpochReactive", lane_arg(lanes[PRIMARY]),
            )
            journal["stages"]["deploy-rc"] = {"address": result["deployedTo"], "hash": result["transactionHash"], "gasUsed": result["gasUsed"]}
            save(journal)
            print("rc", result["deployedTo"], result["transactionHash"])
        rc = journal["stages"]["deploy-rc"]["address"]
        if "fund-rc" not in journal["stages"]:
            if balance(LASNA["rpc"], deployer) - RC_RESERVE_WEI < 10**18:
                raise SystemExit("funding the RC would leave under 1 lREACT")
            receipt = send(LASNA["rpc"], wallets, LASNA["system"], "depositTo(address)", rc, value=RC_RESERVE_WEI)
            journal["stages"]["fund-rc"] = {"hash": receipt["transactionHash"], "gasUsed": int(receipt["gasUsed"], 16)}
            save(journal)
        for index, name in enumerate(EXTRAS):
            stage = f"add-{name}"
            if stage not in journal["stages"]:
                receipt = send(
                    LASNA["rpc"], wallets, rc,
                    "addDestination((uint256,address,bytes32,uint64,bytes32,uint32))",
                    lane_arg(lanes[name]),
                )
                journal["stages"][stage] = {"hash": receipt["transactionHash"], "index": index, "gasUsed": int(receipt["gasUsed"], 16)}
                save(journal)
        for name, lane in lanes.items():
            stage = f"deploy-adapter-{name}"
            if stage in journal["stages"]:
                continue
            floor = ETH_FLOOR if name == PRIMARY else L2_FLOOR
            if balance(lane["url"], deployer) < floor + ADAPTER_RESERVE_WEI:
                raise SystemExit(f"{name} balance would fall through the floor")
            result = create(
                lane["url"], wallets, "src/reactive/EnsembleReactiveAdapter.sol:EnsembleReactiveAdapter",
                adapter_constructor_arg(
                    destination_chain_id=lane["chainId"], callback_proxy=lane["proxy"], reactive=rc, hook=lane["hook"],
                    pool_id=lane["poolId"], epoch=lane["epoch"], config_hash=lane["configHash"],
                ),
            )
            journal["stages"][stage] = {"address": result["deployedTo"], "hash": result["transactionHash"], "gasUsed": result["gasUsed"]}
            save(journal)
            print(name, "adapter", result["deployedTo"])
        eth_adapter = journal["stages"][f"deploy-adapter-{PRIMARY}"]["address"]
        if "set-callback" not in journal["stages"]:
            receipt = send(LASNA["rpc"], wallets, rc, "setCallback(address)", eth_adapter)
            journal["stages"]["set-callback"] = {"hash": receipt["transactionHash"], "gasUsed": int(receipt["gasUsed"], 16)}
            save(journal)
        for index, name in enumerate(EXTRAS):
            stage = f"set-extra-{name}"
            if stage in journal["stages"]:
                continue
            adapter = journal["stages"][f"deploy-adapter-{name}"]["address"]
            receipt = send(LASNA["rpc"], wallets, rc, "setExtraCallback(uint8,address)", str(index), adapter)
            journal["stages"][stage] = {"hash": receipt["transactionHash"], "gasUsed": int(receipt["gasUsed"], 16)}
            save(journal)
        for name, lane in lanes.items():
            stage = f"fund-adapter-{name}"
            if stage in journal["stages"]:
                continue
            floor = ETH_FLOOR if name == PRIMARY else L2_FLOOR
            if balance(lane["url"], deployer) - ADAPTER_RESERVE_WEI < floor:
                raise SystemExit(f"{name} adapter funding would breach the floor")
            adapter = journal["stages"][f"deploy-adapter-{name}"]["address"]
            receipt = send(lane["url"], wallets, lane["proxy"], "depositTo(address)", adapter, value=ADAPTER_RESERVE_WEI)
            journal["stages"][stage] = {"hash": receipt["transactionHash"], "gasUsed": int(receipt["gasUsed"], 16)}
            save(journal)
        if "pause" not in journal["stages"]:
            receipt = send(LASNA["rpc"], wallets, rc, "pause()")
            journal["stages"]["pause"] = {"hash": receipt["transactionHash"], "gasUsed": int(receipt["gasUsed"], 16)}
            save(journal)
        journal["readback"] = {
            "subscribed": cast_call(LASNA["rpc"], rc, "subscribed()(bool)"),
            "callback": cast_call(LASNA["rpc"], rc, "callback()(address)"),
            "remaining": cast_call(LASNA["rpc"], rc, "remainingRequests()(uint256)"),
            "extraCount": cast_call(LASNA["rpc"], rc, "extraLaneCount()(uint8)"),
        }
        journal["balancesAfter"] = {
            "ethereum": balance(lanes[PRIMARY]["url"], deployer),
            "base": balance(lanes["base-sepolia"]["url"], deployer),
            "unichain": balance(lanes["unichain-sepolia"]["url"], deployer),
            "lasna": balance(LASNA["rpc"], deployer),
        }
        journal["pausedBecause"] = (
            "Cron100 matches every Lasna tick, not this hook. The judge epochs are in COMMIT until 2026-12-11. "
            "Leaving the RC subscribed would spend the request budget and the lREACT reserve long before the close window. "
            "Resume before that window if these epochs should be closed by callback."
        )
        save(journal)
        print(json.dumps({"rc": rc, "readback": journal["readback"]}, indent=2))
    except SystemExit:
        rc = journal["stages"].get("deploy-rc", {}).get("address")
        if rc and "pause" not in journal["stages"]:
            try:
                receipt = send(LASNA["rpc"], wallets, rc, "pause()")
                journal["stages"]["pause"] = {"hash": receipt["transactionHash"], "gasUsed": int(receipt["gasUsed"], 16), "reason": "failure-path"}
                save(journal)
                print("paused after failure", receipt["transactionHash"])
            except SystemExit as pause_error:
                print(pause_error)
        raise
    finally:
        wallets.cleanup()


if __name__ == "__main__":
    main()
