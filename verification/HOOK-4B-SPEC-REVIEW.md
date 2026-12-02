# HOOK-4B Independent Specification Review

## Verdict: PASS

No binding HOOK-4B specification gap was found in the reviewed hash-bound implementation. Approval is limited to the local HOOK-4B deterministic occupancy-scoring and persistent-influence specification and the exact files in `verification/HOOK-4B-REVIEW-MANIFEST.json`.

This is not quality/security approval, production approval, deployment approval, economic evidence, external admission, publication, or Hookathon submission approval. Scores are calibration nats relative to uniform, not LP return. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Independent basis

The binding sources read were `MATH.md` §3–4.6, `docs/CONTRACTS.md` §5, `TESTING.md` forecast/scoring/missingness requirements, `research/integrator/math-fixture.json`, and `tools/math_fixture.py`. `verification/HOOK-4B-IMPLEMENTATION.md` was used only as context. The review inspected the actual public module and hook entrypoints, production arithmetic, iteration bounds, rounding, missingness, finalization rollback, score availability, hash domains, roster updates, and preserved lifecycle behavior.

All **23/23 manifest SHA-256 values matched** before execution. They matched again immediately after temporary-probe removal and after final verification.

## Requirement trace

### 1. Exact occupancy apportionment

- `EnsembleScoring.score` always calls `FixedPointScoring.apportionOccupancy`, including when both forecasts are disabled. Five `uint64` inputs are summed in `uint256`, so their maximum total cannot overflow. Zero total reverts `EmptyObservation` before division or scoring.
- Each floor is computed with `FullMath.mulDiv(elapsed[i],WAD,total)` and each fractional remainder with `mulmod`. For five bins, the residual is at most four WAD units, so the `selected[5]` residual loop is bounded and cannot index past the array.
- Strict `>` remainder comparison plus ascending iteration gives largest-remainder allocation with bin-index tie-breaking. The output telescopes to exactly WAD. The canonical `[5,15,40,25,15]` vector and the independent `[1,1,1,0,0]` residual-tie vector both produced the required exact integer allocation.

### 2. Log score domain, reduction, and signed rounding

- Enabled forecasts alone pass through the existing five-bin floor/sum validation. Disabled vectors are neither normalized nor scored. Priors must be positive and sum exactly to WAD; the `priorWeights[0] > WAD` guard short-circuits before subtraction, and malformed enabled vectors revert rather than being repaired.
- The reference is exactly uniform `q0=0.2`: `ratio=q*5`. Since a validated `q` is at most WAD, multiplication by five is safe. The accepted log-ratio domain is `[5e12,5e18]` WAD units.
- The original log implementation uses power-of-two reduction to `m in [1,2)`. The minimum ratio needs 18 upward reductions and the maximum needs two downward reductions, both inside the 20-iteration cap. Downward integer division cannot undershoot WAD because it occurs only at `reduced>=2*WAD`.
- The atanh argument is `(m-1)/(m+1)`, hence at most `1/3`; the series has a 48-iteration cap and term-zero exit. The signed exponential has a 32-iteration cap, term-zero exit, positivity check, and an input bound of `[-0.4,0.4]` WAD. No Solmate `lnWad`, `expWad`, `FixedPointMathLib`, or new math dependency is called.
- Each score term is independently computed as `int256(yWad[i])*logRatio/WAD`, with Solidity signed division truncating toward zero. With `sum(y)=WAD`, the mathematical score is bounded by the minimum and maximum bin log ratios, approximately `ln(5e-6)` through `ln(5)` nats, so score negation, exponent products, and Taylor recurrences remain far inside signed 256-bit range.
- The clean suite reproduced canonical score errors **+1/-3 WAD units**, exact canonical weights, and one-hot extreme absolute errors of at most **13 score units / 1 weight unit**, all within the predeclared **256/512** tolerances.

### 3. Bounded update and missingness

