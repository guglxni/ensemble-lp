# HOOK-5B Design Repair 03 Receipt

**Status: DESIGN ONLY. Production exit remains `NOT_IMPLEMENTED`. Fresh independent design re-review is required before implementation.**

This receipt maps `verification/HOOK-5B-DESIGN-REVIEW-03.md` F6 to the repaired `verification/HOOK-5B-DESIGN.md`. It is not a design PASS, production approval, user-funds availability approval, deployment approval, or economic/security approval.

Reviewed design SHA-256:

```text
540200255bf6bf5e34b63cd06c6c05eb3b0a5a98abbb131ec9cb5a8a13eb94ca
```

Repaired design SHA-256:

```text
90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4
```

## Reviewed basis

- `verification/HOOK-5B-DESIGN-REVIEW-03.md`, including F6's scaled-unit defect, cross-flow example, and re-review entry condition.
- Prior Repair 01/02 design receipts and reviews, including the closed F1–F5 and broader F15 controls.
- Corrected `MATH.md` §6.2/§6.4 and current `ReturnAccounting.sol`/`Inventory.sol`: both existing remainder fields are full-precision scaled **deposit** numerator residues.
- `verification/HOOK-5A-REVIEW-MANIFEST-02.json` for the current **190 Forge identities / 77 full Python discovery tests** baseline. The final accepted HOOK-5A manifest controls any later accepted delta.

## F6 — Deposit accumulators and withdrawal residues had incompatible units

**Resolved by preserving both existing fields exclusively as scaled deposit accumulators and removing every withdrawal-residue addition to them. No cumulative withdrawal-residue field was introduced.**

### 1. Existing HOOK-5A accumulator semantics are preserved

Exact revised sections:

- **§1 item 10 and §2.9:** `actualRemainderTotal` is exclusively a quoteAtomic-times-actual-share deposit accumulator; `syntheticRemainderTotal` is exclusively a quoteAtomic-times-synthetic-share deposit accumulator. Every comparator attempt and every partial exit leaves both byte-for-byte unchanged, whether the transition is applied, evaluated and rejected, unavailable, or not requested.
- **§4.5 `ComparatorSnapshot` and `Inventory.recordLater` contract:** both fields are labelled `DEPOSIT ONLY` with their distinct scaled units. `Inventory.recordLater` is the only operation that adds to them, using only the current deposit's `DepositEvidence.actualRemainder` and `.syntheticRemainder`.
- **§10.1–10.3:** `R_A` and `R_S` retain the corrected HOOK-5A definitions. The former `R'_A=R_A+r_A` and all `R'_A`/`R'_S` withdrawal-accumulation formulas are removed. An applied exact-proportional partial writes only passive token legs and synthetic supply; it writes neither deposit accumulator. Rejected attempts also leave both unchanged.
- **§10.5–10.6:** a subsequent valid deposit alone continues each accumulator with that deposit's own full-precision scaled residue and checked addition. No withdrawal term participates.
- **§7.5, §8, and §10.4:** full exit first preserves historical before/after-attempt snapshots with their scaled deposit units, then clears the two active deposit accumulators to zero. Fresh inception resets active deposit state only; historical retirement and per-exit evidence remain typed.

### 2. Withdrawal evidence is per-exit, mark-bound, and never cumulative

Exact revised sections:

- **§4.5 `ComparatorExitEvidence`:** each exit carries `actualEntitlementQuote E`, `actualWithdrawalQuote F`, `actualWithdrawalResidue=E-F`, `syntheticBurn`, and `syntheticWithdrawalRemainder`, plus the complete `CommonMark`. `actualWithdrawalResidue` is quoteAtomic at that exit's mark; `syntheticWithdrawalRemainder` is quoteAtomic-times-synthetic-share. These are different units and are never added to each other, to a deposit accumulator, or across exits/marks.
- **Explicit optional evidence:** `ComparatorEvaluationStatus` is `NOT_REQUESTED` when no update was requested, `UNAVAILABLE` when a requested calculation cannot be completely evaluated, and `EVALUATED` when all marked values are available. `transitionApplied` is independent of evaluation and must equal the returned `applied` flag. Numeric fields for `NOT_REQUESTED`/`UNAVAILABLE` are unavailable zero-filled ABI placeholders, not zero-residue claims.
- **Evaluated rejection:** zero-burn, nonzero-synthetic-remainder, token-leg-bound, requote, and closure rejections retain `EVALUATED` evidence with `transitionApplied=false` and the actual computed values. In particular, the F5/F15 synthetic remainder is emitted as 50, never collapsed to zero. An applied exact partial requires `syntheticWithdrawalRemainder==0`.
- **No new total:** there is no `actualWithdrawalResidueTotal`, cumulative synthetic withdrawal remainder, or other cross-exit/cross-mark withdrawal accumulator. Partial evidence exists only in receipts/events; full exit additionally stores that exit's evidence in its generation retirement record.
- **§10.2 formulas:** `actualWithdrawalResidue=E-F` and `syntheticWithdrawalRemainder=mulmod(F,S,Q)` are per-exit evidence only. The full-width identity `F*S=syntheticBurn*Q+syntheticWithdrawalRemainder` and exact-proportional `Q/S` policy are unchanged.

### 3. Receipts, events, calls, quarantine, retirement, and closure are consistent

Exact revised sections:

- **§4.5:** `VaultExitReceipt` contains `ComparatorExitEvidence`; `ComparatorRetirementRecord` contains per-exit `withdrawalEvidence`; `applyComparatorExit` returns `(bool applied, ComparatorExitEvidence memory evidence)`. Partial closure flags are false, and full receipt/retirement closure flags agree.
- **§6 steps 14–15:** the isolated attempt never writes either deposit accumulator. Fully calculated rejections return evaluated evidence; pre-evaluation failures return or normalize to unavailable. `ComparatorWithdrawalEvaluated` carries the complete mark and typed values for applied and evaluated-rejected attempts. `NOT_REQUESTED` and `UNAVAILABLE` paths emit no numeric withdrawal-residue event. Exact-withdrawal, availability, quarantine, and retirement events carry unchanged deposit accumulators and explicit application/evaluation status.
- **§7.5 and §8:** full postconditions and the storage table distinguish active deposit-accumulator clearing from historical scaled snapshots and per-exit withdrawal evidence. No cumulative withdrawal storage exists.
- **§9:** comparator errors distinguish pre-evaluation unavailable evidence from evaluated rejection, preserve technical settlement and unchanged quarantine state, and forbid emitting rejected tentative state as applied.
- **§10.4 exact closure:** independent predicates require zero quoteAtomic `actualWithdrawalResidue` at this mark, zero quoteAtomic-times-synthetic-share `syntheticWithdrawalRemainder`, zero `R_A` quoteAtomic-times-actual-share deposit history, and zero `R_S` quoteAtomic-times-synthetic-share deposit history, in addition to exact basket/supply closure. They are never summed. Any nonzero deposit history makes `exactClosure=false` while unconditional retirement, active clearing, and fresh inception still succeed.
- **§13 items 2–3 and §14 gate 3:** the selected decisions and completion gate require the same unit separation, evidence statuses, non-cumulative rule, cross-flow sequence, closure controls, and full-exit historical preservation.

## Binding cross-flow and boundary tests

Exact revised sections:

- **§11.2 `test_crossFlowDepositAccumulatorsIgnoreWithdrawalResidues`:** binds non-divisible actual deposit `(flowQuote=150,supplyPre=100,navPre=160)` to mint 93 and `R_A=120` quoteAtomic-times-actual-share, and independent synthetic deposit `(150,70,110)` to mint 95 and `R_S=50` quoteAtomic-times-synthetic-share. An exact partial with `actualWithdrawalResidue>0` leaves 120/50 unchanged. A later valid common-flow-170 deposit produces actual mint 97/residue 30 and synthetic mint 109/residue 40, continuing totals to exactly 150/90 with deposit units only. A later evaluated nonzero-synthetic-remainder rejection leaves 150/90 unchanged. Full exit preserves historical 150/90, records `exactClosure=false`, clears active values, and permits generation+1.
- **§11.2 `test_perExitWithdrawalEvidenceIsMarkBoundAndNeverCumulative`:** two available exact partials at different valid marks retain independent per-exit quote residues and never create a sum or cumulative withdrawal field.
- **§11.2 `test_crossFlowOverflowZeroFlowAndZeroResidueControls`:** covers deposit products above 256 bits, independent integer oracles, `E=F`, zero flow, pre-evaluation quotient overflow/zero denominator, unchanged quarantine, and explicit evidence availability.
- **§11.2 F5/F15/F10 and full-width tests:** preserve `(burn,remainder)=(0,50)`, `(1,50)`, and `(1,0)` for `F=5/15/10` at `S=10,Q=100`; evaluated rejection emits the actual nonzero value. The `F=2^200,S=2^100,Q=2^250` control retains a 301-bit product, burn `2^50`, remainder zero, exact ratio preservation, and unchanged deposit accumulators.
- **§11.1–11.3 and §12.2:** repeated partials, owner-removal recovery, full retirement/re-inception, invariants/fuzzing, and gas coverage now assert unchanged-by-exit deposit accumulators, deposit-only continuation, mark-bound evidence, multiple marks, zero flow, overflow, and nonzero-deposit-history closure failure.

## Preserved closed behavior and regression boundary

- Repair 02's F5/F15 exact-proportional policy remains: positive available flow requires positive synthetic burn and zero synthetic withdrawal remainder; zero flow requires zero token legs/burn/synthetic remainder; rejected attempts quarantine without technical-settlement rollback or passive-basket dilution.
- Repair 01's F1–F4 behavior remains: sticky comparator lifecycle and fresh inception, exit-mediated actual-cash recovery, production `K=0`/live-center `K=1`/canonical `K=5`, `NONE` empty rows/hash zero, authorization boundaries, and current-versus-historical hashes are unchanged.
- The introduction, §11.3, and §14 gate 5 retain all **190 current HOOK-5A manifest-02 Forge identities plus every future HOOK-5B identity**, with zero missing/unexpected/skipped/duplicate successes, and the full **77-test Python discovery suite**, including the 18 math-fixture tests. The final accepted HOOK-5A manifest controls later deltas.

## Scope and verification

- Modified only `verification/HOOK-5B-DESIGN.md` and created this receipt.
- Did not edit `MATH.md`, production source, test source, manifests, demo artifacts, or any review.
- No Git, network/RPC, deployment, credential, publication, or submission action occurred.
- Forge/Python project suites were not rerun because this was a documentation-only repair. The 190/77 values are the current manifest-02 regression baseline, not new execution evidence from this repair.
- Local document checks passed: forbidden `R'_A`/`R'_S`, `r_A`, and accumulation markers are absent; required Repair 03 structs, formulas, evidence statuses, cross-flow tests, baseline, and re-review markers are present; code fences are balanced.
- Local integer oracles confirmed both initial deposit vectors, both later-deposit vectors, the 150/90 continued totals, F5/F15/F10 quotients and remainders, and the 301-bit full-width withdrawal identity. The repaired design SHA-256 above was computed with `sha256sum` after these checks.

The repaired design remains `NOT_IMPLEMENTED` and requires fresh independent design re-review. Subsequent implementation still requires the specification and quality/security gates in §14; this receipt makes no production safety, deployment, availability, economic, publication, or submission claim.
