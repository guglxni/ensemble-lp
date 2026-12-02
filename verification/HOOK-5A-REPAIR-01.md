# HOOK-5A Repair 01 — full-precision later-deposit issuance

## Scope and outcome

Repaired the IMPORTANT non-divisible NAV/share overmint identified in `verification/HOOK-5A-QUALITY-REVIEW.md`. The binding policy and `ReturnAccounting.laterDeposit` now use independent full-precision actual and synthetic issuance ratios with one final floor. The real Vault regression changes the reported vector from an incorrect 150-share mint to 100 shares and preserves both holders' marked entitlements.

Local implementation and verification are complete. This is a repair receipt, not a self-review or acceptance verdict. The coordinator must rebind the manifest and obtain fresh specification review followed by quality/security review.

**Production exit: NOT_IMPLEMENTED.** No exit, deployment, user-funds availability, economic-security, outperformance, publication, submission, or submission-eligibility approval is claimed.

Only the four authorized existing files were edited; this receipt is the sole new repository file. No Git, network, RPC, deployment, credential, publication, submission, dependency, configuration, manifest, demo, or HOOK-5B design action occurred.

## Exact policy correction and rationale

MATH §6.2 and §6.4 replace the unsafe nested-floor rule:

```text
p = floor(preFlowNav / preFlowSupply)
mint = floor(flowQuoteAtomic / p)
```

with the independent rules:

```text
actualMint     = floor(flowQuoteAtomic * actualSupplyPre / actualNavPre)
syntheticMint  = floor(flowQuoteAtomic * benchmarkSupplyPre / benchmarkNavPre)
```

Both use checked pinned `FullMath.mulDiv`, so the product is full precision and issuance has exactly one final floor. Floored NAV/share remains diagnostic and positive-availability evidence; it is not an issuance denominator. Actual and synthetic supplies still change once independently, exact deposit atoms update actual cash and the passive basket, and no TWR, fee, or HWM transition occurs. Inception behavior is unchanged.

The selected remainder policy is exact and overflow safe:

```text
actualRemainder    = (flowQuoteAtomic * actualSupplyPre) mod actualNavPre
syntheticRemainder = (flowQuoteAtomic * benchmarkSupplyPre) mod benchmarkNavPre

flowQuoteAtomic * actualSupplyPre
  = actualMint * actualNavPre + actualRemainder
0 <= actualRemainder < actualNavPre
```

The synthetic identity is analogous. These are scaled quote-share numerator residues in quoteAtomic-times-share units, not quoteAtomic or directly spendable token balances. `ReturnAccounting` documents this receipt semantics and uses an assembly `mulmod` helper, whose EVM operation evaluates the full-precision product without a 256-bit intermediate overflow.

For the review vector, inception 50 + 50 at marks 1,1 creates NAV/supply 100/100. At marks 1,2, pre-flow NAV is 150 and deposit 0 + 75 has flowQuote 150:

- old actual/synthetic mint: 150; opening-holder post-flow entitlement: 120; new-depositor entitlement: 180;
- corrected actual/synthetic mint: `floor(150*100/150) = 100`; post-flow NAV/supply is 300/200; both opening-holder and new-depositor entitlements are 150.

The divisible control NAV 200, supply 100, flow 100 still mints 50 with zero remainder and no dilution.

## Implementation

`protocol/src/libraries/ReturnAccounting.sol`:

- imports pinned `v4-core/src/libraries/FullMath.sol`;
- computes actual and synthetic mint directly from pre-flow totals;
- retains positive supply, NAV, flow, mint, and floored-NAV/share guards;
- records exact full-precision numerator remainders;
- leaves inception, mark validation, quote conversion, and evidence identities unchanged.

`EnsembleVault`, `Inventory`, and `VaultTypes` source bytes were not edited. Their existing single supply transitions, exact atom updates, receipt fields, and remainder accumulation now consume the corrected evidence.

## RED to GREEN evidence

