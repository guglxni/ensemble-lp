---
document: ensemble-lp-mathematics
version: 0.1.0
state: proposed mathematics plus a tested documentation-level Decimal reference
---

# EnsembleLP mathematics and research transfer

## 1. Start with the actual question

Suppose two experts believe price will move in different ways over a fixed future interval. EnsembleLP does not want just a point price or an unverifiable “bullish” label. It needs an input that can:

1. represent uncertainty across more than one price region;
2. later be compared with the time price actually spent in those regions;
3. update the relative influence of experts without equating an accurate prediction with LP income; and
4. be translated into **real, bounded Uniswap v4 positions**, where two-token inventory and rounding determine whether the intended allocation is executable.

Probability theory is well suited to (1)–(3). It does not by itself solve payoffs, market impact, collusion, time scale, selecting a bin grid, or competing future fee income. The project uses proper-scoring and online-weight ideas as a coherent primitive—not a proof of profitable market timing.[120][112]

The arXiv papers considered below are manuscripts/research works unless a publication is established independently; source availability is not proof of empirical validity in the proposed setting.

## 2. Consequences that the mathematics deliberately does **not** claim

- Forecast calibration ≠ time in owned ranges ≠ liquidity-provider return.
- HODL-relative accounting ≠ risk-adjusted alpha.
- A time-weighted return pattern ≠ GIPS certification.
- A high-water-mark pattern ≠ legal approval or a current performance-fee standard.
- A callback receipt ≠ a successful Uniswap state change.
- An oracle price ≠ actual tradable liquidity, volume, MEV protection or a counterfactual return.
- Arithmetic ensemble aggregation ≠ jointly optimal portfolio allocation.
- Standard Uniswap audits do not audit or secure EnsembleLP's intended contracts.[222][223]

The five separable objects are **input q, observation y, allocation policy, economic ledger, and conditional compensation policy**. Missing one cannot make up for overclaiming another.

## 3. Bins represent time occupancy, not terminal price

Use the exact ordered five-bin grid in [docs/ALLOCATION.md §2](docs/ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission). `s=tickSpacing>0`, `h=m*s`, `ref=floorToSpacing(openingReferenceTick,s)` where negative ticks floor toward negative infinity. Allocation positions use the same exact inward-aligned endpoints, half-open `[lower,upper)` semantics and `ALLOCATION_INFEASIBLE` rule; the observation bin identity and position bounds must share the pre-COMMIT grid hash.

For each actual interval `[t_{j-1},t_j)`, elapsed seconds accrue to the previous tick's bin. Same-timestamp swaps have zero duration and only change the tick used afterward.

`ACTIVE afterSwap` accrues only on `[observationStartedAt,observationEndsAt)` with valid positive denominator. Setup/`beforeOpen`, COMMIT, REVEAL and pre-application intervals never contribute. `fixedCloseCap` is positive, absolute, immutable and bound to config/grid/epoch identity before COMMIT; require `commitDeadline<revealDeadline<fixedCloseCap` and `observationDuration>0`. At allocation admission require strict `now<activationDeadline` and `now<fixedCloseCap`, checked addition and `observationEndsAt=min(now+observationDuration,fixedCloseCap)>now`; otherwise reject before successful application, leaving no `ALLOCATION_APPLIED`, `observationStartedAt` or scored epoch. Planned negative: now=100, duration=10, cap=100 yields exclusive end=100, so reject. No `tau/T` for `T<=0`; accepted `T=observationEndsAt-observationStartedAt>0`, positive-bin duration sum unchanged.

For an accepted applied epoch, `T=t_e-t_s>0`; for positive elapsed bins, `tau_k>=0`, `sum(tau_k)=T`, `y_k=tau_k/T`, `sum(y_k)=1`. Never evaluate tau/T with zero denominator. If setup, application or endpoint evidence is unavailable, emit no-applied-forecast/no-scored-epoch or unavailable; never numeric zero. Close paths flush exactly to exclusive `t_e`, once. No-swap with valid start/end remains valid and assigns all positive T to startingTick. These are proposed semantics only; no product execution is claimed.

## 4. Forecast input and influence

### 4.1 Vector domain

For `K=5` in D0:

\[
q_{c,k}\in[q_{\min},1],\quad q_{\min}=10^{-6},\quad \sum_k q_{c,k}=1.
\]

Positive tail probability is required to keep logarithmic scoring finite. In the protocol, probabilities are integer WAD fields—they are not floating-point strings, signed price marks or unit liquidity. Verify all fields before computing commitment/score:

```text
qWad[k] >= Q_MIN_WAD
sum_k(qWad[k]) == 1e18
qWad.length == 5
poolId, epoch, curator, gridHash and rosterHash are the admitted snapshot
```

Do not silently truncate malformed inputs, fill missing probabilities, replace q with a heuristic or normalize an already committed vector after observing its outcome.

### 4.2 Logarithmic occupancy score

For a realized categorical outcome `z`, the classical logarithmic score is `ln q_z`. For the explicitly **time-sampled occupancy interpretation** chosen here, define:

