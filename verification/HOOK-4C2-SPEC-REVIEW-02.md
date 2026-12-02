# HOOK-4C2 Independent Specification Re-review 02

## Verdict: PASS

The repaired HOOK-4C2 candidate meets the reviewed specification. Both findings from `verification/HOOK-4C2-SPEC-REVIEW.md` are closed: controller state/policy now store a broad allocation commitment separately from the narrow active-position-set hash, and the delegatecall comment now states the correct `address(this)`/`msg.sender` semantics. The complete retained Forge and Python suites, formatting, forced runtime-size checks, and two new independent real-PoolManager probes passed.

This is a specification review of the frozen local revision below. It is local pinned-v4 integration evidence only, not a quality/security review, deployment or production-security approval, economic-return claim, worst-case-gas bound, vault approval, publication, submission, or submission-readiness decision.

## Frozen repaired hash binding

Review surface: `verification/HOOK-4C2-REVIEW-MANIFEST.json`, revision 2.

```text
Manifest SHA-256: e988386e4a77bdf6c75045dc46f6fe41339dffc8ed4cc869ba7ab96c1f0b8097
```

All **26/26 manifest file hashes** matched before review and after probe removal. The manifest hash itself was unchanged and no manifest-tracked file drifted. All **15/15 accepted HOOK-4C1 manifest files** remained byte-exact, including `AllocationMath.sol`, `EnsembleTypes.sol`, and `AllocationMath.t.sol`. No frozen production, existing test, configuration, dependency, documentation, accepted-review, implementation-receipt, repair-receipt, or manifest file was edited. The temporary owned probe was removed; this report is the only retained repository addition.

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

## Prior findings

### 4C2-S01 — CLOSED — Allocation hash is broad, distinct, nonzero, and historically preserved

The implementation now satisfies `docs/CONTRACTS.md:261` while retaining the narrower active-set definition in `docs/ALLOCATION.md:29`.

- `DirectPositionRegistry.sol:108-114` still hashes only chain, PoolId, router, and ordered position rows for `activePositionSetHash`.
- `EnsembleEpochController.sol:230-266` accepts separate active-set and allocation hashes, rejects either zero value with distinct errors, and stores the broad value in both `EpochState.allocationHash` and `PolicyRecord.allocationHash`. The existing active-set-only event remains unchanged.
- Five-range evidence is a domain-separated hash over chain, router, hook, manager, complete PoolKey, state, config, request, context, and plan (`AllocationExecutionTypes.sol:196-220`). The plan binds ordered positions, amounts, quote values, reserves, source identity, and other input evidence. Exact planned totals are also the approved settlement limits (`EnsembleRouter.sol:194-195`). The router passes this evidence hash, not the active-set hash, to the controller (`EnsembleRouter.sol:203-220`).
- Center application computes `keccak256(abi.encode(DIRECT_POSITION_ALLOCATION_EVIDENCE_DOMAIN, block.chainid, address(this), hook, manager, operation))` over the complete `DirectPositionOperation` (`EnsembleRouter.sol:452-474`). The operation includes action, complete PoolKey, PoolId, epoch/grid/roster/policy inputs, position, both token limits, and recipient (`EnsembleTypes.sol:64-76`).
- The retained same-set/different-source control proves distinct five-range evidence hashes (`FiveRangeAllocationLifecycle.t.sol:84-95`), and the same-position/different-limit control proves distinct center allocation hashes (`FiveRangeAllocationLifecycle.t.sol:117-142`). The new independent probe below exercised both different-limit center operations through real application.
- Zero allocation-hash rejection is enforced before controller mutation at `EnsembleEpochController.sol:250-251`; any revert through either router unlock rolls back the whole transaction.
- Router set/evidence mappings remain after full removal, and finalized controller state is snapshotted on reset. The independent probe confirmed exact historical active-set/allocation/policy evidence after real five-range removal and reset.

No remaining allocation-hash semantics gap was found.

### 4C2-S02 — CLOSED — Delegatecall comment is correct; behavior is unchanged

`AllocationExecutionTypes.sol:86-87` now says that `address(this)` remains the router while `msg.sender` remains the original external caller and is unused by the view proofs. This is the correct EVM delegatecall distinction. The linked library remains view-only and continues to use `address(this)` for router context, balances, evidence, and position identity; no `msg.sender` authorization was introduced.

## Full HOOK-4C2 requirement trace

### 1. Authenticated context, policy, balances, and decimals — PASS

`AllocationExecutionTypes.sol:134-182` derives chain, actual hook PoolKey/PoolId, real PoolManager slot0, current state/config, epoch/grid, router `address(this)`, actual ERC20 decimals, and exact router token balances. It requires REVEAL, a locked valid cohort, no initialized observation, exact policy `qWad`, and zero reserves. `preview` and `proveApply` check the current application tick and signed settlement domains (`AllocationExecutionTypes.sol:100-131,184-194`). The callback recomputes context and evidence before minting. Accepted math validates mark positivity, source identity, freshness, units, and decimal bounds (`AllocationMath.sol:178-200`). Marks remain owner-supplied evidence, not an authenticated oracle; the implementation receipt retains that boundary.

### 2. Offchain planner versus O(K) transaction-time proof — PASS

Only `preview` calls `AllocationMath.computePlan`, whose probe and lambda searches are at `AllocationMath.sol:38-63,202-225`. Both the external apply boundary and manager callback call `proveApply`, which uses `AllocationMath.verifyPlan` (`EnsembleRouter.sol:133-162`). `verifyPlan` performs fixed five-row probe/maximality checks, recomputes the lambda domain and complete plan, and checks the successor lambda without invoking either planner search (`AllocationMath.sol:79-109`). The pending digest and callback comparison bind the complete typed operation, context, and evidence.

