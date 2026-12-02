---
document: ensemble-lp-decisions
version: 0.1.0
state: architectural decisions / explicit open questions
---

# Decisions, alternatives and review ownership

This document is the compact decision log, not a timing prediction of a win or finished engineering proof. Every design choice reserves evidence for actual implementation. Rejected historical names/approaches are not silently refitted as new packages.

## D-01 — Predictive surface rather than portfolio return

**Decision:** curators submit pre-outcome probabilistic time-in-bin distributions; calibration controls future bounded influence on shared allocation.

**Alternatives:** arbitrary curator proposal bytes, current-price reactive manager, copy one manager's range, independently return-scored sleeves, generic predictor reputation.

**Reason:** mandatory forecast vectors, actual prospective score and one shared liquidity shape remain the precise tentatively differentiated object. Darwin's return/HODL/sleeve-weight allocation and Strata's commit/reveal/score dynamic fee share higher-level building blocks but don't already resolve this identified target. This is a bounded likelihood novelty hypothesis, not prior-art clearance.[7][184]

**Decision substantive test:** actual actor A's vector modifies structure of shared actual v4 state without editable B/shadow demands. Prediction score outcomes match actual recorded y and bounded handling. Otherwise halt differentiation claim.

## D-02 — Categorical time occupancy over terminal price

