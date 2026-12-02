# HOOK-4B Independent Specification Re-review 02

## Verdict: PASS

No binding HOOK-4B specification gap remains in the repaired, hash-bound local implementation. Q-01 is closed for the required malformed-result classes: invalid external occupancy, weights, one-valid weight changes, and missing-score placeholders revert the entire finalization before any malformed score evidence or persistent influence transition can survive.

Approval is limited to the local HOOK-4B deterministic occupancy-scoring and persistent-influence specification and the exact files in `verification/HOOK-4B-REVIEW-MANIFEST.json` (manifest SHA-256 `a735075505559c15f631d32ceebe73be7b97b02c3b149dda5898d88bbe3ede69`). This is not quality/security approval, production approval, deployment approval, economic evidence, external admission, publication, or Hookathon submission approval. Scores are calibration nats relative to uniform, not LP return.

No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Independent basis and hash binding

The binding sources read were `MATH.md` §3–4.6, `docs/CONTRACTS.md` §5, `TESTING.md` forecast/scoring/missingness requirements, `research/integrator/math-fixture.json`, and `tools/math_fixture.py`. The review also inspected all production contracts/libraries and all eight Solidity suites in the manifest, the pinned configuration/dependency locks, the prior specification and quality reviews, and `verification/HOOK-4B-REPAIR-01.md`. Installed v4 security guidance was applied to caller authorization, return-delta permissions, external-call atomicity, settlement, and deployment trust boundaries; exact project sources and specifications controlled.

Programmatic SHA-256 recomputation found **23/23 manifest entries matched before execution**, **23/23 matched immediately after temporary-probe removal**, and **23/23 matched after the final test/format/forced-build gates**. The temporary `protocol/test/review/` directory was removed. No production, frozen test, configuration, remapping, dependency, fixture, or manifest file was modified. The only retained file created by this review is this report.

Repaired-file hashes bound to this verdict:

```text
a5ba8fd2bce551185b715d8e7dca6dbcccdda7bbc123abbb482fb2885979eafd  protocol/src/EnsembleHook.sol
efd3864b3ccd0adb53b270bb72c97a10ae79ac1cf47381353efd229709ec08e8  protocol/test/integration/ScoringLifecycle.t.sol
805d230393858e0dc2311e6f595ee7bed493d432da67908e879fbcd181fc492c  protocol/src/EnsembleScoring.sol
f15b9e9cf63a218d5fef12e9086f04501017b6e75a3de40061b79b39d85d911f  protocol/src/libraries/FixedPointScoring.sol
```

## Q-01 repair assessment

`EnsembleHook._scoreFinalizedEpoch` now performs the required checks as the first statements after the external `scoring.score(...)` call and before any score record, forecast, policy, persistent weight/roster, or event mutation:

1. Five `yWad` entries are accumulated with `yWad[i] > WAD - ySum` rejection before addition. This rejects an individual value above WAD, every prefix above WAD, and addition overflow without performing an overflowing sum. Exact final sum WAD is required.
2. `newWeights[0] > 0`, `newWeights[0] < WAD`, and `newWeights[1] == WAD - newWeights[0]` prove both weights positive and exact sum WAD without addition overflow. Zero, WAD, oversized, and missummed weights fail closed.
3. Exactly one valid forecast requires both returned weights to equal both old weights.
4. Every invalid/missing curator requires a zero returned score placeholder, preserving the canonical hash domain without inventing a numeric score for missing evidence.

All failures use `InvalidScoreResult()`. Although the base CLOSING-to-FINALIZED transition occurs before the module call, it is in the same transaction; any postcondition failure reverts that transition together with all score-related effects. The five real-hook regressions and the new independent probe confirmed byte-identical CLOSING state and unchanged roster, forecasts, policy/digest, and score availability after revert.

The canonical benign finalization path, event order/payloads, score-set hash, and scoring math were not changed. Existing exact event/hash and persistent-weight controls remained green.

**Remaining trust boundary:** these structural checks do not prove that valid-looking occupancy, scores, or weights from a malicious module are truthful. The canonical `EnsembleScoring` module remains a trusted deployment artifact. A later deployment process must verify its canonical runtime code and deployed address; a nonzero address, ABI compatibility, or `code.length` alone is not canonical-module verification.

## Complete HOOK-4B requirement trace

### 1. Exact occupancy apportionment

