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
    "fund-lasna": "Faucet request (ETH to lREACT)",
    "reset-epoch": "Reset finalized epoch to IDLE",
    "deploy-rc": "Deploy RC (Lasna)",
    "deploy-adapter": "Deploy adapter",
    "set-callback": "RC setCallback(adapter)",
    "fund-rc-reserves": "RC reserves (depositTo)",
    "fund-adapter-reserves": "Adapter reserves (proxy depositTo)",
    "pause-rc": "RC pause() (stop Cron100 billing)",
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

REACTIVE_DIR = ROOT / "deployments" / "reactive"
PHASE_NAMES = ["IDLE", "COMMIT", "REVEAL", "ACTIVE", "CLOSING", "FINALIZED"]


def fmt_units(wei: int | str, places: int = 6) -> str:
    return f"{int(wei) / 1e18:.{places}f}"


def render_reactive(summary: dict, verify: dict | None, diagnosis: dict | None) -> str:
    """Reactive keeper section, generated only from ``deployments/reactive/*.json``; nothing typed by hand."""
    lane_explorer, lasna_explorer = summary["explorers"]["lane"], summary["explorers"]["lasna"]
    keeper = summary["keeper"]
    rc, adapter = keeper["rc"], keeper["adapter"]
    funding = summary["funding"]
    requests = keeper.get("rcRequests", [])
    events = keeper.get("destinationEvents", [])
    applied = [event for event in events if event["event"] == "EpochKeepApplied"]
    callback_proven = bool(requests) and bool(applied)
    lines = ["## Reactive keeper (Lasna RC + destination adapter)", ""]
    lines += [
        "Issue [#6](https://github.com/guglxni/ensemble-lp/issues/6). The Reactive contract (RC) lives on Reactive Lasna "
        f"(`{summary['lasnaChainId']}`); Lasna has no official Uniswap v4 `PoolManager`, so the adapter lives on the existing "
        f"{summary['lane']} lane (`{summary['laneChainId']}`), which was chosen because it is the lane with the funded deployer, is the "
        "reference lane of the frozen keeper spec, and has the lowest gas price. Generated from "
        "`deployments/reactive/summary.json` and `verify.json`.", ""]
    if callback_proven:
        lines += [f"**Result: {len(applied)} Reactive callback(s) were delivered and applied to the lane.**", ""]
    else:
        lines += ["**Result: DEPLOYED AND ARMED, BUT NO REACTIVE CALLBACK WAS EVER REQUESTED OR DELIVERED.** "
                  f"The RC recorded {len(requests)} callback requests; the epoch was finalized by a "
                  "clearly labelled **manual fallback** (`fallback-*` rows below), not by the keeper. See the finding below.", ""]
    lines += ["### Keeper contracts", "", "| Item | Value |", "|---|---|",
              f"| RC `EnsembleEpochReactive` (Lasna) | [`{rc['address']}`]({lasna_explorer}/address/{rc['address']}) |",
              f"| Adapter `EnsembleReactiveAdapter` ({summary['lane']}) | {link(lane_explorer, 'address', adapter['address'])} |",
              f"| Callback proxy (Reactive docs, code hash checked) | {link(lane_explorer, 'address', summary['reactiveNetwork']['callbackProxy'])} |",
              f"| Lasna system contract | [`{summary['reactiveNetwork']['system']}`]({lasna_explorer}/address/{summary['reactiveNetwork']['system']}) |",
              f"| Cron100 emitter / topic0 | `{summary['reactiveNetwork']['cronEmitter']}` / `{summary['reactiveNetwork']['cron100Topic0']}` |",
              f"| Target hook / pool | {link(lane_explorer, 'address', summary['hook'])} / `{summary['poolId']}` |",
              f"| Target epoch / config hash | `{summary['epoch']['epoch']}` / `{summary['epoch']['configHash']}` |",
              f"| Callback | `{summary['parameters']['callbackSignature']}` = `{summary['parameters']['callbackSelector']}`, gas limit `{summary['parameters']['callbackGasLimit']}`, request cap `{summary['parameters']['maxRequests']}` |", ""]
    read = keeper["readback"]
    lines += ["Immutables read back on chain after arming: RC `callback` = adapter "
              f"(`{read['rc']['callback']}`), RC `subscribed` = `{read['rc']['subscribed']}`, adapter `_CALLBACK_SENDER` = RC "
              f"(`{read['adapter']['_CALLBACK_SENDER']}`), adapter `_SERVICE_PROVIDER` = callback proxy "
              f"(`{read['adapter']['_SERVICE_PROVIDER']}`), RC/adapter hook, pool, epoch and config hash identical. "
              f"Runtime code SHA-256: RC `{read['rc']['runtimeSha256']}`, adapter `{read['adapter']['runtimeSha256']}`.", ""]
    lines += ["### Funding", "",
              f"- Official Reactive faucet [`{funding['faucet']}`]({lane_explorer}/address/{funding['faucet']}) `request(address)` with "
              f"**{fmt_units(funding['valueWei'], 3)} ETH**: {link(lane_explorer, 'tx', funding['transaction'])}",
              f"- Lasna deployer balance before `{fmt_units(funding['lasnaBalanceBeforeWei'], 3)}` lREACT; the runner's check passed at "
              f"`{fmt_units(funding['lasnaBalanceAfterWei'], 3)}` lREACT (documented rate 1 ETH to 100 lREACT). "
              "See `deployments/reactive/funding-observation.json`: a further 0.25 lREACT arrived one block later and is not explained by the docs.",
              f"- RC reserves deposited at the system contract: {fmt_units(summary['parameters']['rcReserveWei'], 3)} lREACT; adapter reserves at the callback proxy: "
              f"{fmt_units(summary['parameters']['adapterReserveWei'], 3)} ETH.", ""]
    lines += ["### Cron ticks versus callbacks", "",
              f"RC callback requests recorded: **{len(requests)}**. Adapter `EpochKeepApplied`/`EpochKeepIgnored` events: **{len(events)}**. "
              f"RC `remainingRequests` at the end: `{keeper['finalReadback']['rcStatus']['remainingRequests']}` of `{summary['parameters']['maxRequests']}`; "
              f"`subscribed` after owner `pause()`: `{keeper['finalReadback']['rcStatus']['subscribed']}`.", ""]
    if events:
        lines += ["| Kind | Request key | Destination tx | Block | Gas |", "|---|---|---|---:|---:|"]
        for event in events:
            kind = event.get("action") or event.get("outcome")
            lines.append(f"| {kind} | `{event['requestKey']}` | {link(lane_explorer, 'tx', event['transactionHash'])} | {event['blockNumber']} | {event['gasUsed']} |")
        lines.append("")
    if diagnosis:
        for tick in diagnosis["observedTicks"]:
            record = tick["logRecordAsDeliveredToReact"]
            lines += ["### Finding: the frozen RC filter rejects every real Cron100 tick", "",
                      f"Cron tx [`{tick['cronTransaction']}`]({lasna_explorer}/tx/{tick['cronTransaction']}) (block {tick['cronBlock']}) was delivered to the RC in Reactive tx "
                      f"[`{tick['reactiveTransaction']}`]({lasna_explorer}/tx/{tick['reactiveTransaction']}) (status success, {tick['reactiveGasUsed']} gas). The `LogRecord` passed to `react()` had "
                      f"`opCode = {record['opCode']}`, `topic1 = {record['topic1']}` (the block number, indexed), `dataLength = {record['dataLength']}`; the frozen `react()` requires "
                      f"`opCode == {diagnosis['expectedByFrozenRc']['opCode']}`, `topic1 == 0`, `data.length == 32`, so it returned without a callback on every tick. "
                      "Raw evidence: `deployments/reactive/diagnosis/`, `verification/reactive-mcp/lasna-testnet/`, and "
                      "[`verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md`](../verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md).", ""]
    lines += ["### Keeper transactions", "", "| Stage | Chain | Transaction | Block | Gas used | Finalized |", "|---|---|---|---:|---:|:---:|"]
    detail = {tx["hash"]: tx for tx in (verify or {}).get("transactions", [])}
    for tx in summary["transactions"]:
        row = detail.get(tx["hash"], {})
        chain = tx.get("chain", "lane")
        explorer = lasna_explorer if chain == "lasna" else lane_explorer
        label = {**STAGE_LABELS, "open-epoch": f"Open epoch {summary['epoch']['epoch']} (new epoch)"}.get(tx["stage"], tx["stage"])
        if tx["stage"].startswith("fallback-"):
            label = f"**MANUAL FALLBACK** {tx['stage'].removeprefix('fallback-')}"
        lines.append(f"| {label} | {'Lasna' if chain == 'lasna' else summary['lane']} | {link(explorer, 'tx', tx['hash'])} | {row.get('block', '')} | "
                     f"{row.get('gasUsed', '')} | {'yes' if row.get('finalized') else ''} |")
    if verify:
        finalized = sum(1 for tx in verify["transactions"] if tx.get("finalized"))
        lines += ["", f"Receipts verified: **{finalized}/{len(verify['transactions'])}** at or below the chain's `finalized` head (success status, unchanged block hash); Lasna has instant finality."]
    lines += ["", "### What this does and does not prove", "",
              "- Proven by retained receipts: the RC and adapter deploy and cross-bind as specified; the RC holds an active RC-owned Cron100 subscription "
              "(Reactive MCP `list_subscriptions` = `OK_SUBSCRIBED`, `get_rc_health` = `HEALTHY` with zero debt, both read while armed and before the final owner `pause()`); "
              "real cron ticks reach `react()` on Lasna and are charged.",
              "- NOT proven: that a Reactive callback closes or finalizes an epoch. No `requestCallbackV_1_0` was issued, so delivery through the callback proxy, "
              "the adapter's `onlyServiceProvider`/`onlyCallbackSender` path on a real proxy, replay protection under real delivery, and callback gas/debt "
              "behaviour remain untested on a live network. The adapter's rejection of a direct EOA call and of a wrong injected RC is shown only by `eth_call` "
              "simulation (`diagnosis/adapter-auth-eth-call.json`).",
              "- Not claimed: validator decentralization, delivery guarantees, mainnet readiness, or that the Lasna fee figures hold beyond the observed run.",
              "- The `tools.reactive` monitor returned `UNAVAILABLE` for subscriptions, health, trace-origin and trace-reactive because its MCP parsers did not accept the "
              "live verdicts; its `network` component was `OK`. `decode-callback`, `destination` and the aggregate `report` were not run because there was no callback.", ""]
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
    reactive_summary = REACTIVE_DIR / "summary.json"
    if reactive_summary.exists():
        verify_path = REACTIVE_DIR / "verify.json"
        diagnosis_path = REACTIVE_DIR / "diagnosis" / "cron100-record-vs-react-filter.json"
        parts.append(render_reactive(json.loads(reactive_summary.read_text()),
                                     json.loads(verify_path.read_text()) if verify_path.exists() else None,
                                     json.loads(diagnosis_path.read_text()) if diagnosis_path.exists() else None))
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
