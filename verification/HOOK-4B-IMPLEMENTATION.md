# HOOK-4B implementation receipt

## Status

Local real-v4 implementation candidate, verified with the pinned Foundry toolchain. This is not an independent specification/security/economic review, deployment, Hookathon submission, or submission-readiness claim.

Scope is limited to deterministic five-bin occupancy scoring, signed natural-log curator scores, bounded persistent influence updates, and their real hook finalization/next-epoch integration. No five-range allocation, vault, deployment, oracle/Reactive integration, publication, or submission code was added.

## Implemented behavior

- `EnsembleScoring.score` is an external pure module entrypoint accepting both fixed five-bin forecast vectors, valid flags, two prior weights, and `uint64[5] elapsed`. It returns exact-WAD occupancy, two signed WAD-nat scores, and two updated weights. Zero valid forecasts returns no scores and unchanged weights; one valid forecast scores only that member and preserves both stored weights.
- Public inputs fail closed: prior weights must be positive and sum exactly to WAD without overflowing validation, enabled forecasts must satisfy the existing five-bin probability floor/sum rules, and elapsed time must have a positive total. Disabled forecast vectors are not normalized or substituted.
- `FixedPointScoring.apportionOccupancy` uses exact largest-remainder apportionment with `FullMath.mulDiv`/`mulmod`, largest fractional remainder first, and bin-index tie-breaking. Output mass is exactly WAD. Canonical elapsed `[5,15,40,25,15]` produces `[0.05,0.15,0.40,0.25,0.15]` WAD.
- The original bounded logarithm uses power-of-two reduction to `m in [1,2)`, the atanh series `ln(m)=2*(y+y^3/3+...)`, `y=(m-1)/(m+1)`, at most 20 range steps and 48 series iterations with term-zero exit. `LN2_WAD=693147180559945309`. No Solmate `lnWad`/`expWad` or new dependency is used.
- Scores use `ratio=q*5` and independent signed truncation toward zero for each `y_k*ln(ratio_k)/WAD` term. Uniform forecasts score exactly zero. Scores are forecast-calibration values relative only to uniform, never LP return.
- The bounded update clips loss to `[-2,2]` WAD, uses `eta=0.2`, `tau=0.01`, and evaluates `exp(-eta*loss/WAD)` with an original signed Taylor recurrence capped at 32 iterations with term-zero exit. Exponent input is restricted to `[-0.4,0.4]` WAD.
- Each unnormalized valid weight is evaluated with checked `FullMath.mulDiv` as `P_i*((1-tau)*factor+tau*WAD)/WAD^2`, with one documented final floor. Two-valid normalization uses ordered cumulative-boundary allocation and telescopes exactly to the prior valid mass/full-roster WAD. A positive member rounding to zero reverts; a one-unit prior survives equal scores exactly.
- `EnsembleHook` rejects a zero scoring module, exposes the immutable module, and includes it in CREATE2 constructor mining. Scoring math remains outside hook runtime behind one external module call.
- `finalizeManual` retains the existing complete-observation/grace/phase behavior, then calls scoring once only for an initialized, locked, `OBSERVATION_COMPLETE` epoch. Any module failure reverts the entire finalization and all score/weight mutations. Zero-valid and failed-allocation epochs never create score records.
- Valid forecasts alone are marked `scored=true`. Their curator records contain availability, signed score, and old/new weights. Missing forecasts remain `scored=false`; missing curator score views revert `ScoreUnavailable` rather than exposing numeric zero. Epoch records contain availability, occupancy, prior roster hash, and score-set hash.
- `PolicyRecord.predictorScoreSetHash` is bound by `SCORE_SET_DOMAIN`, chain, hook, pool, epoch, grid, prior roster, occupancy, per-curator availability/scores, and before/after weights. Locked `policyDigest`, config, grid, allocation origin, and historical epoch roster hash are not rewritten.
- Precise `CuratorScored` and `EpochScored` events carry the score/weight transition and domain hashes. Persistent `_weights` and the current `_rosterHash` are recomputed from ordered curators and new weights. The next epoch's commitments and valid-cohort aggregation use those actual weights.
- Consecutive missing rounds preserve exact stored weights. Re-entry uses the unchanged stored weight. Historical forecasts, policies, states, and score records remain readable after reset/reopen.

