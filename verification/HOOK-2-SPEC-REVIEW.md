# HOOK-2 Independent Specification Review

## Verdict: REQUEST_CHANGES

Two binding HOOK-2 specification gaps remain: the constructor accepts zero owner/router/pool identities, and reset erases the only contract-readable finalized observation record. Approval is therefore withheld for the hash-bound HOOK-2 unit. This review is limited to specification compliance; it is not quality/security approval, actual Uniswap v4 integration proof, production approval, deployment approval, or submission approval.

## Findings

### HOOK2-SPEC-01 — Medium — zero owner, router, and pool identities are admitted

- **Location:** `protocol/src/EnsembleEpochController.sol`, `constructor`, lines 80–94.
- **Binding expectation:** the unit must have an operable owner-gated opening path, an immutable authorized router boundary, and a fixed actual pool identity (PRD §3–4; ARCHITECTURE §3–4; docs/CONTRACTS.md §1 and §3). Zero addresses/IDs must not instantiate unusable authorization roles or a fabricated zero product pool.
- **Actual:** the constructor validates only curator/weight shape and values. It assigns `owner_`, `router_`, and `poolId_` without nonzero checks.
- **Independent reproduction:** temporary probe `test_review_constructorAdmitsZeroIdentities_andZeroPoolActivates` passed, confirming that:
  1. `_deploy(address(0), POOL_ID, address(0))` succeeds and exposes zero `owner`/`router`; a nonzero caller then cannot open because `openEpoch` reverts `UnauthorizedOwner`.
  2. A separately deployed controller with `poolId == bytes32(0)` and otherwise valid roles completes commit, reveal, cohort lock, and router application, entering `ACTIVE` with an initialized observation bound to the zero pool ID.
- **Impact:** zero owner makes the IDLE opening path unusable; zero router removes the authorized success/failure callback path; zero pool permits a complete lifecycle whose commitment, policy, event, and observation domains are bound to no actual fixed pool. The expiry path limits some router-zero liveness impact but does not make the invalid deployment specification-compliant.
- **Required correction:** reject zero `owner_`, `router_`, and `poolId_` in the constructor with explicit typed validation. Add an independent rejection test for each identity and retain a nonzero benign deployment control.

### HOOK2-SPEC-02 — Medium — reset destroys finalized observation evidence instead of preserving history

- **Location:** `protocol/src/EnsembleEpochController.sol`, `resetEpoch` lines 160–174 and `getObservation` lines 347–368; storage declarations lines 73–78.
- **Binding expectation:** TESTING.md §4 tick-time case “Opening and valid reopen” requires a fresh generation with **prior evidence unchanged**; PRD §4 describes FINALIZED → IDLE after the final receipt is persisted. The new epoch must not carry the old current observation, but the finalized epoch's evidence must remain available.
- **Actual:** `resetEpoch` zeroes the observation origin/end, ticks/times, active position-set hash, counters, and elapsed array. Forecasts, policies/digests, and config hashes have epoch-keyed historical mappings, but observations do not. `getObservation()` reads only the cleared current state and has no epoch/generation historical counterpart.
- **Independent reproduction:** temporary probe `test_review_resetErasesFinalizedObservationView` applied an allocation at `1040`, set exclusive end `1140`, closed, and finalized at `1170`. Before reset, `getObservation()` returned `(1040,1140)`. After owner reset it reverted `ObservationUnavailable`, and all observation fields read as zero. The same probe confirmed that the old forecast, policy/digest, and config hash remained stored.
- **Expected vs actual:** expected the finalized observation to remain readable and unchanged while the new current observation is unavailable; actual the only contract-readable observation record is erased. Historical `ALLOCATION_APPLIED` logs remain offchain evidence, but they do not preserve the contract state/view evidence required by the reopen case.
- **Required correction:** persist an epoch/generation-keyed historical observation record and expose an explicit historical view before clearing/replacing current state, or an equivalent design that keeps prior evidence readable while guaranteeing no carry into the reopened epoch. Test both reset and reopen, including unavailable current observation and unchanged prior origin/end/tick/position evidence.

## Frozen-state and execution verification

- Independently recomputed all ten SHA-256 entries in `verification/HOOK-2-REVIEW-MANIFEST.json` before execution and again after deleting every temporary probe. **10/10 matched both times.** Covered:
  - `protocol/src/types/EnsembleTypes.sol`
  - `protocol/src/libraries/CommitReveal.sol`
  - `protocol/src/EnsembleEpochController.sol`
  - `protocol/test/unit/EpochLifecycle.t.sol`
  - `protocol/src/libraries/ForecastValidation.sol`
  - `protocol/test/unit/ForecastValidation.t.sol`
  - `protocol/test/Toolchain.t.sol`
  - `protocol/foundry.toml`
  - `protocol/remappings.txt`
  - `protocol/dependencies.lock.json`
- Ran the complete frozen suite before probes and again after cleanup: **3 suites, 49 passed, 0 failed, 0 skipped** each time: 28 new lifecycle + 19 preserved forecast + 2 toolchain tests.
- Programmatically parsed source test declarations and actual `[PASS]` output: **49 unique expected identities and 49 unique executed identities**, with no missing or unexpected test. Test discovery was nonzero.
- Final suite log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-spec-final-suite.log`.
- No Git, network, RPC, deployment, credential, publication, or submission operation was performed. No production source, frozen test, configuration, remapping, or dependency file was modified.

## Independent adversarial probes

A temporary `protocol/test/review/HOOK2SpecAdversarial.t.sol` invoked only actual public contract entrypoints. Its run was **4 passed, 0 failed, 0 skipped**; log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-spec-adversarial.log`.

