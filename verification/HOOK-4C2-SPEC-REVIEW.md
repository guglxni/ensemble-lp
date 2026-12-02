# HOOK-4C2 Independent Specification Review

## Verdict: FAIL

The candidate does not fully meet the HOOK-4C2 specification. The real pinned-PoolManager execution, rollback, removal/reset, hook fallback, bounded-loop, and delegatecall behavior passed source review and independent probes. One **IMPORTANT** evidence-semantics gap remains: both center and five-range application store `activePositionSetHash` as `EpochState.allocationHash` and `PolicyRecord.allocationHash`, although the binding documents require the planned allocation hash to cover a broader allocation/input domain. One **MINOR** library comment also misstates `msg.sender` semantics.

This verdict is limited to the frozen local revision below. It is not a deployment, production-security, economic-return, worst-case-gas, vault, publication, submission, or submission-readiness decision.

## Frozen hash binding

Review manifest: `verification/HOOK-4C2-REVIEW-MANIFEST.json`, revision 1.

```text
Manifest SHA-256: ff82afbb1ddca11d7934f88febc137b098da9e0959eef00300f88ede573ef7b9
```

All **23/23 manifest file hashes** matched before review and again after scratch-probe removal. The manifest hash itself was unchanged. No frozen production, test, configuration, dependency, documentation, accepted-review, implementation-receipt, or manifest file was edited. The accepted `AllocationMath.sol`, `EnsembleTypes.sol`, and `AllocationMath.t.sol` bytes remained exact.

```text
709428c190fa156a21f16bc41f96730f2e0577e6140c667fbd204f2b965e4213  SECURITY.md
27e7815f1949083bd6c5c0774ee87fb19b1dd465fcfd27508842c0d1ba1f53a3  TESTING.md
c1d55ee1df5987eb0dd0111d7bbc5cb222c9d22e536aa7f5e96a0613942e756b  docs/ALLOCATION.md
002594b42a23dac6c6a7a3b724b90932024bb926d2a8d3c9069f63c1ccaea7ee  docs/CONTRACTS.md
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
802d08d4494084443ccb0ec1f6126fbf9c6a453a18a0d2fb1c3d196287036af9  protocol/src/EnsembleEpochController.sol
a80703c8e5f5c6bc0118c27f0d81cd69801127e4f63e3a1a1b92619abab32ef5  protocol/src/EnsembleHook.sol
3692b38733e5e3ff85c5c92f25ce1a27089641d3850c75e9833a6e02ad5caedc  protocol/src/EnsembleRouter.sol
2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7  protocol/src/libraries/AllocationMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
3804f5f4a1bfb1e8376957061a02720c237df7959690094959cfdb95cd612cef  protocol/src/types/AllocationExecutionTypes.sol
f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2  protocol/src/types/EnsembleTypes.sol
7ce6ed1ff6561b2698bbef7aa8e7d1645ff0db780b1be01aa815f0b62039e16f  protocol/test/integration/DirectPositionLifecycle.t.sol
26f1f3048aefe553904fe513c31c3d43733a6adff9a2a9cd355cb7b7a88e58dc  protocol/test/integration/FiveRangeAllocationLifecycle.t.sol
442154f7a7aecf6c79f81b8f621fbb576c71a4b9b7555a098d9e91aa7bd7f2b5  protocol/test/integration/OccupancyLifecycle.t.sol
f8a479334c2b7ad7514be8e8910dee47232243fb20522a448b8c0e7d8643e4de  protocol/test/integration/V4HarnessBase.t.sol
e603f85a887eb9d9166039b33cb5ceda55eec2e0e7fe00f6bb882f39674b28b7  protocol/test/unit/AllocationMath.t.sol
061111d0d3e594080c629ea196f04082d39e106cc523e9c8cdf84060eb679d0f  verification/HOOK-4C1-QUALITY-REVIEW.md
5b966ba6cfe825fe00ee71e56bced5402cddc9969840cbd810818a44a1e1c221  verification/HOOK-4C1-REVIEW-MANIFEST.json
7e6f2b85dd60e48d682a9175c19bba96dcbe11246d91fef184c6a5b8ecfc6323  verification/HOOK-4C1-SPEC-REVIEW-02.md
2a0c5fe74c829c2d5dc82e315b794b478176f3431c31fc88781ffc7a5c2fcd3b  verification/HOOK-4C2-IMPLEMENTATION.md
```

## Findings

### 4C2-S01 — IMPORTANT — `allocationHash` conflates the active-position-set hash with the required planned-allocation hash

**Binding specification**

- `docs/CONTRACTS.md:137-159` defines separate `EpochState.activePositionSetHash` and `EpochState.allocationHash` fields; lines 244-250 likewise define separate policy fields.
- `docs/CONTRACTS.md:261` requires the planned allocation hash to cover PoolKey identity, PoolId, ordered planned positions, amounts/ratios, approved limits, and input digests.
- `docs/ALLOCATION.md:29` defines the narrower `activePositionSetHash` as chain, pool, router, and ordered position rows.

