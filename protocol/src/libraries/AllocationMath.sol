// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectPositionRegistry} from "./DirectPositionRegistry.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {SqrtPriceMath} from "v4-core/src/libraries/SqrtPriceMath.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {
    AllocationContext,
    AllocationLeg,
    AllocationPlan,
    AllocationRequest,
    PlannedPosition,
    WAD
} from "../types/EnsembleTypes.sol";

library AllocationMath {
    error UnsupportedDecimals();
    error InvalidMark();
    error InvalidLambdaDomain();
    error AllocationOverflow();
    error ZeroProbe();
    error ZeroProbeValue();
    error InvalidProbe();
    error ProbeNotMaximal();
    error InvalidAllocationRequest();
    error InvalidAllocationContext();
    error InvalidSourceIdentity();
    error FutureMark();
    error StaleMark();
    error InfeasiblePlan();
    error PlanMismatch();
    error PlanNotMaximal();

    uint256 internal constant D = 1e36;
    uint256 internal constant LMAX_PLUS_ONE = uint256(1) << 128;

    /// @notice Offchain planner: computes exact probes, then the greatest feasible integer lambda.
    function computePlan(AllocationRequest memory request, AllocationContext memory context)
        internal
        view
        returns (AllocationPlan memory)
    {
        _validate(request, context);
        PlannedPosition[5] memory positions = expectedPositions(context);
        uint128[5] memory probes;
        for (uint256 i; i < 5; ++i) {
            probes[i] = computeProbe(request, context, positions[i].lower, positions[i].upper);
        }
        (uint256 lambdaMin, uint256 lambdaUpper) = _lambdaDomain(request, probes);
        AllocationPlan memory candidate = _buildPlan(request, context, positions, probes, lambdaMin);
        if (!_isFeasible(request, candidate)) revert InfeasiblePlan();

        uint256 lo = lambdaMin;
        uint256 hi = lambdaUpper;
        while (lo < hi) {
            uint256 mid = lo + (hi - lo + 1) / 2;
            candidate = _buildPlan(request, context, positions, probes, mid);
            if (_isFeasible(request, candidate)) lo = mid;
            else hi = mid - 1;
        }
        return _buildPlan(request, context, positions, probes, lo);
    }

    function previewPlanAtLambda(
        AllocationRequest memory request,
        AllocationContext memory context,
        uint128[5] memory probes,
        uint256 lambdaWad
    ) internal view returns (AllocationPlan memory plan) {
        _validate(request, context);
        PlannedPosition[5] memory positions = expectedPositions(context);
        (uint256 lambdaMin, uint256 lambdaUpper) = _lambdaDomain(request, probes);
        if (lambdaWad < lambdaMin || lambdaWad > lambdaUpper) revert InvalidLambdaDomain();
        plan = _buildPlan(request, context, positions, probes, lambdaWad);
        if (!_isFeasible(request, plan)) revert InfeasiblePlan();
    }

    /// @notice Transaction-time O(K) proof. It never calls either planner binary search.
    function verifyPlan(AllocationRequest memory request, AllocationContext memory context, AllocationPlan memory plan)
        internal
        view
    {
        _validate(request, context);
        PlannedPosition[5] memory positions = expectedPositions(context);
        uint128[5] memory probes;
        uint256 cap = _pow10(request.quoteDecimals);
        for (uint256 i; i < 5; ++i) {
            uint128 probe = plan.legs[i].probeLiquidity;
            if (probe == 0) revert InvalidProbe();
            probes[i] = probe;
            uint256 value = _quotePair(request, context, positions[i].lower, positions[i].upper, probe);
            if (value == 0 || value > cap) revert InvalidProbe();
            if (
                probe < type(uint128).max
                    && _quotePair(request, context, positions[i].lower, positions[i].upper, probe + 1) <= cap
            ) revert ProbeNotMaximal();
        }

        (uint256 lambdaMin, uint256 lambdaUpper) = _lambdaDomain(request, probes);
        if (plan.lambdaWad < lambdaMin || plan.lambdaWad > lambdaUpper) revert InvalidLambdaDomain();
        AllocationPlan memory expected = _buildPlan(request, context, positions, probes, plan.lambdaWad);
        if (!_isFeasible(request, expected)) revert InfeasiblePlan();
        if (keccak256(abi.encode(expected)) != keccak256(abi.encode(plan))) revert PlanMismatch();
        if (plan.lambdaWad < lambdaUpper) {
            AllocationPlan memory next = _buildPlan(request, context, positions, probes, plan.lambdaWad + 1);
            if (_isFeasible(request, next)) revert PlanNotMaximal();
        }
    }

    function _lambdaDomain(AllocationRequest memory request, uint128[5] memory probes)
        internal
        pure
        returns (uint256 lambdaMin, uint256 lambdaUpper)
    {
        lambdaUpper = type(uint256).max;
        for (uint256 i; i < 5; ++i) {
            (uint256 rowMin, uint256 rowUpper) = lambdaBoundsForRow(probes[i], request.qWad[i]);
            if (rowMin > lambdaMin) lambdaMin = rowMin;
            if (rowUpper < lambdaUpper) lambdaUpper = rowUpper;
        }
        if (lambdaUpper < lambdaMin) revert InvalidLambdaDomain();
    }

    function _buildPlan(
        AllocationRequest memory request,
        AllocationContext memory context,
        PlannedPosition[5] memory positions,
        uint128[5] memory probes,
        uint256 lambdaWad
    ) internal pure returns (AllocationPlan memory plan) {
        uint256 net0 = request.available0 - request.reserved0;
        uint256 net1 = request.available1 - request.reserved1;
        plan.lambdaWad = lambdaWad;
        plan.reserved0 = request.reserved0;
        plan.reserved1 = request.reserved1;
        plan.sourceIdentity = request.sourceIdentity;
        plan.quoteBudget = _checkedAdd(
            quoteAtomic(net0, context.token0Decimals, request.quoteDecimals, request.mark0, request.markDecimals),
            quoteAtomic(net1, context.token1Decimals, request.quoteDecimals, request.mark1, request.markDecimals)
        );
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = positions[i];
            position.liquidity = liquidityForLambda(probes[i], request.qWad[i], lambdaWad);
            (uint256 amount0, uint256 amount1) =
                amountsForLiquidity(position.lower, position.upper, context.sqrtPriceX96, position.liquidity);
            uint256 quoted = _checkedAdd(
                quoteAtomic(
                    amount0, context.token0Decimals, request.quoteDecimals, request.mark0, request.markDecimals
                ),
                quoteAtomic(amount1, context.token1Decimals, request.quoteDecimals, request.mark1, request.markDecimals)
            );
            plan.legs[i] = AllocationLeg({
                position: position, probeLiquidity: probes[i], amount0: amount0, amount1: amount1, quoteValue: quoted
            });
            plan.totalAmount0 = _checkedAdd(plan.totalAmount0, amount0);
            plan.totalAmount1 = _checkedAdd(plan.totalAmount1, amount1);
            plan.quoteSpend = _checkedAdd(plan.quoteSpend, quoted);
        }
        if (plan.quoteSpend <= plan.quoteBudget) plan.quoteResidual = plan.quoteBudget - plan.quoteSpend;
        if (plan.totalAmount0 <= net0) plan.token0Residual = net0 - plan.totalAmount0;
        if (plan.totalAmount1 <= net1) plan.token1Residual = net1 - plan.totalAmount1;
        plan.sqrtPriceX96 = context.sqrtPriceX96;
        plan.applicationTick = TickMath.getTickAtSqrtPrice(context.sqrtPriceX96);
    }

    function _isFeasible(AllocationRequest memory request, AllocationPlan memory plan) internal pure returns (bool) {
        for (uint256 i; i < 5; ++i) {
            if (plan.legs[i].position.liquidity == 0) return false;
        }
        // available0/1 are controlled gross balances; reserved0/1 cannot fund new legs.
        if (plan.totalAmount0 > request.available0 || plan.totalAmount1 > request.available1) return false;
        if (request.reserved0 > request.available0 - plan.totalAmount0) return false;
        if (request.reserved1 > request.available1 - plan.totalAmount1) return false;
        return plan.quoteSpend > 0 && plan.quoteSpend <= plan.quoteBudget;
    }

    function _validate(AllocationRequest memory request, AllocationContext memory context) internal view {
        if (
            context.chainId == 0 || context.poolId == bytes32(0) || context.epoch == 0 || context.gridHash == bytes32(0)
                || context.router == address(0)
        ) revert InvalidAllocationContext();
        if (context.token0Decimals > 36 || context.token1Decimals > 36) revert UnsupportedDecimals();
        if (request.markDecimals > 36 || request.quoteDecimals > 36) revert UnsupportedDecimals();
        if (request.mark0 == 0 || request.mark1 == 0) revert InvalidMark();
        if (request.sourceIdentity == bytes32(0)) revert InvalidSourceIdentity();
        if (request.maxMarkAge == 0 || request.markTimestamp == 0) revert InvalidAllocationRequest();
        if (request.markTimestamp > block.timestamp) revert FutureMark();
        if (block.timestamp - request.markTimestamp > request.maxMarkAge) revert StaleMark();
        if (request.reserved0 > request.available0 || request.reserved1 > request.available1) {
            revert InvalidAllocationRequest();
        }
        uint256 qSum;
        for (uint256 i; i < 5; ++i) {
            if (request.qWad[i] == 0 || request.qWad[i] > WAD) revert InvalidAllocationRequest();
            qSum += request.qWad[i];
        }
        if (qSum != WAD) revert InvalidAllocationRequest();
        TickMath.getTickAtSqrtPrice(context.sqrtPriceX96);
    }

    function computeProbe(AllocationRequest memory request, AllocationContext memory context, int24 lower, int24 upper)
        internal
        pure
        returns (uint128)
    {
        if (request.quoteDecimals > 36) revert UnsupportedDecimals();
        uint256 cap = _pow10(request.quoteDecimals);
        uint256 lo;
        uint256 hi = type(uint128).max;
        while (lo < hi) {
            uint256 mid = lo + (hi - lo + 1) / 2;
            // The bounded cast is safe because mid never exceeds uint128.max.
            // forge-lint: disable-next-line(unsafe-typecast)
            uint128 liquidity = uint128(mid);
            if (_quotePair(request, context, lower, upper, liquidity) <= cap) lo = mid;
            else hi = mid - 1;
        }
        if (lo == 0) revert ZeroProbe();
        // The bounded cast is safe because lo never exceeds uint128.max.
        // forge-lint: disable-next-line(unsafe-typecast)
        uint128 probe = uint128(lo);
        if (_quotePair(request, context, lower, upper, probe) == 0) revert ZeroProbeValue();
        return probe;
    }

    function _quotePair(
        AllocationRequest memory request,
        AllocationContext memory context,
        int24 lower,
        int24 upper,
        uint128 liquidity
    ) internal pure returns (uint256) {
        (uint256 amount0, uint256 amount1) = amountsForLiquidity(lower, upper, context.sqrtPriceX96, liquidity);
        return _checkedAdd(
            quoteAtomic(amount0, context.token0Decimals, request.quoteDecimals, request.mark0, request.markDecimals),
            quoteAtomic(amount1, context.token1Decimals, request.quoteDecimals, request.mark1, request.markDecimals)
        );
    }

    function lambdaBoundsForRow(uint128 probeLiquidity, uint256 qWad)
        internal
        pure
        returns (uint256 lambdaMin, uint256 lambdaUpper)
    {
        if (probeLiquidity == 0 || qWad == 0 || qWad > 1e18) revert InvalidLambdaDomain();
        uint256 denominator = uint256(probeLiquidity) * qWad;
        lambdaMin = D / denominator;
        if (D % denominator != 0) ++lambdaMin;
        lambdaUpper = (LMAX_PLUS_ONE * D - 1) / denominator;
    }

    function liquidityForLambda(uint128 probeLiquidity, uint256 qWad, uint256 lambdaWad)
        internal
        pure
        returns (uint128)
    {
        (, uint256 lambdaUpper) = lambdaBoundsForRow(probeLiquidity, qWad);
        if (lambdaWad > lambdaUpper) revert AllocationOverflow();
        uint256 scaled = uint256(probeLiquidity) * qWad;
        uint256 base = scaled / D;
        uint256 remainder = scaled % D;
        uint256 liquidity = base * lambdaWad + FullMath.mulDiv(remainder, lambdaWad, D);
        // The row-specific lambda upper bound proves this result is at most uint128.max.
        // forge-lint: disable-next-line(unsafe-typecast)
        return uint128(liquidity);
    }

    /// @notice Converts atomic base units to atomic common-quote units with one final floor.
    function quoteAtomic(
        uint256 x,
        uint8 baseDecimals,
        uint8 quoteDecimals,
        uint256 markBaseInQuote,
        uint8 markDecimals
    ) internal pure returns (uint256) {
        if (baseDecimals > 36 || quoteDecimals > 36 || markDecimals > 36) {
            revert UnsupportedDecimals();
        }
        if (markBaseInQuote == 0) revert InvalidMark();
        // Cancel powers of ten before multiplication; this preserves full precision without an early floor.
        uint256 denominatorDecimals = uint256(baseDecimals) + markDecimals;
        if (quoteDecimals <= denominatorDecimals) {
            return _mulDivChecked(x, markBaseInQuote, _pow10(denominatorDecimals - quoteDecimals));
        }
        return _checkedMul(_checkedMul(x, markBaseInQuote), _pow10(uint256(quoteDecimals) - denominatorDecimals));
    }

    function _mulDivChecked(uint256 a, uint256 b, uint256 denominator) internal pure returns (uint256) {
        uint256 prod0;
        uint256 prod1;
        // Same 512-bit high-word construction as pinned FullMath; prod1 >= denominator means quotient overflow.
        unchecked {
            prod0 = a * b;
            assembly ("memory-safe") {
                let mm := mulmod(a, b, not(0))
                prod1 := sub(sub(mm, prod0), lt(mm, prod0))
            }
        }
        if (prod1 >= denominator) revert AllocationOverflow();
        return FullMath.mulDiv(a, b, denominator);
    }

    function _checkedMul(uint256 a, uint256 b) internal pure returns (uint256) {
        if (a != 0 && b > type(uint256).max / a) revert AllocationOverflow();
        return a * b;
    }

    function _checkedAdd(uint256 a, uint256 b) internal pure returns (uint256) {
        if (b > type(uint256).max - a) revert AllocationOverflow();
        return a + b;
    }

    function _pow10(uint256 exponent) internal pure returns (uint256) {
        return 10 ** exponent;
    }

    /// @notice Required-input amounts from the pinned v4-core TickMath/SqrtPriceMath routines.
    function amountsForLiquidity(int24 lower, int24 upper, uint160 sqrtPriceX96, uint128 liquidity)
        internal
        pure
        returns (uint256 amount0, uint256 amount1)
    {
        uint160 sqrtLower = TickMath.getSqrtPriceAtTick(lower);
        uint160 sqrtUpper = TickMath.getSqrtPriceAtTick(upper);
        if (sqrtPriceX96 < sqrtLower) {
            return (SqrtPriceMath.getAmount0Delta(sqrtLower, sqrtUpper, liquidity, true), 0);
        }
        if (sqrtPriceX96 < sqrtUpper) {
            return (
                SqrtPriceMath.getAmount0Delta(sqrtPriceX96, sqrtUpper, liquidity, true),
                SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtPriceX96, liquidity, true)
            );
        }
        return (0, SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtUpper, liquidity, true));
    }

    function expectedPositions(AllocationContext memory context)
        internal
        pure
        returns (PlannedPosition[5] memory rows)
    {
        int24[4] memory cuts = DirectPositionRegistry.fiveBinCuts(context.openingTick, context.config);
        (int24 tailLower, int24 tailUpper) = DirectPositionRegistry.fiveBinTailBounds(context.config.tickSpacing);
        for (uint8 i; i < 5; ++i) {
            rows[i] = PlannedPosition({
                salt: DirectPositionRegistry.positionSalt(
                    context.chainId, context.poolId, context.epoch, context.gridHash, context.router, i
                ),
                lower: i == 0 ? tailLower : cuts[i - 1],
                upper: i == 4 ? tailUpper : cuts[i],
                liquidity: 0
            });
        }
    }
}
