# HOOK-4C2 implementation evidence

Status: local implementation candidate for independent review. This is real pinned-PoolManager integration evidence only; it is not a deployment, production-security, economic-return, worst-case-gas, or submission claim. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Implemented surface

- `EnsembleRouter.previewFiveRangeAllocation` derives chain, actual hook key/pool ID, current slot0 price/tick, epoch state/config, router identity, and actual ERC20 decimals. It authenticates REVEAL/locked-cohort/no-observation state, exact aggregate policy, exact router balances, zero reserves, current application tick, and signed-delta bounds before returning the maximal `AllocationMath.computePlan` result.
- `applyFiveRangeAllocation` is owner-only and uses `AllocationMath.verifyPlan` (O(K), no planner searches) at the external boundary and again inside the manager callback. The pending digest binds the typed operation and a domain-separated evidence hash over chain/router/hook/manager/key/state/config/request/context/plan.
- The callback dispatches on the first `bytes32` domain while retaining the original `DirectPositionOperation` path. It mints exactly five ordered router-owned positions, checks before/after liquidity, zero mint fees, and exact per-leg signed deltas, then settles each ERC20 once with real `sync`/`transfer`/`settle` and exact balance checks.
- Successful mint/settlement computes the five-row set hash through `DirectPositionRegistry.positionSetHash`, marks the actual current tick with the hook, stores per-epoch active/set/evidence records, emits `FiveRangeAllocationEvidence`, and returns context, plan, hashes, signed totals, and settled totals.
- `removeFiveRangeAllocation` is owner-only and FINALIZED-only. It binds the exact supplied five rows to router and hook state, fully removes each planned liquidity, records every leg's delta/fees/liquidity, takes aggregate positive deltas once per token with minimum-output checks, and clears only the active flag. Set/evidence hashes remain historical.
- `EnsembleHook.resetEpoch` now rejects a live five-range set with `FiveRangePositionStillActive`; the center guard remains. Full removal permits reset/reopen and preserves finalized and router evidence.
- `EnsembleEpochController.markAllocationApplied` now writes both `_state.allocationHash` and `_policies[epoch].allocationHash` for center and five-range application.
- The hook no longer inherits `IHooks`; its 13 unused explicit entrypoints were replaced by `fallback() { revert HookNotImplemented(); }`. `IHooks` types, address validation, `afterSwap` selector/signature, and AFTER_SWAP-only permissions remain.
- `FiveRangeAllocationExecution` is a public library in the allowed execution-types file. Router delegatecalls keep `address(this)` as the router for context, balances, evidence, and core position identity while moving the preview planner and O(K) apply proof out of the router's runtime.

## TDD and refactor log

