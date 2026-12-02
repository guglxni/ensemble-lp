# HOOK-5A Independent Vault Quality and Security Review

## Verdict: NOT APPROVED — one IMPORTANT accounting-security defect

**CRITICAL: 0. IMPORTANT: 1. MINOR: 0 additional in-scope findings.** The exact HOOK-5A bytes implement the literal nested-floor specification, but a reachable later-deposit path overmints accounting shares when pre-flow NAV is not divisible by supply. This dilutes existing holders' accounting rights and also distorts the independent synthetic supply calculation under the analogous condition.

The prerequisite `verification/HOOK-5A-SPEC-REVIEW.md` is **PASS** (SHA-256 `eaf1a2add8f2ba419614ba87b21b0b5b695052652f90290d7eff933fac308c0f`). This quality/security verdict is different: the issue is an economically unsafe accounting policy, not an implementation-versus-specification mismatch. It requires a specification/policy correction and fresh specification then quality/security review; no production source was repaired here.

**Production exit: NOT_IMPLEMENTED.** This report grants no exit, deployment, user-funds availability, economic-security, outperformance, publication, submission, or submission-eligibility approval.

## 1. IMPORTANT — nested NAV flooring overmints later deposits and dilutes existing shares

**Status:** reproduced through the real `EnsembleVault`, with a divisible benign control.

**Locations:**

- `protocol/src/libraries/ReturnAccounting.sol:96-103` — floors NAV/supply first, then divides flow by that floored price for both actual and synthetic minting.
- `protocol/src/EnsembleVault.sol:143-155,167-191` — reachable later-deposit caller, inventory update, and actual share mint.

The current calculation is:

```text
p = floor(NAV / supply)
mint = floor(flowQuote / p)
```

For non-divisible `NAV / supply`, the first floor can materially understate the pre-flow share price. The recorded `actualRemainder` and `syntheticRemainder` cover only the second division; they do not recover the value lost by the first floor. The full-precision proportional actual issuance is instead based on `flowQuote * actualSupply / actualNav`, with an explicitly selected single rounding policy. The synthetic side has the same nested-floor issue at `ReturnAccounting.sol:97,100,103`.

### Reachable preconditions

An ordinary later deposit suffices: the Hook is `IDLE`, no five-range allocation is active, Router balances equal recorded cash, actual and benchmark supplies are nonzero, marks pass the existing positivity/source/freshness/decimal checks, `actualNav >= actualSupply` but is not divisible by it, and the flow produces a nonzero mint. No malicious token, reentrancy, stale mark, cash donation, active position, or test-only storage mutation is required.

### Real-vault reproduction

The independent zero-decimal probe executed:

```text
inception: 50 token0 + 50 token1, marks (1, 1)
=> opening NAV = 100, actual supply = benchmark supply = 100

later valid marks: (1, 2)
pre-flow actual NAV = 50 + 2*50 = 150
current actualNavPerShare = floor(150/100) = 1
deposit: 0 token0 + 75 token1 => flowQuote = 150
current actualMint = floor(150/1) = 150
full-precision proportional mint = floor(150*100/150) = 100
```

The Vault minted **150 shares, 50 more than the full-precision proportional result**. After the flow, NAV was 300 and supply 250:

- opening holder's marked entitlement changed from `100*150/100 = 150` to `100*300/250 = 120`;
- the new depositor's 150-quote flow received `150*300/250 = 180` of marked entitlement.

A snapshot-restored benign control used divisible pre-flow NAV 200, supply 100, and flow 100. It minted exactly 50 shares, equal to the full-precision result, with no holder dilution. Thus the harmful boundary is specifically the non-divisible nested floor, not an error in the probe's proportional oracle.

There is no production exit in HOOK-5A, so this review does not claim an already executable withdrawal theft. The defect nevertheless mints incorrect transferable accounting claims now; the proposed pro-rata exit would transmit that dilution to token payouts. This is **IMPORTANT**, not **CRITICAL**, under the current no-exit scope.

**Required correction:** select and specify a checked full-precision issuance ratio for actual and synthetic flows, define the corresponding single-rounding/remainder policy, and add real-vault non-divisible regressions plus divisible controls. Because the current text explicitly selects nested floors, update the binding policy rather than silently changing code. Re-run fresh specification and quality/security reviews on the corrected exact bytes.

## 2. Frozen review surface and integrity

Reviewed the exact `verification/HOOK-5A-REVIEW-MANIFEST.json`, SHA-256:

```text
fc744a5c5dbc82c221e319fbb8fa8420085d42c1598076e6df633c824f0484c9
```

