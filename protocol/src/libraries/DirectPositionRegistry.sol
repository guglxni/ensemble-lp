// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {EpochConfig, PlannedPosition, POSITION_DOMAIN} from "../types/EnsembleTypes.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";

library DirectPositionRegistry {
    error InvalidCenterGeometry();

    uint8 internal constant CENTER_INDEX = 2;
    bytes32 internal constant CENTER_GRID_DOMAIN = keccak256("ENSEMBLELP_HOOK3_K1_CENTER_GRID_V1");

    function centerGridHash(uint256 chainId, bytes32 poolId, int24 openingTick, int24 tickSpacing, int24 halfWidth)
        internal
        pure
        returns (bytes32)
    {
        return keccak256(abi.encode(CENTER_GRID_DOMAIN, chainId, poolId, openingTick, tickSpacing, halfWidth));
    }

    function positionSalt(uint256 chainId, bytes32 poolId, uint64 epoch, bytes32 gridHash, address router, uint8 index)
        internal
        pure
        returns (bytes32)
    {
        return keccak256(abi.encode(POSITION_DOMAIN, chainId, poolId, epoch, gridHash, router, index));
    }

    function plannedCenter(
        uint256 chainId,
        bytes32 poolId,
        uint64 epoch,
        bytes32 gridHash,
        address router,
        int24 openingTick,
        EpochConfig memory config,
        uint128 liquidity
    ) internal pure returns (PlannedPosition memory) {
        int24 referenceTick = centerReferenceTick(openingTick, config);
        return PlannedPosition({
            salt: positionSalt(chainId, poolId, epoch, gridHash, router, CENTER_INDEX),
            lower: referenceTick - config.centralHalfWidth,
            upper: referenceTick + config.centralHalfWidth,
            liquidity: liquidity
        });
    }

    function fiveBinTailBounds(int24 tickSpacing) internal pure returns (int24 lower, int24 upper) {
        int32 spacing = int32(tickSpacing);
        if (spacing <= 0) revert InvalidCenterGeometry();
        int32 minTick = int32(TickMath.MIN_TICK);
        int32 maxTick = int32(TickMath.MAX_TICK);
        // Signed division must precede multiplication: truncation toward zero aligns both tails inward.
        // forge-lint: disable-next-line(divide-before-multiply)
        int32 alignedLower = (minTick / spacing) * spacing;
        // forge-lint: disable-next-line(divide-before-multiply)
        int32 alignedUpper = (maxTick / spacing) * spacing;
        // Both results remain within the signed 24-bit TickMath bounds.
        // forge-lint: disable-next-line(unsafe-typecast)
        lower = int24(alignedLower);
        // forge-lint: disable-next-line(unsafe-typecast)
        upper = int24(alignedUpper);
    }

    function fiveBinCuts(int24 openingTick, EpochConfig memory config) internal pure returns (int24[4] memory cuts) {
        int32 referenceTick = int32(centerReferenceTick(openingTick, config));
        int32 spacing = int32(config.tickSpacing);
        int32 halfWidth = int32(config.centralHalfWidth);
        int32 c0 = referenceTick - 3 * halfWidth;
        int32 c1 = referenceTick - halfWidth;
        int32 c2 = referenceTick + halfWidth;
        int32 c3 = referenceTick + 3 * halfWidth;
        (int24 tailLower24, int24 tailUpper24) = fiveBinTailBounds(config.tickSpacing);
        int32 tailLower = int32(tailLower24);
        int32 tailUpper = int32(tailUpper24);
        if (
            c0 < int32(TickMath.MIN_TICK) || c3 > int32(TickMath.MAX_TICK) || tailLower >= c0 || c0 >= c1 || c1 >= c2
                || c2 >= c3 || c3 >= tailUpper || c0 % spacing != 0 || c1 % spacing != 0 || c2 % spacing != 0
                || c3 % spacing != 0
        ) revert InvalidCenterGeometry();
        // The ordered, in-bounds checks above make all four conversions safe.
        // forge-lint: disable-next-line(unsafe-typecast)
        cuts[0] = int24(c0);
        // forge-lint: disable-next-line(unsafe-typecast)
        cuts[1] = int24(c1);
        // forge-lint: disable-next-line(unsafe-typecast)
        cuts[2] = int24(c2);
        // forge-lint: disable-next-line(unsafe-typecast)
        cuts[3] = int24(c3);
    }

    function centerReferenceTick(int24 openingTick, EpochConfig memory config) internal pure returns (int24) {
        int32 spacing = int32(config.tickSpacing);
        int32 halfWidth = int32(config.centralHalfWidth);
        if (spacing <= 0 || halfWidth <= 0 || halfWidth % spacing != 0) revert InvalidCenterGeometry();
        int32 tick = int32(openingTick);
        int32 referenceTick = (tick / spacing) * spacing;
        if (tick < 0 && tick % spacing != 0) referenceTick -= spacing;
        int32 lower = referenceTick - halfWidth;
        int32 upper = referenceTick + halfWidth;
        if (
            lower < int32(TickMath.MIN_TICK) || upper > int32(TickMath.MAX_TICK) || lower >= upper
                || lower % spacing != 0 || upper % spacing != 0
        ) revert InvalidCenterGeometry();
        return int24(referenceTick);
    }

    function positionSetHash(uint256 chainId, bytes32 poolId, address router, PlannedPosition[] memory positions)
        internal
        pure
        returns (bytes32)
    {
        return keccak256(abi.encode(chainId, poolId, router, positions));
    }
}
