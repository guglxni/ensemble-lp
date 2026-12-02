// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";

contract DirectExitInventoryValidationTest is DirectExitTestBase {
    function _copyRow(PlannedPosition memory row) internal pure returns (PlannedPosition memory copy) {
        copy.salt = row.salt;
        copy.lower = row.lower;
        copy.upper = row.upper;
        copy.liquidity = row.liquidity;
    }

    function _openCenter() internal returns (PlannedPosition[] memory rows) {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(1);
    }

    function _openFive() internal returns (PlannedPosition[] memory rows) {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _initializeAndOpen();
        _lockSingle();
        PolicyRecord memory policy = hook.getPolicy(1);
        AllocationRequest memory request;
        request.qWad = policy.aggregateQWad;
        request.available0 = token0.balanceOf(address(router));
        request.available1 = token1.balanceOf(address(router));
        request.mark0 = 1e18;
        request.mark1 = 1e18;
        request.markDecimals = 18;
        request.quoteDecimals = 18;
        request.markTimestamp = uint64(block.timestamp);
        request.maxMarkAge = 100;
        request.sourceIdentity = keccak256("direct-exit-inventory-validation");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function test_centerRejectsOmissionsUnsupportedKindsAndWrongRowsThenRetries() public {
        PlannedPosition[] memory rows = _openCenter();
        (bool omittedOk,) = _exit(_cashRequest(50e18, 200e18, 0, 0));
        assertFalse(omittedOk);

        for (uint8 kind = 2; kind <= 6; ++kind) {
            (bool unsupportedOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, kind, rows));
            assertFalse(unsupportedOk);
        }

        VaultExitRequest memory empty = _requestWithPositions(50e18, 200e18, 0, 0, 1, new PlannedPosition[](0));
        (bool emptyOk,) = _exit(empty);
        assertFalse(emptyOk);

        VaultExitRequest memory wrongHash = _requestWithPositions(50e18, 200e18, 0, 0, 1, rows);
        wrongHash.expectedInventoryHash = bytes32(uint256(1));
        (bool hashOk,) = _exit(wrongHash);
        assertFalse(hashOk);

        PlannedPosition[] memory wrongSaltRows = new PlannedPosition[](1);
        wrongSaltRows[0] = _copyRow(rows[0]);
        wrongSaltRows[0].salt = bytes32(uint256(1));
        (bool saltOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, wrongSaltRows));
        assertFalse(saltOk);

        PlannedPosition[] memory wrongLiquidityRows = new PlannedPosition[](1);
        wrongLiquidityRows[0] = _copyRow(rows[0]);
        wrongLiquidityRows[0].liquidity -= 1;
        (bool liquidityOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, wrongLiquidityRows));
        assertFalse(liquidityOk);

        PlannedPosition[] memory zeroRows = new PlannedPosition[](1);
        zeroRows[0] = _copyRow(rows[0]);
        zeroRows[0].liquidity = 0;
        (bool zeroOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, zeroRows));
        assertFalse(zeroOk);

        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        (bool retryOk, bytes memory retryResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, rows));
        assertTrue(retryOk, string(retryResult));
        assertEq(vault.totalSupply(), 150e18);
    }

    function test_fiveRangeRejectsOmissionWrongOrderAndWrongLiquidityThenRetries() public {
        PlannedPosition[] memory rows = _openFive();
        (bool omittedOk,) = _exit(_cashRequest(50e18, 200e18, 0, 0));
        assertFalse(omittedOk);

        PlannedPosition[] memory wrongOrder = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            wrongOrder[i] = _copyRow(rows[i]);
        }
        PlannedPosition memory first = wrongOrder[0];
        wrongOrder[0] = wrongOrder[1];
        wrongOrder[1] = first;
        (bool orderOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, wrongOrder));
        assertFalse(orderOk);

        PlannedPosition[] memory wrongLiquidity = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            wrongLiquidity[i] = _copyRow(rows[i]);
        }
        wrongLiquidity[2].liquidity -= 1;
        (bool liquidityOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, wrongLiquidity));
        assertFalse(liquidityOk);

        PlannedPosition[] memory wrongSalt = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            wrongSalt[i] = _copyRow(rows[i]);
        }
        wrongSalt[3].salt = bytes32(uint256(1));
        (bool saltOk,) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, wrongSalt));
        assertFalse(saltOk);

        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        (bool retryOk, bytes memory retryResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows));
        assertTrue(retryOk, string(retryResult));
        assertEq(vault.totalSupply(), 150e18);
    }
}
