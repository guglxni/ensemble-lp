# HOOK-5B Repair 01 — S01/S02 execution receipt

**Status: repair evidence only; not accepted.** Fresh specification review must run first, followed by fresh quality/security review. This receipt makes no deployment, availability, economic, publication, or submission claim.

## Binding inputs and scope

- Design: `verification/HOOK-5B-DESIGN.md`, SHA-256 `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4`.
- Current review manifest: `verification/HOOK-5B-REVIEW-MANIFEST.json`, SHA-256 `0c09d25e5449d17415305c167c0b096bd34ae4585fbd4fefc0c665f91ad7bb6e`.
- Failed specification review: `verification/HOOK-5B-SPEC-REVIEW.md`, SHA-256 `d7d649d67845461f2c3301e7da1f944e12f698f4cbf2e3761ab1a54ff81c8d92`.
- Pre-change owned-file backup and hashes: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook5b-repair01-owned-backup/`.
- No root Git, network, RPC, deployment, credential, publication, submission, demo, tools, manifest, dependency, or configuration write was performed. The demo suite was not run while the demo writer was active.

## S01 — canonical event evidence

### Production schema

`DirectExitEvidenceLib` is a linked, stateless library. Its delegatecall-based library entrypoints preserve the Router or Vault as the event emitter; the event tests assert the exact emitter address as well as topics and data.

- Router: `DirectExitEvidence(bytes32 indexed operationDigest, uint64 indexed epoch, ExitInventoryKind indexed inventoryKind, DirectExitOperation operation, DirectExitReceipt receipt)`. This carries the complete canonical operation and technical receipt, not only the returned Vault receipt.
- Vault: `DirectExit(bytes32 indexed operationDigest, address indexed shareOwner, address indexed recipient, VaultExitEventData data)`.
- `VaultExitEventData` binds operation digest, epoch, inventory kind, burned/before supply, both payouts, both Router residuals, actual and benchmark supply after, inventory hashes before/after, support hashes before/after, support version after, generation, inception hash, typed comparator evidence, exact-closure flag, and active comparator availability.
- `ComparatorAvailabilityChanged` binds generation, inception hash, operation digest, availability, `ComparatorEvaluationStatus`, and `ComparatorQuarantineReason`.
- `ComparatorQuarantined` binds the same operation/generation/inception identity plus the complete before snapshot, typed withdrawal evidence, and reason.
- Every evaluated attempt emits `ComparatorWithdrawalEvaluated` with the complete common mark, actual entitlement/withdrawal/residue, synthetic burn/remainder, and application bit.
- Every applied partial exact-proportional transition emits `ComparatorExactWithdrawal` with quote/supply before and after, zero synthetic withdrawal remainder, and the unchanged scaled deposit accumulators.
- Every full exit emits `ComparatorRetired` with the complete `ComparatorRetirementRecord`, including before/after-attempt snapshots and typed withdrawal evidence. Retirement and active comparator clearing are unconditional; exact closure remains separate historical evidence.

`ComparatorQuarantineReason` now distinguishes `NOT_REQUESTED`, `UNAVAILABLE`, `ZERO_SYNTHETIC_BURN`, `NONZERO_SYNTHETIC_WITHDRAWAL_REMAINDER`, `EVALUATED_REJECTED`, `EXACT_PROPORTIONAL_APPLIED`, and `EXACT_CLOSURE`. A positive evaluated flow with zero burn is never collapsed into the nonzero-remainder reason.

### Exact event tests

`DirectExitEventsTest` derives event signatures from ABI-equivalent local declarations and asserts exact emitter, indexed topics, and encoded payloads for:

- applied exact-proportional exit and exact-withdrawal evidence;
- evaluated zero-burn and nonzero-synthetic-remainder rejections;
- unavailable and not-requested paths, including absence of numeric evaluated events where required;
- exact full closure and unconditional retirement;
- evaluated closure failure with retained retirement evidence.

Initial behavioral RED is retained in `hook5b-repair01-events-red.log`; the canonical events were absent. Focused GREEN is `hook5b-repair01-events-green.log`. The final full-suite JSON supersedes the intermediate focused run.

## S02 — executed behavior and recovery matrix

The following are executed real pinned-v4/ERC20 paths, not test-name placeholders:

- Canonical K5 and residual-aware legacy removal retain defensive zero-liquidity rows, skip only their core calls, and preserve canonical/original hashes.
- Three successive K1 partial exits use intervening opposite swaps, refreshed supply and residual rows, new support versions, unique claims/obligations, consumed-ID replay rejection, and a final full exit with zero supported residuals.
- Center owner removal with no prior partial performs exact-proportional K0 synchronization and a later same-generation deposit. A second center path performs partial exit, finalized increase/reduce from residual liquidity, owner removal, K0 sync, and later deposit.
- Five-range partial exit, residual-aware legacy removal, K0 sync, and later same-generation deposit preserve original allocation evidence.
- Exact comparator assertions cover token-leg subtraction, synthetic burn, zero synthetic remainder, preserved `Q/S`, unchanged exit-time `R_A/R_S`, and independently computed later-deposit actual/synthetic mints and deposit residues.
- No-update K0 synchronization still quarantines the comparator and blocks later deposits. Last-holder K0 full exit after owner removal pays all actual residual cash, retires/clears the generation, and permits fresh inception.
- Full-exit negative injection independently covers token0/token1 cash underpayment, token0/token1 claim overpayment, token0/token1 obligation underpayment, token0/token1 cross-token donation, and post-burn residual liquidity. Every case checks exact failure class, complete rollback, and a benign successful retry.
- Extreme core fixtures exercise `uint128` liquidity/core `SafeCastOverflow` boundaries on partial, full, and five-range paths, followed by measured supported retries.
- Two real fuzz tests run 32 cases each over K1 `B/T`, dust, swaps and full boundaries, and K0 claims/obligations/full boundaries. Existing mixed 6/18-decimal production tests remain and now also have operation-gas coverage.
- `test_crossFlowOverflowZeroFlowAndZeroResidueControls` now includes a real full-width quotient-overflow vector (`2^249` token amounts, `2^250` actual supply, `2^200` synthetic supply/burn) and a real zero-denominator vector, both returning `UNAVAILABLE` without blocking technical settlement.
- `test_exactFullComparatorClosureAndFailureControls` now independently exercises nonzero actual withdrawal residue, nonzero synthetic supply/basket, nonzero synthetic withdrawal remainder, and independent nonzero `R_A`/`R_S`, plus real full-exit retirement/reinception controls.
- `test_revertingShortOverpayingAndWrongTokenClaimsRollback` now executes reverting, short, lying, overpaying, and wrong-token claims with state/balance rollback and an exact benign retry after each.

### First-pass and mutation-sensitivity evidence

Already-implemented branches were not reported as behavioral RED. Their first meaningful coverage runs were recorded as passes after fixture/compiler corrections. Bounded production mutations supplied failure sensitivity where coverage was added:

| Control | Mutated guard | Expected result | Restored evidence |
|---|---|---|---|
| Canonical zero row | `DirectExitExecution`: zero-liquidity skip disabled | `hook5b-repair01-zero-execution-mutation-red.log` FAIL | `hook5b-repair01-matrix-restored-green.log` PASS |
| Legacy zero row | `DirectExitLegacy`: zero-liquidity skip disabled | `hook5b-repair01-zero-legacy-mutation-red.log` FAIL | same restored matrix PASS |
| Cash/donation residual | final supported-token residual guard disabled | `hook5b-repair01-residual-cash-mutation-red2.log` FAIL | `hook5b-repair01-residual-restored-green.log` PASS |
| Post-claim residual liquidity | Router actual-versus-receipt center residual check disabled | `hook5b-repair01-residual-router-mutation-red.log` FAIL | same restored residual PASS |
| Fuzz burn oracle | partial `mulDiv(B,L,T)` result incremented by one | `hook5b-repair01-fuzz-burn-mutation-red.log` FAIL | `hook5b-repair01-fuzz-restored-green.log` PASS |

Two calibration attempts are not counted as sensitivity proofs: the first donation mutation failed earlier in transfer reconciliation, and disabling the execution library's pre-claim residual-L check did not affect the post-claim injection because the Router performs the relevant final actual-liquidity check. The fixtures were corrected and the effective Router mutation above was then captured. `DirectExitExecution.sol` and `DirectExitLegacy.sol` final hashes equal their pre-mutation backup hashes.

Focused GREEN logs also include `hook5b-repair01-claim-matrix-green.log`, `hook5b-repair01-overflow-zero-green.log`, `hook5b-repair01-closure-matrix-green4.log`, `hook5b-repair01-numeric-green3.log`, and `hook5b-repair01-fuzz-first-pass.log`.

## Final verification gates

All Forge commands ran from `protocol/` with the frozen offline toolchain.

| Gate | Command | Result |
|---|---|---|
| Full Forge JSON | `forge test -vvv --json --offline` | **254 Success, 0 failed, 0 skipped** |
| Identity preservation | programmatic baseline/final JSON comparison | **233/233 preserved; 21 added; 0 missing; 0 status changes; 0 duplicates** |
| Formatting | `forge fmt --check` | PASS, empty diff |
| Forced sizes | `forge build --force --sizes --offline` | PASS, Solc 0.8.26 |
| Python helpers | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` from repository root | **77/77 OK**, including 18 math-fixture tests |
| Normal operation gas | `forge test --match-contract 'DirectExitGas|DirectExitMixedDecimalTest' -vv --offline` | PASS, 33 operation labels |
| Separate gas report | same selection with `-vv --gas-report --offline` | PASS, same 33 labels |

