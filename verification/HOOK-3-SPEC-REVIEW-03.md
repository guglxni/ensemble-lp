# HOOK-3 Independent Specification Re-Review 03

## Verdict: PASS

No binding HOOK-3 specification gap remains in the reviewed hash-bound implementation. `HOOK3-SPEC-04` is fixed for real one-sided REDUCE and REMOVE operations, and the three earlier findings remain fixed. Approval is limited to the local HOOK-3 specification scope and exact files listed below.

This is not quality/security approval, production approval, deployment approval, economic evidence, or submission approval. No HOOK-4/HOOK-5 behavior is added or required by this verdict.

## HOOK3-SPEC-04 — fixed: zero-output minimums are enforced atomically

- **Correction:** `protocol/src/EnsembleRouter.sol`, `_resolveDelta`, lines 188–190 now checks `!isInput && limit > 0` before returning for a zero delta and reverts `TokenLimitExceeded`. Nonzero output still requires `taken >= limit`; APPLY/INCREASE retain max-input checks only for negative input deltas.
- **Frozen token1 regression:** `test_zeroOutputMinimumRejectsReduceAndRemoveAtomically()` uses real router-owned liquidity and a real zero-for-one swap below the center range. After fee collection leaves token1 output genuinely zero, both REDUCE and REMOVE with `minToken1Out = 1` revert. Real and stored liquidity, router/manager token balances, and hook state remain unchanged. Zero-minimum retries succeed with exact output reconciliation and final real liquidity zero.
- **Focused execution:** 1 passed, 0 failed, 0 skipped. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-zero-token1-focused.log`.
- **Independent token0 mirror:** a new temporary real-core probe used a one-for-zero swap above the range, making token0 output genuinely zero. REDUCE and REMOVE with `minToken0Out = 1` both reverted `TokenLimitExceeded` atomically. A reset attempted after the failed REDUCE still reverted `CenterPositionStillActive`; real/stored liquidity, balances, and hook state were unchanged.
- **Benign exact-limit control:** with token0 minimum zero, the same one-sided REDUCE and REMOVE succeeded when the token1 minimum equaled the exact principal computed by pinned `SqrtPriceMath`. The control proved exact router/manager balances, real/stored liquidity `9e17 -> 8e17 -> 0`, successful reset after full removal, and preserved finalized history.
- **Input behavior preserved:** existing APPLY/INCREASE exact-max-input, below-limit rollback, insufficient-funds rollback, and exact-retry tests pass. The zero-delta input path remains valid because a maximum input does not require a positive spend.

## Earlier findings reconfirmed

### HOOK3-SPEC-01 — fixed: live inventory blocks reset/reopen

`EnsembleHook.resetEpoch` retains owner/FINALIZED checks and rejects any nonzero current stored center liquidity before state or historical mutation. The frozen real-core regression proves rejected reset leaves finalized state and real liquidity unchanged; full removal permits reset; reopen creates a fresh epoch/generation and observation; finalized history remains intact; epoch 2 has its own position and canonical one-row active-set hash; and final epoch-2 removal succeeds. The new token0 probe additionally proves a failed minimum-output REDUCE does not weaken the reset guard.

Only the router can own or mutate the direct-core position through the authorized hook path. Stored totals are updated from actual `liquidityAfter`, and REMOVE requires actual before-liquidity to equal the stored total. No public path was found that leaves real liquidity live while resetting with a zero stored total.

### HOOK3-SPEC-02 — fixed: real swap observations chain actual ticks

`afterSwap` emits stored `lastTick` as `previousTick`, reads actual slot0 for `currentTick`, and then stores the current tick. The two-real-opposite-direction-swap regression proves exactly one `SwapObserved` per swap, event 2 chaining from event 1 and actual slot0, correct selector, zero hook delta, and stored `lastTick` equal to actual slot0 after swap 2. `lastObservedAt`, `observationSwapCount`, and elapsed bins remain unchanged; no occupancy or score is fabricated in HOOK-3.

### HOOK3-SPEC-03 — fixed: same-position increase and partial reduce exist

INCREASE and REDUCE are owner-through-hook, FINALIZED-only operations on the same router owner, salt, and range. Router checks are exact: APPLY `0 -> delta`; INCREASE `before -> before + delta`; REDUCE `before -> before - delta`; REMOVE `stored total -> 0`. Stored current totals come from actual post-operation liquidity. Only APPLY calls `markAllocationApplied`, so inventory operations do not rewrite the ACTIVE allocation origin.

Real-core tests cover the complete apply/increase/partial-reduce/full-remove sequence, exact ownership and signed liquidity changes, owner/phase/zero/missing/full/overflow rejection, mutated range/salt/recipient rejection, exact token limits, insufficient-funds rollback, fees, balances, residual deltas, and retries.

## Complete HOOK-3 requirement trace

- **Permissions and mining:** only `afterSwap` is enabled; every return-delta and other permission flag is false. Construction calls pinned `Hooks.validateHookPermissions`; the harness CREATE2-mines exactly `AFTER_SWAP_FLAG`, verifies the deployed address, and tests wrong-address rejection. Unused `IHooks` entrypoints revert `HookNotImplemented`.
- **Fixed key, actual slot0, and grid:** manager, owner, router, currencies, static fee, spacing, and hook identity are fixed. `poolId` derives from the exact key containing the real hook address. Initialization uses the real manager. Opening ignores the caller tick, reads actual slot0, enforces fixed spacing, mathematical negative floor, TickMath bounds, center geometry, and exact grid hash.
- **One-time setup:** router `setHook` is owner-only and one-time, and verifies both hook manager and router identities. Zero/repeat/wrong setup and operations before configuration reject.
- **Cohort and policy:** exact commit/reveal domains, ordered roster/cohort aggregation, policy digest, deadlines, no-applied outcomes, close/finalization, and historical state remain intact. All earlier lifecycle/forecast/toolchain identities still execute and pass from hash-unchanged sources.
- **Pending digest and callback:** every router operation is hook-only. The pending digest binds chain, router, hook, manager, and the full typed operation. The manager-only callback recomputes the digest and revalidates the operation with the hook. Wrong caller/origin, missing/stale/mutated data, invalid action/domain/position, and nested unlocks fail atomically.
- **Exact ownership and settlement:** the router is the actual `modifyLiquidity` caller and position owner. Owner + lower + upper + salt identify the pinned core position; wrong-owner and wrong-salt reads are zero. Negative ERC20 deltas use sync/transfer/settle; positive deltas use take to the fixed router. Native and ERC6909-claim paths are not enabled. Underpaying settlement, insufficient funds, excessive limits, and late callback failure roll back completely.
- **Fees, residuals, and balances:** principal and `feesAccrued` reconcile without double counting. Router/manager/recipient balances are checked around settlement and take. Successful real `PoolManager.unlock` completion enforces no residual nonzero currency delta.
- **Atomic observation:** only successful APPLY marks allocation after real mutation and delta resolution, using actual slot0 and a canonical nonzero active-position-set hash. Late failure rolls back position, settlement, and observation. INCREASE/REDUCE/REMOVE do not create or refresh observation.
- **Declared boundaries:** this remains a K=1 deterministic center-position tracer with owner-selected harness liquidity. No five-range allocator, forecast-based liquidity fit, occupancy flushing, scoring, vault, oracle/Reactive integration, deployment, or submission claim is made. `OBSERVATION_COMPLETE` remains lifecycle completion only, not proof of a complete histogram.

## Independent probes and cleanup

Temporary file: `protocol/test/review/Hook3SpecReview03Probe.t.sol`, inheriting the real harness and using the actual public hook/router entrypoints and pinned local `PoolManager`.

1. `test_review03_zeroToken0OutputMinimumRejectsReduceAndRemoveAtomically()` — new adversarial zero-token0-output, atomicity, and reset-after-failed-reduce probe.
2. `test_review03_zeroToken0OutputExactLimitRetriesAndResetBenignControl()` — benign zero-minimum/exact-positive-minimum, exact-balance, full-removal, reset, and history control.

Result: **2 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-probes.log`.

