"""Render ``docs/TESTNET.md`` from the retained live-run summaries.

Every address, transaction hash and block number in the output comes from ``deployments/<lane>/live/summary.json``
and ``verify.json``; nothing is typed by hand.

    python3 -m tools.testnet_live.report
"""
from __future__ import annotations

import json
from pathlib import Path

from tools.testnet_live.lane import LANES, ROOT

OUT = ROOT / "docs" / "TESTNET.md"
STAGE_LABELS = {
    "core": "Tokens, Router, Scoring",
    "hook": "Hook (CREATE2), Router wiring, swap helper",
    "pool-init": "Initialise canonical v4 pool",
    "open-epoch": "Open epoch 1",
    "commit-alice": "Curator A commits",
    "commit-bob": "Curator B commits",
    "mint-inventory": "Mint demo inventory",
    "begin-reveal": "Start reveal phase",
    "reveal-alice": "Curator A reveals",
    "reveal-bob": "Curator B reveals",
    "lock": "Lock valid cohort",
    "apply": "Apply five-range allocation",
    "swap-one": "Swap 1 (observed)",
    "swap-two": "Swap 2, opposite direction (observed)",
    "close": "Flush occupancy at exclusive end",
    "finalize": "Score epoch, update weights",
    "remove": "Remove five positions",
}


def link(explorer: str, kind: str, value: str) -> str:
    return f"[`{value}`]({explorer}/{kind}/{value})"


def short(value: str) -> str:
    return f"{value[:10]}...{value[-6:]}"


