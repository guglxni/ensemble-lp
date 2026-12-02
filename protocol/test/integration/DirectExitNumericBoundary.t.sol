// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitRepairBase} from "./DirectExitRepairBase.t.sol";
import {SafeCast} from "v4-core/src/libraries/SafeCast.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {PlannedPosition} from "../../src/types/EnsembleTypes.sol";
import {stdStorage, StdStorage} from "forge-std/StdStorage.sol";

contract DirectExitNumericBoundaryTest is DirectExitRepairBase {
    using stdStorage for StdStorage;

    function _copyRow(PlannedPosition memory row) internal pure returns (PlannedPosition memory) {
        return PlannedPosition({salt: row.salt, lower: row.lower, upper: row.upper, liquidity: row.liquidity});
    }

    function _setCenterLiquidity(PlannedPosition[] memory rows, uint128 liquidity) internal {
        bytes32 coreSlot = _pinnedPositionSlot(rows[0]);
        uint256 hookSlot = stdstore.target(address(hook)).sig("centerPosition(uint64)").with_key(uint256(1)).find();
        uint256 packedSlot = hookSlot + 1;
        uint256 packed = uint256(vm.load(address(hook), bytes32(packedSlot)));
        packed = (packed & ((uint256(1) << 48) - 1)) | (uint256(liquidity) << 48);
        vm.store(address(hook), bytes32(packedSlot), bytes32(packed));
        vm.store(address(manager), coreSlot, bytes32(uint256(liquidity)));
        rows[0].liquidity = liquidity;
        assertEq(hook.centerPosition(1).liquidity, liquidity);
        _assertActualRows(rows);
    }

    function _setFiveLiquidity(PlannedPosition[] memory rows, uint256 index, uint128 liquidity) internal {
        bytes32 coreSlot = _pinnedPositionSlot(rows[index]);
        vm.store(address(manager), coreSlot, bytes32(uint256(liquidity)));
        rows[index].liquidity = liquidity;
    }

    function _syncFiveHash(PlannedPosition[] memory rows) internal {
        bytes32 currentHash =
            DirectPositionRegistry.positionSetHash(block.chainid, hook.poolId(), address(router), rows);
        stdstore.target(address(router)).sig("fiveRangeCurrentPositionSetHash(uint64)").with_key(uint256(1))
            .checked_write(currentHash);
        assertEq(router.fiveRangeCurrentPositionSetHash(1), currentHash);
        _assertActualRows(rows);
    }

    function test_extremeCoreNumericBoundariesFailClosedWithSupportedRetry() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        uint256 initial = vm.snapshotState();
        PlannedPosition[] memory center = _openCenterRepair();
        uint256 centerBase = vm.snapshotState();

        PlannedPosition[] memory extremePartial = new PlannedPosition[](1);
        extremePartial[0] = _copyRow(center[0]);
        _setCenterLiquidity(extremePartial, type(uint128).max);
        (bool perCallOk,) = _exit(_requestWithPositions(100e18, 200e18, 0, 0, 1, extremePartial));
        assertFalse(perCallOk);
        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        assertEq(hook.centerPosition(1).liquidity, type(uint128).max);

        vm.revertToState(centerBase);
        PlannedPosition[] memory supported = new PlannedPosition[](1);
        supported[0] = _copyRow(center[0]);
        (bool supportedOk, bytes memory supportedResult) =
            _exit(_requestWithPositions(1e18, 200e18, 0, 0, 1, supported));
        assertTrue(supportedOk, string(supportedResult));
        assertEq(vault.totalSupply(), 199e18);

        vm.revertToState(centerBase);
        PlannedPosition[] memory extremeFull = new PlannedPosition[](1);
        extremeFull[0] = _copyRow(center[0]);
        _setCenterLiquidity(extremeFull, type(uint128).max);
        (bool coreLimitOk,) = _exit(_requestWithPositions(200e18, 200e18, 0, 0, 1, extremeFull));
        assertFalse(coreLimitOk);
        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        assertEq(hook.centerPosition(1).liquidity, type(uint128).max);

        vm.revertToState(centerBase);
        (bool fullRetryOk, bytes memory fullRetryResult) =
            _exit(_requestWithPositions(200e18, 200e18, 0, 0, 1, supported));
        assertTrue(fullRetryOk, string(fullRetryResult));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);

        vm.revertToState(initial);
        PlannedPosition[] memory five = _openFiveRepair();
        PlannedPosition[] memory supportedFive = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            supportedFive[i] = _copyRow(five[i]);
        }
        uint256 fiveBase = vm.snapshotState();
        _setFiveLiquidity(five, 0, 1.8e36);
        _setFiveLiquidity(five, 1, 1.8e36);
        _syncFiveHash(five);
        bytes32 hashBefore = router.fiveRangeCurrentPositionSetHash(1);
        (bool aggregateOk, bytes memory aggregateResult) = _exit(_requestWithPositions(100e18, 200e18, 0, 0, 2, five));
        assertFalse(aggregateOk);
        assertEq(bytes4(aggregateResult), SafeCast.SafeCastOverflow.selector);
        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        assertEq(router.fiveRangeCurrentPositionSetHash(1), hashBefore);

        vm.revertToState(fiveBase);
        (bool fiveRetryOk, bytes memory fiveRetryResult) =
            _exit(_requestWithPositions(1e18, 200e18, 0, 0, 2, supportedFive));
        assertTrue(fiveRetryOk, string(fiveRetryResult));
        assertEq(vault.totalSupply(), 199e18);
    }
}
