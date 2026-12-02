# HOOK-5A implementation receipt

## Scope and outcome

Implemented the HOOK-5A two-token accounting-share vault, exact Router inventory updates, common-quote inception/later-deposit accounting, and independent synthetic benchmark supply accounting. The integration path deploys the real pinned `PoolManager`, `EnsembleRouter`, `EnsembleHook`, and `EnsembleVault` through `V4HarnessBase`.

No existing source, test, configuration, dependency, documentation, or manifest file was edited. No Git, network, RPC, deployment, credential, publication, or submission action was performed. Work is intentionally uncommitted.

**Production exit: NOT_IMPLEMENTED.** There is no production exit/withdraw/redeem entrypoint in this slice. The re-inception integration test uses a clearly named test-only harness to simulate a future fully settled exit; this is not production exit evidence.

## Product boundaries

- `EnsembleVault` is a custom Solmate ERC20 accounting-share contract, not ERC-4626. `asset()` and `totalAssets()` are absent and revert as unknown selectors.
- Both pool ERC20 atoms move directly from the depositor to the existing `EnsembleRouter`. Router and depositor balance deltas must exactly equal the declared amounts. Underpaying, fee-on-transfer, and reentrant behavior reverts the whole deposit.
- Deposits are admitted only while the real Hook phase is `IDLE` and the current epoch's `fiveRangeAllocationActive` is false. `FINALIZED`, active-position, and all other non-IDLE deposits are deliberately unsupported because active-position valuation is not admitted in HOOK-5A.
- Inception requires zero Router cash and empty inventory. Later deposits require actual Router balances to equal recorded cash exactly. Unrecorded donations or other balance mismatches are unsupported and revert rather than being approximated. Claims, obligations, and active-position inventory are not admitted.
- Marks are owner/user-supplied valuation evidence, not an authenticated oracle. Validation requires positive marks, decimals at most 36, nonzero source identity and time bounds, no future/stale mark, and exact immutable Vault quote decimals. Conversion reuses accepted `AllocationMath.quoteAtomic`; no pool spot price is substituted.
- Inception mints `S0 = openingQuote` to the depositor, sets the passive basket to the exact opening atoms, and sets synthetic benchmark supply to `S0`. Actual and benchmark opening NAV/share are both 1 quote atom.
- Later deposits use pre-flow actual and benchmark NAV/share independently. Actual and synthetic supplies each change once. Exact deposit atoms are added to actual cash and the passive basket, and per-flow floor remainders are emitted and accumulated.
- `rho()` is zero. `highWaterMark()` returns `available = false`; its numeric zero is only an unavailable sentinel. No fee, HWM initialization/advancement, crystallization, or nonzero-rho API was added.
- In the admitted cash-only state, actual and passive baskets are identical, so actual and synthetic supplies remain equal on the real integration path. Divergent actual/benchmark issuance is tested with controlled unequal inputs in `ReturnAccountingTest`; no active-position performance or reachable cash-only divergence is claimed.

## Exact new files and SHA-256

| File | SHA-256 |
|---|---|
| `protocol/src/types/VaultTypes.sol` | `b3e142f72579214571e2d89f40a8c39212a3fedba2f18e8e010ef6b94a9eba41` |
| `protocol/src/libraries/Inventory.sol` | `c6b56503401bef3ac486aff744ab0e00f010cdb8078ac5c389f1455f70587e0c` |
| `protocol/src/libraries/ReturnAccounting.sol` | `b8539e0fc58b70c7a11f34b974c24b5ac3c164775a5d57a62233c42429144c02` |
| `protocol/src/EnsembleVault.sol` | `86b993cb9f06ab7a888f31cb16fcd60c2d49381894a0b3a12ce1fe942ad28c8b` |
| `protocol/test/unit/Inventory.t.sol` | `12b7e866812a537589f654a7b9d4039cc5a0c6f619ad858d591eccf0dd9cf769` |
| `protocol/test/unit/ReturnAccounting.t.sol` | `308f7a7436921be7b3bf38d2c7a8a5de5d29c8f355b1f572873cefe78c128054` |
| `protocol/test/integration/TwoAssetDeposit.t.sol` | `bf3f862918082512f9971cc8a7fa49030d129079384710af11d2142264aee92f` |

Pre-edit hashes for all existing protocol sources, tests, `foundry.toml`, and `remappings.txt` were recorded in scratch and rechecked after implementation: every entry is unchanged.