**Implementation**

- `EnsembleEpochController.sol:261-263` writes the supplied `activePositionSetHash_` to all three locations: state active-set hash, state allocation hash, and policy allocation hash. This common path serves both center and five-range application.
- `DirectPositionRegistry.sol:108-114` hashes only `chainId`, `poolId`, `router`, and position rows. It does not bind the full PoolKey, per-leg token amounts, quote values, marks/source, request inputs, or approved limits.
- The five-range path computes the correct broader domain-separated evidence hash in `AllocationExecutionTypes.sol:194-218`, and stores it separately at `EnsembleRouter.sol:215-217`, but does not pass it to `markAllocationApplied` (`EnsembleRouter.sol:205-214`).
- The center path similarly passes only the one-row active-set hash (`EnsembleRouter.sol:449-464`). It has no separate stored full-operation allocation hash.
- Builder tests at `FiveRangeAllocationLifecycle.t.sol:83-89` and `136-141` explicitly assert the conflation, so they do not detect this specification drift.

**Impact**

Two allocation inputs with identical position rows but different source/mark/input evidence can have the same controller `allocationHash`. The controller value therefore does not satisfy the documented planned-allocation commitment semantics. This is an evidence-integrity/specification defect, not a demonstrated fund-loss exploit in the local fixture.

For five-range application, full evidence remains indirectly available: the router stores `fiveRangeAllocationEvidenceHash`, transaction calldata contains request and plan, and the returned receipt contains context, plan, hashes, deltas, and settled totals. The receipt does not itself contain the full request. For center application, the operation is in calldata but no equivalent full allocation hash is stored. These alternate evidence sources do not make the narrower controller `allocationHash` compliant.

**Independent reproduction**

The scratch probe `test_sourceSubstitutionSharesAllocationHashButFullEvidenceAndRemovalRemainBound` used two requests differing only in `sourceIdentity`:

1. Both previews produced the same position rows, salts, and active-set hash.
2. Their full evidence hashes differed.
3. After real five-range application of source A, state and policy `allocationHash` equaled the active-set hash and differed from evidence hash A.
4. The router separately retained evidence hash A, not evidence hash B.
5. A per-leg liquidity removal tamper reverted `AllocationSetMismatch`; exact removal and reset then succeeded and preserved historical set/evidence hashes.

The probe passed, reproducing the current semantics and confirming the gap rather than a test-harness failure.

**Required repair**

Keep `activePositionSetHash` separate, but pass and store a distinct full allocation hash in state and policy. For five-range application, the existing domain-separated evidence hash is the available candidate. For center application, define and bind an equivalent full-operation allocation hash over the required PoolKey, position, limits, and input/domain fields. Add same-set/different-source-or-limit controls proving that `allocationHash` changes while `activePositionSetHash` remains unchanged. Rebind the manifest and obtain fresh review after repair.

### 4C2-S02 — MINOR — Delegatecall comment incorrectly says the router becomes `msg.sender`

`AllocationExecutionTypes.sol:84-85` says public library delegatecalls preserve “the router as `msg.sender/address(this)`.” Under `DELEGATECALL`, `address(this)` is the router, but `msg.sender` remains the original external caller; it does not become the router.

The behavior is correct for this slice: the library is view-only, uses `address(this)` for router context/balances/salts, and performs no `msg.sender` authorization. The independent direct-library probe confirmed the `address(this)` boundary. Correct the comment to distinguish preserved caller from preserved executing contract.

## Requirement trace

### 1. Context authentication and mark boundaries — PASS

`AllocationExecutionTypes.sol:132-180` derives chain, actual hook PoolKey/PoolId, real slot0, state/config, epoch/grid, router `address(this)`, actual ERC20 decimals, and exact router balances. It requires REVEAL, locked cohort, no initialized observation, exact policy aggregate q, and zero reserves. `preview` and `proveApply` check current application tick (`98-130`), and `_validateSettlementBounds` checks total int256 and per-leg int128 domains (`182-192`). The callback checks tick again after mint/settlement (`EnsembleRouter.sol:201-204`). Marks receive freshness, positivity, decimal/scale, and source-evidence checks through the accepted allocation math; they are not treated as authenticated oracle truth. The implementation receipt expressly retains that limitation.

### 2. Offchain planning versus O(K) onchain proof — PASS

`preview` alone calls `AllocationMath.computePlan`. `proveApply` calls `AllocationMath.verifyPlan`, not either planner search, at the external apply boundary and again inside the manager callback (`EnsembleRouter.sol:137-160`). The evidence hash binds domain, chain, router, hook, manager, key, state, config, request, context, and plan. The pending digest binds chain/router/hook/manager and the complete typed operation. Callback recomputation compares context and evidence before any mint.

### 3. Real one-unlock five-mint application and atomicity — PASS

