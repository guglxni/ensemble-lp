# HOOK-4B Q-01 Repair 01

## Result

Repaired the scoring-result trust boundary in `EnsembleHook._scoreFinalizedEpoch`. Malformed ABI-compatible module results now revert with `InvalidScoreResult()` before availability flags, score records, events, policy hashes, persistent weights, or roster hashes are mutated. The canonical scoring module and scoring math were not changed.

This is a local code and test repair, not deployment, production, economic, publication, or Hookathon submission approval. No Git, network, RPC, deployment, credential, publication, or submission operation was performed. Files remain uncommitted.

## Exact changes

### `protocol/src/EnsembleHook.sol`

Immediately after the external `scoring.score(...)` call and before every score-related mutation or event, added checks that:

1. Sum all five `yWad` entries with a WAD-bounded checked accumulator and require an exact sum of WAD. The `yWad[i] > WAD - ySum` guard rejects overflow or any prefix above WAD without overflowing.
2. Require `newWeights[0] > 0`, `newWeights[0] < WAD`, and `newWeights[1] == WAD - newWeights[0]`, which proves both weights are positive and sum exactly to WAD without addition overflow.
3. Require exact preservation of both old weights when `forecastA.valid != forecastB.valid`.
4. Require a zero returned score placeholder for each invalid or missing curator because both placeholders remain in the canonical score-set hash.

All failures use the single typed `InvalidScoreResult()` error. No canonical event, hash input, score record, weight update, or roster transition was reordered or changed.

### `protocol/test/integration/ScoringLifecycle.t.sol`

Added an ABI-compatible `MalformedScoringModule` and five real-hook regressions:

- `test_invalidScoreResultRejectsMalformedOccupancy`
- `test_invalidScoreResultRejectsZeroWeight`
- `test_invalidScoreResultRejectsMissummedWeights`
- `test_invalidScoreResultRejectsOneValidWeightMutation`
- `test_invalidScoreResultRejectsNonzeroMissingScorePlaceholder`

Each case deploys the actual hook with CREATE2, uses the real pinned `PoolManager` and router lifecycle, reaches CLOSING, and expects `InvalidScoreResult()`. Each asserts complete rollback of the CLOSING state hash, current roster weights and hash, policy score hash, both forecast scored flags, epoch score availability, and both curator score availability.

Benign canonical controls remained green, including `test_finalizationStoresAvailableRecordsAndDomainBoundScoreSetHash` for exact events and hashes, `test_finalizationUpdatesPersistentWeightsAndMarksValidForecasts`, and `test_singleValidPreservesMissingWeightAndScoreUnavailable`.

## TDD evidence

Before the production fix, the five new regressions compiled and ran against the real hook. All five failed specifically with `next call did not revert as expected`; finalization returned successfully and emitted the malformed transition, reproducing Q-01 for every required malformed-result class.

- RED command from `protocol/`: `forge test --match-path test/integration/ScoringLifecycle.t.sol --match-test test_invalidScoreResult -vvv`
- RED result: **0 passed, 5 failed, 0 skipped**. The five failures are the defective-success proof, not fixture or compilation errors.
- RED log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/red.log`
- RED log SHA-256: `38aeb3f4089e020f0cb11230c93233c213dfe5963538246415b0078d46dbb88e`

After the minimal production checks, the same focused command passed **5/5**. The complete scoring lifecycle suite passed **14/14**.

- GREEN log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/green-focused.log`
- GREEN log SHA-256: `25051ad1763423da68164d80fefd16b29390caa51ed5c1ed171a2c89064b55c8`
- Scoring lifecycle log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/scoring-lifecycle-final.log`
- Scoring lifecycle log SHA-256: `e292e51f7554dc2c103e2de8af4ee16321760f6e0b7000c966d39cb1b37b1242`

## Final verification

Toolchain: Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, via-IR.

| Gate | Working directory | Command | Actual result |
|---|---|---|---|
| Full Solidity suite | `protocol/` | `forge test -vvv` | **118 passed, 0 failed, 0 skipped** across eight suites; 118 unique PASS identities |
| Python fixture | workspace root | `python3 -m unittest tools.tests.test_math_fixture -v` | **18 passed** |
| Formatting | `protocol/` | `forge fmt src/EnsembleHook.sol test/integration/ScoringLifecycle.t.sol && forge fmt --check src test` | Exit 0 |
| Forced build and sizes | `protocol/` | `forge build --sizes --force` | Exit 0; **86 files** compiled |

Final logs and SHA-256:

- Full Forge: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/forge-full.log`
  - `c4eb95cffa6636b17afd8470679eb8075bdaa0f676580cb1ee9075cd4b87d049`
- Python fixture: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/python-fixture.log`
  - `87d91c6eb5b15292ed33e38d07cca7764760911976db3505174df7eb1672d249`
- Forced build: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/build-final.log`
  - `5265572dbe3de2311a8725f7cc9b2d35d623a58635fae6a33944ca85d6f83cc4`

The forced build retains pre-existing lint warnings and notes in unrelated files; it completed successfully. No new production lint suppression or unrelated source edit was introduced.

## EIP-170 size evidence

| Contract | Before runtime | After runtime | Delta | After EIP-170 margin |
|---|---:|---:|---:|---:|
| `EnsembleHook` | 23,977 B | **24,411 B** | **+434 B** | **165 B** |
| `EnsembleScoring` | 3,348 B | 3,348 B | 0 B | 21,228 B |
| `EnsembleRouter` | 6,893 B | 6,893 B | 0 B | 17,683 B |
| `EnsembleEpochController` | 11,274 B | 11,274 B | 0 B | 13,302 B |

The hook fits EIP-170 without any size optimization, so no semantics-preserving size refactor was needed. The largest derived test runtime, `IncompleteObservationHook`, is 24,458 B with 118 B margin and also fits.

## File hashes and scope binding

| File | Before SHA-256 | After SHA-256 |
|---|---|---|
| `protocol/src/EnsembleHook.sol` | `9214742b85323fc1fc31eadfd532d5b4feb441c400be2b6cbde20088398c3ae9` | `a5ba8fd2bce551185b715d8e7dca6dbcccdda7bbc123abbb482fb2885979eafd` |
| `protocol/test/integration/ScoringLifecycle.t.sol` | `94b1eb59f0560535a8260fe56b619c67c58f34c9f5b0c32f76e571ba4174a16f` | `efd3864b3ccd0adb53b270bb72c97a10ae79ac1cf47381353efd229709ec08e8` |

Programmatic comparison against all 23 entries in `verification/HOOK-4B-REVIEW-MANIFEST.json` found changes only in the two authorized files above. The retained repair receipt is `verification/HOOK-4B-REPAIR-01.md`. Pre-repair snapshots remain under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-repair-01/`.

## Remaining trust boundary

These structural postconditions do **not** prove that a malicious module's valid-looking occupancy, scores, or weights are truthful. The canonical `EnsembleScoring` module remains a trusted deployment artifact. A later deployment process must verify its canonical runtime code and deployed address; a nonzero address, ABI compatibility, or `code.length` alone is not canonical-module verification.
