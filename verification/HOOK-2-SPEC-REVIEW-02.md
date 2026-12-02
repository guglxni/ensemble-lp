# HOOK-2 Independent Specification Re-review 02

## Verdict: PASS

Both prior Medium findings are fixed in the frozen repaired source, and no binding HOOK-2 specification gap remains. This is hash-bound specification approval only. It is not quality/security approval, actual Uniswap v4 integration proof, production approval, deployment approval, or submission approval.

## Prior-finding disposition

### HOOK2-SPEC-01 — fixed — zero owner, router, and pool identities

- `protocol/src/EnsembleEpochController.sol:22-24,84-100` declares `ZeroOwner`, `ZeroRouter`, and `ZeroPoolId` and rejects each corresponding zero identity before roster validation or immutable assignment.
- The preserved nonzero control deploys with the expected owner/router/pool and opens a valid epoch. Independent probe calls confirmed the three exact typed reverts and the nonzero open path.
- Frozen tests `test_constructorRejectsZeroOwner`, `test_constructorRejectsZeroRouter`, `test_constructorRejectsZeroPoolId`, and `test_constructorBindsDomainAndOrderedRoster` all executed and passed.

### HOOK2-SPEC-02 — fixed — finalized observation history

- `resetEpoch` checks owner and `FINALIZED`, then copies the complete current `EpochState` to `_historicalStates[_state.epoch]` at `protocol/src/EnsembleEpochController.sol:167-180` before clearing any current observation field.
- `getHistoricalState(uint64)` exposes the epoch-keyed snapshot at lines 390-392. `forge inspect EnsembleEpochController methods` reports selector `0x48492a5d` (table prints `48492a5d`).
- Independent multi-epoch probes confirmed after reset, reopen, a second complete lifecycle/reset, and a third reopen that each finalized snapshot remains byte-for-byte equal to its pre-reset state: phase, epoch/generation, origin/end, starting/last ticks, last-observed time, active position-set hash, swap counter, all five elapsed bins, and every other `EpochState` field.
- Current `getObservation()` reverts `ObservationUnavailable` and `observationInitialized()` is false in reset IDLE and freshly reopened states. Rejected repeat reset and stale router application did not alter history; `openEpoch` did not overwrite either prior snapshot.
- Historical forecasts, complete policy records, policy digests, and config hashes remained unchanged. A no-applied-forecast reset/reopen control preserved its exact finalized state without fabricating an initialized observation.
- HOOK-2 exposes no public occupancy-flush mutation, so the probes did not manufacture nonzero counters or elapsed bins. Complete-state equality verifies the actual stored counter/array values without extending the deferred HOOK-4 scope.

## Independent adversarial execution

