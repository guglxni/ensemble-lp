# HOOK-4C1 repair 01 receipt

## Status and scope

Repaired the two findings in `verification/HOOK-4C1-SPEC-REVIEW.md`: net reserve-adjusted quote budget/residual evidence and explicit reserve/source-identity evidence binding. This is a local deterministic allocation-math repair exercised with the pinned Foundry/v4-core toolchain, not an independent specification/security/economic review, router or hook execution integration, deployment, publication, submission, or submission-readiness claim.

Source/test edits are limited to:

- `protocol/src/libraries/AllocationMath.sol`
- `protocol/src/types/EnsembleTypes.sol` (additive `AllocationPlan` fields only)
- `protocol/test/unit/AllocationMath.t.sol`

This receipt is the only new repository file. The specification review, original implementation receipt, and review manifest are unchanged. No router, hook, controller, configuration, dependency, documentation, or tool source was edited. No Git, network/RPC, deployment, credential, publication, or submission operation was performed. Files are left uncommitted.

## Original-byte preservation

Before editing, the three owned source/test files were copied byte-for-byte to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4c1-repair-01/original/`. `cmp` readback passed for all three. Original and backup SHA-256 values matched:

```text
e84e84139f990dd9b4dfd26bad848ba35faaaae9727c0d9bc464f8a15a9292e0  protocol/src/libraries/AllocationMath.sol
61723f15b3e0dec8801683f4badb6d25dcaf912d052fa165c6cae7ea3f3d075e  protocol/src/types/EnsembleTypes.sol
377fec79240b3f601418e5c8e799a648db472b6ee942869627c9d3d91e24ce68  protocol/test/unit/AllocationMath.t.sol
```

Toolchain: Forge `1.5.0-stable` (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Solc `0.8.26`, Cancun, via-IR; Python `3.12.6`. Logs and parsed reports are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4c1-repair-01/evidence/`.

## Strict behavioral RED/GREEN record

