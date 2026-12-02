# HOOK-4C1 Independent Quality and Security Review

## Verdict: APPROVED

Zero **CRITICAL** and zero **IMPORTANT** findings. Two **MINOR** residual integration/deployment constraints are recorded below; neither is a current acceptance bypass or a production exploit in this unintegrated math slice.

This approval is limited to the exact repaired local deterministic allocation-math bytes. It follows the specification **PASS** in `verification/HOOK-4C1-SPEC-REVIEW-02.md` and adds an independent correctness/security review, new adversarial public-harness probes, and independent exact-integer oracle checks. It is not router/position execution approval, deployment approval, an economic-benefit or optimality claim, publication, submission, or submission-readiness approval.

## Frozen hash binding

Review manifest: `verification/HOOK-4C1-REVIEW-MANIFEST.json`, revision 2, SHA-256:

```text
5b966ba6cfe825fe00ee71e56bced5402cddc9969840cbd810818a44a1e1c221
```

Specification PASS reviewed at SHA-256:

```text
7e6f2b85dd60e48d682a9175c19bba96dcbe11246d91fef184c6a5b8ecfc6323  verification/HOOK-4C1-SPEC-REVIEW-02.md
```

All **15/15 manifest hashes** matched before review and again after probe removal and final verification. The manifest hash itself was unchanged. No frozen production, test, dependency, configuration, documentation, receipt, original-review, or manifest file was edited.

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

## Findings

### CRITICAL

None.

### IMPORTANT

None.

### MINOR residual constraints

#### 4C1-Q01 — Future callers must authenticate and domain-bind the input context

**Status:** accepted integration constraint, not a current math-verifier bypass.

**Locations:** `AllocationMath.sol` lines 80–109, 178–200, and 338–354; `EnsembleTypes.sol` lines 158–184.

For a fixed validated request/context, the verifier recomputes and binds the complete plan. It does not itself authenticate caller-supplied `chainId`, pool identity, locked grid/configuration, current pool price, token decimals, controlled balances/reserves, or mark provenance against external state. `gridHash` is used in salts but is not recomputed from the configuration inside this library.

**Reachable precondition:** a later router would create a substitution/replay risk only if it exposed this internal library with attacker-selected context/request values instead of deriving and locking them. No production router/hook currently references `AllocationMath`, so that precondition does not exist in this slice.

**Required later gate:** the execution consumer must use `block.chainid`, the actual PoolId and current slot0 price, real token decimals and controlled gross balances, exact reserves, the locked epoch/grid/config/router identity, and validated mark source/timestamp. It must bind the full request/context/plan domain before any position mutation. This review does not approve that later integration.

#### 4C1-Q02 — Offchain planner cost and future onchain gas/size remain deployment gates

**Status:** accepted operational limit, not a current denial-of-service path.

**Locations:** `AllocationMath.sol` lines 39–63, 80–109, and 202–225.

`computePlan` performs five bounded 128-step probe searches and a bounded lambda search of at most 248 steps; it must remain an offchain `eth_call`-style planner. `verifyPlan` has only fixed five-row loops and no planner search. One new mixed-weight local harness case measured **154,698 gas** around the external `verifyPlan` call; this is a local harness observation, not a worst-case production gas estimate.

**Reachable precondition:** gas or deployment impact arises only when a future onchain consumer is wired. The current hook remains **24,411 runtime bytes**, leaving **165 bytes** below EIP-170, so later integration needs an explicit external-module/size design and worst-case transaction measurement. There are no unbounded curator/position loops and no current production caller to deny service.

## Correctness and security analysis

### 1. Full-precision arithmetic and bounds — PASS

- `quoteAtomic` (`AllocationMath.sol` lines 270–287) implements the required independent per-token conversion and floors only the final quotient. Decimal cancellation is algebraically exact. The largest possible power is `10^72` (240 bits), so every reachable `_pow10` call is below `2^256`; the multiplicative branch needs at most `10^36`.
- `_mulDivChecked` (lines 289–302) reconstructs the 512-bit high word with the same construction as pinned `FullMath`, rejects `prod1 >= denominator`, and then calls pinned `FullMath.mulDiv`. This rejects a final quotient of `2^256` or more without rejecting a representable result merely because its intermediate product exceeds 256 bits.
- `_checkedMul`/`_checkedAdd` (lines 304–312) fail closed. Reserve and timestamp subtractions are preceded by ordering/future guards (lines 187–192). The fixed five q values make their checked sum bounded by `5e18` before the required WAD equality check.
- `lambdaBoundsForRow` (lines 241–251) uses the exact integer identities `ceil(D/s)` and `floor(((Lmax+1)D-1)/s)`. The numerator is below `2^248`; `probe*q` is below `2^188`. `liquidityForLambda` (lines 253–267) exactly decomposes `s=base*D+remainder`, so `floor(s*lambda/D)=base*lambda+floor(remainder*lambda/D)` with no early floor. The row upper proves the final uint128 cast safe.
- Probe midpoint arithmetic is bounded by uint128. Lambda `hi-lo+1` and `lambda+1` remain below `2^248`, so neither binary-search midpoint nor next-unit verification can overflow uint256.

