This document prioritizes proper scoring, bounded exponential weights, discrete cost-aware actions, separate LP economics, and asynchronous failure handling.[7][10][12]

## Executive decision

**Do not label v1 “optimal,” “no-regret,” “alpha-producing,” “truthful end-to-end,” or say “forecast accuracy converts into profit.”** Proper scores support only a narrow one-round elicitation claim under their reward assumptions; score-driven future allocation and portfolio fees are separate strategic payoffs.[7] Occupancy omits competition, volume, toxicity, costs, inventory transition, callback lag and MEV, so is not expected LP profit.[1][3]

## 1. Forecast object, score, pool, online weights

At a timestamped epoch boundary, accrue elapsed time to the previously observed tick in log order; close once at epoch end and define out-of-grid/missing-observation policy.[1]

### Outcome and units

Define `q_c,k` as a probability mass over `K` log-price/tick buckets; `y_k=(1/T)∫1{tick(t)∈B_k}dt` is dimensionless occupancy and sums to one. Accrue observed dwell time in swap order, close once per epoch, and define missing/out-of-range treatment.[1]

The log score `S(q,y)=Σ_k y_k log q_k` is unbounded as `q→0`; enforce minimum mass and disclose any clipping because clipping weakens exact propriety. The Brier score is bounded and also proper; choose the score before held-out evaluation.[7]

### Forecast aggregation and online rule

Bates–Granger studied forecast combination, and Clemen reviewed that literature; averaging must still be evaluated on held-out data.[9][18]

For external context, the papers include a decision-focused linear pool and Bayesian averaging under model uncertainty; they are comparators only, not a proven CL allocation edge.

## 2. Decision-focused capital: occupancy is not an objective

A lower forecast score does not automatically imply a more profitable LP action; test portfolio outcomes separately.

For an offline candidate action `a`, evaluate net per-share return `R(a,ω)` over complete scenarios of path, fee flow, competitors and costs. A decision-focused objective can compare these returns subject to concentration/inventory limits; the classical mean-variance and CVaR tools do not supply missing CL scenarios.[16]

Let `Q` tilt only a bounded preset action menu. Convert capital targets using exact v4 amount equations at current tick, legal tick spacing, inventory bounds and exact token balance requirements; reject or skip infeasible/slippage-exceeding actions.[1]

### Low-volatility vs momentum curves

Do not add low-volatility or momentum curves as alpha claims: no retrieved source validates these for an asynchronous, MEV-exposed CL LP.[2][5]

## 3. Costs, no-trade band, CVaR, inventory and Avellaneda–Stoikov boundary

For an action `a`, estimate total `C(a,x)` from gas, swaps, slippage, stale-signal toxicity and execution delay; rebalance only if conservative `ΔB(a|x)>C(a,x)+buffer`. A simple finite-action deadband checks `0.5Σ|u_target−u_current|>D_min` plus cooldown; `D_min` is an engineering gate, not the continuous-control optimum in classical no-trade models.[12]

The CVaR scenario epigraph is `CVaR_α(ℓ)=min_z[z+(1/(1−α))Σ_m π_m max(ℓ_m−z,0)]`, applied to net per-share losses with explicit scenario limits.[16]

The optimal offset for a continuum dealer is an inventory reservation price, e.g. `r=s−qγσ²(T−t)`; this is not a CL range rule because LPs cannot reject swaps and face discrete ticks, competition, callbacks and MEV.[11]

## 4. Competition-adjusted fee capture, LVR and markouts

FLAIR’s fee-return-on-capital is orthogonal to toxicity; its manuscript presents stylized examples and says its empirical study was ongoing.[3]

For each legal tick `k`, per-swap fee attribution is approximately `fee_s × L_self,k/L_total,k` subject to fee conventions. This is conditional accounting attribution: changing EnsembleLP depth can change price path, other liquidity and fees.[3]

A swap LP-side markout is `M_s(h)=q_in p_in(t+h)−q_out p_out(t+h)` in a common numeraire; the cited method includes fees and excludes gas. It requires stored event-order swap amounts and a later reference mark; pool-only infinitesimal passive estimates are normalized and sandwich-sensitive, while LIFO active/passive labeling depends on position identity.[1]

Important scope limit: the cited active/passive study samples selected pools over Feb–Nov 2025, uses Binance second-level reference quotes and describes cross-chain differences without isolating MEV, gas, block time and LP composition; it reports directional agreement between two estimators, not a universal causal effect.[1]

**Avoid markout double counting:** if external-reference NAV already marks holdings at delayed prices, do not additionally subtract the same markout as a fee or loss from NAV. Markout is a diagnostic/attribution view. Conversely, if actual NAV valuation is stale, a markout is not a substitute for a complete balance sheet.

