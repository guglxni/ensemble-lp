# HOOK-4C2 Independent Quality and Security Review

## Verdict: APPROVED

Zero **CRITICAL** and zero **IMPORTANT** findings. Five **MINOR** residual liveness, numeric-boundary, deployment, and trust constraints are recorded below. None is an authorization bypass, accepted arithmetic overflow, fund-theft path, or failure of atomic rollback in the reviewed local integration.

This approval follows the repaired specification **PASS** in `verification/HOOK-4C2-SPEC-REVIEW-02.md` and is bound to the exact revision-2 hashes below. It covers local correctness and security of the Router/Hook/Controller, allocation execution types and linked library, and relevant real-PoolManager harnesses. It is not deployment approval, production-security certification, an economic-return or oracle claim, worst-case-gas proof, vault approval, publication, submission, or submission-readiness approval.

## Frozen hash binding

Review surface: `verification/HOOK-4C2-REVIEW-MANIFEST.json`, revision 2.

```text
Manifest SHA-256: e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097
Specification PASS SHA-256: ad97ca74562919eb150499f36e0a1164d99da6d57c6f1aa1803bf3c0bd60e88b
```

All **26/26 manifest file hashes** matched before review and after probe removal/final verification. All **15/15 accepted HOOK-4C1 manifest files** remained byte-exact. The manifest hash itself did not change. No frozen production, existing test, configuration, dependency, documentation, accepted-review, implementation-receipt, repair-receipt, or manifest file was edited. This report is the only retained repository addition.

```text
709428c190fa156a21f16bc41f96730f2e0577e6140c667fbd204f2b965e4213  SECURITY.md
27e7815f1949083bd6c5c0774ee87fb19b1dd465fcfd27508842c0d1ba1f53a3  TESTING.md
c1d55ee1df5987eb0dd0111d7bbc5cb222c9d22e536aa7f5e96a0613942e756b  docs/ALLOCATION.md
002594b42a23dac6c6a7a3b724b90932024bb926d2a8d3c9069f63c1ccaea7ee  docs/CONTRACTS.md
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
3d81f57917af1584896152e5936adcbe264c4dd9c37995904dde3da559ba22de  protocol/src/EnsembleEpochController.sol
a80703c8e5f5c6bc0118c27f0d81cd69801127e4f63e3a1a1b92619abab32ef5  protocol/src/EnsembleHook.sol
194e46d06ed8fcf3339ff136cef7cae5370a18f45039828d17e155f5abed4754  protocol/src/EnsembleRouter.sol
2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7  protocol/src/libraries/AllocationMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
747dd87afb504826c630baa592581169d76e42f1d618d3c328df99b5b265a1b3  protocol/src/types/AllocationExecutionTypes.sol
f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2  protocol/src/types/EnsembleTypes.sol
7ce6ed1ff6561b2698bbef7aa8e7d1645ff0db780b1be01aa815f0b62039e16f  protocol/test/integration/DirectPositionLifecycle.t.sol
5dad1f4d26bbffc66ae22f0675901a1af29394496c4d5eb1f24709593e747b19  protocol/test/integration/FiveRangeAllocationLifecycle.t.sol
442154f7a7aecf6c79f81b8f621fbb576c71a4b9b7555a098d9e91aa7bd7f2b5  protocol/test/integration/OccupancyLifecycle.t.sol
f8a479334c2b7ad7514be8e8910dee47232243fb20522a448b8c0e7d8643e4de  protocol/test/integration/V4HarnessBase.t.sol
e603f85a887eb9d9166039b33cb5ceda55eec2e0e7fe00f6bb882f39674b28b7  protocol/test/unit/AllocationMath.t.sol
4e1f1b0a71a48253ae3b7b53ce1582425fe0f4e1a548ed1c6ae25b6ee4d935af  protocol/test/unit/EpochLifecycle.t.sol
061111d0d3e594080c629ea196f04082d39e106cc523e9c8cdf84060eb679d0f  verification/HOOK-4C1-QUALITY-REVIEW.md
5b966ba6cfe825fe00ee71e56bced5402cddc9969840cbd810818a44a1e1c221  verification/HOOK-4C1-REVIEW-MANIFEST.json
7e6f2b85dd60e48d682a9175c19bba96dcbe11246d91fef184c6a5b8ecfc6323  verification/HOOK-4C1-SPEC-REVIEW-02.md
2a0c5fe74c829c2d5dc82e315b794b478176f3431c31fc88781ffc7a5c2fcd3b  verification/HOOK-4C2-IMPLEMENTATION.md
0710bf815e3ab55a3c9bf8dcda3859ca49ea76c827935ca0028f98c992944ff8  verification/HOOK-4C2-REPAIR-01.md
479aeb37213c0e55b78b1fd0d1035726ec112ebb5c265fcf10cd1f92698c7622  verification/HOOK-4C2-SPEC-REVIEW.md
```

