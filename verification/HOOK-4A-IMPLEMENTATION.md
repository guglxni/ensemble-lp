# HOOK-4A implementation receipt

## Status

Local real-v4 implementation candidate, verified with the pinned Foundry toolchain. This is not an independent review, deployment, economic proof, Hookathon submission, or submission-readiness claim.

Scope is limited to five-bin tick-time occupancy, full-grid validation, close flushing, and the associated lifecycle controls. No scoring, weight updates, five-range allocation, vault, oracle/Reactive integration, deployment, or submission code was added.

## Implemented behavior

- `OccupancyMath.binForTick` implements the five half-open bins with ordered cuts. A tick exactly on a cut belongs to the higher bin; ticks outside the finite interior grid map to the tail bins without negative indexing.
- `DirectPositionRegistry.fiveBinCuts` shares the existing center reference calculation, including mathematical negative floor, and derives `ref-3h`, `ref-h`, `ref+h`, and `ref+3h` in widened signed arithmetic. It rejects misaligned, unordered, empty, near-edge, and overflowing geometry with `InvalidCenterGeometry`.
- `fiveBinTailBounds` aligns `TickMath.MIN_TICK` and `TickMath.MAX_TICK` inward using signed division truncation toward zero. The existing center range and grid hash domain/encoding are unchanged.
- Hook opening validates the complete five-bin grid before COMMIT. The existing valid `ref=-120`, `h=120`, `s=60` configuration remains valid.
- Each accepted ACTIVE, initialized, pre-end `afterSwap` uses checked timestamps and addition, flushes elapsed time to the bin of the pre-swap `lastTick`, advances the cursor and actual swap count, reads the actual post-swap slot0 tick, emits `SwapObserved`, and returns `(IHooks.afterSwap.selector, 0)`. Swap params and `hookData` are not observation inputs.
- Same-timestamp swaps add zero elapsed time but still advance tick/count. At or after `observationEndsAt`, the hook flushes only to the end and does not advance the observed tick/count or emit a misleading `SwapObserved`.
- Initialized CLOSING/FINALIZED swaps are no-ops returning the exact selector and zero delta. Manager/pool authentication still runs first; IDLE/COMMIT/REVEAL and uninitialized observation still reject.
- `requestClose` uses the same internal flush to the exact end before the preserved base ACTIVE-to-CLOSING transition. A no-swap close assigns the full positive observation duration to the starting tick's bin.
- `finalizeManual` rejects an initialized CLOSING epoch whose cursor differs from `observationEndsAt` with `ObservationIncomplete`, then uses the preserved base grace/finalization logic. Timestamp regression uses `ObservationTimestampRegression`.
- Nonzero flushes emit `ObservationFlushed(poolId, epoch, from, to, priorTick, bin, elapsed, binTotalElapsed)`. No forecast `y` is exposed or accepted.
- Reset continues to snapshot the complete finalized state, including elapsed bins, tick, cursor, and count. Existing reset/reopen history tests pass unchanged.

## Files

Created:

- `protocol/src/libraries/OccupancyMath.sol`
- `protocol/test/unit/OccupancyMath.t.sol`
- `protocol/test/integration/OccupancyLifecycle.t.sol`
- `verification/HOOK-4A-IMPLEMENTATION.md`

Modified:

- `protocol/src/libraries/DirectPositionRegistry.sol`
- `protocol/src/EnsembleHook.sol`
- `protocol/src/EnsembleEpochController.sol` — only virtual/internal close and finalize seams; base behavior retained.
- `protocol/test/integration/DirectPositionLifecycle.t.sol` — only the permitted HOOK-3 occupancy expectation update.

`V4HarnessBase.t.sol` did not require modification. The integration suite inherits it and executes the real pinned PoolManager, real ERC20 settlement, actual slot0 ticks, and real hook callbacks.

## Strict RED/GREEN record

