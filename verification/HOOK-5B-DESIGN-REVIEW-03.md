# HOOK-5B Independent Exit Architecture Design Re-review 03

## Verdict: FAIL — one IMPORTANT residue-unit gap remains

The Repair 02 exact-proportional comparator policy closes prior F5 and the broader F15 nonzero-burn/nonzero-remainder control. Prior F1–F4 remain closed, and the Router/Hook/Vault execution architecture is coherent at design level. However, the design redefines the existing HOOK-5A `actualRemainderTotal` from a scaled quoteAtomic-times-actual-share deposit residue into a quoteAtomic withdrawal residue and then adds those incompatible units. That is not an implementation-ready accounting contract.

**Findings: 0 CRITICAL, 1 IMPORTANT.** This is a design-only review. It is not production, security, user-funds availability, deployment, economic, publication, or submission approval. Production exit remains `NOT_IMPLEMENTED`.

## Reviewed basis and integrity

Reviewed `verification/HOOK-5B-DESIGN.md` with SHA-256 recomputed before review as exactly:

```text
540200255bf6bf5e34b63cd06c6c05eb3b0a5a98abbb131ec9cb5a8a13eb94ca
```

The same hash was recomputed after this report was written; the reviewed design did not change.

Also reviewed:

- prior FAIL reviews `HOOK-5B-DESIGN-REVIEW.md` and `HOOK-5B-DESIGN-REVIEW-02.md`;
- Repair 01 and Repair 02 receipts;
- binding `MATH.md` §6.2, §6.4, and §6.5, `docs/CONTRACTS.md` §7.1–7.2, PRD depositor/all-phase-exit requirements, and PLAN §6;
- current `EnsembleVault.sol`, `VaultTypes.sol`, `Inventory.sol`, `ReturnAccounting.sol`, `EnsembleRouter.sol`, `EnsembleHook.sol`, `DirectPositionRegistry.sol`, and test-only `ExitPreflightRouter.sol`;
- HOOK-5A manifest 02 and repaired specification review 02;
- HOOK-5 preflight receipt, manifest, specification review, and quality/security review.

Integrity checks:

- HOOK-5A manifest 02 SHA-256 is `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525`; all **16/16** file hashes matched.
- HOOK-5 preflight manifest SHA-256 is `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`; all **14/14** file hashes matched.
- Current `MATH.md`, `ReturnAccounting.sol`, and `Inventory.sol` hashes match manifest 02 exactly.
- No production source, test source, documentation, manifest, dependency, Git state, network/RPC state, deployment, credential, publication, or submission action was changed or performed. This report is the only written artifact.

## Prior-finding closure

| Prior finding | Re-review result |
|---|---|
| **F1 — comparator lifecycle and re-inception** | **Closed.** No-update, invalid-mark, false/revert, arithmetic, and unrepresentable-flow paths make the inception sticky-unavailable without reverting technical settlement. Later deposits are blocked, unavailable state cannot reactivate, and every full exit writes retirement evidence and clears active basket, supplies, residue totals, active inception hash, and availability before fresh inception. |
| **F2 — owner-removal cash synchronization** | **Closed.** Actual Router cash is authoritative; cached cash never gates exit. Remaining-holder partial and last-holder full `NONE`/empty-rows/hash-zero `K=0` recovery are specified for center and five-range removal/reset, including center increase/reduce and residual-aware legacy removal. Later deposit requires both cash synchronization and comparator availability. |
| **F3 — production `K` and empty inventory** | **Closed.** Production admits only `K=0`, live nonzero center `K=1`, and canonical five-range `K=5`. `K=2..4` stays preflight-only. `NONE` requires empty rows/hash zero; zero-liquidity center is not live `CENTER`; defensive five-range zero rows remain in hashes while core calls are skipped. |
| **F4 — regression baseline** | **Closed for current manifest 02.** The design requires all **190 Forge identities plus every HOOK-5B addition**, with zero missing/unexpected/skipped/duplicate successes, and the full **77-test Python discovery suite**, including the 18 math-fixture tests. The final accepted HOOK-5A manifest controls later deltas. |
| **F5 — zero-burn positive-withdrawal dilution** | **Closed.** Every available positive flow requires `syntheticBurn>0` and `withdrawalRemainder==0`. The F5 vector is rejected before comparator writes, technical settlement still succeeds, all comparator values remain unchanged/quarantined, and repeated tiny withdrawals cannot drain an available basket at constant synthetic supply. |
| **Broader F15 control — nonzero burn with nonzero remainder** | **Closed.** Positive burn alone is insufficient. The F15 vector is rejected before writes, with unchanged quarantined state, sticky deposit blockage, and a distinct nonzero-remainder reason. |