\[
S_c=\sum_{k=0}^{K-1}y_k\ln\frac{q_{c,k}}{q_{0,k}},
\qquad q_{0,k}>0,\quad \sum_k q_{0,k}=1.
\]

This is a WAD-or-higher-precision numeric representation of **natural-log nats**, relative to the declared reference distribution `q0`. The canonical fixture and normative example use the uniform reference `q0,k = 1/K = 0.2`. The local calibration endpoint intentionally generalizes the same score to any valid positive five-bin `reference` vector supplied in the request, including nonuniform vectors, and preserves that reference in its response. Positive means better than the particular supplied reference in the score comparison, not continuously high LP income. This generalized synthetic scoring contract is not market evidence.

The source proposal underlying proper logarithmic scoring uses a categorical distribution; the time-occupancy aggregation is an explicit design interpretation, not an assertion about a different, categorical experiment.[120][115]

For a compatible score-linear utility, a decision maker's expected score is `Σ_k p_k ln(q_k/q0_k)`; maximizing it recovers `q = p` by the nonnegativity of Kullback–Leibler divergence from p to q in the interior. That classical calculation says *nothing* by itself about strategy-proofness when a curator can trade, influence y, rebalance the pool, receive nonlinear fee incentives, create new identities or use AUM influence adaptively.

Strictly proper expected score does not imply that the proposed nonlinear **capital-allocation game** is truthful. That claim is rejected without a separate mechanism analysis.

### 4.3 A common synthetic example

These are deliberately placed inputs, not measured markets:

```text
A initial: [0.10, 0.20, 0.40, 0.20, 0.10]
A changed: [0.10, 0.15, 0.50, 0.15, 0.10]
B        : [0.10, 0.10, 0.20, 0.25, 0.35]
```

At fixture only, equal prior weights enter a simple weighted linear pool:

\[
\bar q_k=\sum_c \hat w_c\,q_{c,k},\qquad \hat w_c=\frac{w_c}{\sum_{\text{currently valid }j}w_j}.
\]

Here `barq_k = Σ_c validWeight_c * q_c,k`; there is one nonnegative influence weight per curator, not one per bin. No integer residual is handed to a discretionary keeper.

With equal weights, this makes:

```text
before intentional A change:
[0.10, 0.15, 0.30, 0.225, 0.225]

after the intentional replacement of A's five-bin forecast:
[0.10, 0.125, 0.35, 0.20, 0.225]
```

This is an allocation-distribution change, not a tested fee-income effect. In a product it must additionally become an actual atomic position batch; only a UI token change is not adequate proof.

For the mathematical-only observation vector:

```text
y = [0.05, 0.15, 0.40, 0.25, 0.15]
```

The independently executed Decimal reference yields approximately:

| Fixture curator | Relative log score (nats) | Prior weight | Post-update bounded weight |
|---|---:|---:|---:|
| A (initial forecast) | 0.1386294361119890618834464243 | 0.50 | 0.506808287356193235 |
| B | 0.00109881990687677999876062336 | 0.50 | 0.493191712643806765 |

These exact strings are serialized fixed-point-illustrative values from the controlled reference, not historical observations or gas/financial measurements. Source inputs stay distinct from derived results; no live curator has earned a rated score.

### 4.4 Bounded Hedge-style update

Use WAD scale for the user-defined prototype values `eta = 0.2`, `tau = 0.01`, `D = 2`. For **scored, valid current reveals**, let `S_c` be the score and `ell_c = clip(-S_c,-D,D)`. For the full valid roster (`S = roster`) the prototype update is:

\[
B_{c,e+1}=(1-\tau)P_{c,e}\exp(-\eta\ell_{c,e})+\tau P_{c,e},\qquad
P_{c,e+1}=B_{c,e+1}/\sum_jB_{j,e+1}.
\]

For a partial cohort use the persistent-roster `W_S` policy in §4.5: update only valid members and retain missing members' exact stored weights. Do not use `tau/C`, add exploration mass to missing identities, or normalize missing-member weights indirectly. `P_i` stays positive subject to explicitly tested fixed-point rounding; under the selected cumulative-boundary policy in §4.6, if any positive roster member rounds to zero WAD, fail the epoch rather than erase roster weight silently or donate a unit from another member.

**The exponent sign matters.** Since `loss = -score`, the Hedge-style form decreases for loss, so a higher score gives a larger raw update factor. A wrong intermediate that used `exp(+eta * loss)` is preserved as an explicitly invalid regression artifact, not concealed. `tools/tests/test_math_fixture.py` captures the intended higher-score/greater-updated-weight ordering for equal initial weights.

The properties asserted are limited to bounded scalar loss, positive rates/caps, same-epoch identity and explicit normalization. There is no automatic “no-regret” or strategy-proof claim under endogenous AUM changes, clip/exploration/fixed-point behavior or withheld/unscored forecasts. The online-learning references supply a general framework, not a product market proof; any later adjacent fixed-comparator regret theorem would need to state its hypotheses and carry its own proof.[112][113]

### 4.5 Missingness, inactivity and identity

