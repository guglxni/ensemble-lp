"""Fund the OP-Stack test lanes from Ethereum Sepolia through the official L1 standard bridges.

Sending plain ETH to an OP-Stack ``L1StandardBridgeProxy`` triggers its ``receive()`` -> ``depositETH`` path and credits
the *same address* on the L2 after the sequencer processes the deposit (typically 1-3 minutes).

Safety:
* Only the two bridge proxies below are accepted; each is re-verified on chain before use (code present, ``otherBridge()``
  is the L2 predeploy ``0x4200...0010``, not paused).
* Amounts are capped per run; the sender and destination are always the same role address.
* Keystore passwords come from the macOS Keychain via 0600 files that are removed afterwards.

    python3 -m tools.testnet_live.bridge --to base-sepolia --dry-run
    python3 -m tools.testnet_live.bridge --to base-sepolia
    python3 -m tools.testnet_live.bridge --to unichain-sepolia
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from decimal import Decimal

from tools.testnet_live.lane import LANES, LaneError, Rpc, Wallets, run

L1_RPC = LANES["ethereum-sepolia"]["rpc"]
L2_PREDEPLOY_BRIDGE = "0x4200000000000000000000000000000000000010"

# Superchain Registry (unichain) and docs.base.org "Base contracts" (Sepolia section), re-verified on chain below.
BRIDGES = {
    "base-sepolia": "0xfd0Bf71F60660E2f608ed56e1659C450eB113120",
    "unichain-sepolia": "0xea58fcA6849d79EAd1f26608855c2D6407d54Ce2",
}
AMOUNTS_ETH = {"deployer": Decimal("0.02"), "curatorA": Decimal("0.005"), "curatorB": Decimal("0.005")}
MAX_TOTAL_ETH = Decimal("0.05")


def cast(*args: str) -> str:
    return run([shutil.which("cast") or "cast", *args]).stdout.strip()


def verify_bridge(address: str) -> None:
    code = Rpc(L1_RPC).call("eth_getCode", [address, "latest"])
    if code in ("0x", ""):
        raise LaneError("bridge has no code")
    other = cast("call", address, "otherBridge()(address)", "--rpc-url", L1_RPC).lower()
    if other != L2_PREDEPLOY_BRIDGE:
        raise LaneError(f"unexpected otherBridge {other}")
    if cast("call", address, "paused()(bool)", "--rpc-url", L1_RPC) != "false":
        raise LaneError("bridge is paused")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--to", choices=sorted(BRIDGES), required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if sum(AMOUNTS_ETH.values()) > MAX_TOTAL_ETH:
        raise SystemExit("configured amounts exceed the per-run cap")

    bridge, target = BRIDGES[args.to], LANES[args.to]
    wallets = Wallets()
    try:
        verify_bridge(bridge)
        print(f"bridge {bridge} verified (otherBridge={L2_PREDEPLOY_BRIDGE}, not paused)")
        l1, l2 = Rpc(L1_RPC), Rpc(target["rpc"])
        if l2.chain_id() != target["chainId"]:
            raise LaneError("destination RPC reports the wrong chain")
        wallets.unlock()
        receipts = []
        for role, amount in AMOUNTS_ETH.items():
            address = wallets.address(role)
            before = l2.balance(address)
            wei = int(amount * 10**18)
            if before >= wei // 2:
                print(f"{role}: already {before / 1e18:.6f} ETH on {args.to}; skipping")
                continue
            if args.dry_run:
                print(f"{role}: would deposit {amount} ETH -> {args.to} for {address}")
                continue
            keystore = wallets.entries[role]["keystore"]
            # No hard-coded gas limit: Ethereum Sepolia's state-creation pricing exceeds the usual 200k-300k budget,
            # so let the node estimate and then require a successful receipt.
            out = cast("send", bridge, "--value", f"{wei}", "--keystore", keystore,
                       "--password-file", str(wallets.password_files[role]), "--rpc-url", L1_RPC, "--json")
            tx = json.loads(out)
            if tx.get("status") not in ("0x1", 1, "1"):
                raise LaneError(f"{role}: L1 deposit transaction {tx['transactionHash']} did not succeed")
            receipts.append({"role": role, "address": address, "l1Tx": tx["transactionHash"], "amountEth": str(amount)})
            print(f"{role}: L1 deposit tx {tx['transactionHash']} ({amount} ETH)")
        if args.dry_run:
            return 0
        deadline = time.time() + 900
        while time.time() < deadline:
            pending = [r for r in receipts if l2.balance(r["address"]) == 0]
            if not pending:
                break
            time.sleep(10)
        for role in AMOUNTS_ETH:
            print(f"{role} {args.to} balance: {l2.balance(wallets.address(role)) / 1e18:.6f} ETH")
        return 0
    except LaneError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    finally:
        wallets.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
