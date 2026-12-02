# HOOK-5B implementation receipt

**Status: LOCAL PROTOCOL IMPLEMENTATION COMPLETE; COORDINATOR REBIND AND INDEPENDENT REVIEWS REQUIRED.**
This is not self-acceptance, deployment approval, oracle approval, economic approval, publication, or submission evidence. The protocol Forge/Python/format/size/gas gates pass. The accepted demo evidence still pins the pre-HOOK-5B Hook source, so the root demo gate is explicitly not green and was not modified by this writer.

## Binding inputs and execution identity

- Workspace: `/Users/aaryanguglani/Projects/ensemble-lp`.
- Binding design: `verification/HOOK-5B-DESIGN.md`, SHA-256 `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4` (re-read at final gate).
- Delegated host runtime metadata: model `fw-kimi-k31-pro`, provider `azure-foundry`.
- `hermes status` separately reports the gateway default model `gpt-6-1-sol`; that CLI default is not the delegated subagent metadata and was not used as the implementation identity claim.
- Foundry/Anvil: `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`.
- Solc `0.8.26`, Cancun, via-IR, optimizer 200, `ffi=false`; no toolchain/config changes.
- v4-core HEAD: `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`.
- forge-std HEAD: `15b2df92a05d4d2f76a06653872fefb287e0e01c`.
- Frozen controls re-hashed: `MATH.md` `c14dc327ab647dffb308cd68506cbc648bd3fdfd1a493590444dbfa37a2b91e2`; `ReturnAccounting.sol` `4db7149cfb6d5b8b244069bf45c633b2c72cd3edc0fcc7de44d3c73f8ecf9580`.
- No root Git operation, network/RPC, external deployment, credential, publication, or submission was used. Dependency HEAD reads were local and read-only.

## Implemented production behavior

- Authenticated share-owner/operator exits bind actual supply, share balance/allowance, recipient, nonce, epoch, inventory hash, support hash/version and combined minOut. Router success precedes allowance, nonce, support-ID, inventory and share-burn transitions; all failures roll back and permit exact retry.
- Only canonical K0/NONE, K1/CENTER and K5/FIVE_RANGE inventory is admitted. Live omission, unsupported kinds/counts, wrong rows/order/salt/liquidity/hash and dual inventory fail closed. Partial exits commit current residual rows; full exits require zero supported residuals.
- Router uses one-time Vault wiring, a complete pending-operation digest, PoolManager unlock, Router self-call and linked-library DELEGATECALL. Direct library calls, wrong origins, forged callbacks and self-calls fail closed.
- Real pinned PoolManager execution independently checkpoints fee growth, collects with zero liquidity modification, burns `floor(B*L/T)` or all residual liquidity on full exit, attributes principal/fees, takes once per token and reconciles actual balances. Dust exits collect fees without burning and can repeat.
- Typed bounded claims and named obligations use actual per-token balance deltas. Cross-token donations are not claim-attributed; partial donations remain backing and full-exit late donations revert. Pre-snapshot donations participate pro rata.
- Vault cached cash is assigned from actual Router residuals after every success and never gates exit. Residual-aware legacy center/five-range removal preserves original allocation evidence. K0 recovery synchronizes actual cash; comparator availability remains an independent deposit requirement.
- Partial comparator updates preserve scaled deposit accumulators, use full-width `mulDiv`/`mulmod`, emit per-exit mark-bound evidence and apply only exact-proportional transitions. Zero-burn/nonzero-residue/invalid-mark/unavailable cases settle technically but quarantine. Full exits always retire and clear active comparator state for fresh inception.

## Changed paths and final SHA-256