Final JSON: `hook5b-repair01-final-forge.json`, SHA-256 `db1c13fc47942dee2345ea5206d2dfada914b5336b5f6cd015b2c57912d22fbd`. Identity details: `hook5b-repair01-final-identities.json`.

### Forced runtime sizes

| Contract/library | Runtime bytes | Margin to 24,576 |
|---|---:|---:|
| EnsembleHook | 24,318 | 258 |
| EnsembleRouter | 24,095 | 481 |
| EnsembleVault | 24,064 | 512 |
| DirectExitEvidenceLib | 8,940 | 15,636 |
| DirectExitExecution | 15,258 | 9,318 |
| DirectExitLegacy | 15,063 | 9,513 |

Size log: `hook5b-repair01-final-sizes.log`, SHA-256 `aaaed6b599e8663343f180deb53b86a5f33b63f298c0dfb612dd493bd1549e3b`. The build is **not warning-free**: the log retains existing compiler mutability warnings and Forge lint warnings/notes, including the existing divide-before-multiply warning, unsafe-typecast warnings in test fixtures, and pre-existing naming/assembly notes. No check or event was weakened to obtain these sizes.

Other final log hashes:

- `hook5b-repair01-final-fmt.log`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty file).
- `hook5b-repair01-python77.log`: `4882e65ed0cd3e00e87edab948f05f0954b1dd667d19e8ded7d676f6ee46d486`.
- `hook5b-repair01-gas-normal-final.log`: `e5f2d65480553865de1dbe639df3cb0f199915b94bfcb3288c49cc4a67e31cac`.
- `hook5b-repair01-gas-report-final.log`: `8131135f1c615a507b74ae132c6372f8938bcda4eb6a3443618addba645b6f42`.

