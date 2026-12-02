# HOOK-5A Repaired Independent Specification Review 02

## Verdict: PASS — exact repaired HOOK-5A specification only

The repaired bytes implement the binding corrected MATH §6.2/§6.4 later-deposit policy. Actual and synthetic issuance use independent checked full-precision proportional ratios with one final floor; floored NAV/share is diagnostic and a positive-availability guard, not an issuance denominator. Remainders are exact overflow-safe quoteAtomic-times-share numerator residues. No **CRITICAL** or **IMPORTANT** specification gap was reproduced or derived.

The earlier specification PASS and quality/security NOT APPROVED apply to the historical pre-repair bytes. This review supersedes the old specification conclusion for the repaired manifest only. **The repaired independent quality/security review has not run and remains required.** This PASS is not quality/security acceptance.

**Production exit: NOT_IMPLEMENTED.** Cash synchronization after owner removal/exit, authenticated valuation marks, production deployment, economic security/outperformance, publication, submission, and submission eligibility remain open and unapproved.

## Findings

- **CRITICAL:** none.
- **IMPORTANT:** none.
- **Current repaired HOOK-5A specification failures:** none.
- **Open next gate:** fresh independent repaired quality/security review.
- **Scoped HOOK-5B residual:** post-owner-removal cash is not synchronized into `Inventory.State.cash0/cash1`; the current exact-balance admission check fails closed rather than minting against stale cash. This remains an availability limitation, not a hidden accounting approximation in the admitted HOOK-5A envelope.

## 1. Exact frozen surface and hash integrity

Reviewed `verification/HOOK-5A-REVIEW-MANIFEST-02.json`, SHA-256:

```text
10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525
```

Hashes were recomputed before review and again after probe removal and all final gates:

| Manifest | Manifest SHA-256 | File entries matched before/after |
|---|---|---:|
| HOOK-5A repaired review manifest 02 | `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525` | 16/16, 16/16 |
| HOOK-5 preflight manifest | `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912` | 14/14, 14/14 |
| Accepted HOOK-4C2 manifest | `e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097` | 26/26, 26/26 |

Combined coverage was **56/56 manifest-file entries before and after**, with zero missing or changed files and three unchanged manifest identities. `demo/local/evidence.json` also retained SHA-256 `2714b4292e1570b488a6924515c969680ed30fd1bd6c7b28cf8a1966d70571c8`.

Binding material reviewed: PRD §3.2 and §6, MATH §6.1–6.4, PLAN §6, SECURITY valuation/accounting boundaries, all four Vault production files, all three Vault test files, the implementation and repair receipts, the historical quality finding, and both preflight reviews. No production, retained test, documentation, manifest, dependency, or configuration file was edited.

## 2. Corrected issuance policy — PASS

MATH §6.2 specifies:

```text
actualMint    = floor(flowQuoteAtomic * actualSupplyPre / actualNavPre)
syntheticMint = floor(flowQuoteAtomic * benchmarkSupplyPre / benchmarkNavPre)
```

Each ratio must use checked full-precision `mulDiv` with exactly one final floor. MATH §6.2 and §6.4 expressly restrict floored `actualNavPerShare` and `passiveBenchmarkNAVPerShare` to display/evidence and positive-availability diagnostics, not issuance denominators (`MATH.md:268-270,284`). The repair receipt repeats the same binding formulas and remainder units (`verification/HOOK-5A-REPAIR-01.md:22-49`).

`ReturnAccounting.laterDeposit` implements the policy directly:

- pre-flow actual NAV, benchmark NAV, and flow quote are computed independently from the same valid marks (`ReturnAccounting.sol:90-96`);
- floored NAV/share is computed only for evidence and the zero-availability guard (`97-100`);
- actual and synthetic mints call pinned `FullMath.mulDiv` independently (`101-102`);
- zero actual or synthetic mint rejects (`103`);
- pre-flow supplies and complete mark evidence are returned (`108-112`).

The pinned `FullMath.mulDiv` is the 512-bit intermediate implementation and returns `floor(a*b/denominator)`, rejecting denominator zero and result overflow (`protocol/lib/v4-core/src/libraries/FullMath.sol:5-14,28-38`). There is no nested `flowQuote / floor(NAV/supply)` issuance path.

The historical IMPORTANT nested-floor policy defect is therefore corrected at the specification and implementation level. This does not substitute for the pending repaired quality/security review.

## 3. Exact remainder semantics and overflow safety — PASS

The binding remainder definitions are:

```text
actualRemainder    = (flowQuoteAtomic * actualSupplyPre) mod actualNavPre
syntheticRemainder = (flowQuoteAtomic * benchmarkSupplyPre) mod benchmarkNavPre
```

These are scaled quoteAtomic-times-share numerator residues, not quoteAtomic, token balances, or directly spendable amounts. The exact identity is `flowQuoteAtomic*actualSupplyPre = actualMint*actualNavPre + actualRemainder`, with `0 <= actualRemainder < actualNavPre`, and analogously for the synthetic side (`MATH.md:270`).

`ReturnAccounting.sol:104-107,115-119` uses assembly `mulmod` after the nonzero-NAV guards. EVM `mulmod` evaluates the full-precision product without a 256-bit intermediate overflow. The implementation comments and receipt semantics match MATH; no remainder is emitted as a quoteAtomic cash residual.

`Inventory.recordLater` accumulates the per-flow residues exactly once (`Inventory.sol:52-53`). Checked addition makes accumulator overflow revert atomically rather than wrap.

## 4. Vault transitions, events, receipts, and retained scope — PASS

- **Independent single supply transitions:** `Inventory.recordLater` adds `syntheticMint` once to benchmark supply (`Inventory.sol:44-54`), while the Vault calls `_mint` exactly once with `actualMint` (`EnsembleVault.sol:188-191`). Neither path reuses the other's mint.
- **Exact atom updates:** actual cash and passive basket each increase by the declared two token-atomic deposit amounts once (`Inventory.sol:47-50`). `_pullExact` independently checks Router and depositor deltas for both tokens (`EnsembleVault.sol:219-232`).
- **Pre-flow binding:** the Vault passes current `totalSupply`, recorded benchmark supply, actual Router cash, and pre-flow passive basket into `laterDeposit` (`EnsembleVault.sol:143-155`).
- **Receipt/event consistency:** the receipt is constructed after inventory and actual-share mutation and reports post-flow supplies plus complete evidence (`193-203`). `Deposit` emits per-flow, not cumulative, actual/synthetic remainders (`204-216`; `VaultTypes.sol:16-45`).
- **Inception unchanged:** opening quote still determines equal actual/synthetic opening supply and unit opening NAV/share (`ReturnAccounting.sol:45-75`). Cleared-only re-inception, fresh generation, and domain-bound inception hash behavior are unchanged (`EnsembleVault.sol:133-141,169-187,235-260`; `Inventory.sol:26-42`).
- **Admission unchanged:** deposits remain IDLE-only, recorded-cash-only, exact-balance checked, and nonReentrant (`EnsembleVault.sol:104-160`). Unsupported active-position, donated, deflated, and unreconciled states fail closed.
- **TWR/fee/HWM scope unchanged:** no TWR-driven second supply transition, fee mint, crystallization, or HWM transition exists. `rho()` remains zero and `highWaterMark()` remains unavailable (`EnsembleVault.sol:280-287`).
- **Tests:** the two named retained regressions cover the real-Vault 150-versus-100 vector and the independent actual/synthetic non-divisible vector. Existing inception, exact atoms, single supply transitions, minShares, mixed decimals, re-inception, reentrancy, and unavailable-HWM tests remain present.

## 5. Independent adversarial probes with benign controls

Three independent scratch probes passed with **3 Success, 0 failed, 0 skipped**. They were not counted in the retained 190-test gate.

1. **Real Vault exact 150-versus-100 vector and entitlements.** Inception 50+50 at marks 1,1 created NAV/supply 100/100. At marks 1,2, deposit 0+75 produced flowQuote 150 and exactly 100 actual and 100 synthetic shares, not 150. Post-flow NAV/supply was 300/200; opening-holder and new-depositor marked entitlements were both exactly 150. The probe required the complete `Deposit` event, exact preview/receipt evidence, exact token deltas, exact cash/basket updates, and post-flow supplies. A snapshot-restored divisible control minted 50 shares with zero remainders and entitlements 200/100.
2. **Independent synthetic non-divisible vector.** With actual NAV 150, benchmark NAV 160, both pre-flow supplies 100, and flowQuote 150, the probe required actual mint 100/remainder 0 and synthetic mint **93/remainder 120**. It checked `93*160 + 120 = 150*100` and remainder `<160`, while both floored NAV/share diagnostics remained 1. A divisible control returned 50/50 with zero remainders.
3. **Overflow-scale and zero-mint/NAV boundaries.** With `flow=2^255`, `NAV=flow+1`, and supply 3, the 257-bit numerator overflowed a 256-bit intermediate but `mulDiv` returned mint 2 and `mulmod` returned remainder `flow-2` on both sides, matching an independent arbitrary-precision oracle. At NAV 101/supply 100, flow 1 rejected `ZeroMint`, while benign flow 2 minted 1 with remainder 99. NAV 99/supply 100 rejected `ZeroNavPerShare`; the equal NAV/supply 100 control minted 1 exactly. Zero NAV also rejected.