**Persistent-roster missingness policy (canonical).** Let `P_i > 0` be the stored full-roster weights with `Σ_i P_i = 1`, snapshotted with the exact ordered roster/config at COMMIT and locked at reveal shut. A missing/invalid/unavailable reveal `j` has `score_j = null` and `P'_j = P_j` exactly; do not renormalize persistent stored values across the full roster after other members update. Let `S` be the valid-reveal set and `W_S = Σ_{i∈S} P_i`. For allocation only, use `qbar = Σ_{i∈S}(P_i/W_S)q_i`, which is normalized over S. If `S` is empty or `W_S = 0`, there is no eligible applied forecast: no q/y/score epoch is fabricated and previous/passive positions may remain without representing a scored applied-position experiment.

For each valid current reveal, compute `score_i` from the eligible observed `y`, `ell_i = clip(-score_i,-D,D)`, then update only `i∈S`:

```text
B_i = ((1 - tau) * P_i * exp(-eta * ell_i) + tau * P_i), for i in S
newP_i = B_i * W_S / sum(B_j for j in S), for i in S
newP_j = P_j, for j outside S
```

This preserves full-roster sum one and makes the valid subset's updated weights sum to exactly `W_S` before fixed-point residual apportionment; re-normalizing the entire roster is prohibited. Use checked fixed-point operations, positive bounded exp and deterministic roster-order residual policy; document positive/rounding bounds. Initial roster weights are positive uniform. Roster/config changes apply only to the next generation, not during commit/reveal. With zero valid reveals, no score/weight update or applied-q epoch; with one valid reveal, that member's allocation weight is 1 for current aggregation while persistent total prior influence `W_S` remains its stored share and missing members' `P_j` remain unchanged; with two valid reveals the stated equation applies to both. Consecutive missing rounds preserve exact stored weights; re-entry begins from the curator's unchanged stored weight before scoring that valid epoch. The full-roster cohort snapshot/domain validation, including rosterHash, chain, pool, epoch, identity, grid, q and salt, is mandatory. No extrapolation or last-value substitution is permitted.

**Synthetic exact cohort vectors (not market evidence):** with `P_A=P_B=0.5`, (0 valid) => no q and `(P_A,P_B)=(0.5,0.5)`; (A only) => `qbar=q_A`, aggregate-only weight `(1,0)`, stored next `(0.5,0.5)`; (A and B) => equal-weight original qbar `[0.10,0.15,0.30,0.225,0.225]` and the historical full-cohort update below. In a later consecutive A-only valid round, `qbar=q_A`, B remains exactly `0.5`; if B re-enters, use stored `0.5` at shut. These semantics leave the existing equal-prior Alice/Bob example unchanged. The existing full-cohort historical formula is equivalent for `W_S=1` with full-roster equal starting weights, so its exact Alice/Bob synthetic values remain valid. A future named Python shared-fixture extension must include 0/1/2 valid, consecutive missing and re-entry vectors; this specification does not imply that helper or any onchain policy has been implemented.



### 4.6 Discrete rounding

Onchain normalizations must be integer-domain algorithms, not an assumption that an approximation precision makes an exact sum of one WAD.

**Probability distribution: largest-remainder apportionment.**

\[
a_k=\left\lfloor\frac{x_kW}{Z}\right\rfloor,\quad W=10^{18},\quad Z=\sum_j x_j.
\]

Allocate the remaining integer units `W - Σ a_k` to largest fractional remainders, tie-break by the **fixed input/roster index**, and reject a division-by-zero or malformed case. Inputs are validated before rounding; output mass is exactly W by construction.

**Exponent-derived influence: ordered cumulative-boundary WAD allocation.**

For positive unnormalized `u_c` in fixed roster order, compute in one documented scalar approximation policy:

\[
B_0=0,\quad
B_i=\left\lfloor W\frac{\sum_{c\leq i}u_c}{\sum_j u_j}\right\rfloor\quad(i<C),\quad B_C=W,
\]

set `w_c=(B_{c+1}-B_c)/W`. These differences telescope to one WAD. If any positive roster member rounds to zero WAD, the epoch fails closed with `rounded roster weight vanished; epoch requires failure`; never donate one unit from the largest or any other member. A positive member at exactly one WAD unit remains valid. The local calibration API reports this failure as HTTP 400 with code `CALIBRATION_ROUNDING_FAILURE` and root field path `["request"]`. Test tiny weights, monotone prefix conditions, C caps and equal cases; any future Solidity approximation/library must be compared against the selected Decimal reference per named test vector. Any dust-bias/custody implication in this tradeoff is recorded rather than called optimal.

The retained repositoriy/library math can help an implementation evaluate `ln`/`exp`, but a routine name or source path is not universal correctness. `FixedPointMathLib`/`Solady` APIs require exact package pin inspection, compiler alignment, negative and boundary testing, and independent function outcome comparison.

**A later optional power transform** could be `a_k ∝ q_k^γ`, but it is not required in D0. It makes allocation more concentrated without proving the probability q was better calibrated. Similarly Brier/quadratic score and alternative time-varying forecast-combination rules are valid *study comparators*, not hidden configuration switches after result inspection. Pre-register comparisons and retain failures.[113][114]

