# HOOK-5B Independent Design Acceptance Re-review 04

## Verdict: PASS — Repair 03 is accepted as an implementation-ready design

**Findings: 0 CRITICAL, 0 IMPORTANT, and no new design gaps.** Prior F1–F6 are closed, the broader F15 control and F10 exact-proportional control remain intact, and the Repair 03 unit separation is coherent across state, receipts, events, retirement evidence, closure rules, and tests.

This is a **design PASS only**. It authorizes proceeding to the specified implementation and verification gates; it is not production, security, user-funds availability, deployment, economic, publication, or submission approval. Production exit remains **`NOT_IMPLEMENTED`**.

## Reviewed basis and integrity

Reviewed `verification/HOOK-5B-DESIGN.md` with SHA-256 recomputed before review as exactly:

```text
90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4
```

Post-report design SHA-256:

```text
90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4
```

Also reviewed:

- all prior FAIL reviews `HOOK-5B-DESIGN-REVIEW.md`, `-02.md`, and `-03.md`;
- Repair 01, Repair 02, and Repair 03 receipts;
- binding `MATH.md` §6.2, §6.4, and §6.5, `docs/CONTRACTS.md` §7.1–7.2, PRD §3.2/§4, and PLAN §6;
- accepted `HOOK-5A-ACCEPTANCE.md` and `HOOK-5A-REVIEW-MANIFEST-02.json`;
- current `EnsembleVault.sol`, `VaultTypes.sol`, `Inventory.sol`, `ReturnAccounting.sol`, `EnsembleRouter.sol`, `EnsembleHook.sol`, and `DirectPositionRegistry.sol`;
- the HOOK-5 preflight receipt, manifest, specification PASS, and quality/security APPROVED evidence.

Integrity and baseline checks:

- HOOK-5A manifest 02 SHA-256 is `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525`; all **16/16** file hashes matched.
- HOOK-5 preflight manifest SHA-256 is `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`; all **14/14** file hashes matched.
- The accepted HOOK-5A manifest contains **190 declared, 190 actual, and 190 unique** successful Forge identities and **77** full Python discovery tests. These are accepted baseline requirements, not fresh test execution from this design review.
- No production source, test source, binding documentation, manifest, dependency, Git state, network/RPC state, deployment, credential, publication, or submission action was changed or performed. This report is the only written artifact.

## Prior-finding closure

| Finding | Re-review result |
|---|---|
| **F1 — comparator lifecycle and re-inception** | **Closed.** Every partial exit has an explicit comparator outcome. No-update, invalid-mark, arithmetic, false/revert, and unrepresentable-flow paths quarantine without reverting technical settlement; later same-generation deposits are blocked. Every full exit writes typed retirement evidence and unconditionally clears active basket, synthetic supply, both deposit accumulators, active inception hash, and availability. Fresh generation+1 inception is fully specified (§2.9, §5.4, §7.5, §10.3–10.5). |
| **F2 — owner-removal cash synchronization** | **Closed.** Actual Router balances are authoritative and cached cash never gates exit. Remaining-holder partial and last-holder full `K=0` recovery are defined for center and five-range removal/reset, including center increase/reduce and current-row legacy removal. Later deposit requires both cash synchronization and comparator availability (§2.4, §5.5, §10.5–10.6). |
| **F3 — production `K` and empty inventory** | **Closed.** Production admits only `K=0`, live nonzero center `K=1`, and canonical five-range `K=5`. `K=2..4` stays preflight-only. `NONE` requires empty rows/hash zero and no live inventory; a zero-liquidity center uses `NONE`; defensive five-range zero rows remain in hashes while core calls are skipped (§1, §5.1, §11–§13). |
| **F4 — regression baseline** | **Closed.** The design requires all **190 Forge identities plus every HOOK-5B addition**, with zero missing/unexpected/skipped/duplicate successes, and the full **77-test Python discovery suite**, including the 18 math-fixture tests. The final accepted HOOK-5A manifest controls later deltas (§11.3, §14 gate 5). |
| **F5 — zero-burn positive-withdrawal dilution** | **Closed.** Every available positive flow requires `syntheticBurn>0` and zero `syntheticWithdrawalRemainder`. The F5 vector `(S=10,Q=100,F=5)` evaluates to burn 0/remainder 50, rejects before writes, retains typed evidence, quarantines, and still settles technically. Repeated tiny exits cannot drain an available basket at constant synthetic supply. |
| **F6 — deposit/withdrawal residue unit mixing** | **Closed.** Both existing remainder totals remain scaled deposit-only accumulators. No exit adds either per-exit withdrawal value to them, no cumulative withdrawal total exists, and full-exit historical snapshots precede active clearing. Cross-flow, multi-mark, rejected-residue, overflow, zero-flow, closure, and re-inception tests are explicit. |
| **Broader F15 — nonzero burn with nonzero remainder** | **Closed.** Positive burn alone is insufficient. `(S=10,Q=100,F=15)` evaluates to burn 1/remainder 50 and rejects with `EVALUATED` plus `transitionApplied=false`, unchanged quarantined state, and technical payout success. |
| **F10 exact-proportional control** | **Preserved.** `(S=10,Q=100,F=10)` evaluates to burn 1/remainder 0, `Q'=90`, `S'=9`, and exact `Q/S=10`; token-leg and post-basket-requote checks remain mandatory. |

