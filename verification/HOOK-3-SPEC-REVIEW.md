# HOOK-3 Independent Specification Review

## Verdict: REQUEST_CHANGES

Three binding HOOK-3 specification gaps remain: reset/reopen can strand a live router-owned position and make the next active-position-set hash incomplete; `SwapObserved.previousTick` is wrong after the first real swap; and the binding Task 3 increase/partial-reduce behavior is absent. Approval is withheld for the frozen implementation.

This is a local hash-bound specification review only. It is not quality/security approval, production approval, deployment approval, economic evidence, or submission approval.

## Findings

### HOOK3-SPEC-01 — High — reset/reopen strands live principal and omits it from the next active set

- **Locations:**
  - `protocol/src/EnsembleEpochController.sol`, `resetEpoch`, lines 171–186.
  - `protocol/src/EnsembleHook.sol`, `applyCenterPosition`, lines 119–143; `validateDirectPositionOperation`, lines 158–182; `removeCenterPosition`, lines 184–208.
  - `protocol/src/EnsembleRouter.sol`, apply success hash/callback, lines 144–159.
- **Binding expectation:** FINALIZED → IDLE must prepare a fresh epoch without losing control of actual protocol-owned inventory. `activePositionSetHash` must identify the actual active router-owned position set (`docs/CONTRACTS.md` §3, especially line 169; `docs/ALLOCATION.md` §2 line 29). Reopen must create a fresh generation while preserving prior evidence (`TESTING.md` §4 line 128). A narrow K=1 tracer still may not abandon a live position or describe only the newest row as the whole actual set.
- **Actual:** `EnsembleHook` inherits the unrestricted owner/FINALIZED reset without checking `_centerPositions` or real core liquidity. Reset leaves the old position and its mapping entry intact. Removal then accepts only the **current** epoch's mapping entry and only in FINALIZED. Reopening changes the epoch-bound salt, so a new center position can be created while the old one remains live. The router checks the new position exactly but computes `activePositionSetHash` from a one-element array containing only that new position.
- **Independent real-PoolManager reproduction:** temporary `test_review_resetReopenStrandsLiveEpochOnePosition` passed and confirmed:
  1. Epoch 1 minted real router-owned liquidity `1e18`, closed, and finalized.
  2. Owner reset succeeded without removal. The real epoch-1 position still had liquidity `1e18` in IDLE; `removeCenterPosition` reverted `WrongPhase(FINALIZED, IDLE)`.
  3. Epoch 2 opened and locked normally. A replayed epoch-1 operation was correctly rejected with `OperationMismatch`.
  4. Epoch 2 minted `2e18` at its new salt. Real state then contained both epoch-1 liquidity `1e18` and epoch-2 liquidity `2e18`, while `activePositionSetHash` equaled the canonical hash of the epoch-2 one-row array only.
  5. After epoch-2 close/finalization, public removal reduced only epoch 2 to zero. Epoch 1 remained at `1e18`; another current-epoch removal reverted `CenterPositionUnavailable`.
- **Expected vs actual:** expected reset to be blocked until the live center position is removed, or an explicitly reviewed historical-position removal/accounting path to remain available with the complete live set represented. Actual reset makes old principal and future fees unreachable through every public contract entrypoint and allows an incomplete active-set identity.
- **Required correction:** make the hook reset path reject while any tracer position remains live (the simplest K=1 rule), or implement a bounded epoch-aware removal and complete live-set accounting design. Add a real-core reset/reopen regression covering old liquidity, new liquidity, historical evidence, and final removal. The base reset is not currently virtual, so a hook-specific guard requires an explicit reviewed control-flow change rather than an attempted override alone.

### HOOK3-SPEC-02 — Medium — `SwapObserved.previousTick` repeats the opening tick on later real swaps

- **Locations:** `protocol/src/EnsembleHook.sol`, `SwapObserved` lines 48–50 and `afterSwap` lines 264–275; initial `lastTick` assignment in `protocol/src/EnsembleEpochController.sol` lines 250–254.
- **Binding expectation:** HOOK-3 requires actual-slot0 observation and correct events. A field named `previousTick` must be the tick preceding the current callback, not a permanently frozen opening value. Deferring elapsed-bin accounting to HOOK-4 does not make a mislabeled raw observation field correct.
- **Actual:** `afterSwap` reads actual `currentTick` from `StateLibrary.getSlot0`, but emits `_state.lastTick` and never updates `lastTick`, `lastObservedAt`, or `observationSwapCount`. Consequently every event's `previousTick` is the allocation starting tick.
- **Independent real-PoolManager reproduction:** temporary `test_review_exactTokenLimitsAndSecondRealSwap` passed. It performed two actual swaps through `TestSwapRouter`, with exactly one `SwapObserved` event per swap and each `currentTick` equal to actual slot0. The first swap moved current tick below `OPENING_TICK`; the second swap moved it upward, but its emitted `previousTick` was still `OPENING_TICK`, not the first swap's current tick. Stored `lastTick` remained `OPENING_TICK` and `observationSwapCount` remained zero.
- **Expected vs actual:** expected event two to chain from event one's actual current tick; actual event two repeats the opening tick. The current implementation makes no occupancy/score claim, so this finding does not allege an already-implemented histogram error. It concerns the correctness of the HOOK-3 event evidence itself.
- **Required correction:** update the prior-tick state after each accepted observation (without adding elapsed-bin accounting in this unit), or remove/rename the misleading field until HOOK-4 defines it. Add a two-real-swap test that checks event chaining and exact selector/zero-delta behavior.

