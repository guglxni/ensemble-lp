# HOOK-4B Independent Quality/Security Re-review 02

## Verdict: APPROVED

No CRITICAL or IMPORTANT quality/security defect remains in the repaired, hash-bound local HOOK-4B implementation. Q-01 is closed: malformed external scoring results are checked before any score-related mutation or event, and every rejected result rolls back the complete finalization transaction to its exact prior CLOSING state and evidence.

Two MINOR residual constraints remain documented below: canonical scoring-module runtime/address verification is still a deployment requirement, and the hook has only 165 bytes of EIP-170 headroom. Neither is a current exploitable defect in the reviewed local artifact, and neither justifies demanding a HOOK-4C refactor as a HOOK-4B repair.

This approval is limited to local quality/security review of the exact files in `verification/HOOK-4B-REVIEW-MANIFEST.json` (manifest SHA-256 `a735075505559c15f631d32ceebe73be7b97b02c3b149dda5898d88bbe3ede69`). It is not production, deployment, economic, external-admission, publication, or Hookathon submission approval. Scores remain calibration nats relative to uniform, not LP return or economic evidence.

No Git, network, RPC, deployment, credential, publication, or submission operation was performed.

## Scope and integrity binding

Read and traced:

- `FixedPointScoring`, `EnsembleScoring`, repaired `EnsembleHook`, `EnsembleTypes`, `EnsembleEpochController`, `EnsembleRouter`, `CommitReveal`, `ForecastValidation`, `OccupancyMath`, and `DirectPositionRegistry`;
- every production caller of scoring, roster, finalization, close/reset, callback, and direct-position paths;
- all eight Solidity suites and the shared real-v4 harness;
- `MATH.md` §3–4.6, `docs/CONTRACTS.md` §5, `SECURITY.md`, `TESTING.md`, `foundry.toml`, remappings, dependency locks, the Decimal fixture, and the direct-core integration reference;
- exact pinned `Hooks.afterSwap` and `PoolManager.swap` source, plus the repair and specification re-review receipts.

The installed `v4-security-foundations` checklist was applied to caller verification, permission/delta flags, external calls and reentrancy, settlement, token limits, authorization, gas bounds, and deployment trust. Exact project sources and binding documents controlled over generic guidance.

Programmatic SHA-256 recomputation found:

- **23/23 manifest entries matched before execution**;
- **23/23 matched immediately after temporary-probe removal**;
- **23/23 matched after final test/format/forced-build gates**.

`protocol/test/review/` was removed. No production, frozen test, configuration, dependency, fixture, or manifest file changed. The only retained file created by this review is this report.

Key reviewed hashes:

```text
a5ba8fd2bce551185b715d8e7dca6dbcccdda7bbc123abbb482fb2885979eafd  protocol/src/EnsembleHook.sol
805d230393858e0dc2311e6f595ee7bed493d432da67908e879fbcd181fc492c  protocol/src/EnsembleScoring.sol
f15b9e9cf63a218d5fef12e9086f04501017b6e75a3de40061b79b39d85d911f  protocol/src/libraries/FixedPointScoring.sol
efd3864b3ccd0adb53b270bb72c97a10ae79ac1cf47381353efd229709ec08e8  protocol/test/integration/ScoringLifecycle.t.sol
```

## Findings

### CRITICAL

None.

### IMPORTANT

None.

### MINOR-01 — Canonical scoring-module trust remains a deployment gate

**Concrete reproduction:** the new real-hook probe installed an ABI-compatible module returning structurally valid but noncanonical results: center occupancy `WAD`, scores `[2e18,-2e18]`, and weights `[0.9e18,0.1e18]` from equal priors. `finalizeManual()` succeeded, and the stored score records, persistent weights, policy hash, and domain-bound score-set hash consistently represented those module values even though they differed from the canonical module's results.

**Impact:** if a deployment configures a malicious or incorrect module, structural postconditions alone cannot establish truthful occupancy, canonical scores, or canonical weight updates. A valid-looking module can therefore produce internally consistent but noncanonical evidence.

**Current disposition:** this is the explicitly retained trust boundary, not a hidden elimination of that boundary and not a defect in the reviewed canonical local path. Before any deployment, verify the exact canonical `EnsembleScoring` runtime code and deployed address. Nonzero address, ABI compatibility, and `code.length` are insufficient. This review does not approve an arbitrary scoring module or any deployment.

### MINOR-02 — EIP-170 leaves only 165 bytes of hook headroom

The forced build measured `EnsembleHook` runtime at **24,411 bytes**, leaving **165 bytes** below the 24,576-byte limit. The current artifact fits and deployed-runtime correctness is not affected. Later allocation or other hook additions can exceed the limit; HOOK-4C must use external execution or an explicit size refactor rather than assuming headroom. No current HOOK-4B size refactor is required.

## Q-01 closure assessment

`EnsembleHook._scoreFinalizedEpoch` now performs all external-result checks immediately after `scoring.score(...)` and before forecast flags, curator/epoch score records, policy hashes, persistent weights, roster hashes, or scoring events are changed:

1. **Occupancy:** each of five `yWad` lanes is checked with `yWad[i] > WAD - ySum` before addition. By induction `ySum <= WAD`, so the subtraction and addition cannot overflow. This rejects an oversized lane and every prefix above WAD; final sum must be exactly WAD.
2. **Weights:** `newWeights[0] > 0`, `newWeights[0] < WAD`, and `newWeights[1] == WAD - newWeights[0]` prove both weights positive and exact-WAD without an overflowing sum. Zero, WAD, oversized, and missummed weights fail closed.
3. **One valid:** when validity differs, both returned weights must exactly equal both old weights.
4. **Missingness:** every invalid/missing curator must have a zero returned score placeholder, while availability remains separate in the score-set hash.

The base CLOSING-to-FINALIZED transition occurs before the module call, but it is in the same transaction. Any module call, decoding, arithmetic, or postcondition failure reverts that transition together with all score evidence and events. The five repaired real-hook regressions passed, and the new oversized-weight probe independently confirmed byte-identical CLOSING state, complete policy and digest, both complete forecasts, ordered roster/weights/hash, and score unavailability after revert.

The canonical benign event order, score-set hash, scoring math, and persistent-weight transition are unchanged.

## Quality and security review details

### Arithmetic, bounds, and rounding

- Five `uint64` elapsed lanes sum in `uint256`; their maximum total and WAD products are within checked arithmetic/`FullMath` bounds. Zero total reverts before division.
- Largest-remainder apportionment uses exact floor and `mulmod` remainder. With five lanes, residual units are at most four, so the bounded selection loop cannot exhaust the selected array. Strict remainder comparison and ascending index implement deterministic ties; output mass is exactly WAD.
- Enabled forecasts require five lanes, each at least `Q_MIN_WAD`, with exact sum WAD. Disabled/missing forecasts are not validated or substituted.
- `qWad[i] * 5` stays inside the declared log domain. Power-of-two reduction needs at most 18 upward and two downward steps within the 20-iteration cap; the reduced atanh argument is at most `1/3`, with a 48-term cap and zero-term exit.
- Signed score products and sums are far inside `int256` for the validated domain. Signed division truncates toward zero independently per bin as specified. Negating the resulting score cannot reach `int256` minimum.
- Loss is clipped to `[-2,2]` before the exponent is formed, so exponent inputs remain within `[-0.4,0.4]`. The 32-term signed exponential recurrence cannot overflow in that domain and rejects a nonpositive result.
- Unnormalized weights use `FullMath.mulDiv`; the two-member normalizer is positive on every successful path. A zero normalizer or division failure reverts rather than producing weights. Ordered cumulative-boundary normalization telescopes to exact WAD, and either positive member rounding to zero reverts. A one-unit prior survives an equal-score update exactly.
- Constructor and scoring-module roster checks avoid overflow by bounding the first weight before subtraction and requiring the exact positive complement.

### Zero/one/two-valid semantics and missingness

- **Zero valid:** cohort lock finalizes `NO_APPLIED_FORECAST` without observation, score record/hash, scored flags, scoring events, or weight changes. Failed/expired allocation likewise creates no scored epoch.
- **One valid:** aggregation uses exactly the valid forecast; only that curator receives an available score. Both persistent weights and current roster hash remain exact. The missing curator remains unscored and `ScoreUnavailable` rather than becoming a numeric zero score.
- **Two valid:** aggregation uses current stored weights, and finalization applies the bounded update to both. Positive exact-WAD weights are recomputed into the current roster hash.
- Consecutive missing rounds preserve weights; re-entry uses the unchanged stored weight. The next two-valid epoch uses updated persistent weights rather than resetting to equal priors.

### Finalization, replay, events, and historical state

- Close flushes to the exclusive observation end; finalization rejects an initialized CLOSING observation whose cursor is short. Grace and phase guards remain intact.
- A second finalization rejects on phase without changing state. Any scoring or postcondition failure restores CLOSING atomically.
- `CuratorScored` is emitted only for valid curators. `EpochScored` and the stored score-set hash bind chain, hook, pool, epoch, grid, prior roster, occupancy, availability, both score slots, and old/new weights. The locked policy digest and historical roster remain unchanged; only `predictorScoreSetHash` is added.
- Persistent current weights/hash advance together, while finalized state and policy retain the prior roster. Reset requires owner, FINALIZED phase, and full center-position removal; it snapshots finalized state before clearing current observation fields. Reopen snapshots the updated current roster and preserves historical forecasts, policies, scores, and states.

### Pinned-v4 callbacks, settlement, and authorization