| Path | SHA-256 |
|---|---|
| `protocol/src/EnsembleVault.sol` | `2d541d372f6a6211a7e9c20a69e0d185b698feaa17d2d178e0cf080fd8a2c48e` |
| `protocol/src/EnsembleRouter.sol` | `554055a483c869cd0881b11bbd6c5cfc62e833948a46668db3f5f84a7f1fbab4` |
| `protocol/src/EnsembleHook.sol` | `bd8ea1b4ba11721fd1aba797d1476a1857e698cc552023c47f950b824a803acc` |
| `protocol/src/libraries/Inventory.sol` | `32354d8866ce83be361ee09e2cc257871402ac4ac3a78bd445770c9522c73e07` |
| `protocol/src/libraries/DirectExitExecution.sol` **new** | `4930cc6ca8b5ff3f96c0fe88da9f68921f0bdb4a731e6e74f3e37855f22c82ff` |
| `protocol/src/libraries/DirectExitLegacy.sol` **new** | `102dae1a780d32b39fec0eb22cb572f7467f7966281e0822e90e5f04e78623d9` |
| `protocol/src/libraries/DirectExitComparatorMath.sol` **new** | `27c598b32f2ff36221494cd137526bb1168273c24f16877a8b72cc6c0523331b` |
| `protocol/src/types/VaultTypes.sol` | `b1f01988f260054dc6771775997592af39b2afc96cf6021087a1a658410e99f7` |
| `protocol/src/types/DirectExitTypes.sol` **new** | `55fa7c0a73c4b4cb9a7bca35338cbb80c5d9cafd90af05a4fb95f09b270d1dec` |
| `protocol/test/fixtures/DirectExitAdversaries.sol` **new** | `70f51e848a66043640d803af3900dec284ecbf0d5b7b841ecccf119bd4cbcf46` |
| `protocol/test/integration/DirectExitLifecycle.t.sol` **new** | `e5bf73cc4560b8046863f6f6e3e7698a74b7699ccc364fb65436b4e5025b854a` |
| `protocol/test/integration/DirectExitFailureRecovery.t.sol` **new** | `552a578d50ce6e228dc80cd69c1233d262212d1219fe905b73caacf7d87f88b9` |
| `protocol/test/integration/DirectExitComparator.t.sol` **new** | `8257b466167d7e774eb1eda573e37de10c24a5fc54c85ba3fdb3a01fe618a31e` |
| `protocol/test/integration/DirectExitAuthorization.t.sol` **new** | `3e994d52c03b7aef4aba3656d35f93822cac87b322d5658051d9442d85de4190` |
| `protocol/test/integration/DirectExitInventoryValidation.t.sol` **new** | `1311dfaea102366973c216854509dbf245a2ecb42d75779453227cb5d4c84926` |
| `protocol/test/integration/DirectExitMixedDecimal.t.sol` **new** | `ffb697852637ace459771e982166ca618ef80ba5f3dfc0f54c6d4817a6debe80` |
| `protocol/test/integration/DirectExitRecovery.t.sol` **new** | `c1a10f9a079f30348bc950143ca9f37a996c0c819cb8f1252abbc787f93bdf03` |
| `protocol/test/integration/DirectExitGas.t.sol` **new** | `31437fc78e118cc643a78cbc3f0df0d9307d32bee8c4cb9465b446b31963607f` |
| `protocol/test/integration/DirectExitRouterBoundary.t.sol` **new** | `462c50101b02a3474165d9a08a4a11cdd5ed427d8c46d7f48bd693d5aa3c3ac7` |
| `protocol/test/integration/TwoAssetDeposit.t.sol` | `e1f7e15ceb37dfba07b08607352cac008474b08aba6ee4d9ba2e3216adb53ea1` |
| `protocol/test/integration/V4HarnessBase.t.sol` | `96ee83ed6a7908c1b04b041e29fe53318d7111ad40a60b9d2eb9d5f5635d055b` |
| `protocol/test/unit/Inventory.t.sol` | `0b88c9be9e60ee2bc17cf412d7b291d90e99fc826a034dfdedc2c0aa162c0e65` |

Pre-edit owned files and hashes are backed up under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook5b-owned-backup/`.

## RED/GREEN evidence

All logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/`.

| Slice | Behavioral RED | GREEN / restored control |
|---|---|---|
| A: authenticated K0 partial/full | `hook5b-A-red.log` | `hook5b-A-green.log` |
| B: real center partial/dust/full | `hook5b-B-red.log` | `hook5b-B-green.log` |
| C: five-range admission/lifecycle | `hook5b-C-red.log` (temporary admission mutation, restored) | `hook5b-C-green.log` |
| D: claims/obligations/donations/reentrancy | `hook5b-D-red.log` | `hook5b-D-green.log` |
| E: comparator transitions | `hook5b-E-red.log` | `hook5b-E-green.log`, `hook5b-comparator-extended-green.log` |
| Residual-aware legacy removal | `hook5b-legacy-red.log` | `hook5b-legacy-green.log` |
| Combined minOut guard | `hook5b-minout-mutation-red.log` (only minOut disabled) | `hook5b-minout-restored-green.log`; pre-mutation hash matched |
| Authorization/request binding | fixture-oracle RED in `hook5b-auth-initial.log` | `hook5b-auth-green.log` |
| Inventory malformed-row matrix | fixture-alias RED in `hook5b-inventory-validation.log` | `hook5b-inventory-validation-green.log` |
| Recovery/cash sync | `hook5b-recovery.log` | `hook5b-recovery-green.log` |
| IDLE/COMMIT/REVEAL phases | phase-fixture RED in `hook5b-lifecycle-boundary.log` | `hook5b-phases-green.log` |

