// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {SqrtPriceMath} from "v4-core/src/libraries/SqrtPriceMath.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {AllocationMath} from "../../src/libraries/AllocationMath.sol";
import {
    AllocationContext,
    AllocationRequest,
    AllocationPlan,
    PlannedPosition,
    POSITION_DOMAIN
} from "../../src/types/EnsembleTypes.sol";

contract AllocationMathHarness {
    function expectedPositions(AllocationContext memory context) external pure returns (PlannedPosition[5] memory) {
        return AllocationMath.expectedPositions(context);
    }

    function amountsForLiquidity(int24 lower, int24 upper, uint160 sqrtPriceX96, uint128 liquidity)
        external
        pure
        returns (uint256 amount0, uint256 amount1)
    {
        return AllocationMath.amountsForLiquidity(lower, upper, sqrtPriceX96, liquidity);
    }

    function quoteAtomic(
        uint256 x,
        uint8 baseDecimals,
        uint8 quoteDecimals,
        uint256 markBaseInQuote,
        uint8 markDecimals
    ) external pure returns (uint256) {
        return AllocationMath.quoteAtomic(x, baseDecimals, quoteDecimals, markBaseInQuote, markDecimals);
    }

    function liquidityForLambda(uint128 probeLiquidity, uint256 qWad, uint256 lambdaWad)
        external
        pure
        returns (uint128)
    {
        return AllocationMath.liquidityForLambda(probeLiquidity, qWad, lambdaWad);
    }

    function lambdaBoundsForRow(uint128 probeLiquidity, uint256 qWad)
        external
        pure
        returns (uint256 lambdaMin, uint256 lambdaUpper)
    {
        return AllocationMath.lambdaBoundsForRow(probeLiquidity, qWad);
    }

    function computeProbe(AllocationRequest memory request, AllocationContext memory context, int24 lower, int24 upper)
        external
        pure
        returns (uint128)
    {
        return AllocationMath.computeProbe(request, context, lower, upper);
    }

    function computePlan(AllocationRequest memory request, AllocationContext memory context)
        external
        view
        returns (AllocationPlan memory)
    {
        return AllocationMath.computePlan(request, context);
    }

    function previewPlanAtLambda(
        AllocationRequest memory request,
        AllocationContext memory context,
        uint128[5] memory probes,
        uint256 lambdaWad
    ) external view returns (AllocationPlan memory) {
        return AllocationMath.previewPlanAtLambda(request, context, probes, lambdaWad);
    }

    function verifyPlan(AllocationRequest memory request, AllocationContext memory context, AllocationPlan memory plan)
        external
        view
    {
        AllocationMath.verifyPlan(request, context, plan);
    }
}