## Repair 03 unit-separation acceptance

### Deposit accumulators

`actualRemainderTotal` and `syntheticRemainderTotal` retain the corrected HOOK-5A definitions from `MATH.md` §6.2/§6.4 and `ReturnAccounting.sol`:

```text
actualRemainderTotal:    quoteAtomic * actualShare,       DEPOSIT ONLY
syntheticRemainderTotal: quoteAtomic * syntheticShare,    DEPOSIT ONLY
```

The design consistently requires:

- `Inventory.recordLater` alone adds the current deposit's scaled numerator residues with checked arithmetic;
- every comparator attempt and every partial exit—applied, evaluated-rejected, `UNAVAILABLE`, or `NOT_REQUESTED`—leaves both totals byte-for-byte unchanged;
- an applied partial writes only the exact passive token legs and synthetic supply;
- a rejected attempt writes neither a tentative basket/supply transition nor any residue total;
- a full exit first preserves typed before/after-attempt retirement snapshots, then clears both active deposit accumulators;
- fresh inception resets active deposit state without rewriting historical evidence.

The superseded `R'_A`/`R'_S` withdrawal-accumulation formulas and `floor(F/q)` policy are absent.

### Per-exit withdrawal evidence

`ComparatorExitEvidence` correctly separates:

```text
actualWithdrawalResidue       = E-F             quoteAtomic at this exit's mark
syntheticWithdrawalRemainder  = mulmod(F,S,Q)   quoteAtomic * syntheticShare
```

`NOT_REQUESTED`, `UNAVAILABLE`, and `EVALUATED` have distinct meanings. Zero-filled ABI placeholders on the first two paths are explicitly unavailable, not zero-residue claims. `EVALUATED` is independent of `transitionApplied`; evaluated rejections retain their actual values, including nonzero remainder 50 on F5/F15, and the returned `applied` flag must equal `transitionApplied`. Partial evidence is receipt/event-only; full exit stores that exit's evidence in its retirement record. No cross-exit or cross-mark withdrawal accumulator exists.

### Exact-proportional arithmetic and closure

The full-width identity is binding:

```text
F*S = syntheticBurn*Q + syntheticWithdrawalRemainder
```

Zero remainder proves `(Q-F)*S = Q*(S-syntheticBurn)`, hence exact `Q'/S'=Q/S`. Token-leg bounds, `E>=F`, positive burn for positive flow, zero-flow controls, positive partial post-state, and post-basket requote equality prevent underflow, rounded approximations, and quote-conversion drift. `FullMath.mulDiv` plus EVM `mulmod` avoids a truncating 256-bit intermediate; zero denominator and quotient overflow fail only the comparator attempt.

Full exact closure uses independent typed predicates: zero passive legs/supply, full synthetic burn, zero per-exit actual residue, zero scaled synthetic withdrawal remainder, and independently zero `R_A`/`R_S` deposit histories. Nonzero deposit history makes `exactClosure=false`; it never blocks unconditional retirement, active clearing, or fresh inception.

## Adversarial architecture checks

