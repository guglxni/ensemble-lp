# HOOK-4A Independent Specification Review

## Verdict: PASS

No binding HOOK-4A specification gap was found in the reviewed hash-bound implementation. Approval is limited to the local HOOK-4A occupancy specification and the exact files in `verification/HOOK-4A-REVIEW-MANIFEST.json`.

This is not quality/security approval, production approval, deployment approval, economic evidence, external admission, publication, or Hookathon submission approval. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Independent basis

The review used the binding semantics in `MATH.md` §3, `docs/CONTRACTS.md` §3–4, `docs/ALLOCATION.md` §2, and `TESTING.md` `OBS-*`, plus the preserved HOOK-2/HOOK-3 lifecycle and direct-core router requirements. The implementation receipt was treated as context, not as the review oracle. Actual public entrypoints, production source, frozen tests, and the real pinned local `PoolManager` path were inspected and executed.

All 18 manifest SHA-256 values matched before execution, immediately after temporary-probe removal, and after final verification.

## Requirement trace

### 1. Exact five-bin geometry and pre-COMMIT validation

- `OccupancyMath.binForTick` uses four ordered strict `<` comparisons. Therefore an exact cut enters the higher bin, the preceding tick remains in the lower bin, and ticks outside the finite interior map to the far tails without negative indexing.
- `DirectPositionRegistry.centerReferenceTick` retains mathematical floor for negative, non-aligned ticks. `fiveBinCuts` derives exactly `ref-3h`, `ref-h`, `ref+h`, and `ref+3h` in signed 32-bit arithmetic. The worst permitted int24 inputs, including multiplication by three, remain within int32; invalid geometry reverts rather than truncating.
- `fiveBinTailBounds` uses signed division truncation toward zero before multiplication, producing `ceilToSpacing(MIN_TICK,s)` for the negative tail and `floorToSpacing(MAX_TICK,s)` for the positive tail. Spacing 60 yields `[-887220,887220]`; spacing 1 yields the exact TickMath endpoints.
- Strict cut ordering, cut alignment, TickMath bounds, and strict nonempty lower/upper tails are all required. Near-edge and empty-tail configurations revert `InvalidCenterGeometry`; there is no outward clamp, merge, or row reassignment.
- `EnsembleHook.openEpoch` reads actual slot0, enforces the fixed pool spacing, calls `fiveBinCuts`, checks the existing center-grid hash, and only then calls `_openEpoch`. Invalid full-grid geometry therefore cannot enter COMMIT. Existing `centerGridHash`, center-position, and grid-hash semantics remain unchanged.

### 2. Accepted ACTIVE pre-end swaps

`EnsembleHook.afterSwap` authenticates the real manager and exact PoolId first, then requires ACTIVE and initialized observation. For `block.timestamp < observationEndsAt` it:

1. checks conversion to uint64 and rejects timestamp regression;
2. flushes `now-lastObservedAt` using the stored pre-swap `lastTick`;
3. advances the flush cursor;
4. increments the actual observation swap count with checked addition;
5. reads actual post-swap slot0;
6. emits `SwapObserved(poolId,epoch,previousTick,currentTick,sender)` before storing the current tick; and
7. returns exactly `(IHooks.afterSwap.selector,0)`.

`SwapParams`, `delta`, and `hookData` are not observation inputs, and no caller-supplied `y` exists. At the activation timestamp, `_flushObservation(start)` is a zero-elapsed no-op while tick/count still advance. Consecutive same-timestamp swaps likewise add zero and chain from the preceding actual post-swap tick.

### 3. End equality, late swaps, and post-close behavior

- At or after the exclusive end while still ACTIVE, `afterSwap` calls only `_flushObservation(observationEndsAt)` and returns selector/zero. It does not read or store the late tick, increment the count, or emit `SwapObserved`.
- Once the cursor equals the end, subsequent late swaps and close calls produce no additional flush or elapsed time.
- Initialized CLOSING and FINALIZED callbacks are manager/pool-authenticated no-ops returning selector/zero with byte-identical observation state. IDLE/COMMIT/REVEAL, ACTIVE-uninitialized, wrong-manager, and wrong-pool calls still reject.
- This split is consistent with `CONTRACTS.md` §4's rejected/no-op permission: pre-ACTIVE/uninitialized calls reject, at/after-end ACTIVE calls perform only the required capped flush, and post-close initialized calls no-op. None creates elapsed score outside the valid window.

### 4. Flush cursor, close atomicity, and finalization completeness

- `requestClose` uses the same `_flushObservation(observationEndsAt)` exactly once before the preserved ACTIVE-to-CLOSING transition. The base close seam still requires ACTIVE, initialized observation, and `now>=end`; duplicate close rejects. A no-swap close consequently assigns all positive `T=end-start` to the starting tick's bin.
- `_flushObservation` itself has an explicit `from==to` no-op guard but does not independently reject `to<from` or `to>end`. Its only two production callers are the pre/end branches of `afterSwap` and `requestClose`. Initialization establishes `start=lastObservedAt<end`; every accepted pre-end flush satisfies `from<=to<end`; every end flush uses `to=end`; and, apart from initialization/reset/reopen, no other production function mutates the cursor. Thus no reachable public path was found that can underflow `to-from`, flush beyond the end, or advance the cursor without adding exactly the corresponding elapsed seconds.
- Every nonzero cursor advancement adds the same elapsed amount to exactly one bin with checked addition. Therefore cursor equality with the end implies elapsed-bin sum exactly `T`; timestamp/count/bin overflow reverts atomically rather than silently truncating.
- `finalizeManual` rejects initialized CLOSING state whenever `lastObservedAt!=observationEndsAt` with `ObservationIncomplete`, then retains the original checked grace and single-shot FINALIZED logic. No public close/finalize path was found that finalizes an initialized epoch with missing time or admits late ticks/counts.

