# Research foundations

> Reader-friendly version: the [README research section](../README.md#research-foundations-the-papers-behind-ensemblelp) summarizes each paper, its formula and its code and test map. Link and title verification for every URL is recorded in [RESEARCH-LINK-CHECK.md](RESEARCH-LINK-CHECK.md).

This register covers the research and protocol sources used by `MATH.md`, `ARCHITECTURE.md`, `docs/ALLOCATION.md`, `research/PAPERS.md`, and `research/research-tradfi/RESEARCH.md`. It separates three things that are easy to conflate:

- **Source idea:** what the cited work actually supplies.
- **Implementation adaptation:** the EnsembleLP rule or contract boundary inspired by it.
- **Executed evidence:** the local tests or demo records that exercise this implementation.

EnsembleLP does not claim a new academic proof, a reproduced empirical result, or a transfer of a paper's performance claims. The time-occupancy score, missing-reveal policy, fixed-point rounding, capital allocator and two-token Vault are implementation choices. They need their own review.

## Idea to implementation to evidence

| Source idea | Formula or algorithm used here | Contract or library | Tests and retained evidence |
|---|---|---|---|
| Strictly proper scoring rules[7] | `S_c = Σ_k y_k · ln(q_c,k / q0,k)`, with positive five-bin inputs and a declared reference | `protocol/src/libraries/FixedPointScoring.sol`; `protocol/src/EnsembleScoring.sol` | `protocol/test/unit/EnsembleScoring.t.sol`; `protocol/test/integration/ScoringLifecycle.t.sol`; `tools/tests/test_math_fixture.py`; `research/integrator/math-fixture.json` |
| Brier's probability forecast verification[8] | Quadratic/Brier scoring is a study comparator, not a hidden runtime switch | No Brier production module | Comparator boundary retained in `MATH.md`; no Brier result is claimed |
| Forecast combination[9] and forecast-combination review[18] | Weighted linear pool over current valid reveals; exact WAD residual apportionment | `protocol/src/libraries/ForecastValidation.sol`; epoch aggregation in `EnsembleEpochController` | `protocol/test/unit/ForecastValidation.t.sol`; `protocol/test/unit/EpochLifecycle.t.sol`; canonical Alice/Bob fixture |
| Decision-focused linear pooling[19] | A reason to keep forecast quality and decision economics separate; no decision-focused optimizer is adopted | No imported implementation | Economic separation and falsification plan in `MATH.md`; no reproduced paper experiment |
| Bayesian model averaging[20] | Background comparator for model uncertainty; not the selected online rule | No Bayesian averaging module | Explicitly deferred in the research pack |
| Hedge / exponential weights[10], with weighted-majority context[17] | `loss = clip(-score, -D, D)`; `B_i = ((1-tau)P_i exp(-eta loss_i) + tau P_i)`; valid-set normalization with missing weights preserved | `FixedPointScoring.sol`; `EnsembleScoring.sol` | Score sign, clipping, one-valid, missing/re-entry, rounding-vanish and WAD-conservation tests in `EnsembleScoring.t.sol` and `ScoringLifecycle.t.sol` |
| Uniswap v3 concentrated liquidity[22] | Bounded tick ranges, exact token/liquidity orientation and range-dependent amounts | Pinned v4-core math used by `AllocationMath.sol` and `DirectPositionRegistry.sol` | `OccupancyMath.t.sol`; `AllocationMath.t.sol`; `DirectPositionLifecycle.t.sol`; `FiveRangeAllocationLifecycle.t.sol` |
| Uniswap v4 Core[23] | Singleton PoolManager, static-fee concentrated liquidity, hook flags, direct positions and flash accounting | `EnsembleHook.sol`; `EnsembleRouter.sol`; pinned `v4-core` | Real pinned-v4 local integration in `protocol/test/integration/`; approved core demo review `verification/HOOK-6-DEMO-REVIEW-04.md` |
| v4 hook permission model[24] and pinned `Hooks.sol`[29] | `AFTER_SWAP_FLAG = 1 << 6`; no return delta or liquidity gate | `EnsembleHook.getHookPermissions()` and `afterSwap()` | `Toolchain.t.sol`; `DirectPositionLifecycle.t.sol`; `OccupancyLifecycle.t.sol`; core-demo CREATE2 and runtime readbacks |
| v4 flash accounting[25] and pinned `PoolManager.sol`[26] | Bounded `unlock` / `unlockCallback`, then modify, settle, take and collect with zero unresolved deltas | `EnsembleRouter.sol`; direct-exit libraries | `DirectPositionLifecycle.t.sol`; `FiveRangeAllocationLifecycle.t.sol`; `DirectExit*.t.sol`; `demo/vault/evidence.json` |
| Pinned v4 position identity[27] | Position key binds Router owner, lower tick, upper tick and salt; ordered active-set hash binds the complete set | `DirectPositionRegistry.sol`; `EnsembleRouter.sol` | Position mutation, wrong-owner/range/salt, omission, ordering and rollback controls in the integration suite |
| Pinned v4 state reads[28] | Read actual slot0, position info and fee growth rather than trusting decoded annotations | Hook, Router and demo readback path | `StateLibrary`-based lifecycle tests; raw readbacks in `demo/local/evidence.json` and `demo/vault/evidence.json` |
| Flow-aware performance accounting[13] | Split economic evaluation at external flows; actual and synthetic supplies each change once from pre-flow NAV | `ReturnAccounting.sol`; `Inventory.sol`; `EnsembleVault.sol` | `ReturnAccounting.t.sol`; `Inventory.t.sol`; `TwoAssetDeposit.t.sol`; non-divisible NAV and remainder controls |
| High-water-mark and performance-fee guidance[14] | HWM is a comparator/fee concept only; active `rho = 0`, with unavailable marks fail closed | Vault comparator state; no performance-fee mint path | `TwoAssetDeposit.t.sol`; `DirectExitComparator.t.sol`; no GIPS/ESMA compliance claim |
| ERC-4626's single-underlying-asset boundary[31] | EnsembleLP uses an explicit two-token share and redemption model, not a claimed ERC-4626 adapter | `EnsembleVault.sol` | Two-token deposit/exit tests; no single-asset ERC-4626 conformance claim |
| Foundry test library at the selected pin[30] | Forge unit, integration, fuzz and negative controls | `forge-std` under `protocol/lib/forge-std` | Pin and HEAD verification in `protocol/dependencies.lock.json`; retained Forge JSON reports |

The retained mutation report contains 14,708 executed cases across 190 categories. Manifest 06 binds a different hash of that file, and older notes cite 13,608 cases. The counts and hashes are recorded in [VAULT-MUTATION-EVIDENCE.md](VAULT-MUTATION-EVIDENCE.md). Final integrated-demo review is in progress and is not accepted. The core demo is approved separately. Neither record establishes production security, external oracle authenticity, economic improvement, deployment or submission.

## Complete research register

Titles and authors below follow the retained citation packet, with arXiv and Crossref metadata used to resolve exact author lists. URLs are rendered in the source list. “Adapted” means an idea informed this implementation; “context” means it informed measurement, limits or a rejected design.

| Work | Authors | Role in EnsembleLP |
|---|---|---|
| *Not All LPs Are Equal: The Active-Passive Gap in Automated Market Maker Liquidity Provision*[1] | Agathe Sadeghi; Dingyue Liu; Ciamac Moallemi; Xin Wan; Brian Zhu | Context for LP-side markouts, active/passive separation and measurement limits. No empirical result is reproduced. |
| *Automated Market Making and Loss-Versus-Rebalancing*[2] | Jason Milionis; Ciamac C. Moallemi; Tim Roughgarden; Anthony Lee Zhang | Context for separating market exposure, fees and adverse selection. LVR is not used as a forecast score. |
| *FLAIR: A Metric for Liquidity Provider Competitiveness in Automated Market Makers*[3] | Jason Milionis; Xin Wan; Austin Adams | Context for competing-liquidity and fee-capture measurement. No FLAIR metric is computed onchain. |
| *Strategic Liquidity Provision in Uniswap v3*[4] | Zhou Fan; Francisco Marmolejo-Cossío; Daniel J. Moroz; Michael Neuder; Rithvik Rao; David C. Parkes | Context for range allocation, rebalancing cost and adverse-selection assumptions. Its optimization results are not transferred. |
| *A game-theoretic analysis of the market microstructure in decentralized exchanges with concentrated liquidity*[5] | Mikhail Belokon; Rostislav Berezovskiy | Context for range width, competition and rebalancing cost. The local packet also calls this work “Market Microstructure in Concentrated-Liquidity DEXs.” |
| *When do prophets profit in prediction markets?*[6] | Anri Gu; Nicole Kagan; Alec Sun; Jibang Wu; Haifeng Xu | A warning against equating forecast accuracy with trading or LP profit. No prediction-market strategy is implemented. |
| *Strictly Proper Scoring Rules, Prediction, and Estimation*[7] | Tilmann Gneiting; Adrian E. Raftery | Adapted for the relative logarithmic score. Time-occupancy weighting and the capital-allocation game are EnsembleLP adaptations, not the paper's theorem. |
| *Verification of Forecasts Expressed in Terms of Probability*[8] | Glenn W. Brier | Historical proper-scoring context and a possible quadratic comparator. |
| *The Combination of Forecasts*[9] | J. M. Bates; C. W. J. Granger | Adapted as linear forecast combination; no accuracy improvement is assumed. |
| *A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting*[10] | Yoav Freund; Robert E. Schapire | Adapted for bounded exponential-weight updates. No unqualified no-regret claim is made. |
| *High-frequency trading in a limit order book*[11] | Marco Avellaneda; Sasha Stoikov | Deferred inventory-aware quoting context. No reservation-price or arrival model is used by the allocator. |
| *Portfolio Selection with Transaction Costs*[12] | M. H. A. Davis; A. R. Norman | Context for no-trade/cost boundaries. No continuous-control optimum is claimed. |
| *GIPS Standards Handbook for Firms, 3rd edition*[13] | GIPS Foundation | Flow-aware accounting context only. No GIPS certification or compliance claim. |
| *ESMA Guidelines on Performance Fees*[14] | European Securities and Markets Authority | HWM/fee boundary context only. The active fee parameter is zero; no regulatory claim is made. |
| *Portfolio Selection*[15] | Harry Markowitz | Deferred mean-variance context. No covariance optimizer is present. |
| *Optimization of Conditional Value-at-Risk*[16] | R. Tyrrell Rockafellar; Stanislav Uryasev | Deferred scenario-risk context. No CVaR safety claim or runtime optimizer is present. |
| *The Weighted Majority Algorithm*[17] | N. Littlestone; M. K. Warmuth | Classical online-weighting context alongside Hedge. |
| *Combining Forecasts: A Review and Annotated Bibliography*[18] | Robert T. Clemen | Forecast-combination context and the need for held-out evaluation. |
| *Decision-Focused Linear Pooling for Probabilistic Forecast Combination*[19] | Akylas Stratigakos; Salvador Pineda; Juan Miguel Morales | Comparator for later decision-focused research, not an adopted LP optimizer. |
| *Bayesian Model Averaging for Linear Regression Models*[20] | Adrian E. Raftery; David Madigan; Jennifer A. Hoeting | Background model-uncertainty comparator only. |
| *Shadow prices and well-posedness in the problem of optimal investment and consumption with transaction costs*[21] | Jin Hyuk Choi; Mihai Sirbu; Gordan Zitkovic | Additional transaction-cost theory context; not a basis for the selected allocation equation. |

## Protocol and engineering sources

| Source | Exact use | Boundary |
|---|---|---|
| *Uniswap v3 Core*, Hayden Adams; Noah Zinsmeister; Moody Salem; River Keefer; Dan Robinson[22] | Concentrated-liquidity range and amount model | v4-core's pinned routines, not a hand-copied approximation, are authoritative for this implementation. |
| *Uniswap v4 Core*, Hayden Adams; Moody Salem; Noah Zinsmeister; Sara Reynolds; Austin Adams; Will Pote; Mark Toda; Alice Henshaw; Emily Williams; Dan Robinson[23] | Singleton, hooks, flash accounting and concentrated liquidity | The whitepaper supplies architecture context; exact pinned source and tests supply implementation evidence. |
| Uniswap v4 Hooks documentation[24] | Hook selection and address-encoded permissions | Only `afterSwap` is enabled. |
| Uniswap v4 Flash Accounting documentation[25] | Unlock callback and resolved-delta model | Router authorization and settlement still require project-specific tests. |
| `PoolManager.sol` at `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`[26] | Actual unlock, liquidity and settlement API | Per-file license and production-use rights remain separate from technical reachability. |
| `Position.sol` at the same pin[27] | Actual position owner/bounds/salt identity | PositionManager/NFT custody is not the core path. |
| `StateLibrary.sol` at the same pin[28] | Actual slot0, position and fee-growth reads | Owner marks remain local test inputs, not authenticated oracle evidence. |
| `Hooks.sol` at the same pin[29] | Exact flag values and permission validation | No custom accounting or return-delta flag is silently enabled. |
| `forge-std` at `15b2df92a05d4d2f76a06653872fefb287e0e01c`[30] | Test-only Foundry library | Its own MIT/Apache notices remain in the excluded nested checkout. |
| ERC-4626 canonical text at `10eca3cea34986aeeac0af98ad061ab8928dc15d`[31] | Confirms the single-underlying-asset standard boundary | EnsembleLP's two-token shares are not represented as ERC-4626 compliant. |

## Deferred and rejected integrations

These sources occur in the Markdown pack but are not foundations of the executed protocol:

- AIDLC v2.11.5 at commit `30d674ed196c7051222130ce344bf513c82eff2b` informed the manual development-record structure.[32] No native AIDLC execution is claimed.
- Chainlink data-feed and L2 sequencer documentation informed freshness and availability requirements.[33][34] No feed, adapter or oracle deployment is selected.
- The Uniswap LP API `create_position` reference was evaluated as an optional integration seam.[35] It is not used by the direct router-owned core path or synthetic UI.
- Reactive Omni at `3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8` was inspected as a possible callback path.[36] It is not integrated, and the retained packet records unresolved licensing and compatibility boundaries.

The broader sponsor, competitor and prior-art inventory is retained in `docs/REPO-INTEGRATIONS.md`, `research/NOVELTY.md`, and the specialist research registers. Those entries are comparison evidence, not algorithmic dependencies or reused source. Nested reference checkouts, primary-text PDFs, raw API captures and competitor page dumps are intentionally excluded from the curated root Git tree; the citation ledgers and research metadata remain.

## Evidence labels

- **Locally implemented:** source exists and named local tests exercise it.
- **Accepted local scope:** an independent review accepted the exact hash-bound snapshot, currently through HOOK-5B for the protocol and the separate core-demo review.
- **Candidate:** integrated Vault/demo evidence exists, but final independent review is still running.
- **Research adaptation:** a source idea informed a design; it does not imply reproduced results or academic novelty.
- **Deferred:** no implementation or execution claim.

No source in this register establishes APY, economic alpha, production security, testnet/mainnet deployment, public release, organizer acceptance or submission.

## Sources

[1] https://arxiv.org/abs/2609.37963
[2] https://arxiv.org/abs/2208.06046
[3] https://arxiv.org/abs/2306.09421
[4] https://arxiv.org/abs/2106.12033
[5] https://arxiv.org/abs/2610.28863
[6] https://arxiv.org/abs/2607.06166
[7] https://doi.org/10.1198/016214506000001437
[8] https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2
[9] https://doi.org/10.1057/jors.1969.103
[10] https://doi.org/10.1006/jcss.1997.1504
[11] https://doi.org/10.1080/14697680701381228
[12] https://doi.org/10.1287/moor.15.4.676
[13] https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf
[14] https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf
[15] https://doi.org/10.1111/j.1540-6261.1952.tb01525.x
[16] https://doi.org/10.21314/jor.2000.038
[17] https://doi.org/10.1006/inco.1994.1009
[18] https://doi.org/10.1016/0169-2070(89)90012-5
[19] https://doi.org/10.1016/j.ijforecast.2024.11.006
[20] https://doi.org/10.1080/01621459.1997.10473615
[21] https://arxiv.org/abs/1204.0305
[22] https://app.uniswap.org/whitepaper-v3.pdf
[23] https://app.uniswap.org/whitepaper-v4.pdf
[24] https://developers.uniswap.org/docs/protocols/v4/concepts/hooks
[25] https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting
[26] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/PoolManager.sol
[27] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
[28] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
[29] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Hooks.sol
[30] https://github.com/foundry-rs/forge-std/tree/15b2df92a05d4d2f76a06653872fefb287e0e01c
[31] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md
[32] https://github.com/awslabs/aidlc-workflows/tree/30d674ed196c7051222130ce344bf513c82eff2b
[33] https://docs.chain.link/data-feeds/api-reference
[34] https://docs.chain.link/data-feeds/l2-sequencer-feeds
[35] https://developers.uniswap.org/docs/api-reference/create_position
[36] https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8