Owned backup and logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook-5a-repair-01/`. The four owned pre-edit files and SHA-256 sums were backed up before any edit. Baseline Forge execution was 188 Success, 0 failed, 0 skipped, 188 unique identities.

Both tests were added before policy or production edits and run against the original implementation.

| Cycle | Behavioral RED against original code | Focused GREEN after repair |
|---|---|---|
| Unit non-divisible actual + synthetic | `red-01-unit-nondivisible.log`: actual 150 != 100; returned synthetic 150, while the independent correct result is 93. SHA-256 `5cef74075e71b3b3e703c25f60ab53781b9544bd748643bc331864d7453a3e85`. | `green-01-unit-nondivisible.log`: 1 passed; actual 100, synthetic 93, actual remainder 0, synthetic remainder 120; divisible control 50/50. SHA-256 `db5d267ea3d430ae835fcc8afed08a063e6845219be27cc126b68d7541f28798`. |
| Real Vault exact 150-vs-100 vector | `red-02-vault-nondivisible-final.log`: actual/synthetic 150 != 100; logs record opening entitlement 120 and depositor entitlement 180. The divisible control minted 50. SHA-256 `3f89bb62c07ae2563c7b4fdab3eb138c71e552319233c4fd5ebcf8b55eb20e31`. | `green-02-vault-nondivisible.log`: 1 passed; actual/synthetic 100, supplies 200, exact cash/basket 50/125, both entitlements 150. SHA-256 `c907702137366ec07732ffe15233f4be2e072f47401ad5e17e226a76e2397080`. |

The first two integration attempts stopped at fixture errors (`InvalidInception`, then a minShares error caused by memory-struct aliasing). Those logs are retained but are not counted as behavioral RED. Fixing only the fixture produced the final intended 150-versus-100 RED above.

Intentional existing-oracle updates were limited to remainder semantics:

- `test_laterDepositUsesIndependentPreFlowNavAndRecordsFloorRemainders`: actual and synthetic remainders 1 -> 100; mints remain 15 and 10.
- `test_laterIdleDepositUsesChangedMarksAndIndependentSingleSupplyTransitions`: per-flow and accumulated actual/synthetic remainders 1 -> 7,000,000; mints and supplies remain 3,500,000 and 10,500,000.

No prior test identity was renamed or deleted.

## Added test identities and count proof

Exactly two identities were added:

1. `test/unit/ReturnAccounting.t.sol:ReturnAccountingTest::test_laterDepositUsesSingleFullPrecisionFloorForNonDivisibleNav()`
2. `test/integration/TwoAssetDeposit.t.sol:TwoAssetDepositTest::test_laterIdleDepositNonDivisibleNavMintsProportionallyWithoutDilution()`

Programmatic baseline/final comparison: 188 baseline + 2 additions = **190 final**, 190 unique, 190 Success, 0 failed, 0 skipped, zero removed or unexpected identities.

## Final verification commands and results

All Forge commands ran separately from `protocol/`; Python ran separately from the repository root.

- `forge test --json --offline` — exit 0; **190 passed, 0 failed, 0 skipped**. JSON SHA-256 `ac9d32c0c3ca4a9703d11ed88c7c908da7a94f9615bcb2ea0ba8c221c7c27a44`.
- `forge fmt --check` — exit 0, no output.
- `forge build --sizes --force --offline` — exit 0; 101 files, Solc 0.8.26, forced compilation successful with the pre-existing warnings/lint notes. Log SHA-256 `743da75653b08bf47592ba7d4f44b6e086e97973f294d6e9aabcaa860eba4b72`.
- `python3 -m unittest discover -s tools/tests -v` — exit 0; **77/77 passed, OK** on the integrated tree, including a final post-receipt rerun. No demo README failure or isolated accepted-surface fallback was needed. Final log `python-final-after-receipt.log` SHA-256 `e2a6de08d5c88716c6371267356c823bfb7997f04218661f5108e7d51370ba73`.
- Focused real-Vault `--gas-report` — exit 0, 1 passed. Log SHA-256 `d60cff41bb52b0e62b519ef9170f36ebbc80d6a378799b7c163b2c6f3ce28ff2`.

Toolchain: Forge 1.5.0-stable (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Python 3.12.6.

## Final source hashes and integrity

| File | Pre-edit SHA-256 | Final SHA-256 |
|---|---|---|
| `MATH.md` | `ffae9af6e111847f5f3e0ed257260b55ff4bc340edeb27bac31540970666aa10` | `c14dc327ab647dffb308cd68506cbc648bd3fdfd1a493590444dbfa37a2b91e2` |
| `protocol/src/libraries/ReturnAccounting.sol` | `b8539e0fc58b70c7a11f34b974c24b5ac3c164775a5d57a62233c42429144c02` | `4db7149cfb6d5b8b244069bf45c633b2c72cd3edc0fcc7de44d3c73f8ecf9580` |
| `protocol/test/unit/ReturnAccounting.t.sol` | `308f7a7436921be7b3bf38d2c7a8a5de5d29c8f355b1f572873cefe78c128054` | `a4e0f3a544a30e1283dc1ead4cd0aef08153523dc6b91e9ea807520d8a447a15` |
| `protocol/test/integration/TwoAssetDeposit.t.sol` | `bf3f862918082512f9971cc8a7fa49030d129079384710af11d2142264aee92f` | `b021735f41808ef5c41c80d497123558d4ff247fa8705d1725fe45a27a53d34e` |

Unchanged production/support hashes:

| File | SHA-256 |
|---|---|
| `protocol/src/EnsembleVault.sol` | `86b993cb9f06ab7a888f31cb16fcd60c2d49381894a0b3a12ce1fe942ad28c8b` |
| `protocol/src/EnsembleRouter.sol` | `194e46d06ed8fcf3339ff136cef7cae5370a18f45039828d17e155f5abed4754` |
| `protocol/src/EnsembleHook.sol` | `a80703c8e5f5c6bc0118c27f0d81cd69801127e4f63e3a1a1b92619abab32ef5` |
| `protocol/src/EnsembleEpochController.sol` | `3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de` |
| `protocol/src/libraries/Inventory.sol` | `c6b56503401bef3ac486aff744ab0e00f010cdb8078ac5c389f1455f70587e0c` |
| `protocol/src/types/VaultTypes.sol` | `b3e142f72579214571e2d89f40a8c39212a3fedba2f18e8e010ef6b94a9eba41` |

A programmatic check of all 15 HOOK-5A manifest file entries found 11 unchanged, exactly the four authorized changes above, zero unexpected changes, and zero missing files. The manifest itself was not rebound.

## Gas and runtime size

Normal focused whole-test gas (including setup/deployment): unit 25,587; real-Vault regression 3,006,230. The corresponding original-code RED whole-test values were 17,982 and 2,928,452; these are regression evidence, not product-call benchmarks.

The instrumented real-Vault gas report measured three `deposit` calls (inception, divisible control, non-divisible repaired flow): min 182,491; average 289,747; median 182,491; max 504,260. Two `previewDeposit` calls averaged 84,096. Instrumented whole-test gas was 3,790,868 and is kept separate from the normal run.

Runtime/initcode bytes:

| Contract | Baseline | Final | Change | Final EIP-170 runtime margin |
|---|---:|---:|---:|---:|
| `EnsembleEpochController` | 11,351 / 12,737 | 11,351 / 12,737 | 0 / 0 | 13,225 B |
| `EnsembleHook` | 23,980 / 26,657 | 23,980 / 26,657 | 0 / 0 | 596 B |
| `EnsembleRouter` | 21,116 / 21,534 | 21,116 / 21,534 | 0 / 0 | 3,460 B |
| `EnsembleVault` | 10,370 / 13,097 | 10,319 / 13,046 | -51 / -51 | 14,257 B |
| `FiveRangeAllocationExecution` | 14,172 / 14,202 | 14,172 / 14,202 | 0 / 0 | 10,404 B |

Only Vault runtime changed, from the inlined `ReturnAccounting` logic. `ReturnAccounting` remains a 16-byte internal-library stub.

## Remaining HOOK-5B and production limits

- **Cash synchronization remains mandatory:** owner allocation/removal does not synchronize `Inventory.State.cash0/cash1`; later IDLE deposits after real removal can fail closed against stale recorded cash. HOOK-5B still needs an authorized, exactly reconciled removal/exit ledger before those deposits are supported.
- **Production exit remains NOT_IMPLEMENTED:** no authenticated share burn, residual ledger, claims adapter, last-holder settlement, or production withdrawal availability is asserted. Test-only snapshot/re-inception controls are not exit evidence.
- **Oracle/authentication blocker remains:** depositors supply valuation marks directly. Shape, freshness, positivity, and source-identity checks do not authenticate economic truth. Production needs a separately reviewed oracle/authentication policy and canonical runtime/address verification; `minShares` alone is not fair-valuation protection.
- The narrow token/inventory envelope is unchanged: native currency, rebasing, fee-on-transfer, underpaying, arbitrary callback tokens, unrecorded donations, claims/obligations, active-position valuation, and non-IDLE deposits remain unsupported or fail closed. No ERC-4626 compatibility is claimed.
- No TWR/fee/HWM transition was added. `rho=0` and unavailable HWM behavior remain unchanged.
- Coordinator manifest rebinding and fresh independent specification then quality/security reviews remain required before HOOK-5A acceptance.