Final scratch evidence hashes before deletion:

```text
Probe source SHA-256: a58c1d09158bac341ac3016299b2ffb4813368ac14a68dd975630a386a0594d9
Probe JSON SHA-256:   6f24b3354073d46208d3827b4c255635c03cbb933a27903c8eb5285193079574
```

The probe source and generated probe artifacts were removed. The final clean Forge run contained zero scratch-probe identities.

## 6. Executed final verification

Commands ran separately from their indicated working directories after probe removal:

- `protocol/`: `forge test --json --offline` — exit 0; **190 Success, 0 failed, 0 skipped, 190 unique identities**. JSON SHA-256 `3afcffcfc8d9a1672b89a6f42dc584b1cbb43ac9724d5c3a3df7328bac7f8f55`.
- Programmatic identity comparison — exact ordered match to manifest 02 and exact suite counts. Direct comparison with the prior 188 identities found **188 preserved + exactly the two named repair additions = 190**, zero removals, zero unexpected identities, zero duplicates, and original sequence preserved.
- Repository root: `python3 -m unittest discover -s tools/tests -v` — exit 0; **77/77 passed, OK**. Log SHA-256 `84346bde45910d5dbba743603687110a19ff893c298c41f0d3f8670f7ed4c29a`.
- Repository root: `python3 -m unittest tools.demo.test_local_demo -v` — exit 0; **13/13 passed, OK**. Log SHA-256 `8c28f418da1e28862e1a12f18248bb896956ddc0b3fd5ca262cc3d251d2483da`.
- `protocol/`: `forge fmt --check` — exit 0, no output.
- `protocol/`: `forge build --sizes --force --offline` — exit 0; **101 files**, Solc **0.8.26**, forced compilation successful with existing warnings/lint notes. Log SHA-256 `6229ce2b8e6ef4c2db446dc96c352b0cd2bd0f39edab7df71b60dd239a61b5c8`.
- Toolchain: Forge **1.5.0-stable** (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Python **3.12.6**.

Runtime sizes exactly matched manifest 02:

| Contract | Runtime bytes | Initcode bytes | EIP-170 runtime margin |
|---|---:|---:|---:|
| EnsembleEpochController | 11,351 | 12,737 | 13,225 |
| EnsembleHook | 23,980 | 26,657 | 596 |
| EnsembleRouter | 21,116 | 21,534 | 3,460 |
| EnsembleVault | 10,319 | 13,046 | 14,257 |
| FiveRangeAllocationExecution | 14,172 | 14,202 | 10,404 |

Vault runtime is exactly **10,319**; Hook **23,980** and Router **21,116** are unchanged.

## 7. Explicitly open limits and next decisions

- **Cash synchronization:** HOOK-5B must provide an authorized, exactly reconciled owner-removal/exit ledger before later IDLE deposits after real removal can be supported. Current mismatch behavior remains fail closed.
- **Production exit:** no authenticated share burn, production residual ledger, claims adapter, last-holder settlement, or withdrawal availability is implemented or approved. Test-only re-inception is not exit evidence.
- **Authenticated marks:** depositors still supply valuation marks directly. Shape, freshness, positivity, decimals, and source-identity checks do not authenticate economic truth. Production requires a separately reviewed oracle/authentication policy and canonical runtime/address verification.
- **Quality/security:** the repaired independent quality/security review must still run on this exact manifest. This specification PASS does not grant that approval.
- **Deployment/economics/submission:** no deployment, user-funds availability, economic-security, outperformance, publication, submission, or submission-eligibility approval is granted.
- The narrow ordinary-ERC20, IDLE-only, recorded-cash-only envelope remains unchanged; unsupported token and inventory behaviors fail closed. No ERC-4626 compatibility or nonzero-rho/HWM policy is claimed.

No self-repair, root Git operation, network/RPC call, deployment, credential use, publication, or submission action occurred. Owned scratch probes/configuration and scratch evidence were removed. This report is the only retained repository addition from this review.

## Acceptance boundary

**PASS for the exact repaired HOOK-5A specification in manifest 02, with zero CRITICAL or IMPORTANT specification gaps.** The next required acceptance gate is a fresh independent repaired quality/security review. Cash synchronization, production exit, authenticated marks, deployment, economic approval, and submission remain explicitly open.