The probe file and `protocol/test/review/` directory were removed before final suite execution. All manifest hashes were rechecked after removal.

## Full-suite, identity, toolchain, and hash verification

Commands ran from `protocol/` using the frozen local Foundry/Solc configuration.

- Baseline `forge test -vvv`: **79 passed, 0 failed, 0 skipped** = 26 integration + 32 lifecycle + 19 forecast + 2 toolchain. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-baseline-suite.log`.
- Final `forge test -vvv` after probe cleanup: the same **79/79** split. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-final-suite.log`.
- Programmatic source/log comparison found **79 unique declared identities and 79 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test. All **78 identities** from re-review 02 are preserved; exactly `test_zeroOutputMinimumRejectsReduceAndRemoveAtomically()` was added by repair 02.
- `forge fmt --check`: exit 0. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-fmt-check.log`.
- `forge lint`: exit 0 with existing warnings/notes, including intentional tick floor division, domain-checked casts, hashing, and naming notes. This is not warning-free or quality approval. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-lint.log`.
- `forge build --sizes --force`: exit 0; 79 files compiled with Solc 0.8.26. Runtime sizes: `EnsembleHook` **19,950 B**, `EnsembleRouter` **6,893 B**, `EnsembleEpochController` **11,274 B**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-03-build-sizes.log`.
- Independently recomputed every SHA-256 in `verification/HOOK-3-REVIEW-MANIFEST.json` before execution, immediately after probe cleanup, and after final verification: **15/15 matched every time**.

```text
3249b6807b57ccdedc4e3a8571257a8086c7d22dbdb4c96d8e17ad42b111209d  protocol/src/EnsembleHook.sol
fb552949a65bcdb33f96d02159554aca17a2e1ec10d9fbaeb5c9a2d410512d23  protocol/src/EnsembleRouter.sol
8eecce7abd0167df241abf9a3345cec49f6c05da6a8c21d42c20da54eb3c326e  protocol/src/libraries/DirectPositionRegistry.sol
167eb566fd608d81c986e00621a6bc3b14e1248f435624f926ef6f7021a09b36  protocol/src/types/EnsembleTypes.sol
a6995c1920fb62549d659bee1ee5cc4836394fd83f9f2b808cc3ab8e025e8efe  protocol/src/EnsembleEpochController.sol
117df11c787606541c2e4b0c959359e3cef16ff707131ec3d8d4c740fb5ebd65  protocol/test/integration/V4HarnessBase.t.sol
a0156c61b1bb2e26b5661dbdd0bd1d644085a2e11b0c7428f2c13978bdf772f0  protocol/test/integration/DirectPositionLifecycle.t.sol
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