### 5. Events, reset, and historical snapshots

- Nonzero flushes emit the exact `ObservationFlushed` pool, epoch, from, to, prior tick, selected bin, interval elapsed, and updated bin total. Zero-duration flushes emit nothing.
- `resetEpoch` retains owner/FINALIZED/live-center-position guards and snapshots the complete `EpochState` before clearing current observation fields. Elapsed bins, starting/last ticks, cursor, and actual swap count remain available through `getHistoricalState(epoch)`.
- Reset and reopen leave the fresh observation uninitialized with zero origin/end/tick/cursor/count/bins; historical epoch state remains byte-identical. No score, normalized `y`, weight update, five-range execution, vault claim, or economic claim was introduced.

### 6. Preserved lifecycle and real router behavior

The fixed key/PoolId, AFTER_SWAP-only permissions, actual slot0 activation tick, commit/reveal domains, cohort lock, strict activation/cap checks, checked positive observation end, no-applied outcomes, and atomic router callback remain intact. `EnsembleRouter` still performs real router-owned `modifyLiquidity`, exact position/delta checks, ERC20 settlement/take, and calls `markAllocationApplied` only after successful application. INCREASE/REDUCE/REMOVE do not create or refresh observation. Live center liquidity still blocks reset until full removal.

## New independent adversarial probe and benign control

Temporary file: `protocol/test/review/Hook4ASpecReviewProbe.t.sol`. It inherited the existing real-v4 harness and used the actual public hook/router entrypoints, real ERC20 settlement, actual slot0, and pinned local `PoolManager`.

1. `test_review_activationEndLateCloseAndResetAdversarial()` exercised a real swap exactly at activation, a consecutive same-block opposite-direction real swap, a real swap exactly at end, another real swap after end followed by close, duplicate-close rejection, finalization, full removal, reset, and reopen. It proved zero activation/same-block elapsed with actual tick/count chaining; exactly one 100-second flush to the frozen pre-end tick's bin at end; no late `SwapObserved`/flush/tick/count mutation; no additional close flush; exact `T` after close; complete finalized history; and no carry into epoch 2.
2. `test_review_exactCutsAndNegativeFloorBenignControl()` used a new pure harness with opening tick `-1`, spacing 60, and half-width 60. It independently checked cuts `[-240,-120,0,120]`, both sides of every exact cut, higher-bin cut membership, and MIN/MAX far-tail mapping.

Focused result: **2 passed, 0 failed, 0 skipped**. The probe file and `protocol/test/review/` directory were then removed. No production, frozen test, configuration, remapping, dependency, or manifest file was modified.

## Full-suite, identity, build, and size verification

Commands ran from `protocol/` with Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, via-IR.

- Initial `forge clean && forge test -vv`: compiled **82 files** and returned **93 passed, 0 failed, 0 skipped** across six suites: 26 direct-position integration, 10 occupancy integration, 4 occupancy math, 32 lifecycle, 19 forecast, and 2 toolchain.
- Final `forge test -vv` after probe cleanup returned the same **93/93** split. Programmatic source/log comparison found **93 unique declared identities and 93 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test.
- Against the preserved HOOK-3 final 79-test execution log, all **78 non-renamed baseline identities** remain. The old `test_twoRealSwapsChainPreviousTickWithoutOccupancyAccounting` is absent and only the authorized `test_twoRealSwapsChainPreviousTickAndAccrueOccupancy` replaces it. The other 14 current identities are the new HOOK-4A tests: **78 preserved + 1 renamed + 14 new = 93**.
- `forge fmt --check`: exit 0.
- `forge build --sizes --force`: exit 0; **82 files** compiled. Runtime sizes: `EnsembleHook` **21,504 B** (**3,072 B** EIP-170 margin), `EnsembleRouter` **6,893 B**, and `EnsembleEpochController` **11,274 B**.

## Final hash binding

Final independent recomputation matched **18/18** entries:

```text
787875f6fc969498171c094e22e1e108ad8aace03dc416238a28db4845cdbaa6  protocol/src/libraries/OccupancyMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
3fd19cc1dab24231d7af4f10fdb46e498fff774afce5535883190b618e96382c  protocol/src/EnsembleHook.sol
640c1b964e5653206bdfb2190a8101a28b8a2cc2fff3a71f4ce5b4b13dab409e  protocol/src/EnsembleEpochController.sol
7e6878780e53dc7cd70403198604b910316f068e904fa984a3906faa53142c0d  protocol/test/unit/OccupancyMath.t.sol
fb9d6d0706e5cedb4143d8bd27ce72d7b8eadfb509fc14b9535953402e44d329  protocol/test/integration/OccupancyLifecycle.t.sol
d38c082b52f22d71a4618764ef1ca30a7c3e3472d4615e349fda368a696c72e2  protocol/test/integration/DirectPositionLifecycle.t.sol
117df11c787606541c2e4b0c959359e3cef16ff707131ec3d8d4c740fb5ebd65  protocol/test/integration/V4HarnessBase.t.sol
fb552949a65bcdb33f96d02159554aca17a2e1ec10d9fbaeb5c9a2d410512d23  protocol/src/EnsembleRouter.sol
167eb566fd608d81c986e00621a6bc3b14e1248f435624f926ef6f7021a09b36  protocol/src/types/EnsembleTypes.sol
b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2  protocol/src/libraries/CommitReveal.sol
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491  protocol/test/unit/EpochLifecycle.t.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
bfbd0cb2fc15136ba607c72d9f27d1c5d1ad994f3ea1e648846edc3bcecf25bd  protocol/test/Toolchain.t.sol
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
```