## Findings

### CRITICAL

None.

### IMPORTANT

None.

### MINOR

#### 4C2-Q01 — Reproduced: exact router-balance equality permits stale-preview donation griefing

**Status:** reproduced liveness constraint; no fund-loss or state-corruption path found.

**Locations:** `protocol/src/types/AllocationExecutionTypes.sol:164-182`, especially lines 177-180; external and callback revalidation at `protocol/src/EnsembleRouter.sol:133-162`.

`_authenticateRequest` requires `request.available0/1` to equal the router's current token balances exactly. Anyone who holds either pool token can transfer one atom to the router after the owner previews but before the owner applies. The unchanged request then reverts `AllocationBalanceMismatch` before `manager.unlock`.

The independent real-PoolManager probe transferred exactly **1 token0 atom** from an unrelated address. The stale values were:

```text
stale available0:       10000000000000000000000
post-donation balance:  10000000000000000000001
```

The stale apply reverted as expected. All five core positions remained zero, manager balances and hook state were unchanged, and no observation or active allocation was created. A no-donation control applied successfully. After refreshing the request and plan, the retry also succeeded:

```text
retry settled0: 10000000000000000000001
retry settled1: 9952117885695411983036
```

The donated atom remained in router inventory and was included in the new plan. Thus this is **not** a donation theft, balance inflation, or partial-mint exploit. A sustained attacker can nevertheless repeat the one-atom transfer to front-run public apply transactions, waste owner gas, and potentially delay the time-bounded five-range application until expiry. That sustained race is the reachable liveness precondition; a single stale attempt is recoverable by repreviewing, as the probe demonstrated.

**Severity rationale:** MINOR because funds and state remain atomic and a fresh request succeeds, but public-mempool liveness is not guaranteed. Before production use, either accept a documented fresh-preview/private-inclusion workflow or change the balance policy so a harmless balance increase does not invalidate an otherwise feasible plan. Any code change requires new specification and quality/security review.

#### 4C2-Q02 — Extreme aggregate and core liquidity limits remain fail-closed availability boundaries

**Status:** source-derived numeric constraint with an independent atomic core-limit probe; no accepted overflow and no reproduced removal fund lock.

**Locations:** `protocol/src/types/AllocationExecutionTypes.sol:184-194`; `protocol/src/EnsembleRouter.sol:164-195,238-243,314-359,480-511`; pinned `protocol/lib/v4-core/src/PoolManager.sol:145-183,291-295,349-365`; pinned `protocol/lib/v4-core/src/libraries/SafeCast.sol:37-58`; pinned `protocol/lib/v4-core/src/libraries/Pool.sol:164-172,565-580`.

The router checks each planned leg amount against `int128.max`, checks aggregate addition in `int256`, and permits planned totals up to `int256.max`. Pinned v4 ultimately casts each `settle` payment and `take` amount to `int128`; an aggregate at or above `2^127` therefore reverts rather than wrapping. The same fail-closed behavior applies to core liquidity and per-tick liquidity limits. A later five-range removal also aggregates all five positive legs and has no partial-removal alternative in this slice, so availability at such extreme aggregate values is not established.

The independent extreme-inventory probe used balances of `int128.max` per token. The planner returned:

```text
total0: 5101003638290963047432146842118699568
total1: 5076578954363286323379226018873566551
```

The real apply reverted `TickLiquidityOverflow(-887220)` on the first leg. All balances, hook state, and all five positions remained unchanged. Two additional exploratory constructions were not counted as successful evidence: one maximum-inventory control hit the same core ceiling, and a wide/high-tick construction reverted `TickLiquidityOverflow(622573)` during apply. They did not establish an aggregate-removal exploit and are not reported as one.

**Reachable preconditions:** extreme token supply/price/liquidity or aggregate principal-plus-fee values crossing the relevant pinned-core bounds. Ordinary reviewed fixtures are far below them. Deployment at such scales needs explicit aggregate `int128` and core-liquidity boundary tests, and a bounded partial/chunked withdrawal design if full aggregate removal must remain available. No arithmetic bypass was found.

#### 4C2-Q03 — Linked library address and runtime are a required deployment gate

**Status:** verified local design constraint, not a current delegatecall authorization defect.

