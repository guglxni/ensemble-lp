---
document: ensemble-lp-evaluation
version: 0.1.0
state: future falsification / evidence plan; no market evaluation performed
---

# Evaluation, baselines and falsification

## 1. Ask distinct questions

A useful experiment keeps separate outputs:

| Question | ObservableResponse | Why this is not another question |
|---|---|---|
| Did A's forecast affect shared target? | Exact input before/after, current valid weighted Q, preserved B | A chart change is not yet a position change |
| Did it cause actual v4 allocation? | Atomic actual direct-core torque, exact PoolId/PoolKey, owned position key (router, bounds,salt), prior/new state /token delta and chain receipt | Transaction name alone or mock setter insufficient |
| Did curators predict path/time? | Time-weighted tick occupancy y, precommitted grid/q identity, reference q0, score-before-update and bounded next influence per curator | Good calibration can occur with poor LP return; terminal point cannot be substituted for time |
| Did user value change? | Actual defined base Quote / own LP/tokens/fees/liabilities inventory, cash-flow normalized denominator, actual gas/slippage/realized transfer and mark evidence | Can't infer from projected q, inheritedv3pool fees, wrong owner/NFT or inert price mark |
| Was process live automation? | Actually recorded current Reactive origin + callback envelope + receiver status +state readback | Request queued/callback accepted is not identical to APPLIED. Manually opened time elapsed isn't automated evidence |
| Does effect exceed costs / aviable baseline? | Same capital/time/evidence/reference/costs with likewise measured passive/equal-weight/no-rebalance cases | Retrospective curve fit or same exchange outcome exhaustiveness can't claim without counterstate execution |

## 2. Four stages with different truth claims

### A — Pure fixture arithmetic

Already tiny reference helper checks five-bin q input/normalization and bounded exponential-weight ordering. It is synthetic; projections for A/B are constructed around one change, not a historic predictor result. Math artifacts are [../MATH.md](../MATH.md), [../research/integrator/math-fixture.json](../research/integrator/math-fixture.json), [ALLOCATION.md](ALLOCATION.md), and [FIXTURES.md](FIXTURES.md).

Passed = the intended Decimal/invariant computation behavior under exact named inputs. Does **not** verify Solidity, languages, memory precisions under all epochs, actual pools, fees, algorithm heights or calibrator license.

### B — Actual protocol unit/integration checks

Deploy selected local v4 and test fixtures into Anvil (or specifically tested engine) with source pins. Confirm actual Pool Key /hook flags/selector, unavailable hooks, unauthorized caller, realpositionkey_feeclaiminventory; collect/liquidity settlement plus failure paths. Observe real interval data as available at block-timestamp resolution.

“Used real v4 implementation” can be legitimately asserted only at the specific versions/selected representation which actually ran—not using the library's name in documentation. At this stage future scenario changes like other LP mix, capital constraint thresholds and no-trade behavior include exact actual source-level view cache, not contradictory baselines.

### C — Historical accounting replay, not automatically a causal AMM backtest

If replaying existing swaps into actual selected liquidity, don't claim `historicaltable.profit` results as full portfolio outcome until executing actual inventory/reference change. If only replaying timestamps to score forecasts of previous fixedgrid, label **forecast-scoring replay** correctly. For different placement which would alter orderflow/parities, pure replaying original actual swaps without evolving pool state is not necessarily a causal counterfactual.

Persist source RPC, chainId, block range/inclusive-exclusive boundaries, pool/name identity+addresses/tickspacing/fee/static vs dynamic flags, original hook and ordering (positions + fee collection + unlocked-transaction exact data), positions/balances exact owner IDs, price and external reference feed snapshot availability, liquidation/reentryexclusion not source-consensus claim. An unauthorized historical fixture doesn't become currency proof. If Graph available query stored `/query` not v4 official schema assets path null don'tinvent.

Explicitly stop when actual pool history or source feed timestamp absent or if no safe provenance. Compute bounded y only for original //replayed true observed tick stream within defined clock. Distinguish onchain observation / available caché / derived. Must not force a null into the false 0 to improve overall metric.

**TARE analogy** valuable: named same block pool hook replacement + revert may make quote counterfactual invalid. `NOT_MEASURABLE` is a correct result for some Tare cases; direct Ensembler LP requires whole-asset NAV / fees / gas / inventory not only quote difference[171].

### D — actual testnet then separately, any long-running strategy evaluation

Testnet shows EVM and network-adapter behavior and controller gas signature if real transactions executed. It does not establish realistic market fees/flow/price distribution competitive returns nor mainnet availability. Longer study needs predeclared horizon, rare-tail approach, multiple roles/markets, actual cost model, retention of missing RPC/sequencer data, identity/capacity tracking and ethical use assets. No automatic mainnet self-funded use implied by this research.

## 3. Falsification comparator suite

Freeze grid, raw capital reference, start/end and cutoffs, flows, and configuration **before outcome** per comparison cohort. Specific forecast pool of curator weights should not be replaced after seeing future price move to keep a winner leading. Store exact hashes data in schema future controlled demo version not optional unpinned branches.

