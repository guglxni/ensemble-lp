# HOOK-4B Independent Quality and Security Review

## Verdict: CHANGES REQUIRED

One **IMPORTANT** finding was reproduced through the real hook finalization path. The canonical `EnsembleScoring` implementation and the preserved lifecycle suites passed, but `EnsembleHook` accepts structurally invalid results from its external scoring module and persists them as available evidence and current roster state. Approval is withheld until that trust boundary is closed or explicitly constrained by a verified canonical-module deployment mechanism plus defensive postcondition checks.

This review is limited to the exact local files in `verification/HOOK-4B-REVIEW-MANIFEST.json`. It is not production, deployment, economic, publication, or Hookathon submission approval. Scores remain calibration nats relative to uniform, not LP return. No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Findings

### CRITICAL

None.

### IMPORTANT

#### Q-01: Malformed scoring-module results can create false available occupancy and erase positive roster weight

**Status:** Reproduced with the actual public `EnsembleHook` entrypoints and the real pinned local v4 harness.

**Locations:**

- `protocol/src/EnsembleHook.sol:124-135`: construction rejects only the zero scoring address; no module code identity is established.
- `protocol/src/EnsembleHook.sol:194-236`: the external result is written to score records, policy, persistent weights, roster hash, and events without validating returned occupancy or weights.
- `protocol/src/libraries/ForecastValidation.sol:63-65`: later two-valid aggregation checks only the weight sum, so a zero member weight produced by the module is accepted.

**Reproduction:** A temporary ABI-compatible module returned:

```solidity
yWad = [uint256(0), 0, 0, 0, 0];
scores = [int256(123), -456];
newWeights = [uint256(0), WAD];
```

The probe then executed the real public sequence: initialize/open, commit/reveal both valid forecasts, lock cohort, apply the center position through the router and real `PoolManager`, request close, and call `finalizeManual()`.

Finalization succeeded rather than reverting. Readback showed:

- `getEpochScore(1).available == true` while the five returned occupancy entries summed to **0**, not WAD;
- current roster weights became **`[0, WAD]`**, erasing Alice's initially positive influence;
- Alice's available curator record stored `newWeight == 0`;
- after full removal, reset, and reopen, the next two-valid policy aggregate exactly equaled Bob's forecast, proving that the invalid zero weight was consumed by the next epoch.

The focused test was `test_malformedExternalModuleCanPersistZeroOccupancyAndErasePositiveWeight`. It passed, demonstrating the defective behavior. The complete temporary probe suite was **4 passed, 0 failed, 0 skipped**.

**Impact:** A defective, incorrectly selected, or malicious immutable module can violate the exact-occupancy invariant, mark malformed evidence available, violate the positive persistent-roster invariant, and alter later aggregation. Events and hashes faithfully commit to the malformed transition; hashing does not make it valid.

**Preconditions and severity basis:** The hook must be instantiated with a noncanonical or defective scoring module. No curator or external-caller exploit against the reviewed canonical `EnsembleScoring` code was found, and the module cannot be replaced after construction. The issue is nevertheless IMPORTANT because the constructor exposes this deployment-time trust boundary, the hook performs no return-postcondition validation, and the resulting corruption is silent and persistent rather than a fail-closed revert.

**Required change:**

1. In `EnsembleHook._scoreFinalizedEpoch`, before any record, event, policy, weight, or roster mutation, validate at least:
   - the five returned `yWad` entries sum exactly to WAD using overflow-safe checked addition;
   - both returned weights are positive and sum exactly to WAD without overflow, for example by requiring `newWeights[0] > 0`, `newWeights[0] < WAD`, and `newWeights[1] == WAD - newWeights[0]`;
   - for a one-valid epoch, `newWeights` exactly equals `oldWeights`;
   - for a missing curator, the returned score placeholder is zero if that placeholder is to remain part of the canonical score-set hash.
2. Add real-hook regressions proving malformed occupancy, zero/missummed weights, and one-valid weight changes revert the entire finalization and leave the CLOSING state, roster, forecasts, policy, and score availability unchanged.
3. Treat the module as a explicitly trusted deployment artifact and verify the canonical `EnsembleScoring` runtime code/address in the deployment process. Structural checks limit malformed state but cannot make a malicious module's valid-looking scores truthful; a nonzero address or `code.length` check alone is not canonical-module verification.
4. Re-run the full suite and forced size build. The current hook has only **599 runtime bytes** of EIP-170 margin, so the added checks must be measured rather than assumed to fit.

### MINOR

None beyond the IMPORTANT trust-boundary finding.

## Controls reviewed with no additional finding