### 3. Real one-unlock, five-mint settlement and rollback — PASS

`EnsembleRouter.sol:133-236` performs one real `manager.unlock`, exactly five ordered `modifyLiquidity` mints, router-owner/salt/before/after liquidity checks, zero mint-fee checks, exact signed per-leg deltas, checked aggregates, one settlement per token, and exact balance reconciliation. Active-set/allocation evidence and observation activation occur only after complete mint/settlement success. Retained real-core tests cover successful application, tampering, insufficient/underpaying tokens, nested unlock, late callback rollback, and mixed 6/18 decimals. The new probe again observed five real nonzero core positions.

### 4. Full FINALIZED removal, fees/minimums, reset/reopen, and history — PASS

`EnsembleRouter.sol:246-363` requires FINALIZED/current epoch and exact router/controller/set binding, removes each full planned liquidity to zero, records per-leg principal delta and fees, takes aggregate positive deltas once per token, enforces minimum outputs, and clears only the active flag after both takes. `_resolveDelta` checks a positive withdrawal minimum even for a zero delta (`EnsembleRouter.sol:480-511`). `EnsembleHook.sol:278-295` blocks reset while center or five-range inventory remains live. Retained tests cover exact principal-plus-fee reconciliation, excessive-minimum rollback and retry, wrong-plan rollback, reset/reopen, and preserved history; the new probe independently rechecked full removal and historical allocation evidence.

### 5. Separate state/policy allocation commitments — PASS

Finding 4C2-S01 is closed for both center and five-range application. Active-set and allocation hashes are separately computed, passed, stored, tested, and preserved.

### 6. Fallback, permissions, and real afterSwap — PASS

`EnsembleHook.sol:142-144` enables only `afterSwap`. Unused selectors reach the typed fallback (`EnsembleHook.sol:458-460`), while the retained callback keeps manager/pool/phase checks, the exact `IHooks.afterSwap` selector, and zero hook delta (`EnsembleHook.sol:462-485`). No return-delta or additional hook permission was added. Real swaps passed in the direct, occupancy, and post-five-range-application suites.

### 7. View-only linked library and delegatecall boundary — PASS

`FiveRangeAllocationExecution.preview` and `proveApply` are public `view`; their helpers are `internal view`/`pure` (`AllocationExecutionTypes.sol:88-220`). There are no library storage writes, upgrade hooks, or caller-selected library addresses. Router delegatecalls preserve router `address(this)` for balances, evidence, salts, and direct-core ownership. The corrected comment no longer misstates `msg.sender`. Linked library address/runtime verification remains a deployment gate, not a claim of this local review.

### 8. K=5 bounds, runtime sizes, fixture gas, and claim scope — PASS

Allocation loops are fixed at five iterations. Forced runtime sizes remain below EIP-170. Apply/remove gas logs are fixture-specific measurements, not worst-case bounds. No vault, economic, deployment, production-security, or submission claim is made.

## Executed verification

Commands were run separately from their indicated working directories. No Git, network/RPC, deployment, credential, publication, or submission operation was used.

### Retained suites and build gates

- `protocol/`: `forge test -vvv --json` — exit 0; **154 unique Success identities, 0 failed, 0 skipped, 0 duplicates**. A final rerun after probe removal again returned exactly **154/154**.
- Programmatic comparison against revision 2 found **154/154 exact identities preserved**, with no missing, unexpected, or duplicate identity and no additions.
- Repository root: `python -m unittest tools.tests.test_math_fixture -v` — exit 0; **18/18 passed**.
- `protocol/`: `forge fmt --check` — exit 0, repeated after probe removal.
- `protocol/`: `forge build --force --sizes` — exit 0. Nine pre-existing `AllocationMath.t.sol` mutability warnings and existing lint notes remain; this was not a warning-free build.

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

### New independent real-PoolManager probes

Final scratch probe source SHA-256 before deletion:

```text
90490fe0365fc8870f5f9300a1f467c9f4873533b9bca204ddc1478ae763ee0e
```

The focused Forge run passed **2/2** tests:

1. **Independent center full-operation hash with two benign real-apply controls.** The probe manually encoded the literal domain and complete operation. Operations A and B shared the same position/active-set hash but differed only in `token0Limit`, producing distinct independently recomputed allocation hashes. A state snapshot allowed both operations to execute against the same real PoolManager fixture. Both actual applications succeeded with positive settled amounts and exact core liquidity; state and policy stored each expected broad hash, distinct from the unchanged active-set hash.
2. **Independent five-range domain plus historical removal/reset control.** The probe recomputed the complete evidence encoding with the literal V1 domain and a wrong V2-domain control, then performed a real five-position apply. State, policy, router evidence, and all five core positions matched the V1 result and not the wrong-domain result. After real finalization and full removal, every leg was zero; reset preserved the exact finalized state, active-set hash, broad allocation hash, policy hash, and router evidence.

The temporary probe source and its scratch output/cache were removed. Post-cleanup verification again matched all 26 manifest hashes, all 15 accepted HOOK-4C1 hashes, and the unchanged manifest SHA-256 above.

## Acceptance boundary

HOOK-4C2 specification acceptance is granted for the exact repaired hashes in this report. This PASS does not transfer to changed bytes and does not establish deployment readiness, production security, economic performance, worst-case gas safety, vault correctness, or submission eligibility.