| Area | Result |
|---|---|
| **Cash recovery** | Actual token balances authorize the cash leg. Cached cash is success-only synchronized state, never an exit precondition. Partial `K=0` recovery can synchronize cash while still leaving deposits comparator-blocked; last-holder full recovery pays actual residuals and clears for fresh inception. |
| **`K=0` / `NONE`** | Empty rows and zero hash are mandatory, and any live center/five-range inventory causes rejection. `NONE` cannot omit live principal. |
| **Last holder** | `B=T` burns all residual liquidity, resolves supported claims/obligations, requires zero supported Router token residuals and current inventory, and reaches zero supply only with all technical and outer retirement postconditions successful. |
| **Current versus historical hashes** | Mutable five-range current hashes and center residual liquidity are separate from immutable application, allocation, and observation evidence. Legacy removal consumes current residual rows while preserving original hashes. |
| **Self-call / delegatecall** | Manager callback → external Router self-call → linked-library `DELEGATECALL` preserves Router core ownership and storage context. Vault-only entry, complete pending digest, only-self execution, library `address(this)==operation.router`, and no library storage writes form a coherent authorization boundary. |
| **Claims / obligations / support IDs** | Descriptors are bounded, typed, unique, versioned, and persistently consumed only after Router success. Exact returned and measured token deltas reject lying, short, overpaying, and wrong-token claims. Clear/re-add replay is closed; obligations are paid separately and exactly once. |
| **Donations** | Pre-snapshot donations enter free cash; in-flight cross-token donations are not claim revenue; partial donations remain separately reported backing; full exit rejects any supported residual with an exact retry path. |
| **Dust and zero rows** | Dust partials collect attributable fees without a zero-delta burn and leave liquidity/current row hash unchanged. Canonical five-range zero rows are retained but their empty-position core calls are skipped. |
| **Residual accounting** | One core take equals collected fees plus reduction principal. Expected partial backing equals unredeemed fees plus net-cash residue; actual shortfalls revert and excess is donation evidence. Combined per-token min-out applies to actual payout. |
| **Size and gas** | Hook 596-byte and Router 3,460-byte margins remain hard compile gates, not assumptions. Production gas is measured around `vault.exit` for `K=0/1/5` only, with linked runtime/address evidence and separate normal/gas-report contexts. |
| **Fee/HWM boundary** | `rho=0`; no fee mint, crystallization, HWM mutation, TWR-driven second supply transition, or benchmark-derived profit claim is introduced. |

Authenticated economic marks remain a separate production gate already identified by HOOK-5A acceptance. Shape/freshness checks are not economic authentication, and this design PASS does not convert them into an oracle/security approval.

## Implementation-ready test acceptance

The RED/GREEN matrix covers the required behaviors with real pinned-core state, rollback snapshots, and valid retries:

- **Cross-flow:** initial actual `(150,100,160)` gives mint 93/residue 120; synthetic `(150,70,110)` gives mint 95/residue 50. Exact partial withdrawal leaves 120/50 unchanged. Later `(170,120,210)` and `(170,90,140)` deposits give mint/residue 97/30 and 109/40, continuing totals to 150/90. A later evaluated rejection leaves 150/90 unchanged; full exit preserves historical 150/90, records `exactClosure=false`, clears active values, and permits generation+1.
- **Multiple marks:** two available exact-proportional partials retain independent mark-bound actual residues and create no cumulative actual or synthetic withdrawal total.
- **Rejected residue:** F5 and F15 return `EVALUATED` with `transitionApplied=false` and actual remainder 50; no numeric value is collapsed to zero or accumulated. On repeated tiny exits, the first rejection quarantines; later requests against the already unavailable generation follow the specified pre-evaluation/`UNAVAILABLE` rule and cannot reactivate or mutate it.
- **Unavailable evidence:** invalid marks, zero denominator, quotient overflow, false/revert, and other pre-evaluation failures produce `UNAVAILABLE`, no numeric residue event, unchanged quarantine, and successful technical settlement.
- **Full exit:** no-update, invalid-mark, false/revert, evaluated closure failure, nonzero deposit history, and exact-closure paths all write retirement evidence and clear active state; fresh inception is tested for each applicable path.
- **Full-width control:** `F=2^200,S=2^100,Q=2^250` has a 301-bit product, burn `2^50`, remainder zero, and exact ratio preservation.
- **Regression/invariants:** repeated partials, owner-removal recovery, deposits after exact exits, current/historical hashes, donations, dust, support replay, runtime size, production gas, and the 190/77 baseline remain mandatory.

## Independent checks performed

- Recomputed the exact design hash and all **30/30** HOOK-5A/preflight manifest file hashes locally.
- Programmatically confirmed the 190 unique Forge identities and 77 Python baseline declarations.
- Independently evaluated F5/F15/F10, the 301-bit full-width control, all four deposit vectors, and the 150/90 continued totals with arbitrary-precision integer arithmetic.
- Checked required evidence types, formulas, test names, balanced code fences, and absence of the superseded accumulation formulas.
- Read the current Vault/Inventory/ReturnAccounting and Router/Hook/registry source to validate integration assumptions against the accepted architecture.

Forge and Python project suites were **not rerun** for this documentation-only design review; no new execution pass is claimed. No HOOK-5B production implementation or retained HOOK-5B test exists yet.

## Acceptance boundary and next gates

Repair 03 is accepted for implementation design. Implementation must preserve the exact file/type ownership and complete every §11–§14 gate on the exact production bytes: real pinned-core integration, full rollback/retry evidence, the complete comparator and cross-flow matrix, owner-removal recovery, 190/77 regression plus all new identities, runtime-size and linked-library checks, production-path gas, fresh specification review, and then fresh quality/security review. Actual token/pool/mark-authentication/deployment/core-limit gates remain separate.

Until those gates pass, production exit remains **`NOT_IMPLEMENTED`**, with no deployment, safety, availability, economic, publication, or submission claim.