## New Forge identities (21)

```text
test/integration/DirectExitEvents.t.sol:DirectExitEventsTest::test_comparatorEventsCoverUnavailableNotRequestedExactClosureAndRetirement()
test/integration/DirectExitEvents.t.sol:DirectExitEventsTest::test_comparatorEventsDistinguishEvaluatedRejectionsAndReasons()
test/integration/DirectExitEvents.t.sol:DirectExitEventsTest::test_exactClosureEventRetainsUnconditionalRetirementEvidence()
test/integration/DirectExitEvents.t.sol:DirectExitEventsTest::test_routerAndVaultCanonicalEventsBindCompleteAppliedExitEvidence()
test/integration/DirectExitFuzzMatrix.t.sol:DirectExitFuzzMatrixTest::testFuzz_realCashClaimsObligationsAndFullBoundaryMatrix(uint256,uint256,uint256)
test/integration/DirectExitFuzzMatrix.t.sol:DirectExitFuzzMatrixTest::testFuzz_realCenterPartialDustSwapAndFullBoundaryMatrix(uint256,uint256)
test/integration/DirectExitGasMatrix.t.sol:DirectExitGasMatrixTest::test_gasAdversarialTokenMatrixSeparateLabels()
test/integration/DirectExitGasMatrix.t.sol:DirectExitGasMatrixTest::test_gasClaimsObligationsDustRepeatedPartialsAndFullAfterPartials()
test/integration/DirectExitGasMatrix.t.sol:DirectExitGasMatrixTest::test_gasComparatorOutcomeMatrix()
test/integration/DirectExitGasMatrix.t.sol:DirectExitGasMatrixTest::test_gasOwnerRemovalK0RecoveryMatrix()
test/integration/DirectExitMixedDecimal.t.sol:DirectExitMixedDecimalTest::test_measureMixedSixEighteenPartialAndFullExit()
test/integration/DirectExitNumericBoundary.t.sol:DirectExitNumericBoundaryTest::test_extremeCoreNumericBoundariesFailClosedWithSupportedRetry()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_centerPartialIncreaseReduceRemovalThenK0SyncAndLaterDeposit()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_centerRemovalWithoutPriorPartialRequiresK0CashSync()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_fiveRangePartialRemovalThenK0SyncAndLaterDeposit()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_k0SyncWithoutComparatorUpdateStillBlocksLaterDeposit()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_lastHolderK0FullExitAfterRemovalPaysResidualAndReincepts()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_legacyRemovalSkipsDefensiveZeroRows()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_repeatedPartialExitsUseNewSupplyResidualsAndNoDoubleClaims()
test/integration/DirectExitRepairMatrix.t.sol:DirectExitRepairMatrixTest::test_zeroLiquidityResidualRowsAreSkippedNotOmitted()
test/integration/DirectExitResidualMatrix.t.sol:DirectExitResidualMatrixTest::test_fullExitResidualDetectsEverySupportedAssetLeg()
```

