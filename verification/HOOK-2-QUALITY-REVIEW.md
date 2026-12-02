# HOOK-2 Independent Quality and Security Review

## Verdict: APPROVED

**Scope:** hash-bound local quality/security review of the repaired HOOK-2 two-curator lifecycle, commit/reveal, cohort/policy, observation-origin, and finalized-history slice.

**Findings:** 0 CRITICAL, 0 IMPORTANT, 1 MINOR. The minor finding is fail-closed error diagnostics and missing extreme-input negative controls; it does not permit invalid state, replay, fabricated forecasts, or observation corruption.

This approval is limited to the ten manifest hashes below. It is **not** actual Uniswap v4/router integration approval, production or economic approval, deployment approval, publication approval, or submission approval.

## Authoritative surface and integrity

Reviewed workspace: `/Users/aaryanguglani/Projects/ensemble-lp`, with no root Git operations. The specification re-review `verification/HOOK-2-SPEC-REVIEW-02.md` is PASS. I independently read the actual controller, shared types, CommitReveal and ForecastValidation libraries, all lifecycle/forecast/toolchain tests, and preserved Foundry/remapping/dependency-lock configuration.

SHA-256 was recomputed before execution and again after deleting the temporary probe. **10/10 matched both times.**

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

No production source, frozen test, configuration, remapping, dependency, or manifest file was modified. The temporary `protocol/test/review/` probe and directory were removed; only the original three Solidity test files remain.

## Findings

### CRITICAL

None.

### IMPORTANT

None.

### MINOR — HOOK2-Q-01: extreme additions revert with generic `Panic(0x11)` instead of typed validation errors

**Status:** reproduced through both the public controller reveal path and the public aggregation library entrypoint.

**Locations:**

- `protocol/src/libraries/ForecastValidation.sol:18`: `sum += qWad[i]` can overflow before the exact-sum check at lines 20-22.
- `protocol/src/libraries/ForecastValidation.sol:63`: `weightA + weightB` can overflow before the weight-sum check at lines 64-66.
- Missing negative controls: `protocol/test/unit/ForecastValidation.t.sol:61-70,176-185` covers WAD-plus/minus-one but not `uint256` addition overflow; `protocol/test/unit/EpochLifecycle.t.sol:588-619` covers an invalid committed vector below `Q_MIN_WAD`, not an overflowing committed vector. `TESTING.md:100-105` explicitly lists huge-integer/`uint256` overflow boundary cases.

**Exact controller repro:**

1. Deploy the valid two-curator controller and open the canonical epoch.
2. Alice commits to the exact commitment for `q = [type(uint256).max, type(uint256).max, type(uint256).max, type(uint256).max, type(uint256).max]` and her salt.
3. At `commitDeadline`, call `beginReveal()`.
4. Alice calls `reveal(q, salt)`.
5. The call reverts with `Panic(0x11)`, not `InvalidProbabilitySum` or another domain error.

Equivalent direct-library repro:

```solidity
vm.expectRevert(abi.encodeWithSignature("Panic(uint256)", uint256(0x11)));
ForecastValidation.aggregate(validA, validB, type(uint256).max, 1);
```

**Observed safety behavior:** the controller probe confirmed Alice's commitment remained immutable, `revealed=false`, `valid=false`, `scored=false`, every stored `qWad` lane remained zero, the phase remained REVEAL, the cohort remained unlocked, and no observation was initialized. Bob then revealed a valid forecast and locked a benign one-valid cohort with exact q and unchanged 50/50 roster weights. Thus the defect is diagnostic/API quality and missing mandatory boundary coverage, not an invalid-state or funds-integrity vulnerability. The controller's constructor also prevents overflowing roster weights from reaching aggregation.

**Minimal remediation:** use explicitly checked additions with dedicated typed overflow errors (or an equivalent fail-closed bounds check that does not invent an unrepresentable `actualSum`), and add permanent controller-level and direct-library regression tests for the vectors above. Preserve the current validation-before-mutation ordering.

