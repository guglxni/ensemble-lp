# HOOK-5A Repaired Independent Quality and Security Review 02

## Verdict: APPROVED — exact repaired HOOK-5A scope only

**CRITICAL: 0. IMPORTANT: 0. MINOR: 0.** The repaired actual and synthetic later-deposit issuance paths use independent checked full-precision proportional ratios with one final floor. The historical nested-floor overmint is not present in the reviewed bytes. Exact token movement, supply transitions, remainder semantics, receipts/events, share interactions, reentrancy controls, cash-only admission, inception/re-inception, mark validation, and overflow behavior passed source review, retained tests, and five new independent adversarial probes with benign controls.

The prerequisite `verification/HOOK-5A-SPEC-REVIEW-02.md` is **PASS**, SHA-256 `1215ad499a0cd8d4151db186078a7d45ca36973448fe1d8f25844926e12d702b`. The historical quality/security **NOT APPROVED** applies to the pre-repair bytes; this verdict supersedes it only for repaired manifest 02. The repair receipt and corrected MATH §6.2/§6.4 are binding for this review.

**Production exit: NOT_IMPLEMENTED.** This approval grants no exit, deployment, user-funds availability, economic-security, outperformance, publication, submission, or submission-eligibility approval.

## Findings

- **CRITICAL:** none.
- **IMPORTANT:** none.
- **MINOR:** none in the repaired HOOK-5A scope.
- **Deferred HOOK-5B residual:** real owner removal leaves Router cash one atom per token below the Vault's recorded cash in the exercised no-swap lifecycle. Later IDLE preview/deposit reverts `Inventory.UnsupportedInventory` without mutation. This is a disclosed fail-closed cash-synchronization availability limitation, not a hidden accounting approximation or a new 5A defect.
- **Deployment/oracle residual:** caller-supplied marks are shape- and freshness-checked but not economically authenticated. Production deployment still requires a separately reviewed mark-authentication policy and canonical runtime/address verification.

## 1. Exact frozen surface and hash integrity

Reviewed `verification/HOOK-5A-REVIEW-MANIFEST-02.json`, SHA-256:

```text
10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525
```

Hashes were recomputed before review and again after scratch-probe removal and all final gates:

| Manifest | Manifest SHA-256 | File entries matched before/after |
|---|---|---:|
| HOOK-5A repaired review manifest 02 | `10919c138cacaee9b337ceccc8cc30a1c923b0efa9a1937536a9f89c15ab1525` | 16/16, 16/16 |
| HOOK-5 preflight manifest | `8e0b8c716a1b740216bb5a3192d2131b1325e4ac729c74565fb167ab1ad86912` | 14/14, 14/14 |
| Accepted HOOK-4C2 manifest | `e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097` | 26/26, 26/26 |

Combined coverage was **56/56 manifest-file entries before and after**, with zero missing or changed files and three unchanged manifest identities. `demo/local/evidence.json` retained SHA-256 `2714b4292e1570b488a6924515c969680ed30fd1bd6c7b28cf8a1966d70571c8`.

Binding material reviewed: PRD §3.2/§6, MATH §6.1–6.4, PLAN §6, SECURITY valuation/accounting boundaries, all four Vault production files, all three Vault test files, accepted `AllocationMath.quoteAtomic`, pinned `FullMath` and Solmate ERC20, Router/Hook removal and reset callers, the implementation and repair receipts, the historical quality finding, and both preflight reviews. Separate-agent HOOK-5B design documentation was not treated as 5A review surface. No production, retained test, documentation, manifest, dependency, or configuration file was edited.

## 2. Repaired issuance, denominator guards, units, and overflow — PASS

`ReturnAccounting.laterDeposit` computes actual NAV, benchmark NAV, and flow quote independently from the same validated marks (`ReturnAccounting.sol:90-96`). It then:

- requires nonzero actual/benchmark supplies, NAVs, and flow (`94-96`);
- computes floored NAV/share only as diagnostic and positive-availability evidence (`97-100`);
- calls pinned `FullMath.mulDiv(flowQuote, supplyPre, navPre)` independently for actual and synthetic issuance (`101-102`);
- rejects either zero mint (`103`);
- computes exact full-precision numerator residues with assembly `mulmod` only after the nonzero-NAV guards (`104-107,115-119`);
- returns pre-flow supplies and complete mark evidence (`108-112`).

There is no issuance path through `flowQuote / floor(NAV/supply)`. The pinned `FullMath.mulDiv` constructs the 512-bit product and requires `denominator > prod1`, which rejects denominator zero and a quotient that cannot fit in 256 bits (`protocol/lib/v4-core/src/libraries/FullMath.sol:14-38`). EVM `mulmod` likewise evaluates the full-precision product without a 256-bit intermediate overflow. Checked arithmetic in `Inventory.recordLater` makes token, supply, or remainder-accumulator overflow revert atomically (`Inventory.sol:47-53`).

The remainder units are exactly quoteAtomic-times-share numerator residues, not quoteAtomic cash or spendable token balances:

```text
flowQuote * supplyPre = mint * navPre + remainder
0 <= remainder < navPre
```

`AllocationMath.quoteAtomic` rejects unsupported decimals and zero marks, cancels decimal powers without an early floor, uses checked full-precision downscaling, and checks upscale multiplication (`AllocationMath.sol:269-307`). `ReturnAccounting.quotePair` uses checked addition of the two converted legs (`ReturnAccounting.sol:36-43`). The retained final-overflow and zero-mark regressions remain in the exact 190-test gate.

## 3. Vault transitions, receipts, events, and caller boundaries — PASS

| Boundary | Evidence and result |
|---|---|
| Actual versus synthetic independence | `Inventory.recordLater` adds `syntheticMint` once to benchmark supply (`Inventory.sol:44-53`); Vault `_mint` adds `actualMint` once to actual supply (`EnsembleVault.sol:188-191`). Neither calculation reuses the other's supply or mint. |
| Exact atoms and balance deltas | Actual cash and passive basket each increase by the declared token-atomic amounts once (`Inventory.sol:47-50`). `_pullExact` independently requires exact Router and depositor deltas for both tokens (`EnsembleVault.sol:219-232`). Underpayment, false returns, donations, deflation, and arithmetic underflow/overflow fail closed. |
| Receipt and event semantics | The receipt is constructed after inventory and share mutation and reports post-flow supplies plus complete evidence (`EnsembleVault.sol:193-203`). `Deposit` emits per-flow, not cumulative, remainders (`204-216`; `VaultTypes.sol:16-45`). The new two-flow probe observed per-flow residues 116 then 97 and cumulative totals 213. |
| IDLE/cash-only admission | `_previewDeposit` requires real Hook `IDLE`, no active current five-range allocation, and exact Router/recorded cash equality (`EnsembleVault.sol:125-130`; `Inventory.sol:22-24`). Active-position, donated, deflated, and unreconciled states are not approximated. |
| Reentrancy and previews | The complete deposit path is guarded (`EnsembleVault.sol:104-109,162-217`), and external preview rejects calls while locked (`111-117`). `minShares` is checked before token movement (`159,167-168`). A guaranteed token1 callback observed token0 already moved, but both nested preview and nested deposit reverted `ReentrantCall`; the outer exact deposit succeeded once. |
| Share transfer and allowance | Solmate transfer/approval changes balances and allowances, not `totalSupply` or Vault inventory (`protocol/lib/v4-core/lib/solmate/src/tokens/ERC20.sol:68-109`). `_mint` has no external hook (`183-193`). The new probe confirmed unchanged later-preview bytes and identical later-deposit receipt/inventory with and without prior share transfers. Future exit must authenticate the current transferable holder and burn exactly once. |
| Inception and re-inception | Zero actual supply requires fully cleared Router/token/basket/benchmark inventory (`EnsembleVault.sol:133-141`). Initialization records exact atoms, resets remainders, increments generation, and installs the inception hash (`Inventory.sol:26-42`). The hash binds domain, chain, Vault/Router/Hook, pool, tokens, amounts, complete mark, opening shares, and generation (`EnsembleVault.sol:235-260`). Production exposes no burn/withdraw/redeem/exit; retained re-inception is test-only. |
| Marks and freshness | `ReturnAccounting.validateMark` rejects nonpositive, stale, future, zero-source, zero-time, excessive-decimal, and wrong-quote-basis evidence (`ReturnAccounting.sol:24-34`). These checks do not authenticate economic truth. |
| Fee/HWM/API boundary | `rho()` remains zero and `highWaterMark()` remains unavailable (`EnsembleVault.sol:280-287`). No TWR-driven second supply transition, fee mint, crystallization, HWM transition, or ERC-4626 single-asset API exists. |