These closures do not cure the separate residue-unit defect below.

## Important finding

### F6. `R'_A = R_A + r_A` mixes quoteAtomic-times-share deposit residue with quoteAtomic withdrawal residue

**Binding HOOK-5A semantics.** Corrected `MATH.md` §6.2 defines both deposit remainders as full-precision scaled numerator residues (`MATH.md:268-270`), and §6.4 incorporates those definitions (`284`):

```text
actualRemainder    = (flowQuoteAtomic * actualSupplyPre) mod actualNavPre
syntheticRemainder = (flowQuoteAtomic * benchmarkSupplyPre) mod benchmarkNavPre
```

Their units are respectively **quoteAtomic times an actual share** and **quoteAtomic times a synthetic benchmark share**, not quoteAtomic. `ReturnAccounting.sol:104-107,115-119` implements exactly those `mulmod` formulas, and `Inventory.recordLater` accumulates them into `actualRemainderTotal` and `syntheticRemainderTotal` (`Inventory.sol:44-54`). Manifest 02 likewise states that both deposit remainder fields are scaled quoteAtomic-times-share residues.

**Conflicting HOOK-5B transition.** The design instead:

- relabels `ComparatorSnapshot.actualRemainderTotal` as “actual quote-atom residue” (`HOOK-5B-DESIGN.md:395-405`);
- repeats that the actual total is quote atoms while only the synthetic total is scaled (`614,686,696`);
- defines `r_A=E-F` in quote atoms and writes `R'_A=R_A+r_A` (`703-715`);
- commits that mixed value on an available partial (`734`), uses it in exact closure (`760-772`), and binds the same formula in tests and selected decisions (`859-862,930`).

A reachable cross-flow example exposes the type error:

```text
Existing corrected HOOK-5A deposit:
  flowQuote=150, actualSupplyPre=100, actualNavPre=160
  actualMint=floor(150*100/160)=93
  actualRemainder=(150*100) mod 160=120
  actualRemainderTotal += 120 quoteAtomic*actualShare

Later HOOK-5B exit, suppose E-F=5:
  r_A=5 quoteAtomic
  design writes R'_A=120+5=125
```

The numeric addition is easy to execute, but `125` has no coherent unit or accounting interpretation. This is not merely a stale comment: it changes the specified active-state write, historical before/after snapshots, retirement evidence, exact-closure predicate, and test oracle. It also treats the actual accumulator asymmetrically even though corrected HOOK-5A gives both deposit accumulators scaled units.

The exact-proportional `Q/S` transition and technical token payout are not themselves diluted by this defect, and `rho=0`; therefore this is **IMPORTANT**, not **CRITICAL**. It still blocks implementation because the retained accounting evidence and closure semantics are dimensionally invalid.

**Required repair.**

1. Preserve `actualRemainderTotal` and `syntheticRemainderTotal` as the corrected HOOK-5A scaled **deposit** residue accumulators. Exits must leave both unchanged, just as Repair 02 already requires for `R_S`.
2. If cumulative actual withdrawal underpayment evidence is required, introduce a separately named field such as `actualWithdrawalResidueTotal` with explicit **quoteAtomic** units and checked accumulation of `r_A`. Otherwise retain `r_A` only as per-exit receipt/event evidence. Do not reuse or redefine `actualRemainderTotal`.
3. Thread the selected separation through `ComparatorSnapshot`, storage transitions, partial writes, retirement records, active clearing, exact-closure conditions, events, errors, and completion gates. If a new cumulative withdrawal field is added, specify its fresh-inception reset and its role in exact closure explicitly.
4. Add a real cross-flow regression: a non-divisible actual deposit producing a nonzero scaled `actualRemainderTotal`, followed by an exact-proportional exit with nonzero `r_A`. Assert that both scaled deposit totals remain unchanged and any separate withdrawal total alone increases by `r_A`. Include rejected-attempt unchanged-state controls, a zero-residue benign control, and full exit after nonzero deposit residue proving `exactClosure=false` while unconditional clearing/re-inception still succeeds.

