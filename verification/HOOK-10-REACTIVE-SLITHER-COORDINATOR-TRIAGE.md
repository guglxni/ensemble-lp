# HOOK-10 Reactive Slither coordinator triage notes

These notes do not replace the pending independent quality/security verdict.

## High `arbitrary-send-eth` candidate

`EnsembleReactiveAdapter._pay` sends native value only to `_SERVICE_PROVIDER`, an immutable set at construction to the lane's callback proxy. There is no caller-supplied recipient, target, data, or value parameter. `coverDebt()` obtains the amount from that same provider; `pay(uint256)` is callable only by the provider. `EnsembleEpochReactive._pay` similarly sends only to the immutable Omni `SYSTEM` address. The Slither label describes the low-level call shape, not an arbitrary user-selected destination in the reviewed source.

## Reentrancy candidates

The flagged external calls are confined to:

- The immutable Omni system contract for subscription, callback request, debt, and payment.
- The immutable callback proxy for adapter payment.
- The immutable configured Hook for `requestClose()` and `finalizeManual()`.

Both external entry surfaces authenticate their caller before these operations: RC `react()` requires `SYSTEM`; adapter `keepEpoch()` requires the exact callback proxy and exact injected RC. Direct malicious-Hook reentry into the adapter does not satisfy `onlyServiceProvider`. Consumption and budget writes occur before external requests, but Solidity revert rolls them back if the request or postcondition fails; the existing out-of-gas and revert tests cover this behavior. Events after external calls do not create a value-moving fallback or arbitrary-call surface.

Pause/resume and debt-cover paths depend on the trusted Omni provider and revert atomically on failed payment/subscription. No independent vulnerability is asserted from these notes; the independent reviewer must still validate the trust assumptions, deployment-time canonical addresses, and all Slither findings.