### HOOK3-SPEC-03 — Medium — Task 3 increase and partial-reduce operations are absent

- **Locations:** `protocol/src/EnsembleHook.sol` public apply/remove entrypoints, lines 119–143 and 184–208; `protocol/src/EnsembleRouter.sol` callback delta construction and exact liquidity checks, lines 108–131.
- **Binding expectation:** `TESTING.md` §4, “Real v4 position/inventory behavior,” item 3 (line 145), which is part of the Task 3 protocol evidence requirements, calls for direct-core router **mint/increase/reduce/remove** operations in a locked batch with signed-delta and exact owner/salt reconciliation.
- **Actual:** the public ABI exposes only whole-position apply and whole-position removal. Apply requires REVEAL and `liquidityBefore == 0`, then requires `liquidityAfter == position.liquidity`; it cannot increase an existing ACTIVE position. Remove requires FINALIZED, uses the entire recorded liquidity, and requires `liquidityAfter == 0`; it cannot partially reduce. No frozen test executes either operation. The recovery manifest's “mint/remove only” label accurately describes the tracer but does not amend the binding Task 3 text.
- **Expected vs actual:** expected real pinned-core increase and partial-reduce paths with exact before/after ownership, signed deltas, token limits, fees, balances, and rollback evidence, or an explicit reviewed specification change deferring them. Actual behavior and tests cover only initial mint and full burn. Their absence is therefore a current Task 3 specification gap, not a deferral this review can silently assume.
- **Required correction:** add narrow deterministic same-position increase and partial-reduce operations with the same hook/router authorization and atomic reconciliation, plus real-core positive and failure tests; alternatively, revise the binding Task 3 requirement through an explicit reviewed specification decision before seeking approval.

## Independent probes and positive controls