- **Arithmetic domains:** Five `uint64` elapsed inputs are summed in `uint256`; their products with WAD remain bounded. Enabled forecasts are validated before `q * 5`, and signed score products and sums remain far inside `int256`. Prior-weight validation avoids subtraction overflow.
- **Logarithm:** Power-of-two reduction needs at most 18 upward and two downward steps inside the 20-iteration cap. The reduced atanh argument is at most `1/3`; the 48-term cap and term-zero exit are sufficient for WAD-scale convergence. Signed per-term division truncates toward zero as specified.
- **Exponential/update:** Loss clipping and exponent sign are correct. The signed Taylor recurrence is bounded to `[-0.4,0.4]` WAD and 32 iterations, checks positivity, and preserves the intended higher-score/greater-factor ordering. The normalizer is positive for valid canonical inputs.
- **Rounding:** Occupancy largest-remainder allocation has at most four residual units with five bins, uses strict remainder ordering and index tie-breaking, and telescopes to WAD. Two-valid weight normalization uses ordered cumulative boundaries and fails closed when either positive member rounds to zero.
- **Missingness:** Canonical zero-valid module calls return unchanged priors without availability flags; the hook's zero-valid and failed-allocation paths create no scored epoch. One-valid scoring preserves both weights and keeps the missing curator's score unavailable rather than exposing zero as evidence.
- **Finalization and replay:** The canonical module's rounding failure and a new reverting-module probe both rolled back the phase transition and every score/weight mutation. Repeated close/finalization remains blocked by phase guards. The external call occurs after the base transition, so reentry into finalization fails; no unauthorized reentry path was identified.
- **Records and hashes:** The score-set hash binds domain, chain, hook, pool, epoch, grid, prior roster, occupancy, availability, both score slots, and old/new weights. The current roster hash advances while the locked epoch state and policy retain the prior hash. Reset/reopen preserves historical forecasts, policies, states, and score records.
- **Pinned-v4 behavior:** Existing settlement, signed deltas, token limits, position ownership, occupancy flush boundaries, post-close no-op behavior, and live-position reset guard remained intact under all 113 tests.
- **Gas/size:** Canonical scoring loops are bounded. Local gas measurements are harness evidence only, not production gas ceilings or a guarantee against a malicious external module consuming gas.

## Independent probes and Decimal controls

Temporary file: `protocol/test/review/Hook4BQualityReviewProbe.t.sol`. It was removed after execution, and `protocol/test/review/` no longer exists.

1. **New adversarial near-equal score vector:** Public `EnsembleScoring.score` used nonuniform priors `[0.37,0.63]`, elapsed `[7,11,13,17,19]`, and two forecasts separated by only a few WAD units per lane. An independent precision-110 `Decimal`/`Fraction` oracle computed exact largest-remainder occupancy, natural logs with per-term truncation toward zero, clipped exponentials, floored unnormalized weights, and cumulative-boundary normalization.
   - Expected occupancy: `[104477611940298507,164179104477611940,194029850746268657,253731343283582090,283582089552238806]`; actual matched exactly.
   - Expected scores: `-134491243989243118` and `-134491243989243121`; actual errors were **-8/-10 WAD units**, within the existing 256-unit tolerance.
   - Expected weights: `[370000000000000000,630000000000000000]`; actual matched exactly and summed to WAD. The actual score ordering difference was +5 units, with no spurious weight flip.
2. **New benign missingness/extreme-time control:** One valid forecast, a disabled vector containing five `uint256.max` values, priors `[1,WAD-1]`, and elapsed `[type(uint64).max,0,0,0,0]` produced exact one-hot occupancy, score `-693147180559945309`, zero placeholder for the missing member, and unchanged one-unit/WAD-minus-one stored weights.
3. **New external-failure rollback control:** A reverting ABI-compatible module caused real-hook finalization to revert with `ScoreRejected()`. The CLOSING state hash, roster weights/hash, policy score hash, forecast scored flags, and unavailable score reads were all unchanged.
4. **Adversarial malformed-return probe:** Reproduced Q-01 as detailed above.

Probe log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-probe.log`.

## Full verification evidence

Commands ran from `protocol/` unless noted, using Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, and via-IR.

- `forge clean && forge test -vvv`: **113 passed, 0 failed, 0 skipped** across eight suites.
- Final `forge test -vvv` after probe removal: again **113/113**, with **113 unique PASS identities**, no duplicates, no missing or unexpected declarations, and no fail/skip markers.
- Programmatic source/log comparison verified **all 93 baseline identities** plus all **20 scoring identities**.
- `python3 -m unittest tools.tests.test_math_fixture -v` from the workspace root: **18 passed**.
- `forge fmt --check src test`: exit 0.
- `forge build --sizes --force`: exit 0; **86 files** compiled.
- Runtime sizes: `EnsembleHook` **23,977 B** with **599 B margin**; `EnsembleScoring` **3,348 B**; `EnsembleRouter` **6,893 B**; `EnsembleEpochController` **11,274 B**.
- Canonical differential results remained score errors **+1/-3**, exact canonical weights, and extreme absolute errors at most **13 score units / 1 weight unit**.

Logs:

- `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-forge-pre.log`
- `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-forge-final.log`
- `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-python.log`
- `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-build.log`

## Final hash binding

All **23/23** manifest SHA-256 values matched before review execution, immediately after temporary-probe removal, and after the final test/build gates. No production, frozen test, configuration, remapping, dependency, fixture, or manifest file was modified. The only retained file created by this review is this report.
