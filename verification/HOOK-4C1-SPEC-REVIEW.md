# HOOK-4C1 Independent Specification Review

## Verdict: FAIL

The frozen HOOK-4C1 candidate does not meet every binding allocation specification requirement. The pinned amount mapping, geometry, quote conversion, probe, liquidity formula, finite lambda domain, O(K) maximality proof, full-suite preservation, and scope boundaries passed review. Two specification gaps remain:

1. **High:** quote budget and quote residual are calculated from gross balances rather than net balances after reserves. The public verifier accepts materially overstated quote evidence.
2. **Medium:** the returned plan omits the required reserve and source-identity evidence, and its whole-plan verification does not bind `sourceIdentity`.

This verdict is limited to the local deterministic allocation-math specification. It is not a quality/security review, real router execution approval, deployment approval, economic/optimality claim, publication, or submission decision.

## Frozen hash binding

Review surface: `verification/HOOK-4C1-REVIEW-MANIFEST.json`, SHA-256:

```text
c774522d36def68f36964520c73c9fd2fd0b7ab3cd3fc3c8159c12ad0faf08a4
```

All **13/13 file hashes** and the frozen Forge-report hash matched before review and again after temporary-probe removal and final Forge/Python/formatting checks. No frozen source, test, configuration, dependency, documentation, receipt, or manifest file changed.

```text
27e7815f1949083bd6c5c0774ee87fb19b1dd465fcfd27508842c0d1ba1f53a3  TESTING.md
c1d55ee1df5987eb0dd0111d7bbc5cb222c9d22e536aa7f5e96a0613942e756b  docs/ALLOCATION.md
a86b86bc8faf08cb2860cc3a6f2c633deab3f47cebaa3967a91d6ecf247a935c  protocol/dependencies.lock.json
75f414b8f9fcde2d1a6dd917477c9cd462ccf7abb325ced83f324638e6f8ba39  protocol/foundry.toml
a9607255a6fd604d9c92f6b7416811c38b9d86e5dfdb0c345a494ebd35f7a4a3  protocol/lib/v4-core/src/libraries/FullMath.sol
42440c21bbab86c7eed4716b281ed5ca281cf14af8b5e06dc6dc3bc6864bcfdf  protocol/lib/v4-core/src/libraries/SqrtPriceMath.sol
272d4f6d3ff9ae33596ebcdb84a71a3c2d4542ae8fb5c88ddf1aca8043f5d06b  protocol/lib/v4-core/src/libraries/TickMath.sol
f3e3cd37968dd4361dc707e5e26bb942476f278f5be6bdcc5dcfc5f05c798f46  protocol/remappings.txt
e84e84139f990dd9b4dfd26bad848ba35faaaae9727c0d9bc464f8a15a9292e0  protocol/src/libraries/AllocationMath.sol
454d012d394a8c46676b6ac7f7670bf844e08ab403fa0f822698ba59158d4525  protocol/src/libraries/DirectPositionRegistry.sol
61723f15b3e0dec8801683f4badb6d25dcaf912d052fa165c6cae7ea3f3d075e  protocol/src/types/EnsembleTypes.sol
377fec79240b3f601418e5c8e799a648db472b6ee942869627c9d3d91e24ce68  protocol/test/unit/AllocationMath.t.sol
53b82e110e1429387d0c2af1a155d111f2f00d4d9e1a8640745bb8161513c7c5  verification/HOOK-4C1-IMPLEMENTATION.md
521a1a5c4894b9647e45127922e27749271f5c7518d69bd6976b4fe368d3343b  frozen forge-final.json
```

## Findings

### 4C1-S01 — High — Gross quote budget/residual violate net-budget semantics

**Binding requirement.** `docs/ALLOCATION.md` §4 lines 59–61 requires actual token totals to fit exact net token budgets and total quote spend to fit the **net measured quote budget**. Line 64 requires exact unused-token/quote residuals and liabilities/reserves.

**Implementation.** `protocol/src/libraries/AllocationMath.sol`:

- Lines 133–140 calculate `plan.quoteBudget` as `quoteAtomic(request.available0) + quoteAtomic(request.available1)`, without subtracting either reserve.
- Line 159 calculates `quoteResidual` from that gross budget.
- Lines 160–165 and 174–178 correctly prevent reserves from funding token legs and calculate token residuals net of reserves.
- `verification/HOOK-4C1-IMPLEMENTATION.md` line 17 explicitly documents the mismatched gross-quote/net-token behavior; it is not merely a receipt wording issue.

**Independent public-harness reproduction.** A temporary test called the real `AllocationMathHarness.computePlan` and `verifyPlan` entrypoints. The benign control used the builder's synthetic 18/18-decimal fixture with zero reserves and passed with equal gross/net budgets. The adversarial case changed only:

```text
available0 = available1 = 1e30
reserved0  = 7e27
reserved1  = 11e27
```

The fixture's quote conversion is one-to-one, so the required net quote budget is independently `quote(available0-reserved0) + quote(available1-reserved1)`. Actual returned values were:

```text
grossQuoteBudget          2000000000000000000000000000000
requiredNetQuoteBudget    1982000000000000000000000000000
quoteSpend                1980376069650937025259265651414
reportedQuoteResidual       19623930349062974740734348586
requiredNetQuoteResidual     1623930349062974740734348586
residualOverstatement        18000000000000000000000000000
token0Residual               1623930349062974740734348586
token1Residual               0
lambdaWad                 1980376526847164402177277751567184651987866
```

`verifyPlan(request, context, plan)` accepted this plan. The reported quote residual therefore overstates the exact unused net quote residual by **18e27 quote atoms**.

**Adjudication.** The coordinator's concern is correct as a specification and evidence violation. This probe did **not** demonstrate token overspend or quote-spend acceptance above the true net budget: token feasibility already enforces `A0 <= available0-reserved0` and `A1 <= available1-reserved1`, and observed `quoteSpend <= requiredNetQuoteBudget`. Because `quoteAtomic` is monotone for fixed positive parameters, those token guards also bound quote spend. The defect is the materially false `B_quote`/unused-quote evidence and its acceptance by `verifyPlan`, not a demonstrated current token-solvency bypass.

**Required correction.** After validating reserves, derive `net0 = available0-reserved0` and `net1 = available1-reserved1`; use those actual net budgets consistently for token feasibility, token residuals, `quoteBudget = quoteAtomic(net0)+quoteAtomic(net1)`, and `quoteResidual = quoteBudget-quoteSpend`. Update the receipt and add nonzero-reserve assertions for both net quote budget and net quote residual, including verifier acceptance of the corrected evidence.

### 4C1-S02 — Medium — Required reserve/source evidence is not returned or bound

**Binding requirement.** `docs/ALLOCATION.md` §4 line 64 requires the allocation report to include liabilities/reserves and source identities.

**Implementation.** `AllocationRequest` contains `reserved0`, `reserved1`, and `sourceIdentity` at `protocol/src/types/EnsembleTypes.sol` lines 171–184, but `AllocationPlan` at lines 194–206 contains neither reserves nor source identity. `_buildPlan` at `AllocationMath.sol` lines 125–168 does not add them to returned evidence. `verifyPlan` line 104 hashes only `abi.encode(expected)` versus `abi.encode(plan)`, not the associated request/source evidence.

**Independent public-harness reproduction.** A plan computed with `sourceIdentity = 0x3333` first passed `verifyPlan`. Changing only the request's source identity to the different nonzero value `0x4444` and supplying the unchanged plan also passed:

```text
SOURCE_CASE changedSourceIdentityAccepted true
SOURCE_CASE originalSource    13107
SOURCE_CASE replacementSource 17476
```

Thus the standalone `computePlan` result does not report the explicitly required reserves/source identity, and whole-plan equality does not detect this source-evidence substitution. Nonzero/freshness validation in `_validate` is useful admission checking, but it does not supply or bind the missing returned evidence.

**Required correction.** Return the required reserve/liability and source-identity fields in the allocation evidence, or return a single bundled request/context/plan evidence object that explicitly contains them. Bind that evidence in verification and add negative controls for source-identity and reserve-evidence substitution. If any provenance is intentionally deferred to HOOK-4C2, narrow the 4C1 receipt and specification acceptance scope explicitly rather than claiming the complete §4 report.

## Requirement trace: accepted portions

### 1. Geometry, salts, and ordered rows — PASS

- `DirectPositionRegistry.centerReferenceTick` lines 92–105 implements mathematical floor for negative ticks.
- `fiveBinTailBounds` lines 48–63 uses signed truncation toward zero to implement inward `ceil(MIN,s)` and `floor(MAX,s)` alignment.
- `fiveBinCuts` lines 65–90 preserves exact `ref±h/ref±3h`, checks ordering/alignment/bounds, and rejects unsupported geometry rather than reclamping or merging.
- `AllocationMath.expectedPositions` lines 341–358 returns exactly five ordered rows using those cuts/tails without deletion or q reshaping. `positionSalt` lines 21–27 binds `POSITION_DOMAIN`, chain, pool, epoch, grid, router, and ordinal; `POSITION_DOMAIN` is exactly `keccak256(abi.encode("ensemblelp.v0.position"))` at `EnsembleTypes.sol` line 19.

### 2. Actual pinned amount mapping — PASS