## 5. Deposit/withdrawal flows, NAV, HODL and fees

Use share NAV and cash-flow-matched HODL/TWR for economic accounting; high-water fees require fee-once state and validated valuation.[13]

Actual NAV/share is `assets ÷ shares` after recording v4 claims, idle balances, accrued fees, costs and liabilities. At a deposit, mint `deposit_value/NAV_pre` shares; at a withdrawal, pay `burned_shares×NAV_pre`, subject to solvency. These flows must not create return, and stale oracle marks pause fees/rebalances but not ordinary exits.

A flow-neutral HODL index preserves a frozen token basket by issuing/burning benchmark units at pre-flow value.[13]

Institutional time-weighted performance accounting adjusts for external cash flows, geometrically links subperiod returns, includes cash, and deducts actual transaction expense.[13] Value at flows when practical; that accounting principle is not a claim that an on-chain vault is GIPS-compliant. Exact TWR from each cash-flow event may be expensive on-chain; at minimum snapshot before/after each deposit/withdrawal at the same mark and geometric-link returns. Report gross/net consistently and include actual gas, swap and rebalance costs.

For matched NAV/share `a_t`, HODL/share `h_t` and prior crystallized high-water mark, a candidate asset fee is `F_t=ρ S_pre max(0,a_t−max(HWM_{t−1},h_t))`, capped for solvency. It is one-time, asset-paid in v1; do not treat it as a share-dilution formula. The institutional HWM reference is accounting guidance, not DeFi compliance.[14]

A performance fee needs valid reference marks, claim reconciliation, HODL/HWM state, accrued costs and a solvency reserve. Otherwise no fee; report HODL-relative and actual NAV returns separately.[13]

## 6. Discrete ticks, MEV, oracle and asynchronous callback boundary matrix

For continuous-time AMMs, LVR separates risky-asset exposure from fees less arbitrage losses; it is not realized tick-by-tick vault NAV.[2]

| Mechanism | Assumptions that fail or weaken on-chain | v1 handling / falsifier |
|---|---|---|
| Proper score | fixed outcome law, affine reward | Bucket by actual tick dwell; v1 counterexample: miscalibration or poor score vs passive prior |
| Hedge weights | bounded per-round loss, comparator pool | Clip and cap influence; falsify if weights are unstable or inferior to fixed/equal weights |
| Tick allocation | continuous prices, fixed competition | Use legal discrete ticks and exact token amounts; falsify on infeasible rounding or net underperformance vs no-trade |
| LVR/markout | smooth continuous price, clean reference | Keep markout separate from NAV; stress same-block sandwich and missing marks |
Ticks, public transactions and delayed callbacks break instantaneous smooth-control assumptions; pause stale actions/fees, but not withdrawals.[1][5]

## 7. Staged design and research gates

After dependency-gated validation, consider decision-focused weights and scenario risk tools; keep economic evaluation separate from proper-score evaluation.[16]

### V1 (bounded and implementable)
V1 keeps fixed buckets, allowlisted commit/reveal, a passive forecast prior, bounded score weights, preset tick actions, NAV/HODL/HWM and delayed markout diagnostics. Avoid score rewards and dynamic fees.

### V1 gates / falsification
Validate normalization/precision, exact occupancy sums, replay protection, legal ticks, token reconciliation, NAV/HODL neutrality on flows, one-time fees and stale-mark withdrawal.
Compare passive-static, equal-weight, score-weighted, volatility-only and no-rebalance on time-held-out same-capital windows with actual cost and latency. If score weights fail net objective, drop the tilt; identical-swap replay is not causal when liquidity changes.[3]

### Staged enhancements (only after gates)
Recent peer-reviewed decision-focused pooling and Bayesian averaging are included among potential methods, but neither is asserted to imply LP alpha.

A proper scoring rule alone does not make multi-period AUM influence or portfolio fees truthful.[7]

Bayesian averaging is included as background literature; no forecast score or model averaging rule is assumed optimal here.

