# HOOK-3 Repair 01

## Scope and verdict boundary

This record covers only the three findings in `verification/HOOK-3-SPEC-REVIEW.md`: live-position reset/reopen, swap tick chaining, and same-position increase/partial-reduce inventory operations. It does not alter the earlier `REQUEST_CHANGES` verdict and is not independent specification, quality, security, deployment, economic, or submission approval. A fresh independent review remains necessary.

No Git, network, RPC, deployment, credential, publication, or submission operation was performed. No occupancy flushing, five-range allocator, vault, or deployment claim is made.

## Implemented corrections

### HOOK3-SPEC-01: reset requires empty current tracer inventory

- `EnsembleEpochController.resetEpoch` is now `virtual`; its base behavior is otherwise unchanged.
- `EnsembleHook.resetEpoch` preserves the owner/FINALIZED checks and rejects a nonzero current `_centerPositions` total with typed `CenterPositionStillActive()` before any historical/reset mutation.
- Full FINALIZED removal deletes the current position record and permits reset. The real-core regression proves rejected reset leaves epoch-1 liquidity and state unchanged, exact removal zeroes it, reset/reopen preserves the complete finalized historical state, epoch 2 applies with no epoch-1 liquidity and the correct one-row active-set hash, and epoch-2 final removal succeeds.

### HOOK3-SPEC-02: accepted swaps chain raw ticks

- `afterSwap` emits the prior `_state.lastTick`, then stores actual slot0 `currentTick`.
- Two real manager swaps in opposite directions each emit exactly one `SwapObserved`; the second event's `previousTick` equals the first event's `currentTick` and actual slot0 after swap one. Stored `lastTick` equals actual slot0 after swap two. Selector and zero hook delta remain exact.
- `lastObservedAt` explicitly remains the HOOK-4 occupancy flush cursor. This repair does not update it, `observationSwapCount`, or `elapsedSeconds`, and adds no elapsed-bin accounting or synthetic occupancy/y value.

### HOOK3-SPEC-03: FINALIZED-only increase and partial reduce

- Appended `DirectPositionAction.INCREASE` and `REDUCE` after existing `APPLY`/`REMOVE`, preserving existing numeric values.
- Added owner-through-hook `increaseCenterPosition` and `reduceCenterPosition`, plus hook-only router wrappers using the existing pending-digest and real `PoolManager.unlock` callback path.
- `_centerPositions[epoch]` remains the current total. INCREASE/REDUCE operations carry the same salt/lower/upper and a positive liquidity delta. INCREASE requires an existing position and checked total <= `uint128` max; REDUCE requires `0 < delta < stored total`; full removal remains REMOVE.
- Router liquidity signs and exact before/after checks are: APPLY `0 -> delta`; INCREASE `before -> before + delta`; REDUCE `before -> before - delta`; REMOVE `before == delta -> 0`. Only APPLY calls `markAllocationApplied`.
- APPLY/INCREASE use max-input limits for negative token deltas; REDUCE/REMOVE use min-output limits for positive token deltas. Hook totals update only after router success; failures roll back core liquidity, token balances, and hook state.
- These are deliberately FINALIZED-only protocol inventory operations on the same router-owned position. They are not ACTIVE epoch allocation mutations and do not rewrite the historical active-allocation origin hash.
- Real-core tests cover apply -> close/finalize -> increase -> partial reduce -> full remove with exact `StateLibrary` liquidity and router/manager balances at every step, plus owner/phase/zero/missing/full/overflow rejection, mutated range/salt/recipient rejection, exact token limits, insufficient-funds rollback, and successful exact retries. No call-counter fake is used.

## Strict RED/GREEN execution record

