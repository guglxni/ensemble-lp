# HOOK-3 Independent Specification Re-Review 02

## Verdict: REQUEST_CHANGES

All three findings from `verification/HOOK-3-SPEC-REVIEW.md` are fixed and verified against the actual public contracts and real pinned `PoolManager`. One new binding HOOK-3 gap remains: REDUCE and REMOVE do not enforce a positive minimum-output limit when that token's actual delta is zero. Approval is withheld for the repaired implementation.

This is a local hash-bound specification review only. It is not quality/security approval, production approval, deployment approval, economic evidence, or submission approval.

## Finding

### HOOK3-SPEC-04 — Medium — zero-output token legs bypass REDUCE/REMOVE minimum-output limits

- **Location:** `protocol/src/EnsembleRouter.sol`, `_resolveDelta`, lines 184–208. Line 188 returns immediately when `delta == 0`; the output-limit check at line 203 is therefore unreachable for that leg.
- **Binding expectation:** repair 01 and the reviewed operation contract require REDUCE/REMOVE token limits to be minimum outputs. `TESTING.md` §4 item 3 requires exact signed-delta reconciliation for mint/increase/reduce/remove. A requested minimum of one atom must reject an actual output of zero; silently accepting it makes the public min-output parameter false for one-sided positions.
- **Actual:** `_resolveDelta(currency, 0, nonzeroLimit, false, recipient)` returns `(0, 0)` without reverting. This is reachable after a real swap moves the pool outside the center range and an initial reduction collects the accrued fees. Subsequent reductions and final removal have a genuinely zero delta in the other token.
- **Independent real-core reproduction:** temporary `test_review_zeroOutputMinimumIsBypassedForReduceAndRemove` passed, confirming the unintended behavior rather than merely predicting it:
  1. Applied real router-owned liquidity `1e18` to center range `[-240, 0)`.
  2. Executed a real zero-for-one swap to actual tick `-887272`, below the range.
  3. Closed/finalized, then reduced `1e17` with zero limits. This collected nonzero token0 fees and left real liquidity `9e17`.
  4. Called `reduceCenterPosition(1e17, 0, 1)`. It succeeded with `delta1 == 0`, `taken1 == 0`, positive token0 output, and real/stored liquidity `8e17`, despite `minToken1Out == 1`.
  5. Called `removeCenterPosition(0, 1)`. It also succeeded with `delta1 == 0`, `taken1 == 0`, positive token0 output, and final liquidity zero, despite the same positive minimum.
- **Expected vs actual:** expected both calls to revert `TokenLimitExceeded` atomically; actual both completed and mutated real liquidity. The issue is owner-scoped protocol inventory behavior, not a claimed user-vault exploit, but it violates the explicit public min-output contract.
- **Required correction:** validate `!isInput && limit > 0` before the zero-delta return (or otherwise apply the minimum to the computed `taken` value even when it is zero). Add real-core one-sided REDUCE and REMOVE regressions with zero output and a positive minimum, proving atomic rollback and successful retry with a zero minimum. Preserve the existing APPLY/INCREASE max-input behavior.
- **Reproduction log:** `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-02-zero-output-repro.log` — **1 passed, 0 failed, 0 skipped**. The passing assertions are the reproduction of the defect.

## Verification of the three repaired findings

### HOOK3-SPEC-01 — fixed: live inventory blocks reset/reopen

- `EnsembleHook.resetEpoch` preserves owner/FINALIZED checks and rejects a nonzero current stored center total with `CenterPositionStillActive` before historical or current-state mutation. The base controller reset remains virtual and its original behavior is preserved.
- The frozen real-core regression proves rejected reset leaves finalized state and real liquidity unchanged; full removal zeroes the actual position and permits reset; reopen creates a fresh epoch/generation; historical finalized state remains intact; epoch 2 has only its own live position and canonical one-row active-set hash; final epoch-2 removal succeeds.
- A new independent probe partially reduced epoch 1 to real liquidity `6e17`, confirmed reset still reverted without state, balance, or liquidity changes, rejected a full-size REDUCE, then fully removed/reset/reopened. A stale epoch-1 APPLY replay through the router was rejected with `OperationMismatch` without changing epoch-2 state or either real position. Epoch 2 subsequently applied `2e18` with epoch 1 still at zero and the correct active-set hash.