def render_lane(name: str, summary: dict, verify: dict | None) -> str:
    explorer = summary["explorer"]
    contracts = summary["contracts"]
    lines = [f"## {name}", ""]
    lines += [f"Chain ID `{summary['chainId']}` · canonical PoolManager {link(explorer, 'address', summary['poolManager'])}", ""]
    lines += ["### Contracts", "", "| Contract | Address |", "|---|---|"]
    lines += [f"| `EnsembleHook` (AFTER_SWAP only, CREATE2) | {link(explorer, 'address', contracts['EnsembleHook'])} |",
              f"| `EnsembleRouter` | {link(explorer, 'address', contracts['EnsembleRouter'])} |",
              f"| `EnsembleScoring` | {link(explorer, 'address', contracts['EnsembleScoring'])} |",
              f"| Swap helper (unlock callback) | {link(explorer, 'address', contracts['SwapHelper'])} |",
              f"| Demo token0 | {link(explorer, 'address', contracts['tokens']['token0'])} |",
              f"| Demo token1 | {link(explorer, 'address', contracts['tokens']['token1'])} |"]
    for library, address in sorted(contracts["libraries"].items()):
        lines.append(f"| Library `{library}` | {link(explorer, 'address', address)} |")
    lines += ["", f"Pool ID: `{summary['poolId']}`", "",
              f"Hook salt `{summary['hookMining']['salt']}` mined in {summary['hookMining']['attempts']} attempts "
              f"(low 14 address bits = `0x40`, AFTER_SWAP only).", ""]
    lines += ["### Roles", "", "| Role | Address |", "|---|---|"]
    lines += [f"| {role} | {link(explorer, 'address', address)} |" for role, address in summary["roles"].items()]
    state = summary["finalEpochState"]
    lines += ["", "### Outcome", "",
              f"- Final phase: **{['IDLE', 'COMMIT', 'REVEAL', 'ACTIVE', 'CLOSING', 'FINALIZED'][state['phase']]}**",
              f"- Observed swaps: **{state['observationSwapCount']}**",
              f"- Observation window: `{state['observationStartedAt']}` to `{state['observationEndsAt']}` (exclusive end)",
              f"- Active position-set hash: `{summary['allocation']['activeSetHash']}`",
              f"- Allocation evidence hash: `{summary['allocation']['evidenceHash']}`", ""]
    if verify:
        finalized = sum(1 for tx in verify["transactions"] if tx.get("finalized"))
        lines += [f"- Receipts verified: **{finalized}/{len(verify['transactions'])}** at or below finalized head "
                  f"`{verify['finalizedHead']}` (success status, unchanged block hash)", ""]
    lines += ["### Transactions", "", "| Stage | Transaction | Block | Gas used | Finalized |", "|---|---|---:|---:|:---:|"]
    detail = {tx["hash"]: tx for tx in (verify or {}).get("transactions", [])}
    for tx in summary["transactions"]:
        row = detail.get(tx["hash"], {})
        label = STAGE_LABELS.get(tx["stage"], tx["stage"].replace("library-", "Library "))
        lines.append(f"| {label} | {link(explorer, 'tx', tx['hash'])} | {row.get('block', '')} | {row.get('gasUsed', '')} | "
                     f"{'yes' if row.get('finalized') else ''} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parts = [
        "# Live testnet deployment", "",
        "> **Testnet only.** Demo tokens are disposable mintable mocks, price marks are owner-supplied demo inputs, "
        "and nothing here is production liquidity, an audit, or an economic-performance claim.", "",
        "This page is **generated** by `python3 -m tools.testnet_live.report` from the retained run summaries under "
        "[`deployments/`](../deployments). Re-run `--verify` on the lane runner to re-check every receipt against the "
        "chain's finalized head.", "",
    ]
    found = False
    for name in LANES:
        base = ROOT / "deployments" / name / "live"
        summary_path, verify_path = base / "summary.json", base / "verify.json"
        if not summary_path.exists():
            continue
        found = True
        summary = json.loads(summary_path.read_text())
        verify = json.loads(verify_path.read_text()) if verify_path.exists() else None
        parts.append(render_lane(name, summary, verify))
    if not found:
        parts.append("_No completed live run is retained yet._\n")
    parts += [
        "## Reproduce", "",
        "```bash", "python3 -m tools.testnet_live.lane --lane ethereum-sepolia --fork     # rehearsal on an owned Anvil fork",
        "python3 -m tools.testnet_live.lane --lane ethereum-sepolia --live     # send real testnet transactions",
        "python3 -m tools.testnet_live.lane --lane ethereum-sepolia --verify   # receipts + finalized-head check",
        "python3 -m tools.testnet_live.report                                  # regenerate this page", "```", "",
        "See [`tools/testnet_live/README.md`](../tools/testnet_live/README.md) for the safety model.", "",
        "## Lessons recorded during the run", "",
        "- **Fork rehearsal is necessary but not sufficient.** Ethereum Sepolia prices contract creation far above the "
        "local EVM's schedule: a 4 KB token deployment needs about 4.7M gas on the live node versus about 0.7M in "
        "Forge's local simulation. The runner therefore lets the node estimate gas per transaction.",
        "- **One dependent transaction per script call.** Node-side estimation happens before earlier transactions in "
        "the same call are mined, so dependent steps (open epoch, then commit) are separate stages.",
        "- **Windows must cover real block times and tool start-up.** The commit/reveal windows are 420 s / 480 s.",
        "- **Public RPCs are load balanced.** Transient `block not found`, stale-nonce and stale-state reads before "
        "broadcast are retried after a short settle delay; anything after a transaction is sent is not, and post-"
        "transaction state reads poll until the node reflects the new phase.",
        "- **Bridge deposits need node-estimated gas too.** A first Sepolia-to-L2 deposit with a hard-coded 300k gas "
        "limit reverted (it used all 283k); the ETH was returned and only wei were spent. The helper now estimates gas "
        "and requires a successful receipt.",
        "- **One abandoned attempt is retained.** The first Ethereum Sepolia run opened an epoch, then the commit window "
        "expired while tooling errors were being fixed. It was archived under `deployments/ethereum-sepolia/live/attempts/` "
        "and a fresh lifecycle was run, reusing the five already-deployed (stateless) libraries.", "",
    ]
    OUT.write_text("\n".join(parts))
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
