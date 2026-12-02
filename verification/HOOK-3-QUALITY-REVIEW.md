# HOOK-3 Independent Quality and Security Review

## Verdict: APPROVED

No CRITICAL or IMPORTANT issue was found in the reviewed hash-bound HOOK-3 implementation. Two MINOR quality items are recorded below; neither demonstrates fund loss, authorization bypass, live-liquidity stranding, observation forgery, or settlement corruption.

This approval is limited to the local HOOK-3 real pinned-v4 quality/security scope and the exact 15 files in `verification/HOOK-3-REVIEW-MANIFEST.json`. It is not production approval, economic approval, deployment approval, external audit certification, publication approval, or submission approval. HOOK-4 occupancy and later vault/scoring functionality remain outside this verdict.

## Findings

### CRITICAL

None.

### IMPORTANT

None.

### MINOR-01 — Reset logic is duplicated rather than shared

- **Status:** source-derived quality finding; current behavior verified safe.
- **Locations:** `protocol/src/EnsembleHook.sol:116-132` and `protocol/src/EnsembleEpochController.sol:171-186`.
- **Reproduction:** compare the two `resetEpoch` implementations. Both manually snapshot history and clear the same observation fields; the hook separately adds the required live-center-liquidity guard. A future base-controller reset change would not automatically propagate to the hook, creating maintenance drift risk.
- **Current control:** the hook override is the function dispatched by the real harness. It rejects reset while stored center liquidity is nonzero, including after the new partial-reduce probe, and preserves finalized history after full removal.
- **Recommended correction:** move common clearing/snapshot behavior into an internal base helper and have the hook call it only after its inventory guard. Retain real-core reset/reopen and historical-evidence regressions.

### MINOR-02 — Current inventory lacks a first-class view and adjustment event

- **Status:** source-derived observability finding; not an accounting defect.
- **Locations:** `protocol/src/EnsembleHook.sol:56`, `134-136`, `164-214`, `269-293`; `protocol/src/EnsembleRouter.sol:152-181`.
- **Reproduction:** after APPLY, call INCREASE or REDUCE. `_centerPositions` tracks actual post-operation liquidity but has no public getter. `previewCenterPosition(liquidity)` returns the caller-supplied liquidity rather than the stored total. INCREASE/REDUCE/REMOVE return receipts and pinned core emits `ModifyLiquidity`, but the hook emits no corresponding inventory-adjustment event; only APPLY emits `ALLOCATION_APPLIED`.
- **Impact:** offchain consumers must reconstruct the router owner/salt/range and query pinned core, or simulate calls, to obtain the same stored-total view used by reset. This is inconvenient and increases integration complexity, but does not make the onchain total incorrect.
- **Recommended correction:** when the next scoped change permits, add a current-center-position view and a typed inventory-adjustment event containing epoch, action, liquidity delta/after, and settled/taken amounts. Recheck the hook's runtime-size margin.

## Security and correctness assessment

### Hook identity, fixed pool, and setup

- `EnsembleHook.getHookPermissions` enables only `afterSwap`; all return-delta and other action flags remain false. Construction calls pinned `Hooks.validateHookPermissions`, and the harness CREATE2-mines the exact `AFTER_SWAP_FLAG` address and tests wrong-permission rejection.
- The pool key binds the actual hook address, ordered nonzero ERC20 currencies, static nonzero fee, and valid spacing. `poolId` derives from that exact key. Opening ignores the caller tick and derives the grid from actual pinned-core slot0.
- Router setup is owner-only, one-time, and checks the hook's immutable manager and router identities. Zero/repeat/wrong setup and pre-configuration operations reject.
- The deterministic position salt binds chain, pool, epoch, grid, router, and center index. The actual core position owner is the router; wrong-owner and wrong-salt reads are zero in the frozen tests.

### Authorization, pending operations, and reentrancy

- Every external router inventory entrypoint is hook-only. The pending digest binds chain, router, hook, manager, and the complete typed operation. The callback is manager-only, recomputes the digest, and revalidates pool, epoch, grid, roster, policy, action, range, salt, liquidity, and recipient with the hook.
- Missing, malformed, mutated, stale, replayed, and wrong-origin callback data reject. Nested `PoolManager.unlock` rejects through pinned `AlreadyUnlocked`. Revert atomicity clears apparent pending, token, core-liquidity, and hook-state effects.
- The new malicious ERC20 probe executed five reentrant attempts during settlement. Each was rejected by the intended authorization/lock boundary, while the valid outer APPLY completed with exact balances and no duplicate observation or position mutation.

### Position totals, reset, and historical evidence

- APPLY requires real liquidity `0 -> requested`; INCREASE requires exact addition; REDUCE requires exact subtraction with nonzero remainder; REMOVE requires actual before-liquidity to equal the stored total and actual after-liquidity to be zero.
- Stored totals come from actual post-operation core liquidity. Only the router can own or mutate the reviewed direct-core position through the authorized hook path. No reachable path was found that resets with live real liquidity omitted from the stored total.
- Reset requires FINALIZED and zero current stored liquidity. Reopen increments epoch/generation, creates a fresh observation origin, uses a new position salt, and preserves finalized historical state. INCREASE/REDUCE/REMOVE intentionally do not rewrite the ACTIVE allocation-origin hash.

### Signed deltas, fees, token limits, and unsupported ERC20 behavior

