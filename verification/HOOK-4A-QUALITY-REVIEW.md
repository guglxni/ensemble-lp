# HOOK-4A Independent Quality and Security Review

## Verdict: APPROVED

No CRITICAL, IMPORTANT, or MINOR quality/security finding was identified in the reviewed HOOK-4A occupancy slice. Approval is limited to the exact 18 files and SHA-256 values in `verification/HOOK-4A-REVIEW-MANIFEST.json`, recomputed independently before execution, after temporary-probe removal, and after final verification: **18/18 matched every time**.

This is local HOOK-4A quality/security approval only. It is not production approval, economic approval, deployment approval, external admission, publication, or Hookathon submission approval. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Findings

- **CRITICAL:** none.
- **IMPORTANT:** none.
- **MINOR:** none.

The prior specification review was used only to identify the review boundary, not as evidence of correctness. Production entrypoints, callers, state transitions, tests, and real pinned-v4 behavior were reviewed independently.

## Security and quality analysis

### Five-bin signed geometry

- `OccupancyMath.binForTick` implements exact half-open membership through four strict `<` comparisons. An exact cut enters the higher bin; the preceding tick remains in the lower bin; both far tails are total and cannot produce a negative or out-of-range array index.
- `DirectPositionRegistry.centerReferenceTick` performs signed division first and explicitly subtracts one spacing for negative, non-aligned ticks. This is mathematical floor, not truncation toward zero.
- `fiveBinCuts` computes `ref-3h`, `ref-h`, `ref+h`, and `ref+3h` in signed 32-bit arithmetic. All permitted `int24` inputs and multiplication by three remain far inside `int32`; invalid geometry reverts before conversion back to `int24`.
- Tail alignment intentionally uses truncation toward zero to obtain `ceilToSpacing(MIN_TICK,s)` and `floorToSpacing(MAX_TICK,s)`. Strict ordering, alignment, TickMath bounds, and nonempty-tail checks reject near-edge and empty-tail configurations without clamping or merging bins.
- `EnsembleHook.openEpoch` derives the tick from actual slot0, enforces the fixed pool spacing, validates full five-bin geometry, and checks the grid hash before entering COMMIT.

### Occupancy accounting and timestamps

- Accepted ACTIVE pre-end callbacks flush `[lastObservedAt,effectiveNow)` using the stored pre-swap `lastTick`, then advance the cursor/count, read actual post-swap slot0, emit the tick-chain event, and store the new tick. This ordering prevents attribution to the post-swap tick.
- Activation-timestamp and consecutive same-timestamp swaps take the `from==to` no-op path, so they add zero elapsed time while still chaining actual ticks and counting accepted observations. The final same-timestamp tick owns the next nonzero interval.
- Timestamp conversion and all cursor/bin/count additions are checked. Timestamp regression reverts before mutation. Initialization establishes `start=lastObservedAt<end`; positive `T` is enforced at allocation admission.
- At or after the exclusive end, ACTIVE callbacks flush only to `observationEndsAt` and return selector/zero without reading or storing the late tick, incrementing the count, or emitting `SwapObserved`. Once the cursor reaches the end, later swaps and close calls cannot add time.
- Initialized CLOSING/FINALIZED callbacks authenticate manager and exact PoolId and then no-op with selector/zero. Real post-close swaps therefore remain available and cannot mutate frozen occupancy. Uninitialized or pre-ACTIVE phases still reject as specified.

### Flush reachability, close, and finalization

`_flushObservation` has only two production callers: `afterSwap` and `requestClose`. Source tracing found no reachable public `to<from` or `to>end` call:

1. initialization sets `lastObservedAt=observationStartedAt<observationEndsAt`;
2. pre-end swaps satisfy `from<=effectiveNow<end` after the regression check;
3. end swaps and close use exactly `to=end`;
4. no other active-epoch production function mutates the cursor;
5. reset/reopen clears observation state and a fresh allocation must initialize it before flushing.

Every nonzero cursor advancement adds the identical checked elapsed amount to exactly one bin. Consequently cursor equality with the end implies exact `sum(elapsedSeconds)=observationEndsAt-observationStartedAt`; overflow reverts atomically rather than truncating. `requestClose` uses this same flush before its single-shot phase transition, and `finalizeManual` rejects any initialized CLOSING epoch whose cursor is short of the end.

### Authentication, events, history, and router interaction

