# HOOK-5B Independent Exit Architecture Design Re-review 02

## Verdict: FAIL — one IMPORTANT comparator-arithmetic gap remains

The repair closes the original sticky-availability, unconditional-full-exit-clearing, owner-removal recovery, production-`K`, empty-inventory, and regression-baseline defects. The Router/Hook execution architecture remains coherent at design level. However, the new partial comparator transition admits a positive withdrawal with `syntheticBurn == 0`, reduces the passive basket, leaves synthetic supply unchanged, and can nevertheless keep the comparator available. That creates withdrawal-driven benchmark NAV/share dilution and is not an implementation-ready flow-matched comparator transition.

**Findings: 0 CRITICAL, 1 IMPORTANT.** This is a design-only review. It is not production, security, user-funds availability, deployment, economic, publication, or submission approval. Production exit remains `NOT_IMPLEMENTED`.

## Reviewed basis and integrity

- Reviewed `verification/HOOK-5B-DESIGN.md`, SHA-256 recomputed as exactly `e6339f492bc85a023ef22841b259e9e13666deb58aaa586f2b321b8d60edd56d`.
- Read the prior FAIL `verification/HOOK-5B-DESIGN-REVIEW.md` and `verification/HOOK-5B-DESIGN-REPAIR-01.md`.
- Checked the design against binding `MATH.md` §6.5, `docs/CONTRACTS.md` §7.1–7.2, current Vault/Inventory/Router/Hook architecture, the accepted HOOK-5A receipts/reviews, and the HOOK-5 preflight specification and quality/security reviews.
- The separate HOOK-5A repair owns `MATH.md` §6.2/§6.4 and `ReturnAccounting.sol`; their concurrent bytes were not treated as stable or used as a basis for a finding. No HOOK-5A-owned file was edited.
- No production source, test source, design document, dependency, Git state, network/RPC state, deployment, credential, publication, or submission action was changed or performed. This report is the only written artifact.

## Prior-finding closure

| Prior finding | Re-review result |
|---|---|
| **F1 — comparator lifecycle and re-inception** | The original lifecycle defects are explicitly closed: no update, invalid/stale mark, false/revert, arithmetic failure, or unrepresentable flow makes the current inception sticky-unavailable without reverting technical settlement; later same-inception preview/deposit is blocked; an unavailable comparator cannot reactivate; and every full exit writes retirement evidence and clears active basket, benchmark supply, both remainder totals, active inception hash, and availability regardless of marks/update/closure. The fresh-generation rules are complete. The **new withdrawal arithmetic itself is not accepted**, for the separate F5 reason below. |
| **F2 — owner-removal cash synchronization** | **Closed.** The design selects exit-mediated synchronization, makes actual Router cash authoritative, never gates technical exit on cached cash, and specifies remaining-holder partial and last-holder full `K=0` recovery after center/five-range removal. Later same-generation deposit requires both cash synchronization and an available exact comparator transition; last-holder full recovery clears the generation for fresh inception. Center increase/reduce and residual-aware removal sequences are included. |
| **F3 — production `K` and empty inventory** | **Closed.** Production admits only `K=0`, live nonzero center `K=1`, and canonical five-range `K=5`. `K=2..4` remains preflight-only. `NONE` requires empty rows and hash zero; a zero-liquidity center is not live `CENTER`; defensive five-range zero rows remain in canonical hashes while their core calls are skipped. |
| **F4 — regression baseline** | **Closed for the stated accepted baseline.** The design requires all **188 Forge identities plus every HOOK-5B addition**, with zero missing/unexpected/skipped/duplicate successes, and the full **77-test Python discovery suite**, including the 18 math-fixture tests. The coordinator must rebase these counts and the exact comparator/deposit integration assumptions onto the final accepted HOOK-5A repair if that repair changes the accepted surface or adds tests. |

## Important finding

### F5. A partial withdrawal can burn zero synthetic shares, reduce the passive basket, and remain available

**Evidence.**

- `HOOK-5B-DESIGN.md` §10.2 defines `syntheticBurn=floor(F/q)` and `P'_j=P_j-F_j`, then requires only `syntheticBurn<=S` together with token-leg bounds. It does **not** require `syntheticBurn>0`.
- §10.3 additionally requires only `S'>0` and positive post-transition benchmark NAV/share. These checks do not reject `0<F<q`, for which `syntheticBurn=0`, `S'=S`, and `R'_S=R_S+F`.
- On that path the design writes the reduced passive basket and unchanged synthetic supply, returns `true`, and leaves `comparatorAvailable=true`.

A minimal admitted integer vector is:

