# EnsembleLP core specification acceptance review — stage 2

**Verdict: REQUEST_CHANGES**  
**Scope:** independent, read-only acceptance review of the named frozen, unbuilt specification snapshot against SR-01–SR-06 and the prior `verification/SPEC-REVIEW.md`. This is not product, implementation, security-audit, deployment, integration, prize, or economic-performance approval.

## Snapshot and verification

The reevaluation manifest at `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-core-spec-reevaluation-manifest.json` was checked before and after analysis. All 12 bound source hashes matched both times; no in-scope file changed during this review. The only file written for this task is this report. The earlier stage-1 report was read as context, not treated as current evidence where its findings referred to superseded lines.

| Frozen source | SHA-256 (manifest and observed) |
|---|---|
| `PRD.md` | `7dbca84c16a803588b2afd6c872b649ce04a0b224a8ff500fd51dee808db400c` |
| `ARCHITECTURE.md` | `a648de8f809c107038c7ce2cc27e42cab946e01ba124517083a5576f0da3a414` |
| `MATH.md` | `7a20dfb6c08c7a6af7e4d6d799eedc7fe0f9f0401be480b61d8b97f4caec468f` |
| `SECURITY.md` | `df2106e70f97da0123ab836b4d82cd1f79beae4c4719238ec3afdb04e0442909` |
| `REQUIREMENTS.md` | `f0fe510ca6e7014d9a132405dc5259be9c8c76c9139695388b7d712ceb0250ac` |
| `TESTING.md` | `1650fee126aa2e59df3790bdaa24fc3ffc7bebffcf98f177ed86a5884e55badd` |
| `PLAN.md` | `f1ab4f80c2dad2758542b48313d45597fd4dd8cf55c91b622cdb42d17501ff81` |
| `docs/CONTRACTS.md` | `d7cee747fc93f0e02e8ed04847433d48c96242e4a15e8c9ffe0e011b4a992ab8` |
| `docs/ALLOCATION.md` | `3c74729f13b61d521bdbb029c7098537825d64f157e45b7af9bf32487fc2f72b` |
| `docs/DECISIONS.md` | `c73ce4bd93d3de02d4f0e335ff23099cb764058f7cdae0d533f35becd5a8423b` |
| `docs/EVALUATION.md` | `a0bf2a8883de12f3cc2a27a8040734d28c7758751ec07d5ba8cd76badc123d86` |
| `docs/DEMO.md` | `aea7054a93190c6a142d7675a61a062a7e1c888fd77111f39373a483fc659fe6` |

No product build, product test, deployment, API/form/network action, or UHI/project-ID claim was made. The existing math fixture/helper and test names were not edited or run; helper arithmetic is not evidence of Solidity/PoolManager behavior.

## Findings by original issue

### SR-01 — Observation start and phase ordering: **SUBSTANTIALLY RESOLVED; one admission invariant should be made explicit**

The key original defect is repaired consistently: setup/open, COMMIT, and REVEAL are not scored; the valid roster/cohort locks at reveal shut; only a successful authorized allocation sets `ALLOCATION_APPLIED`, `observationStartedAt`, `startingTick`, transaction/log identity, and active position-set identity. `ACTIVE afterSwap` accrues the previous tick over the half-open interval, close paths cap and flush once, same-timestamp swaps have zero duration, valid no-swap intervals accrue from the starting tick, and unavailable/uninitialized evidence is not zero. See `PRD.md:55–64,74–88`, `ARCHITECTURE.md:106–110,128–148`, `MATH.md:55–65`, and `docs/CONTRACTS.md:162–167,195–235,273–275`. This closes the prior pre-lock/pre-application leakage and fixes the transition/order semantics at the specification level.

**Residual implementation rule:** `MATH.md:57` requires `t_e > t_s`, while `docs/CONTRACTS.md:141–147,208–219` gates application by `activationDeadline` and computes an end capped by `fixedCloseCap`; `fixedCloseCap` is not a named field in the displayed `EpochConfig`/`EpochState`. Bind the cap (or its immutable derivation) before COMMIT and require `now < fixedCloseCap` and `observationEndsAt > now` before committing ACTIVE. Example: if both deadlines equal 100 and apply is admitted at `t=100`, `min(100+duration,100)=100`, so `T=0` and `y=τ/T` is undefined. Reject that application as no-applied-forecast/no-scored-epoch. The math already states the positive-duration guard, so this is a narrow contract/config admission clarification, not a return to the old chronology defect.