- `afterSwap` checks the immutable real manager and exact fixed PoolId before any phase-specific behavior. Hook permissions remain AFTER_SWAP-only and return delta is zero.
- `ObservationFlushed` reports the actual interval, prior tick, selected bin, elapsed amount, and updated bin total. `SwapObserved` reports the stored previous tick and actual post-swap slot0 tick. Late and post-close swaps emit neither a fabricated tick observation nor a zero-duration flush.
- Reset snapshots the complete finalized `EpochState` before clearing current observation fields. Historical bins, ticks, cursor, and swap count remain readable and unchanged across reopen; the new epoch starts uninitialized with zero bins/count/cursor.
- The live-center-position guard still blocks reset until real full removal. Router-owned APPLY/INCREASE/REDUCE/REMOVE operations retain exact position and signed-delta checks. Only successful APPLY settlement and actual slot0 acquisition lead to `markAllocationApplied`; failed allocation rolls back position, balances, and observation together. Inventory operations do not refresh occupancy.
- Occupancy work is constant-bounded: four cut comparisons and fixed five-bin storage, with no unbounded loop. Forced compilation and via-IR stack handling succeed. `EnsembleHook` runtime is **21,504 B**, leaving **3,072 B** below EIP-170.

## New independent adversarial real-core probe and benign control

Temporary file: `protocol/test/review/Hook4AQualityReviewProbe.t.sol`. It inherited the existing harness and used the actual hook, router, ERC20 settlement, swap router, slot0, and pinned local `PoolManager`.

### Adversarial: `test_quality_manySameBlockLateSwapCloseAndResetAdversarial`

- Executed **12 alternating real swaps at timestamp 1050** after activation at 1040.
- Verified count 12, cursor 1050, actual final tick chaining, exactly 10 seconds in the opening center bin, and no same-block time loss or double count.
- Executed another real swap exactly at end 1140 before close. Verified zero `SwapObserved` events and exactly one `ObservationFlushed` for `[1050,1140)`, with 90 seconds, the dynamically derived frozen pre-end tick/bin, and correct updated total.
- Verified the late swap did not advance stored tick/count, total elapsed became exactly 100, and close emitted no second flush or occupancy mutation.
- Finalized, fully removed the real position, reset, and reopened from actual slot0. Verified byte-identical finalized epoch-1 history and fresh zero/uninitialized epoch-2 occupancy.

### Benign control: `test_quality_noSwapAndExactNegativeCutsBenignControl`

- Independently checked opening tick `-1`, spacing 60, half-width 60 produces cuts `[-240,-120,0,120]`; ticks `[-241,-240,-120,0,120]` map respectively to bins `[0,1,2,3,4]`.
- Executed a real no-swap close and verified all 100 seconds accrued to the starting center bin with zero swap count.
- Executed a real post-close swap and verified no observation/flush event and byte-identical CLOSING state.

Focused result: **2 passed, 0 failed, 0 skipped**. The temporary file and `protocol/test/review/` directory were removed. No production, frozen test, configuration, remapping, dependency, or manifest file was modified.

## Execution evidence

Commands ran from `protocol/` using Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, and via-IR:

- `forge clean && forge test -vv`: compiled **82 files**; **93 passed, 0 failed, 0 skipped** across six suites.
- Final `forge test -vv` after probe cleanup: **93 passed, 0 failed, 0 skipped**. Split: 26 direct-position integration, 10 occupancy integration, 4 occupancy math, 32 lifecycle, 19 forecast, and 2 toolchain tests.
- `forge fmt --check`: exit 0.
- `forge lint`: exit 0 with warnings/notes, not a warning-free claim.
- `forge build --sizes --force`: exit 0; **82 files** compiled. Runtime sizes: `EnsembleHook` **21,504 B**, `EnsembleRouter` **6,893 B**, `EnsembleEpochController` **11,274 B**.

Lint output was reviewed. The divide-before-multiply warning is the intentional spacing-floor operation with explicit negative correction; the `int24` conversion is preceded by bounds checks. Canonical ABI `keccak256` notes preserve specified hash encodings, naming notes are stylistic, and signed router/test conversions are branch-checked or test-only. None revealed a HOOK-4A correctness or security defect.

## Final hash binding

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

No scoring, normalized `y`, weight update, five-range execution, vault behavior, deployment, economic conclusion, or submission eligibility is approved by this report.