1. **Cross-epoch commitment/policy replay plus benign positive control.** An epoch-1 commitment was accepted only as opaque bytes when submitted in epoch 2, but its reveal reverted `ForecastDomainMismatch` and remained invalid. The old epoch-1 policy digest was rejected with `PolicyMismatch`. A correctly bound epoch-2 Bob commitment/reveal locked a valid singleton cohort and applied successfully at `activationDeadline - 1` (`2099`), producing origin `2099` and end `2199`.
2. **Exact activation boundary.** The same valid current-epoch application at `activationDeadline == 2100` reverted `ApplicationWindowClosed` and left observation unavailable; the benign `2099` control then succeeded.
3. **Zero-valid lock.** With no reveals, lock finalized `NO_APPLIED_FORECAST`, retained zero aggregate/digest, and rejected attempted router activation with `WrongPhase(REVEAL, FINALIZED)`. `getObservation()` reverted `ObservationUnavailable`.
4. **Identity and reset findings.** The constructor/zero-pool and reset/history probes reproduced HOOK2-SPEC-01 and HOOK2-SPEC-02 exactly as described above. The reset probe also recorded the deferred-flush behavior discussed below.

The temporary Solidity file and `protocol/test/review/` directory were removed before the final suite and hash verification.

## Requirement trace and assessed non-findings

- **Phases, roster, and opening:** exact six phase labels are used. Two distinct nonzero curators and positive weights summing exactly WAD are enforced; ordered addresses and weights are bound in `rosterHash`. No roster/weight mutator exists. Owner-only IDLE → COMMIT uses checked timestamps/addition, positive durations, `commitDeadline < revealDeadline < fixedCloseCap`, and the strengthened `revealDeadline < activationDeadline <= fixedCloseCap`. `configHash` binds chain, controller, pool, epoch, generation, reference tick, grid, roster, and the complete config. `openedAt` is not used as observation origin. Constructor identity admission is the exception in HOOK2-SPEC-01.
- **Commit/reveal:** commitments are nonzero, roster-only, immutable, and restricted to `now < commitDeadline`; COMMIT → REVEAL is permissionless at/after the deadline. Reveal requires REVEAL, `now < revealDeadline`, an existing commitment, and exact `ForecastValidation.commitment` over every required domain field. Validation occurs before forecast mutation. Bad salt/q/domain/invalid vectors leave `revealed=false` and `valid=false`; duplicate/missing/late paths reject.
- **Cohort lock and missingness:** lock is permissionless at/after reveal cutoff and runs once. Zero valid has no aggregate, policy digest, observation, or score. One valid copies exact q; the missing curator stays invalid/unscored and persistent weights remain unchanged. Two valid uses canonical weighted aggregation. Nonempty policy digests bind pool, epoch, grid, roster, aggregate, and full config transitively.
- **Authorized application:** `markAllocationApplied` requires the immutable router, REVEAL, a locked nonempty valid cohort, exact pool/epoch/grid/roster/policy, nonzero position-set hash, strict activation/cap cutoffs, and checked capped positive end before mutation. It alone sets ACTIVE and the canonical origin/tick/time/hash/zero counters and emits the required `ALLOCATION_APPLIED` fields. Rejected deadline and stale-policy probes left observation unset. This remains an authorization boundary, not actual PoolManager success proof.
- **Receipt correction:** current transaction hash/log index are not trusted Solidity inputs or stored fields. Capturing them from the offchain event receipt is the correct EVM boundary.
- **Failure and expiry:** router-only `markAllocationFailed` works after valid cohort lock; permissionless expiry works at/after activation/cap. Both finalize `NO_APPLIED_FORECAST` without observation or score. The retained aggregate/digest after failure is historical policy data, not activation authority: policy reason becomes `NO_APPLIED_FORECAST`, phase becomes FINALIZED, and cross-epoch old-digest application was explicitly rejected. No activation path for a zero-valid or failed cohort was found.
- **Close/finalize:** ACTIVE → CLOSING waits for the exclusive end; CLOSING → FINALIZED waits for checked end + grace and runs once. No caller-supplied y exists. Owner reset is restricted to FINALIZED, and reopen increments epoch/generation with fresh current forecasts and no carried current observation. Historical observation preservation is the exception in HOOK2-SPEC-02.
- **Views:** current observation correctly distinguishes unavailable from zero through `ObservationUnavailable`; forecast/policy/config/roster views expose their required state. The missing historical observation view is covered by HOOK2-SPEC-02.
- **Deferred boundaries:** no scoring, hook/afterSwap, actual router/PoolManager call, vault, oracle, Reactive integration, allocation geometry, or occupancy flushing is required in this unit. Their absence was not reported as a HOOK-2 defect.

## Nonblocking quality note

`finalizeManual` sets `OBSERVATION_COMPLETE` even though the probe observed `lastObservedAt == observationStartedAt` and all elapsed bins still zero. This is **not** a HOOK-2 finding because occupancy flushing is explicitly deferred to HOOK-4 and no score/y claim is made. Until HOOK-4, treat the label as lifecycle completion only, not proof of a complete occupancy histogram; revisit the label or its documentation when the flush path is added.