**Locations:** `protocol/src/types/AllocationExecutionTypes.sol:86-220`; `protocol/src/EnsembleRouter.sol:125-162`.

`FiveRangeAllocationExecution.preview` and `proveApply` are public `view`; helpers are internal `view`/`pure`. There are no storage writes, upgrade hooks, or caller-selected library addresses. Delegatecall preserves the router as `address(this)` for balances, context, evidence, salts, and position identity; `msg.sender` is not used for library authorization.

The forced build artifact contains **three** `FiveRangeAllocationExecution` link references in Router runtime, at byte offsets **328, 1204, and 14502**. A locally linked test deployment is not proof that a future deployed Router is linked to the canonical library. Deployment must verify the exact library address and runtime bytecode and all three links. A wrong or malicious linked runtime would be a deployment trust-boundary failure, not something the current source-level view checks can detect.

The independent probe confirmed that direct library `preview` and `proveApply` calls with Router-balance evidence revert `AllocationBalanceMismatch`, while the benign Router path succeeds with `context.router == address(router)`.

#### 4C2-Q04 — Marks are owner-supplied valuation evidence; zero reserves is an explicit unsupported-ledger boundary

**Status:** declared trust boundary, not an authenticated oracle or hidden liability ledger.

**Locations:** `protocol/src/types/AllocationExecutionTypes.sol:164-182,196-220`; accepted `protocol/src/libraries/AllocationMath.sol:178-200`.

The Router authenticates exact policy, freshness, decimals, balances, source identity, and zero reserves, but it does not authenticate the truth of `mark0`, `mark1`, or `sourceIdentity` against an external oracle. The owner can supply a fresh but economically wrong mark and obtain a structurally valid plan. This review establishes deterministic execution of that evidence, not its market correctness.

`reserved0` and `reserved1` must both be zero. Consequently, accepted nonzero-reserve arithmetic is not represented as an onchain obligation ledger, and vault liabilities/reserved inventory remain unsupported. A vault or reserve-bearing deployment requires a separate reviewed ledger and must not reuse this zero-reserve approval as proof of solvency or exit availability.

#### 4C2-Q05 — K=5 runtime and gas margins are fixture evidence, not worst-case production guarantees

**Status:** accepted operational limit.

**Locations:** fixed loops at `protocol/src/EnsembleRouter.sol:166-192,199-202,255-258,291-294,316-357`; planner/proof separation at `protocol/src/types/AllocationExecutionTypes.sol:100-132`.

All allocation loops are fixed at five iterations, and transaction-time proof does not execute either planner binary search. The Hook retains only **596 runtime bytes** below EIP-170, so later inherited/controller changes can make it undeployable without another refactor. Apply/remove gas depends on token behavior, core tick crossings, fees, and fixture state; the measured values below are not worst-case bounds. Production deployment needs exact linked-runtime verification and adversarial gas/stack profiling at the intended token and pool configuration.

## Security and correctness analysis

### 1. Owner, Hook, Manager, pending digest, and domain dispatch — PASS

- Five-range apply/remove are owner-only (`EnsembleRouter.sol:133-138,246-254`); center entrypoints accept only the configured Hook (`365-389`), whose external inventory functions are owner-only (`EnsembleHook.sol:301-305,342-350,432-439`).
- `setHook` is owner-only, one-time, nonzero, and checks the Hook's immutable Manager and Router identities (`EnsembleRouter.sol:114-123`). Manager and owner are immutable and nonzero at construction (`98-112`).
- Pending digests bind chain, Router, Hook, Manager, and the complete typed operation (`145,153-155,272,306-309,387-402`). The callback accepts only the real Manager and a nonzero pending operation (`392-395`). Apply/remove domains dispatch explicitly before the legacy center decode (`396-403`).
- Callback proof recomputes current context and evidence before mutation (`157-162`). Removal revalidates FINALIZED/current epoch and exact Router/Hook/active-set commitments (`277-301,303-310`).
- Controller success is Router-only and checks current REVEAL/locked-cohort state, pool, epoch, grid, roster, policy, nonzero distinct hashes, deadlines, and observation window (`EnsembleEpochController.sol:230-270`). It runs only after position and token resolution; any late failure reverts the entire unlock.

The independent callback probe observed `UnauthorizedManager` for a non-Manager caller, `PendingOperationMismatch` for missing/stale pending state, and rejection of a mutated V2 domain. The valid operation remained live and unchanged afterward.

### 2. Nested unlock, token callbacks, rollback, and late success marking — PASS