## Independent adversarial probes and benign controls

A new temporary `protocol/test/review/HOOK2QualityAdversarial.t.sol` exercised actual public entrypoints. Final result: **3 passed, 0 failed, 0 skipped**. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-quality-adversarial.log`.

1. **Stale router policy, exact deadline, and multi-epoch history:**
   - Completed and reset epoch 1, reopened with a new epoch/grid/reference tick, and locked a valid epoch-2 cohort.
   - At exact `activationDeadline`, a correctly bound application reverted `ApplicationWindowClosed` and created no observation.
   - Before the deadline, an old epoch argument reverted `EpochMismatch`; the epoch-1 policy digest with current epoch/grid reverted `PolicyMismatch`; a non-router caller reverted `UnauthorizedRouter`.
   - The correctly bound current router callback then succeeded with origin `2040`, exclusive end `2140`, and the supplied current tick/position identity.
   - Epoch-1 and epoch-2 full `EpochState` snapshots remained byte-for-byte equal after subsequent reset and a third opening; current observation remained unavailable/fresh.
2. **Overflowing committed forecast plus benign cohort control:** reproduced HOOK2-Q-01 through `commit`/`beginReveal`/`reveal`, verified complete revert atomicity, then proved a valid Bob reveal and one-valid cohort retained exact q, missingness, weights, and unscored state.
3. **Aggregation weight overflow:** reproduced generic `Panic(0x11)` for `weightA=type(uint256).max`, `weightB=1` with otherwise valid forecasts.

The probe file was deleted before the final suite and final hash verification.

## Security and quality disposition

### Authorization, identity, and replay

- Constructor rejects zero owner/router/pool, wrong roster cardinality, zero/duplicate curators, zero weights, and non-WAD weight sums before immutable assignment (`EnsembleEpochController.sol:84-100`). Ordered roster hashing is canonical.
- Owner-only opening/reset and router-only application/failure callbacks are enforced before mutation. Roster-only commit/reveal and nonzero immutable commitments are enforced.
- Commitments bind domain, chain, controller, pool, epoch, opening reference tick, grid, roster, curator, q, and salt (`ForecastValidation.sol:27-53`). The controller derives curator from `msg.sender` and validates before writing reveal state (`EnsembleEpochController.sol:286-310`).
- Router application binds immutable router, current REVEAL phase, locked valid cohort, pool, epoch, grid, roster, current policy digest, and nonzero position hash (`EnsembleEpochController.sol:217-253`). The independent stale-epoch/stale-digest probe found no replay or stale-policy acceptance.

### Phase, time, duplicate calls, and atomicity

- IDLE → COMMIT computes checked timestamps/deadlines and requires positive durations/cap plus `commitDeadline < revealDeadline < activationDeadline <= fixedCloseCap`; the complete configuration is hashed before COMMIT (`EnsembleEpochController.sol:105-164`).
- COMMIT → REVEAL is allowed at exact `commitDeadline`; commit rejects equality. Reveal rejects exact `revealDeadline`; cohort lock accepts equality. Application requires strict `now < activationDeadline` and `now < fixedCloseCap`; expiry accepts the activation boundary. Close accepts exact exclusive `observationEndsAt`; manual finalization accepts exact end-plus-grace.
- Checked `uint64` timestamp conversion/addition protects opening, application end, and finalization grace. End capping and `endsAt > now` prevent zero/overflowing observation windows.
- Duplicate transitions/callbacks are rejected by phase or explicit commitment/reveal/cohort flags. Revert paths tested by the suite and new probes left no partial observation or reveal mutation.

### Cohort missingness and policy integrity

- Zero valid forecasts finalizes with `NO_APPLIED_FORECAST`, zero digest/aggregate, and no observation. One valid copies exact q. Two valid uses deterministic weighted largest-remainder aggregation over fixed `K=5` (`EnsembleEpochController.sol:260-284`; `ForecastValidation.sol:56-94`).
- Missing/invalid reveals remain invalid and unscored; no uniform q, y, score, or replacement forecast is fabricated. Persistent roster weights are immutable in this unit and remain sum WAD.
- Aggregation loops are bounded: five bins and at most four residual units. No unbounded curator-controlled loop exists in the fixed two-curator slice.

### Observation origin and finalized history

- No observation exists at opening, commit, reveal, cohort lock, failure, or expiry. Only the authorized application callback sets ACTIVE, origin/end, starting/last tick, last-observed time, and active position-set hash (`EnsembleEpochController.sol:237-253`). Pre-application time is not carried into observation.
- `getObservation()` reverts while uninitialized. Reset snapshots the complete finalized state before clearing current observation fields (`EnsembleEpochController.sol:167-182`); reopening constructs a fresh state and increments epoch/generation.
- Epoch-keyed forecasts, policies, digests, config hashes, and historical states persist. The independent two-finalized-epoch/third-open probe found no historical overwrite or current/historical storage-view divergence.

### Router trust boundary and deferred integration

`markAllocationApplied` is currently only an authorization/state callback. The router is trusted for `startingTick` and a merely nonzero `activePositionSetHash`; no PoolManager operation or actual position-set recomputation exists yet. `markAllocationFailed` intentionally gives that trusted router discretion to finalize no-applied. These are explicit HOOK-3 integration boundaries, **not current HOOK-2 vulnerabilities**. HOOK-3 must prove actual router/PoolManager success, exact position/tick provenance, and atomic callback behavior before any integration or production claim.

### Events, errors, views, gas, size, and storage

- `ALLOCATION_APPLIED` emits pool/epoch/grid/policy/position/tick/start/end consistently with stored origin. Current and historical views returned consistent state in probes. Uninitialized observation is explicit rather than encoded as a valid zero interval.
- Apart from HOOK2-Q-01, domain-specific errors provide precise rejection reasons. No unexpected externally reachable panic with state corruption or cross-epoch impact was found.
- No inheritance/upgrade storage layout or collision surface exists in this controller. No external arbitrary call/dispatch exists.
- `forge fmt --check` and lint on all four owned source files passed. `forge build --sizes --force` compiled **71 files** with Solc 0.8.26. `EnsembleEpochController` runtime size is **11,274 B** (13,302 B margin); `ForecastValidation` is **1,629 B**. No contract-size or material fixed-loop gas blocker was found for this local unit.

### Nonblocking HOOK-4 boundary

`finalizeManual` labels the lifecycle `OBSERVATION_COMPLETE` while occupancy flushing remains deferred (`EnsembleEpochController.sol:184-191`). In this hash-bound unit there is no public occupancy mutation, score, or y claim, so this does not create a current security issue. The label must not be presented as proof of a flushed histogram; HOOK-4 must connect every close path to the bounded flush and re-review this terminal reason.

## Full-suite and toolchain verification

Commands ran from `protocol/` using Foundry `1.5.0-stable` and the configured Cancun/via-IR profile.

- Baseline `forge test -vvv`: **3 suites, 53 passed, 0 failed, 0 skipped** — 32 lifecycle, 19 forecast validation, 2 toolchain.
- Final post-cleanup `forge test -vvv`: **3 suites, 53 passed, 0 failed, 0 skipped**, same split. Log: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook2-quality-final-suite.log`.
- Programmatic comparison found **53 unique declared test identities and 53 unique executed `[PASS]` identities**, with no missing, unexpected, duplicate, failed, or skipped test. Discovery was nonzero.
- The two toolchain tests executed against preserved pinned-v4 source, including actual local `PoolManager` deployment. This is toolchain evidence only, not EnsembleLP router/v4 integration.

Tooling note: a direct `solc --version` invoked the local solc-select wrapper's automatic latest-release lookup, which failed with an SSL certificate error before retrieving data. It was not used as evidence and changed no dependency. All reported compilation was performed locally by Forge, which explicitly reported Solc 0.8.26. No Git, RPC, deployment, credential, publication, or submission operation was performed.
