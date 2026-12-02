# HOOK-4C1 implementation receipt

## Status and scope

Local deterministic allocation-math candidate, exercised with the pinned Foundry/v4-core toolchain. This is not an independent specification/security/economic review, router or hook execution integration, deployment, publication, Hookathon submission, or submission-readiness claim.

Scope is limited to five-range geometry, pinned required-input amounts, common-quote conversion, exact probes, maximal-integer-lambda planning, and an O(K) execution-proof verifier. No router, hook, controller, existing library, existing test, configuration, dependency, documentation, or tool file was changed. No real atomic position execution was added; that remains HOOK-4C2 work.

## Implemented behavior

- `AllocationMath.expectedPositions` uses the existing `DirectPositionRegistry.fiveBinCuts`, `fiveBinTailBounds`, and `positionSalt` without reclamping, merging, deleting, or reshaping rows. It returns exactly five ordered half-open ranges with zero initial liquidity and salts bound to chain, pool, epoch, grid, router, and ordinal. Unsupported geometry retains the registry's typed revert.
- `amountsForLiquidity` calls pinned `TickMath.getSqrtPriceAtTick` and `SqrtPriceMath.getAmount0Delta/getAmount1Delta(uint160,uint160,uint128,bool)` with `roundUp=true`. Below lower is token0-only, at/above upper is token1-only, and the interior uses the current sqrt price directly. Exact lower and upper boundaries are tested.
- `quoteAtomic` implements `floor(x*mark*10^quoteDecimals/(10^baseDecimals*10^markDecimals))`. Powers of ten are cancelled before multiplication, pinned `FullMath.mulDiv` preserves a 512-bit intermediate where needed, and only the final quotient is floored. Final overflow reverts `AllocationOverflow`. Decimals above 36 and zero marks revert.
- `computeProbe` performs greatest-integer bisection over `[0,uint128.max]` with `CProbe=10^quoteDecimals`. It requires a nonzero result and positive rounded quote value. One-sided positive-value ranges are supported.
- `liquidityForLambda` computes the exact integer floor of `LProbe*lambda*q/1e36` using quotient/remainder decomposition, not an early-floor approximation. Row bounds implement `lambdaMin=ceil(D/(LProbe*q))` and `U=floor(((Lmax+1)*D-1)/(LProbe*q))` with `D=1e36` and `Lmax=2^128-1`.
- `computePlan` requires a feasible domain minimum and bisects the greatest feasible integer lambda in `[lambdaMin,min_i U_i]`. Feasibility requires five positive liquidities, both actual token budgets, reserves, positive quote spend, and quote budget. No homogeneity assumption or arbitrary lambda cap is used.
- `available0/1` are controlled gross balances. `reserved0/1` cannot fund legs. Token residuals are `available-reserved-A`; `quoteBudget=quote(available0)+quote(available1)` and `quoteResidual=quoteBudget-quoteSpend` exactly.
- `verifyPlan` is the transaction-time O(K) proof. For each of five supplied probes it checks positive value at most `CProbe` and, unless at `uint128.max`, that probe+1 exceeds `CProbe`. It recomputes the lambda domain, current plan, all ranges/salts/liquidities/amounts/quotes/totals/residuals/tick/price, and exact whole-plan equality. If lambda is below the domain upper, it also proves lambda+1 infeasible. It never calls `computeProbe` and never runs either planner binary search.
- Request/context validation requires five positive q weights summing WAD, nonzero domain/source identities, supported decimals, positive marks, nonzero `maxMarkAge`, `markTimestamp<=block.timestamp`, and age at most `maxMarkAge`. The oldest valid age boundary is tested.
- The public test harness exposes `computePlan` for offchain `eth_call`-style planning and `verifyPlan` for the O(K) proof, plus direct math/probe helpers used by the tests.

The probe loop is bounded by 128 iterations and the lambda loop by at most 256 iterations; verification has only fixed five-row loops.

## Strict RED/GREEN record

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp/protocol` with Forge `1.5.0-stable`, Solc `0.8.26`, Cancun, via-IR, and the existing pinned v4-core checkout. Logs are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook4c1/`.

