# HOOK-2 Implementation Receipt

## Scope and status

Implemented the two-curator epoch lifecycle, immutable commit/reveal domain, valid-cohort aggregation, authorized post-success allocation callback, observation origin, close/finalize/reset path, and fail-closed no-applied-forecast outcomes. This is local Solidity unit verification only. It does not claim router/PoolManager integration, deployment, testnet execution, submission readiness, or external publication.

All changes are uncommitted. No Git, network/RPC, deployment, transaction, credential, publication, or submission operation was performed.

## Modified paths

- `protocol/src/types/EnsembleTypes.sol` (extended; HOOK-0 constants preserved)
- `protocol/src/libraries/CommitReveal.sol` (new)
- `protocol/src/EnsembleEpochController.sol` (new)
- `protocol/test/unit/EpochLifecycle.t.sol` (new)
- `verification/HOOK-2-IMPLEMENTATION.md` (this receipt)

No existing forecast library/test, toolchain test, Foundry configuration, remapping, dependency, documentation, backend/frontend/tools, or workflow-state file was edited.

## Implemented semantics

- Shared `Phase` labels are exactly `IDLE`, `COMMIT`, `REVEAL`, `ACTIVE`, `CLOSING`, `FINALIZED`. Shared `EpochConfig`, `EpochState`, `Forecast`, `PolicyRecord`, `AggregateReason`, and `FinalizeReason` are defined once in `EnsembleTypes.sol`.
- Construction fixes `owner`, `poolId`, `router`, and exactly two distinct nonzero curators. Initial weights are positive and sum exactly to `WAD`; overflow and invalid roster lengths/weights revert with typed errors. `rosterHash = keccak256(abi.encode(orderedCurators, orderedWeights))`. There is no weight or roster mutation entrypoint in this unit.
- `openEpoch` is owner-only from `IDLE`, uses checked `uint64` timestamps/addition, and requires positive commit/reveal/observation durations and a positive absolute cap. It enforces `commitDeadline < revealDeadline < fixedCloseCap` and the deliberate fail-closed strengthening `revealDeadline < activationDeadline <= fixedCloseCap`, leaving a bounded application window. `configHash` binds chain, controller, pool, epoch, generation, reference tick, grid, roster, and every config field before `COMMIT`.
- `commit` is restricted to the exact roster during `COMMIT` with `now < commitDeadline`. Zero, duplicate, unknown-curator, wrong-phase, and late commitments revert. Only the commitment is stored before reveal.
- `beginReveal` is permissionless at/after the commit deadline. `reveal` recomputes the accepted `ForecastValidation.commitment` using current chain/controller/pool/epoch/reference tick/grid/roster/`msg.sender`/q/salt, requires exact equality, and calls `ForecastValidation.validate`. Failed reveals do not mark a forecast revealed or valid. Reveal calldata is public; no privacy claim is made.
- `lockCohort` is permissionless at/after reveal cutoff and runs once. Zero valid forecasts finalize with `NO_APPLIED_FORECAST`, no aggregate digest, no observation, and no scored forecast. One valid forecast is copied exactly with `SINGLE_VALID`; the missing member remains invalid/unscored and both persistent weights stay unchanged. Two valid forecasts use the accepted `ForecastValidation.aggregate` with current stored weights and `TWO_VALID`.
- For a nonempty valid cohort, `policyDigest = keccak256(abi.encode(poolId, epoch, gridHash, rosterHash, aggregateQWad, configHash))`. The config hash transitively binds chain/controller/generation and full opening configuration.
- `markAllocationApplied` is router-only, requires `REVEAL`, a locked cohort with one or two valid forecasts, exact pool/epoch/grid/roster/policy identity, and a nonzero active position-set hash. It requires strict `now < activationDeadline` and `now < fixedCloseCap`, computes checked `endCandidate = now + observationDuration`, uses `min(endCandidate, fixedCloseCap)`, and rejects `end <= now` before mutation. Success alone sets `ACTIVE`, the observation origin/end, starting/last tick, last-observed time, position hash, and zero swap/elapsed counters.
- Canonical `ALLOCATION_APPLIED` contains `poolId`, `epoch`, `gridHash`, `policyDigest`, `activePositionSetHash`, `startingTick`, `observationStartedAt`, and `observationEndsAt`; the test uses `expectEmit` against all fields.
- **Protocol correction:** the EVM cannot read the current transaction hash or log index. `allocationTxHash` and `allocationLogIndex` are therefore not accepted as trusted callback inputs and are not stored in `EpochState`. They must be captured offchain from the actual emitted event/receipt. None was fabricated.
- `markAllocationFailed` is router-only after cohort lock; `expireAllocation` is permissionless at/after activation deadline or cap. Both finalize with explicit `NO_APPLIED_FORECAST` and no observation/scored forecast. Failed, infeasible, or late application cannot create q/y/duration/position evidence.
- `requestClose` is permissionless from `ACTIVE` only at/after the exclusive observation end and preserves the origin/cap. It does not accept occupancy arrays or perform HOOK-4 flushing. `finalizeManual` uses checked `observationEndsAt + callbackGracePeriod`, is permissionless from `CLOSING`, and runs exactly once.
- `resetEpoch` is owner-only from `FINALIZED`, makes the current observation unavailable, and preserves historical forecast/policy/config-hash mappings. Reopen increments epoch and generation and starts with empty current forecasts and no carried observation.
- Views expose current phase, config/state, historical forecasts, policies/digests, roster/weights, config hashes, and `observationInitialized`. `getObservation()` reverts `ObservationUnavailable` while unset rather than presenting zero as a measurement.
- No scoring, `afterSwap`, actual router, PoolManager, vault, oracle, Reactive, allocation geometry, exp/log, or UI code was added.