## Strict RED/GREEN record

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol` with Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, via-IR, and the existing pinned v4-core checkout. Logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/`.

| Slice | Behavioral RED evidence | GREEN evidence |
| --- | --- | --- |
| Canonical apportionment | Missing module compile RED in `hook4b-apportionment-compile-red.log`, then zero stub failed `0 != 0.05e18` in `hook4b-apportionment-behavior-red.log` | `hook4b-apportionment-green.log`; full 94/94 in `hook4b-apportionment-full-green.log` |
| Residual ties | Changing `>` to `>=` failed index-order expectations in `hook4b-residual-tie-mutation-red.log` | Restored strict comparison; focused test passed |
| Canonical log scores | Zero stub error exceeded the predeclared 256-unit tolerance in `hook4b-score-red.log` | `hook4b-score-green.log`; full 96/96 |
| Canonical weight update | Prior-only result missed expected weight by 6,808,287,356,193,235 units in `hook4b-weight-red.log` | `hook4b-weight-green.log`; full 97/97 |
| Real finalization | Weights remained equal and forecasts unscored in `hook4b-finalization-red.log` | `hook4b-finalization-green.log`; full 98/98 |
| Records/domain hash | Missing types compile RED, then default unavailable record in `hook4b-records-compile-red.log` and `hook4b-records-behavior-red.log` | `hook4b-records-green.log`; full 99/99 |
| Precise events | `log != expected log` in `hook4b-events-red.log` | `hook4b-events-green.log`; full 99/99 |
| Missing score availability | Missing curator view did not revert in `hook4b-missing-view-red.log` | `hook4b-missing-view-green.log`; full 100/100 |
| Next-epoch weight binding | Removing `_weights = newWeights` failed `hook4b-next-epoch-mutation-red.log` | Restored hook SHA-256 `1475972f...55fd`; focused GREEN and full 101/101 |
| Missing/re-entry | Changing `validA && validB` to `validA || validB` failed `hook4b-reentry-mutation-red.log` | Restored module SHA-256 `8d184f12...a865`; focused GREEN and full 102/102 |
| Prior validation | Zero/missummed priors did not revert in `hook4b-prior-validation-red.log` | `hook4b-prior-validation-green.log` |
| Enabled-q validation | Malformed enabled forecast did not revert with the required validation error in `hook4b-q-validation-red.log` | `hook4b-q-validation-green.log`; full 104/104 |
| Zero elapsed | Removing the positive-total guard failed `hook4b-zero-elapsed-mutation-red.log` | Restored and focused GREEN |
| Exponent sign | `exp(+eta*loss)` failed the canonical weight oracle/order in `hook4b-wrong-sign-mutation-red.log` | Restored negative exponent and focused GREEN |
| Loss clipping | Removing the clip failed the one-hot extreme oracle in `hook4b-clipping-mutation-red.log` | Restored and focused GREEN |
| Rounding vanish | Removing zero-weight rejection failed unit and real-hook rollback tests in `hook4b-rounding-mutation-red.log` and `hook4b-rollback-mutation-red.log` | `hook4b-rollback-green.log` and restored unit GREEN |
| Zero module | Removing constructor rejection failed `hook4b-constructor-mutation-red.log` | Restored and final lifecycle suite GREEN |

Mutation probes were immediately restored. The math library SHA-256 after the zero-elapsed/wrong-sign probes was restored to `f9da82ae...88b6` before final lint cleanup; final source hashes are listed below.

## Differential Decimal oracle

Tolerances were declared in the Solidity test before the assertions: **at most 256 absolute WAD units per score** and **at most 512 absolute WAD units per weight**. Independent expected integers were generated with Python `Decimal` at precision 80, not by reading Solidity results. Oracle output: `hook4b-decimal-oracle.log`.