- Recomputed all **15/15 HOOK-5A manifest file hashes before review** and again after probe removal/final gates: exact matches, zero missing or changed files.
- Recomputed all **14/14 HOOK-5 preflight manifest hashes** and **26/26 accepted HOOK-4C2 manifest hashes** before and after: exact matches. Combined verification covered **55 manifest-file entries** and three unchanged manifest identities.
- HOOK-5 preflight manifest SHA-256 remained `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912`; accepted HOOK-4C2 manifest SHA-256 remained `e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097`.
- Binding requirements reviewed: PRD §3.2 and §6, MATH §6.1-6.4, PLAN §6, SECURITY trust/valuation boundaries, the four new production files, three new test files, accepted allocation math, preflight reviews, and the HOOK-5A implementation receipt.
- No production edit, root Git operation, network/RPC call, deployment, credential use, publication, or submission action occurred. Unrelated concurrent design/demo files were not used as review evidence.
- The independent probe source and generated probe artifact were deleted. Owned scratch evidence/configuration was removed after reporting. This report is the only retained repository addition from this review.

## 3. Other audited security boundaries — no additional defect found

| Area | Evidence and result |
|---|---|
| Exact two-token transfers | `EnsembleVault.sol:219-232` independently requires declared Router and depositor deltas for both tokens. Underpayment, false returns, donations, deflation, and arithmetic overflow fail closed. `minShares` is checked before transfer at `159,167-168`. |
| Reentrancy and previews | The complete deposit path is guarded at `104-109,162-217`; `previewDeposit` also rejects calls while locked at `111-117`. A guaranteed token1/second-transfer probe attempted both nested preview and nested deposit after token0 moved. An uncaught preview attempt reverted the outer call and restored all balances/state; caught attempts observed `ReentrantCall`, and the outer benign deposit then succeeded exactly once. |
| Share transfer and allowance interactions | Solmate share transfer/approval changes balances and allowances, not `totalSupply` or inventory (`ERC20.sol:68-109`). `_mint` has no external hook (`183-193`). The probe transferred shares, consumed a finite allowance, and confirmed identical later-deposit preview bytes, unchanged inventory, correct allowance residue, exact mint, and a matching `Deposit` event/receipt. Future exit design must authenticate the current transferable share holder and burn supply exactly once. |
| IDLE/cash-only admission | `EnsembleVault.sol:125-140` requires real Hook `IDLE`, no current five-range allocation, and exact Router/recorded cash equality. `Inventory.sol:22-24` does not approximate mismatches. Accepted Hook reset also blocks live center and five-range positions. |
| Inception and re-inception | Zero actual supply requires fully cleared token/basket/benchmark inventory (`EnsembleVault.sol:133-141`). `Inventory.initialize` records exact atoms, resets remainders, increments generation, and installs the hash (`Inventory.sol:26-42`). The hash binds domain, chain, Vault/Router/Hook, pool, tokens, amounts, complete mark, opening shares, and generation (`EnsembleVault.sol:235-260`). Production exposes no burn/withdraw/redeem/exit; the retained re-inception harness is test-only. |
| Marks and quote conversion | `ReturnAccounting.sol:23-42` rejects nonpositive, stale, future, zero-source, zero-time, excessive-decimal, and wrong-quote-basis marks. `AllocationMath.sol:269-301` uses checked full-precision conversion with one final floor. Marks remain **unauthenticated caller-supplied valuation evidence**, not an oracle safety guarantee. |
| Actual versus synthetic supply | The two supply transitions are separately computed and stored; actual shares mint once at `EnsembleVault.sol:191`, synthetic supply updates once at `Inventory.sol:51`. The IMPORTANT nested-floor defect affects both calculations under their respective non-divisible inputs; no second TWR/fee/HWM transition exists. |
| Overflow and zero states | A new exact-boundary probe returned `uint256.max` for `quotePair(uint256.max-1, 1)` and reverted the overflowing `uint256.max + 1` pair addition. `actualNav < actualSupply` rejected `ZeroNavPerShare`; the equal boundary succeeded. Existing zero supply/NAV/flow/mint and checked arithmetic guards remain fail closed. |
| Events and receipts | `EnsembleVault.sol:193-216` builds the receipt after inventory and mint updates and emits per-flow, not cumulative, remainders. The share-interaction probe used exact `expectEmit` data and compared the complete returned evidence with preview. |
| ERC-4626 and fee/HWM boundary | The Vault is custom Solmate ERC20, exposes no `asset()` or `totalAssets()`, keeps `rho() == 0`, and returns `highWaterMark().available == false` (`EnsembleVault.sol:27,73-75,280-287`). No fee, crystallization, HWM initialization/advancement, or fee-share mutation exists. |

## 4. Five independent adversarial probes with benign controls

Focused scratch result: **5 passed, 0 failed, 0 skipped**. These identities were removed before the final full suite and are not counted among the retained 188 tests.