## 5. From distribution to an actual position

### 5.1 Why this is a separate model

One-token proportions, active liquidity mix and probability/time bins are not the same variables. Given a target allocation distribution, a deterministic choice of ranges is one step; the actual tokens and liquidity of those ranges are different quantities. A viable executor must take into account both current price and balances. It cannot assume every q is feasible under current inventory.

Define `P_raw = 1.0001^tick` and for any position `P_a = 1.0001^a`, `P_b = 1.0001^b`, with pool-specific TickMath constraints. Conventional asymptotic/fixed-point concentrated-liquidity amounts are:

\[
\Delta x = L(1/\sqrt{P_a}-1/\sqrt{P_b}),\quad \Delta y = L(\sqrt{P_b}-\sqrt{P_a}),\quad P<P_a,
\]

\[
\Delta x = L(1/\sqrt{P}-1/\sqrt{P_b}),\quad \Delta y = L(\sqrt{P}-\sqrt{P_a}),\quad P_a\leq P<P_b,
\]

\[
\Delta x = L(1/\sqrt{P_a}-1/\sqrt{P_b}),\quad \Delta y = 0,\quad P\geq P_b.
\]

These conventional formulas need exact protocol-library behavior, tick selection and rounding. They do not prove equal weight on monetary value or loss probability. Use modern exact `SqrtPriceMath`/`LiquidityAmounts` helpers at verified compatible pins rather than shadow-copying these equations into unchecked Solidity. Pricing and returns from older AMM formulas do not automatically hold on every pool fee/state with custom dynamic policy.[16][231]

Infeasibility means no application and no scored epoch; only the exact prior whole position set fixed in immutable config before COMMIT may remain unchanged.

### 5.2 Rebalancing cost and causal scope

A possible cost-aware trade gate would compare **expected, provenance-bound** benefit against:

\[
C(\mathrm{move})=C_{\mathrm{v4\ settle}}+C_{\mathrm{gas}}+C_{\mathrm{swap}}+C_{\mathrm{slippage}}+C_{\mathrm{automation}}+C_{\mathrm{adverse\ selection}}.
\]

These are not all summable if already internalized in marked NAV, and the expected benefit must state horizon, probability model, competing liquidity, volume and execution assumptions. There is no safe default "expected gain" in the synthetic example. No unvetted route bids may execute a treasury swap just because q changed.

Compare:

1. unchanged/fixed disclosed ranges;
2. full-range LP where technically available;
3. an equal-weight forecast ensemble;
4. an ordinary volatility/cost-aware baseline;
5. the adaptive occupancy allocator under one immutable method/version.

Equal capital, time, evidence budgets, oracle scope, gas and fee semantics are required. Replay of identical swaps against a changed depth is an accounting replay—not necessarily the causal counterfactual world that would have generated the same trades. The comparison studies of existing AMM/LP work provide methods and motivation, not transferability guarantees to this mechanism.[11][12][13]

## 6. Inventory, valuation and return accounting

### 6.1 What is an asset?

Let actual inventory contain controlled token balances, owned LP-position principal, attributable accrued/claimed fees, explicitly reconciled claims/claims unsettled, and any narrowly authorized cash entering from a controlled settlement.

Value this with **one declared quote basis and mark time**:

\[
V^{\mathrm{actual}}_e=\sum_j N_{j,e}^{actual}p_{j,e}^{\mathrm{quote}}.
\]

Do not add reference HODL units, high-water marks or markout estimates as ERC20 balances. Do not leave out performance/counterfactual amounts as though a surplus/copy were spendable. Record protocol liabilities and actual fees at the same accounting boundary.

The v4 core PoolManager contract and position records supply storage/protocol roles; correctly derived `PoolId`, currency and position identity are observable only under successful inspection and exact matching contract code. The current Uniswap audits referenced are partial source/security inputs and not a safety certificate for EnsembleLP.[222][231]

### Cash-flow timing context (TWR-inspired)

Let `N_e` be total accounting shares and `a_e = V_e/N_e` be actual pre-fee per-share value at a current valid common mark. Equal per-share accounting requires a valid positive `a` before comparing gains/fees.

For **deposits** or **withdrawals**, do not compare raw values around money flow as if that change were economically earned. A general Time-Weighted Return pattern divides intervals at external money flows before calculating their sub-period returns. Mine the exact selected institutional reference and inspect its prescribed handling; this is a pattern inspired by accounting practice, not a certification claim.[316]

### 6.2 Flow-aware benchmark shares and per-share valuation