| Vector | Expected integer | Solidity error (actual - expected) |
| --- | ---: | ---: |
| Canonical A score | 138629436111989061 | +1 |
| Canonical B score | 1098819906876779 | -3 |
| Canonical A weight | 506808287356193235 | 0 |
| Canonical B weight | 493191712643806765 | 0 |
| One-hot low-center score | -12206072645530173729 | -1 |
| One-hot high-center score | 1609433912426100353 | -13 |
| One-hot low-center weight | 328666031193100003 | +1 |
| One-hot high-center weight | 671333968806899997 | -1 |

All values are within the predeclared bounds; no tolerance was loosened. Additional tests cover exact uniform zero, one-hot/clipping extremes, residual ties, zero valid, one valid, missing/re-entry, one-unit survival, rounding-vanish rollback, malformed inputs, and the wrong-sign mutation.

## Final tests and gas

Final clean command: `forge clean && forge test -vvv` (`hook4b-full-clean-final.log`). It compiled 86 files and discovered all eight suites:

- `EnsembleScoringTest`: **11 passed**
- `ScoringLifecycleTest`: **9 passed**
- `EpochLifecycleTest`: 32 passed
- `DirectPositionLifecycleTest`: 26 passed
- `ForecastValidationTest`: 19 passed
- `OccupancyLifecycleTest`: 10 passed
- `OccupancyMathTest`: 4 passed
- `ToolchainTest`: 2 passed

Total: **113 passed, 0 failed, 0 skipped**. This preserves all 93 baseline test identities and adds 20 scoring tests. Existing integration changes are constructor/module wiring only; no behavioral assertion was weakened. A non-clean post-cleanup invocation discovered only 57 tests and was rejected as incomplete (`hook4b-full-final-postcleanup.log`), not reported as the full gate.