`EnsembleRouter.sol:148-233` performs five fixed iterations in one real manager unlock. It checks router owner/salt position identity, zero prior and exact after liquidity, zero mint fees, exact signed per-leg deltas, checked aggregates, aggregate sync/transfer/settle, and exact token balances. Active-set evidence and `markAllocationApplied` occur only after mint/settlement success. Any later revert rolls back the complete transaction. The new nested-settlement probe confirmed rollback of all five positions, both token balances, router evidence, and controller state; its disarmed control succeeded.

### 4. FINALIZED removal and reset/reopen — PASS

`EnsembleRouter.sol:274-359` requires FINALIZED/current epoch, exact operation/router/controller set binding, exact actual liquidity removal to zero, per-leg delta and fee evidence, aggregate take/minimum guards, and clears the active flag only after both takes. Set/evidence hashes remain stored. `EnsembleHook.sol:278-295` blocks reset while the five-range active flag is set. The builder and independent probes confirmed tamper rejection, exact retry/removal, reset, fresh reopen, and historical evidence preservation.

### 5. Controller state/policy allocation-hash semantics — FAIL

Finding 4C2-S01. Active-set evidence is correctly stored, but it is also used for a distinct, broader documented allocation-hash field for both center and five-range application.

### 6. Hook fallback and permissions — PASS

`EnsembleHook.sol:142-144` enables only `afterSwap`; lines 458-460 typed-revert unused selectors through fallback; lines 462-485 retain manager/pool/phase checks, the exact `IHooks.afterSwap` selector, and zero return delta. No return-delta permission or new hook permission was introduced. Real swaps passed both the retained suite and five-range application path.

### 7. Public library delegatecall boundary — PASS behavior; MINOR comment defect

The linked `FiveRangeAllocationExecution` functions are public `view`; there are no library storage writes, upgrade hooks, or caller-selected library addresses. Router delegatecall preserves router `address(this)` for balances, evidence, salts, and position identity. Direct low-level library execution with router-balance evidence reverted `AllocationBalanceMismatch`; after funding the library, direct preview succeeded with `context.router == library`, while router preview retained `context.router == router`. Deployment linking remains a later deployment gate. Finding 4C2-S02 is limited to the inaccurate comment.

### 8. K=5 bounds, sizes, gas, and claim scope — PASS

Production loops are fixed at five iterations. Forced runtime sizes match the manifest and remain below EIP-170. The recorded apply/remove gas values are explicitly fixture-specific, not worst-case bounds. No vault, economic, deployment, or submission claim is made by this review.

## Executed verification

Commands were run separately from their indicated working directories. No Git, network/RPC, deployment, credential, publication, or submission operation was used.

### Retained suites

- `protocol/`: `forge test -vvv --json` — exit 0; **154 unique Success identities, 0 failed, 0 skipped**.
- Programmatic comparison against the manifest found **142/142 prior identities** and **exactly the 12 declared additions**, with no missing, unexpected, or duplicate identity.
- Repository root: `python -m unittest tools.tests.test_math_fixture -v` — exit 0; **18/18 passed**.
- `protocol/`: `forge fmt --check` — exit 0.
- `protocol/`: `forge build --force --sizes` — exit 0. Nine pre-existing AllocationMath test mutability warnings and existing lint notes remained; this was not a warning-free build.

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
| EnsembleEpochController | 11,325 | 13,251 |
| EnsembleHook | 23,954 | 622 |
| EnsembleRouter | 21,010 | 3,566 |
| FiveRangeAllocationExecution | 14,172 | 10,404 |

### New independent real-PoolManager probes

Final scratch probe source SHA-256 before deletion:

```text
c8432f4d4c4fee4107a91300fb8d508677339fea1fd0715b6dc8f757d8737198
```

The final scratch Forge run passed **4/4** tests across the three required independent probe groups:

1. **Five-range nested settlement reentrancy with benign control.** A router-owner ERC20 attempted a nested owner-authorized apply during real settlement. The pending-operation guard rejected the nested call; the token then forced the outer call to revert. All five mints, token transfers, controller state, and router evidence rolled back. The disarmed token control completed a real five-range apply.
2. **Evidence substitution plus removal/reset tamper.** Source substitution reproduced 4C2-S01. A changed per-leg removal liquidity reverted without changing live positions; exact removal and reset succeeded and preserved historical hashes.
3. **Direct library boundary with benign controls.** Direct library use with router-only balances reverted; correctly funded direct library preview succeeded with library `address(this)`, and router delegatecall preview retained router `address(this)` without state mutation.

All scratch probe sources, configuration, build artifacts, and logs were removed. Post-cleanup verification again matched all 23 manifest hashes and the manifest SHA-256 above.

## Acceptance boundary

The candidate has substantial local real-v4 integration evidence, but **HOOK-4C2 specification PASS is withheld until 4C2-S01 is repaired and re-reviewed**. The comment correction in 4C2-S02 should accompany that repair. Passing local integration does not establish deployment readiness, economic performance, production security, or submission eligibility.