The synthetic passive basket is an ordered two-element vector `passiveBasketUnits`, explicitly ordered as `(token0, token1)` and specified in each token's atomic units, not quote-valued substitute balances. Its token0 leg `passiveBasketUnits_token0` and token1 leg `passiveBasketUnits_token1` equal the actual opening two-token funding amounts. `passiveBasketValue` is the sum of their independent `quoteAtomic` conversions at valid same-time common marks. Total passive NAV equals that value; per-share divides it once by its synthetic share count `S0`. If actual and passive opening basket match and `syntheticBenchmarkShareSupply0=S0`, the actual and comparator opening NAV/share match. For external flows, update actual and synthetic shares separately from exact token amounts using the common pre-flow value; TWR returns split the period but are not another share transition. Let `token0BasketQuote = quoteAtomic(passiveBasketUnits_token0, decimals0, quoteDecimals, markToken0InQuote)` and `token1BasketQuote = quoteAtomic(passiveBasketUnits_token1, decimals1, quoteDecimals, markToken1InQuote)`, then `passiveBasketValue = token0BasketQuote + token1BasketQuote`, with each token converted and rounded as defined in [docs/ALLOCATION.md §3](docs/ALLOCATION.md#3-quoteatomic-actual-inventory-and-exact-probe). It is the sum of two common-quote atomic-unit values; it is not per-share value. Both total and per-share outputs use quote atomic units:

```text
passiveBenchmarkNAV = passiveBasketValue
  units: total common-quote atomic units
passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)
  units: common-quote atomic units per synthetic benchmark share
passiveBenchmarkShares: synthetic benchmark-share count (not actual vault supply)
```

Do not divide total NAV by shares twice, and do not multiply a per-share value by actual share supply for cash-flow matching. At accepted inception/funding version, bind actual opening supply `S0>0` and set `syntheticBenchmarkShareSupply0=S0`; the passive basket has the same positive two-token opening amounts as the actual opening basket, valued with contemporaneously valid positive marks in the common quote. Thus the initial synthetic share count is specified, not arbitrary. Compute both opening NAV/share values with exactly one division by S0.

For every later external deposit, use contemporaneous valid **pre-flow** total actual NAV/supply and total passive benchmark NAV/supply, exact actual token atomic flow amounts and the flow's same valid marks. Later actual issuance is `actualMint=floor(flowQuoteAtomic*actualSupplyPre/actualNavPre)`; synthetic issuance is independently `syntheticMint=floor(flowQuoteAtomic*benchmarkSupplyPre/benchmarkNavPre)`. Compute each with checked full-precision `mulDiv` and exactly one final floor. The floored `actualNavPerShare` and `passiveBenchmarkNAVPerShare` values may remain display/evidence and positive-availability diagnostics, but **must not be used as issuance denominators**. Actual vault share supply changes once by `actualMint`; synthetic benchmark shares change separately once by `syntheticMint`. Exact deposit token atoms update actual cash and the passive basket. The TWR report splits returns at that flow but never reissues or reburns shares a second time; no fee or HWM transition occurs. If a future withdrawal's token-mix amount cannot be represented by the basket-share burn under an exact pre-flow quote/floor policy, the comparator flow becomes unavailable rather than silently approximated.

The deposit rounding remainders are exact scaled quote-share numerator residues, **not quoteAtomic amounts**: `actualRemainder=(flowQuoteAtomic*actualSupplyPre) mod actualNavPre` and `syntheticRemainder=(flowQuoteAtomic*benchmarkSupplyPre) mod benchmarkNavPre`, using overflow-safe full-precision multiplication. Their units are respectively quoteAtomic times an actual share and quoteAtomic times a synthetic benchmark share. Thus `flowQuoteAtomic*actualSupplyPre=actualMint*actualNavPre+actualRemainder` with `0<=actualRemainder<actualNavPre`, and analogously for the synthetic side. Record and accumulate these per-flow residues without reinterpretation as directly spendable quote or token balances.

