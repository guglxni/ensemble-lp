---
document: ensemble-lp-allocation
version: 0.1.0
state: proposed deterministic candidate algorithm; no v4 implementation or empirical benefit
---

# From occupancy forecasts to real v4 positions

## 1. Problem before the formula

The accepted forecasts tell us *how Alice and Bob expect pool-price time to distribute*. They do **not** contain a fee model, volume projection or optimal LP return formula. The design still needs one deterministic function that can take Alice's changed 50% centre forecast and visibly change one shared position surface under the same capital/cost policy.

Without this definition, “capital follows calibrated forecasts” is only a UI promise. A bespoke optimizer, arbitrary keeper range choice or emulator output would break the producer/consumer contract. The algorithm below therefore favors a reproducible narrow candidate surface over hidden sophisticated optimization. Return improvement is a separate hypothesis, not the optimizer's definition or proof.

## 2. Frozen v0 geometry, identity and admission

The five-bin position target is a proposed v0 rule, frozen in `gridHash/configHash` before COMMIT; it does not assert an executed or optimal rebalance. Let `s=tickSpacing>0`, `m>0`, `h=m*s`, `ref=floorToSpacing(openingReferenceTick,s)` with mathematical floor (including negative ticks), and `MIN/MAX=TickMath.MIN_TICK/MAX_TICK`. Align only the tails inward using `ceilToSpacing(MIN,s)` and `floorToSpacing(MAX,s)`; every cut must be spacing-aligned. Exact half-open `[lower,upper)` ranges:

```text
bin 0 [ceilToSpacing(MIN,s), ref-3h)
bin 1 [ref-3h, ref-h)
bin 2 [ref-h, ref+h)
bin 3 [ref+h, ref+3h)
bin 4 [ref+3h, floorToSpacing(MAX,s))
```

The final aligned upper is exclusive; no boundary point is duplicated. Require each position `MIN<=lower<upper<=MAX` and both endpoints divisible by s; inner endpoints remain exactly `ref±h/ref±3h`. No outward move, implicit reclamp, merge, row deletion or q reassignment. Any unsupported/empty range makes the whole apply `ALLOCATION_INFEASIBLE` without state change.

`qWad_i` is a discrete positive target weight only, exactly five elements summing WAD. D0 is `a_i=qWad_i/WAD` **reference capital value**; never infer token atoms or v4 liquidity from q. Use `POSITION_DOMAIN=keccak256(abi.encode("ensemblelp.v0.position"))`, explicitly encoded string plus one immutable protocol/config version; for `i=0..4`, `salt_i=keccak256(abi.encode(POSITION_DOMAIN,chainId,poolId,epoch,gridHash,routerAddress,uint8(i)))`. Reject duplicate `(routerAddress,lower,upper,salt)` even across epochs. let `positionRows0To4` be the exact ordered `(poolId,lower,upper,salt,L_i)` rows for this allocation. `activePositionSetHash=keccak256(abi.encode(block.chainid,poolId,routerAddress,positionRows0To4))`; every row and its ordinal are included in that order. `gridHash` already commits the exact five aligned ranges and pre-COMMIT config. Recompute and reject if the active set differs from expected ordered ranges, including liquidity, chain/pool/router identity. The exact identity/salts remain as defined in §2; no PositionManager/NFT alias or custom EVM-lane assumption is used. Direct router-owned v4 core only, static fee, K<=5, minimal afterSwap, no PositionManager, custom accounting or return deltas, rho=0 remain mandatory.

## 3. QuoteAtomic, inventory and exact probe

Record actual PoolKey/PoolId/chain, application tick and sqrtPriceX96, token decimals, common quote identity/decimals, positive contemporaneous marks for both tokens with markScale, and config/source identity. Marks are not fabricated constants. For each token atomic amount x, use checked full precision and floor only the final common-quote conversion:

```text
quoteAtomic(x,baseDecimals,quoteDecimals,markBaseInQuote)
  = floor(x * markBaseInQuote * 10^quoteDecimals /
          (10^baseDecimals * markScale))
```

Convert each token independently, then sum only quoteAtomic units; raw heterogeneous token atoms are never added. Missing/stale/nonpositive/incompatible marks, decimals or scale mean `ALLOCATION_INFEASIBLE`, never zero. No valuation mark gates the separate technical exit.

The future adapter semantic operation is named `IPinnedV4AmountAdapter.amountsForLiquidityAtSqrtPrice(poolKey,lower,upper,sqrtPriceX96,L) -> (amount0Atomic,amount1Atomic)`. **This name is not an existing ABI/signature.** Before implementation, map it to the selected pinned v4 standard amount routine, read/license the source, and test both sides, in-range, boundaries and rounding. No hand-copied/guessed math, SDK/PositionManager route or unrelated API substitutes.