- Five `uint64` elapsed inputs are summed in `uint256`, so their total and WAD products cannot overflow. Zero total reverts `EmptyObservation` before division or scoring.
- `FullMath.mulDiv` computes each floor and `mulmod` each exact fractional remainder. With five bins, at most four residual WAD units remain; the bounded selection loop cannot exhaust the five-element `selected` array.
- Strict remainder comparison and ascending bin order implement largest-remainder apportionment with fixed bin-index tie-breaking. Output mass is exactly WAD. Canonical `[5,15,40,25,15]` and residual-tie `[1,1,1,0,0]` vectors passed exactly.
- Hook close paths flush the prior tick's half-open bin to the exclusive observation end. Finalization rejects an initialized CLOSING observation whose cursor is short of the end. Real no-swap, same-timestamp, far-tail, exact-end, late-swap, and post-close controls preserve exact elapsed mass and frozen tick semantics.

### 2. Bounded logarithm, exponential, and Decimal agreement

- Only enabled forecasts undergo the existing five-bin floor/sum validation. Priors must be positive and sum exactly WAD; malformed enabled vectors are rejected rather than normalized or substituted.
- The uniform reference gives `ratio=q*5`, with a validated domain inside `[5e12,5e18]`. Power-of-two reduction needs at most 18 upward and two downward steps within the 20-iteration cap. The reduced atanh argument is at most `1/3`; the 48-term cap and zero-term exit bound evaluation.
- Score terms use independent signed division truncating toward zero. Valid score magnitudes leave negation, clipping, exponent products, and Taylor recurrences far inside signed 256-bit range.
- Loss is `-score`, clipped to `[-2,2]`; exponent `-0.2*loss` has the correct sign and lies in `[-0.4,0.4]`. The signed exponential uses at most 32 iterations, zero-term exit, and a positivity check. A higher score produces a larger raw update factor.
- Two-valid normalization floors the first ordered cumulative boundary and telescopes the second to exact WAD. Either positive member rounding to zero reverts; a one-unit prior survives an equal-score update exactly.
- Final differential results remained within the predeclared **256 score-unit / 512 weight-unit** tolerances: canonical score errors **+1/-3**, canonical weight errors **0/0**, and one-hot extreme errors **-1/-13 score units** and **+1/-1 weight units**.

### 3. Zero, one, and two valid forecasts; missingness and re-entry

- **Zero valid:** `lockCohort` finalizes `NO_APPLIED_FORECAST` without an observation origin, score record/hash, scored forecast, scoring event, or weight update. Failed/expired allocation likewise creates no scored epoch. Module-level zero-valid calls return deterministic occupancy, zero score slots, and unchanged priors but do not themselves create availability records.
- **One valid:** current aggregation uses exactly the valid forecast; only that curator is scored and receives an available record. Both persistent weights and the current roster hash remain exactly unchanged. The missing curator remains `scored=false`, its score view reverts `ScoreUnavailable`, and its zero placeholder is distinguished by availability in the score-set hash.
- **Two valid:** aggregation uses the actual stored weights and finalization applies the bounded update to both. Positive exact-WAD weights are recomputed into the current roster hash.
- Consecutive missing rounds preserve exact stored weights. Re-entry aggregation begins from the unchanged stored weight, and the next two-valid epoch uses updated persistent weights rather than resetting to equal priors.

### 4. Finalization, availability, events, and hashes

- `finalizeManual` retains the complete-observation, CLOSING-phase, and grace-period guards. Scoring occurs only for an initialized, locked `OBSERVATION_COMPLETE` epoch. A second finalization rejects on phase; any scoring or postcondition failure restores CLOSING atomically.
- Valid curator records store signed score and old/new weights; epoch records store exact occupancy, prior roster hash, and score-set hash. Missing score reads remain unavailable rather than numeric zero.
- `SCORE_SET_DOMAIN` hashing binds chain, hook, pool, epoch, grid, prior roster, occupancy, per-curator availability, both score slots, and old/new weights. `CuratorScored` is emitted only for valid curators; `EpochScored` binds prior/new roster hashes, score-set hash, occupancy, and new weights.
- Only `PolicyRecord.predictorScoreSetHash` is added at scoring. The locked policy digest, policy/state historical roster hashes, config/grid, and allocation origin remain unchanged.

### 5. Current versus historical roster and reset/reopen

- Persistent `_weights` and current `_rosterHash` advance together from the ordered curator identities and new weights. The finalized epoch's state and policy retain the prior roster hash.
- Reset requires owner, FINALIZED phase, and full removal of the live center position. It snapshots the complete finalized state before clearing current observation fields. Reopening snapshots the updated current roster hash into the new epoch while historical states, forecasts, policies, and score records remain readable and unchanged.