`python3 -m unittest tools.tests.test_math_fixture -v`: **18 passed** (`hook4b-python-final.log`). Canonical fixture SHA-256 remains `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.

New unit-test gas from the clean run:

| Test | Gas |
| --- | ---: |
| `test_apportionmentBreaksResidualTiesByBinIndex` | 20,272 |
| `test_apportionsCanonicalElapsedExactlyWithZeroValid` | 20,016 |
| `test_canonicalScoresMatchDecimalReferenceWithin256WadUnits` | 94,270 |
| `test_canonicalWeightsMatchDecimalReferenceWithin512WadUnits` | 89,373 |
| `test_oneHotClippingExtremesMatchDecimalReference` | 135,362 |
| `test_oneValidHasNoScoreDrivenWeightChange` | 44,179 |
| `test_publicEntrypointRejectsInvalidPriorWeights` | 28,880 |
| `test_publicEntrypointValidatesOnlyEnabledForecasts` | 55,603 |
| `test_roundingVanishRevertsButOneUnitEqualPriorSurvives` | 192,069 |
| `test_uniformForecastScoresExactlyZeroAndPreservesNonuniformPriors` | 69,275 |
| `test_zeroElapsedIsRejectedBeforeScoring` | 16,663 |

New real-v4 lifecycle-test gas from the same run:

| Test | Gas |
| --- | ---: |
| `test_consecutiveMissingAndReentryUseExactStoredWeights` | 44,325,704 |
| `test_constructorRejectsZeroScoringAndExposesModule` | 163,522,526 |
| `test_failedAllocationNeverCreatesScores` | 41,243,903 |
| `test_finalizationStoresAvailableRecordsAndDomainBoundScoreSetHash` | 42,458,864 |
| `test_finalizationUpdatesPersistentWeightsAndMarksValidForecasts` | 42,333,695 |
| `test_nextEpochCommitmentsAndAggregationUseUpdatedWeights` | 43,118,950 |
| `test_scoringFailureRollsBackEntireFinalization` | 10,492,121 |
| `test_singleValidPreservesMissingWeightAndScoreUnavailable` | 42,075,257 |
| `test_zeroValidEpochNeverCreatesScores` | 40,905,653 |

These are local test-execution measurements, including harness deployment/mining and real PoolManager operations, not production gas ceilings or economic evidence.

## Formatting, lint, build, and size

- Mechanical `forge fmt` ran only on owned Solidity files. `forge fmt --check` on those files: pass.
- `forge lint`: exit 0 (`hook4b-lint-clean-final.log`). Remaining warnings/notes are the pre-existing registry/router/harness items; new bounded casts and canonical hash sites have explicit lint documentation.
- `forge build --sizes --force`: pass; 86 files compiled with Solc 0.8.26 (`hook4b-build-sizes-final-postcleanup.log`).
- `EnsembleHook`: **23,977 runtime bytes**, **26,647 initcode bytes**, **599 runtime margin bytes**, **22,505 initcode margin bytes**.
- `EnsembleScoring`: **3,348 runtime bytes**, 21,228 runtime margin bytes.
- `EnsembleEpochController`: 11,274 runtime bytes.
- Test-only `IncompleteObservationHook`: 24,024 runtime bytes, 552 runtime margin bytes.

The production hook remains below EIP-170. No checks were removed to fit.

## Files and final SHA-256

Created:

- `protocol/src/libraries/FixedPointScoring.sol`
- `protocol/src/EnsembleScoring.sol`
- `protocol/test/unit/EnsembleScoring.t.sol`
- `protocol/test/integration/ScoringLifecycle.t.sol`
- `verification/HOOK-4B-IMPLEMENTATION.md`

Modified:

- `protocol/src/types/EnsembleTypes.sol` — additive score domain/record types only
- `protocol/src/EnsembleHook.sol`
- `protocol/src/EnsembleEpochController.sol` — comment only; base lifecycle behavior unchanged
- `protocol/test/integration/V4HarnessBase.t.sol` — scoring deployment and CREATE2 constructor wiring
- `protocol/test/integration/OccupancyLifecycle.t.sol` — constructor compatibility only
- `protocol/test/integration/DirectPositionLifecycle.t.sol` — constructor compatibility only

```text
f15b9e9cf63a218d5fef12e9086f04501017b6e75a3de40061b79b39d85d911f  protocol/src/libraries/FixedPointScoring.sol
805d230393858e0dc2311e6f595ee7bed493d432da67908e879fbcd181fc492c  protocol/src/EnsembleScoring.sol
12f2b30d4c1b0486afb2a2f68696bbfdd8c1a694e1e159539c6bb8449547e300  protocol/src/types/EnsembleTypes.sol
9214742b85323fc1fc31eadfd532d5b4feb441c400be2b6cbde20088398c3ae9  protocol/src/EnsembleHook.sol
1d9314d695b7bc83b014279379b9e4eb03fe853408d3196839e69ea84185fa9c  protocol/src/EnsembleEpochController.sol
d7c85d40f84d2164d6793b840454c1109d73484c88a8d17e851c37c2ce70f1e8  protocol/test/unit/EnsembleScoring.t.sol
94b1eb59f0560535a8260fe56b619c67c58f34c9f5b0c32f76e571ba4174a16f  protocol/test/integration/ScoringLifecycle.t.sol
f8a479334c2b7ad7514be8e8910dee47232243fb20522a448b8c0e7d8643e4de  protocol/test/integration/V4HarnessBase.t.sol
442154f7a7aecf6c79f81b8f621fbb576c71a4b9b7555a098d9e91aa7bd7f2b5  protocol/test/integration/OccupancyLifecycle.t.sol
7ce6ed1ff6561b2698bbef7aa8e7d1645ff0db780b1be01aa815f0b62039e16f  protocol/test/integration/DirectPositionLifecycle.t.sol
3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93  research/integrator/math-fixture.json
```

No Git operation, network/RPC call, deployment, credential use, publication, or submission was performed. Files are left uncommitted.