All commands below ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol` with Foundry 1.5.0, Solc 0.8.26, Cancun, via-IR, and the existing exact v4-core checkout. Each behavior was tested before its minimal implementation and rerun after the change.

| Behavior | Focused command / behavioral RED | GREEN result |
| --- | --- | --- |
| Half-open bin membership | `forge test --match-contract OccupancyMathTest --match-test test_binForTickUsesHalfOpenCutsAndTails -vvv`; missing implementation, then the deliberate zero stub failed the exact-cut expectations | 1 passed after ordered `<` comparisons |
| Negative-floor cuts | Focused `test_fiveBinCutsUseNegativeFloorAndExactHalfWidths`; missing library function failed compilation, then the stub failed cut expectations | 1 passed after widened cut arithmetic |
| Inward-aligned tails | Focused `test_fiveBinTailsAlignInwardAtTickMathLimits`; missing implementation failed before tail math | 1 passed; spacing 60 gives `[-887220,887220]`, spacing 1 gives `[-887272,887272]` |
| Invalid full-grid geometry | Focused `test_fiveBinCutsRejectNearEdgeEmptyAndOverflowGeometry`; invalid geometry was accepted before validation | 1 passed; near-edge and `int24.max` half-width cases revert |
| Open-time full-grid rejection | `test_openEpochRejectsInvalidFullGridBeforeCommit`; opening near the TickMath edge did not revert before hook validation called `fiveBinCuts` | 1 passed and phase remains IDLE |
| No-swap close | `test_noSwapCloseFlushesEntireWindowToStartingCenterBin`; elapsed center bin was 0 instead of 100 before close flushing | 1 passed; bins `[0,0,100,0,0]`, sum `T=100`, cursor 1140, CLOSING |
| Real swap intervals | `test_realSwapsAccruePreSwapIntervalsAcrossFarTails`; real swap callbacks left elapsed bins at zero before callback accrual | 1 passed; pre-swap intervals and actual slot0 event chaining verified across far tails |
| Same-timestamp swaps | `test_sameTimestampSwapsAddZeroAndFinalTickOwnsTail`; making zero-length flush revert produced a real RED | 1 passed after restoring zero-elapsed no-op; no lost time and final tick owns tail |
| At/after-end freeze | `test_swapAtOrAfterEndFlushesOnceWithoutAdvancingObservation`; late real swap emitted one `SwapObserved` and advanced observation before the end branch | 1 passed; one capped flush, frozen tick/count, no late event, close adds zero |
| Post-close no-op | `test_postCloseSwapsAreNoOpsInClosingAndFinalized`; real CLOSING swap reverted `WrongPhase` | 1 passed; real CLOSING and FINALIZED swaps succeed with byte-identical observation state |
| Flush evidence | `test_closeEmitsPreciseObservationFlushedEvidence`; expected event was not emitted before event implementation | 1 passed with exact pool/epoch/interval/tick/bin/elapsed payload |
| Incomplete finalization | `test_finalizeRejectsIncompleteInitializedObservation`; finalization succeeded before the fail-closed check | 1 passed; typed revert and CLOSING state retained |
| Timestamp regression | `test_afterSwapRejectsTimestampRegressionWithoutMutation`; regressed callback produced arithmetic panic `0x11` before the typed guard | 1 passed; typed revert and unchanged state |

Two preserved-behavior mutation probes also produced RED and were restored immediately:

- Replacing zero-length flush handling with a revert failed `test_sameTimestampSwapsAddZeroAndFinalTickOwnsTail`.
- Removing `_requestClose`'s ACTIVE guard failed `test_closeAndFinalizeRemainSingleShotOnRealHook` with `next call did not revert as expected`. The restored controller SHA-256 is `640c1b964e5653206bdfb2190a8101a28b8a2cc2fff3a71f4ce5b4b13dab409e`.

The incomplete-finalization test uses `IncompleteObservationHook`, a test-only real-hook subclass whose `requestCloseWithoutFlush` calls the preserved base close seam. This deliberately reaches the incomplete state that production `requestClose` now prevents; it does not replace PoolManager or occupancy logic.

## Intentional HOOK-3 test change

Exactly one existing identity was renamed as authorized:

- Old: `test_twoRealSwapsChainPreviousTickWithoutOccupancyAccounting`
- New: `test_twoRealSwapsChainPreviousTickAndAccrueOccupancy`

Its new exact expectations are cursor 1060, actual swap count 2, and elapsed bins `[10,0,10,0,0]` after swaps at 1050 and 1060. The later manual-finalization assertion retains those bins and updates the actual count to 3. The other 78 baseline test identities are preserved.

## Final test identities and gas

`forge test --match-contract OccupancyMathTest -vvv`:

- `test_binForTickUsesHalfOpenCutsAndTails` — 22,476 gas
- `test_fiveBinCutsRejectNearEdgeEmptyAndOverflowGeometry` — 30,273 gas
- `test_fiveBinCutsUseNegativeFloorAndExactHalfWidths` — 16,557 gas
- `test_fiveBinTailsAlignInwardAtTickMathLimits` — 7,187 gas

Result: **4 passed, 0 failed, 0 skipped**.

`forge test --match-contract OccupancyLifecycleTest -vvv`:

- `test_afterSwapRejectsTimestampRegressionWithoutMutation` — 19,283,325 gas
- `test_closeAndFinalizeRemainSingleShotOnRealHook` — 18,386,361 gas
- `test_closeEmitsPreciseObservationFlushedEvidence` — 18,341,924 gas
- `test_finalizeRejectsIncompleteInitializedObservation` — 13,957,518 gas
- `test_noSwapCloseFlushesEntireWindowToStartingCenterBin` — 18,347,410 gas
- `test_openEpochRejectsInvalidFullGridBeforeCommit` — 17,124,471 gas
- `test_postCloseSwapsAreNoOpsInClosingAndFinalized` — 19,924,333 gas
- `test_realSwapsAccruePreSwapIntervalsAcrossFarTails` — 19,947,986 gas
- `test_sameTimestampSwapsAddZeroAndFinalTickOwnsTail` — 19,923,893 gas
- `test_swapAtOrAfterEndFlushesOnceWithoutAdvancingObservation` — 19,301,167 gas

Result: **10 passed, 0 failed, 0 skipped**.

`forge test --match-contract DirectPositionLifecycleTest -vvv`: **26 passed, 0 failed, 0 skipped**, including the renamed occupancy test at 20,934,588 gas and `test_resetReopenRequiresFullFinalizedRemovalAndPreservesHistory` at 20,322,640 gas.

A non-clean full run once reported only 61 tests because stale Foundry discovery omitted `EpochLifecycleTest`; this was rejected as incomplete verification. `forge clean && forge test -vvv` recompiled 82 files and discovered all six suites:

- `EpochLifecycleTest`: 32 passed
- `DirectPositionLifecycleTest`: 26 passed
- `ForecastValidationTest`: 19 passed
- `OccupancyLifecycleTest`: 10 passed
- `OccupancyMathTest`: 4 passed
- `ToolchainTest`: 2 passed

Final full-suite log summary: **93 passed, 0 failed, 0 skipped (93 total tests)**. This equals the 79-test baseline plus 14 new tests, with only the single authorized rename.

## Formatting, lint, build, and size

- Mechanical `forge fmt` ran only on the owned Solidity files.
- `forge fmt --check` on those files: pass.
- `forge lint`: exit 0. Remaining warnings/notes are the pre-existing center signed-floor division, checked-by-domain int24 cast, router/test sign-gated casts, hashing notes, and naming notes. New tail division lint suppressions document why division must precede multiplication for inward signed alignment. Lint is not warning-free.
- `forge build --sizes --force`: pass; 82 files compiled with Solc 0.8.26.
- `EnsembleHook`: **21,504 runtime bytes**, **24,060 initcode bytes**, **3,072 runtime margin bytes**, **25,092 initcode margin bytes**.
- `EnsembleEpochController`: 11,274 runtime bytes.
- Test-only `IncompleteObservationHook`: 21,551 runtime bytes.

The production hook remains below EIP-170; no checks were removed to fit.

## Final source SHA-256

```text
787875f6fc969498171c094e22e1e108ad8aace03dc416238a28db4845cdbaa6  protocol/src/libraries/OccupancyMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
3fd19cc1dab24231d7af4f10fdb46e498fff774afce5535883190b618e96382c  protocol/src/EnsembleHook.sol
640c1b964e5653206bdfb2190a8101a28b8a2cc2fff3a71f4ce5b4b13dab409e  protocol/src/EnsembleEpochController.sol
7e6878780e53dc7cd70403198604b910316f068e904fa984a3906faa53142c0d  protocol/test/unit/OccupancyMath.t.sol
fb9d6d0706e5cedb4143d8bd27ce72d7b8eadfb509fc14b9535953402e44d329  protocol/test/integration/OccupancyLifecycle.t.sol
d38c082b52f22d71a4618764ef1ca30a7c3e3472d4615e349fda368a696c72e2  protocol/test/integration/DirectPositionLifecycle.t.sol
```

No Git operation, network/RPC call, deployment, credential use, publication, or submission was performed. Files are left uncommitted.