The five-range and minOut mutations were deliberate, bounded test controls. Their production guards were restored immediately and the final suite was rerun. No compiler-error-only RED is counted.

## Added test identities (43)

### `DirectExitAuthorizationTest`

- `test_minOutFailureRetriesAndOperatorAllowanceIsConsumed`
- `test_requestBindingFailuresAreAtomicAndRetryable`

### `DirectExitComparatorTest`

- `test_comparatorFullWidthMulDivMulModAndTokenLegBounds`
- `test_comparatorTokenLegBoundsRejectWithoutTechnicalRevert`
- `test_crossFlowOverflowZeroFlowAndZeroResidueControls`
- `test_exactFullComparatorClosureAndFailureControls`
- `test_exactProportionalWithdrawalPreservesNavAndAllowsLaterDeposit`
- `test_fullExitInvalidMarksClearAndReincept`
- `test_fullExitWithoutComparatorUpdateClearsAndReincepts`
- `test_invalidComparatorNeverRevertsTechnicalExit`
- `test_invalidExactProportionalAttemptThenFullExitClearsAndReincepts`
- `test_nonzeroBurnWithNonzeroWithdrawalRemainderQuarantines`
- `test_partialExitWithoutComparatorUpdateQuarantinesBenchmark`
- `test_perExitWithdrawalEvidenceIsMarkBoundAndNeverCumulative`
- `test_repeatedTinyWithdrawalsCannotDrainAvailableGeneration`
- `test_zeroSyntheticBurnWithdrawalQuarantinesWithoutDilution`

### `DirectExitFailureRecoveryTest`

- `test_fullExitRejectsLateDonationAndExactRetrySucceeds`
- `test_namedObligationsPaidExactlyOnceAndCoverageFailureRollsBack`
- `test_partialCrossTokenDonationIsDeferredBacking`
- `test_preSnapshotDonationIsCurrentFreeCash`
- `test_reentrantClaimCannotDoubleExitOrDoubleCollect`
- `test_revertingShortOverpayingAndWrongTokenClaimsRollback`
- `test_supportDescriptorBoundsFailClosed`

### `DirectExitGasTest`

- `test_measureCrossedTickK5PartialAndFullExit`
- `test_measureK0PartialAndFullExit`
- `test_measureK1PartialAndFullExit`
- `test_measureK5PartialAndFullExit`

### `DirectExitInventoryValidationTest`

- `test_centerRejectsOmissionsUnsupportedKindsAndWrongRowsThenRetries`
- `test_fiveRangeRejectsOmissionWrongOrderAndWrongLiquidityThenRetries`

### `DirectExitLifecycleTest`

- `test_activeCenterPartialExitPreservesObservationAndLaterSwaps`
- `test_activeFiveRangePartialExitPreservesObservation`
- `test_activeFullExitStillClosesAndFinalizesNormally`
- `test_cashOnlyExitWorksInIdleCommitAndRevealWithoutMarksOrScore`
- `test_centerIncreaseReduceAfterPartialUseResidual`
- `test_closingAndFinalizedExitNeedNoCallbackOrFinalization`
- `test_dustPartialCollectsFeesWithoutBurnAndCanRepeat`
- `test_fiveRangeLegacyRemovalAfterPartialUsesCurrentRows`

### Other integration contracts

- `DirectExitMixedDecimalTest::test_mixedSixEighteenDecimalsUseAtomicUnits`
- `DirectExitRecoveryTest::test_centerLegacyRemovalAfterPartialUsesResidual`
- `DirectExitRecoveryTest::test_fiveRangeRemovalWithoutPriorPartialRequiresK0CashSync`
- `DirectExitRouterBoundaryTest::test_directLibraryCallCannotImpersonateRouter`
- `DirectExitRouterBoundaryTest::test_forgedCallbackAndSelfCallAreRejected`
- `DirectExitRouterBoundaryTest::test_onlyVaultCanEnterRouterExitAndVaultWiringIsOneTime`