Pinned `PoolManager.unlock` rejects nested unlock with `AlreadyUnlocked` and requires zero outstanding deltas before relocking (`PoolManager.sol:104-114`). Router token settlement uses exact `sync -> transfer -> settle` and balance checks (`EnsembleRouter.sol:488-501`); positive deltas use exact `take` and recipient/manager reconciliation (`502-510`). Token callbacks cannot impersonate the owner, Hook, or Manager, and nested `manager.unlock` is rejected by core.

The new adversarial token executed during **token1** settlement, after token0 settlement and all five mints. Its nested unlock was rejected by core, after which the token reverted `NestedSettlementRejected`. The complete outer apply rolled back: all five positions were zero, both token balances and Manager balances were restored, pending state did not block retry, and no observation/active flag survived. Disarming the token and retrying the identical valid request/plan succeeded:

```text
nested token leg: 1
benign retry settled0: 10000000000000000000000
benign retry settled1: 9952117885695411983034
```

`markAllocationApplied` and Router evidence writes occur only after all five mints and both settlements (`EnsembleRouter.sol:194-224`). Removal clears the active flag only after all removals and both takes (`316-362`). Reverted late checks therefore cannot leave apparent partial success.

### 3. Real position identity, signed deltas, fees, minimums, and token behavior — PASS WITH Q02 BOUNDARY

- Position reads and mutations use `(PoolId, address(router), lower, upper, salt)` through pinned `StateLibrary`/`modifyLiquidity` (`EnsembleRouter.sol:167-189,317-344,405-439`). Apply requires zero before/exact after; increase, reduce, and full removal enforce their distinct exact transitions.
- Per-leg apply deltas must exactly equal the negative planned amounts, mint fees must be zero, and signed aggregates use checked addition (`164-195,238-243`). Removal rejects negative caller deltas and records principal-inclusive caller delta separately from `feesAccrued` (`326-356`), matching pinned core's `callerDelta = principalDelta + feesAccrued` (`PoolManager.sol:158-183`).
- `_resolveDelta` enforces input maxima and output minima, including a positive minimum on a zero-output leg before its early return (`EnsembleRouter.sol:480-511`). Exact Manager/Router/recipient balance checks reject underpaying or fee-on-transfer behavior rather than silently accepting it.
- Native currency is excluded by Hook construction (`EnsembleHook.sol:128-131`). ERC6909 claims, rebasing tokens, fee-on-transfer tokens, and arbitrary nonstandard token semantics are not claimed as supported. The reviewed ordinary and adversarial token paths fail closed.

No signed-wrap, wrong-owner, fee/principal double-count, zero-minimum bypass, or aggregate settlement acceptance bug was found. Q02 records the separate extreme core-cast/liquidity availability boundary.

### 4. Allocation evidence, active-set separation, tampering, and reset safety — PASS

`DirectPositionRegistry.positionSetHash` binds chain, PoolId, Router, and ordered position rows (`DirectPositionRegistry.sol:108-114`). Five-range allocation evidence separately binds its domain, chain, Router, Hook, Manager, complete PoolKey, state, config, request, context, and plan (`AllocationExecutionTypes.sol:196-220`). Center evidence hashes the complete typed operation under a distinct domain (`EnsembleRouter.sol:452-474`). Controller stores the broad allocation hash in state and policy, separately from the active-set hash (`EnsembleEpochController.sol:250-266`).

Plan verification recomputes the exact maximal plan before any mint. Request policy/source/balance/reserve changes, plan/range/salt/lambda/amount changes, wrong removal rows, and stale callback data cannot reuse the pending digest or evidence. Router set/evidence mappings survive full removal; finalized Controller state is snapshotted on reset.

The independent removal/reset probe changed one leg's liquidity and observed `AllocationSetMismatch` with all five positions and balances unchanged. Live reset reverted `FiveRangePositionStillActive`. Exact full removal then zeroed every leg, allowed reset, and preserved finalized state, active-set hash, allocation evidence, and policy allocation hash. `EnsembleHook.resetEpoch` checks both center and five-range live inventory before resetting (`EnsembleHook.sol:278-295`), so a new active set cannot omit old live principal through the reviewed path.

### 5. Fallback removal of IHooks inheritance — PASS

The Hook enables only `afterSwap` (`EnsembleHook.sol:142-144`) and validates the mined address in construction (`106-140`). Its fallback reverts `HookNotImplemented` for unused selectors (`458-460`). The retained callback has the exact pinned signature, Manager and PoolId checks, phase/observation handling, actual slot0 tick reads, `IHooks.afterSwap.selector`, and zero hook delta (`462-485`). Retained real initialization, direct swaps, opposite-direction occupancy swaps, and post-five-range swaps passed. No return-delta permission or additional hook entrypoint was introduced.

