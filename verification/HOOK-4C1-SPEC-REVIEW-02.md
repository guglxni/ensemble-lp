# HOOK-4C1 Independent Specification Re-review 02

## Verdict: PASS

The repaired HOOK-4C1 candidate meets the binding local deterministic allocation-math specification in `docs/ALLOCATION.md` §2–4 and §7. Both findings in the original FAIL review are closed. No new specification gap was found in geometry/salts, pinned amount orientation and rounding, quote conversion, maximal probes, exact lambda arithmetic/domain/maximality, O(K) verification, net budgets/reserves/residuals, or source evidence.

This PASS is bound to the repaired revision-2 manifest and hashes below. It is only local mathematical/specification acceptance. It is not a quality/security review, real router or hook execution approval, deployment approval, economic benefit or optimality claim, publication, submission, or submission-readiness decision.

## Frozen repaired hash binding

Review surface: `verification/HOOK-4C1-REVIEW-MANIFEST.json`, revision 2, SHA-256:

```text
5b966ba6cfe825fe00ee71e56bced5402cddc9969840cbd810818a44a1e1c221
```

All **15/15 manifest file hashes** matched before review and again after temporary-probe removal and final checks. The manifest itself also retained the hash above. No frozen production, test, configuration, dependency, documentation, receipt, original-review, or manifest file changed.

```text
27e7815f1949083bd6c5c0774ee87fb19b1dd465fcfd27508842c0d1ba1f53a3  TESTING.md
c1d55ee1df5987eb0dd0111d7bbc5cb222c9d22e536aa7f5e96a0613942e756b  docs/ALLOCATION.md
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
a9607255a6fd604d9c92f6b7416811c38b9d86e5dfdb0c345a494ebd35f7a4a3  protocol/lib/v4-core/src/libraries/FullMath.sol
42440c21bbab86c7eed4716b281ed5ca281cf14af8b5e06dc6dc3bc6864bcfdf  protocol/lib/v4-core/src/libraries/SqrtPriceMath.sol
272d4f6d3ff9ae33596ebcdb84a71a3c2d4542ae8fb5c88ddf1aca8043f5d06b  protocol/lib/v4-core/src/libraries/TickMath.sol
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
2ed5100485c8a7e4d8a0634db29a95c4b42cb1d961cbae3135c32a61860b52e7  protocol/src/libraries/AllocationMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
f4e8c2d4f3b4d242527a3e73bc30976fb49623510a865872de7fba13289ec9d2  protocol/src/types/EnsembleTypes.sol
e603f85a887eb9d9166039b33cb5ceda55eec2e0e7fe00f6bb882f39674b28b7  protocol/test/unit/AllocationMath.t.sol
53b82e110e1429387d0c2af1a155d111f2f00d4d9e1a8640745bb8161513c7c5  verification/HOOK-4C1-IMPLEMENTATION.md
61afb0f29990ce9d348a6acfef1c49c2d007d87a09b0f9c2bfc899d4e279709b  verification/HOOK-4C1-REPAIR-01.md
1d5f3360543bcf47e2a35ac3a9df3f0c576cf1726dd679be4feb97badc914ff3  verification/HOOK-4C1-SPEC-REVIEW.md
```

## Original findings

### 4C1-S01 — CLOSED — Net reserve-adjusted quote budget and residual

`AllocationMath._validate` rejects reserves above availability before any plan build (`AllocationMath.sol` lines 178–200). `_buildPlan` now derives `net0 = available0-reserved0` and `net1 = available1-reserved1` (lines 132–133), converts each net token amount independently with that token's decimals and mark, and sums the two quote-atomic results (lines 138–141). `quoteResidual` is exactly `quoteBudget-quoteSpend` for feasible plans (line 160). Token residuals remain `net0-totalAmount0` and `net1-totalAmount1` (lines 161–162), and `_isFeasible` still prevents either reserve from funding legs (lines 167–175).

The frozen regression `test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual` passed. Its zero-reserve control retained budget `2e30`, exact residual, and verifier acceptance. With `available0=available1=1e30`, `reserved0=7e27`, and `reserved1=11e27`, it asserted and verified:

```text
quoteBudget     1982000000000000000000000000000
quoteSpend      1980376069650937025259265651414
quoteResidual   1623930349062974740734348586
token0Residual  1623930349062974740734348586
token1Residual  0
```

A new independent public-harness probe used different values: `available0=2e30`, `available1=3e30`, `reserved0=13e27`, `reserved1=17e27`, and source `0x5151`. Its zero-reserve benign control passed first. The nonzero-reserve plan passed exact independently converted net-budget/residual assertions, token totals remained within net availability, and `verifyPlan` accepted it:

```text
quoteBudget     4970000000000000000000000000000
quoteSpend      3969237679684890700573374609713
quoteResidual   1000762320315109299426625390287
token0Residual  0
token1Residual  1000762320315109299426625390287
lambdaWad       3969238596036345621005794171274224718444599
```

There is no token-feasibility regression: the original gross-balance and reserve guards remain, and both the frozen exact-reserve regression and the new different-reserve probe checked net token feasibility and residuals.

### 4C1-S02 — CLOSED — Explicit reserve/source evidence and substitution rejection

`AllocationPlan` now explicitly returns `reserved0`, `reserved1`, and `sourceIdentity` (`EnsembleTypes.sol` lines 194–209). `_buildPlan` populates all three from the validated request (`AllocationMath.sol` lines 135–137). `verifyPlan` rebuilds the expected plan from the supplied request and compares `keccak256(abi.encode(expected))` with `keccak256(abi.encode(plan))` (lines 100–107), so the returned evidence and every other plan field are bound.

The frozen `test_verifyBindsSourceIdentityAndReserveEvidence` passed: returned values matched, `reserved0+1`, `reserved1+1`, and plan-source substitution each reverted `PlanMismatch`, and changing only request source `0x3333 -> 0x4444` rejected the unchanged plan. The new independent probe repeated source substitution with different nonzero reserves and source `0x5151 -> 0x6161`; it also rejected all three returned-evidence tampers. A second new probe rejected tampers to token residuals, total token amounts, position upper/liquidity, leg amount1/quote value, and application tick. Together with the frozen whole-plan tests, these controls cover every plan evidence field.

## Full requirement trace

### 1. Exact geometry and salts — PASS

- `DirectPositionRegistry.centerReferenceTick` implements mathematical floor for negative ticks; `fiveBinTailBounds` aligns MIN upward and MAX downward; `fiveBinCuts` preserves exact `ref±h/ref±3h`, ordering, alignment, bounds, and unsupported-geometry rejection.
- `AllocationMath.expectedPositions` returns exactly five ordered half-open rows with zero initial liquidity, no deletion/reclamping/merging/q reshaping, and exact inward tails.
- `POSITION_DOMAIN` is exactly `keccak256(abi.encode("ensemblelp.v0.position"))`; `positionSalt` binds domain, chain, pool, epoch, grid, router, and `uint8` ordinal in the required order. Frozen known-answer geometry/salt and near-edge tests passed.

### 2. Pinned amount orientation, boundaries, and rounding — PASS

`amountsForLiquidity` directly uses pinned `TickMath.getSqrtPriceAtTick` and `SqrtPriceMath.getAmount0Delta/getAmount1Delta(..., true)`. Below/at lower is token0-only, inside uses current sqrt price for both legs, and at/above upper is token1-only. The pinned routines implement required-input round-up. Frozen below/inside/above and exact lower/upper boundary tests passed.

### 3. Quote precision, overflow, and marks — PASS

`quoteAtomic` implements the specified decimal/mark scaling, cancels only exact powers of ten, uses checked 512-bit `FullMath.mulDiv` when a denominator remains, and floors only the final quotient. Checked multiplication/addition and explicit final-overflow rejection fail closed. Unsupported decimals, zero marks, zero source, missing/stale/future marks, and invalid reserve ordering revert. Independent net-budget probes used separate per-token conversions rather than adding heterogeneous token atoms.

### 4. Maximal exact probes — PASS

`computeProbe` searches the full `uint128` domain for the greatest liquidity whose separately converted quote total is at most `10^quoteDecimals`, then requires nonzero liquidity and positive rounded value. One-sided positive-value ranges are supported. `verifyPlan` independently checks each supplied probe's value and its `probe+1` boundary, with the exact `uint128.max` terminal case. Pinned rounded-up amounts and final-floor positive-mark quote conversion are nondecreasing in liquidity, supporting the bisection predicate.

