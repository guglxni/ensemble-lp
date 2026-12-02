# HOOK-2 Repair 01

## Scope and review boundary

This receipt covers only HOOK2-SPEC-01 and HOOK2-SPEC-02 from `verification/HOOK-2-SPEC-REVIEW.md`. It does not alter the earlier `REQUEST_CHANGES` verdict, self-approve the repair, or claim independent specification/quality/security approval. No actual Uniswap v4 integration, RPC, deployment, publication, or submission claim is made.

Pre-fix verified backup: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-prefix.kX7lUv`.

The backup manifest was rechecked with `sha256sum -c SHA256SUMS`: all 4 entries returned `OK`.

## Corrections

### HOOK2-SPEC-01: zero identities

`EnsembleEpochController` now declares explicit typed errors `ZeroOwner`, `ZeroRouter`, and `ZeroPoolId`. Its constructor rejects each corresponding zero identity before roster validation or immutable assignment.

Added independent tests:

- `test_constructorRejectsZeroOwner`
- `test_constructorRejectsZeroRouter`
- `test_constructorRejectsZeroPoolId`

The existing `test_constructorBindsDomainAndOrderedRoster` remains the nonzero benign deployment control and verifies the exposed owner, router, pool ID, phase, roster, weights, and roster hash.

### HOOK2-SPEC-02: finalized observation history

`EnsembleEpochController` now stores an epoch-keyed complete `EpochState` snapshot in `_historicalStates` during `resetEpoch`, after the `FINALIZED` phase check and before any current observation field is cleared. `getHistoricalState(uint64 epoch)` exposes that snapshot. Reopening does not write this mapping, so IDLE/reset and reopen cannot overwrite the finalized snapshot with fresh current state.

`test_resetAndReopenPreservesFinalizedHistoricalObservation` checks after both owner reset and reopen that:

- current `getObservation()` reverts `ObservationUnavailable` and the reopened generation has no initialized current observation;
- the historical snapshot remains `FINALIZED` with unchanged epoch/generation, origin/end, starting tick, last observed time/tick, active position-set hash, swap count, and all five elapsed bins;
- the complete historical state equals the pre-reset finalized state;
- prior forecast, complete policy record, policy digest, and config hash remain unchanged.

The existing reset/reopen test was also strengthened to compare the complete prior forecast and policy record rather than only forecast validity. Its identity and all other existing assertions remain intact.

`protocol/src/types/EnsembleTypes.sol` was not changed; the existing `EpochState` type was sufficient.

## Strict TDD evidence

All commands ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol` with Foundry `1.5.0-stable` and Solc `0.8.26`.

1. Baseline lifecycle: `forge test --match-path test/unit/EpochLifecycle.t.sol -vvv` returned **28 passed, 0 failed, 0 skipped**.
2. Zero-identity RED: `forge test --match-path test/unit/EpochLifecycle.t.sol --match-test 'test_constructorRejectsZero' -vvv` compiled successfully and returned **0 passed, 3 failed**. Each failure was `next call did not revert as expected`, demonstrating the missing constructor rejection rather than a compilation error. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-zero-red.log`.
3. Zero-identity GREEN: `forge test --match-path test/unit/EpochLifecycle.t.sol --match-test 'test_constructor(RejectsZero|BindsDomainAndOrderedRoster)' -vvv` returned **4 passed, 0 failed, 0 skipped**, including the nonzero control. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-zero-green.log`.
4. Post-zero lifecycle: **31 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-zero-lifecycle.log`.
5. History RED: `forge test --match-path test/unit/EpochLifecycle.t.sol --match-test test_resetAndReopenPreservesFinalizedHistoricalObservation -vvv` compiled successfully and returned **0 passed, 1 failed** with `historical state view unavailable`; the trace showed the unrecognized `getHistoricalState(uint64)` selector. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-history-red.log`.
6. History GREEN: the same focused command returned **1 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-history-green.log`.
7. Post-history lifecycle: **32 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-history-lifecycle.log`.
8. Final reset/reopen focused run after strengthening the historical forecast/policy assertions: **2 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-history-final.log`.

## Final verification gates

- `forge test -vvv`: **3 suites, 53 passed, 0 failed, 0 skipped**:
  - lifecycle: **32 passed**;
  - forecast validation: **19 passed**;
  - toolchain: **2 passed**.
  - Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-full-suite.log`.
- `forge fmt --check`: exit 0.
- `forge lint`: exit 0.
- `forge build --force`: exit 0; 71 files compiled successfully with Solc 0.8.26.
- Gate logs: `hook2-repair-01-fmt.log`, `hook2-repair-01-lint.log`, and `hook2-repair-01-build.log` in the scratch directory.

Programmatic source/log identity audit confirmed **28 preserved lifecycle identities**, exactly **4 new identities**, **53 unique declared tests**, and **53 unique executed `[PASS]` identities**, with no missing or unexpected tests. Audit log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-identity-audit.log`.

## Final SHA-256 hashes

```text
77373492f5b454c2ae28b4e59eceb4737990fc7358d619b55b14b7e1911dcefa  protocol/src/EnsembleEpochController.sol
daddcdd87bf79890f2871303b31f8bb51c89036399eb4fc7988052e5012aad7d  protocol/src/types/EnsembleTypes.sol
fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491  protocol/test/unit/EpochLifecycle.t.sol
```

Hash manifest: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-repair-01-SHA256SUMS`.

## Modified paths

- `protocol/src/EnsembleEpochController.sol`
- `protocol/test/unit/EpochLifecycle.t.sol`
- `verification/HOOK-2-REPAIR-01.md` (this receipt)

No other source, test, configuration, dependency, documentation, or workflow file was modified. No Git, network, RPC, deployment, credential, publication, or submission operation was performed. No blockers remain in the requested local repair scope.