## Strict vertical RED/GREEN evidence

Each behavioral test was introduced individually from `protocol/` with:

```bash
forge test --match-path test/unit/EpochLifecycle.t.sol --match-test <TEST_IDENTITY> -vvv
```

After its minimal implementation, the focused command was rerun and then:

```bash
forge test --match-path test/unit/EpochLifecycle.t.sol -vvv
```

The complete command/trace log is retained at `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-tdd-evidence.log`.

| # | Test identity | Observed RED | Observed GREEN |
|---|---|---|---|
| 1 | `test_constructorBindsDomainAndOrderedRoster` | Exit 1: controller source missing | Focused pass; unit 1/1 |
| 2 | `test_constructorRejectsInvalidRoster` | Exit 1: `RosterMismatch` missing | Focused pass; unit 2/2 |
| 3 | `test_openEpochBindsConfigAndInitializesOnlySetupClock` | Exit 1: `EpochConfig`/`EpochState` missing | Focused pass; unit 3/3 |
| 4 | `test_openEpochRequiresOwnerAndIdlePhase` | Exit 1: `UnauthorizedOwner` missing | Focused pass; unit 4/4 |
| 5 | `test_openEpochRejectsInvalidTimeConfiguration` | Exit 1: `InvalidTimeConfig` missing | Focused pass; unit 5/5 |
| 6 | `test_openEpochRejectsTimestampOverflow` | Exit 1 after withdrawing preimplemented guards: expected revert did not occur | Focused pass; unit 6/6 |
| 7 | `test_commitStoresImmutableCommitmentWithoutRevealData` | Exit 1: `Forecast` missing | Focused pass; unit 7/7 |
| 8 | `test_commitRejectsWrongPhaseCuratorDuplicateAndLateCalls` | Exit 1: `WrongCurator` missing | Focused pass; unit 8/8 |
| 9 | `test_beginRevealOpensOnlyAtCommitDeadline` | Exit 1: `CommitWindowOpen` missing | Focused pass; unit 9/9 |
| 10 | `test_revealStoresOnlyExactValidCommittedForecast` | Exit 1: `reveal` missing | Focused pass; unit 10/10 |
| 11 | `test_revealRejectsWrongPhaseCuratorMissingDuplicateAndLateCalls` | Exit 1: `MissingCommitment` missing | Focused pass; unit 11/11 |
| 12 | `test_revealRejectsWrongSaltForecastAndInvalidCommittedVector` | Exit 1: `ForecastDomainMismatch` missing | Focused pass; unit 12/12 |
| 13 | `test_lockCohortWithZeroValidFinalizesWithoutAggregateOrObservation` | Exit 1: `AggregateReason`/`PolicyRecord` missing | Focused pass; unit 13/13 |
| 14 | `test_lockCohortRequiresRevealPhaseAndDeadline` | Exit 1: `RevealWindowOpen` missing | Focused pass; unit 14/14 |
| 15 | `test_lockCohortWithOneValidUsesExactForecastAndPreservesWeights` | Exit 1: `getPolicyDigest` missing | Focused pass; unit 15/15 |
| 16 | `test_lockCohortWithTwoValidUsesCanonicalWeightedAggregate` | Exit 1: reason `NONE` (0), expected `TWO_VALID` (3) | Focused pass; unit 16/16 |
| 17 | `test_markAllocationAppliedStartsCanonicalObservationOrigin` | Exit 1: `ALLOCATION_APPLIED` missing | Focused pass; unit 17/17 |
| 18 | `test_markAllocationAppliedRequiresRouterLockedCohortAndExactDomain` | Exit 1: `CohortNotLocked` missing | Focused pass; unit 18/18 |
| 19 | `test_markAllocationAppliedRejectsActivationDeadlineAndCloseCap` | Exit 1: `ApplicationWindowClosed` missing | Focused pass; unit 19/19 |
| 20 | `test_markAllocationAppliedRejectsObservationEndOverflow` | Exit 1 after withdrawing checked apply addition: panic `0x11`, expected `TimestampOverflow` | Focused pass; unit 20/20 |
| 21 | `test_markAllocationFailedFinalizesWithoutObservation` | Exit 1: `markAllocationFailed` missing | Focused pass; unit 21/21 |
| 22 | `test_expireAllocationRequiresLockedCohortAndDeadline` | Exit 1: `expireAllocation` missing | Focused pass; unit 22/22 |
| 23 | `test_requestCloseWaitsForExclusiveEndAndPreservesOrigin` | Exit 1: `CloseWindowOpen` missing | Focused pass; unit 23/23 |
| 24 | `test_finalizeManualWaitsForGraceAndRunsExactlyOnce` | Exit 1: `finalizeManual` missing | Focused pass; unit 24/24 |
| 25 | `test_resetAndReopenStartsFreshEpochWithoutCarryingObservation` | Exit 1: `resetEpoch` missing | Focused pass; unit 25/25 |
| 26 | `test_commitRejectsZeroCommitment` | Exit 1: `InvalidCommitment` missing | Focused pass; unit 26/26 |
| 27 | `test_markAllocationAppliedEnforcesAndTruncatesAtFixedCloseCap` | Exit 1 after withdrawing cap minimum: end 1250, expected 1200 | Focused pass; unit 27/27 |
| 28 | `test_constructorRejectsWeightSumOverflow` | Exit 1: panic `0x11`, expected `InvalidRosterWeights` | Focused pass; unit 28/28 |

