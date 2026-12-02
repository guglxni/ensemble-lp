// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {OccupancyMath} from "../../src/libraries/OccupancyMath.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {EpochConfig} from "../../src/types/EnsembleTypes.sol";

contract OccupancyMathHarness {
    function binForTick(int24 tick, int24[4] memory cuts) external pure returns (uint8) {
        return OccupancyMath.binForTick(tick, cuts);
    }

    function fiveBinCuts(int24 openingTick, int24 tickSpacing, int24 halfWidth)
        external
        pure
        returns (int24[4] memory)
    {
        EpochConfig memory config;
        config.tickSpacing = tickSpacing;
        config.centralHalfWidth = halfWidth;
        return DirectPositionRegistry.fiveBinCuts(openingTick, config);
    }

    function fiveBinTailBounds(int24 tickSpacing) external pure returns (int24 lower, int24 upper) {
        return DirectPositionRegistry.fiveBinTailBounds(tickSpacing);
    }
}

contract OccupancyMathTest is Test {
    OccupancyMathHarness internal harness;
    int24[4] internal cuts;

    function setUp() public {
        harness = new OccupancyMathHarness();
        cuts = [int24(-480), int24(-240), int24(0), int24(240)];
    }

    function test_fiveBinCutsRejectNearEdgeEmptyAndOverflowGeometry() public {
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        harness.fiveBinCuts(-887100, 60, 60);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        harness.fiveBinCuts(887100, 60, 60);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        harness.fiveBinCuts(-887040, 60, 60);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        harness.fiveBinCuts(887040, 60, 60);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        harness.fiveBinCuts(0, 60, type(int24).max);
    }

    function test_fiveBinTailsAlignInwardAtTickMathLimits() public view {
        (int24 lower, int24 upper) = harness.fiveBinTailBounds(60);
        assertEq(lower, -887220);
        assertEq(upper, 887220);

        (lower, upper) = harness.fiveBinTailBounds(1);
        assertEq(lower, -887272);
        assertEq(upper, 887272);
    }

    function test_fiveBinCutsUseNegativeFloorAndExactHalfWidths() public view {
        int24[4] memory actual = harness.fiveBinCuts(-121, 60, 120);
        assertEq(actual[0], -540);
        assertEq(actual[1], -300);
        assertEq(actual[2], -60);
        assertEq(actual[3], 180);

        actual = harness.fiveBinCuts(-120, 60, 120);
        assertEq(actual[0], -480);
        assertEq(actual[1], -240);
        assertEq(actual[2], 0);
        assertEq(actual[3], 240);
    }

    function test_binForTickUsesHalfOpenCutsAndTails() public view {
        assertEq(harness.binForTick(-481, cuts), 0);
        assertEq(harness.binForTick(-480, cuts), 1);
        assertEq(harness.binForTick(-241, cuts), 1);
        assertEq(harness.binForTick(-240, cuts), 2);
        assertEq(harness.binForTick(-1, cuts), 2);
        assertEq(harness.binForTick(0, cuts), 3);
        assertEq(harness.binForTick(239, cuts), 3);
        assertEq(harness.binForTick(240, cuts), 4);
        assertEq(harness.binForTick(887272, cuts), 4);
    }
}