## Adversarial checks that otherwise pass at design level

| Area | Result |
|---|---|
| **Q, S, F and full-width arithmetic** | `Q` is pre-flow passive quote NAV, `S` synthetic supply, and `F` the common-quote value of actual payout token legs. `FullMath.mulDiv(F,S,Q)` plus `mulmod(F,S,Q)` gives the exact full-width identity without a truncating 256-bit intermediate. Quotient overflow, zero denominator, checked addition/subtraction, and unrepresentable flows fail only the comparator attempt. |
| **F5 / F15 / F10 vectors** | Independent integer evaluation confirmed: F5 `(S=10,Q=100,F=5)` gives burn `0`, remainder `50`, reject; F15 `(10,100,15)` gives burn `1`, remainder `50`, reject despite tentative `85/9`; F10 `(10,100,10)` gives burn `1`, remainder `0`, `Q'=90`, `S'=9`, and exact ratio `10`. |
| **Overflow-scale exact control** | For `F=2^200,S=2^100,Q=2^250`, the product is `2^300` (301 bits), burn is exactly `2^50`, remainder is zero, and exact `Q/S` is preserved. |
| **Token legs and ratio preservation** | `F0<=P0`, `F1<=P1`, `F<=Q`, burn `<=S`, exact token subtraction, and post-basket requote equality prevent underflow and quote-rounding drift. Zero remainder proves `Q'*S=Q*S'`; partial success additionally requires positive post supply/NAV/diagnostic value. Zero flow requires zero token legs and zero burn/remainder. |
| **Rejected attempts and repeated tiny exits** | Rejected attempts leave basket, synthetic supply, and both existing remainder totals unchanged/quarantined, accumulate no rejected withdrawal residue, and make availability sticky-false while technical payout, share burn, cash synchronization, support consumption, and inventory commit settle. The first non-exact tiny exit prevents later available-generation drain or reactivation. |
| **Full exit and last holder** | Every full exit retires and clears active comparator state regardless of update, marks, return, revert, burn, remainder, or closure exactness. Exact closure is historical evidence only. Last-holder `K=0` recovery pays actual residual cash, requires zero supported residuals, and permits generation+1 after ordinary lifecycle gates. |
| **Donations and cash recovery** | Pre-snapshot donations enter free cash; in-flight cross-token donations are not claim revenue; partial donations remain backing; full exit rejects any supported residual with exact retry. Exit-mediated owner-removal synchronization does not use stale cached cash as a technical gate. |
| **Current versus historical evidence** | Mutable five-range current hashes and center residual liquidity are separated from immutable application, allocation, and observation evidence. Legacy removal consumes current residual rows while preserving original hashes. |
| **Self-call / delegatecall authorization** | Manager callback → external Router self-call → linked-library `DELEGATECALL` preserves Router core ownership and storage context. Vault-only entry, pending digest, only-self execution, library `address(this)==operation.router`, and no library storage writes form a coherent boundary. |
| **Size and evidence gates** | Hook 596-byte and Router 3,460-byte margins remain hard compile gates. Linked runtime/address evidence, real pinned-core integration, production gas, fresh specification review, and subsequent quality/security review remain mandatory. |

## Regression and execution boundary

- The design's **190 Forge / 77 Python** baseline matches current HOOK-5A manifest 02. The earlier 188 HOOK-5A and 165 preflight Forge sets are correctly treated as subsets, and HOOK-5B additions are explicit future requirements.
- This was a read-only design review. Forge and Python project suites were **not rerun**; no new execution pass is claimed. The 190/77 values are verified manifest baseline requirements, not fresh test results from this review.
- Independent no-file arithmetic checks produced the F5/F15/F10 and overflow-scale results above. No HOOK-5B production implementation or retained HOOK-5B test exists yet.

## Re-review entry condition

A further design re-review can issue **PASS** only after F6 is repaired with dimensionally separate deposit and withdrawal residue semantics and the cross-flow tests are added, while preserving the closed F1–F5/F15 behavior. Any design PASS remains distinct from implementation, production security, deployment, user-funds availability, economic approval, publication, and submission. Production exit remains `NOT_IMPLEMENTED`.