## 4. Five new independent adversarial probes with benign controls

Focused scratch result: **5 Success, 0 failed, 0 skipped**. These identities were removed before the final full suite and are not counted among the retained 190 tests.

1. **New real-Vault non-divisible vector, repeated remainders, and divisible control.** Inception 37+53 at marks 1,1 created NAV/supply 90/90. At marks 2,3, pre-flow NAV was 233 and deposit 11+0 produced flowQuote 22. Actual and synthetic mint were exactly `floor(22*90/233)=8`, with remainder 116, not a nested-floor mint. Post-flow NAV/supply was 255/98; opening-holder marked entitlement was 234 versus 233 before the flow, and depositor entitlement was 20 for a 22-quote flow, consistent with one final floor. A second 7+0 deposit produced flowQuote 14, mint 5, per-flow remainder 97, supplies 103, and cumulative remainders 213. Exact preview/receipt evidence, complete `Deposit` events, token deltas, cash/basket updates, and supply transitions were checked. A snapshot-restored divisible 10+20 control minted 30 with zero remainders and exact 90/30 entitlements.
2. **Distinct 257-bit product/remainder differential against an integer oracle.** With `F=2^255+0x12345`, supply 3, actual NAV `F+7`, and benchmark NAV `F+floor(F/2)+99`, the numerator `3F` is 257 bits and overflows a 256-bit intermediate. Python arbitrary-precision integers independently predicted actual mint 2/remainder `F-14` and synthetic mint 1/remainder `3F-benchmarkNav`; the Solidity results matched exactly and both residues were below their denominators. A small 90/135-NAV control returned actual 30 and synthetic 20 with zero remainders.
3. **Guaranteed second-token reentrancy.** Token ordering was forced so the callback token was token1. During its `transferFrom`, it observed exactly 3 token0 atoms already in the Router, then attempted both nested preview and nested deposit. Both observed `ReentrantCall`; the outer inception succeeded with exact balances and inventory. A snapshot-restored benign control with the callback disabled produced identical receipt and inventory bytes.
4. **Share transfer/allowance interaction.** After inception, 13 shares were transferred and a finite 17-share allowance was consumed by `transferFrom`, leaving zero allowance and unchanged total supply/inventory. Later preview bytes were unchanged and the non-divisible deposit minted exactly 8 shares. A snapshot-restored no-transfer control produced identical deposit receipt and inventory bytes.
5. **Real allocation/removal cash drift.** A real Vault inception funded a pinned-PoolManager center position, followed by close, finalize, full owner removal, and reset to IDLE. Each Router token balance was exactly one atom below recorded cash. Preview and deposit reverted `Inventory.UnsupportedInventory` without supply or inventory mutation. An explicitly review-only one-atom-per-token restoration allowed the same later deposit to succeed with exact preview/receipt evidence, 2,000,000 actual and synthetic mint, and post-flow supplies 72,000,000. This restoration is not a production synchronization mechanism.

Final scratch evidence hashes before deletion:

```text
Probe source SHA-256: 9e174eff5f9090f68dc1feb375c2c3e99e4e17ef89b47909128fd0ef3da5437c
Probe JSON SHA-256:   9bb7ceb58281c32d93a9adc1a3e9e2ba944434d6f4774faf52411cf92b4f741f
```

