---
document: hook-10-reactive-user-decision-2026-12-03-gas
date: 2026-12-03
status: AUTHORIZATION RECORDED
authority: repository owner (guglxni), instruction in the agent session that produced PR #8
---

# HOOK-10 Reactive user decision, 2026-12-03 (callback gas limit)

Recorded verbatim:

> User decision 2026-12-03: approve raising the Reactive callback gas limit (about 2.2M-2.5M) so finalizeManual() callbacks succeed, redeploy a new RC and adapter, run a new epoch and attempt a callback-driven finalize.

## Scope of the lifted constraint

The frozen-constant rule is lifted **only** for the Reactive callback gas limit (`CALLBACK_GAS_LIMIT` in `protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol`) and for the specification and test text that encodes `600000`.

Everything else stays frozen: the callback signature and selector `0xeecbeb07`, adapter authorization (`onlyServiceProvider`, `onlyCallbackSender`), replay protection by request-key consumption, the role limit to `requestClose()` / `finalizeManual()`, and the corrected `react()` filter (decision `HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md`).

The same instruction also asks for evidence-based reserve sizing for the higher limit, adding the Python test suites to the CI python-tools job, and independent re-review of the earlier review fixes; these are therefore in scope together with the gas constant. It also covers testnet transactions for a new RC, adapter and epoch (testnet only; no mainnet) and asks that independent reviewers re-review the earlier review fixes; PR #8 is not to be merged without a separate user decision.

Design and measurements: `verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md`. Originating evidence: `verification/HOOK-10-REACTIVE-TESTNET-FINDING-02.md`.