| Case | Purpose | Compared same |
|---|---|---|
| PureHODL | Market /inventory exposure benchmarkTWR w exact deposits and withdrawals | Actual current mark basis/reference and flows; **not CL fees /inrangeownership** |
| Passivebroadv4 CL | Does active calibration-selection add anything? | Fees/costs/inventory clear, one same selected pool; actual L placement /currentdatainvariants and comparable capital |
| Static equal-weight five-bin projection | Do score/calibration changes matter beyond fixed distribution? | Same decisions, except calibrating influence; inspect qbar and actual inventory +costs—donotsilentnormalize q differently |
| Equal-weight valid current forecasts | Does bounded historical weights benefit placement/evaluable score? | Same selected valid q; alternative weights pre-clamped/known and source score windows fixed |
| Weighted forecasts excluding rebalance | Separate predominant shaping influence from turnover cost/execution | Same q/effect possible no actual position motion if optional rebalance blocked; targetshouldnotcalledexecuted |
| Permuted curator identity/trackedhistory null | Whether apparent higher Skill relies meaningful historical provenance | Generalization/choice effects at identical actual waldo source; avoidcointossbalance permutation parlay error |
| No-valid forecasts/stale mark/missing callback/failed routing | Correct robustness and evidence | Freeze current q and dependent income; exit does not require these inputs in the proposal, but remains unimplemented and may fail closed on unsupported claim/source/funds/gas. No availability guarantee. |
| Costly/nonedient swap conversion | Whether rebalance /tokenconversion is needed | Include quote/route/cost/slippage/gas/oracle_readbyrealcontract not just tx.Fee simulation |

