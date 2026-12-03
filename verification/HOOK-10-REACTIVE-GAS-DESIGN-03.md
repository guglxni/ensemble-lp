---
document: hook-10-reactive-gas-design-03
date: 2026-12-03
status: APPROVED BY USER (HOOK-10-REACTIVE-USER-DECISION-2026-12-03-GAS.md); INDEPENDENT REVIEWS: HOOK-10-REACTIVE-GAS-SPEC-REVIEW-01.md and HOOK-10-REACTIVE-GAS-QUALITY-REVIEW-01.md (round 1 reviewed 2,500,000; the value was then corrected to 2,550,000 on a stronger measurement, see "Revision")
supersedes: the 600000 callback gas figure in docs/agents/REACTIVE-IMPLEMENTATION-02.md section 3.3 (only that figure)
---

# HOOK-10 Reactive callback gas design 03

## Decision

`CALLBACK_GAS_LIMIT = 2_550_000` (was `600_000`). Nothing else changes.

## Revision note

Round 1 of this record (commit 192b5fa) chose 2,500,000 from a back-of-envelope worst case (1,975,224). Before deploying, the whole proxy path was measured on the live node with the epoch-3 Hook state reconstructed (below): the smallest limit at which the proxy-level `deliverCallback` finalized is **2,004,687**, not 1,975,224. 2,500,000 gives only a 24.7% margin, below the 25% rule the owner asked for, so the value was raised to 2,550,000 (27.2%). The independent round-1 reviews are therefore of an earlier value; the follow-up review of this revision is named in the status line.

## Why 600000 failed (run 02, Ethereum Sepolia, epoch 3)

| Observation (retained in `deployments/reactive/run-02/`) | Value |
|---|---|
| `REQUEST_CLOSE` callback delivered and applied: whole transaction | 282,665 gas used, 600,000 limit |
| `FINALIZE_MANUAL` deliveries that reverted at the proxy (`CallbackFailure`), 5 of 5 | 321,222 gas used each, 600,000 limit |
| `keepEpoch` by `eth_call` on the live node, hook CLOSING past grace | reverts at 375,000 / 600,000 / 1,000,000 / 1,500,000, succeeds at 1,750,000 and above |
| Manual `finalizeManual()` transaction (run 01 and run 02, identical) | 1,574,480 gas used |
| Proxy parameters read from the proxy `0xAa14...23b4` | `_extraGas` 150,000, `_maxChargeGas` 50,000, `_gasPriceCoeffPer1000` 1100 |

The finalize call includes `EnsembleScoring.score` and the score, forecast and roster writes. Forge measured it at about 311k-425k (warm state from test setup, local gas schedule); the live node needs about 4x that. Local Forge figures are not used for this limit.

## Measuring the whole proxy path before deploying

The run-02 Hook is FINALIZED and public RPCs serve no historical state, so the CLOSING path cannot be measured directly. `verification/reactive-gas-fix/prefinalize_state_simulation.py` reconstructs epoch 3's pre-finalize Hook state with node-side state overrides (it reverts exactly the 24 storage slots `finalizeManual()` and `_scoreFinalizedEpoch()` wrote: `phase`, `finalizeReason`, the epoch and per-curator score records, the `scored` flags, `predictorScoreSetHash`, the weights and the roster hash; the old weights and prior roster hash are read from the records the finalize itself stored) and runs `eth_simulateV1` (nothing is sent) on the live node, so the live gas schedule applies. Output: `verification/reactive-gas-fix/prefinalize-state-simulation.json`.

Self-checks of the reconstruction: the adapter-level threshold it finds (fails at 1,700,000, applies at 1,750,000) agrees with the earlier real `eth_call` bisection (about 1,750,000); and the proxy-level simulation at the old 600,000 limit reproduces the real failure (`CallbackFailure`, 298,676 gas used versus 321,222 observed, 7% lower).

| Proxy-level `deliverCallback` simulation | Result | Gas used |
|---|---|---|
| limit 600,000 | `CallbackFailure` | 298,676 |
| limit 1,500,000 | `CallbackFailure` | 1,170,770 |
| limit 2,000,000 | `CallbackFailure` | 1,655,268 |
| limit 2,003,125 | `CallbackFailure` | |
| limit 2,004,687 | `EpochKeepApplied FINALIZE_MANUAL` | about 1,764,378 |
| limit 2,200,000 and 2,500,000 | `EpochKeepApplied FINALIZE_MANUAL` | 1,764,378 |

The adapter frame alone used 1,736,968 gas to apply the finalize.

**The earlier open puzzle is explained.** A failing delivery uses less than its limit minus the proxy's reserve: at limits 600,000 / 1,500,000 / 2,000,000 the whole transaction used 298,676 / 1,170,770 / 1,655,268, i.e. the limit less about 300k-345k. The proxy keeps `_extraGas + _maxChargeGas` (200,000) in reserve and does not burn it, and the unspent 1/64 returns; only the forwarded remainder is consumed by the failing frame. So 321,222 used out of 600,000 is consistent with the callee running out of gas, and the same call succeeds once the limit is high enough.

