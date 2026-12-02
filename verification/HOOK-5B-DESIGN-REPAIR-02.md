# HOOK-5B Design Repair 02 Receipt

**Status: DESIGN ONLY. Production exit remains `NOT_IMPLEMENTED`. Fresh independent design re-review is required before implementation.**

This receipt maps `verification/HOOK-5B-DESIGN-REVIEW-02.md` F5 and the broader nonzero-burn/nonzero-withdrawal-remainder control to the repaired `verification/HOOK-5B-DESIGN.md`. It is not a design PASS, production approval, user-funds availability approval, deployment approval, or economic/security approval.

Reviewed design SHA-256:

```text
e6339f492bc85a023ef22841b259e9e13666deb58aaa586f2b321b8d60edd56d
```

Repaired design SHA-256:

```text
540200255bf6bf5e34b63cd06c6c05eb3b0a5a98abbb131ec9cb5a8a13eb94ca
```

## Reviewed basis

- `verification/HOOK-5B-DESIGN-REVIEW-02.md`, including its F5 vector and re-review entry condition.
- Prior `verification/HOOK-5B-DESIGN.md`, Repair 01 receipt, and the closed F1–F4 lifecycle/recovery/regression architecture.
- `verification/HOOK-5A-REVIEW-MANIFEST-02.json` for the current **190 Forge identities / 77 full Python discovery tests** baseline. The final accepted HOOK-5A manifest controls any later accepted delta.

## F5 — Zero-burn positive withdrawal dilution

**Resolved by conservative exact-proportional availability, not by a positive-burn check alone.**

Exact revised sections:

- **Binding arithmetic and units:** §10.1–10.2 define pre-flow `Q`, `S`, and exact external flow `F`; `syntheticBurn=FullMath.mulDiv(F,S,Q)`; scaled `withdrawalRemainder=mulmod(F,S,Q)`; and the full-width identity `F*S=syntheticBurn*Q+withdrawalRemainder`. The remainder has quoteAtomic-times-synthetic-share units. Actual `r_A=E-F` remains a separate actual quote-atom residue.
- **Availability boundary:** §1 item 10, §2.9, §6 step 14, §9, §10.2 conditions 5–7, and §10.3 require every available positive partial flow to have both `syntheticBurn>0` and `withdrawalRemainder==0`. Zero flow requires zero token legs and zero burn/remainder. Exact token-leg bounds, `Q'=Q-F`, `S'=S-burn`, positive post supply/NAV/diagnostic per-share value, and post-basket requote equality remain mandatory.
- **No active dilution:** §10.2 proves zero remainder implies `Q'*S=Q*S'`, hence exact `Q/S` preservation, and forbids ceil or approximate active accounting. §10.2–10.3 keep `R_S` unchanged on success and forbid reduced-basket/unchanged-or-rounded-supply writes and rejected-residue accumulation.
- **Failure isolation and quarantine:** §2.9, §6 steps 14–15, §8, §9, and §10.3 require a rejected attempt to leave basket, supply, both remainder totals, generation, and inception hash byte-for-byte unchanged/quarantined while technical payout, cash synchronization, share burn, support consumption, and residual-inventory commit succeed. Availability becomes sticky false and later same-generation deposits revert `ComparatorUnavailable`.
- **Events:** §6 step 15 and §9 require distinct zero-burn and nonzero-remainder rejection reasons, unchanged quarantine evidence, and a successful `ComparatorExactWithdrawal` event carrying exact flow/burn/zero-remainder and preserved-ratio evidence. No rejected tentative state is reported as applied.
- **F5 vector and test:** §10.3 binds `S=10,Q=100,F=5` to `syntheticBurn=0` and scaled `withdrawalRemainder=50`; tentative `Q'=95,S'=10` is never stored. §11.2 `test_zeroSyntheticBurnWithdrawalQuarantinesWithoutDilution` requires technical payout success, unchanged comparator state, sticky deposit blockage, and no rejected-residue accumulation.
- **Repeated tiny withdrawals:** §10.3 and §11.2 `test_repeatedTinyWithdrawalsCannotDrainAvailableGeneration` require the first non-exact attempt to quarantine without changing comparator values, so repeated technical withdrawals cannot drain passive value at constant synthetic supply.
- **Completion:** §13 items 2–3 and §14 gate 3 make the exact-proportional boundary, quarantine, event, and repeated-tiny-withdrawal behavior mandatory.