### HOOK3-SPEC-02 — fixed: real swap observations chain actual ticks

- `afterSwap` emits the stored prior tick and actual slot0 current tick, then stores the current tick. The two-real-swap regression proves exactly one `SwapObserved` per swap; event 2's `previousTick` equals event 1's `currentTick` and actual slot0 after swap 1; stored `lastTick` equals actual slot0 after swap 2.
- Selector and zero hook delta remain exact. `lastObservedAt` remains the HOOK-4 flush cursor; `observationSwapCount` and elapsed bins remain unchanged. No elapsed time, occupancy, or `y` value is fabricated.

### HOOK3-SPEC-03 — fixed except for HOOK3-SPEC-04: same-position increase/partial reduce exists

- `INCREASE` and `REDUCE` were appended after APPLY/REMOVE. Public operations are owner-through-hook and FINALIZED-only, use the same owner/salt/range, carry a positive liquidity delta, and store the actual current total returned by the router. Only APPLY calls `markAllocationApplied`; the ACTIVE allocation identity is not rewritten.
- Router signs and exact real before/after checks are correct: APPLY `0 -> delta`; INCREASE `before -> before + delta`; REDUCE `before -> before - delta`; REMOVE `stored total -> 0`. Full removal remains available.
- Existing real-core tests cover ownership, phase, missing/zero/full/overflow deltas, wrong range/salt/recipient, exact limits, insufficient-funds rollback, and retry. New independent controls additionally proved:
  - a below-limit INCREASE reverted without real/state/balance changes, and an exact-limit retry settled exactly the pinned `SqrtPriceMath` round-up amounts;
  - the updated stored total supported exact-minimum full removal of `1.2e18`, with exact router/manager balances and actual zero final liquidity;
  - after a real fee-producing swap, INCREASE reconciled `callerDelta = fees - principal`, settled the net input exactly, and a following REDUCE had no double-counted fees and exact principal outputs. Successful real `PoolManager.unlock` completion also enforced no residual nonzero currency delta.
- Actual-core/stored-total mismatch is not reachable through the public contracts: only the router owns the core position, every public mutation is hook-authorized and atomic, and the stored total is updated from actual `liquidityAfter`. REMOVE additionally requires actual before-liquidity to equal the stored total. No finding is asserted for an unreachable storage/core desynchronization.

## Complete HOOK-3 requirement trace and assessed non-findings

- **Permissions and mining:** only `afterSwap` is enabled; all return-delta and other permissions are false. The constructor calls pinned `Hooks.validateHookPermissions`; the harness CREATE2-mines exactly `AFTER_SWAP_FLAG`, verifies the deployed address, and tests wrong-address rejection. Unused `IHooks` entrypoints revert `HookNotImplemented`.
- **Fixed key and pool identity:** manager, owner, router, currencies, static fee, spacing, and hook are fixed. `poolId` is computed from the exact key containing `address(this)`. Invalid/zero/unordered/native currencies, invalid fees/spacing, zero domain identities, and wrong permission addresses reject. No mutator or PositionManager path exists.
- **One-time setup:** router `setHook` is owner-only, one-time, and verifies both hook manager and router identities. Zero/repeat/wrong setup and operations before configuration reject.
- **Opening and grid:** initialization uses the real manager. `openEpoch` ignores the caller tick, reads actual slot0, enforces fixed spacing, mathematical negative floor, TickMath bounds, and the exact center grid hash before entering the preserved controller opening path.
- **Cohort/policy binding:** exact commit/reveal domains, roster/cohort aggregation, policy digest, deadlines, no-applied outcomes, close/finalization, and historical state remain intact. All 53 earlier lifecycle/forecast/toolchain regressions still execute and pass; their source files are hash-unchanged.
- **Pending operation and callback:** every router operation is hook-only. The pending digest binds chain, router, hook, manager, and the full typed operation. The manager-only callback revalidates the digest and hook operation. Wrong caller/origin, missing/stale/mutated data, invalid domain/action/position, and nested unlocks fail atomically.
- **Real ownership and settlement:** the router is the actual `modifyLiquidity` caller and position owner. Owner + lower + upper + salt identify the pinned core position. Negative ERC20 deltas use sync/transfer/settle; positive deltas use take to the fixed router. Native currency and ERC6909 claim paths are not enabled. Apart from the zero-output minimum bypass above, balances, fees, residuals, and rollback reconcile.
- **Atomic observation:** only successful APPLY marks allocation after real mutation and delta resolution, with actual slot0 and a canonical nonzero active-set hash. Late callback failure rolls back position, settlement, and observation. INCREASE/REDUCE/REMOVE do not create or refresh observation.
- **Removal and reset interactions:** full removal remains FINALIZED-only and deletes the stored position only after actual zero liquidity. Reset is blocked after APPLY, INCREASE, or partial REDUCE while the current total is nonzero, so a reopened active set cannot omit still-live epoch-1 inventory.
- **Deferred boundaries:** no five-range allocator, forecast-based liquidity fit, occupancy flushing, scoring, vault, oracle/Reactive integration, deployment, or submission is required for HOOK-3. Their absence is not flagged. `OBSERVATION_COMPLETE` remains lifecycle completion only, not proof of a complete histogram.