Cycles 6, 20, and 27 initially passed because the checked/capped helper path had already been exercised by an earlier vertical slice. The relevant guard was then withdrawn and the test rerun to obtain the recorded behavioral RED before restoring the minimal implementation; this is disclosed rather than presenting the initial pass as RED. Cycle 10 required a harness correction: computing the commitment before `vm.prank(ALICE)` prevents the helper's external view call from consuming the prank. Post-green refactors removed the duplicate phase storage and consolidated policy/finalization writes; the full unit file passed after each refactor.

The retained HOOK-1 suite independently covers commitment mutations for chain ID, hook/controller address, pool, epoch, opening reference tick, grid, roster, curator, and q. HOOK-2 adds controller-level wrong salt/q/invalid vector rejection and exact application-domain mutations for pool/epoch/grid/roster/policy.

## Final test identities

Programmatic source parsing found 28 unique HOOK-2 test identities, matching the 28 executed tests:

1. `test_constructorBindsDomainAndOrderedRoster`
2. `test_constructorRejectsInvalidRoster`
3. `test_constructorRejectsWeightSumOverflow`
4. `test_openEpochBindsConfigAndInitializesOnlySetupClock`
5. `test_openEpochRequiresOwnerAndIdlePhase`
6. `test_openEpochRejectsInvalidTimeConfiguration`
7. `test_openEpochRejectsTimestampOverflow`
8. `test_commitStoresImmutableCommitmentWithoutRevealData`
9. `test_commitRejectsWrongPhaseCuratorDuplicateAndLateCalls`
10. `test_commitRejectsZeroCommitment`
11. `test_beginRevealOpensOnlyAtCommitDeadline`
12. `test_revealStoresOnlyExactValidCommittedForecast`
13. `test_revealRejectsWrongPhaseCuratorMissingDuplicateAndLateCalls`
14. `test_revealRejectsWrongSaltForecastAndInvalidCommittedVector`
15. `test_lockCohortRequiresRevealPhaseAndDeadline`
16. `test_lockCohortWithZeroValidFinalizesWithoutAggregateOrObservation`
17. `test_lockCohortWithOneValidUsesExactForecastAndPreservesWeights`
18. `test_lockCohortWithTwoValidUsesCanonicalWeightedAggregate`
19. `test_markAllocationAppliedStartsCanonicalObservationOrigin`
20. `test_markAllocationAppliedRequiresRouterLockedCohortAndExactDomain`
21. `test_markAllocationAppliedRejectsActivationDeadlineAndCloseCap`
22. `test_markAllocationAppliedRejectsObservationEndOverflow`
23. `test_markAllocationAppliedEnforcesAndTruncatesAtFixedCloseCap`
24. `test_markAllocationFailedFinalizesWithoutObservation`
25. `test_expireAllocationRequiresLockedCohortAndDeadline`
26. `test_requestCloseWaitsForExclusiveEndAndPreservesOrigin`
27. `test_finalizeManualWaitsForGraceAndRunsExactlyOnce`
28. `test_resetAndReopenStartsFreshEpochWithoutCarryingObservation`