### 2. Pinned amount orientation, rounding, and monotonicity — PASS

`amountsForLiquidity` (lines 319–336) directly calls the pinned `TickMath` and `SqrtPriceMath` routines with `roundUp=true`. The pinned source (`SqrtPriceMath.sol` lines 180–210 and 227–253) implements required token inputs: amount0 uses nested round-up, and amount1 adds one whenever the exact product has a remainder. Below/at lower is token0-only, inside uses current price for both legs, and at/above upper is token1-only.

For fixed valid prices, both rounded amount functions are nondecreasing in liquidity: each is a composition of nondecreasing floor/ceiling operations. For fixed positive marks/scales, final-floor `quoteAtomic` is nondecreasing in its amount, and checked addition preserves that ordering. Consequently the probe predicate `value(L)<=cap` is monotone, and the greatest integer probe is proven by its next-unit boundary. The `uint128.max` guard correctly handles the terminal case without `probe+1` overflow.

Likewise every `L_i(lambda)` is nondecreasing. Once all rows are positive at `lambdaMin`, token totals and quote spend are nondecreasing in lambda while budget/reserve limits are fixed. Therefore feasibility is monotone on the finite domain, planner bisection is valid, and for an already feasible supplied plan, infeasibility at `lambda+1` proves infeasibility at every later integer lambda. This is a source-level proof, not an inference from sampled monotonicity tests.

### 3. O(K) verification and tamper resistance — PASS

`verifyPlan` (lines 80–109) performs fixed five-row work only. For each supplied probe it requires nonzero liquidity, positive value at most cap, and the next-unit violation unless at uint128.max. It recomputes the finite lambda domain, exact expected plan, amounts, quotes, totals, residuals, ranges, salts, tick, price, reserves, and source evidence. Whole-plan `abi.encode` hash equality includes every fixed-array leg and every additive plan field.

For any fixed validated request/context, this rejects zero/oversized/nonmaximal probes, nonmaximal predecessor plans, field/range/salt/lambda tampering, and source or reserve substitution. Net inventories are derived once at lines 132–133 and used for independently converted quote budget (lines 138–141), token residuals (lines 161–162), and feasibility (lines 167–175). Reserves cannot fund legs, gross/net quote evidence cannot diverge, and rounded-zero total spend is rejected. Unsupported decimals, zero marks/source, missing/stale/future marks, invalid reserves, and invalid q/domain values fail before acceptance (lines 178–200).

The fixed arrays in `EnsembleTypes.sol` lines 171–209 are statically sized; the public harness uses compiler-generated ABI decoding, and production code performs no manual calldata pointer traversal or variable-length allocation. Malformed ABI data fails in decoding rather than creating an unbounded loop. Typed allocation errors and pinned TickMath/SqrtPriceMath errors propagate; no error is converted into a successful plan.

### 4. Test quality and independent controls — PASS

The retained suite has 24 allocation tests with exact quote/lambda oracle vectors, direct pinned-source amount comparisons, boundary and one-sided cases, reserve/net-budget controls, mark/decimal rejection, whole-plan and probe tampers, and predecessor/next-unit maximality controls. Some builder assertions intentionally reuse public helpers to recompute evidence; this shared-helper blind spot was addressed here with new hardcoded exact vectors and a separate Python exact-integer implementation of tick prices, rounded amounts, quote conversion, both binary searches, and feasibility.

The independent Python model matched the public harness exactly for the new mixed-decimal, nonuniform-q, nonzero-reserve case, including the rounded plateau where `lambda-1` and `lambda` have identical token amounts but only `lambda` is maximal. It also matched a second full five-row plan in which every probe is uint128.max. These checks do not share the Solidity planner's bisection or liquidity implementation.

## New adversarial public-harness probes

Five temporary tests called the real `AllocationMathHarness` from the frozen `AllocationMath.t.sol` through a scratch-only Foundry configuration. Final result: **5/5 Success**, zero failures/skips. Final probe JSON SHA-256 before deletion:

```text
df9ea2334fe52dc7ca1af858c23a2a8e7ed1329557306ac1933736dd14c7deca
```