The probe source, generated probe artifact directory, and cache references were removed. The final clean Forge run contained zero scratch-probe identities.

## 5. Executed final verification

Commands ran separately from their indicated working directories after probe removal:

- `protocol/`: `forge test --json --offline` — exit 0; **190 Success, 0 failed, 0 skipped, 190 unique identities**. JSON SHA-256 `1aec3a865a68bb863abd40bc674f2f734340173de40476c05bd1312aade7517a`.
- Programmatic identity comparison — exact ordered match to manifest 02 and exact suite counts. Direct comparison with the prior 188 identities found **188 preserved + exactly the two named repair additions = 190**, zero removals, zero unexpected identities, zero duplicates, and original sequence preserved.
- Repository root: `python3 -m unittest discover -s tools/tests -v` — exit 0; **77/77 passed, OK**. Log SHA-256 `84346bde45910d5dbba743603687110a19ff893c298c41f0d3f8670f7ed4c29a`.
- Repository root: `python3 -m unittest tools.demo.test_local_demo -v` — exit 0; **13/13 passed, OK**. Log SHA-256 `6a818f958f3abc2a8dfa4bd533eac3c17d8f857ae725eb3eca6b1179aeccc97d`.
- `protocol/`: `forge fmt --check` — exit 0, no output.
- `protocol/`: `forge build --sizes --force --offline` — exit 0; **101 files**, Solc **0.8.26**, forced compilation successful with existing warnings/lint notes. Log SHA-256 `0f5c941b2c07b6c069d3b423c6991c167ec6f7b4136f3c0d6fd856a0fb9061bd`.
- Toolchain: Forge **1.5.0-stable** (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Python **3.12.6**.

Runtime sizes exactly matched manifest 02:

| Contract | Runtime bytes | Initcode bytes | EIP-170 runtime margin |
|---|---:|---:|---:|
| EnsembleEpochController | 11,351 | 12,737 | 13,225 |
| EnsembleHook | 23,980 | 26,657 | 596 |
| EnsembleRouter | 21,116 | 21,534 | 3,460 |
| EnsembleVault | 10,319 | 13,046 | 14,257 |
| FiveRangeAllocationExecution | 14,172 | 14,202 | 10,404 |

## 6. Residual HOOK-5B, deployment, and oracle constraints

- **Cash synchronization:** HOOK-5B must provide an authorized, exactly reconciled owner-removal/exit ledger before later IDLE deposits after real removal can be supported. Current mismatch behavior remains fail closed.
- **Production exit:** no authenticated share burn, production residual ledger, claims adapter, last-holder settlement, or withdrawal availability is implemented or approved. Test-only re-inception and review-only cash restoration are not exit evidence.
- **Authenticated marks:** depositors still supply valuation marks directly. Shape, freshness, positivity, decimals, and source-identity checks do not authenticate economic truth; `minShares` alone is not fair-valuation protection. Production requires a separately reviewed oracle/authentication policy and canonical runtime/address verification.
- **Narrow token/inventory envelope:** native currency, rebasing, fee-on-transfer, underpaying, arbitrary callback tokens, unrecorded donations, claims/obligations, active-position valuation, and non-IDLE deposits remain unsupported or fail closed. No ERC-4626 compatibility or nonzero-rho/HWM policy is claimed.
- **Deployment/economics/submission:** no deployment, linked-runtime/address approval, user-funds availability, economic-security, outperformance, publication, submission, or submission-eligibility approval is granted.

No self-repair, root Git operation, network/RPC call, deployment, credential use, publication, or submission action occurred. Owned scratch probes/configuration and scratch evidence were removed. This report is the only retained repository addition from this review.

## Acceptance boundary

**APPROVED for quality/security acceptance of the exact repaired HOOK-5A bytes in manifest 02, with zero CRITICAL, IMPORTANT, or MINOR in-scope findings.** Cash synchronization, production exit, authenticated marks, deployment, economic approval, publication, and submission remain explicitly open and unapproved.
