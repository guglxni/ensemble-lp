---
document: hook-10-reactive-gas-design-03
date: 2026-12-03
status: APPROVED BY USER (HOOK-10-REACTIVE-USER-DECISION-2026-12-03-GAS.md); INDEPENDENT REVIEW: see the review files named below
supersedes: the 600000 callback gas figure in docs/agents/REACTIVE-IMPLEMENTATION-02.md section 3.3 (only that figure)
---

# HOOK-10 Reactive callback gas design 03

## Decision

`CALLBACK_GAS_LIMIT = 2_500_000` (was `600_000`). Nothing else changes.

## Why 600000 failed (run 02, Ethereum Sepolia, epoch 3)

| Observation (retained in `deployments/reactive/run-02/`) | Value |
|---|---|
| `REQUEST_CLOSE` callback delivered and applied: whole transaction | 282,665 gas used, 600,000 limit |
| `FINALIZE_MANUAL` deliveries that reverted at the proxy (`CallbackFailure`), 5 of 5 | 321,222 gas used each, 600,000 limit |
| Same call as the adapter makes it, by `eth_call` on the live node, hook CLOSING past grace: reverts at 375,000 / 600,000 / 1,000,000 / 1,500,000; succeeds at 1,750,000 / 2,000,000 / 3,000,000 | minimum bisected to within 5,000 of **1,750,000** (fails below about 1,748,000) |
| The manual `finalizeManual()` transaction (run 01 and run 02, identical) | 1,574,480 gas used |
| Reactive MCP `decode_callback`/`trace_reactive_tx` for the 600000 request | about 374,776 reaches the target: proxy overhead 200,000 (`_extraGas` + `_maxChargeGas`), intrinsic about 25,224 |

The finalize call includes `EnsembleScoring.score` and the score, forecast and roster writes. Forge measured it at about 311k-425k (warm state from test setup, local gas schedule); the live node needs about 4x that. Local Forge figures are therefore not used for this limit.

## Choosing the value

Measured worst case on the callback path = target frame 1,750,000 + proxy overhead 200,000 + intrinsic 25,224 = **1,975,224**.

Required margin: at least 25%. 1,975,224 x 1.25 = 2,469,030. The smallest round value at or above that is **2,500,000** (26.6% margin; inside the 2.2M-2.5M range the owner suggested). A 2.2M limit would leave only 11% margin and was rejected; 3.0M would be an unforced 52% margin.

Bounds checked:

- Reactive minimum callback gas is 100,000; the Reactive documentation states no callback maximum (the 900,000 cap is for the `react()` transaction, whose measured gas is about 65k-90k and is unaffected). Confirmed with `plan_rc` at `gasLimit: 2500000`: `OK_PLAN`, no findings (`verification/reactive-mcp/lasna-testnet-03/`).
- Ethereum Sepolia: block gas limit 200,000,000 (read from the node) and the EIP-7825 per-transaction cap 16,777,216; 2.5M fits both.
- Worst case is measured for the two-valid cohort used by the testnet runner; other cohorts were not measured live and are expected to cost less, not more (fewer score writes).

## Cost implications

- Callback fees are charged on the destination in native token as `p_base * C * (g_used + K)` (gas **used**, not the limit), and a failed callback is charged in full. At the live gas price (Reactive MCP: about 1.2e-7 gwei) a 2M-gas finalize costs about 1e-9 ETH; run 02's 11 callbacks cost about 3.5e-9 ETH in total. The adapter reserve is therefore cut from 0.005 ETH to 0.002 ETH, which still covers roughly 10^6 such callbacks at that price and leaves headroom for a price spike.
- The RC pays only its `react()` cost on Lasna (about 0.0117 lREACT per tick measured in run 02: 0.152 lREACT over roughly 11-13 ticks); the callback gas limit does not change it. The RC reserve is cut from 1.0 to 0.5 lREACT (about 40 ticks), against a request budget of 20.
- A reverting callback still burns a request and is charged, so a gas-starved limit is both a correctness and a budget failure; the runner now refuses to deploy an RC whose limit is below the measured requirement (`check_callback_gas`).

## Tests

- Forge: the exact-tick test pins the literal `2_500_000`; `test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin` encodes the margin rule and the Reactive/destination bounds; the former local gas assertions are renamed to a local-EVM ceiling that is no longer mistaken for the callback limit. RED/GREEN: `verification/reactive-gas-fix/`.
- Python: runner constants, `required_callback_gas`, `check_callback_gas`; the monitor decodes and compares `2500000` and still rejects a mismatch.
- `forge build --sizes --skip test --skip script`: unchanged (RC 3,665 B, adapter 4,208 B).

## Validation on the live path

After deployment, with the Hook in CLOSING past grace, the proxy-level path is checked by `eth_call` at the configured limit before the finalize tick; results are recorded in `deployments/reactive/run-03/`. If the finalize callback still fails the failure is diagnosed and reported, and any manual finalize is labelled a fallback.

## Not changed

Selector `0xeecbeb07`, payload, request key, filter, adapter, role limits, owner/pause/resume/budget, the request cap of 20.