- Proper scoring: Gneiting & Raftery, *JASA* (2007), DOI [10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437); Brier, *Monthly Weather Review* (1950), DOI [10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2](https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2).
- Forecast combination: Bates & Granger, *Journal of the Operational Research Society* (1969), DOI [10.1057/jors.1969.103](https://doi.org/10.1057/jors.1969.103); Clemen, *International Journal of Forecasting* (1989), DOI [10.1016/0169-2070(89)90012-5](https://doi.org/10.1016/0169-2070(89)90012-5).
- Online/Bayesian combination: Freund & Schapire, *JCSS* (1997), DOI [10.1006/jcss.1997.1504](https://doi.org/10.1006/jcss.1997.1504); Littlestone & Warmuth, *Information and Computation* (1994), DOI [10.1006/inco.1994.1009](https://doi.org/10.1006/inco.1994.1009); Raftery, Madigan & Hoeting, *JASA* (1997), DOI [10.1080/01621459.1997.10473615](https://doi.org/10.1080/01621459.1997.10473615).
- Market making/no-trade: Avellaneda & Stoikov, *Quantitative Finance* (2008), DOI [10.1080/14697680701381228](https://doi.org/10.1080/14697680701381228); Davis & Norman, *Mathematics of Operations Research* (1990), DOI [10.1287/moor.15.4.676](https://doi.org/10.1287/moor.15.4.676); Choi, Sîrbu & Žitković, arXiv [1204.0305](https://arxiv.org/abs/1204.0305).
- Portfolio/CVaR: Markowitz, *Journal of Finance* (1952), DOI [10.1111/j.1540-6261.1952.tb01525.x](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x); Rockafellar & Uryasev, *Journal of Risk* (2000), DOI [10.21314/jor.2000.038](https://doi.org/10.21314/jor.2000.038).
- Flow-adjusted performance/HWM: GIPS, [official handbook PDF](https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf); ESMA, [official performance-fees guidelines PDF](https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf).
- Decision-focused forecast pool: Stratigakos, Pineda & Morales (2025), *International Journal of Forecasting*, DOI [10.1016/j.ijforecast.2024.11.006](https://doi.org/10.1016/j.ijforecast.2024.11.006).
- Protocol reference: Uniswap, [v3 concentrated-liquidity overview](https://www.uniswap.org/blog/uniswap-v3).
    > "A positive markout means the pool received more value than it delivered when both legs are valued at subsequent reference prices, and is favorable to the LP; a negative markout is a short-horizon adverse-selection loss."
[2] https://arxiv.org/abs/2208.06046 — Automated Market Making and Loss-Versus-Rebalancing (arXiv:2208.06046)
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[3] https://arxiv.org/abs/2306.09421 — FLAIR: A Metric for Liquidity Provider Competitiveness in Automated Market Makers (arXiv:2306.09421)
    > "competitiveness, called FLAIR (short for fee liquidity-adjusted instantaneous returns), that aims to supplement LVR in assessments of LP performance"
[4] https://arxiv.org/abs/2106.12033 — Strategic Liquidity Provision in Uniswap v3 (arXiv:2106.12033)
    > "Both of these costs must be incorporated in more complex LP strategies that make use of liquidity reallocation."
[5] https://arxiv.org/abs/2610.28863 — Market Microstructure in Concentrated-Liquidity DEXs (arXiv:2610.28863)
    > "take order flow to be exogenous, and assume that each rebalancing costs g > 0 per unit of capital."
[6] https://arxiv.org/abs/2607.06166 — When do prophets profit in prediction markets? (arXiv:2607.06166)
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[7] https://doi.org/10.1198/016214506000001437 — Gneiting & Raftery (2007), Strictly Proper Scoring Rules, Prediction, and Estimation
[8] https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2 — Brier (1950), Verification of Forecasts Expressed in Terms of Probability
[9] https://doi.org/10.1057/jors.1969.103 — Bates & Granger (1969), The Combination of Forecasts
[10] https://doi.org/10.1006/jcss.1997.1504 — Freund & Schapire (1997), A Decision-Theoretic Generalization of On-Line Learning
[11] https://doi.org/10.1080/14697680701381228 — Avellaneda & Stoikov (2008), High-Frequency Trading in a Limit Order Book
[12] https://doi.org/10.1287/moor.15.4.676 — Davis & Norman (1990), Portfolio Selection with Transaction Costs
    > "It is shown that the optimal buying and selling policies are the local times of the two-dimensional process of bank and stock holdings at the boundaries of a wedge-shaped region"
[13] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf — GIPS Standards Handbook for Firms, 3rd edition
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
[14] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf — ESMA Guidelines on Performance Fees
    > "High-Water Mark (HWM) the highest NAV per share or unit."
[15] https://doi.org/10.1111/j.1540-6261.1952.tb01525.x — Markowitz (1952), Portfolio Selection
[16] https://doi.org/10.21314/jor.2000.038 — Rockafellar & Uryasev (2000), Optimization of Conditional Value-at-Risk
[17] https://doi.org/10.1006/inco.1994.1009 — Littlestone & Warmuth (1994), The Weighted Majority Algorithm
[18] https://doi.org/10.1016/0169-2070(89)90012-5 — Clemen (1989), Combining Forecasts: A Review and Annotated Bibliography
[19] https://doi.org/10.1016/j.ijforecast.2024.11.006 — Stratigakos, Pineda & Morales (2025), Decision-Focused Linear Pooling for Probabilistic Forecast Combination
[20] https://doi.org/10.1080/01621459.1997.10473615 — Raftery, Madigan & Hoeting (1997), Bayesian Model Averaging for Linear Regression Models

## Sources

[1] https://arxiv.org/abs/2609.37963 — Not All LPs Are Equal: The Active-Passive Gap in Automated Market Maker Liquidity Provision (arXiv:2609.37963)
    > "A positive markout means the pool received more value than it delivered when both legs are valued at subsequent reference prices, and is favorable to the LP; a negative markout is a short-horizon adverse-selection loss."
[2] https://arxiv.org/abs/2208.06046 — Automated Market Making and Loss-Versus-Rebalancing (arXiv:2208.06046)
    > "In a continuous-time model, we show that LP returns decompose into a beta-like component reflecting market risk exposure, and an alpha-like component reflecting microstructural forces: accrued fees minus losses to arbitrageurs."
[3] https://arxiv.org/abs/2306.09421 — FLAIR: A Metric for Liquidity Provider Competitiveness in Automated Market Makers (arXiv:2306.09421)
    > "competitiveness, called FLAIR (short for fee liquidity-adjusted instantaneous returns), that aims to supplement LVR in assessments of LP performance"
[4] https://arxiv.org/abs/2106.12033 — Strategic Liquidity Provision in Uniswap v3 (arXiv:2106.12033)
    > "Both of these costs must be incorporated in more complex LP strategies that make use of liquidity reallocation."
[5] https://arxiv.org/abs/2610.28863 — Market Microstructure in Concentrated-Liquidity DEXs (arXiv:2610.28863)
    > "take order flow to be exogenous, and assume that each rebalancing costs g > 0 per unit of capital."
[6] https://arxiv.org/abs/2607.06166 — When do prophets profit in prediction markets? (arXiv:2607.06166)
    > "The intrinsic reason of this loss is that the Kelly criterion is derived by assuming its forecast is the ground truth, which in practice can be very off from the forecast."
[7] https://doi.org/10.1198/016214506000001437 — Gneiting & Raftery (2007), Strictly Proper Scoring Rules, Prediction, and Estimation
    > "Strictly proper if the maximum is unique."
[8] https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2 — Brier (1950), Verification of Forecasts Expressed in Terms of Probability
    > "A scoring rule with this property is said to be strictly proper."
[9] https://doi.org/10.1057/jors.1969.103 — Bates & Granger (1969), The Combination of Forecasts
    > "The primary conclusion of this line of research is that forecast accuracy can be substantially improved through the combination of multiple individual forecasts."
[10] https://doi.org/10.1006/jcss.1997.1504 — Freund & Schapire (1997), A Decision-Theoretic Generalization of On-Line Learning
    > "Receive loss vector l t # [0, 1] N from environment."
[11] https://doi.org/10.1080/14697680701381228 — Avellaneda & Stoikov (2008), High-Frequency Trading in a Limit Order Book
    > "The reservation bid price is the price that would make the agent indifferent between his current portfolio and his current portfolio plus one stock."
[12] https://doi.org/10.1287/moor.15.4.676 — Davis & Norman (1990), Portfolio Selection with Transaction Costs
    > "It is shown that the optimal buying and selling policies are the local times of the two-dimensional process of bank and stock holdings at the boundaries of a wedge-shaped region"
[13] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf — GIPS Standards Handbook for Firms, 3rd edition
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
[14] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf — ESMA Guidelines on Performance Fees
    > "High-Water Mark (HWM) the highest NAV per share or unit."
[15] https://doi.org/10.1111/j.1540-6261.1952.tb01525.x — Markowitz (1952), Portfolio Selection
    > "Here we suppose that there are charges on all transactions equal to a fixed pwrcentage of the amount transacted."
[16] https://doi.org/10.21314/jor.2000.038 — Rockafellar & Uryasev (2000), Optimization of Conditional Value-at-Risk
    > "the problem to be solved can even reduce to linear programming."
[17] https://doi.org/10.1006/inco.1994.1009 — Littlestone & Warmuth (1994), The Weighted Majority Algorithm
    > "Warmuth's weighted majority algorithm"
[18] https://doi.org/10.1016/0169-2070(89)90012-5 — Clemen (1989), Combining Forecasts: A Review and Annotated Bibliography
    > "simple combination methods often work reasonably well relative to more complex combinations."
[19] https://doi.org/10.1016/j.ijforecast.2024.11.006 — Stratigakos, Pineda & Morales (2025), Decision-Focused Linear Pooling for Probabilistic Forecast Combination
    > "simple combination methods often work reasonably well relative to more complex combinations."
[20] https://doi.org/10.1080/01621459.1997.10473615 — Raftery, Madigan & Hoeting (1997), Bayesian Model Averaging for Linear Regression Models
    > "Proper scoring rules derive from convex functions and relate to information measures, entropy functions, and Bregman divergences."