- `loss=-score` is clipped to `[-2,2]`; the exponent is `-0.2*loss`, so a higher score produces a larger factor. The raw factor is exactly `(1-tau)*exp(-eta*loss)+tau` with `tau=0.01`.
- Two-valid normalization uses ordered cumulative-boundary allocation: the first boundary is floored and the second is the residual to full WAD. This is the two-member `W_S=WAD` case of `MATH.md` §4.5–4.6. Either positive member rounding to zero reverts `RoundedWeightVanished`; a one-unit prior survives an equal-score update exactly.
- **Zero valid, module level:** the module returns deterministic `y`, zero-valued score array entries, and unchanged priors. It does not create availability records; callers must use the valid flags. This is distinct from hook semantics.
- **Zero valid, hook level:** `lockCohort` immediately finalizes `NO_APPLIED_FORECAST`, with no observation origin, score record, score-set hash, scored forecast, event, or weight update. Failed allocation follows the same no-scored-epoch boundary.
- **One valid:** the module scores only the enabled member and returns both stored weights unchanged. The hook marks only that forecast scored, stores only that curator's available score, and preserves both weights and the current roster hash. Missing score views revert `ScoreUnavailable`; a missing member's default zero score is never exposed as available evidence.
- Consecutive missing rounds therefore preserve exact stored weights, and re-entry aggregation starts from the unchanged stored weight. Next-epoch two-valid aggregation uses the updated persistent weights rather than resetting to equal priors.

### 4. Hook finalization and rollback

- The constructor rejects a zero scoring module, exposes it as immutable, and the harness mines the actual CREATE2 hook address with that module in constructor args.
- `finalizeManual` first preserves the initialized-CLOSING complete-observation check, then the original CLOSING/grace/single-shot transition. It calls scoring only when the epoch is initialized, cohort-locked, and finalized as `OBSERVATION_COMPLETE`.
- No reachable applied-observation path exists for zero valid forecasts: allocation application requires a `SINGLE_VALID` or `TWO_VALID` locked policy. A second finalization rejects in the base phase guard.
- The external scoring call and all subsequent record, event, forecast, weight, and roster mutations are in the same transaction. Any scoring failure, including rounding vanish, reverts the base finalization and every score/weight mutation. The real-hook rollback test leaves the complete CLOSING state byte-identical and all score records unavailable.

### 5. Records, events, score-set domain, and roster history

- Valid curator records contain availability, signed score, old weight, and new weight. Epoch records contain availability, exact `y`, prior roster hash, and score-set hash. `CuratorScored` is emitted only for valid curators; `EpochScored` carries prior/new roster hashes, score-set hash, occupancy, and new weights.
- `predictorScoreSetHash` binds `SCORE_SET_DOMAIN`, chain ID, hook address, PoolId, epoch, grid hash, prior roster hash, occupancy, per-curator availability, both score slots, old weights, and new weights. Availability distinguishes a missing member's zero placeholder from an actual zero score. The prior roster hash binds the ordered curator identities and old weights.
- Finalization writes only the policy's `predictorScoreSetHash`; locked `policyDigest`, policy/state roster hashes, config hash, grid, and allocation origin are not rewritten.
- Persistent `_weights` and the current `_rosterHash` are recomputed from ordered curators and new weights. The current epoch's locked state and policy retain the prior roster hash. Reset snapshots that complete state before reopen, and the next opening snapshots the updated current hash. Historical forecasts, policies, score records, and states remain readable.

### 6. Preserved scope and prior behavior

The existing fixed two-curator roster, commit/reveal domains, weighted aggregation, exact five-bin occupancy, close/grace behavior, direct router-owned center position, atomic settlement, live-position reset guard, and historical snapshots remain covered by their original suites. No five-range/vault/deployment behavior was introduced or approved. The production hook remains below EIP-170 with **599 runtime bytes margin**.

## New independent adversarial probe and benign control

Temporary file: `protocol/test/review/Hook4BSpecReviewProbe.t.sol`. All three tests used actual public entrypoints; the lifecycle probe also used the real pinned local `PoolManager`, router, ERC20 settlement, and CREATE2 hook harness.