Set `CProbeAtomic=10^quoteDecimals` (one whole common quote token). Per range use deterministic integer binary search for greatest `LProbe_i` in `[1,type(uint128).max] such that the sum of separately `quoteAtomic`-converted actual amount0/amount1 is `<=CProbeAtomic`. Require `LProbe_i>0` and positive rounded total probe value; otherwise the entire application is infeasible. One-sided token amounts are valid only when total quote value is positive. `uint128` is the proposed search domain, not a deployed ABI claim.

The funding/rebalance ledger and this exit ledger are distinct. Never treat `PositionReductionOut`, `PositionFeePay`, or current in-flight claims as free cash in the allocation fit; never use marked value alone to fund token-atomic outputs.

## 4. Integer target liquidity and maximal feasible scale

For nonnegative integer `lambdaWad` and five positive WAD q targets:

```text
L_i(lambdaWad)=floor(LProbe_i * lambdaWad * qWad_i / 1e36)
A0=sum(amount0_i(L_i)); A1=sum(amount1_i(L_i))
R=sum(quoteAtomic(amount0_i)+quoteAtomic(amount1_i))
```

Compute the checked full-precision quotient. Feasible iff all `L_i>=1`, actual `A0/A1` fit their net token budgets, `R<=B_quote=quoteAtomic(available0)+quoteAtomic(available1)`, and reserve/obligation/settlement guards pass. A rounded-zero quote value is not valid zero-cost allocation.

For an accepted actual allocation fit, all five `qWad_i` are positive target weights. Define checked fixed-point domain `D=10^36`, `Lmax=2^128-1`, and `lambdaMin=max_i ceil(D/(LProbe_i*qWad_i))`. Define each row's safe integer upper bound `U_i=floor(((Lmax+1)*D-1)/(LProbe_i*qWad_i))`; `lambdaDomainUpper=min_i U_i`. This ensures `L_i(lambda)=floor(LProbe_i*lambda*qWad_i/D)` stays ≤Lmax for all five rows. If checked products/divisions overflow, if `lambdaDomainUpper<lambdaMin`, or `lambdaMin` fails any actual per-token / quoteAtomic budget, return `ALLOCATION_INFEASIBLE`. Otherwise use discrete integer bisection over `[lambdaMin,lambdaDomainUpper]`: `mid=lo+ceil((hi-lo)/2)`; if actual-source `feasible(mid)`, set `lo=mid`, else set `hi=mid-1`, until equal. Feasibility requires all five `L_i>=1`, both measured actual token totals within their exact net token budgets, total quoteAtomic spend within net measured quote budget, and all reserve/obligation/settlement guards. This result is maximal only in integer lambda units in this finite domain, not a continuous optimum or a choice over q. It may be used only if the exact pinned adapter's amount/budget feasibility is proven monotone on the finite domain; otherwise reject as unsupported/infeasible. No unverified amount-scaling homogeneity, probe-derived budget upper, arbitrary large search cap, or assumed ABI is allowed. Planned numeric control with `LProbe_i=100`, `qWad_i=2e17`, `lambdaWad=10^18` computes `L_i=20` by the formula; token amounts must still come from the selected pinned routine. All actual outputs are planned, unexecuted.


Report ordered `(i,lower,upper,salt,LProbe_i,L_i,amount0_i,amount1_i,quoteAtomic_i)`, lambdaWad, A0/A1, R, B_quote, exact unused-token/quote residuals, liabilities/reserves and source identities. Overflow, unsupported scale, zero probe, positive q with `L_i=0`, budget/claim failure or unresolved attribution is infeasible: no q reshape/merge, position mutation or observation origin. Only a whole preconfigured prior position set may remain untouched as no-application, not successful fit/fallback. No execution, measured gas, performance or optimality claim. Planned tests are future work.
## 5. Worked candidate values, not token/profit claims

Use the retained synthetic q example: the aggregate centre target changes `0.30 -> 0.35` while q remains a target-weight vector. This is not an amount, actual position or return. A later allocator must show the exact `lambdaWad`, all five actual `L_i`, per-token amounts, common-quote `quoteAtomic` spend and residuals from §4.

## 6. Limits, fallback and future gates

Static-fee direct core/router positions, normal v4 liquidity arithmetic, K<=5, minimal afterSwap, no PositionManager, no custom accounting and rho=0 are the nonoptional v0 design. No swap/conversion is hidden inside the fit. If marks, geometry, any positive row, exact pinned amount/fee attribution, balances or bounds fail, return `ALLOCATION_INFEASIBLE` and do not apply q or start observation; only a separately preconfigured whole prior position set can remain untouched, not be retroactively fit. Any implementation-specific `reduceAndCollect` or fee calculation must be an adapter mapped to the exact selected pinned v4 APIs and proven with source-specific integration tests; no ABI is asserted here. Actual fee/claim feasibility, worst-case gas at K=5, exact dependency/license/compiler profile and local PoolManager behavior are pre-build gates before user funds. No performance, optimality, availability or deployed-safety claim is made.

## 7. Planned numerical and protocol tests

Planned only: negative/positive ticks, TickMath endpoints, inward tail alignment, nonempty/increasing aligned ranges, domain-separated ordered salts, cross-epoch duplicate keys, all five q-positive rows, minimum λ, max-liquidity bound, integer midpoint/final maximality, token0/token1 amount orientation, both decimal scales, quoteAtomic floor, zero probe, zero rounded quote value, overflow, one-sided ranges, exact inventory/reserves, residuals and allocation rollback. Validate `IPinnedV4AmountAdapter.amountsForLiquidityAtSqrtPrice` and every position fee/reduce/collect result against the selected pinned sources before integration claims. These checks are future work, not executed results.