| Slice | Behavioral RED evidence | GREEN evidence |
| --- | --- | --- |
| Geometry | `geometry-red.log`: missing `AllocationMath.sol` compile failure | `geometry-green.log`: exact ranges/salts and near-edge rejection |
| Pinned amount orientation | `amounts-red.log`: missing adapter | `amounts-green.log`: direct pinned-routine equality below/inside/above and at both boundaries |
| Quote conversion | `quote-red.log`: missing `quoteAtomic` | `quote-green.log`: independent Fraction vectors and decimal/mark rejection |
| Lambda formula/domain | `lambda-red.log`: missing lambda functions | `lambda-green.log`: canonical and exact-rational controls |
| Probe/maximality | `probe-red.log`: missing `computeProbe` | `probe-green.log`, `monotonicity-green.log`: final-unit maximality, one-sided rows, zero failures, sampled monotonicity |
| Full compute/verify | `compute-verify-red.log`: missing planner/verifier | `compute-verify-green.log`: exact evidence and predecessor nonmaximality |
| Whole-plan tamper | `tamper-mutation-red.log`: removing whole-plan equality allowed a mutated leg | `tamper-green.log`: field/salt/range/lambda tamper reverts |
| Probe tamper | `probe-tamper-mutation-red.log`: removing final-unit proof changed the error to `PlanMismatch` | `probe-tamper-green.log`: zero/oversized/nonmaximal probes revert with typed errors |
| Token/reserve budgets | `budget-mutation-red.log`: removing the token precheck caused arithmetic underflow | `budget-green.log`, `reserves-green.log`: token0/token1/reserve/quote evidence and exact residuals |
| Mark admission | `marks-mutation-red.log`: removing the future guard caused arithmetic underflow | `full-final.log`: missing/stale/future/incompatible values fail closed |
| Zero rounded spend | `zero-spend-mutation-red.log`: removing `R>0` allowed planning past an infeasible minimum | `full-final.log`: minimum infeasibility retained |
| Final quote overflow | `quote-overflow-red.log`: raw final overflow was a panic | `quote-overflow-green.log`: typed `AllocationOverflow`, prior full-precision vector unchanged |

Mutation probes were immediately restored. Two fixture assumptions were corrected without weakening production checks: a valid planner fixture needs positive quote spend at `lambdaMin`, and exact token inventory does not by itself make `lambdaMin` maximal because pinned amount rounding has plateaus.

## Independent exact-rational and protocol vectors

Python `Fraction` oracle output is retained in `quote-oracle.log` and `lambda-oracle.log`; expected values were generated independently before the Solidity assertions.

### Quote vectors

| `(x,baseDecimals,quoteDecimals,mark,markDecimals)` | Exact expected floor |
| --- | ---: |
| `(1234567,6,18,2000000000,9)` | `2469134000000000000` |
| `(1234567890123456789,18,6,2000000000,9)` | `2469135` |
| `(19,2,1,19,1)` | `3` |
| `(1,0,0,1,1)` | `0` |
| `(2^150,36,36,2^120,36)` | `1897137590064188545819787018382342682267975428` |

The last vector overflows a 256-bit intermediate product but has a representable final result. Separate `uint256.max` cases prove typed final-overflow rejection.

### Lambda vectors

- Canonical control: `LProbe=100`, `q=200000000000000000`, `lambda=1000000000000000000` gives `L=20`.
- Rounding control: `LProbe=101`, `q=333333333333333333`, `lambda=999999999999999999` gives `L=33`.
- Maximum control: `LProbe=uint128.max`, `q=lambda=1e18` gives `L=uint128.max`.
- Minimum control: `LProbe=q=1` gives `L(1e36-1)=0` and `L(1e36)=1`.
- For `LProbe=100`, `q=2e17`: `lambdaMin=50000000000000000`, `lambdaUpper=17014118346046923173168730371588410572799999999999999999`, and `L(lambdaUpper)=uint128.max`.
- For `LProbe=uint128.max`, `q=1e18`: `lambdaMin=1`, `lambdaUpper=1e18`.

### Geometry and full-plan evidence

Default synthetic geometry (`openingTick=-120`, spacing 60, half-width 120) produces:

```text
[-887220,-480) [-480,-240) [-240,0) [0,240) [240,887220)
```

`openingTick=-121` exercises mathematical negative floor and produces cuts `[-540,-300,-60,180]`.

For the retained full-plan synthetic request (18/18 decimals, quote decimals 6, both marks `1e21` at mark decimals 9), actual planner evidence includes:

```text
probes = [1024289, 84850571, 83586214, 83838499, 1012071]
lambdaWad = 1997603722212554414195165662442553026746731
totalAmount0 = 1000000000000000000000000000000
totalAmount1 = 997603261039200151269941927385
quoteBudget = 2000000000000000000000000000000
quoteSpend = 1997603261039200151269941927385
quoteResidual = 2396738960799848730058072615
token0Residual = 0
token1Residual = 2396738960799848730058072615
applicationTick = -120
```

Additional tests cover mixed 6/18 token decimals, one-sided ranges, zero probe/value, exact inventory, reserves, midpoint/final-unit maximality, stale/future/missing marks, invalid q/domain, and plan/probe/lambda tampering.

## Final tests and gas

Final focused command: `forge test --match-contract AllocationMathTest -vvv` (`focused-final.log`): **22 passed, 0 failed, 0 skipped**.

Final full command from `protocol/`: `forge test -vvv` (`full-final.log`): **140 passed, 0 failed, 0 skipped across nine suites**. Programmatic parsing found **140 unique PASS identities**. The pre-existing 118 identities remain and 22 allocation identities were added.

