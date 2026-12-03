---
document: hook-10-reactive-gas-design-03
date: 2026-12-03
status: APPROVED BY USER (HOOK-10-REACTIVE-USER-DECISION-2026-12-03-GAS.md); INDEPENDENT REVIEWS: HOOK-10-REACTIVE-GAS-SPEC-REVIEW-01.md and HOOK-10-REACTIVE-GAS-QUALITY-REVIEW-01.md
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

- Reactive minimum callback gas is 100,000; the Reactive documentation states no callback maximum (the 900,000 cap is for the `react()` transaction, whose measured gas is about 65k-90k and is unaffected). `plan_rc` accepts `gasLimit: 2500000` with no finding (`verification/reactive-mcp/lasna-testnet-03/`), but that is not a limit check; whether the validators accept and deliver a 2.5M callback is only proven by run 03.
- Ethereum Sepolia: block gas limit 200,000,000 (read from the node) and the EIP-7825 per-transaction cap 16,777,216; 2.5M fits both.
- Worst case is measured for the two-valid cohort used by the testnet runner; other cohorts were not measured live and are expected to cost less, not more (fewer score writes).

## Cost implications

- Callback fees are charged on the destination in native token as `p_base * C * (g_used + K)` (gas **used**, not the limit), and a failed callback is charged in full. Observed in run 02: the adapter's proxy reserve moved from 0.005 to 0.004999996491 ETH over 11 callbacks (6 delivered, 5 failed), about 3.2e-10 ETH per callback at roughly 300k gas, i.e. about 1e-15 ETH per gas (the Reactive MCP quoted a lower gas price, about 1.2e-7 gwei; observed prices were several times higher than the quote). A 2M-gas finalize therefore costs on the order of 2e-9 ETH at observed prices. The adapter reserve stays at the run-01/02 value of **0.005 ETH**: it is not reduced, because it only covers a price spike up to roughly 2 gwei for one finalize (about 2.65M gas including the proxy extra gas), and an under-funded adapter would waste a whole run.
- The RC pays only its `react()` cost on Lasna; the callback gas limit does not change it. Run 02 measured about **0.0138 lREACT per tick** (0.152 lREACT for the 11 Cron100 ticks between the reserve deposit and the pause). The RC reserve is cut from 1.0 to 0.5 lREACT (about 36 ticks); a run needs roughly 4-5 pre-end ticks plus close, finalize and margin, and the request budget is 20.
- A reverting callback still burns a request and is charged, so a gas-starved limit is both a correctness and a budget failure; the runner now refuses to deploy an RC whose limit is below the measured requirement (`check_callback_gas`).

## Tests

- Forge: `test_capturedRealLasnaCron100RecordRequestsCallback` pins the literal `2_500_000`; `test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin` encodes the margin rule and the Reactive/destination bounds; the former local gas assertions are renamed to a local-EVM ceiling that is no longer mistaken for the callback limit. RED/GREEN: `verification/reactive-gas-fix/`.
- Python: runner constants, `required_callback_gas`, `check_callback_gas`; the monitor decodes and compares `2500000` and still rejects a mismatch.
- `forge build --sizes --skip test --skip script`: unchanged (RC 3,665 B, adapter 4,208 B).
- Intrinsic gas (about 25k) appears in both the measured frame figure (an `eth_call` limit includes its own 21k intrinsic) and the proxy figure, so the 1,975,224 worst case double counts about 1% of itself; the margin is conservative by that much. The only proxy overhead that applies on Sepolia is the proxy's `_extraGas` 150,000 + `_maxChargeGas` 50,000 (read from the proxy); other overhead figures in the evidence folders belong to other chains or the estimate tool.

## Open question recorded honestly: why 321,222 and not 375k

The five failed finalize deliveries consumed 321,222 gas of a 600,000 limit. If the Hook had simply run out of gas, the call frame would have burned everything forwarded to it (about 375k per the proxy overhead figure), and the transaction would show more than 321k used (gas refunds from the proxy's own storage clearing can lower the billed figure, which is one possible explanation but is not established). The evidence that gas is the cause is that the same `keepEpoch` call, same state, reverts at every limit up to 1,500,000 and succeeds from 1,750,000 (sharp threshold, no state change in between). The mechanism that accounts for the exact 321,222 is not proven. Because of that, run 03 does not rely on this reasoning alone: it probes the finalize path read-only before the finalize tick (adapter-level `eth_call` bisection with every step and revert text retained, and a proxy-level `eth_simulateV1` of the validator's `deliverCallback` that shows whether the adapter emitted `EpochKeepApplied` or the proxy emitted `CallbackFailure`, with the gas the whole path used).

## Limits of the retained run-02 simulation

`deployments/reactive/run-02/diagnosis-finalize-gas-simulation.json` keeps the probe results and the bisected bound (1,750,000 within 5,000) but not every bisection step or the revert text; the run-02 Hook is finalized and the public RPC does not serve historical state, so it cannot be repeated. Run 03's probe file keeps every step.

## Validation on the live path

After deployment, with the Hook in CLOSING past grace, the proxy-level path is checked by `eth_call` at the configured limit before the finalize tick; results are recorded in `deployments/reactive/run-03/`. If the finalize callback still fails the failure is diagnosed and reported, and any manual finalize is labelled a fallback.

## Not changed

Selector `0xeecbeb07`, payload, request key, filter, adapter, role limits, owner/pause/resume/budget, the request cap of 20.