## Choosing the value

Measured requirement: the smallest limit at which the whole proxy path finalized = **2,004,687**.

Required margin: at least 25%. 2,004,687 x 1.25 = 2,505,859. Rounding up to the next 50,000 gives **2,550,000** (27.2% margin, inside the 25-30% band). 2,500,000 (24.7%) is just under the rule and was rejected; 3,000,000 would be an unforced 50% margin. 2,550,000 is "about 2.5M" in the owner's 2.2M-2.5M range; it exceeds 2.5M only because the 25% rule, applied to the measured requirement, demands it.

Bounds checked:

- Reactive minimum callback gas is 100,000; the Reactive documentation states no callback maximum (the 900,000 cap is for the `react()` transaction, whose measured gas is about 65k-90k and is unaffected). `plan_rc` accepts `gasLimit: 2500000` with no finding (`verification/reactive-mcp/lasna-testnet-03/`), which is not a limit check; whether validators accept and deliver a callback at this size is proven only by the live run.
- Ethereum Sepolia: block gas limit 200,000,000 (read from the node) and the EIP-7825 per-transaction cap 16,777,216; 2.55M fits both.
- The requirement was measured for the two-valid cohort the testnet runner uses; other cohorts were not measured live (expected to cost less). Scoring arithmetic varies slightly with forecast and elapsed-time values, which the 27% margin covers.

## Cost implications

- Callback fees are charged on the destination in native token as `p_base * C * (g_used + K)` (gas **used**, not the limit); a failed callback is charged in full. Observed in run 02: the adapter's proxy reserve moved from 0.005 to 0.004999996491 ETH over 11 callbacks (6 delivered, 5 failed), about 3.2e-10 ETH per callback at roughly 300k gas, i.e. about 1e-15 ETH per gas (the Reactive MCP quoted a lower price; observed prices were several times higher). A 1.8M-gas finalize therefore costs on the order of 2e-9 ETH at observed prices. The adapter reserve stays at **0.005 ETH**: it covers a price spike up to roughly 2 gwei for one finalize, and an under-funded adapter would waste a whole run.
- The RC pays only its `react()` cost on Lasna; the callback gas limit does not change it. Run 02 measured about **0.0138 lREACT per tick** (0.152 lREACT for the 11 Cron100 ticks between the reserve deposit and the pause). The RC reserve is cut from 1.0 to 0.5 lREACT (about 36 ticks); a run needs roughly 4-5 pre-end ticks plus close, finalize and margin, and the request budget is 20.
- A reverting callback still burns a request and is charged, so a gas-starved limit is both a correctness and a budget failure; the runner refuses to deploy an RC whose limit is below the measured requirement (`check_callback_gas`) and re-reads the proxy's `_extraGas`/`_maxChargeGas` at preflight (the proxy is upgradeable).
- Pre-existing, not changed by this decision: any RC can request a callback to the adapter address, and the proxy charges the adapter's reserve for the (cheap, early) authorization revert. The gas limit is chosen by the requesting RC, not by this keeper, so raising this keeper's limit does not worsen that vector.

## Tests

- Forge: `test_capturedRealLasnaCron100RecordRequestsCallback` pins the literal `2_550_000`; `test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin` encodes the margin rule against 2,004,687 (and asserts both 600,000 and the rejected 2,500,000 are below it) plus the Reactive/destination bounds and a 30% ceiling; the former local gas assertions are renamed to a local-EVM ceiling that is no longer mistaken for the callback limit. RED/GREEN: `verification/reactive-gas-fix/`.
- Python: runner constants, `required_callback_gas` (2,505,859), `check_callback_gas`, the Python/Solidity constant agreement test, the delivery calldata reproduced byte-for-byte from the real validator transaction, the gas-probe classifier and bisection (with final bracket verification), and the monitor decoding and comparing `2550000` while rejecting a mismatch.
- `forge build --sizes --skip test --skip script`: unchanged (RC 3,665 B, adapter 4,208 B).
- Intrinsic gas (about 25k) is counted once in the 2,004,687 figure (it was double counted in round 1's estimate).

## Limits of this evidence

- The reconstruction rests on the storage layout (`forge inspect EnsembleHook storage-layout`) and Solidity packing rules; it is validated by reproducing the real threshold and the real failure, not by a historical trace. The retained run-02 simulation file keeps only the earlier summary, not every bisection step.
- The finalize tick of the next run is probed live with the same method (`--gas-probe`, every step retained) before it fires.
- The exact `gasUsed` of the real validator transaction can differ a few percent from the simulation (7% lower at 600,000).

## Not changed

Selector `0xeecbeb07`, payload, request key, filter, adapter, role limits, owner/pause/resume/budget, the request cap of 20.