`AllocationMath.amountsForLiquidity` lines 321–339 maps directly to pinned `TickMath.getSqrtPriceAtTick` and `SqrtPriceMath.getAmount0Delta/getAmount1Delta(..., true)`. The pinned source documents required-input amounts and implements round-up at `SqrtPriceMath.sol` lines 180–210 and 227–253. Below/at lower is token0-only, inside uses current sqrt price, and at/above upper is token1-only. Exact lower and upper boundaries are covered by the frozen tests.

### 3. Quote conversion and admission — PASS apart from S01/S02 evidence semantics

`quoteAtomic` lines 273–290 cancels only exact powers of ten, uses checked 512-bit `FullMath.mulDiv` when a denominator remains, and floors only the final quotient. Lines 292–319 provide checked overflow/addition/power helpers. `_validate` lines 181–203 rejects unsupported decimals, zero marks, zero source, missing/stale/future marks, invalid reserve ordering, and invalid q/domain values.

A new numerical boundary probe called the public harness with `x=2^255`, base/quote decimals zero, and mark decimals one:

```text
quoteAtomic(x,0,0,19,1)
= 110002484775450385652392435758253512460606485432358535837484704807517473157939
```

This is the exact floor of a 260-bit numerator divided by ten and remains a representable 256-bit result. The adjacent `quoteAtomic(x,0,0,20,1)` result is exactly `2^256`; the harness reverted with `AllocationOverflow` rather than wrapping.

### 4. Exact probe and monotonicity — PASS

`computeProbe` lines 205–228 searches the full uint128 domain, requires a nonzero greatest integer probe, and requires positive rounded quote value. One-sided positive-value ranges are supported. Pinned rounded-up token amounts are nondecreasing in liquidity; final-floor `quoteAtomic` with fixed positive parameters and checked addition are also nondecreasing. This justifies the probe bisection predicate rather than relying only on sampled tests.

### 5. Liquidity formula, finite lambda domain, and O(K) verification — PASS

- `lambdaBoundsForRow` lines 244–254 implements `lambdaMin=ceil(D/(LProbe*q))` and `U=floor(((Lmax+1)*D-1)/(LProbe*q))` with `D=1e36` and `Lmax+1=2^128`.
- `liquidityForLambda` lines 256–270 uses quotient/remainder decomposition and pinned full-precision multiplication to compute the exact floor without an early floor.
- `computePlan` lines 39–63 requires a feasible minimum and bisects only inside the derived finite domain; there is no arbitrary cap or homogeneity-derived budget bound.
- `verifyPlan` lines 79–109 uses fixed five-row loops, proves each supplied probe and probe+1 boundary, recomputes the exact plan, checks feasibility, and checks lambda+1 infeasibility when below the domain upper. It invokes neither planner search. Nondecreasing liquidity/amount/quote functions make next-lambda infeasibility sufficient for maximality above a feasible candidate.
- A new tamper control changed only `applicationTick` by +1; the public verifier reverted with `PlanMismatch`. The benign untampered plan passed first.

### 6. Net budgets, reserves, residuals, and source evidence — FAIL

See **4C1-S01** and **4C1-S02**. Token feasibility and token residuals are net and passed the reserve probe; gross `B_quote`/quote residual and incomplete source/reserve evidence did not.

### 7. Scope — PASS

The candidate adds only allocation math, additive allocation types, unit tests, and its receipt. It does not integrate router/hook execution or claim deployment, economic benefit, optimality, measured production performance, or submission readiness. Later real execution remains unreviewed and unapproved.

## Executed verification

Commands were run separately from their required working directories with the pinned local toolchain; no network/RPC, Git, deployment, credential, publication, or submission operation was used.

- Final `forge test -vvv --json` from `protocol/`: **140/140 Success**, **140 unique identities**, zero failures/skips, exact match to the manifest's 140 identities.
- Programmatic comparison with the accepted HOOK-4B final execution log: **all 118 prior identities preserved**, none removed, and **exactly 22 additions**, all in `AllocationMathTest`.
- Suite counts: 2 toolchain, 26 direct-position integration, 10 occupancy integration, 14 scoring integration, 22 allocation, 11 scoring unit, 32 epoch lifecycle, 19 forecast validation, and 4 occupancy math.
- `python -m unittest tools.tests.test_math_fixture -v` from the workspace root: **18/18 passed**.
- `forge fmt --check src test` from `protocol/`: exit 0.
- Temporary independent probes through the real public `AllocationMathHarness`: **3 passed, 0 failed, 0 skipped**. They covered the nonzero-reserve/net-quote misreport with a zero-reserve benign control, the exact uint256 quote boundary with an overflow negative control, source-identity substitution, and application-tick tamper. Probe sources and scratch build configuration/artifacts were removed before final verification.

Passing tests do not override the two reproduced specification failures. Local allocation-math acceptance, later real router execution, deployment, and any economic claim remain distinct gates.