## Independent probes and benign controls

Temporary probes inherited the real harness and used actual public hook/router entrypoints and the pinned local `PoolManager`:

1. `test_review_partialReduceBlocksResetAndStaleEpochCannotReplay` — adversarial reset/replay probe.
2. `test_review_exactLimitIncreaseAndStoredTotalRemovalBenignControl` — benign exact-limit and stored-total control.
3. `test_review_feeAccruedIncreaseAndReduceResolveWithoutResidualDebt` — fee/residual settlement control.
4. `test_review_zeroOutputMinimumIsBypassedForReduceAndRemove` — successful reproduction of HOOK3-SPEC-04.

The first probe file finished **3 passed, 0 failed, 0 skipped** (`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-02-probes.log`). The zero-output reproduction finished **1 passed, 0 failed, 0 skipped**. Both temporary files and `protocol/test/review/` were removed before final verification.

## Full-suite, identity, toolchain, and hash verification

Commands ran from `protocol/` using the frozen local Foundry/Solc configuration.

- Baseline `forge test -vvv`: **78 passed, 0 failed, 0 skipped** = 25 integration + 32 lifecycle + 19 forecast + 2 toolchain. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-02-baseline-suite.log`.
- Final `forge test -vvv` after all probe cleanup: the same **78/78** split. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-02-final-suite.log`.
- Programmatic source/log comparison found **78 unique declared identities and 78 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test. All **73 original identities** were preserved; exactly the five repair identities were added.
- `forge fmt --check`: exit 0 after final cleanup.
- `forge build --sizes --force`: exit 0. Runtime sizes: `EnsembleHook` **19,950 B**, `EnsembleRouter` **6,869 B**, `EnsembleEpochController` **11,274 B**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-02-build-sizes.log`.
- `forge lint`: exit 0 with existing warnings/notes; this is not warning-free or quality approval. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-review-02-lint.log`.
- Independently recomputed every SHA-256 in `verification/HOOK-3-REVIEW-MANIFEST.json` before execution and again after final probe cleanup: **15/15 matched both times**.

```text
3249b6807b57ccdedc4e3a8571257a8086c7d22dbdb4c96d8e17ad42b111209d  protocol/src/EnsembleHook.sol
6d45d53514ea769ad6c3bae460feeff876370141fb939b6e5ead67f8337410ad  protocol/src/EnsembleRouter.sol
8eecce7abd0167df241abf9a3345cec49f6c05da6a8c21d42c20da54eb3c326e  protocol/src/libraries/DirectPositionRegistry.sol
167eb566fd608d81c986e00621a6bc3b14e1248f435624f926ef6f7021a09b36  protocol/src/types/EnsembleTypes.sol
a6995c1920fb62549d659bee1ee5cc4836394fd83f9f2b808cc3ab8e025e8efe  protocol/src/EnsembleEpochController.sol
117df11c787606541c2e4b0c959359e3cef16ff707131ec3d8d4c740fb5ebd65  protocol/test/integration/V4HarnessBase.t.sol
29006c0be8960a5701f3b53acfa342a188d88f2178d5a27eeff713420e8e54ef  protocol/test/integration/DirectPositionLifecycle.t.sol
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