contract AllocationMathTest is Test {
    bytes32 internal constant POOL_ID = bytes32(uint256(0x1111));
    bytes32 internal constant GRID_HASH = bytes32(uint256(0x2222));
    address internal constant ROUTER = address(0x1002);

    AllocationMathHarness internal harness;

    function setUp() public {
        vm.warp(1000);
        harness = new AllocationMathHarness();
    }

    function test_geometryUsesExactFiveRangesOrderedSaltsAndZeroLiquidity() public {
        AllocationContext memory context = _context();
        PlannedPosition[5] memory rows = harness.expectedPositions(context);
        int24[5] memory lowers = [int24(-887220), -480, -240, 0, 240];
        int24[5] memory uppers = [int24(-480), -240, 0, 240, 887220];

        for (uint8 i; i < 5; ++i) {
            assertEq(rows[i].lower, lowers[i]);
            assertEq(rows[i].upper, uppers[i]);
            assertEq(rows[i].liquidity, 0);
            assertEq(
                rows[i].salt,
                keccak256(abi.encode(POSITION_DOMAIN, context.chainId, POOL_ID, uint64(7), GRID_HASH, ROUTER, i))
            );
        }

        context.openingTick = -121;
        rows = harness.expectedPositions(context);
        assertEq(rows[0].upper, -540);
        assertEq(rows[1].lower, -540);
        assertEq(rows[1].upper, -300);
        assertEq(rows[2].lower, -300);
        assertEq(rows[2].upper, -60);
        assertEq(rows[3].lower, -60);
        assertEq(rows[3].upper, 180);
        assertEq(rows[4].lower, 180);
    }

    function test_geometryRejectsUnsupportedNearEdgeGrid() public {
        AllocationContext memory context = _context();
        context.openingTick = TickMath.MAX_TICK;
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        harness.expectedPositions(context);
    }

    function test_amountAdapterUsesPinnedOrientationAtExactBoundaries() public {
        int24 lower = -120;
        int24 upper = 120;
        uint128 liquidity = 1e18;
        uint160 sqrtLower = TickMath.getSqrtPriceAtTick(lower);
        uint160 sqrtUpper = TickMath.getSqrtPriceAtTick(upper);
        uint160 sqrtInside = TickMath.getSqrtPriceAtTick(0);

        (uint256 amount0, uint256 amount1) =
            harness.amountsForLiquidity(lower, upper, TickMath.getSqrtPriceAtTick(-121), liquidity);
        assertEq(amount0, SqrtPriceMath.getAmount0Delta(sqrtLower, sqrtUpper, liquidity, true));
        assertEq(amount1, 0);

        (amount0, amount1) = harness.amountsForLiquidity(lower, upper, sqrtLower, liquidity);
        assertEq(amount0, SqrtPriceMath.getAmount0Delta(sqrtLower, sqrtUpper, liquidity, true));
        assertEq(amount1, 0);

        (amount0, amount1) = harness.amountsForLiquidity(lower, upper, sqrtInside, liquidity);
        assertEq(amount0, SqrtPriceMath.getAmount0Delta(sqrtInside, sqrtUpper, liquidity, true));
        assertEq(amount1, SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtInside, liquidity, true));
        assertGt(amount0, 0);
        assertGt(amount1, 0);

        (amount0, amount1) = harness.amountsForLiquidity(lower, upper, sqrtUpper, liquidity);
        assertEq(amount0, 0);
        assertEq(amount1, SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtUpper, liquidity, true));

        (amount0, amount1) = harness.amountsForLiquidity(lower, upper, TickMath.getSqrtPriceAtTick(121), liquidity);
        assertEq(amount0, 0);
        assertEq(amount1, SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtUpper, liquidity, true));
    }

    function test_quoteAtomicMatchesFractionOracleWithOneFinalFloor() public {
        assertEq(harness.quoteAtomic(1_234_567, 6, 18, 2_000_000_000, 9), 2_469_134_000_000_000_000);
        assertEq(harness.quoteAtomic(1_234_567_890_123_456_789, 18, 6, 2_000_000_000, 9), 2_469_135);
        assertEq(harness.quoteAtomic(19, 2, 1, 19, 1), 3);
        assertEq(harness.quoteAtomic(1, 0, 0, 1, 1), 0);
        assertEq(
            harness.quoteAtomic(uint256(1) << 150, 36, 36, uint256(1) << 120, 36),
            1_897_137_590_064_188_545_819_787_018_382_342_682_267_975_428
        );
    }

    function test_quoteAtomicRejectsUnsupportedDecimalsAndZeroMark() public {
        vm.expectRevert(AllocationMath.UnsupportedDecimals.selector);
        harness.quoteAtomic(1, 37, 6, 1, 0);
        vm.expectRevert(AllocationMath.UnsupportedDecimals.selector);
        harness.quoteAtomic(1, 6, 37, 1, 0);
        vm.expectRevert(AllocationMath.UnsupportedDecimals.selector);
        harness.quoteAtomic(1, 6, 6, 1, 37);
        vm.expectRevert(AllocationMath.InvalidMark.selector);
        harness.quoteAtomic(1, 6, 6, 0, 0);
    }

    function test_lambdaFormulaAndFiniteDomainMatchFractionOracle() public {
        assertEq(harness.liquidityForLambda(100, 2e17, 1e18), 20);
        assertEq(harness.liquidityForLambda(101, 333_333_333_333_333_333, 999_999_999_999_999_999), 33);
        assertEq(harness.liquidityForLambda(type(uint128).max, 1e18, 1e18), type(uint128).max);
        assertEq(harness.liquidityForLambda(1, 1, 1e36 - 1), 0);
        assertEq(harness.liquidityForLambda(1, 1, 1e36), 1);

        (uint256 lambdaMin, uint256 lambdaUpper) = harness.lambdaBoundsForRow(100, 2e17);
        assertEq(lambdaMin, 50_000_000_000_000_000);
        assertEq(lambdaUpper, 17_014_118_346_046_923_173_168_730_371_588_410_572_799_999_999_999_999_999);
        assertEq(harness.liquidityForLambda(100, 2e17, lambdaUpper), type(uint128).max);

        (lambdaMin, lambdaUpper) = harness.lambdaBoundsForRow(type(uint128).max, 1e18);
        assertEq(lambdaMin, 1);
        assertEq(lambdaUpper, 1e18);
    }

    function test_lambdaDomainRejectsZeroProbeOrWeight() public {
        vm.expectRevert(AllocationMath.InvalidLambdaDomain.selector);
        harness.lambdaBoundsForRow(0, 2e17);
        vm.expectRevert(AllocationMath.InvalidLambdaDomain.selector);
        harness.lambdaBoundsForRow(100, 0);
    }

    function test_probeIsGreatestIntegerWithPositiveValueAndOneSidedSupport() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        uint128 probe = harness.computeProbe(request, context, -120, 120);
        assertGt(probe, 0);
        uint256 value = _quotePair(request, context, -120, 120, probe);
        assertGt(value, 0);
        assertLe(value, 1e6);
        assertGt(_quotePair(request, context, -120, 120, probe + 1), 1e6);

        uint128 token0Only = harness.computeProbe(request, context, 120, 240);
        (uint256 amount0, uint256 amount1) = harness.amountsForLiquidity(120, 240, context.sqrtPriceX96, token0Only);
        assertGt(amount0, 0);
        assertEq(amount1, 0);
        assertGt(_quotePair(request, context, 120, 240, token0Only), 0);

        uint128 token1Only = harness.computeProbe(request, context, -240, -120);
        (amount0, amount1) = harness.amountsForLiquidity(-240, -120, context.sqrtPriceX96, token1Only);
        assertEq(amount0, 0);
        assertGt(amount1, 0);
        assertGt(_quotePair(request, context, -240, -120, token1Only), 0);
    }

    function test_probeRejectsZeroLiquidityResultAndZeroRoundedValue() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        request.quoteDecimals = 0;
        request.markDecimals = 0;
        request.mark0 = 2;
        request.mark1 = 2;
        context.token0Decimals = 0;
        context.token1Decimals = 0;
        vm.expectRevert(AllocationMath.ZeroProbe.selector);
        harness.computeProbe(request, context, -120, 120);

        request.mark0 = 1;
        request.mark1 = 1;
        request.markDecimals = 36;
        context.token0Decimals = 36;
        context.token1Decimals = 36;
        vm.expectRevert(AllocationMath.ZeroProbeValue.selector);
        harness.computeProbe(request, context, -120, 120);
    }

    function test_pinnedAmountsAndQuoteValueAreMonotoneAtSampledLiquidity() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        uint128[5] memory samples = [uint128(1), 1_000, 1_000_000, 1_000_000_000_000, 1_000_000_000_000_000_000];
        uint256 previous0;
        uint256 previous1;
        uint256 previousQuote;
        for (uint256 i; i < 5; ++i) {
            (uint256 amount0, uint256 amount1) =
                harness.amountsForLiquidity(-120, 120, context.sqrtPriceX96, samples[i]);
            uint256 quoted = _quotePair(request, context, -120, 120, samples[i]);
            assertGe(amount0, previous0);
            assertGe(amount1, previous1);
            assertGe(quoted, previousQuote);
            previous0 = amount0;
            previous1 = amount1;
            previousQuote = quoted;
        }
    }

    function test_computePlanBuildsExactEvidenceAndVerifyAcceptsOnlyMaximalPlan() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        AllocationPlan memory plan = harness.computePlan(request, context);
        PlannedPosition[5] memory expectedPositions = harness.expectedPositions(context);
        uint128[5] memory probes;
        uint256 total0;
        uint256 total1;
        uint256 totalQuote;

        assertGt(plan.lambdaWad, 1);
        assertEq(plan.quoteBudget, 2e30);
        assertEq(plan.sqrtPriceX96, context.sqrtPriceX96);
        assertEq(plan.applicationTick, -120);
        for (uint256 i; i < 5; ++i) {
            probes[i] = plan.legs[i].probeLiquidity;
            assertEq(plan.legs[i].position.salt, expectedPositions[i].salt);
            assertEq(plan.legs[i].position.lower, expectedPositions[i].lower);
            assertEq(plan.legs[i].position.upper, expectedPositions[i].upper);
            assertEq(
                plan.legs[i].position.liquidity, harness.liquidityForLambda(probes[i], request.qWad[i], plan.lambdaWad)
            );
            assertGt(plan.legs[i].position.liquidity, 0);
            assertGt(plan.legs[i].probeLiquidity, 0);
            (uint256 expected0, uint256 expected1) = harness.amountsForLiquidity(
                expectedPositions[i].lower,
                expectedPositions[i].upper,
                context.sqrtPriceX96,
                plan.legs[i].position.liquidity
            );
            assertEq(plan.legs[i].amount0, expected0);
            assertEq(plan.legs[i].amount1, expected1);
            assertEq(
                plan.legs[i].quoteValue,
                _quotePair(
                    request,
                    context,
                    expectedPositions[i].lower,
                    expectedPositions[i].upper,
                    plan.legs[i].position.liquidity
                )
            );
            total0 += expected0;
            total1 += expected1;
            totalQuote += plan.legs[i].quoteValue;
        }
        assertEq(plan.totalAmount0, total0);
        assertEq(plan.totalAmount1, total1);
        assertEq(plan.quoteSpend, totalQuote);
        assertGt(plan.quoteSpend, 0);
        assertLe(plan.quoteSpend, plan.quoteBudget);
        assertEq(plan.quoteResidual, plan.quoteBudget - plan.quoteSpend);
        assertEq(plan.token0Residual, request.available0 - total0);
        assertEq(plan.token1Residual, request.available1 - total1);
        harness.verifyPlan(request, context, plan);

        AllocationPlan memory predecessor = harness.previewPlanAtLambda(request, context, probes, plan.lambdaWad - 1);
        vm.expectRevert(AllocationMath.PlanNotMaximal.selector);
        harness.verifyPlan(request, context, predecessor);
    }

    function test_verifyBindsSourceIdentityAndReserveEvidence() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        request.reserved0 = 7e27;
        request.reserved1 = 11e27;
        AllocationPlan memory plan = harness.computePlan(request, context);
        assertEq(plan.reserved0, request.reserved0);
        assertEq(plan.reserved1, request.reserved1);
        assertEq(plan.sourceIdentity, request.sourceIdentity);
        harness.verifyPlan(request, context, plan);

        AllocationPlan memory tampered = _copyPlan(plan);
        tampered.reserved0 += 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.reserved1 += 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.sourceIdentity = bytes32(uint256(0x4444));
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        AllocationRequest memory changedSource = _copyRequest(request);
        changedSource.sourceIdentity = bytes32(uint256(0x4444));
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(changedSource, context, plan);
    }

    function test_verifyRejectsWholePlanFieldSaltRangeAndLambdaTamper() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        AllocationPlan memory plan = harness.computePlan(request, context);
        AllocationPlan memory tampered = _copyPlan(plan);

        tampered.legs[0].amount0 += 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.legs[0].position.salt = bytes32(uint256(tampered.legs[0].position.salt) ^ 1);
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.legs[0].position.lower += 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.lambdaWad /= 2;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.quoteResidual += 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.sqrtPriceX96 ^= 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);
    }

    function test_verifyRejectsZeroOversizedAndNonmaximalProbeTamper() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        AllocationPlan memory plan = harness.computePlan(request, context);
        AllocationPlan memory tampered = _copyPlan(plan);

        tampered.legs[0].probeLiquidity = 0;
        vm.expectRevert(AllocationMath.InvalidProbe.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.legs[0].probeLiquidity += 1;
        vm.expectRevert(AllocationMath.InvalidProbe.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.legs[0].probeLiquidity -= 1;
        vm.expectRevert(AllocationMath.ProbeNotMaximal.selector);
        harness.verifyPlan(request, context, tampered);
    }

    function test_verifyRejectsTokenBudgetReserveAndQuoteEvidenceFailures() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        AllocationPlan memory plan = harness.computePlan(request, context);

        AllocationRequest memory reduced = _copyRequest(request);
        reduced.available0 = plan.totalAmount0 - 1;
        vm.expectRevert(AllocationMath.InfeasiblePlan.selector);
        harness.verifyPlan(reduced, context, plan);

        reduced = _copyRequest(request);
        reduced.available1 = plan.totalAmount1 - 1;
        vm.expectRevert(AllocationMath.InfeasiblePlan.selector);
        harness.verifyPlan(reduced, context, plan);

        reduced = _copyRequest(request);
        reduced.reserved0 = 1;
        vm.expectRevert(AllocationMath.InfeasiblePlan.selector);
        harness.verifyPlan(reduced, context, plan);

        AllocationPlan memory tampered = _copyPlan(plan);
        tampered.quoteBudget -= 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        tampered = _copyPlan(plan);
        tampered.quoteSpend += 1;
        vm.expectRevert(AllocationMath.PlanMismatch.selector);
        harness.verifyPlan(request, context, tampered);

        reduced = _copyRequest(request);
        reduced.available0 = 1;
        reduced.available1 = 1;
        vm.expectRevert(AllocationMath.InfeasiblePlan.selector);
        harness.computePlan(reduced, context);
    }

    function test_computePlanUsesNetReserveAdjustedQuoteBudgetAndResidual() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();

        AllocationPlan memory control = harness.computePlan(request, context);
        assertEq(control.quoteBudget, 2_000_000_000_000_000_000_000_000_000_000);
        assertEq(control.quoteResidual, control.quoteBudget - control.quoteSpend);
        harness.verifyPlan(request, context, control);

        request.reserved0 = 7e27;
        request.reserved1 = 11e27;
        AllocationPlan memory plan = harness.computePlan(request, context);
        assertEq(plan.quoteBudget, 1_982_000_000_000_000_000_000_000_000_000);
        assertEq(plan.quoteSpend, 1_980_376_069_650_937_025_259_265_651_414);
        assertEq(plan.quoteResidual, 1_623_930_349_062_974_740_734_348_586);
        assertEq(plan.token0Residual, 1_623_930_349_062_974_740_734_348_586);
        assertEq(plan.token1Residual, 0);
        harness.verifyPlan(request, context, plan);
    }

    function test_computePlanSubtractsExactReservesFromTokenResiduals() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        request.reserved0 = 123;
        request.reserved1 = 456;
        AllocationPlan memory plan = harness.computePlan(request, context);
        assertEq(plan.token0Residual, request.available0 - request.reserved0 - plan.totalAmount0);
        assertEq(plan.token1Residual, request.available1 - request.reserved1 - plan.totalAmount1);
        assertEq(plan.quoteResidual, plan.quoteBudget - plan.quoteSpend);
        harness.verifyPlan(request, context, plan);
    }

    function test_computePlanRejectsMissingStaleFutureAndIncompatibleMarks() public {
        AllocationContext memory context = _context();
        AllocationRequest memory invalid = _request();
        invalid.sourceIdentity = bytes32(0);
        vm.expectRevert(AllocationMath.InvalidSourceIdentity.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.mark0 = 0;
        vm.expectRevert(AllocationMath.InvalidMark.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.markTimestamp = 1001;
        vm.expectRevert(AllocationMath.FutureMark.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.markTimestamp = 899;
        vm.expectRevert(AllocationMath.StaleMark.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.maxMarkAge = 0;
        vm.expectRevert(AllocationMath.InvalidAllocationRequest.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.markTimestamp = 0;
        vm.expectRevert(AllocationMath.InvalidAllocationRequest.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.markDecimals = 37;
        vm.expectRevert(AllocationMath.UnsupportedDecimals.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        context.token0Decimals = 37;
        vm.expectRevert(AllocationMath.UnsupportedDecimals.selector);
        harness.computePlan(invalid, context);
    }

    function test_computePlanSupportsMixed6And18TokenDecimals() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        context.token0Decimals = 6;
        context.token1Decimals = 18;
        request.mark0 = 1e9;
        request.mark1 = 1e21;
        request.markTimestamp = 900;
        AllocationPlan memory plan = harness.computePlan(request, context);
        assertEq(plan.quoteBudget, 2e30);
        assertGt(plan.quoteSpend, 0);
        harness.verifyPlan(request, context, plan);
    }

    function test_computePlanRejectsZeroRoundedSpendAtLambdaMinimum() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        request.mark0 = 1e9;
        request.mark1 = 1e9;
        vm.expectRevert(AllocationMath.InfeasiblePlan.selector);
        harness.computePlan(request, context);
    }

    function test_lambdaRejectsAboveFiniteRowUpper() public {
        (, uint256 lambdaUpper) = harness.lambdaBoundsForRow(100, 2e17);
        vm.expectRevert(AllocationMath.AllocationOverflow.selector);
        harness.liquidityForLambda(100, 2e17, lambdaUpper + 1);
    }

    function test_computePlanIsMaximalWithExactInventory() public {
        AllocationRequest memory request = _request();
        AllocationContext memory context = _context();
        AllocationPlan memory unconstrained = harness.computePlan(request, context);
        request.available0 = unconstrained.totalAmount0;
        request.available1 = unconstrained.totalAmount1;

        AllocationPlan memory plan = harness.computePlan(request, context);
        assertEq(plan.lambdaWad, unconstrained.lambdaWad);
        assertEq(plan.totalAmount0, request.available0);
        assertEq(plan.totalAmount1, request.available1);
        assertEq(plan.token0Residual, 0);
        assertEq(plan.token1Residual, 0);
        harness.verifyPlan(request, context, plan);

        uint128[5] memory probes;
        for (uint256 i; i < 5; ++i) {
            probes[i] = plan.legs[i].probeLiquidity;
        }
        AllocationPlan memory predecessor = harness.previewPlanAtLambda(request, context, probes, plan.lambdaWad - 1);
        vm.expectRevert(AllocationMath.PlanNotMaximal.selector);
        harness.verifyPlan(request, context, predecessor);
    }

    function test_computePlanRejectsInvalidWeightsAndDomain() public {
        AllocationContext memory context = _context();
        AllocationRequest memory invalid = _request();
        invalid.qWad[0] = 0;
        vm.expectRevert(AllocationMath.InvalidAllocationRequest.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        invalid.qWad[0] += 1;
        vm.expectRevert(AllocationMath.InvalidAllocationRequest.selector);
        harness.computePlan(invalid, context);

        invalid = _request();
        context.router = address(0);
        vm.expectRevert(AllocationMath.InvalidAllocationContext.selector);
        harness.computePlan(invalid, context);

        context = _context();
        context.poolId = bytes32(0);
        vm.expectRevert(AllocationMath.InvalidAllocationContext.selector);
        harness.computePlan(invalid, context);

        context = _context();
        context.gridHash = bytes32(0);
        vm.expectRevert(AllocationMath.InvalidAllocationContext.selector);
        harness.computePlan(invalid, context);
    }

    function test_quoteAtomicRejectsFinalOverflow() public {
        vm.expectRevert(AllocationMath.AllocationOverflow.selector);
        harness.quoteAtomic(type(uint256).max, 0, 36, type(uint256).max, 0);
        vm.expectRevert(AllocationMath.AllocationOverflow.selector);
        harness.quoteAtomic(type(uint256).max, 0, 0, type(uint256).max, 1);
    }

    function _context() internal pure returns (AllocationContext memory context) {
        context.chainId = 1;
        context.poolId = POOL_ID;
        context.epoch = 7;
        context.gridHash = GRID_HASH;
        context.router = ROUTER;
        context.openingTick = -120;
        context.config.tickSpacing = 60;
        context.config.centralHalfWidth = 120;
        context.sqrtPriceX96 = TickMath.getSqrtPriceAtTick(-120);
        context.token0Decimals = 18;
        context.token1Decimals = 18;
    }

    function _copyRequest(AllocationRequest memory source) internal pure returns (AllocationRequest memory copy) {
        copy = abi.decode(abi.encode(source), (AllocationRequest));
    }

    function _copyPlan(AllocationPlan memory source) internal pure returns (AllocationPlan memory copy) {
        copy = abi.decode(abi.encode(source), (AllocationPlan));
    }

    function _request() internal pure returns (AllocationRequest memory request) {
        request.qWad = [uint256(2e17), 2e17, 2e17, 2e17, 2e17];
        request.available0 = 1e30;
        request.available1 = 1e30;
        request.mark0 = 1e21;
        request.mark1 = 1e21;
        request.markDecimals = 9;
        request.quoteDecimals = 6;
        request.markTimestamp = 1000;
        request.maxMarkAge = 100;
        request.sourceIdentity = bytes32(uint256(0x3333));
    }

    function _quotePair(
        AllocationRequest memory request,
        AllocationContext memory context,
        int24 lower,
        int24 upper,
        uint128 liquidity
    ) internal view returns (uint256) {
        (uint256 amount0, uint256 amount1) = harness.amountsForLiquidity(lower, upper, context.sqrtPriceX96, liquidity);
        return harness.quoteAtomic(
            amount0, context.token0Decimals, request.quoteDecimals, request.mark0, request.markDecimals
        )
            + harness.quoteAtomic(
            amount1, context.token1Decimals, request.quoteDecimals, request.mark1, request.markDecimals
        );
    }
}