A new temporary `protocol/test/review/HOOK2SpecRereviewAdversarial.t.sol` used actual public controller entrypoints. Final probe result: **3 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-spec-rereview-adversarial.log`.

1. **Zero identities plus benign control:** exact `ZeroOwner`, `ZeroRouter`, and `ZeroPoolId` reverts; a nonzero deployment exposed the expected immutable identities and entered `COMMIT` with no current observation.
2. **Multi-epoch history/replay adversary:** unauthorized and repeated resets rejected; epoch-1 history survived reset and reopen; an epoch-1 commitment submitted as opaque epoch-2 bytes failed reveal with `ForecastDomainMismatch`; a stale epoch-1 router application failed phase validation; a correctly bound epoch-2 Bob reveal and application succeeded with fresh origin/end/tick/position identity; epochs 1 and 2 then both survived subsequent reset/reopen unchanged, with forecasts/policies/digests/config hashes intact.
3. **No-applied history control:** zero-valid finalization/reset/reopen preserved the exact no-applied state and left both historical and current observations uninitialized rather than fabricating evidence.

The temporary Solidity file and `protocol/test/review/` directory were removed before the final suite and hash verification.

## Full-suite and identity verification

Commands ran from `protocol/` with Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, via-IR.

- Before probes: `forge test -vvv` — **3 suites, 53 passed, 0 failed, 0 skipped**: 32 lifecycle, 19 forecast validation, 2 toolchain. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-spec-rereview-baseline-suite.log`.
- After probe cleanup: the same command returned **3 suites, 53 passed, 0 failed, 0 skipped** with the same suite split. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-spec-rereview-final-suite.log`.
- Programmatic source/log comparison on the final run found **53 unique declared identities and 53 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test. Discovery was nonzero.
- All **28 original lifecycle identities** remain. Exactly **4 new identities** are present: the three zero-identity rejection tests and `test_resetAndReopenPreservesFinalizedHistoricalObservation`.

## Binding requirement trace

- **Construction/opening:** nonzero owner/router/pool and two distinct nonzero curators are enforced; positive weights sum exactly to WAD. Owner-only IDLE → COMMIT retains checked timestamps/addition, positive durations, `commitDeadline < revealDeadline < activationDeadline <= fixedCloseCap`, complete config/grid/roster/epoch binding, and no observation origin at opening.
- **Commit/reveal:** roster-only, nonzero, immutable commitments and strict commit cutoff remain. Reveal retains exact chain/controller/pool/epoch/reference-tick/grid/roster/curator/q/salt binding, validation before mutation, and rejection of wrong/duplicate/missing/late inputs. The new cross-epoch replay probe found no carry or acceptance regression.
- **Cohort/aggregation:** zero valid finalizes without aggregate/digest/observation; one valid copies exact q; two valid uses canonical weighted aggregation. Missing forecasts remain invalid/unscored and roster weights unchanged.
- **Authorized application:** immutable-router authorization, locked nonempty cohort, exact pool/epoch/grid/roster/policy, nonzero position hash, strict activation/cap cutoffs, checked capped positive end, canonical origin fields, and `ALLOCATION_APPLIED` remain intact. Rejected stale/early/late calls do not create observations.
- **Failure/close/finalization:** router failure and permissionless expiry retain explicit no-applied outcomes. ACTIVE → CLOSING waits for exclusive end; CLOSING → FINALIZED waits for checked grace and runs once. Reset remains owner-only from FINALIZED.
- **Reset/reopen/history:** finalized state is snapshotted before clearing; current observation is unavailable/fresh; epoch-keyed forecasts/policies/digests/config hashes and complete historical states persist; IDLE/reopen cannot overwrite them.
- **Deferred boundaries:** no scoring, actual router/PoolManager call, hook/afterSwap, vault, oracle, Reactive integration, allocation geometry, or occupancy flushing is required by this unit. Their absence is not a HOOK-2 defect.

## Frozen hash verification

Independently recomputed all ten SHA-256 entries before execution and again after deleting the temporary probe: **10/10 matched both times**.

```text
daddcdd87bf79890f2871303b31f8bb51c89036399eb4fc7988052e5012aad7d  protocol/src/types/EnsembleTypes.sol
b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2  protocol/src/libraries/CommitReveal.sol
77373492f5b454c2ae28b4e59eceb4737990fc7358d619b55b14b7e1911dcefa  protocol/src/EnsembleEpochController.sol
fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491  protocol/test/unit/EpochLifecycle.t.sol
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
bfbd0cb2fc15136ba607c72d9f27d1c5d1ad994f3ea1e648846edc3bcecf25bd  protocol/test/Toolchain.t.sol
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
```

No production source, frozen test, configuration, remapping, dependency, or manifest file was modified. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Nonblocking HOOK-4 boundary

`finalizeManual` still sets `OBSERVATION_COMPLETE` while occupancy flushing is deferred and the current unit's elapsed bins remain zero. As in the prior review, this is not a current HOOK-2 specification violation: no score/y claim is made. Treat the label as lifecycle completion only, not proof of a complete occupancy histogram, and revisit it when HOOK-4 adds flushing.