## Operation-level gas table

Values are `gasleft()` around the actual external `vault.exit` call, except the two explicitly named deposit rows. Calldata encoding and `vm.prank` occur before the first `gasleft()`. Normal and `--gas-report` runs are separate. These are local fixture measurements, not a universal worst-case or deployment availability claim.

| Operation label | Normal | `--gas-report` |
|---|---:|---:|
| K0_partial_gas | 308090 | 409006 |
| K0_full_gas | 569670 | 676898 |
| K1_partial_gas | 406619 | 573395 |
| K1_full_gas | 687630 | 816230 |
| K5_partial_gas | 817838 | 1033186 |
| K5_full_gas | 1098565 | 1250901 |
| K5_crossed_partial_gas | 879943 | 1119991 |
| K5_crossed_full_gas | 1159646 | 1315882 |
| gas-k1-dust-claims-obligations | 608209 | 779013 |
| gas-k1-repeat-partial-1 | 495247 | 713159 |
| gas-k1-repeat-partial-2 | 495429 | 713365 |
| gas-k1-full-after-partials | 833322 | 989270 |
| gas-mixed-6-18-k5-partial | 817389 | 1032533 |
| gas-mixed-6-18-k5-full | 1178324 | 1322480 |
| gas-comparator-exact-proportional | 339727 | 453283 |
| gas-comparator-zero-flow | 324925 | 409209 |
| gas-comparator-zero-burn-quarantine | 342046 | 445190 |
| gas-comparator-nonzero-burn-remainder | 342180 | 445324 |
| gas-comparator-not-requested | 308510 | 409426 |
| gas-comparator-invalid-mark-unavailable | 319640 | 422724 |
| gas-comparator-forced-revert-overflow | 328715 | 431727 |
| gas-comparator-evaluated-leg-rejection | 342212 | 445368 |
| gas-comparator-exact-closure | 861129 | 927485 |
| gas-comparator-nonzero-deposit-history-closure-failure | 980511 | 1042867 |
| gas-later-deposit-accumulator-continuation | 51564 | 180280 |
| gas-center-removal-k0-remaining-sync | 321259 | 453315 |
| gas-center-removal-k0-last-holder-full | 704883 | 789751 |
| gas-five-removal-k0-remaining-sync | 321612 | 453668 |
| gas-owner-removal-fresh-inception-deposit | 406752 | 536792 |
| gas-adversarial-token-k0-partial | 355304 | 460220 |
| gas-adversarial-token-k0-full | 573112 | 693940 |
| gas-adversarial-token-k1-partial | 455744 | 626520 |
| gas-adversarial-token-k1-full | 692972 | 835172 |