### 5. Exact lambda formula, finite domain, and maximality — PASS

- `lambdaBoundsForRow` implements `lambdaMin=ceil(D/(LProbe*q))` and `U=floor(((Lmax+1)*D-1)/(LProbe*q))` with `D=1e36` and `Lmax+1=2^128`.
- `liquidityForLambda` uses quotient/remainder decomposition and pinned full-precision multiplication for the exact final floor, without an early floor.
- `computePlan` requires a feasible minimum and bisects only inside the derived finite domain. There is no arbitrary cap, probe-derived budget upper, or homogeneity substitution.
- A new non-divisible boundary probe with `LProbe=7` and `q=3e17` passed with benign controls and an above-upper negative control:

```text
lambdaMin       476190476190476191
L(lambdaMin-1)  0
L(lambdaMin)    1
lambdaUpper     162039222343304030220654574967508672121904761904761904761
L(lambdaUpper)  340282366920938463463374607431768211455
L(lambdaUpper+1) reverted AllocationOverflow
```

### 6. O(K) verification without planner searches — PASS

`verifyPlan` uses fixed five-row loops, validates all supplied probes, recomputes the finite domain and exact expected plan, checks feasibility and whole-plan equality, and proves `lambda+1` infeasible whenever lambda is below the domain upper. It never calls `computeProbe`, `computePlan`, `previewPlanAtLambda`, or either planner binary search. Exact lambda/amount/quote monotonicity makes the next-lambda check sufficient for integer maximality above a feasible candidate.

### 7. Net budgets, reserves, residuals, and source evidence — PASS

Both original defects are closed as detailed above. Actual token totals fit net availability, reserves cannot fund legs, quote budget uses independently converted net token amounts, all residuals are exact, and returned reserve/source evidence is explicit and verifier-bound.

### 8. Scope and claims — PASS

Production references to the allocation planner/verifier remain limited to `AllocationMath.sol` and additive allocation types; no router/hook execution integration was added. The repair receipt expressly limits the result to local deterministic allocation math and disclaims real execution, deployment, economic benefit, production optimality, security approval, and submission eligibility. This review makes no such later-stage claim.

## Executed verification

Commands ran separately from their required working directories with the pinned local toolchain. No Git, network/RPC, deployment, credential, publication, or submission operation was used.

- `forge test -vvv --json --offline` from `protocol/`: exit 0; **142/142 Success**, **142 unique identities**, zero failures/skips. Fresh report SHA-256: `e3e3dc73f625edaf94a996f91c6ba95c9ae345296de6ed0f1cace78c2a593e41`.
- Programmatic identity comparison: exact match to all 142 manifest identities; **all 140 prior identities preserved** and **exactly the two intended additions** present, with no other addition or removal:
  - `test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual()`
  - `test_verifyBindsSourceIdentityAndReserveEvidence()`
- Suite counts: 2 toolchain, 26 direct-position integration, 10 occupancy integration, 14 scoring integration, 24 allocation, 11 scoring unit, 32 epoch lifecycle, 19 forecast validation, and 4 occupancy math.
- `python -m unittest tools.tests.test_math_fixture -v` from the workspace root: exit 0; **18/18 passed**.
- `forge fmt --check src test` from `protocol/`: exit 0.
- Two new independent tests called the real public `AllocationMathHarness` through a scratch-only Foundry configuration: **2/2 Success**, zero failures/skips. Probe report SHA-256: `d828947e87c7510b53820538e90cafc475bbd62b20833a0d620cc41db915ef54`. They covered different nonzero reserves with zero-reserve control and source/evidence substitution, plus non-divisible lambda boundaries and additional whole-plan evidence tampers with a valid-plan control.
- The owned scratch directory, probe source, configuration, reports, and build artifacts were removed. No probe file was retained in the repository. The only retained review artifact is `verification/HOOK-4C1-SPEC-REVIEW-02.md`.

Passing local tests establish the repaired candidate's specification compliance only. Later real router execution, deployment, economic evaluation, and submission remain separate unapproved gates.
