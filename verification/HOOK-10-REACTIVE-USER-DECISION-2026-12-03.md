---
document: hook-10-reactive-user-decision-2026-12-03
date: 2026-12-03
status: AUTHORIZATION RECORDED
authority: repository owner (guglxni), instruction in the agent session that produced PR #8
---

# HOOK-10 Reactive user decision, 2026-12-03

Recorded verbatim:

> User decision 2026-12-03: approve a design change correcting the EnsembleEpochReactive react() filter to match real Lasna Cron100 events, redeploy RC and adapter, and run a new epoch for a real callback.

## Scope of the lifted constraint

The earlier rule "do not edit the frozen Reactive contracts or the binding spec" is lifted **only** for this defect: the `react()` event-shape filter in `protocol/src/reactive/EnsembleEpochReactive.sol` and the specification text and tests that encode it.

Everything else stays frozen and unchanged: adapter authorization (`onlyServiceProvider`, `onlyCallbackSender`), replay protection by `requestKey` consumption, the callback signature `keepEpoch(address,address,uint64,bytes32,bytes32)` / selector `0xeecbeb07`, the `600000` gas limit, the request-key derivation, owner/pause/resume behavior, and the adapter's limitation to `requestClose()` and `finalizeManual()`.

The same instruction also asked to update the `tools/reactive` monitor parsers if cheap so subscriptions/health/trace no longer return UNAVAILABLE on live MCP verdicts, and the real two-topic Cron100 event shape is part of the same defect, so the monitor's cron event policy and live-shape normalizers are in scope (monitor acceptance rules were not weakened; see the quality review response).

The authorization also covers testnet transactions for the corrected RC and adapter and a new epoch (testnet only; no mainnet; no merge of PR #8 without a separate user decision).

The design is in `verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md`; the originating finding is `verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md`.