| Suite | Passed |
| --- | ---: |
| `AllocationMathTest` | 22 |
| `EnsembleScoringTest` | 11 |
| `ScoringLifecycleTest` | 14 |
| `EpochLifecycleTest` | 32 |
| `DirectPositionLifecycleTest` | 26 |
| `ForecastValidationTest` | 19 |
| `OccupancyLifecycleTest` | 10 |
| `OccupancyMathTest` | 4 |
| `ToolchainTest` | 2 |

New-test gas from the final full run (local harness execution, not production gas ceilings):

| Test | Gas |
| --- | ---: |
| `test_amountAdapterUsesPinnedOrientationAtExactBoundaries` | 26,159 |
| `test_computePlanBuildsExactEvidenceAndVerifyAcceptsOnlyMaximalPlan` | 9,944,071 |
| `test_computePlanIsMaximalWithExactInventory` | 19,285,166 |
| `test_computePlanRejectsInvalidWeightsAndDomain` | 95,962 |
| `test_computePlanRejectsMissingStaleFutureAndIncompatibleMarks` | 143,885 |
| `test_computePlanRejectsZeroRoundedSpendAtLambdaMinimum` | 2,752,459 |
| `test_computePlanSubtractsExactReservesFromTokenResiduals` | 9,577,879 |
| `test_computePlanSupportsMixed6And18TokenDecimals` | 9,614,995 |
| `test_geometryRejectsUnsupportedNearEdgeGrid` | 18,588 |
| `test_geometryUsesExactFiveRangesOrderedSaltsAndZeroLiquidity` | 53,339 |
| `test_lambdaDomainRejectsZeroProbeOrWeight` | 10,500 |
| `test_lambdaFormulaAndFiniteDomainMatchFractionOracle` | 17,877 |
| `test_lambdaRejectsAboveFiniteRowUpper` | 10,803 |
| `test_pinnedAmountsAndQuoteValueAreMonotoneAtSampledLiquidity` | 61,906 |
| `test_probeIsGreatestIntegerWithPositiveValueAndOneSidedSupport` | 1,666,323 |
| `test_probeRejectsZeroLiquidityResultAndZeroRoundedValue` | 1,170,486 |
| `test_quoteAtomicMatchesFractionOracleWithOneFinalFloor` | 13,485 |
| `test_quoteAtomicRejectsFinalOverflow` | 11,543 |
| `test_quoteAtomicRejectsUnsupportedDecimalsAndZeroMark` | 13,742 |
| `test_verifyRejectsTokenBudgetReserveAndQuoteEvidenceFailures` | 12,809,337 |
| `test_verifyRejectsWholePlanFieldSaltRangeAndLambdaTamper` | 10,228,236 |
| `test_verifyRejectsZeroOversizedAndNonmaximalProbeTamper` | 9,589,756 |

From the workspace root, `python -m unittest tools.tests.test_math_fixture -v` returned **18 passed** (`python-final.log`). `python -m tools.math_fixture` also completed; canonical fixture SHA-256 remains `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`.

## Formatting, build, and runtime sizes

- `forge fmt --check src/libraries/AllocationMath.sol src/types/EnsembleTypes.sol test/unit/AllocationMath.t.sol`: pass.
- `forge build --sizes --force`: pass; **88 files** compiled with Solc `0.8.26` (`build-sizes-final.log`). Existing lint warnings/notes and test mutability warnings remain; this is not a warning-clean claim.
- `AllocationMath` internal library: **16 runtime B**, 44 initcode B.
- Test-only `AllocationMathHarness`: **10,288 runtime B**, 10,314 initcode B.
- `EnsembleHook`: **24,411 runtime B**, 27,081 initcode B, **165 runtime margin B**. It is unchanged because no hook consumer was added.
- `EnsembleRouter`: 6,893 runtime B; `EnsembleEpochController`: 11,274 runtime B; `EnsembleScoring`: 3,348 runtime B.

## Files and final SHA-256

Created:

- `protocol/src/libraries/AllocationMath.sol`
- `protocol/test/unit/AllocationMath.t.sol`
- `verification/HOOK-4C1-IMPLEMENTATION.md`

Modified additively:

- `protocol/src/types/EnsembleTypes.sol` — allocation request/context/leg/plan types only; no existing type changed.

```text
e84e84139f990dd9b4dfd26bad848ba35faaaae9727c0d9bc464f8a15a9292e0  protocol/src/libraries/AllocationMath.sol
61723f15b3e0dec8801683f4badb6d25dcaf912d052fa165c6cae7ea3f3d075e  protocol/src/types/EnsembleTypes.sol
377fec79240b3f601418e5c8e799a648db472b6ee942869627c9d3d91e24ce68  protocol/test/unit/AllocationMath.t.sol
3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93  research/integrator/math-fixture.json
```

No Git operation, network/RPC call, deployment, credential use, publication, or submission was performed. Files are left uncommitted.