A temporary `protocol/test/review/Hook3SpecReviewProbe.t.sol` inherited the real harness and used the actual public hook/router entrypoints and real local `PoolManager`. Final result: **2 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-adversarial.log`.

1. `test_review_resetReopenStrandsLiveEpochOnePosition` reproduced HOOK3-SPEC-01 and also confirmed stale epoch-1 operation replay is rejected.
2. `test_review_exactTokenLimitsAndSecondRealSwap` supplied exactly the pinned `SqrtPriceMath` round-up token requirements as both router funding and apply limits. The real mint succeeded with exact `settled0/settled1`, zero residual router balances, and exact real position liquidity. It then executed two real swaps, proving one callback/event per swap and reproducing HOOK3-SPEC-02.

The probe file and `protocol/test/review/` directory were removed before final verification.

## Binding requirement trace and assessed non-findings

- **Permissions and pinned interface:** `EnsembleHook` implements the local locked `IHooks` signatures. `getHookPermissions` sets only `afterSwap`; all return-delta and other permission fields are false. The constructor calls pinned `Hooks.validateHookPermissions`; the harness CREATE2-mines exactly `AFTER_SWAP_FLAG`, asserts the deployed address, and verifies wrong-address rejection. Every unused `IHooks` entrypoint reverts `HookNotImplemented`. No periphery import or PositionManager path exists.
- **Fixed pool and construction:** manager, owner, router, currencies, fee, spacing, and hook identity are fixed at construction with no mutator. The controller `poolId` is computed from the exact key containing `address(this)`. Zero/unordered/equal/native currencies, zero/dynamic/out-of-range fees, invalid spacing, zero owner/router/pool, and wrong hook permission addresses reject. Static fee and spacing are passed to the real manager initializer.
- **Circular setup:** router deploys first with immutable manager/owner; hook construction binds that router; owner-only one-time `setHook` verifies both hook manager and router identities. Zero/repeat/wrong configuration and operations before setup reject.
- **Initialization and opening:** owner-only `initializePool` calls real `manager.initialize` in IDLE. `openEpoch` ignores the caller tick, reads actual slot0, enforces exact pool spacing and center geometry/grid hash, and then uses the preserved checked `_openEpoch` path. Reopen itself works; the live-position reset interaction is HOOK3-SPEC-01.
- **HOOK-2 preservation:** all 32 lifecycle, 19 forecast, and 2 toolchain tests execute and pass. Exact commit/reveal domains, roster/cohort aggregation, policy binding, deadlines, no-applied outcomes, close/finalization, and historical finalized-state preservation remain intact. The controller exposes the opening virtual/internal seam used by the hook; no prior regression was hidden by test-name counting.
- **Center tracer:** owner-selected liquidity is an explicit harness capital input, not forecast fitting. Center bounds derive from actual opening tick, exact spacing, and half-width with mathematical negative floor and TickMath bounds. Salt binds `POSITION_DOMAIN`, chain, pool, epoch, grid, router, and index 2. No external range, owner, salt, or arbitrary calldata path exists.
- **Router authorization and atomicity:** both external operations are hook-only. The pending digest binds chain, router, hook, manager, and the full typed operation. The manager-only callback requires a matching pending digest and revalidates with the hook. Wrong caller/origin, missing/stale/mutated data, invalid action/domain/position, and nested unlock paths fail atomically. Pinned `PoolManager.unlock` calls only `msg.sender`'s callback and enforces zero nonzero deltas before relocking.
- **Real position and settlement:** the router is the actual `modifyLiquidity` caller/position owner. Pinned `StateLibrary.getPositionInfo` uses owner + lower + upper + salt. Apply and removal check exact before/after liquidity. Negative ERC20 deltas use sync → transfer → settle; positive deltas use take to the fixed router recipient. Existing tests and the exact-limit control reconcile manager/router balances. No native, ERC6909 claim, residual debt, or arbitrary recipient path was found.
- **Allocation success boundary:** `markAllocationApplied` occurs only after real position mutation and delta resolution, with actual slot0 and a canonical nonzero hash. A late callback failure was shown by the frozen test to roll back the core position, settlement, and controller transition. Apart from the stale-position case in HOOK3-SPEC-01, the one-row hash is sufficient for the declared K=1 tracer because exact zero-before/target-after state is checked.
- **Swap evidence:** the frozen suite contains a genuine manager swap through `TestSwapRouter`, not merely a manager-pranked direct call, and proves exactly one invocation. The independent second-swap probe adds real multi-callback evidence. The manual manager-pranked call is supplemental selector/zero-delta coverage only. Event chaining remains HOOK3-SPEC-02.
- **Removal:** public removal is owner-through-hook, FINALIZED-only, and burns the same router-owned position to zero. Existing real-core tests reconcile principal plus fees without double-counting `feesAccrued`, verify exact balances, and prove an excessive minimum-output failure rolls back and exact retry succeeds. This is not represented as a user vault/exit feature.
- **Deferred boundaries:** no five-range allocator, forecast-based liquidity fit, occupancy flushing, scoring, vault, oracle/Reactive integration, deployment, or submission is required here. Their absence is not flagged. Owner liquidity discretion within the explicit tracer is accepted. The `OBSERVATION_COMPLETE` label remains lifecycle completion only until HOOK-4, not proof of a complete histogram.

## Full-suite, identity, formatting, and hash verification

Commands ran from `protocol/` using the frozen local Foundry/Solc configuration.

- Baseline `forge test -vvv`: **4 suites, 73 passed, 0 failed, 0 skipped** = 20 integration + 32 lifecycle + 19 forecast + 2 toolchain. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-baseline-suite.log`.
- Final `forge test -vvv` after probe deletion: the same **73/73** split. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-final-suite.log`.
- Programmatic source/log comparison on both runs found **73 unique declared identities and 73 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test. Discovery was nonzero.
- Final `forge fmt --check`: exit 0.
- Independently recomputed every SHA-256 in `verification/HOOK-3-REVIEW-MANIFEST.json` before execution and again after probe cleanup: **15/15 matched both times**.

```text
9c32dc1fae5bd715327ab0c468a2d4c9c2d5de48d813ef3aba5f53888ff8181e  protocol/src/EnsembleHook.sol
a09f1cdb83e085ae5dec943e9455f5100b440c31914dc7ea68927e61f45bfedd  protocol/src/EnsembleRouter.sol
8eecce7abd0167df241abf9a3345cec49f6c05da6a8c21d42c20da54eb3c326e  protocol/src/libraries/DirectPositionRegistry.sol
1168284a96a966bfcc04b7130e006f2df5284abdd0a34908a72dac9172326f1b  protocol/src/types/EnsembleTypes.sol
dff7bad11053fc2d73250fb57f2f0d336eb55c9cb39b1e4edd9f78ecdcf2c819  protocol/src/EnsembleEpochController.sol
117df11c787606541c2e4b0c959359e3cef16ff707131ec3d8d4c740fb5ebd65  protocol/test/integration/V4HarnessBase.t.sol
7ff634492e47a2e1290e0fb370b3a6a11db1b9be17f9c3c9a0f6fb80b6a88c00  protocol/test/integration/DirectPositionLifecycle.t.sol
b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2  protocol/src/libraries/CommitReveal.sol
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491  protocol/test/unit/EpochLifecycle.t.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
bfbd0cb2fc15136ba607c72d9f27d1c5d1ad994f3ea1e648846edc3bcecf25bd  protocol/test/Toolchain.t.sol
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
```

No production source, frozen test, configuration, remapping, dependency, or manifest file was modified. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.
