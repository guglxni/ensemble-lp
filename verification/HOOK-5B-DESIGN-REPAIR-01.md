# HOOK-5B Design Repair 01 Receipt

**Status: DESIGN ONLY. Production exit remains `NOT_IMPLEMENTED`.**

This receipt maps `verification/HOOK-5B-DESIGN-REVIEW.md` F1–F4 to the repaired `verification/HOOK-5B-DESIGN.md`. It is not a design PASS, production approval, user-funds availability approval, deployment approval, or economic/security approval.

Revised design SHA-256:

```text
e6339f492bc85a023ef22841b259e9e13666deb58aaa586f2b321b8d60edd56d
```

## Reviewed basis

- `verification/HOOK-5B-DESIGN-REVIEW.md` and the prior `verification/HOOK-5B-DESIGN.md`.
- Current HOOK-5A `protocol/src/EnsembleVault.sol`, `protocol/src/types/VaultTypes.sol`, `protocol/src/libraries/Inventory.sol`, and `protocol/src/libraries/ReturnAccounting.sol`.
- `verification/HOOK-5A-SPEC-REVIEW.md` and `verification/HOOK-5A-IMPLEMENTATION.md` for the owner-removal residual and accepted 188 Forge/77 Python regression baseline.
- Binding `MATH.md` §6.2/§6.5, `docs/CONTRACTS.md`, and `PRD.md` depositor/accounting requirements.

## F1 — Comparator lifecycle and full-exit re-inception

**Resolved.** The design retains the optional exact comparator transition and selects the complete withdrawal rule rather than deferring the choice to implementation.

Exact revised sections:

- **Every-exit lifecycle:** §1 items 8/10, §2.9, and §6 steps 13–15. A requested valid exact partial transition may remain available. No update, invalid/stale mark, false return, revert, arithmetic failure, or unrepresentable flow makes the current inception sticky-unavailable without reverting technical settlement.
- **No stale benchmark reuse:** §9 and §10.5 add the `ComparatorUnavailable` preview/deposit gate. Quarantined basket/supply/remainders remain historical evidence but are never passed to `ReturnAccounting.laterDeposit`.
- **Actual withdrawal remainder:** §10.1–10.2 binds `E=mulDiv(B,A,T)`, `r_A=E-F`, `syntheticBurn=floor(F/q)`, `r_S=F-syntheticBurn*q`, exact token-leg subtraction, checked supply/remainder transitions, and all failure conditions.
- **Partial transition:** §10.3 specifies successful writes, post-transition positive benchmark supply/NAV-per-share, atomic failure behavior, and sticky quarantine.
- **Full closure and unconditional clearing:** §5.4, §7.5, §8, and §10.4 require retirement evidence and zero active basket, benchmark supply, both remainder totals, active inception hash, and availability on every full exit, regardless of update/marks/comparator result. Exact closure separately requires zero basket/supply/per-flow/cumulative remainders and is historical evidence only.
- **Fresh generation:** §4.5, §7.5, and §10.5 preserve per-generation inception/retirement records, retain the last-used generation, and permit the cleared zero-supply IDLE state to initialize generation+1 with a fresh hash.
- **Tests:** §11.2 adds no-update partial quarantine, forced partial failure, full no-update/invalid-mark/revert reinception, exact closure and nonzero-remainder/nonzero-basket controls, and no same-generation reactivation. §11.1 adds last-holder `K=0` full-exit reinception.
- **Completion:** §13 items 2–3 and §14 gate 3 make these behaviors mandatory.

## F2 — Exit-mediated owner-removal cash synchronization

**Resolved with the exit-mediated policy; no direct callback is selected.**

Exact revised sections:

- **Authoritative cash and no exit gate:** §1 item 11, §2.4, §6 steps 2/13, §7.1, and §8 state that actual Router balances authorize exits and cached Vault cash never gates technical settlement.
- **Required recovery:** §2.4 and §10.6 require deposits to remain blocked after owner removal/reset until a remaining or last shareholder successfully performs a `K=0` exit with empty rows/hash zero. A partial recovery refreshes cached cash to actual residual; later deposit additionally requires comparator availability. A last-holder full recovery pays all residual, clears supply/cash/comparator, and permits fresh inception.
- **Center and five-range sequences:** §5.5 and §10.6 cover full owner removal without a prior partial, partial exit followed by residual-aware removal, and center increase/reduce from residual before removal. Owner operations never call the Vault or synchronize its cache directly.
- **Exact later-deposit evidence:** §10.5–10.6 and §11.1 require actual/cached cash, passive legs, benchmark supply, both remainder totals, actual/synthetic mint, and fresh/reused generation assertions. No-update recovery proves cash synchronization while `ComparatorUnavailable` still blocks deposit.
- **Tests and gas:** §11.1 adds center/five-range no-prior-partial and post-partial sequences, center increase/reduce, no-update gating, last-holder behavior, and `NONE` recovery. §12.2 includes remaining/last-holder `K=0` production gas paths.
- **Completion:** §13 item 4 and §14 gate 4 make the complete sequences mandatory; stopping at reset/reopen is insufficient.

## F3 — Production K envelope and empty inventory

**Resolved.** Production execution and gas are restricted to `K=0`, live nonzero center `K=1`, and canonical five-range `K=5`.

Exact revised sections:

- **Envelope:** §1 item 5, §5.1, §6 step 3, §7.1, §11.1, §13 item 5, and §14 gate 6 remove arbitrary production K and production `K=2..4` execution/gas requirements.
- **Preflight boundary:** §11.3 and §12.2 retain `K=2..4` only as unchanged test-only primitive evidence.
- **Empty current inventory:** §5.1, §5.4–5.5, §6 step 10, and §11.1 require `NONE` with empty rows and zero current hash after center/five-range removal or full exit. A zero-liquidity center row is not live `CENTER`; no zero-row center hash is defined.
- **Canonical five-range zeros:** §2.3 and §5.1 preserve defensive zero-liquidity rows inside `K=5` hashes while skipping empty-position core calls.

## F4 — Current regression baseline

**Resolved.** The introduction, §11.3, and §14 gate 5 require all current accepted **188 Forge identities plus every new HOOK-5B identity**, with zero missing/unexpected/skipped/duplicate successes, and the full current **77-test Python discovery suite**, including the 18 math-fixture tests. The old 165/18 sets are identified only as subsets.

## Preserved architecture

The repair retains the sound external Router self-call and linked-library delegatecall boundary, pending-digest timing, original-versus-current inventory hashes, dust no-burn behavior, donation rules, persistent support-ID consumption, share/operator/nonce authentication, residual reconciliation, and runtime-size gates in §2.1–2.10, §4–§9, and §12.1.

## Scope and verification

- Modified only `verification/HOOK-5B-DESIGN.md` and created this receipt.
- Searched the revised design for the superseded 165/18-only gates, `K=0..5` production matrix, old `test_k0ThroughK5...` requirement, unresolved remainder language, and conditional center hash language; no matches remain.
- No production source, test source, dependency, configuration, or manifest was edited.
- No Git, network/RPC, deployment, credential, publication, or submission action occurred.
- Forge/Python suites were not rerun because this was a documentation-only repair. The 188/77 values are the accepted baseline required for future implementation verification, not new execution evidence from this repair.

The revised design is ready for independent design re-review. It does not claim implementation, test execution, production safety, deployment, or availability.