All commands ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol` with Foundry `1.5.0-stable` and Solc `0.8.26`.

| Behavior | Command and observed result | Log |
|---|---|---|
| Baseline | `forge test -vvv`: exit 0; 73 passed, 0 failed, 0 skipped | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-01-baseline-suite.log` |
| Reset RED | `forge test --match-test test_resetReopenRequiresFullFinalizedRemovalAndPreservesHistory -vvv`: exit 1; reset did not revert | `hook3-repair-01-finding1-red.log` |
| Reset GREEN | Same focused command: exit 0; 1/1 | `hook3-repair-01-finding1-green.log` |
| Reset full suite | `forge test -vvv`: exit 0; 74/74 | `hook3-repair-01-finding1-full-suite.log` |
| Swap chain RED | `forge test --match-test test_twoRealSwapsChainPreviousTickWithoutOccupancyAccounting -vvv`: exit 1; second previous tick `-120` != first current `-887272` | `hook3-repair-01-finding2-red.log` |
| Swap chain GREEN | Same focused command: exit 0; 1/1 | `hook3-repair-01-finding2-green.log` |
| Swap full suite | `forge test -vvv`: exit 0; 75/75 | `hook3-repair-01-finding2-full-suite.log` |
| Inventory positive RED | `forge test --match-test test_finalizedCenterIncreasePartialReduceAndFullRemoveLifecycle -vvv`: exit 1; increase selector was absent | `hook3-repair-01-finding3-positive-red.log` |
| Inventory positive GREEN | Same focused command: exit 0; 1/1 | `hook3-repair-01-finding3-positive-green.log` |
| Inventory positive full suite | `forge test -vvv`: exit 0; 76/76 | `hook3-repair-01-finding3-positive-full-suite.log` |
| Inventory validation RED | `forge test --match-test test_finalizedInventoryOperationsEnforceOwnerPhaseAndExactDelta -vvv`: exit 1; unauthorized ACTIVE increase did not revert | `hook3-repair-01-finding3-validation-red.log` |
| Inventory validation GREEN | Same focused command: exit 0; 1/1 | `hook3-repair-01-finding3-validation-green.log` |
| Inventory validation full suite | `forge test -vvv`: exit 0; 77/77 | `hook3-repair-01-finding3-validation-full-suite.log` |
| Inventory rollback RED | `forge test --match-test test_inventoryTokenLimitsAndInsufficientFundsRollback -vvv`: exit 1; below-limit increase did not revert | `hook3-repair-01-finding3-rollback-red.log` |
| Inventory rollback GREEN | Same focused command: exit 0; 1/1 | `hook3-repair-01-finding3-rollback-green.log` |
| Inventory rollback full suite | `forge test -vvv`: exit 0; 78/78 | `hook3-repair-01-finding3-rollback-full-suite.log` |
| Typed-call refactor GREEN | `forge test --match-test test_finalizedCenterIncreasePartialReduceAndFullRemoveLifecycle -vvv`: exit 0; 1/1 after replacing the initial low-level wished-for API probe with typed calls | `hook3-repair-01-finding3-positive-refactor-green.log` |

Logs named without an absolute path above are in `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/`.

## Final verification

- `forge test -vvv`: exit 0; **78 passed, 0 failed, 0 skipped** = **25 integration + 32 lifecycle + 19 forecast + 2 toolchain**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-01-final-suite.log`.
- Programmatic baseline/final log comparison: 73 unique baseline identities and 78 unique final identities; all 73 original identities preserved, exactly five intended identities added, no duplicates, failures, or skips.
- Added identities:
  - `test_resetReopenRequiresFullFinalizedRemovalAndPreservesHistory()`
  - `test_twoRealSwapsChainPreviousTickWithoutOccupancyAccounting()`
  - `test_finalizedCenterIncreasePartialReduceAndFullRemoveLifecycle()`
  - `test_finalizedInventoryOperationsEnforceOwnerPhaseAndExactDelta()`
  - `test_inventoryTokenLimitsAndInsufficientFundsRollback()`
- `forge fmt --check`: exit 0. Log: `hook3-repair-01-final-fmt-check.log`.
- `forge lint`: exit 0; existing warnings/notes remain, including `DirectPositionRegistry` math/casts and existing signed-delta/test-helper casts. Log: `hook3-repair-01-lint.log`.
- `forge build`: exit 0. Log: `hook3-repair-01-build.log`.
- `forge build --sizes`: exit 0. `EnsembleHook` runtime 19,950 B (4,626 B margin), initcode 22,499 B (26,653 B margin); `EnsembleRouter` runtime 6,869 B (17,707 B margin). Log: `hook3-repair-01-sizes.log`.

## Final paths and SHA-256

Modified implementation/test files:

```text
3249b6807b57ccdedc4e3a8571257a8086c7d22dbdb4c96d8e17ad42b111209d  protocol/src/EnsembleHook.sol
6d45d53514ea769ad6c3bae460feeff876370141fb939b6e5ead67f8337410ad  protocol/src/EnsembleRouter.sol
167eb566fd608d81c986e00621a6bc3b14e1248f435624f926ef6f7021a09b36  protocol/src/types/EnsembleTypes.sol
a6995c1920fb62549d659bee1ee5cc4836394fd83f9f2b808cc3ab8e025e8efe  protocol/src/EnsembleEpochController.sol
29006c0be8960a5701f3b53acfa342a188d88f2178d5a27eeff713420e8e54ef  protocol/test/integration/DirectPositionLifecycle.t.sol
```

Explicitly unchanged files:

```text
117df11c787606541c2e4b0c959359e3cef16ff707131ec3d8d4c740fb5ebd65  protocol/test/integration/V4HarnessBase.t.sol
8eecce7abd0167df241abf9a3345cec49f6c05da6a8c21d42c20da54eb3c326e  protocol/src/libraries/DirectPositionRegistry.sol
```

No blockers remain in the requested local repair scope. Independent re-review is still required before changing the prior verdict.