### SR-02 — All-phase two-token exit: **NOT RESOLVED — blocker**

The dangling-ADR problem is repaired: the reviewed core contains neither an `ADR-007` requirement nor the literal `ACTIVENESS_TIME_ORDER...` reference. The selected path is explicitly direct-core/router-owned, not PositionManager or ERC-4626; it is intended in every phase, including ACTIVE, with no oracle, callback, score, or mark dependency. It bounds the position set at K=5, sorts by `(poolId, lower, upper, salt)`, burns against pre-exit shares, rounds liquidity down, reduces/collects in one PoolManager unlock/settle/take transaction, specifies token-denominated min-outs, reverts atomically on failure, and records residual position state. See `PRD.md:86–88,142,145`, `docs/CONTRACTS.md:318–328`, `docs/DECISIONS.md:35–39`, and `REQUIREMENTS.md:77–79`.

**Blocker — idle cash and non-position claims lack an actual pro-rata payout rule.** `docs/CONTRACTS.md:320` computes the fraction from `sharesBurned/totalSharesBefore`, but the concrete release sentence is limited to token balances “attributable to the reduction.” It does not say to transfer the same fraction of free vault cash, or how to distribute non-position cash/claims net of liabilities; `:322` keeps cash/claims in a ledger without specifying their redemption leg. This conflicts with the promised “two-token cash” exit in `docs/CONTRACTS.md:318` and `docs/DECISIONS.md:37`.

**Bounded counterexample:** 100 shares back 1,000 token-value units of free cash and no LP positions. Burning 50 shares and reducing/collecting every position produces no position delta; the current concrete release rule therefore pays zero despite a 50% claim on 1,000. With 1,000 cash plus a 1,000-value position, burning 50/100 requires 1,000 total value under the stated pro-rata share claim; reducing 50% of the position supplies only 500 unless the 500 cash share is also paid. The remaining 50 shares would otherwise be left with 1,500 assets (30/share versus 20/share before exit).

**Minimal corrective rule:** in the same atomic bounded path, compute each two-token cash/claim entitlement from the pre-exit total-share denominator, subtract only explicitly enumerated liabilities/reserves/settlement obligations under one fixed rounding policy, and transfer that cash entitlement along with actual proceeds from every recorded position’s proportional liquidity/attributed-fee reduction. Specify what a claim not collectable through the selected core path does (atomic failure/unavailable exit, not silent exclusion). For the last shareholder, require every position reduced/collected, all liabilities settled, and all residual cash/claims resolved before burning succeeds. Keep the pre-build K/gas gate as an honest gate, not an unrestricted-availability claim.

### SR-03 — Signed `BalanceDelta` markout: **RESOLVED at formula/spec level**

The new rule names signed `d_i` from the pool’s perspective: positive sends/pays, negative receives; `received=max(-d,0)`, `paid=max(d,0)`, and markout is value received minus value paid under common later marks after token-decimal conversion. It is expressly diagnostic-only, not NAV/fee accounting, and warns against subtracting the same price movement twice. `MATH.md:358–368`, `docs/CONTRACTS.md:48`, `REQUIREMENTS.md:81`, and `docs/EVALUATION.md:82,87` agree.

Independent arithmetic check: `(d0,d1)=(+2,-1)` at marks `(3,8)` gives `8−6=+2` quote; `(-1,+2)` at `(10,4)` gives `10−8=+2`. With token decimals `(18,6)`, quote decimals 6, the corresponding whole-token examples produce `+2,000,000` quote atomic units; adverse-direction checks give `−2,000,000`. This verifies the written arithmetic and unit orientation only, not the selected pinned hook’s actual callback values or a live mark source. Mark identity/time and current external price/oracle remain separate evidence inputs.

### SR-04 — Synthetic passive basket, NAV/share and HWM: **NOT RESOLVED — blocker**

The choice of a separate two-token passive basket and synthetic benchmark shares is now explicit; actual vault supply is not used to scale a per-share index. Deposit/withdraw flows use valid contemporaneous marks, separate fields, unavailable-not-zero handling, HWM/reset language, and `rho=0` as the provisional base. See `PRD.md:123–130`, `MATH.md:287–305,315–356`, and `docs/DECISIONS.md:65–71`.

