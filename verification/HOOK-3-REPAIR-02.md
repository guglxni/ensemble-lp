# HOOK-3 Repair 02

## Scope and verdict boundary

This record covers only finding `HOOK3-SPEC-04` in `verification/HOOK-3-SPEC-REVIEW-02.md`: REDUCE/REMOVE accepted a positive minimum-output limit when the actual token delta was zero. It does not alter the review's `REQUEST_CHANGES` verdict and is not independent specification, quality, security, deployment, economic, or submission approval. Fresh independent review remains necessary.

No Git, network, RPC, deployment, credential, publication, or submission operation was performed. No occupancy flushing, five-range allocator, vault, or deployment claim is made.

The verified pre-repair backup was `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-spec-repair-02-pre.YpZDaP`. Before editing, both live files matched its recorded SHA-256 values and byte comparisons passed.

## Minimal correction

`protocol/src/EnsembleRouter.sol` now checks a non-input positive limit before returning for a zero delta:

```solidity
if (delta == 0) {
    if (!isInput && limit > 0) revert TokenLimitExceeded();
    return (0, 0);
}
```

Thus REDUCE/REMOVE reject `taken == 0` when `limit > 0`, while a zero minimum remains valid. APPLY/INCREASE input handling and all nonzero-delta paths are unchanged.

## Real-core regression

Added `test_zeroOutputMinimumRejectsReduceAndRemoveAtomically()` to `protocol/test/integration/DirectPositionLifecycle.t.sol`. It uses the real pinned `PoolManager`, real router-owned liquidity, and a real zero-for-one swap:

1. Applies `1e18` liquidity to center range `[-240, 0)` and swaps to actual tick `-887272`, below the range.
2. Closes/finalizes, then reduces `1e17` with zero limits to collect nonzero token0 fees; token1 delta/taken are zero and real/stored liquidity is `9e17`.
3. Requires partial REDUCE of `1e17` with `minToken1Out = 1` to revert `TokenLimitExceeded`; asserts real liquidity, exact stored position, hook state, and router/manager token0/token1 balances are unchanged.
4. Retries the same REDUCE with zero minimum; asserts zero token1 output, exact token0 settlement/balances, and real/stored liquidity `8e17`.
5. Requires full REMOVE with `minToken1Out = 1` to revert `TokenLimitExceeded`; asserts the same atomic invariants at `8e17`.
6. Retries REMOVE with zero minimum; asserts zero token1 output, exact token0 settlement/balances, real liquidity zero, and stored removal through the typed `CenterPositionUnavailable` rejection on a repeated remove.

Stored-position checks call the real public `validateDirectPositionOperation` with the exact expected REMOVE position; no mock router, mock manager, or call-counter fake is used.

## Strict RED/GREEN execution record

All commands ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol` with Foundry `1.5.0-stable` and Solc `0.8.26`.

| Gate | Command and observed result | Log |
|---|---|---|
| RED before router edit | `forge test --match-test test_zeroOutputMinimumRejectsReduceAndRemoveAtomically -vvv`: exit 1; 0 passed, 1 failed, 0 skipped. Failure: `next call did not revert as expected`; the trace shows the positive-minimum REDUCE completed with `delta1 = 0`, `taken1 = 0`, and liquidity `9e17 -> 8e17`. | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-02-zero-output-red.log` |
| GREEN after only the guard | Same focused command: exit 0; 1 passed, 0 failed, 0 skipped. | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-02-zero-output-green.log` |
| Full suite after formatting | `forge test -vvv`: exit 0; **79 passed, 0 failed, 0 skipped**. | `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-02-full-suite.log` |

## Final verification

- Test split: **26 integration + 32 lifecycle + 19 forecast + 2 toolchain = 79/79**.
- Programmatic identity comparison against `hook3-spec-review-02-final-suite.log`: 78 unique baseline identities, 79 unique final declared identities, and 79 unique executed `[PASS]` identities. All 78 baseline identities are preserved; exactly one intended identity was added; no missing, unexpected, duplicate, failed, or skipped test. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-02-identity-verification.log`.
- Added identity: `test_zeroOutputMinimumRejectsReduceAndRemoveAtomically()`.
- `forge fmt src/EnsembleRouter.sol test/integration/DirectPositionLifecycle.t.sol`: exit 0; formatted the test file. `forge fmt --check`: exit 0. Logs: `hook3-repair-02-fmt.log` and `hook3-repair-02-fmt-check.log`.
- `forge lint`: exit 0 with existing warnings/notes; not warning-free. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-02-lint.log`.
- `forge build --sizes --force`: exit 0; 79 files compiled. Runtime sizes: `EnsembleHook` **19,950 B**, `EnsembleRouter` **6,893 B**, `EnsembleEpochController` **11,274 B**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-repair-02-build-sizes.log`.
- All 15 review-manifest paths were checked: only the two allowed implementation/test files changed; the other 13 hashes remain identical. Logs: `hook3-repair-02-sha256.log` and `hook3-repair-02-scope-verification.log`.

Logs named without an absolute path are in `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/`.

## Final paths and SHA-256

Modified files:

```text
fb552949a65bcdb33f96d02159554aca17a2e1ec10d9fbaeb5c9a2d410512d23  protocol/src/EnsembleRouter.sol
a0156c61b1bb2e26b5661dbdd0bd1d644085a2e11b0c7428f2c13978bdf772f0  protocol/test/integration/DirectPositionLifecycle.t.sol
```

Explicitly unchanged review-manifest files:

```text
3249b6807b57ccdedc4e3a8571257a8086c7d22dbdb4c96d8e17ad42b111209d  protocol/src/EnsembleHook.sol
8eecce7abd0167df241abf9a3345cec49f6c05da6a8c21d42c20da54eb3c326e  protocol/src/libraries/DirectPositionRegistry.sol
167eb566fd608d81c986e00621a6bc3b14e1248f435624f926ef6f7021a09b36  protocol/src/types/EnsembleTypes.sol
a6995c1920fb62549d659bee1ee5cc4836394fd83f9f2b808cc3ab8e025e8efe  protocol/src/EnsembleEpochController.sol
117df11c787606541c2e4b0c959359e3cef16ff707131ec3d8d4c740fb5ebd65  protocol/test/integration/V4HarnessBase.t.sol
b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2  protocol/src/libraries/CommitReveal.sol
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491  protocol/test/unit/EpochLifecycle.t.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
bfbd0cb2fc15136ba607c72d9f27d1c5d1ad994f3ea1e648846edc3bcecf25bd  protocol/test/Toolchain.t.sol
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
```

No blockers remain in the requested local repair scope. Independent re-review is still required before changing the prior verdict.
