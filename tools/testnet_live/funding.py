"""Read public testnet balances and compare them with the canary admission floors."""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from urllib.error import URLError

from tools.testnet_live.lane import CORE_LANES, MIN_ROLE_BALANCE_WEI, LaneError, Rpc, Wallets
from tools.testnet_live.reactive_lane import LASNA, MIN_REUSE_LREACT_WEI, ADAPTER_RESERVE_WEI

# Official Circle testnet USDC, also pinned by the treasury verifier.
BASE_USDC = "0x036CbD53842c5426634e7929541eC2318f3dCF7e"


def balance_rows(name: str, chain: dict, addresses: dict, rpc: Rpc) -> dict:
    if rpc.chain_id() != chain["chainId"]:
        raise LaneError("wrong RPC chain")
    if name == "lasna":
        thresholds = {"deployer": MIN_REUSE_LREACT_WEI}
        symbol = "lREACT"
    else:
        thresholds = dict(MIN_ROLE_BALANCE_WEI)
        if name == "unichain-sepolia":
            thresholds["deployer"] += ADAPTER_RESERVE_WEI
        symbol = "ETH"

    rows = []

    def measure(role: str, token: str, units: int, minimum: int, decimals: int) -> None:
        rows.append({"role": role, "asset": token, "address": addresses[role], "decimals": decimals,
                     "balanceAtomic": str(units), "minimumAtomic": str(minimum),
                     "shortfallAtomic": str(max(0, minimum - units))})

    for role, minimum in thresholds.items():
        measure(role, symbol, rpc.balance(addresses[role]), minimum, 18)
    if name == "base-sepolia":
        decimals = rpc.call("eth_call", [{"to": BASE_USDC, "data": "0x313ce567"}, "latest"])
        if int(decimals, 16) != 6:
            raise LaneError("unexpected USDC precision")
        calldata = "0x70a08231" + addresses["deployer"][2:].lower().rjust(64, "0")
        amount = rpc.call("eth_call", [{"to": BASE_USDC, "data": calldata}, "latest"])
        measure("deployer", "test USDC", int(amount, 16), 2_000_000, 6)
    status = "shortfall" if any(int(row["shortfallAtomic"]) for row in rows) else "floor-met"
    return {"lane": name, "chainId": chain["chainId"], "status": status, "balances": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    chains = {**CORE_LANES, "lasna": LASNA}
    parser.add_argument("--lane", choices=chains, action="append", help="Repeat to select several lanes")
    names = parser.parse_args().lane or list(chains)
    wallets = Wallets()
    try:
        addresses = {role: wallets.address(role) for role in Wallets.ROLES}
    finally:
        wallets.cleanup()

    def check(name: str) -> dict:
        chain = chains[name]
        try:
            return balance_rows(name, chain, addresses, Rpc(chain["rpc"]))
        except (URLError, OSError, LaneError, ValueError, KeyError) as exc:
            return {"lane": name, "chainId": chain["chainId"], "status": "unavailable", "reason": type(exc).__name__}

    with ThreadPoolExecutor(max_workers=len(chains)) as pool:
        results = list(pool.map(check, dict.fromkeys(names)))
    print(json.dumps({"schema": 1, "checks": results}, indent=2))
    return 0 if all(result["status"] == "floor-met" for result in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