**Blocker 1 — the `passiveBenchmarkNAV` definition has the wrong dimensional formula.** `MATH.md:292–297` calls `passiveBenchmarkNAV` a total value in quote atomic units but defines it as `passiveBasketValue / passiveBenchmarkShares`, which has quote-per-benchmark-share units. The same section correctly uses that quotient for `passiveBenchmarkNAVPerShare`; `:301` calls NAV total value and per-share value separate, while `docs/CONTRACTS.md:46–47` and `docs/EVALUATION.md:86` promise distinct total/per-share fields. Minimal repair: `passiveBenchmarkNAV = passiveBasketValue` in common-quote atomic units; `passiveBenchmarkNAVPerShare = passiveBasketValue / passiveBenchmarkShares` in quote atomic units per synthetic share. Do not reuse the quotient for both.

**Blocker 2 — inception does not bind the two per-share scales.** `MATH.md:299` permits any positive initial synthetic share count, then `:303,332` compares actual NAV/share with benchmark NAV/share for hurdle/HWM logic. Those per-share amounts are not comparable absent a common initial scale. Example, unchanged identical $100 actual assets and basket: 100 actual shares give $1/actual-share; 200 benchmark shares give $0.50/benchmark-share. With HWM=$0.50 and `rho=0.2`, the written fee rule can report `d=0.2*(1−0.5)/1=0.10` despite no performance difference. `rho=0` prevents an initial fee in the current base but does not resolve the future enabled accounting contract.

**Minimal corrective rule:** at one accepted inception, explicitly set the synthetic share scale so actual NAV/share and benchmark NAV/share are equal (or compare separately defined return indices normalized to the same inception value), record the common inception/flow version, and preserve it through synthetic-flow issuance/redemption. Missing/stale/nonpositive/incompatible marks stay unavailable and block comparator-dependent crystallization. Keep `rho=0` as the present default; do not present it as fixing a malformed future comparator.

### SR-05 — Missing reveals, full-roster weights and re-entry: **RESOLVED as a spec; implementation evidence remains future work**

The exact rule is now consistent in `PRD.md:41`, `MATH.md:161–190`, `docs/CONTRACTS.md:263,269–271`, `ARCHITECTURE.md:148`, `docs/DECISIONS.md:55–63`, and `REQUIREMENTS.md:35–36`: snapshot ordered full-roster positive `P_i` whose sum is one; missing/invalid has `score=null` and stored `P_j` unchanged; `S=∅` means no q/application/scored epoch; otherwise aggregation normalizes only valid stored weights by `W_S=Σ_{i∈S}P_i`. Only valid members update using the stated `B_i`, then are normalized back to total `W_S`; missing entries are not indirectly renormalized. Thus full-roster mass remains one. For one valid curator, current aggregation influence is 1 but stored influence remains its `P_i` after the update; successive absence is unchanged and re-entry starts from that stored value. Two-valid equal-prior Alice/Bob fixture remains unchanged.

The prose includes 0/1/2-valid and re-entry vectors (`MATH.md:188–190`), and `TESTING.md:60` explicitly calls the implementation vectors planned rather than executed. That is not a semantic blocker for this unbuilt spec snapshot; it is a pre-build test gate. Do not claim the existing math helper or the legacy helper test suite exercised these cohort rules.

### SR-06 — Allocation units, exact bounded fit and inventory: **PARTIALLY RESOLVED; remaining range/rounding contract is a blocker**

The previous raw cross-decimal addition defect is materially repaired. `docs/ALLOCATION.md:56–77` defines per-leg `quoteAtomic` conversion using base/quote decimals, quote whole-token price and mark scale; requires full-precision checked `mulDiv`/down; converts both probe and inventory legs before adding; and treats invalid scale/zero rounded probe as infeasible. A dimensional example was checked: one 18-decimal ETH at $2,000 with 6-decimal USD quote gives 2,000,000,000 quote atoms; 10 six-decimal USDC at $1 gives 10,000,000 quote atoms. This is not a claim of deployed contract behavior.

The actual rebalance inventory source is also much clearer: `docs/ALLOCATION.md:79–81,107,149,155–158` calls for atomic reduce/collect of replaced positions, actual free cash and attributable claims, named liabilities/obligations/reserves/dust, no double-count of retained positions and freed cash, and residual cash retained for shares. The design does not infer LP/token quantities from q alone; `a=qbar` means reference-capital target, not liquidity units (`:33–39`).