At inception, `passiveBenchmarkNAV=passiveBasketValue` is total quoteAtomic; `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share. The equal opening baskets and marks imply the same actual NAV/share after this single division. Invalid inception makes benchmark/HWM unavailable, never zero.

Missing, stale, nonpositive or incompatible marks make benchmark/HWM unavailable, never zero, and block any dependent profit/fee calculation. `rho=0` remains the active base. A future nonzero candidate requires the exact comparable benchmark/marks/flow version/HWM and both conditions: actual NAV/share exceeds the common-inception, flow-matched comparator **and** all separately defined gate/HWM conditions. Benchmark-only outperformance never earns a fee. Keep raw actual holdings, liabilities, benchmark baskets/NAV, synthetic benchmark shares and real vault shares distinct. These are proposed math controls and planned fixtures, not measurements or executed behavior.

### 6.3 Passive LP reference measures

For comparisons involving liquidity, be explicit about normalization. A scale-invariant per-liquidity fee/reference construction can be appropriate for a fixed supplied same-liquidity measurement; it does not determine an optimal capital allocation. A contrasting normalization like `1/√P_b - 1/√P_a` over concentrated ranges suggests how range breadth affects the reference capital convention. It cannot be converted to "fees per user deposit" without valuing the two actual assets.[11]

Consequently, do not plot a normalized passive-LP result, active per-share NAV and raw HODL cash value next to each other as if they were interchangeable quantities. Freeze unit capital, initial scale, external flow and gas perimeter first.

### 6.4 Benchmark-comparable HWM availability and fee boundary

`passiveBenchmarkNAV=passiveBasketValue` is total common quoteAtomic. `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share and is diagnostic/availability evidence, not a later-issuance denominator. Accepted inception requires `S0>0`, positive actual two-token funding, contemporaneously valid common marks and identical actual/passive opening token-atomic baskets; set `syntheticBenchmarkShareSupply0=S0`. Under those matched inputs, actual opening `actualNAV/S0` and benchmark opening `passiveBenchmarkNAV/S0` are equal. Exact later token-atomic deposits use valid pre-flow total NAV and supply: actual issuance is `floor(flowQuoteAtomic*actualSupplyPre/actualNavPre)` and synthetic issuance is independently `floor(flowQuoteAtomic*benchmarkSupplyPre/benchmarkNavPre)`, each with checked full-precision `mulDiv` and one final floor. Their exact full-precision numerator remainders and quoteAtomic-times-share units are defined in §6.2. Actual-vault and synthetic benchmark supply changes remain distinct and occur once per flow; exact deposit atoms update actual cash and the passive basket; TWR subperioding is not an additional supply transition. Missing/stale/nonpositive/incompatible marks or invalid inception/flow means comparator/HWM/performance/fee unavailable, never zero, and forbids HWM mutation. Benchmark-only outperformance never qualifies. The active policy is `rho=0`; no fee formula, ABI, mint, crystallization or HWM advancement is selected. Planned arithmetic controls—not measurement or protocol behavior—include total `100,000,000 quoteAtomic` with both supplies 100 giving per-share `1,000,000`; benchmark supply 200 is rejected because it gives `500,000` against actual `1,000,000`. A two-token basket whose quoteAtomic legs sum `7,000,000` with both supplies 7 gives `1,000,000` per share on both sides.

This canonical text selects no fee mint equation, crystallization transition or HWM advancement rule. Any future nonzero-rho design requires separate selection, implementation, source review, tests and security audit. The ESMA and institutional-performance references are conceptual only; they do not establish this proposal as regulated, registered, GIPS/ESMA-compliant, lawful in a target jurisdiction or fit for custody.[315][316]



The base does not define an HWM or fee computation beyond fail-closed availability: there is no approved fee formula, mint or ABI. `rho=0` is active. A future fee policy is out of scope; it must be separately approved before any implementation, and cannot mutate HWM from invalid marks, inception or flow.



### 6.5 Proposed bounded two-token all-phase exit accounting

For each position i and token j, this specification requires a **reduction-only position output** `PositionReductionOut_{i,j}`: the actual token-j atomic amount attributable to reducing `LiqBurn_i`, excluding fee claims. The future pinned integration must establish that decomposition against the exact selected direct-core v4 source/API and reconcile it to measured deltas; no SDK estimate or invented ABI may substitute. Position fees are a separate pre-exit entitlement `PositionFeePay_{i,j}=floor(B*AttributableFeeBefore_{i,j}/T)` where `AttributableFeeBefore` is actually attributable, collectible at the source pin, and token-j atomic. The combined position leg is `PositionExitPay_j=Σ_i(PositionReductionOut_{i,j}+PositionFeePay_{i,j})`.

A collected fee amount above its current-exit `PositionFeePay` entitlement remains router free-cash backing for non-redeemed holders, but is excluded from this exit's cash-leg snapshot; previously collected fees at the pre-exit snapshot are free cash once. Any uncollectable/misattributed amount or inability to separate reduction principal from fees is explicit unsupported/atomic revert. The exact operation name/source/API for collection must be selected and proven against that same pinned core path, without splicing unrelated examples.

Separately snapshot pre-exit free cash and supported non-position claims that are already attributable and actually collectable/settleable by the trusted router. For each token `j`, enumerate only named liabilities/reserves/settlement obligations and require they are covered; set `NetCashClaim_j=preExitFreeCash_j+actuallyCollectedNonPositionClaim_j-namedObligations_j`, else revert/unsupported. The entitlement is `CashClaimPay_j=floor(B*NetCashClaim_j/T)` with the same pre-exit denominator T and atomic token units. It is a distinct payout from current-position reduction outputs. Current-position fee claims, prior fees already collected into free cash, and non-position claims must not appear twice: reconcile before/after measured free cash, each position reduction/claim delta, non-position claim collection, liabilities, transfer amounts and authoritative ledger. Pay both actual position outputs and cash/claim entitlement in the same bounded transaction; round-down residues remain backing non-redeemed shares. No common-quote mark, oracle, forecast, score, callback or profit criterion gates this technical path.

Synthetic planned math vectors (not actual transactions): (1) `T=100 shares`, `preExitFreeCash0=1,000 token0 atoms`, no positions/claims/liabilities, `B=50`: pay 500 token0 atoms. (2) Same token, free cash 1,000 atoms and a position whose exact B=50 reduction produces 500 token atoms: pay 500 cash + 500 position atoms = 1,000 total atoms. (3) Two-token controls: T=100, token0 free cash 1,000 plus an actually collected non-position claim of 100 less 100 named token0 obligations gives net 1,000 and B=25 pays 250 token0 atoms; token1 free cash 600 less 100 named obligations gives net 500 and B=25 pays 125 token1 atoms. Exact residue, claim-unsupported/uncollectable, attribution mismatch, insufficient funds and last-holder-unsettled cases must fail closed. These exact vectors are planned tests, not executed results.