1. **Share transfer/allowance plus later deposit:** transferred and approved accounting shares between three identities; total supply and inventory remained fixed, allowance decreased exactly, later preview was unchanged, and the deposit event/receipt and balances were exact.
2. **Non-divisible NAV adversarial issuance:** reproduced the IMPORTANT 150-versus-100 overmint and holder dilution above; the snapshot-restored divisible control minted exactly 50 without dilution.
3. **Guaranteed second-token reentrancy:** forced the malicious token into token1 so token0 had already moved. Uncaught nested preview reverted atomically; caught preview/deposit attempts both observed `ReentrantCall`, and the outer valid deposit succeeded with exact state.
4. **Real allocation/removal cash drift:** inception funded a real pinned-PoolManager center position, followed by close, finalize, full owner removal, and reset to `IDLE`. Each returned token was one atom below recorded cash. Preview and deposit reverted `Inventory.UnsupportedInventory` without mutation. An explicitly review-only one-atom-per-token restoration allowed the same later deposit to succeed with actual and benchmark supplies of 9,000,000; this is not a production synchronization mechanism.
5. **Overflow/zero-NAV boundaries:** pair-addition overflow reverted at the exact boundary while the largest valid sum succeeded; zero floored NAV/share rejected and the equal valid boundary minted exact actual/synthetic amounts.

```text
Scratch probe source SHA-256 before deletion:
e6bc183b335b2b886be33d0938a4b0af4f654074f66e226764c707acd7bf72e8
Focused probe JSON SHA-256:
88086d9f446272b2f4946563a4e3d9238b15dba83135020b1bb7496950b81076
```

## 5. Executed final verification

Commands ran separately from their indicated working directories after probe removal.

- `protocol/`: `forge test -vvv --json --offline` — exit 0; **188 Success, 0 failed, 0 skipped, 188 unique identities**. JSON SHA-256: `08fe4c341315d8244d81895330cd3fb6de8572c1304d089552b108987382c771`.
- Programmatic identity comparison — exact ordered match to the HOOK-5A manifest; **165/165 prior identities preserved**, exactly **23/23 declared additions**, zero missing/unexpected/duplicate identities, suite counts exact, and zero scratch-probe identities.
- Repository root: `python3 -m unittest discover -s tools/tests -v` — executed **77 tests**, but the concurrent root run had **16 failures**, all caused by the unrelated added `tools/demo/README.md` changing documentation-audit workspace expectations. Log SHA-256: `15009ee870b15a993dc3c544545bfbabe48581e641296ae9ad2935751608cd93`.
- Owned isolated accepted-surface copy, with identical `tools` code except exclusion of that unrelated demo directory: the same full discovery command — exit 0; **77/77 passed, OK**. Log SHA-256: `928adafffaa9cede77a7f388539efec3026fd92a4b8273928894fa4d6c32b9d5`. A directory comparison confirmed no other `tools` difference excluding `demo` and `__pycache__`. The coordinator should still rerun the integrated root suite after unrelated writers quiesce.
- `protocol/`: `forge fmt --check` — exit 0, no output.
- `protocol/`: `forge build --sizes --force --offline` — exit 0; **101 files** in the current concurrent tree, Solc **0.8.26**, forced compilation successful with existing warnings/lint notes. Unrelated demo additions were not treated as HOOK-5A evidence.
- Toolchain readback: Forge **1.5.0-stable** (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Python **3.12.6**.

Manifest runtime sizes exactly matched:

| Contract | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleEpochController | 11,351 | 13,225 |
| EnsembleHook | 23,980 | 596 |
| EnsembleRouter | 21,116 | 3,460 |
| EnsembleVault | 10,370 | 14,206 |
| FiveRangeAllocationExecution | 14,172 | 10,404 |

## 6. Residual HOOK-5B, deployment, and oracle constraints

- **Mandatory HOOK-5B availability work:** owner allocation/removal does not synchronize `Inventory.State.cash0/cash1`. The real drift probe confirms later `IDLE` deposits fail closed rather than mint against stale cash. HOOK-5B must add an authorized, exactly reconciled removal/exit ledger before such deposits can be supported. This deferred limitation is separate from the current IMPORTANT issuance defect.
- **Production exit remains absent:** no authenticated share burn, residual ledger, claims adapter, last-holder settlement, or production withdrawal availability is asserted. The preflight evidence and test-only re-inception/restoration controls are not production exit implementations.
- **Oracle/deployment blocker:** any depositor currently supplies valuation marks directly. Freshness and shape checks do not authenticate economic truth. A production deployment needs a separately reviewed oracle/authentication policy, canonical runtime/address verification, and explicit mark-source binding; `minShares` alone does not establish fair valuation.
- **Narrow token/inventory envelope:** native currency, rebasing, fee-on-transfer, underpaying, arbitrary callback tokens, unrecorded donations, claims/obligations, active-position valuation, and non-IDLE deposits remain unsupported or fail closed. No ERC-4626 compatibility is claimed.
- **Verification integration:** the exact manifest and all protocol gates are reproducible, but the unrelated concurrent root Python documentation-audit drift requires a final integrated rerun after those writers finish.
- No deployment, economic outperformance, production security, publication, submission, or submission-eligibility conclusion follows from this review.

## Acceptance boundary

**NOT APPROVED for HOOK-5A quality/security acceptance while the reproduced non-divisible NAV overmint remains.** All other reviewed 5A boundaries passed the retained and independent probes, and the post-removal cash limitation remains a truthful fail-closed HOOK-5B residual rather than a hidden accounting approximation.