## Broader F15 control — Nonzero burn with nonzero remainder

**Resolved.** A nonzero synthetic burn is explicitly insufficient.

Exact revised sections:

- §10.2 condition 6 requires zero `withdrawalRemainder` independently of positive burn; §10.3 rejects either failure before any comparator write.
- §10.3 binds `S=10,Q=100,F=15` to `F*S=150`, `syntheticBurn=1`, and scaled `withdrawalRemainder=50`. The tentative `Q'/S'=85/9=9.444...` (diagnostic floor 9 versus pre-flow 10) is rejected and never stored.
- §11.2 `test_nonzeroBurnWithNonzeroWithdrawalRemainderQuarantines` requires technical settlement, byte-for-byte unchanged/quarantined comparator values, the nonzero-remainder event reason, and later deposit blockage.
- §14 gate 3 independently names this F15 control so a future implementation cannot satisfy the repair merely by rejecting zero burn.

## Exact available control, full retirement, and numeric boundaries

- **Exact control and later deposit:** §10.3 binds `S=10,Q=100,F=10` to burn 1, remainder 0, `Q'=90`, `S'=9`, and preserved NAV/share 10. §10.5 and §11.2 `test_exactProportionalWithdrawalPreservesNavAndAllowsLaterDeposit` require exact token-leg subtraction, actual-residue accumulation, unchanged `R_S`, and a successful later same-generation deposit.
- **Invalid attempt then full exit:** §2.9, §5.4, §7.5, §8, §10.4–10.5, and §11.2 `test_invalidExactProportionalAttemptThenFullExitClearsAndReincepts` preserve unconditional retirement/clearing and fresh generation+1 inception after either invalid partial vector. Exact closure remains historical evidence only.
- **Full closure with residue history:** §10.4 requires full burn, zero scaled withdrawal remainder, zero basket/supply/actual residues, and zero cumulative residues for `exactClosure=true`. Because successful exits preserve `R_S`, preexisting synthetic deposit residue prevents exact closure but never prevents unconditional full-exit clearing.
- **Full-width and leg-bound tests:** §11.2 `test_comparatorFullWidthMulDivMulModAndTokenLegBounds` uses `F=2^200,S=2^100,Q=2^250`, with `F*S=2^300`, burn `2^50`, remainder 0, and preserved `Q/S`. It also requires independent `F0=P0+1`/`F1=P1+1` failures, quotient-overflow and zero-denominator failure isolation, and a fresh-generation valid control. §11.3 fuzzes the full-width identity, exact-ratio conservation, leg bounds, and residue separation.

## Regression rebase

The introduction, §11.3, and §14 gate 5 now require all **190 current HOOK-5A manifest-02 Forge identities plus every future HOOK-5B identity**, with zero missing/unexpected/skipped/duplicate successes, and the full **77-test Python discovery suite**, including the 18 math-fixture tests. The earlier 188 HOOK-5A and 165 preflight Forge sets are subsets only. The final accepted HOOK-5A manifest controls and any accepted identity/count or integration-assumption delta must be rebased before HOOK-5B acceptance.

## Scope and verification

- Modified only `verification/HOOK-5B-DESIGN.md` and created this receipt.
- Did not edit `MATH.md`, production source, test source, manifests, demo artifacts, or any review.
- No Git, network/RPC, deployment, credential, publication, or submission action occurred.
- Forge/Python project suites were not rerun because this was a documentation-only repair. The 190/77 values are the current manifest-02 regression baseline, not new execution evidence from this repair.
- A local full-width Python arithmetic cross-check confirmed the F5/F15/F10 quotients and remainders, the F15 `85/9` dilution control, the F10 preserved ratio, and the overflow-scale `2^300` identity/ratio control. Document checks confirmed required test/policy markers, balanced code fences, and absence of the superseded `floor(F/q)`, `r_S`, and synthetic-withdrawal-residue accumulation formulas.

The repaired design remains `NOT_IMPLEMENTED` and requires fresh independent design re-review. Subsequent implementation still requires the specification and quality/security gates in §14; this receipt makes no production safety, deployment, availability, economic, publication, or submission claim.
