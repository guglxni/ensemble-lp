---
document: hook-10-reactive-testnet-finding-02
date: 2026-12-03
status: REAL REACTIVE CALLBACKS NOW DELIVERED; FINALIZE CALLBACK BLOCKED BY THE FROZEN CALLBACK GAS LIMIT; NO GAS CHANGE MADE
issue: https://github.com/guglxni/ensemble-lp/issues/6
supersedes_nothing: finding 01 remains the record of the first run
---

# HOOK-10 Reactive testnet finding 02

## Verdict

With the corrected `react()` filter (HOOK-10-REACTIVE-FILTER-DESIGN-02) a new RC (Lasna) and adapter (Ethereum Sepolia) obtained **real Reactive callbacks on testnet**: the network delivered five `NOT_DUE` no-op callbacks while epoch 3 was ACTIVE and then a **`REQUEST_CLOSE` callback that moved the Hook from ACTIVE to CLOSING**. The following `FINALIZE_MANUAL` callbacks all failed at the callback proxy because the frozen callback gas limit (600000) is far below what `finalizeManual()` costs on the live chain. The epoch was therefore finalized by a labelled manual fallback. **A Reactive callback did not finalize the epoch.**

The callback gas limit is one of the items the owner's authorization kept frozen, so it was not changed.

## Evidence (run 02, `deployments/reactive/run-02/`)

- RC `0x9b5E9c365F74FeA300e759F617f8e9d785BdD591` (Lasna), adapter `0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e` (Ethereum Sepolia), epoch 3.
- Applied close: destination tx `0xb2fe57d851d231144c2de8a537615e3d5bee378641d83beaa3b2b872b615ea8f` (block 12261426, gas used 282,665 of a 600,000 gas-limit transaction, sent by the Reactive validator `0xf9f61c1d...` to the proxy), request key `0x2f220d6e...af38`, RC request in Reactive tx `0x99c5436271225aec7e0abc986791a769e40c9c08d4bb0c7d26f311f0770b868b`, cron log in Lasna tx `0x94497df6bc92ca9e22e5fbfc6aaf5d22bd28238c0dc62a9c16d2329e1f39dde5` (block 9833400, log 2).
- Five failed `FINALIZE_MANUAL` deliveries: proxy `CallbackFailure` events, each a 600,000-gas-limit transaction that used 321,222 gas (`proxyCallbackFailures` in `summary.json`).
- Cause, by `eth_call` simulation of the adapter called as the proxy with the Hook in CLOSING past its grace period (`diagnosis-finalize-gas-simulation.json`): reverts at gas limits 375,000, 600,000, 1,000,000 and 1,500,000; succeeds at 1,750,000 and above. The live manual `finalizeManual()` in run 01 used 1,574,480 gas.
- The adapter rolled back on every failure: no request key was consumed and the Hook stayed in CLOSING until the manual finalize.

## Why the local gas measurement was wrong

`docs/agents/REACTIVE-IMPLEMENTATION-02.md` headroom figures (finalize 175,090 to 288,602 gas of headroom under 600,000, i.e. about 311k to 425k used) came from Forge tests. Live `finalizeManual()` (1,574,480 gas) is roughly 4x higher. An earlier draft of this finding blamed warm state from test setup; the later quality review showed that explanation was wrong: Ethereum Sepolia currently applies a state-creation repricing (a new storage slot costs about 125,026 gas on the live schedule) that Forge's local EVM does not model, and a local replay of the same finalize used only 435,176 gas. Local Forge numbers are therefore unreliable for this path (see `HOOK-10-REACTIVE-GAS-DESIGN-03.md`).

## Proposed repair (NOT applied; needs the owner's decision)

1. Raise `CALLBACK_GAS_LIMIT` in the RC and in the spec (section 3.3) to a measured live value with headroom: the simulation minimum is about 1.75M for the target call, the proxy keeps about 200k for itself (Reactive MCP estimate), so about 2.2M to 2.5M. The Reactive documentation gives a 100,000 minimum and does not state a maximum for callbacks; confirm the limit with `plan_rc`/`decode_callback` before deploying.
2. The payload and selector are unchanged. The adapter is unchanged, but its `_CALLBACK_SENDER` is the RC, so a new RC needs a new adapter and a new epoch.
3. Re-measure gas on the live chain, not in Forge, and record it. Optionally add a testnet-only gas gate to the runner that fails the preflight when the configured callback gas is below the live-simulated requirement.
4. Cost note: failed callbacks are still charged (each failed delivery consumed adapter reserve and an RC request); the RC request budget is spent by failures, so a repaired run should also keep `MAX_REQUESTS` generous or pause on first failure.

## Other observations

- The Reactive MCP `trace_reactive_tx`/`trace_origin_event` report `CALLBACK_NOT_POSTED` ("no CallbackPosted events exist on this network") for delivered callbacks, because Lasna does not post delivery results back. Delivery has to be read from the destination (adapter events and receipts), which is how this evidence was collected.
- The `tools.reactive` trace components remain `UNAVAILABLE` for live acceptance: they require a strict source-evidence envelope the MCP does not supply.