1. **Adversarial residual tie plus nonuniform update:** elapsed `[1,1,1,0,0]`, priors `[0.9,0.1]`, canonical A, and a high-center/minimum-tail B. An independent precision-100 `Decimal`/`Fraction` oracle computed exact largest-remainder `y`, natural logs with per-term truncation toward zero, clipped exponential factors, floored unnormalized weights, and cumulative-boundary normalization. Expected scores were `0` and `-7600903792878082373`; expected weights were `930365564780106462` and `69634435219893538`. Actual errors were **0/-5 score units and 0/0 weight units**, inside the same predeclared 256/512 tolerances. Exact `y` was `[333333333333333334,333333333333333333,333333333333333333,0,0]`.
2. **Benign one-valid boundary control:** all five elapsed bins were `type(uint64).max`, the enabled forecast was uniform, the disabled vector contained five `uint256.max` values, and priors were `[1,WAD-1]`. The public module returned exact `0.2e18` in every bin, zero scores, and unchanged one-unit/WAD-minus-one weights. This exercised safe elapsed summation, enabled-only validation, and one-valid no-update behavior without rounding erasure.
3. **Roster-history control:** a real two-valid scored epoch changed the current roster hash while the locked state/policy retained the prior hash, policy digest, config hash, and allocation origin. After full removal/reset, the complete historical state was byte-identical to its finalized snapshot; reopening used the updated current hash while epoch-one history stayed unchanged.

Focused result: **3 passed, 0 failed, 0 skipped**. The probe file and `protocol/test/review/` directory were removed. No production, frozen test, configuration, remapping, dependency, fixture, or manifest file was modified.

## Full-suite, identity, build, and size verification

Commands ran from `protocol/` with Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, and via-IR. Python ran from the workspace root.

- `forge clean && forge test -vvv`: **113 passed, 0 failed, 0 skipped**, across eight suites: 26 direct-position, 10 occupancy integration, 4 occupancy math, 32 lifecycle, 19 forecast, 2 toolchain, 11 scoring unit, and 9 scoring lifecycle.
- Final `forge test -vvv` after probe removal returned the same **113/113** result with **113 unique `[PASS]` identities**, no duplicates, failures, or skips.
- Programmatic source/log comparison found exactly **93 baseline declarations + 20 scoring declarations = 113 executed identities**, with none missing or unexpected. A second comparison against the preserved earlier 94-test execution log (93 baseline plus the first scoring addition) found **all 93 baseline identities preserved** and exactly the 20 intended scoring additions.
- `python3 -m unittest tools.tests.test_math_fixture -v`: **18 passed**.
- `forge fmt --check src test`: exit 0.
- `forge build --sizes --force`: exit 0; **86 files** compiled. Runtime sizes: `EnsembleHook` **23,977 B**, `EnsembleScoring` **3,348 B**, `EnsembleRouter` **6,893 B**, and `EnsembleEpochController` **11,274 B**.

Logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/` with prefix `hook4b-independent-spec-`.

## Final hash binding

Final independent recomputation matched **23/23** entries:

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
787875f6fc969498171c094e22e1e108ad8aace03dc416238a28db4845cdbaa6  protocol/src/libraries/OccupancyMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
fb552949a65bcdb33f96d02159554aca17a2e1ec10d9fbaeb5c9a2d410512d23  protocol/src/EnsembleRouter.sol
b1e57712e25165cd45ebf48311206a65e828f3e60206cc8ef2432edc85c210a2  protocol/src/libraries/CommitReveal.sol
3b7f705f3ae4e66dd8e31ccf91b1a0951c88488e5d1d3af7c7f3ebff664992ce  protocol/src/libraries/ForecastValidation.sol
fabf17b2294b01775f8691865f079618b39c87fe8b0ac0da0126440b1ca0f491  protocol/test/unit/EpochLifecycle.t.sol
96e98d69274a5e9f2ec9e235409f51865e4bb778b9e61d245810edf13fc9fe94  protocol/test/unit/ForecastValidation.t.sol
7e6878780e53dc7cd70403198604b910316f068e904fa984a3906faa53142c0d  protocol/test/unit/OccupancyMath.t.sol
bfbd0cb2fc15136ba607c72d9f27d1c5d1ad994f3ea1e648846edc3bcecf25bd  protocol/test/Toolchain.t.sol
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93  research/integrator/math-fixture.json
```