For `B=T`, reduce and collect all positions, settle all token obligations, collect/pay all enumeratable supported claims/free cash, set shares to zero only if no router-owned core position or attributable free-cash/claim entitlement remains omitted or unsettled. Any remaining asset/claim/liability or inability to natively identify/settle it means atomic revert/explicit unsupported; it is not “burned to zero.”

## 7. Adverse-selection markouts

Define signed `BalanceDelta = (d0,d1)` from the pool's perspective. For each token `i`, `d_i > 0` means the pool sends/pays token i; `d_i < 0` means the pool receives token i. Thus `received_i = max(-d_i,0)` and `paid_i = max(d_i,0)`. At a common later mark `mark_i,h` in the declared quote per whole token (with actual token decimal scaling), diagnostic markout is

\[
m(h)=\sum_{i\in\{0,1\}}(received_i\,mark_{i,h}-paid_i\,mark_{i,h}).
\]

Equivalently, with each amount converted to quote atomic units using token decimals at that common mark, `markout = value(received) - value(paid)`. Positive is pool/LP-favourable under this convention; it is a diagnostic only, never NAV or fee accounting. Capture swap transaction/log identity, delta origin, token ordering/decimals, execution timestamp, and later mark timestamp/source/reference origin. The base design uses no custom accounting: hook return delta is zero; any router or external fee/settlement adjustment is separately observed. Do not add an external fee twice and do not subtract markout as an extra NAV loss when inventory marks already contain the movement.

Independent synthetic arithmetic tests (not merely sign-reversal metamorphic checks): with `d=(+2 token0,-1 token1)`, the pool pays 2 token0 and receives 1 token1. If common later marks are token0=3 and token1=8 quote per whole token with declared atomic scales, markout is `8 - 6 = +2` quote: favorable. For the reverse direction `d=(-1 token0,+2 token1)`, if later marks are token0=10 and token1=4, the pool receives 1 token0 and pays 2 token1; markout is `10 - 8 = +2` quote: also favorable. Directional adverse examples with known price movements and heterogeneous 6/18 decimals must independently derive expected quote atomic amounts, not copy one expected value with its sign flipped. A same-token common mark at two horizons is insufficient evidence of the intended direction.



A queue item is `pending` until horizon, allowed reference and actual execution ID are all available. Evaluate both shorter and longer horizons without exposure trimming after seeing results. Incorporate failure of a late reply, duplicate callback and missing first-lived evidence into the ordinary machine state. A separate `OBSERVED_SOFTWARE_COMPLETE` label is not `OBSERVED_MARK_OUTCOME`.

## 8. What, ex hypothesi, transfers from research?

| Paper/tradFi idea | Mechanism that informs this design | EVM adaptation/experiment boundary |
|---|---|---|
| LP performance normalization | Range/liquidity proofs, sensitivity to a per-unit vs per-capital denominator | Match capital and units first; never map their normalizations to HODL without restating values[11] |
| Concentrated-liquidity adverse selection and LP valuation | Expected fee/inventory/adverse-selection economic perimeter | Parameter contracts and regime assumptions may not fit Unichain or observed flow. Use falsification, not LP-alpha marketing[12][13] |
| LVR studies and arithmetic/geometric approximations | Adverse-selection/inventory/the expected cost of range turnover | A useful markout and funding attribution study, not evidence any forecast compensates the LP[22][14] |
| Hedging/tick-lattice width study | In a restricted drift-less setting a narrower width w lets a hedging frequency scale with `w²`; the tradeoff is not universal | Gas/step cuts, finite tick slippage and target-object differences must be measured; do not build a forecast/liquidity gate on unverified Gaussian assumptions[15] |
| Inventory-aware (Avellaneda–Stoikov-like) quoting | The center should be able to respond to inventory/trade arrival assumptions, not only price distribution | It would require new observed arrival/impact/inventory models; no off-the-shelf reciprocal expected-return formula is used in D0[121] |
| Robust/no-free-distribution portfolio ideas | Sensitivity to center and scenarios greater than one point forecast | Robustness/bounds requires a defensible scenario set and parameter selection. Default unchanged/open passive allocation is an operational fallback, not a proven robust optimal policy[121] |
| Mean–variance / CVaR / robust optimization | Evaluate tail and concentration under a frozen scenario generator | The needed joint returns/forecasts are not taken as known ground truth; the synthetic optimizer cannot prove safe deployed outcomes[118][122] |
| Time-weighted sub-period returns and HWM | Avoid phantom manager returns from investor money flow and repeated fee charge | Separate static comparator, per-share actual NAV and actual fee-as-share conversion; the design needs numerical proof at all endpoints[316][315] |
| Adaptive forecast combinations | Infinite-stream comparison when regimes change | Transparent WAD weighting first; adaptive Hedge and proper score are study primitives, not empirical theorem that they increase LP yield[113][114] |