The adversarial rows use separately labelled exact but instrumented token runtimes with a transfer counter; they are not mixed into the direct supported-token rows. Machine-readable values and log hashes are in `hook5b-repair01-gas-values-final.json`.

## Final source hashes

| File | SHA-256 |
|---|---|
| `protocol/src/EnsembleVault.sol` | `f2d35e1c03e9a10e281464fee00faa291826dce6bbc7b0b953fe404a36c02585` |
| `protocol/src/EnsembleRouter.sol` | `e6d61cd26978810fd18e1b98c0b9e0cca5fa0391b75c4a200aeba700b4aee247` |
| `protocol/src/types/VaultTypes.sol` | `4cf8b1b201ac3d6d4901944dbac1f48b1786a3bbe2f4c74acc65aa5007bf48c3` |
| `protocol/src/libraries/DirectExitEvidence.sol` | `d3914ed4bf99c1583a54bf51eda661d317db59a89a31386c7ae7024c29f83237` |
| `protocol/src/libraries/DirectExitExecution.sol` | `4930cc6ca8b5ff3f96c0fe88da9f68921f0bdb4a731e6e74f3e37855f22c82ff` |
| `protocol/src/libraries/DirectExitLegacy.sol` | `102dae1a780d32b39fec0eb22cb572f7467f7966281e0822e90e5f04e78623d9` |
| `protocol/test/fixtures/DirectExitAdversaries.sol` | `04293032c06d184df554413b315e3c135b375a2718b0ce4619af0a1793b7edff` |
| `protocol/test/integration/DirectExitEvents.t.sol` | `111eeed8ce3e6b3f11d009457a924461fa72655be6a72d84d9d3d8a4f82e61cc` |
| `protocol/test/integration/DirectExitRepairBase.t.sol` | `3b30408d4eea3ea3bf4b7a08f2d9e0b2bff843b476f87e94af2287155aeb19b8` |
| `protocol/test/integration/DirectExitRepairMatrix.t.sol` | `0ceb78a645080fb7889da385da5283f06031f515c7c6f7e923f213df577f52d8` |
| `protocol/test/integration/DirectExitResidualMatrix.t.sol` | `ec1cf7fec6c8ca613cedfd8163e03c46980516044acb96d7f13e237ad1cd6b0f` |
| `protocol/test/integration/DirectExitNumericBoundary.t.sol` | `e27feea2c382ee8a67299f8c9f0693a9c65b6fdfac6c583acb87d8b7591958f3` |
| `protocol/test/integration/DirectExitFuzzMatrix.t.sol` | `32303bcd4e966e0f963f8e36285b1a25c4ecbef187218a9d4be4c85038bc0d06` |
| `protocol/test/integration/DirectExitGasMatrix.t.sol` | `58f10cb2ab7faed1111ed7a03c1e3555d8f09a04175d4dd4ada62e40f2af6b76` |
| `protocol/test/integration/DirectExitComparator.t.sol` | `8172bb3c8b8f6ed6c9c575fb01c3dda04ce06284e24f1bd811b1a7f0e791ee89` |
| `protocol/test/integration/DirectExitFailureRecovery.t.sol` | `91377231b937ab46864ea962419032969ae876596f3a07c06a24012f851e1e01` |
| `protocol/test/integration/DirectExitGas.t.sol` | `2c4fa4008c8ccc55cda5ab4107ba6e64fda8c8c8a2f50d422a7169f4b1329bd8` |
| `protocol/test/integration/DirectExitMixedDecimal.t.sol` | `7fd2fd41a1e873b81aaa8d989300a6fa672fd5226aa159dd2046d212e983c2f1` |

## Remaining gates

- Coordinator integration with the separate demo writer, followed by any required integrated demo/replay gates.
- Fresh specification review of this exact repair, then fresh quality/security review. This receipt is not self-acceptance.
- Deployment-specific token runtimes, PoolId/tick layout, linked library addresses, target-chain gas limit/reserve, organic fee-growth wraparound, and production availability remain separately gated.