All Forge commands below ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol`. Each RED compiled successfully and failed on the intended behavior; no missing-field compile error was counted as behavioral RED.

### Net quote budget and residual

Test added first: `test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual`.

RED command:

```text
forge test -vv --match-test test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual
```

RED output (`red-net-quote.txt`, exit 1): **0 passed, 1 failed, 0 skipped**. The nonzero-reserve case returned gross quote budget `2000000000000000000000000000000` instead of required net `1982000000000000000000000000000`:

```text
[FAIL: assertion failed: 2000000000000000000000000000000 != 1982000000000000000000000000000]
```

GREEN command after the minimal implementation:

```text
forge test -vv --match-test test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual
```

GREEN output (`green-net-quote.txt`, exit 0): **1 passed, 0 failed, 0 skipped**, gas `19,274,497`.

### Changed request source identity

Test added second using only pre-existing fields: `test_verifyBindsSourceIdentityAndReserveEvidence`. It computed and verified a plan with source `0x3333`, changed only `request.sourceIdentity` to `0x4444`, and required `PlanMismatch` for the unchanged plan.

RED command:

```text
forge test -vv --match-test test_verifyBindsSourceIdentityAndReserveEvidence
```

RED output (`red-source-identity.txt`, exit 1): **0 passed, 1 failed, 0 skipped**:

```text
[FAIL: next call did not revert as expected]
```

### Explicit evidence fields

Only after the two REDs above, `reserved0`, `reserved1`, and `sourceIdentity` were added to `AllocationPlan`; production assignments were still absent. Assertions requiring the returned values and negative controls for all three field tampers were then added. This additive-interface/default-value probe compiled and reached the behavioral assertion.

RED command:

```text
forge test -vv --match-test test_verifyBindsSourceIdentityAndReserveEvidence
```

RED output (`red-evidence-default-fields.txt`, exit 1): **0 passed, 1 failed, 0 skipped**. Returned `reserved0` defaulted to zero instead of the request reserve:

```text
[FAIL: assertion failed: 0 != 7000000000000000000000000000]
```

GREEN command after populating evidence and deriving the expected plan from the validated request:

```text
forge test -vv --match-test test_verifyBindsSourceIdentityAndReserveEvidence
```

GREEN output (`green-evidence.txt`, exit 0): **1 passed, 0 failed, 0 skipped**, gas `10,155,409`. The test covers returned reserve/source values, `reserved0 + 1`, `reserved1 + 1`, plan source substitution, and request source `0x3333 -> 0x4444`; every tamper reverts `PlanMismatch`.

## Exact changes

- `_buildPlan` derives `net0 = available0 - reserved0` and `net1 = available1 - reserved1`. Every caller validates reserve ordering before `_buildPlan` is reached.
- `quoteBudget` is now `_checkedAdd(quoteAtomic(net0), quoteAtomic(net1))`, with each token converted independently using its own decimals and mark. `quoteResidual` remains `quoteBudget - quoteSpend`, now using the net budget.
- Token feasibility remains unchanged and net. Token residuals use the algebraically equivalent `net0 - totalAmount0` and `net1 - totalAmount1` when feasible.
- `AllocationPlan` additively reports `reserved0`, `reserved1`, and `sourceIdentity`. `_buildPlan` populates all three from the validated request for compute, preview, and verification-built plans.
- Existing whole-plan `abi.encode(expected)` equality now includes those explicit fields. Changing request source or tampering with returned reserve/source evidence therefore reverts `PlanMismatch`; no hash-only substitute hides the reported fields.
- Two tests were added. No prior test was renamed, removed, or had its assertions weakened.

The reserve regression uses `available0 = available1 = 1e30`, `reserved0 = 7e27`, and `reserved1 = 11e27`. Exact expected evidence is:

```text
quoteBudget     = 1982000000000000000000000000000
quoteSpend      = 1980376069650937025259265651414
quoteResidual   = 1623930349062974740734348586
token0Residual  = 1623930349062974740734348586
token1Residual  = 0
```

The zero-reserve benign control retains quote budget `2000000000000000000000000000000`, exact `quoteBudget - quoteSpend` residual, and verifier acceptance. The corrected nonzero-reserve plan is also accepted by `verifyPlan`.

## Final verification

### Forge

Final post-format command from `protocol/`:

```text
forge test -vvv --json
```

Output report: `evidence/forge-final-post-format.json`, SHA-256 `fc8fd69ad75c90f65bc142509cd1e59d1e42207833288b52dcdea363928b72b6`.

Programmatic parsing found **142/142 Success**, **142 unique identities**, zero failures/skips, and all **140 prior manifest identities preserved**. Exactly two identities were added:

```text
test/unit/AllocationMath.t.sol:AllocationMathTest::test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual()
test/unit/AllocationMath.t.sol:AllocationMathTest::test_verifyBindsSourceIdentityAndReserveEvidence()
```

| Suite | Passed |
| --- | ---: |
| `AllocationMathTest` | 24 |
| `EnsembleScoringTest` | 11 |
| `ScoringLifecycleTest` | 14 |
| `EpochLifecycleTest` | 32 |
| `DirectPositionLifecycleTest` | 26 |
| `ForecastValidationTest` | 19 |
| `OccupancyLifecycleTest` | 10 |
| `OccupancyMathTest` | 4 |
| `ToolchainTest` | 2 |

### Python fixture

Run separately from `/Users/aaryanguglani/Projects/ensemble-lp`:

```text
python -m unittest tools.tests.test_math_fixture -v
```

Output (`python-fixture.txt`, exit 0): **18 passed, 0 failed**.

### Formatting, forced build, and sizes

From `protocol/`:

- `forge fmt src test`: exit 0.
- `forge fmt --check src test`: exit 0.
- `forge build --force --sizes`: exit 0; **88 files** compiled with Solc `0.8.26` (`forge-build-sizes.txt`). Compiler/lint/mutability warnings and notes remain; this is not a warning-clean claim.

| Contract | Runtime B | Initcode B | Runtime margin B |
| --- | ---: | ---: | ---: |
| `EnsembleHook` | **24,411** | 27,081 | **165** |
| `AllocationMath` | 16 | 44 | 24,560 |
| `AllocationMathHarness` (test only) | 10,290 | 10,316 | 14,286 |
| `EnsembleRouter` | 6,893 | 7,170 | 17,683 |
| `EnsembleEpochController` | 11,274 | 12,660 | 13,302 |

The hook runtime remains exactly **24,411 B**.

## Final SHA-256 and frozen-file audit

```text
2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7  protocol/src/libraries/AllocationMath.sol
f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2  protocol/src/types/EnsembleTypes.sol
e603f85a887eb9d9166039b33cb5ceda55eec2e0e7fe00f6bb882f39674b28b7  protocol/test/unit/AllocationMath.t.sol
1d5f3360543bcf47e2a35ac3a9df3f0c576cf1726dd679be4feb97badc914ff3  verification/HOOK-4C1-SPEC-REVIEW.md (unchanged)
53b82e110e1429387d0c2af1a155d111f2f00d4d9e1a8640745bb8161513c7c5  verification/HOOK-4C1-IMPLEMENTATION.md (unchanged)
c774522d36def68f36964520c73c9fd2fd0b7ab3cd3fc3c8159c12ad0faf08a4  verification/HOOK-4C1-REVIEW-MANIFEST.json (unchanged)
```

A programmatic manifest audit confirmed every frozen non-owned file retains its original hash and exactly the three permitted owned files differ. The manifest was not rebound; independent verification and coordinator rebinding remain pending.

## Limitations

This repair addresses only the two reproduced local specification findings. The reserve probe did not demonstrate a token-overspend bypass, and none is claimed here. Passing synthetic unit/full-suite tests do not establish real router execution, deployment safety, economic benefit, production optimality, security approval, or submission eligibility. This repair receipt is not a self-review or independent acceptance decision.