- The hook enables only `afterSwap`; every return-delta permission is disabled. The callback verifies the immutable PoolManager and fixed PoolId, returns the correct selector and zero delta, and ignores caller-supplied occupancy/weight data. Unused hook entrypoints revert with a typed error.
- CREATE2 permission validation, fixed PoolKey/PoolId, actual slot0 opening tick, owner-only initialization/open/application/inventory/reset, curator-only commit/reveal, router-only allocation callbacks, and manager-only unlock callback remain enforced.
- The router binds a pending digest over chain, router, hook, manager, and the complete typed operation; callback recomputation and hook revalidation reject stale, missing, mutated, nested, or arbitrary operations.
- Exact router-owned position identity and before/after liquidity are checked for apply/increase/reduce/remove. Signed deltas use `sync -> transfer -> settle` for inputs and `take` for outputs, with token limits and exact manager/router/recipient balance reconciliation. Underpaying-token and nested-unlock tests revert atomically.
- Real opposite-direction swaps, zero hook delta, pre-swap interval attribution, same-timestamp behavior, far tails, late/post-close no-ops, live-position reset rejection, and historical reopen all remain green.

### Gas and DoS

All scoring, apportionment, validation, and roster loops have fixed bounds (`5`, `20`, `48`, or `32`). There is no curator-controlled unbounded loop or generic dispatch. Finalization can revert on malformed results or rounding-vanish as required; it cannot partially commit evidence. The current runtime fits EIP-170, subject to MINOR-02.

## New independent adversarial probes and benign control

Temporary file: `protocol/test/review/Hook4BQualityReview02Probe.t.sol`. All three tests used actual public entrypoints, the real pinned local PoolManager, router, ERC20 settlement, commit/reveal lifecycle, and CREATE2-mined hook.

1. **Adversarial oversized weight:** an ABI-compatible module returned `newWeights=[WAD+1,0]` with otherwise valid occupancy and scores. Real two-valid finalization reverted with `InvalidScoreResult()`. Complete CLOSING state, full policy and digest, both full forecasts, ordered roster/weights/hash, epoch score availability, and both curator score availabilities were unchanged.
2. **Valid-looking malicious-module limitation:** the structurally valid noncanonical module described in MINOR-01 finalized successfully and produced internally consistent records/hashes. This probe proves the remaining deployment trust boundary; it is not treated as a canonical-module correctness failure.
3. **Benign tiny-prior and replay control:** the canonical module and real hook used priors `[1,WAD-1]`, two valid uniform forecasts, and a no-swap center observation. Finalization succeeded with exact zero scores, exact unchanged weights and roster hash, center occupancy WAD, and both scores available. Repeated finalization reverted with `WrongPhase(CLOSING,FINALIZED)` and left finalized state, roster, and score-set hash unchanged.

Focused result: **3 passed, 0 failed, 0 skipped**. The probe file and review directory were removed before final verification.

## Full verification evidence

Commands ran from `protocol/` with Foundry `1.5.0-stable`, Solc `0.8.26`, Cancun, and via-IR. Python ran from the workspace root.

- Initial `forge test -vvv`: **118 passed, 0 failed, 0 skipped** across eight suites.
- Final `forge test -vvv` after probe removal: **118 passed, 0 failed, 0 skipped**, with **118 unique PASS identities** and no duplicates.
- Programmatic comparison against the preserved 113-test pre-repair log proved **all 113 prior identities preserved**, none removed, and exactly these five additions:
  - `test_invalidScoreResultRejectsMalformedOccupancy`
  - `test_invalidScoreResultRejectsZeroWeight`
  - `test_invalidScoreResultRejectsMissummedWeights`
  - `test_invalidScoreResultRejectsOneValidWeightMutation`
  - `test_invalidScoreResultRejectsNonzeroMissingScorePlaceholder`
- Suite counts: 26 direct-position, 10 occupancy integration, 4 occupancy math, 32 lifecycle, 19 forecast, 2 toolchain, 11 scoring unit, and 14 scoring lifecycle.
- `python3 -m unittest tools.tests.test_math_fixture -v`: **18 passed**.
- `forge fmt --check src test`: exit 0.
- `forge build --sizes --force`: exit 0; **86 files** compiled. Pre-existing lint warnings/notes remain; this is not a warning-clean claim.

Runtime sizes:

| Contract | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| `EnsembleHook` | **24,411** | **165** |
| `EnsembleScoring` | 3,348 | 21,228 |
| `EnsembleRouter` | 6,893 | 17,683 |
| `EnsembleEpochController` | 11,274 | 13,302 |

Logs under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4b-quality-review-02/`:

```text
85f379f1043299407188a6f2288f9adf59568dd5ee148d052cefafc2d43eb672  forge-full.log
286529367deeb36c686dda8bcb54c2eab6ab28f1038794da3440a39c09e4aa49  forge-final.log
edef01cb12be20373339f4ab02b169b4de1dbf982bca08be4673174b73f0c62d  python-fixture.log
ca50bfcea5971ec6cbac4e41f9014b35731c86baa0550a224532134b2197ea92  probe.log
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  fmt.log
8036212c2aa5436991d0a8d7a660e96b0857bc1da1a62aae93ae5a17392766e3  build.log
```

The identity-comparison receipt names the preserved prior log and its SHA-256 (`396c741ce005e4957ac1bb9eccbac270504fd9425a81510a52836afd9a8e70db`). Hash receipts record the 23/23 before, post-probe, and final comparisons.