Machine-readable all/added/prior identity sets: `hook5b-final-identities.json`.

## Final verification gates

| Gate | Result | Evidence |
|---|---|---|
| Baseline Forge | 190/190 success | `hook5b-baseline-forge.json` |
| Final `forge test --json` from `protocol/` | **233/233 success, 0 failed, 0 skipped** | `hook5b-final-forge.json` |
| Prior identity preservation | **190/190 present; 0 missing; 43 added** | programmatic JSON comparison in `hook5b-final-identities.json` |
| `forge fmt --check` | PASS | `hook5b-fmt-check-final.log` (empty diff) |
| `forge build --sizes --force` | PASS, Solc 0.8.26 | `hook5b-final-sizes.log` |
| Python helpers from root | **77/77 OK** | `hook5b-python.log` |
| Normal operation gas | 4/4 tests pass | `hook5b-operation-gas-final.log` |
| Separate `--gas-report` | 4/4 tests pass | `hook5b-gas-report-final.log` |
| Demo regressions from root | **NOT GREEN: 10 pass, 2 fail, 1 error** | `hook5b-demo.log` |

### Runtime sizes

| Contract/library | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| `EnsembleHook` | 24,318 | 258 |
| `EnsembleRouter` | 23,236 | 1,340 |
| `EnsembleVault` | 24,197 | 379 |
| `DirectExitExecution` | 15,258 | 9,318 |
| `DirectExitLegacy` | 15,063 | 9,513 |
| `DirectExitComparatorMath` | 2,927 | 21,649 |

Hook remains within the existing 596 B budget, Router within the 3,460 B budget, and Vault/all new libraries within EIP-170.

### Normal product-call gas

`gasleft()` is measured immediately around the external `vault.exit` call, not whole-test Forge gas.

| Path | Partial | Full |
|---|---:|---:|
| K0 cash | 252,049 | 506,557 |
| K1 center | 338,230 | 612,186 |
| K5 five-range | 699,642 | 973,377 |
| K5 crossed-tick | 761,749 | 1,034,462 |

The separate gas-report run is retained independently; its whole-test values are not substituted for these product-call measurements.

## Linked-library and deployment constraints

- `DirectExitExecution` and `DirectExitLegacy` are public linked libraries invoked by Router DELEGATECALL. `address(this)` remains Router; `DirectExitExecution` explicitly binds that identity to `operation.router`. They declare no Router/Hook/Vault storage layout and do not directly commit those contracts' storage. Router retains pending and residual storage commits.
- `DirectExitComparatorMath` is a linked view library. Vault owns every comparator storage transition and event.
- Deployment must link the exact reviewed library addresses into Router and Vault, verify all linked runtime bytes and addresses, and re-run direct-library/delegatecall identity controls. Local tests do not supply deployment addresses.
- Hook has only 258 B headroom and Vault 379 B; later changes require fresh size gates and, if needed, another reviewed stateless extraction rather than toolchain changes.

## Remaining demo, oracle and deployment limits

- The root demo command `python3 tools/demo/test_local_demo.py -v` ran 13 tests: 10 passed, 2 failed and 1 errored. All three failures are caused by `source hash mismatch: protocol/src/EnsembleHook.sol`; the accepted `demo/local/evidence.json` pins the pre-HOOK-5B Hook. Two negative controls therefore reject for the source mismatch before their intended mutation reason.
- This writer did **not** edit `demo/`, `tools/`, evidence, manifests or source-hash checks to force a pass. The coordinator must regenerate/rebind demo evidence against the reviewed current protocol, then rerun all 13 demo regressions and fresh replay. Until then the mandatory demo gate remains open.
- Marks in tests are owner/test supplied. No authenticated production oracle, mark availability, target chain, block-gas limit/safety reserve, selected token runtime, deployment address or organic mainnet fee-growth condition is approved by this receipt.
- Gas uses local MockERC20 and pinned PoolManager fixtures. Adversarial token runtimes, organic fee-growth wraparound, extreme core `int128` boundaries and unmeasured adversarial tick/storage state remain deployment-review work.
- No testnet/mainnet transaction, external RPC, economic performance claim, security acceptance or submission eligibility is claimed. Coordinator must rebind the manifest and run fresh specification review followed by quality/security review.