```text
S = 10 synthetic shares
Q = 100 quote atoms
q = floor(Q/S) = 10
F = 5 quote atoms, with F0<=P0 and F1<=P1

syntheticBurn = floor(5/10) = 0
r_S = 5
S' = 10
Q' = 95
post-transition NAV/share = floor(95/10) = 9 > 0
```

Thus every stated partial-availability condition can hold while a five-quote-atom external withdrawal reduces benchmark NAV/share from 10 to 9 solely because no synthetic share was burned. Recording `r_S=5` does not correct the active basket/supply state or prevent the impaired benchmark from being used by a later deposit. Repeated sub-`q` withdrawals can continue reducing the basket with constant synthetic supply until the post-value guard eventually fails.

This is not a technical-payout or direct shareholder-fund loss finding: technical settlement is independent and `rho=0`. It is an **IMPORTANT design correctness gap** because the repaired design claims an exact, flow-matched available comparator while admitting withdrawal-driven comparator dilution. It is also asymmetric with the existing deposit availability policy, which rejects a zero synthetic mint rather than continuing to use a flow-distorted benchmark.

**Required repair.**

1. Select an explicit sub-one-synthetic-share withdrawal rule. The fail-closed rule consistent with the existing availability boundary is to require `syntheticBurn>0` for every successful available transition; when `0<F<q`, revert/fail the isolated comparator attempt, leave basket/supply/remainders quarantined, set sticky unavailability, and still settle the technical exit. A different rule requires separately specified corrective accounting that prevents the active benchmark from being impaired solely by the external flow.
2. Add the vector above as a real comparator integration test, including technical payout success, sticky deposit blockage, unchanged quarantined comparator values, and a valid `syntheticBurn>0` control. Add repeated tiny-withdrawal coverage so an available generation cannot drain passive basket value while synthetic supply remains unchanged.
3. Preserve the already-specified unconditional full-exit retirement/clearing and fresh-inception behavior on this failure path.

## Adversarial checks that otherwise pass at design level

- **Negative remainder and overflow:** `E>=F` prevents negative `r_A`; floor division makes `r_S` nonnegative; `F0<=P0`, `F1<=P1`, and `syntheticBurn<=S` prevent negative passive legs/supply. Checked `mulDiv`, multiplication, addition, subtraction, quote conversion, and cumulative-remainder addition fail the isolated transition rather than wrapping. Full closure's zero basket/supply/per-flow/cumulative-remainder requirements are exact and unambiguous.
- **Full and partial last-holder behavior:** `B=T` burns all residual liquidity, requires zero supported-token residuals, retires/clears every active comparator field even after no-update/invalid-mark/revert/unrepresentable flow, and permits fresh inception. Partial exits use residual supply/liquidity and cannot reactivate an unavailable generation.
- **Owner-removal recovery:** remaining and last holders can use `NONE`/empty-rows/hash-zero `K=0` exits with stale cached cash. A partial recovery refreshes the cache but does not bypass comparator gating; a last-holder recovery pays actual residual cash and clears for generation+1. Center and five-range sequences, including center increase/reduce from residual liquidity, are specified.
- **Self-call/delegatecall authorization:** manager callback → external Router self-call → linked-library `DELEGATECALL` preserves the correct Router execution context. The only-self check, library `address(this)==operation.router` check, and avoidance of library storage/layout writes are coherent.
- **Pending digest timing:** the digest binds the complete operation and remains set through library execution and Router/Hook commit. It is deleted only after self-call success; a later PoolManager settlement failure reverts the whole callback, including commits and deletion.
- **Current versus historical evidence:** mutable current five-range hashes and center residual liquidity are separated from immutable original application/allocation/observation evidence. Legacy removal uses current residual rows while preserving original hashes.
- **Donations, dust, and support:** pre-snapshot donations enter free cash, cross-token in-flight donations are excluded from claim attribution, partial donations remain backing, and full exit rejects residuals with exact retry. Dust partials collect fees without a zero-delta burn. Support hashes are versioned, descriptor IDs are persistently consumed only after Router success, and clear/re-add replay is closed.
- **Size and evidence gates:** the 596-byte Hook and 3,460-byte Router margins remain hard compile gates, not assumptions. Runtime, linked-library, production gas, real pinned-core integration, fresh specification review, and subsequent quality/security review remain mandatory.

## Re-review entry condition

A further design re-review can issue **PASS** only after F5 is resolved explicitly and its zero-burn/repeated-tiny-withdrawal tests are added, while preserving the closed F1–F4 behavior above. No implementation, production safety, deployment, or availability claim is made by this review.