The state’s opening tick/grid/time are setup metadata. Bind immutable positive absolute `fixedCloseCap` and positive `observationDuration` into config/grid/epoch identity before COMMIT; require `commitDeadline<revealDeadline<fixedCloseCap`, and strict `now<activationDeadline` and `now<fixedCloseCap` before apply. The exclusive end is checked `min(now+observationDuration,fixedCloseCap)` and must exceed now before success. COMMIT/REVEAL precede authorized application; only successful ALLOCATION_APPLIED starts the half-open ACTIVE interval. See [docs/CONTRACTS.md §3–4](CONTRACTS.md#3-epoch-and-phase-semantics). Do not accrue seconds before ALLOCATION_APPLIED or replace unset time with zero. The no-applied-forecast/no-scored-epoch branch applies to an empty valid cohort, infeasible/late allocation or failed application. These are proposed semantics, not implemented behavior.

## D-03 — Minimal standard v4 rather than every flag

**Decision:** staticfee ordinary CL coordinates, minimal afterSwap observation permissions, bounded position batches via router and PoolManager unlock, actual core ownership via owner/bounds/salt.

**Alternatives:** custom curve/AMM invariant/custom accounting/return delta/dynamic fees/async swaps/LP gate added all at once, blanket PositionManager wrapper.

**Reason:** intervention capital shape is under test; additional price/feesides impact implies irrelevant variables and more security boundaries. Existing OniBlock / TARE / Watchtower / lpTOKEN works offer narrow action/evidence design ideas, not proof every advertised component works or acceptance here.[293][171]

**Open interface choice measure:** if actual direct router owner / invariant fails fee inventory reconciliation, prefer explicit redesigned periphery extension with full unique owner/path tests; never claim SDK / PositionManager ease masks unavailable ownership.

**Decision:** the proposed exit covers every declared phase, including ACTIVE, in one bounded router/PoolManager unlock transaction, but is not an implemented availability guarantee. At the atomic pre-exit snapshot let `B=sharesBurned`, `T=totalSharesImmediatelyBefore`, require `0<B<=T`; order the actual recorded router-owned positions by `(poolId,lower,upper,salt)`, with `K<=5`, and use `LiqBurn_i=LiqBefore_i` when B=T, else `floor(B*LiqBefore_i/T)`. See [CONTRACTS.md §7.1](CONTRACTS.md#71-exit-algorithm-and-bounded-support-policy) for the two distinct position and cash/claim legs, units, rollback and source gate.

**Limits:** no oracle, mark, forecast, score, benchmark, callback or profit gate; no external swap. Source-specific claims/principal attribution and K<=5 gas are unbuilt proof gates. Unsupported/uncollectable claims, insufficient funds, mismatch, or excess/unprofiled gas means atomic revert/explicit unsupported, never silent omission or live availability guarantee. Preserve post-exit residual ledger only on success. Direct router-owned core, static fee, minimal afterSwap, no PositionManager/custom accounting, rho=0 remain fixed.




## D-05 — Candidate deterministic allocation over arbitrary optimizer

## D-05 — Candidate deterministic allocation over arbitrary optimizer

**Decision:** D0 `qWad_i` entries are discrete positive target weights only. Freeze exact five inward-aligned half-open v0 ranges, domain-separated salts and ordered position-set identity. Convert amounts independently to `quoteAtomic`; use `CProbeAtomic=10^quoteDecimals`, positive exact `LProbe_i`, and `L_i=floor(LProbe_i*lambdaWad*qWad_i/1e36)`. Fit actual pinned-source token amounts to measured net two-token budgets using a finite integer `lambdaDomainUpper` derived from `Lmax=2^128-1`, `D=1e36`, and each `LProbe_i*qWad_i`, with `lambdaMin=max_i ceil(D/(LProbe_i*qWad_i))`; monotonicity must be proven for selected source before bisection. Each feasible point must have all five `L_i>=1`, satisfy each token/quote budget and reserve obligation. Otherwise `ALLOCATION_INFEASIBLE`, no q change, no apply. Formula and candidate tests are in [ALLOCATION.md §2–4](ALLOCATION.md#2-frozen-v0-geometry-identity-and-admission), proposed/unexecuted. `IPinnedV4AmountAdapter` is a semantic placeholder, not ABI. No fixed magical cap, assumed linear amount proof, or optimality claim.


**Alternatives:** blackbox model-managed ranges, after-the-fact fitted expected return strategy, keepers choose convenient positions, swap anytime unconstrained.

**Reason:** simple mechanism makes causal novelty testable and no performance claim emboldened. Paper formulas /Modern Portfolio /mean-field optimizations are assumptions-dependent mappings, not auto plug-in optimal parameters. Current route admissions and capital support must be tested before handling real funds.

**Known limitations:** q→reference capital isn't an expected-fee optimizer, volume forecaster, fee-stream claim or volume condition. Direct transaction price/cost can shift inventory. No-trade thresholds and boundary-grid modifications are independently named future tests, not free future toggles selected after outcomes.

**Owner:** allocation expert coordinates shared q/actual incontroller. UI/indexer cannot output a fake expected exact position delta without reading actual v4 receipts.

## D-06 — Bounded logarithmic scoring before multi-epoch incentives

A valid current cohort uses the stored `P_i` weights; missing identities retain exact persistent influence and no score, following [MATH.md §4.5](../MATH.md#45-missingness-inactivity-and-identity). Valid-only members update separately using `B_i` and `W_S`; full-roster sum remains one. No valid q is no eligible applied forecast, not uniform q. The existing equal-prior two-curator example remains unchanged because the full cohort update is algebraically equivalent for `W_S=1`. Exact fixed-point positive/rounding bounds and partial-cohort fixture execution remain pre-build work, not evidence.



**History:** retained incorrect intermediate uses the mutually opposite Hedge sign. It is explicitly excluded invalid canonical file `research/integrator/math-fixture-negative-sign-error.json`; tests guard desired higher-score/higher-updated-weight base plane. The regression observed numeric string cache is experimental reference arithmetic, not actual market data.

**Open:** positive fixed-point bounds, deterministic rounding dust policy, and independent fixture/reference implementation for partial cohorts must be tested; full-roster Alice/Bob vectors remain synthetic and unchanged. The proposal specifies the exact missing-member semantics, but no helper or onchain behavior implementing 0/1/2-valid, consecutive-missing or re-entry has run.

## D-07 — Strategy-independent forecast and economic accounting

## D-07 — Strategy-independent forecast and economic accounting

At accepted inception, set actual supply `S0>0` only with positive funding in both token atomic units, valid contemporaneous common-quote marks, and an identical actual/passive two-token basket; set `syntheticBenchmarkShareSupply0=S0`. Total `passiveBenchmarkNAV=passiveBasketValue` is quoteAtomic; per-share `passiveBenchmarkNAVPerShare=floor(passiveBenchmarkNAV/passiveBenchmarkShares)` is quoteAtomic per synthetic share, equal to actual opening NAV/share. Later exact token-atomic flows use valid pre-flow benchmark NAV/share and separate actual/synthetic supplies with exactly one transition per flow; TWR adds none. Missing/stale/nonpositive/incompatible marks or invalid inception/flow leave comparator/HWM/performance/fee unavailable, never zero, and cannot mutate HWM. Benchmark-only outperformance never qualifies; rho=0 active; no fee formula/ABI/mint/HWM advancement rule is selected.




**Open:** actual accrued fee recollection attribution/exactpositionaddress across remove liquidity, NAV price and token conversion unit or degen LP inventory, fee-on-transfer assets excluded unless explicitly reconciled. DataAPIfeeestimate may not include app owned state/hook semantics. gas/costtreasuryversusoperatorseparatedistribution shown.

## D-08 — One optional scheduler, well-evidenced fallback

**Decision:** initial product can run manual/local deterministic close; current Omni-style Reactive callback candidate may automate bounded close only after verified. A Reactive callback, manual close, earlier swap or allocation apply is a later separate transaction, not atomic with the others. Never let callbacks fabricate occupancy tails or bypass the origin/phase/deadline cap in [docs/CONTRACTS.md §3](CONTRACTS.md#3-epoch-and-phase-semantics).

**Alternatives:** legacy `AbstractReactive` / older RVM and callback event, user-cliqued fake callback, an extra Chainlink Automation / CRE both required at same time, snapshots unlinked to original pool/time.

**Reason:** callback observed the next sequencing point is asynchronous proof. Choosing elapsed close function keeps intermediary signals clean and bails out truthfully. More schedulers expands gas/deployment/duplicates without future product user substantive benefit. Known candidate interface and compilationprofile separation are an explicit gate[7][8].

**Stop rule:** if adapter only mock tests, don't call live Reactive. Testnets still maybe unsupported scheduler library no clear license currently means no blanket import.

## D-09 — Optional Uniswap LP / Trading Stack integration around a real motivating user operation

**Decision:** provide an exact-source-ready optional helper if actual user need tokeninputconversion or compatible LP transaction plan. Base core current transaction order doesn't rely on hosted approval/externalcalldata/op_sign. Current read source URL /no-prefix/operations/chainId field1501? correct fieldenum 1301 explicitly captured for create_position. No installed pack key or auth adapter claim here.

**Required checks:** current network/per-chain support, actual tokens/pair/checksummedidentity, protocol=V4 hook/knownpoolkey, owner/wallet/agent human role and latest route/calldata/permit domain; simulate before owner signs, actual raw transaction/receipt/position/allowance/nonces observed; no `approval` weds this pool unknown. `gasFee` optional estimate isn't real execution or zero index. Server-sidekeynotcommittedorfrontendclientcallsecretexposure. Choice must reject wrong target chain/contract/position identity and missing/unallowedrequest fields instead of gating only labeled token symbol.

**Why optional:** v4 create/claim guide with PM ownership doesn'ttellcustomrouterhowtooperateourfixedcorepositions; algorithm underlying needs c0/c1 constraints; SDK can calculate estimates but who owns result is critical.[58][45][230]

## D-10 — Literal exports, failure visibility and complete project pack

**Decision:** keep original baseline/memo early form bytes and extracted public source with timestamp/hash; keep historical invalid intermediate and incomplete deprecated standards fetch out of active claim. Define observed / proposed / locally exercised / fork-exercised /testnet executed /audited separately. Document cites global shared integer ids for synthesized docs, local child ids inside isolated child modules, with map and knownlegacyboth77collision recorded not erased.

**Rationale:** useful artifact must defend every claim particularly negative/blocked/pending contexts, not claim hallucinated software "comprehensive" because UI style otherwise polished. Whole packet remains, all intrinsic sourcecodeslicenserightskeptbytheirauthors.

**Outstanding:** noAGENTSClaude file creation because host blocked exact writes; technicalProject_guidance stays actual permitted SKILL /CONTRIBUTING, notautomaticallydiscoveredruntimealias. No Git initialization / publication / submission / live fundswork. Event late entry ,sponsor priz deps, license outputs, user approval build /release unresolved explicit in Entry Guard.

## Acceptance of this decision record

- [ ] Full current source, requirements, schemas, tests, UI and demo changes tied to named decisions not a new hidden parameter meaning.
- [ ] Output source /time + unit IDs make expectedbefore/observedactual classifications truthful, including unavailable and unpublished states.
- [ ] Actual v4 ownership/settlement, weight scoreroundingsandauthorizeduserexitappear as working commands / test receipts under each layer's tier before badge.
- [ ] Independent review inspects exact affected bytefiles and executables; no result inherited from a subagent or other project's README.
- [ ] No modification changes fixed fixture identity or deletes negative control to pass checker.

## Sources

[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[45] https://developers.uniswap.org/docs/api-reference/create_position
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[171] https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4
[184] https://github.com/Mattboss10/Strata
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle"
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[293] https://github.com/oniblok/oniblock/tree/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72
