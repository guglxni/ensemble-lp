# Research transfer map

State: source-informed design review as of 2026-11-19. The canonical derivations live in [../MATH.md](../MATH.md); this map prevents “paper name = implemented/guaranteed” reasoning. Detailed source records, raw evidence and attached quotes remain under `research/research-tradfi/`, especially its `RESEARCH.md` and `citations.json`.

## Core usage: chosen mechanism

| Research family | Selected part | Rejected implication | Product mapping |
|---|---|---|---|
| Proper logarithmic scoring | Finite positive categorical distribution and expected-score rationale | Whole nonlinear LP game being truthful or profitable | Precommitted five-bin occupancy forecast and one y-weighted score[120][115] |
| Aggregation/mixing forecasts | Explicit linear aggregation, interpreted forecast members and weights | Independent Gaussian forecast errors or a universal optimal ensemble | Bounded same-roster linear pool of current valid reveals[114] |
| Online exponential weighting | Bounded scalar loss, exponent rules, weight normalization | Unqualified no-regret under dynamic AUM, missing reveals, collusion or unknown fixed-point approximation | `loss = clip(-score, -D, D)`, `exp(-eta * loss)`, disclosed mixing[112][113] |
| Money-flow-aware return accounting | Returns separated at investor cash flows | Arbitrary NAV comparison or passive HODL treated as virtual inventory | Per-share actual NAV, matched index, post-fee/share invariant tests[316] |
| HWM/performance compensation | Hurdle and previously crystallized high-water logic | Regulatory compliance for a blockchain experiment or permission to pool live money | Initially rho = 0; an optional bounded future fee formula[315] |
| AMM LP normalization | Comparable capital/per-liquidity units and competing-liquidity context | A mathematically normalized price path exposing both forecaster and economic profit | Inventory-separated benchmark overview[11] |

These are normative/foundational inputs to a new mechanism, not claimed discovery of those existing concepts.

## Supporting LP/DeFi research

### Normalized and range-sensitive LP measurement

`A mathematical framework for modelling Decentralized Exchanges liquidity pools performance` gives a basis for normalized LP comparisons and emphasizes that positions and capital conventions must not be silently mixed. Candidate range measures require an explicit amount of liquidity or capital reference.[11]

**Use for:** position metrics and fair comparison.

**Do not infer:** same future fee apportionment under changed competing liquidity, or identical absolute return between active shares and HODL.

### Optimal CLP provision and LVR

`Strategic Liquidity Provision in Uniswap V3` examines optimal/rational provision under adverse-selection assumptions and trade arrivals. It motivates measuring inventory/adverse selection explicitly rather than assuming skill/forecast precision automatically eliminates LVR.[12]

`Distributional Differences Between LPs` places distributional/strategic LP interaction, cost and hedging decisions in a joint setting where cost scaling can change inferred optima. Its strategic induced cost is not the same simple q-score/Hedge follower road. Do not copy a mean-field result as a claim that a pooled bounded ensemble economically dominates the market.[13]

### Distributional cost/hedging and risk

The inspected LVR/arbitrage-constrained asset foliation work (`2607.06166`) is a research source for calibration as a component of broader pricing/liquidity/lvr analysis, not validated protocol revenue evidence. Record the underlying asset universe, market assumptions and reward normalization rather than announcing a theorem for a discretely hedged Uniswap v4 combined forecast pool.[22]

`From Exposure to Hedging...` and `Hedging...` inform the conflict between exposure/rebalancing/hedging interval width, shorter occupancy, hedge frequency and expense. A continuous or Gaussian model under frictionless or otherwise specific assumptions cannot be applied as exact tick fees/gas for a Unichain Sepolia execution. Its relationship between width and hedge frequency is not a product parameter derived by an optimization here.[14][15]

## Traditional finance mechanisms and portable *concepts*

| Concept | Could be useful… | Why it does not belong in first core loop without data |
|---|---|---|
| Avellaneda–Stoikov inventory-aware centering | If reliable reservation-price/order-arrival/volatility information existed | Pair-dependent secure inventory, time preference, trade/arrival microstructure and volatility are unresolved. It could center a quote, not directly certify tick allocation[121] |
| Robust/no-free-distribution portfolio choice | If scenario sets, adverse prices and inventory costs are independently coherent | Our interval is time occupancy, not an asset-return model. Robustness cannot come from drawing a Gaussian cloud with arbitrary covariance[121] |
| Markowitz-style concentration/return optimization | Evaluate whether forecast-driven concentration actually harms tail/nav outcomes | Unknown means/covariance, asset/value-per-range mapping and execution costs make a naïve optimizer decorative[118] |
| `CVaR_alpha(L)=min_z {z + E[(L-z)+]/(1-alpha)}` | Stress concentrated LP loss within a declared scenario set | Confidence/cutoff/observation empirical support and scenario distribution all require independent evaluation; it is not inherent downside protection[122] |
| TWAP/volume-aware execution | If a later v4 path requires large or vulnerable inventory conversion | v0.1 does not assume protected private execution, and a last-price quote with one oracle record is not TWAP[14] |
| Performance fee high-watermark | If pilot data shows repeatable passive-relative edge and user/legal approval what fees represent | Fees can amplify mispricing or per-share errors; actual live custody/accounting and law need separate reviews[315] |
| Adaptive forecast averaging | If later calibration regimes exhibit meaningful drift relative to a frozen comparative gate | Extra adaptation can overfit observed returns, obscure no-regret meaning and create incentive leakage[113][114] |

None of these demands a privacy copro cessor, MEV solver, reverse auction, bridge or LLM just because a sponsor operates those facilities.

## Documentation-to-decision mapping

- **Correct correctness:** accepted `q`, bounds, categorical/time-occupancy interpretation, time cutoff, ledger, flow treatment and absence of renderer-only inference.
- **Correct allocation model:** true position/tick/token formula at the compatible Uniswap pin. Q-weight and vault-asset mass do not live in the same unit domain.
- **Correct economic claims:** label empirical/historical/synthetic/model-implied/alleged separately. A quote from a paper about theory does not become observed product behavior.
- **Correct competition framing:** not “few prior curators.” Explicitly review the allocator/forecaster/neighbor projects in [NOVELTY.md](NOVELTY.md) and the raw competitor evidence.
- **Correct sponsor role:** external mark, automation, perhaps privacy or compute if it changes a necessary property. A sponsor/integration board is not a prize calendar or admission contract.[2][3]
- **Correct exit:** genuine two-token pro-rata pool inventory redemption remains distinct from ERC-4626 one-underlying-asset conformance.[320]

## Versioned source review boundary

Raw academic material has parsed files, per-source quote/evidence fields, checked authors/categories and any attached follow-up manuscripts in `research-tradfi/`. No numerical source result is claimed as EnsembleLP's. The original previous research memo is in [baseline/memo-2026-11-19.md](baseline/memo-2026-11-19.md); it informs early hypotheses only. The code-independent scholarly claims are assessed for modeling and transfer, not outsourced to model memory.

The source external papers were read at reported versions captured in their packet. If a cited arXiv abstract endpoint changes later, update the research packet to the exact version actually re-read before changing an equation or conclusion. Don't silently substitute Search-result title/snippet summaries for primary method/limits sections.

## Sources

[2] https://atriumacademy.notion.site/atrium-academy-request-for-hooks — Request for Hooks
[3] https://atrium.academy/sponsors — UHI Sponsor Information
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
[315] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf
    > "High-Water Mark (HWM) the highest NAV per share or unit."
[316] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf
    > "All returns must be calculated after the deduction of the actual trading expenses incurred during the period."
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