### 6. Delegatecall context and evidence — PASS WITH Q03 DEPLOYMENT GATE

The library's direct-call probe and linked Router control confirm the intended `address(this)` distinction. No library storage mutation, caller-selected library, upgrade mechanism, or `msg.sender` authorization assumption exists. Evidence and position identity use the Router context in delegatecall. Q03 remains a mandatory deployed-address/runtime check because source review and local auto-linking do not authenticate a future deployment.

## New independent real-PoolManager probes

Final scratch-only probe source SHA-256 before deletion:

```text
cd2a550ce669b604dba0f4ddd0a65d2ea235272823fdb19f94ed212394c1273a
```

Focused Forge JSON SHA-256:

```text
c305302a49e4e7cd41a97b9260b11d7faf663e24d756ca6ed6b83dcc7cc44578
```

The final focused run passed **5/5**, with zero failures/skips:

1. **Tiny donation and valid controls.** A no-donation apply succeeded; a real one-atom unsolicited transfer made the stale apply revert atomically; refreshed preview/apply succeeded with exact balances and five live positions.
2. **Nested settlement rollback and benign retry.** A token1 callback attempted nested unlock during five-range settlement. Core rejected it, the forced failure rolled back all five mints and token movements, and a benign retry succeeded.
3. **Direct library and callback/domain authentication.** Direct library calls with Router evidence failed; non-Manager, missing-pending, stale, and wrong-domain callbacks failed; the valid linked Router apply succeeded and remained unchanged.
4. **Removal/reset tamper and valid lifecycle.** A mutated removal row and live reset failed without mutation; exact removal/reset succeeded with preserved historical evidence.
5. **Extreme core-limit rollback.** The extreme plan reverted `TickLiquidityOverflow(-887220)` with exact atomic restoration. Exploratory constructions that did not pass apply were not used to claim a removal exploit.

All probe sources, scratch configuration, reports, and build artifacts were removed. No probe was retained in the repository.

## Executed verification

Commands ran separately from their indicated working directories. No Git, network/RPC, deployment, credential, publication, or submission operation was used.

- `protocol/`: final `forge test -vvv --json --offline` — exit 0; **154 unique Success identities, 0 failed, 0 skipped, 0 duplicates**. Final JSON SHA-256: `6495ed6460bc2539de839889853d207d65098216a304d7c2606e6c1db9cd7e8d`.
- Programmatic comparison against revision 2 found **154/154 exact identities preserved**, with no missing or unexpected identity.
- Repository root: `python -m unittest tools.tests.test_math_fixture -v` — exit 0; **18/18 passed** under Python 3.14.9.
- `protocol/`: `forge fmt --check` — exit 0 after probe removal.
- `protocol/`: `forge build --force --sizes --offline` — exit 0; **90 files** compiled with Solc 0.8.26. Nine retained `AllocationMath.t.sol` mutability warnings and existing lint notes remain; this is not a warning-free build.
- Toolchain: Forge `1.5.0-stable` (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Solc 0.8.26, Cancun, via-IR.

| Suite | Passed |
|---|---:|
| Toolchain | 2 |
| DirectPositionLifecycle | 26 |
| FiveRangeAllocationLifecycle | 11 |
| MixedDecimalFiveRangeAllocation | 1 |
| OccupancyLifecycle | 10 |
| ScoringLifecycle | 14 |
| AllocationMath | 24 |
| EnsembleScoring | 11 |
| EpochLifecycle | 32 |
| ForecastValidation | 19 |
| OccupancyMath | 4 |
| **Total** | **154** |

| Contract | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleEpochController | 11,351 | 13,225 |
| EnsembleHook | 23,980 | 596 |
| EnsembleRouter | 21,116 | 3,460 |
| FiveRangeAllocationExecution | 14,172 | 10,404 |

| Fixture measurement | Gas |
|---|---:|
| K=5 apply | 1,279,057 |
| K=5 full remove | 287,721 |

These gas values are fixture-specific measurements, not worst-case bounds.

## Acceptance boundary

HOOK-4C2 local integration quality/security acceptance is granted for the exact repaired hashes in this report, subject to the five MINOR constraints above. The verdict does not transfer to changed bytes and does not establish deployment readiness, production security, authenticated valuation, economic performance, worst-case gas safety, vault/exit correctness, publication, submission, or submission eligibility.