- Pinned core defines `callerDelta = principalDelta + feesAccrued`; the router resolves that signed net delta and records fees separately. Negative ERC20 deltas use `sync`, exact transfer, and `settle`; positive deltas use `take` to the fixed router recipient.
- APPLY/INCREASE enforce maximum input for negative deltas. REDUCE/REMOVE enforce minimum output for positive deltas and reject a positive minimum when the corresponding delta is zero. Exact-limit retries succeed after atomic failures.
- Manager, router, and recipient balance checks reject underpayment and unexpected balance deviations. False-return transfers revert explicitly; malformed/no-return ERC20 responses revert during ABI decoding. Fee-on-transfer, rebasing, or callback behavior that violates exact paid/taken balances fails closed. Native currencies are rejected and no ERC6909-claim path is enabled.
- The new real-core control reconciled principal plus fees on REDUCE, exact principal on a subsequent INCREASE and REMOVE, all router/manager balances, real/stored liquidity, reset rejection after partial reduction, and historical state after final removal.

### Observation origin and swap evidence

- APPLY marks allocation only after real position mutation and settlement/take, using actual slot0 and the canonical one-row active-position-set hash. Late failure rolls back the complete operation.
- `afterSwap` is manager-only, fixed-pool-only, ACTIVE-only, reads actual slot0, emits stored `lastTick` as `previousTick`, and then updates `lastTick`. Two real opposite-direction swaps prove chaining and zero hook delta.
- `lastObservedAt`, `observationSwapCount`, and elapsed bins intentionally remain unchanged by swaps. No current occupancy, histogram, score, or economic claim is approved.

### Arithmetic, loops, lint, and size

- The signed tick division at `DirectPositionRegistry.sol:53` is intentional truncation followed by the negative-floor correction at line 54; multiplying first would not implement the required floor. The `int24` cast at line 61 is domain-checked by the lower/upper TickMath bounds.
- Router casts at `EnsembleRouter.sol:195` and `205` are sign-gated: negative `int128` is negated in `int256` before conversion, and positive `int128` is widened without truncation. Similar test-harness casts operate on small pinned-core deltas.
- Canonical `abi.encode` hashing notes are compatibility/optimization notes, not collision or domain-separation defects. Immutable naming notes are style-only. Forecast aggregation's remainder loop is bounded by the five bins; hook/router inventory paths contain no unbounded loop.
- Runtime sizes remain below the EIP-170 limit: `EnsembleHook` 19,950 B (4,626 B margin), `EnsembleRouter` 6,893 B, and `EnsembleEpochController` 11,274 B.

## Independent real-core probes

Temporary source: `protocol/test/review/Hook3QualityReviewProbe.t.sol`, inheriting the frozen real harness and using the actual public hook/router entrypoints and pinned local `PoolManager`.

1. **`test_quality_maliciousERC20ReentrancyIsRejectedWithoutCorruptingApply()`**
   - During ERC20 settlement, attempted nested manager unlock, direct router callback, direct router APPLY, direct hook APPLY, and direct hook reset.
   - Confirmed respectively `AlreadyUnlocked`, `UnauthorizedManager`, `UnauthorizedHook`, and two `UnauthorizedOwner` reversions.
   - Valid outer APPLY then succeeded with exact settled balances, real liquidity `1e18`, and one initialized observation.

2. **`test_quality_staleEpochReplayRejectedAndCurrentEpochControlSucceeds()`**
   - Captured a valid epoch-1 APPLY operation, completed removal/reset/reopen, and locked a valid epoch-2 cohort.
   - Replaying the actual stale operation through the router with hook origin reverted `OperationMismatch`; neither epoch position nor observation changed.
   - Benign current-epoch APPLY of `2e18` succeeded with exact real liquidity and observation initialization.

3. **`test_quality_exactFeePrincipalReduceIncreaseRemoveAndResetControl()`**
   - Accrued real token0 fees through an actual swap, finalized, then reduced `1e18 -> 4e17`.
   - Proved `callerDelta = principal + feesAccrued`, exact taken amounts and balances, and real/stored total `4e17`; reset reverted `CenterPositionStillActive`.
   - Increased `4e17 -> 6e17` with exact maximum inputs and no double-counted fees, removed `6e17 -> 0` with exact minimum outputs, then reset successfully with finalized history preserved.

Focused result: **3 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-probes.log`.

The complete suite with probes also passed: **82 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-suite-with-probes.log`.

The probe file and `protocol/test/review/` directory were removed before final verification. All manifest hashes matched after cleanup and again after final verification.

## Final verification evidence

Commands ran from `protocol/` using the frozen local Foundry configuration.

- Baseline `forge test -vvv`: **79 passed, 0 failed, 0 skipped** = 26 integration + 32 lifecycle + 19 forecast + 2 toolchain. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-baseline-suite.log`.
- Final `forge test -vvv` after probe cleanup and forced build: the same **79/79** split. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-final-suite.log`.
- Programmatic source/log comparison: **79 unique declared identities and 79 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test.
- `forge fmt --check`: exit 0. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-fmt-check.log`.
- `forge lint`: exit 0 with **8 warning blocks and 9 note blocks**, assessed above; this is not warning-free lint. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-lint.log`.
- `forge build --sizes --force`: exit 0; **79 files compiled with Solc 0.8.26**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-quality-build-sizes.log`.
- `forge --version`: `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`, matching the lock.

## Hash binding

Independently recomputed SHA-256 values matched **15/15** manifest entries before execution, after probe cleanup, and after final verification:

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

No production source, frozen test, configuration, remapping, dependency, specification, or manifest file was modified. The only retained new file is this report. No Git, RPC, deployment, credential, publication, or submission operation was performed.

Tooling disclosure: a standalone `solc --version` invocation was routed through the installed `solc-select` wrapper, which attempted its automatic latest-release lookup and failed with a local SSL certificate error. It returned no compiler or external data and was not used as evidence. All actual compilation and test execution used the local frozen Forge toolchain, whose forced build explicitly reported Solc 0.8.26.