1. **Asymmetric full-precision boundary with benign and overflow controls.** With `x=2^200+123456789`, `mark=2^100+987654321`, base/quote/mark decimals `36/18/36`, the 301-bit intermediate produced the independently calculated 121-bit result `2037035976334486086270032787712369842`. A small same-path control returned `156500`. Replacing the mark with uint256.max made the exact quotient 277 bits and reverted `AllocationOverflow`.
2. **Direct terminal-probe and nonterminal controls.** At ticks `[0,1]`, exact lower price, decimals `36/36`, quote/mark decimals `36/36`, and marks 100, `computeProbe` returned uint128.max. Independently calculated amount0 at terminal liquidity was `17012842393499905558090402440558693`; amount1 was exactly zero at the lower boundary, and quote value was positive. Larger marks produced a nonterminal probe whose next unit exceeded cap; marks 1 produced `ZeroProbeValue`.
3. **Mixed-weight next-unit maximality and net-evidence tamper.** Nonuniform q, 6/18 token decimals, quote decimals 8, nonzero reserves, and a new source produced a valid verifier-accepted control with exact net quote budget `249999963585938`. The independent planner and harness both returned:

   ```text
   lambdaWad       1499998966647787957176141
   totalAmount0    499999401307
   totalAmount1    999999321098765432109876
   quoteSpend      149999846316336
   quoteResidual   100000117269602
   ```

   The predecessor was feasible but reverted `PlanNotMaximal`; the independent oracle showed `lambda+1` exceeds net token1 by one atom. Increasing gross available0 and reserved0 together preserved net0 but the unchanged plan still reverted `PlanMismatch`. A leg quote-value tamper also reverted `PlanMismatch`.
4. **Maximum row domain/full-precision terminal liquidity.** For `probe=q=1`, the independent upper bound `2^128*1e36-1` (248 bits) matched. Liquidity was 1 at `lambdaMin=1e36`, uint128.max at the upper, uint128.max-1 at `upper-1e36`, and `upper+1` reverted `AllocationOverflow`.
5. **Full plan with all five terminal probes.** A spacing-1/half-width-1 grid at tick 0 with 36-decimal tokens and marks `1e27` made every probe uint128.max. The independent five-row planner and harness matched exactly, and `verifyPlan` accepted the maximal plan while exercising the terminal-probe branch:

   ```text
   lambdaWad       14693679385
   totalAmount0    999999999981039885034860488042
   totalAmount1    999999999981039885034860488030
   quoteBudget     2000000000000000000000
   quoteSpend      1999999999962079770068
   quoteResidual   37920229932
   token0Residual  18960114965139511958
   token1Residual  18960114965139511970
   ```

All probe sources, scratch configuration, reports, and build artifacts were removed. No probe was retained in the repository.

## Executed verification

No Git, network/RPC, deployment, credential, publication, or submission operation was used. Commands ran separately from their required working directories.

- Final `forge test -vvv --json --offline` from `protocol/`: exit 0; **142/142 Success**, **142 unique identities**, zero failures/skips. Final report SHA-256: `720cc2440f0cc0f68c3ef12ff7f88c616c5476f794c90d89385134a50586330a`.
- Programmatic identity comparison exactly matched all 142 manifest identities: **all 140 prior identities preserved**, with exactly the two intended additions and no other addition/removal:
  - `test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual()`
  - `test_verifyBindsSourceIdentityAndReserveEvidence()`
- Suite counts: 2 toolchain, 26 direct-position integration, 10 occupancy integration, 14 scoring integration, 24 allocation, 11 scoring unit, 32 epoch lifecycle, 19 forecast validation, and 4 occupancy math.
- `python -m unittest tools.tests.test_math_fixture -v` from the workspace root: exit 0; **18/18 passed** under Python 3.14.9.
- `forge fmt --check src test` from `protocol/`: exit 0 both before final testing and after probe removal.
- `forge build --force --sizes --offline` from `protocol/`: exit 0; **88 files** compiled with Solc 0.8.26. Existing compiler/lint/mutability warnings and notes remain; this is not a warning-clean claim.
- Runtime sizes: `EnsembleHook` **24,411 B** (165 B margin), `AllocationMath` 16 B, test-only `AllocationMathHarness` 10,290 B, `EnsembleRouter` 6,893 B, and `EnsembleEpochController` 11,274 B.
- Toolchain observed: Forge `1.5.0-stable` (`1c57854462289b2e71ee7654cd6666217ed86ffd`), Solc 0.8.26, Cancun, via-IR, with the manifest-pinned v4-core sources.

Passing local synthetic arithmetic and harness tests establish only this exact math candidate's local quality/security acceptance. Real router-owned position execution, actual balances/settlement, deployment, economic performance, and submission remain separate unapproved gates.