A portfolio/risk optimization model requires actual units, correlation/regime estimates, currency haircut/volatility, cash-flow conventions and liquidity/cost constraints. No “mean-variance optimization” or “VaR-safe” label is included in the initial pitch.

## 9. Falsification plan

### Research question

Does a **precommitted full occupancy distribution** provide a useful, interpretable and cost-matched improvement to a realistic managed LP allocation over simple alternatives? Under what price/movement/arrival conditions is the benefit absent?

### Minimum pre-registered experiment

- Declare immutable pool/method version, data availability timestamp and separating train/tune/test periods.
- Include fixed range/full range/naive average/volatility-aware mechanisms. Equal gas, fees and automation assumptions must be real not omitted costs.
- Use genuine v4 tick/time/event logs and explicit reconstruction of missing past state. No random, not-market occupancy becomes observed real performance.
- Evaluate a forecast permutation/null where curator identity or predictive history is shuffled but every information/authority constraint is preserved. Any apparent “winner” should be rejected by a causal invalidation.
- Display forecast calibration, per-share flow-aware returns, assets and markouts separately even if signature/prediction improves and economic performance worsens.
- Record, do not discard, “calibration did not improve economic performance.” If the core doesn't merit the extra risk, reduce to the observational/scoring primitive and explain the cut instead of forcing an optimizer.

## 10. What is actually executed in this documentation package

The included `tools/math_fixture.py` is an isolated numeric reference for this specification. It operates on the declared synthetic inputs above, verifies score/update ordering and exact WAD mass, and keeps a wrong intermediate under `research/integrator/math-fixture-negative-sign-error.json`.

Run from the workspace root:

```bash
python -m unittest tools.tests.test_math_fixture -v
python -m tools.math_fixture
```

These are **real reference arithmetic/regression assertions**, not proof of Solidity implementation, oracle correctness, backtest results, successful PoolManager usage, live transactions, speed/cost, or economic improvement. The canonical `research/integrator/math-fixture.json` carries the reproducible record; [docs/FIXTURES.md](docs/FIXTURES.md) and [TESTING.md](TESTING.md) distinguish these executed gates from future protocol trials. Fixture construction and serialization run in an explicit local Decimal context with precision 28, so ambient caller precision cannot change the emitted canonical bytes. Standalone synthetic reference arithmetic outside that fixture path retains its caller's Decimal context.

## Sources

[11] https://arxiv.org/abs/2609.37963
    > "A positive markout means the pool received more value than it delivered when both legs are valued at subsequent reference prices, and is favorable to the LP; a negative markout is a short-horizon adverse-selection loss."
[12] https://arxiv.org/abs/2208.06046
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[13] https://arxiv.org/abs/2306.09421
    > "competitiveness, called FLAIR (short for fee liquidity-adjusted instantaneous returns), that aims to supplement LVR in assessments of LP performance"
[14] https://arxiv.org/abs/2106.12033
    > "Both of these costs must be incorporated in more complex LP strategies that make use of liquidity reallocation."
[15] https://arxiv.org/abs/2610.28863
    > "take order flow to be exogenous, and assume that each rebalancing costs g > 0 per unit of capital."
[16] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
    > "The hook contract is specified when creating a new pool in the `PoolManager.initialize` function."
[22] https://arxiv.org/abs/2607.06166
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[112] https://doi.org/10.1006/jcss.1997.1504
    > "Receive loss vector l t # [0, 1] N from environment."
[113] https://doi.org/10.1016/0169-2070(89)90012-5
    > "simple combination methods often work reasonably well relative to more complex combinations."
[114] https://doi.org/10.1016/j.ijforecast.2024.11.006
    > "simple combination methods often work reasonably well relative to more complex combinations."
[115] https://doi.org/10.1057/jors.1969.103
    > "The primary conclusion of this line of research is that forecast accuracy can be substantially improved through the combination of multiple individual forecasts."
[118] https://doi.org/10.1111/j.1540-6261.1952.tb01525.x
    > "Here we suppose that there are charges on all transactions equal to a fixed pwrcentage of the amount transacted."
[120] https://doi.org/10.1198/016214506000001437
    > "Strictly proper if the maximum is unique."
[121] https://doi.org/10.1287/moor.15.4.676
    > "It is shown that the optimal buying and selling policies are the local times of the two-dimensional process of bank and stock holdings at the boundaries of a wedge-shaped region"
[122] https://doi.org/10.21314/jor.2000.038
    > "the problem to be solved can even reduce to linear programming."
[222] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/docs/security/audits/OpenZeppelin_audit_core.pdf
    > "The initialization of a pool can be front-run."
    > "Front-Running Pool's Initialization or Initial Deposit Can Lead to Draining Initial Liquidity"
[223] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/docs/security/audits/TrailOfBits_audit_core.pdf
    > "Security assessment projects are time-boxed and often reliant on information that may be provided by a client, its affiliates, or its partners."
[231] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
[315] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf
    > "High-Water Mark (HWM) the highest NAV per share or unit."
[316] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