Scratch evidence root: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4c2/`.

1. Baseline from `protocol/`: `forge test -vvv` passed **142/142** before edits.
2. Pre-edit copies and SHA-256 readbacks were stored under `preedit/`:
   - Router `fb552949a65bcdb33f96d02159554aca17a2e1ec10d9fbaeb5c9a2d410512d23`
   - Hook `a5ba8fd2bce551185b715d8e7dca6dbcccdda7bbc123abbb482fb2885979eafd`
   - Controller `1d9314d695b7bc83b014279379b9e4eb03fe853408d3196839e69ea84185fa9c`
3. Hook size refactor ran immediately under existing behavioral tests: unused selectors, real initialize, and two real-swap tests passed **4/4**.
4. Preview vertical: `red-preview.log` failed behaviorally with `Unimplemented()`; `green-preview.log` passed **1/1** after context/authentication/planner implementation.
5. Apply vertical: `red-apply.log` reached the apply stub and reverted `Unimplemented()` (the expected event also reported missing); `green-apply.log` passed **1/1** after real five-mint/settlement/evidence implementation.
6. Removal vertical: `red-removal.log` failed with `Unimplemented()`; `green-removal.log` passed **1/1** with exact principal-plus-fee reconciliation.
7. Reset vertical: `red-reset.log` failed because live reset did not revert; `green-reset.log` passed **1/1** after the typed live-set guard.
8. Authentication/atomicity strengthening: `first-authentication-atomicity.log` recorded three immediate passes for guards introduced in the preceding verticals. The tamper test initially exposed test-fixture memory aliasing, not a production defect; deep-copy fixtures and corrected balance snapshots produced `green-tamper.log` (**1/1**). Late post-settlement rollback also passed.
9. `first-removal-retry-swap.log` passed **2/2** on first run for wrong-plan/minimum rollback/retry and real afterSwap after fallback plus five-range apply. `first-mixed-decimals.log` passed **1/1** on first run for the actual 6/18 fixture. The center allocation-hash control likewise passed on first run after the controller change made during the apply vertical.
10. The first forced size build (`build-sizes.log`) failed honestly: router runtime was **29,309 B**, **4,733 B over** EIP-170. Moving the unchanged view planner/proof into the delegatecalled execution library produced `library-refactor-focused.log` (**12/12**) and the passing final size build below.

## Final verification

Commands were run separately from the indicated directories.

- `protocol/`: `forge test -vvv` — **154 passed, 0 failed, 0 skipped** (`full-forge-final.log`).
- Repository root: `python -m unittest tools.tests.test_math_fixture -v` — **18 passed** (`python-fixture.log`).
- `protocol/`: `forge fmt --check src/EnsembleRouter.sol src/EnsembleHook.sol src/EnsembleEpochController.sol src/types/AllocationExecutionTypes.sol test/integration/FiveRangeAllocationLifecycle.t.sol` — passed.
- `protocol/`: `forge build --force --sizes` — passed (`build-sizes-final.log`). The build retains nine pre-existing mutability warnings in the byte-frozen `AllocationMath.t.sol` and pre-existing lint notes; no new Router/Hook/execution-types/five-range-test warnings remain.

Programmatic parsing of the final Forge log verified all **142 HOOK-4C1 identities** and exactly **12 additions**, with no duplicates. It also verified all 15 files tracked by the accepted HOOK-4C1 manifest remain byte-exact (`final-verification.json`).

| Suite | Passed |
|---|---:|
| Toolchain | 2 |
| DirectPositionLifecycle | 26 |
| OccupancyLifecycle | 10 |
| ScoringLifecycle | 14 |
| FiveRangeAllocationLifecycle | 11 |
| MixedDecimalFiveRangeAllocation | 1 |
| AllocationMath | 24 |
| EnsembleScoring | 11 |
| EpochLifecycle | 32 |
| ForecastValidation | 19 |
| OccupancyMath | 4 |
| **Total** | **154** |

New identities:

1. `test_applyAndRemoveAreOwnerGatedAndDuplicateOrCenterApplicationReverts`
2. `test_applyMintsFiveRealPositionsSettlesOnceAndStoresEvidence`
3. `test_centerApplicationAlsoWritesStateAndPolicyAllocationHash`
4. `test_finalizedRemovalTakesAggregatePrincipalAndFeesAndZeroesFiveLegs`
5. `test_lateApplyRollsBackAllFiveMintsAndSettlement`
6. `test_liveFiveSetBlocksResetAndRemovalAllowsResetReopenWithPreservedEvidence`
7. `test_previewAuthenticationRejectsWrongPolicySourceStaleMarkBalanceAndReserves`
8. `test_previewDerivesActualContextPolicyDecimalsBalancesAndFivePositiveLegs`
9. `test_realAfterSwapWorksAfterFallbackRefactorAndFiveRangeApply`
10. `test_tamperedPlanProbeLambdaAmountSaltSourceAndBalanceRollBackAtomically`
11. `test_wrongRemovalPlanAndExcessiveMinimumRollBackAndAllowExactRetry`
12. `test_mixedSixEighteenActualDecimalsPreviewApplyControl`

### Runtime sizes

| Contract | Runtime | EIP-170 margin |
|---|---:|---:|
| EnsembleHook | 23,954 B | 622 B |
| EnsembleRouter | 21,010 B | 3,566 B |
| EnsembleEpochController | 11,325 B | 13,251 B |
| FiveRangeAllocationExecution | 14,172 B | 10,404 B |

### Fixture gas measurements

Measured with `gasleft()` around the external Router call in the real 18/18 K=5 fixture (`full-forge-final.log`):

- Apply: **1,279,282 gas**
- Full remove: **287,710 gas**

These are fixture-specific measurements, not worst-case bounds.

## Final source hashes

- `protocol/src/EnsembleRouter.sol`: `3692b38733e5e3ff85c5c92f25ce1a27089641d3850c75e9833a6e02ad5caedc`
- `protocol/src/EnsembleHook.sol`: `a80703c8e5f5c6bc0118c27f0d81cd69801127e4f63e3a1a1b92619abab32ef5`
- `protocol/src/EnsembleEpochController.sol`: `802d08d4494084443ccb0ec1f6126fbf9c6a453a18a0d2fb1c3d196287036af9`
- `protocol/src/types/AllocationExecutionTypes.sol`: `3804f5f4a1bfb1e8376957061a02720c237df7959690094959cfdb95cd612cef`
- `protocol/test/integration/FiveRangeAllocationLifecycle.t.sol`: `26f1f3048aefe553904fe513c31c3d43733a6adff9a2a9cd355cb7b7a88e58dc`

Accepted files preserved byte-exact:

- `AllocationMath.sol`: `2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7`
- `EnsembleTypes.sol`: `f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2`
- `AllocationMath.t.sol`: `e603f85a887eb9d9166039b33cb5ceda55eec2e0e7fe00f6bb882f39674b28b7`

## Boundaries and limitations

- No vault or obligation ledger exists, so Router requires `reserved0 == reserved1 == 0`; accepted nonzero-reserve math is not falsely authenticated as an onchain ledger.
- Marks are request evidence with freshness/unit checks, not an integrated or authenticated oracle.
- Preview is an offchain `eth_call` planner. Apply does not run either planner binary search.
- No PositionManager, ERC6909, native-currency, fee-on-transfer, vault, economic-return, deployment, or submission support is claimed.
- The hook has only 622 B runtime headroom after the required refactor; later changes need another explicit size review.
- Work is intentionally uncommitted and awaits independent specification and quality/security review.