**Blocker — exact position bounds, probe and integer feasibility path are not frozen.** The grid has finite interior cuts but unbounded tail-bin definitions; `docs/ALLOCATION.md:24–31` says the upper tail is “capped by selected valid aligned boundary,” without selecting the boundary rule. It does not define exact per-bin `lower/upper` bounds/salt derivation or what range-width ceil/clamp/reclamp does at `tickSpacing` and MIN/MAX edges. Its sizing formula `L*_k(P_k)` at `:85–91` leaves probe amount `P_k`/probe scale operationally unspecified; its fit at `:95–105` requests the largest global `λ` but allows fixed-iteration binary search without specifying the final discrete maximality/precision contract. `a_k` is WAD-scaled in other docs, while the exact divide-by-WAD/order for integer `L*` is only described generically as “scale preservation.” The exact token requirements still must be computed from selected bounds and actual integer liquidity—not estimated from probabilities.

A source scan of the exact frozen core found no `observed_step_size_ceil_reclamping` identifier or equivalent named rule. The text does define `ref=floor_to_spacing(openTick,s)` and `h=m*s` (`MATH.md:39–53`, `docs/ALLOCATION.md:20–31`), so the interior cuts align when valid, but that does not determine tail endpoint clamping, nonempty ranges, or post-rounding reclamp. A WAD-positive q row is not zero target mass; if discrete flooring makes a positive row’s realized `L_k=0` (or `λ=0`), the spec must not turn that into an apparently successful zero-liquidity allocation.

**Minimal corrective rule:** freeze the finite endpoint selection and exact inward `tickSpacing` alignment/clamp/reclamp algorithm for every bin; bind a unique, domain-separated per-epoch/per-bin position salt and exact `(owner,lower,upper,salt)` set; define probe inputs/scales and the WAD/full-precision formula precisely; compute each `L_k=floor(λL*_k)` and actual `A0(λ),A1(λ)` from the selected pinned amount routine. Specify deterministic exact discrete maximal-feasible `λ` (or a named conservative precision/error bound plus final under-budget check), reserve treatment, and resulting `ΣL_k`/per-row audit outputs. If any positive target cannot produce a supported nonzero position under those rules, explicitly return `INFEASIBLE`/the configured previous-passive branch and leave q/ledger/observation origin unchanged; distinguish that from numeric target mass zero. `docs/ALLOCATION.md:105,115,155–162` already rejects over-budget results and q-only inference; this closes the remaining executable gaps rather than demanding optimal economics.

## Disposition summary and scope notes

| Finding | Stage-2 disposition |
|---|---|
| SR-01 | Main timing/cohort defect resolved. Bind close-cap derivation and positive-duration admission at activation as stated above. |
| SR-02 | Blocker: specify payment of proportional free cash/claims and last-shareholder reconciliation, not position reductions alone. |
| SR-03 | Resolved as signed arithmetic/unit/diagnostic semantics; live/pinned adapter evidence is not claimed. |
| SR-04 | Blocker: fix total-NAV units and equal-scale inception comparison before any nonzero fee policy. |
| SR-05 | Resolved as deterministic semantics; 0/1/2/missing/re-entry implementation tests remain future gates and are disclosed as such. |
| SR-06 | Blocker: decimal/inventory/accounting repair is present, but exact bounds, per-position identity, probes and discrete fit/reclamp semantics remain underspecified. |

The required core selection remains coherent where frozen: exactly two-token accounting shares, explicitly **not** ERC-4626; standard static-fee positions and minimal `afterSwap` observation; direct router-owned PoolManager positions, with PositionManager/SDK/API not forced onto the core path. No specific current external price/oracle is selected; provisional `rho=0`, null/unavailable for stale or missing marks, and no actual-chain/default price assertion are appropriate. No named dead ADR or `ACTIVENESS_TIME_ORDER` reference is present in the reviewed core. The manifest deliberately excludes README/PROPOSAL/repository citation sources; no separate citation-harness defect is used to reach this verdict.

**Explicitly unresolved pack caveats (nonblocking by themselves for this scoped spec verdict):** no contract is built or compiled and no position/exit atomicity or worst-case-gas result exists; actual fee/claim attribution still requires the pinned direct-core integration; no live/current price feed, target-chain feed readiness or external mark is selected; Reactive, Chainlink, hosted API/keys and other auxiliary services remain conditional/unintegrated, and their current ABI/admission/support cannot be inferred; the documented source/dependency license and rights gates are not legal clearance. Synthetic fixtures are examples, not actual price, pool, deployment, transaction, return, or performance evidence.

This scoped verdict requests specification changes only. It is not a security audit, source-code acceptance, integration or deployment approval, economic-outperformance finding, prize acceptance, or submission status.