For modeled noncausal outcomes explicit """Synthetic expected accounting" name; underminer’s actual smart contract stack hold limits tick ranges/fundbalance/scripts actual Service statically eval only no claims yield.

## 4. Metrics and units

They should all be columns with different units—not one "performance" aggregate percent:

- `rawOccupancySeconds[k]`: seconds, raw exact sum within defined epoch / clock granularity.
- `y[k]`: normalized time occupancy; sum 1, dimensions.
- `logScoreNats`: ∑ y ln(q/q0), dimensionless natural-log units, relative to explicitly named ref. Should include q before revealed; `rho` fee separately recognized.
- `weight`: dimensionless persistent full-roster influence with exact valid cohort at reveal shut, per [MATH.md §4.5](../MATH.md#45-missingness-inactivity-and-identity); not current wallet return weight.
- `a[k]`: target reference-capital fraction from qbar (candidate D0); actual protocol L and actual token legs distinct.
- `quoteAtomic`: common quote atomic valuation with reference scale and base/quote decimals; checked mulDiv/down per [ALLOCATION.md §3](ALLOCATION.md#3-candidate-range-to-inventory-computation-at-a-fixed-reference), never raw cross-decimal sums.
- `C0/C1`: actual available token base units after selected old-position reduce/collect, measured free cash and actually attributable/collected claims, less named liabilities/reserves/settlement obligations; residual cash stays separately recorded. Exit separately pays `floor(B*NetCashClaim_j/T)` from that token leg and actual position reduction outputs.
At accepted inception require actual `S0>0`, positive two-token funding, valid contemporaneous common marks and identical actual/passive opening baskets; set `syntheticBenchmarkShareSupply0=S0`. Total `passiveBenchmarkNAV=passiveBasketValue` is quoteAtomic and `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share; the opening actual/benchmark NAV/share match. Later exact token-atomic flows use valid pre-flow benchmark NAV/share and update actual and synthetic supply separately once; TWR does not create a second supply transition. Missing/stale/nonpositive/incompatible marks or invalid inception/flow leave comparator/HWM/performance/fee unavailable, never zero, and cannot mutate HWM. Benchmark-only outperformance never qualifies; `rho=0` active, no fee formula/ABI/mint/HWM advancement rule selected.

**Actual `BalanceDelta` direction** is canonical in [MATH.md §7](../MATH.md#7-adverse-selection-markouts): signed `d0/d1` are pool-perspective; positive means pool pays/sends the token and negative means it receives it. At common later marks, `markout=value(received)-value(paid)` after token-decimal conversion. It is diagnostic only, not NAV or fees. Hook delta remains zero in the non-custom-accounting base; external fee/router changes need separate observations, not a blind double count.


- `strategyNetFlowEffects`: each actual treasury cost/outflow/inflow, gas paid current token USD price separate; operator gas externally paid not deducted treasury until actual contract provider expenses declared and pository reimbursed. Opportunity cost estimates marked theoretical not realized actual numbers.
- `passiveBasketUnits`, `passiveBenchmarkShares`, `passiveBenchmarkNAV`, `passiveBenchmarkNAVPerShare`: separately typed synthetic benchmark objects under [MATH.md §6.2](../MATH.md#62-flow-aware-benchmark-shares-and-per-share-valuation); benchmark shares are not actual vault shares and stale flow marks are unavailable, never zero. Compare actual NAV/share only to benchmark NAV/share.
- `markout`: pool-perspective signed-delta diagnostic under [MATH.md §7](../MATH.md#7-adverse-selection-markouts), separate from NAV/fees, never double-counted.

- `gasUnits` vs `gasCost`: only actual tx receipts Gas Used and effective gas price actual native cost; raw optional `simulateTransaction`'s `gasFee` separate estimate as provider documents[58].
- `uncertainty` when valid sample small across emitted q actual null etc; no CI error bars unless actual method/sample bootstrap defined. Average yearly returns aren't stable risk Sharpe if short mock2epochs model.

A **positive score difference** has a score relation alone. **NAV/HODL ratio** requires same timestamps/cash-flow/treatments and positive denominator safeguards. **`double curve analysis`:** optional confidence or shape versus returns is actualhisto_snaphistory whenever inference: if youdishape same as A without controlling B ¥q mayarestillmathematicallyproof actual q changes not profit.

## 5. Required synthetic counterexamples — guard labels

Two deliberately chosen tests solve**separation**:

1. **Wrong forecast, positive toy economics:** q `[0.9,0.1]`, uniform q0, y=`[0,1]`, relative log score negative. Prescribed toy fees=`5`, actual inventory loss=`2`, costs=`1`, net=`+2`. This proves within synthetic accounting independent product output, not a historical performance result.
2. **Better forecast, negative toy economics:** same q/q0, y=`[1,0]`givespositiveS. fees=`2`, inventory loss=`12`, costs=`1`, net=`-11`.

Expected values can be computed using the executed reference helper or stdlib; don't hard-code approximate numeric sign without calculating it. LP revenue and losses here are explicit arbitrary fixture values. The output must show the two distinct signs ,and source placeholder future primary nonclaim no profit is being reified as ownership fee.

Also test **M=0 validation not artifact benefit**, `noTrade` such that no relocation happens and q changes but inventory effect unchanged, inability trade from private info after reveal copy signal/timecorrection; **all holdings same** both benchmark and portfolio dur ds correct if protocol missing fees /actual cost explicit invariants not one per asset mental.

## 6. Stop and report, not optimize to a favorable story

Report premature failure /not enough data unchanged hypotheses:

- No variation between actual q change and actual position update means currently only a display demo; do not claim Ensemb eld LP loop.
- Calibration weighted performance not beating declared passive/equal-weight or no-rebalance under fixed window is an honest negative preliminary result. It doesn't invalidate open reporting mechanism, but mustn't be retitled yield innovation.
- If insufficient callbacks / those raw events missing no apply score / not measurable / keep unscheduled pending not synthetic table fill. Aggregate-index precise current xs vs global pool Dob bank.
- Inconsistent trade inventory balance, wrong fee owner/salt or unbounded no regulator solver vault rights blocks financial claims entirely.
- If an optional sponsor technology doesn't support required current chain/proxy/signature or license, use selective fallback or cut from actual demo instead of pretending a generic webweb service one host reliability.
- If q assignment has risk of self-trading market influence or colluding curator /non-openceptor game, record incentive uncertainty; no strategy-proof guarantee from Hedge log-score beside board default.
- If report version changed after eyes turned on outcomes, invalidate experiment or declare new version using new future period. Do not edit described commit history and ignore controllers flow.
- Same pi ticale publisher TVL/PnL/Score/gas combinations should not confuse root symbol unicode variable warped metadata fields with untrusted Bytes; validate crosswise shared Fixtures exact.

## 7. Evidence output

For each period comparator:

```text
workflowVersion, actual source hash, host/tool versions (with date)
chainId / poolId / complete PoolKey / hook flags / protocol type / owner&salt / positions
fixture or obtained market history source + bounds / actual block window / raw logs input hashes
commmitevent sequence / valid reveal sequence / reference grids and raw arrays
enabling source epoch cutoff / execution/returns services transactions / external quote
targetQ, actual target adapter input, realized position mass/tokencarry, score at timestamp
actual NAV and benchmark cash flows, gas/slippage/protocol/fees, formula unit
hot-path tracing count + actualgate response, automaton vs manual / optional api side effect preserved
state with unique comparator ID and each missing/unavailable/error reason
```

A side-by-side history report refuses unknown **actual** /expectedpooldeltas to manufacture match. Observation source push provides `INPUT_RECORD_MATCH`, `INPUT_RECORD_MUTATION`, `TRANSACTION_MATCH`, `NEEDS_POOL_REPLAY`, `ERROR`, `NOT_MEASURABLE`. Don't merge tosportindex/api response HTTP OK into a uniform `PASS`.

Use [../TESTING.md](../TESTING.md), [SECURITY.md](../SECURITY.md), [DEMO.md](DEMO.md), [DECISIONS.md](DECISIONS.md) for cross checks. No scientific utility or sponsor award follows from matching the recommendation formalism in a markdown file.

## Sources

[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[171] https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4