## Final verification commands and results

Run from `protocol/` with Foundry `1.5.0-stable` and Solc `0.8.26`:

```bash
forge test --match-path test/unit/EpochLifecycle.t.sol -vvv
```

Exit 0; 28 passed, 0 failed, 0 skipped.

```bash
forge test -vvv
```

Exit 0; 3 suites, 49 passed, 0 failed, 0 skipped: 28 new lifecycle tests plus the preserved 19 forecast tests and 2 toolchain tests.

```bash
forge fmt --check src/types/EnsembleTypes.sol src/libraries/CommitReveal.sol src/EnsembleEpochController.sol test/unit/EpochLifecycle.t.sol
```

Exit 0; formatting clean.

```bash
forge lint src/types/EnsembleTypes.sol src/libraries/CommitReveal.sol src/EnsembleEpochController.sol
```

Exit 0; compiler successful with no lint diagnostics. Scoped suppressions document the mandatory canonical ABI hashing, checked cast, and stable lowercase immutable getter API.

```bash
forge build --sizes --force
```

Exit 0; 71 files compiled successfully. `EnsembleEpochController`: runtime 9,828 bytes, initcode 11,133 bytes, runtime margin 14,748 bytes, initcode margin 38,019 bytes. `CommitReveal`: runtime 16 bytes, initcode 44 bytes. `ForecastValidation` remains runtime 1,629 bytes/initcode 1,659 bytes.

Relevant final test gas (includes each test's full setup, not a deployment or isolated method quote): two-valid lock/aggregate test 885,115 gas; successful apply/origin test 789,660 gas; cap enforcement/truncation test 787,456 gas.

## Final source SHA-256

```text
daddcdd87bf79890f2871303b31f8bb51c89036399eb4fc7988052e5012aad7d  protocol/src/types/EnsembleTypes.sol
b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2  protocol/src/libraries/CommitReveal.sol
db75a1a22a05ca7b1c37c0f0fbdd47d5ea13e6f6bd68a05103d9e67dc7e008db  protocol/src/EnsembleEpochController.sol
efd98b7e52aef73de4dc776445d910ebdadf7e550201c7784b1920453e042b0b  protocol/test/unit/EpochLifecycle.t.sol
```

Preserved-file readback matches the HOOK-1 receipt exactly:

```text
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
```

## Remaining boundaries

No actual router or PoolManager calls exist in this unit, so the callback is an authorization/state-boundary test, not proof of a successful liquidity operation. Occupancy flushing, scoring/weight updates, allocation geometry, and receipt RPC capture remain later units. No blockers were encountered in the owned local scope.
