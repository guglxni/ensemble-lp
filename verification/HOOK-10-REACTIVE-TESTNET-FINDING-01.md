---
document: hook-10-reactive-testnet-finding-01
date: 2026-12-03
status: DEFECT FOUND IN FROZEN RC; NO CALLBACK WAS DELIVERED; NO SPEC OR CONTRACT WAS EDITED
issue: https://github.com/guglxni/ensemble-lp/issues/6
---

# HOOK-10 Reactive testnet finding 01

## Verdict

The frozen `EnsembleEpochReactive.react()` can never request a callback on the real Reactive Lasna network. Its cron-log filter was written against a documented event shape that the live Cron100 emitter does not produce. The keeper therefore deployed, armed and subscribed correctly on testnet, was charged for every cron tick, and did nothing.

Per the task rules the frozen contracts and the binding spec (`docs/agents/REACTIVE-IMPLEMENTATION-02.md`) were **not** edited. This is the evidence and a proposed repair that needs a new design decision and review.

## What the frozen code requires

`protocol/src/reactive/EnsembleEpochReactive.sol` `react()` (spec section 3.9) returns without a callback unless **all** of these hold:

| Field | Required |
|---|---|
| `opCode` | `1` |
| `topic1`, `topic2`, `topic3` | `0` |
| `data.length` | `32` |
| `abi.decode(data, (uint256))` | equals `blockNumber` |

This follows the retained Reactive documentation capture (`verification/reactive-mcp/keeper/2026-12-02T091850Z-doc-cron.md`): "Every `Cron` event carries one parameter, `number`, ... It isn't indexed, so it arrives in `log_.data` as a single `uint256`."

## What Lasna actually emits

Observed on chain at block 9804500 (cron tx `0xf2cf8f1ade436e3d4d5a9e29d6ef81553106d95adc22d7c51636f5fae4c8d713`, Cron100 log index 2):

- The log has **two topics**: `topic0 = 0xb49937fb...3c70` (Cron100) and `topic1 = 0x959ad4`, which is the block number. `data` is `0x` (empty).
- The system contract delivered it to the RC in Reactive tx `0x7e8b1471878c3df0b417a9f8849656d71b41d2a08da67b5d3b27385c140cb05c` (block 9804501, success, 65,803 gas). Decoding that calldata gives the `LogRecord` handed to `react()`: `opCode = 2`, `topic1 = 0x959ad4`, `dataLength = 0` (`deployments/reactive/diagnosis/cron100-record-vs-react-filter.json`).
- Reactive MCP agrees independently. `trace_origin_event` returns `REACTED_NO_CALLBACK` with `topicCount: 2` for two different ticks (blocks 9804400 and 9804500), and the MCP topic0 registry labels the event `Cron100(uint256 indexed number)` in the `validate_subscription` output (`verification/reactive-mcp/lasna-testnet/`).
- Every one of the six ticks after `setCallback` (blocks 9804200 to 9804700) behaved the same: `remainingRequests` stayed `20/20`, the RC emitted no `EpochCallbackRequested`, the adapter emitted no event, and the RC's system reserves fell by about 0.0117 lREACT per tick (`deployments/reactive/diagnosis/no-callback-snapshot.json`).

So all three of `opCode == 1`, `topic1 == 0` and `data.length == 32` are false for every real tick.

## Why the local tests did not catch it

The mock system (`protocol/test/reactive/mocks/MockOmniSystem.sol`) and the RC tests construct the log as the spec describes (one topic, 32-byte data), so they validate the code against the documented shape rather than the network's. The retained documentation capture and the retained `plan_rc` output both repeat the non-indexed claim. Only a live tick exposes the difference.

## What did work on testnet

- RC deployed on Lasna, adapter deployed on Ethereum Sepolia, immutables cross-bound and read back; `callback == adapter`, `subscribed == true`, `_CALLBACK_SENDER == RC`, `_SERVICE_PROVIDER == official callback proxy`.
- RC-owned Cron100 subscription active; MCP `list_subscriptions` `OK_SUBSCRIBED`, `get_rc_health` `HEALTHY` with zero debt.
- Adapter authentication on the deployed bytecode, shown by `eth_call` simulation only (nothing was sent): a direct EOA call reverts `NotAuthorized(deployer, proxy)`; the proxy as sender with a wrong injected RC reverts `CallbackNotAuthorized(wrong, RC)` (`deployments/reactive/diagnosis/adapter-auth-eth-call.json`).
- The same adapter against the real Hook, rehearsed on an Anvil fork of Ethereum Sepolia with the proxy impersonated: `NOT_DUE`, `REQUEST_CLOSE`, `DUPLICATE`, `NOT_DUE`, `FINALIZE_MANUAL`, `ALREADY_SATISFIED` (`deployments/reactive/fork-rehearsal-results.json`). This is a simulation and says nothing about Reactive delivery.

## Proposed repair (NOT applied)

Accept the real Cron100 shape in `react()`: `opCode == 2`, `topic1 == blockNumber` (indexed), `topic2 == topic3 == 0`, `data.length == 0`. Then:

1. Amend the binding spec section 3.9 and the design document, and re-run design review.
2. Update `MockOmniSystem`/RC tests to emit the real shape, and add a regression test that feeds the exact decoded `LogRecord` captured here.
3. Re-run `check_rc_source`.
4. Deploy a **new** RC and a **new** adapter: the adapter's `_CALLBACK_SENDER` is immutable and `setCallback` is one-time, so the deployed pair cannot be repaired in place. A new epoch must be opened because the config hash is bound into both contracts.

The `requestKey` derivation already uses `blockNumber`, `blockHash`, `txHash` and `logIndex` from the record and does not depend on the data payload, so it needs no change.

## Related observations (not defects in the frozen contracts)

- The `tools.reactive` monitor's MCP parsers did not accept the live MCP verdicts (`REACTED_NO_CALLBACK`, `HEALTHY`, `OK_SUBSCRIBED`); it returned `UNAVAILABLE` for subscriptions, health, trace-origin and trace-reactive (retained under `deployments/reactive/monitor/`). Its README already lists live response compatibility as an unverified gate.
- `validate_subscription` returned `NO_RECENT_EVENTS` although cron ticks were occurring on the same chain; treat that tool's event sampling as unreliable on this RPC.
- The Reactive faucet credited 5.0 lREACT for 0.05 ETH (the documented rate) and a further 0.25 lREACT one block later; the extra credit is unexplained (`deployments/reactive/funding-observation.json`).