### 6. Preserved pinned-v4 settlement and occupancy behavior

- The hook still enables only `afterSwap`, verifies the PoolManager caller and fixed PoolId, returns zero hook delta, and leaves all return-delta permissions disabled. Unused entrypoints revert with the typed error.
- Router unlock origin, manager callback, typed operation digest, exact position owner/salt/range, signed liquidity changes, sync/transfer/settle, take, token limits, balance reconciliation, and atomic rollback remain intact.
- All 26 direct-position and 10 occupancy-integration identities passed, including real swaps, principal/fees reconciliation, increase/reduce/remove, minimum-output rollback, live-position reset rejection, and historical reopen controls. No five-range, vault, deployment, oracle/Reactive, or economic behavior was introduced or approved.

## New independent adversarial probe and benign control

Temporary file: `protocol/test/review/Hook4BSpecReview02Probe.t.sol`. Both tests used actual public entrypoints and the real pinned local PoolManager, router, ERC20 settlement, commit/reveal lifecycle, and CREATE2-mined hook.

1. **Adversarial prefix-overflow occupancy:** an ABI-compatible module returned `yWad=[WAD,1,0,0,0]`, valid-looking weights, and nonzero scores. The first prefix equals WAD and the second lane specifically exercises the overflow-safe prefix guard rather than repeating the existing zero-sum case. Real two-valid finalization reverted with `InvalidScoreResult()`. Complete CLOSING state, full policy and policy digest, both full forecasts, roster weights/hash, epoch score availability, and both curator score availabilities were unchanged.
2. **Benign one-valid boundary control:** the canonical module and real hook used priors `[1,WAD-1]`, one valid uniform forecast, and a no-swap center observation. Finalization succeeded with exact zero score, unchanged one-unit/WAD-minus-one weights and roster hash, exact center occupancy WAD, missing-curator unavailability, and the independently computed domain-bound score-set hash.

Focused result: **2 passed, 0 failed, 0 skipped**. The probe file and review directory were removed before final verification.

## Full-suite, identity, formatting, build, and size evidence

Commands ran from `protocol/` with Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, and via-IR. Python ran from the workspace root.

- Initial `forge test -vvv`: **118 passed, 0 failed, 0 skipped** across eight suites.
- Final `forge test -vvv` after probe removal: again **118/118**, with **118 unique PASS identities**, no duplicates, failures, or skips.
- Programmatic comparison against the preserved prior 113-test execution log proved **all 113 prior identities preserved**, none removed, and exactly these five additions:
  - `test_invalidScoreResultRejectsMalformedOccupancy`
  - `test_invalidScoreResultRejectsZeroWeight`
  - `test_invalidScoreResultRejectsMissummedWeights`
  - `test_invalidScoreResultRejectsOneValidWeightMutation`
  - `test_invalidScoreResultRejectsNonzeroMissingScorePlaceholder`
- Suite counts: 26 direct-position, 10 occupancy integration, 4 occupancy math, 32 lifecycle, 19 forecast, 2 toolchain, 11 scoring unit, and 14 scoring lifecycle.
- `python3 -m unittest tools.tests.test_math_fixture -v`: **18 passed**.
- `forge fmt --check src test`: exit 0.
- `forge build --sizes --force`: exit 0; **86 files** compiled. Pre-existing lint warnings/notes remain in the build log; this is not a warning-clean claim.

Runtime sizes and EIP-170 margins:

| Contract | Runtime bytes | Margin bytes |
|---|---:|---:|
| `EnsembleHook` | **24,411** | **165** |
| `EnsembleScoring` | 3,348 | 21,228 |
| `EnsembleRouter` | 6,893 | 17,683 |
| `EnsembleEpochController` | 11,274 | 13,302 |

Logs under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-spec-review-02/`:

```text
4d91d03972ea0a3ede133139da410a897f621c4d469ede1b435e2f0f6424bddb  forge-full.log
9cda28e2b4573919d32b5f7431626512dae0e2acf0f9bd755a53cc1a07b10f0f  forge-final.log
1f1d3a9fcb849801c35fd80c0e0d88a14c91eb981991490bc03497ed0e7adccf  python-fixture.log
72187d61ceda0a02e323f58c7dc880a555bba95c8609a796969515bd96f62e6d  probe.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  fmt.log
4949faebfa004bed9c8270903910a013f6ee0aedcc1827413100bb3ef2f74888  build.log
```