## RED to GREEN evidence

Logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook-5a-kimi/`. Each initial RED was behavioral against a compilable throw-only interface, not a missing-symbol compile error. Guards introduced as part of an earlier vertical slice use the disclosed mutation procedure: focused pre-mutation PASS, remove only the named guard, behavioral RED, restore exact source, focused GREEN, and SHA-256 restoration check.

| Cycle | Behavior | RED log | GREEN log |
|---|---|---|---|
| 01 | `100000000 / 100 = 1000000` opening vector | `red-01-opening-vector.log` | `green-01-opening-vector.log` |
| 02 | Unequal benchmark supply 200 rejected | `red-02-opening-supply.log` | `green-02-opening-supply.log` |
| 03 | Two-token `7000000 / 7 = 1000000` vector | `red-03-two-token-vector.log` | `green-03-two-token-vector.log` |
| 04 | Exact inception inventory and benchmark supply | `red-04-inventory-inception.log` | `green-04-inventory-inception.log` |
| 05 | Later basket/supply update exactly once | `red-05-inventory-later.log` | `green-05-inventory-later.log` |
| 06 | Unrecorded cash rejected | `red-06-inventory-cash-only.log` | `green-06-inventory-cash-only.log` |
| 07 | Cleared-only re-inception and fresh generation | `red-07-inventory-reinception.log` | `green-07-inventory-reinception.log` |
| 08 | Opening quote mint and unit NAV/share | `red-08-accounting-inception.log` | `green-08-accounting-inception.log` |
| 09 | Independent pre-flow NAV and floor remainders | `red-09-accounting-later.log` | `green-09-accounting-later.log` |
| 10 | Mark positivity/time/source/decimal validation | `red-10-mark-validation.log` | `green-10-mark-validation.log` |
| 11 | Zero inception/flow/NAV/mint guards | `red-11-accounting-zero-guards.log` | `green-11-accounting-zero-guards.log` |
| 12 | Real two-token inception and inception hash | `red-12-vault-inception.log` | `green-12-vault-inception.log` |
| 13 | Real later deposit with changed marks | `red-13-vault-later.log` | `green-13-vault-later.log` |
| 14 | `minShares` atomic rejection, mutation-proven | `red-14-min-shares-mutation.log` | `green-14-min-shares.log` |
| 15 | Real non-IDLE phase rejection, mutation-proven | `red-15-phase-mutation.log` | `green-15-phase.log` |
| 16 | Zero rho, unavailable HWM, no ERC-4626 API | `red-16-rho-hwm.log` | `green-16-rho-hwm.log` |
| 17 | Vault cash-only wiring, mutation-proven | `red-17-inventory-mutation.log` | `green-17-inventory.log` |
| 18 | Immutable quote basis wiring, mutation-proven | `red-18-quote-basis-mutation.log` | `green-18-quote-basis.log` |
| 19 | Underpaying-token atomicity, mutation-proven | `red-19-underpaying-mutation.log` | `green-19-underpaying.log` |
| 20 | Mixed 6/18 decimal conversion, mutation-proven | `red-20-mixed-decimals-mutation.log` | `green-20-mixed-decimals.log` |
| 21 | Fresh re-inception generation, mutation-proven | `red-21-reinception-mutation.log` | `green-21-reinception.log` |
| 22 | Reentrant-token fail-closed behavior, mutation-proven | `red-22-reentrancy-mutation.log` | `green-22-reentrancy.log` |
| 23 | Zero-supply uncleared-inventory preview/deposit rejection | `red-23-uncleared-reinception.log` | `green-23-uncleared-reinception.log` |

Cycle 13 initially exposed a test-oracle scaling error (`1e12` atoms at a 2e18 mark produces two quote atoms, not one). The fixture was corrected to `5e11` atoms and rerun to GREEN without weakening production assertions.

## Added test identities (23)

### `InventoryTest` (4)

- `test_cashOnlyInventoryRejectsUnrecordedRouterBalanceDelta`
- `test_inceptionRecordsExactTwoTokenBasketAndBenchmarkSupply`
- `test_laterFlowUpdatesActualBasketAndSyntheticSupplyExactlyOnce`
- `test_reinceptionRequiresClearedInventoryAndCreatesFreshGeneration`

### `ReturnAccountingTest` (7)

- `test_accountingRejectsZeroInceptionFlowNavAndMint`
- `test_inceptionDepositMintsOpeningQuoteWithEqualUnitNav`
- `test_laterDepositUsesIndependentPreFlowNavAndRecordsFloorRemainders`
- `test_markValidationRejectsNonpositiveStaleFutureAndIncompatibleEvidence`
- `test_openingPerShareMatchesPlannedQuoteVector`
- `test_openingPerShareRejectsUnequalBenchmarkSupply`
- `test_twoTokenOpeningQuoteMatchesPlannedVector`

### `TwoAssetDepositTest` (7)

- `test_inceptionTransfersExactAtomsAndBindsActualAndBenchmarkSupply`
- `test_laterIdleDepositUsesChangedMarksAndIndependentSingleSupplyTransitions`
- `test_markQuoteDecimalsMustMatchImmutableVaultBasis`
- `test_minSharesRejectsPreviewAndDepositWithoutMovingAtoms`
- `test_nonIdleRealHookPhaseRejectsDeposit`
- `test_rhoIsZeroHwmUnavailableAndNoERC4626SingleAssetAPI`
- `test_unrecordedRouterCashIsUnsupportedAndCannotBeApproximated`

### Other real integration contracts (5)

- `MixedDecimalTwoAssetDepositTest.test_mixedSixEighteenDecimalsUseExactAtomicQuoteConversion`
- `UnderpayingTwoAssetDepositTest.test_underpayingTokenRevertsWholeTwoTokenDepositAtomically`
- `ReinceptionTwoAssetDepositTest.test_clearedZeroSupplyStateReinceptsWithFreshGenerationAndHash`
- `ReinceptionTwoAssetDepositTest.test_zeroSupplyWithUnclearedInventoryRejectsPreviewAndDeposit`
- `ReentrantTwoAssetDepositTest.test_reentrantTokenDepositFailsClosedWithoutStateMutation`

A programmatic baseline/final identity comparison found 165 baseline identities, 188 final identities, 23 additions, and zero removed identities.

## Verification commands and results

All Forge commands ran from `protocol/`; Python ran separately from the workspace root.

- Baseline `forge test -vvv`: **165 passed, 0 failed, 0 skipped**.
- Focused `Inventory.t.sol`: **4 passed**.
- Focused `ReturnAccounting.t.sol`: **7 passed**.
- Focused `TwoAssetDeposit.t.sol`: **12 passed** across five integration contracts.
- Final `forge test -vvv`: **188 passed, 0 failed, 0 skipped**.
- `python3 -m unittest discover -s tools/tests -v`: **77 passed, 0 failed** (`Ran 77 tests ... OK`). This is the actual current full Python discovery count, not the preflight's narrower 18-test count.
- `forge fmt --check` on all seven new Solidity files: **PASS**.
- `forge build --sizes --force`: **PASS**, Solc 0.8.26.

Toolchain: Forge `1.5.0-stable` (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Python `3.12.6`.

## Runtime size evidence

Sizes are runtime bytes / initcode bytes. Existing production values exactly match the pre-edit baseline.

| Contract | Baseline | Final | Runtime margin |
|---|---:|---:|---:|
| `EnsembleEpochController` | 11351 / 12737 | 11351 / 12737 | 13225 B |
| `EnsembleHook` | 23980 / 26657 | 23980 / 26657 | 596 B |
| `EnsembleRouter` | 21116 / 21534 | 21116 / 21534 | 3460 B |
| `EnsembleScoring` | 3348 / 3374 | 3348 / 3374 | 21228 B |
| `FiveRangeAllocationExecution` | 14172 / 14202 | 14172 / 14202 | 10404 B |
| `EnsembleVault` (new) | N/A | 10370 / 13097 | 14206 B |

`Inventory` and `ReturnAccounting` are internal libraries with 16-byte runtime stubs; their logic is inlined into consumers.

## Remaining limits and review status

- Production exit remains **NOT_IMPLEMENTED**; no exit availability, residual settlement, or last-holder claim is asserted.
- No active-position valuation, claim/obligation admission, performance fee, HWM transition, TWR supply transition, deployment, or economic outperformance claim is included.
- Marks are unauthenticated valuation inputs. A production oracle/authentication policy remains a separate trust-boundary decision.
- The test-only re-inception harness proves fresh-generation behavior after a simulated cleared state, not a production exit path.
- Local implementation gates are complete. Coordinator rerun and independent specification then quality/security reviews remain required before acceptance.
