// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";
import {InventorySnapshot, VaultExitReceipt} from "../../src/types/VaultTypes.sol";

contract DirectExitRecoveryTest is DirectExitTestBase {
    function _finalizeAndReset() internal {
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
    }

    function _markedCashRequest(uint256 burn, uint256 supply, uint64 nonce, uint64 supportVersion)
        internal
        view
        returns (VaultExitRequest memory request)
    {
        request = _cashRequest(burn, supply, nonce, supportVersion);
        request.updateComparator = true;
        request.comparatorMark = _mark();
    }

    function _applyFive() internal returns (PlannedPosition[] memory rows) {
        _initializeAndOpen();
        _lockSingle();
        PolicyRecord memory policy = hook.getPolicy(1);
        AllocationRequest memory allocation;
        allocation.qWad = policy.aggregateQWad;
        allocation.available0 = token0.balanceOf(address(router));
        allocation.available1 = token1.balanceOf(address(router));
        allocation.mark0 = 1e18;
        allocation.mark1 = 1e18;
        allocation.markDecimals = 18;
        allocation.quoteDecimals = 18;
        allocation.markTimestamp = uint64(block.timestamp);
        allocation.maxMarkAge = 100;
        allocation.sourceIdentity = keccak256("direct-exit-recovery");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(allocation);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(allocation, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function test_centerLegacyRemovalAfterPartialUsesResidual() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        PlannedPosition[] memory rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(1);
        bytes32 originalActiveHash = hook.getState().activePositionSetHash;
        VaultExitRequest memory partialRequest = _requestWithPositions(50e18, 200e18, 0, 0, 1, rows);
        (bool partialOk, bytes memory partialResult) = _exit(partialRequest);
        assertTrue(partialOk, string(partialResult));
        assertFalse(vault.getInventory().comparatorAvailable);
        assertEq(hook.centerPosition(1).liquidity, 0.75e18);

        _finalizeAndReset();
        vm.prank(OWNER);
        vm.expectRevert();
        hook.resetEpoch();
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        assertEq(hook.centerPosition(1).liquidity, 0);
        assertEq(hook.getState().activePositionSetHash, originalActiveHash);
        vm.prank(OWNER);
        hook.resetEpoch();
        vm.expectRevert();
        vault.previewDeposit(1e18, 1e18, 0, _mark());
        PlannedPosition[] memory zeroRows = new PlannedPosition[](1);
        zeroRows[0].salt = rows[0].salt;
        zeroRows[0].lower = rows[0].lower;
        zeroRows[0].upper = rows[0].upper;
        (bool zeroCenterOk,) = _exit(_requestWithPositions(10e18, 150e18, 1, 1, 1, zeroRows));
        assertFalse(zeroCenterOk);
        (bool noneWithRowsOk,) = _exit(_requestWithPositions(10e18, 150e18, 1, 1, 0, zeroRows));
        assertFalse(noneWithRowsOk);
        VaultExitRequest memory nonzeroNone = _markedCashRequest(10e18, 150e18, 1, 1);
        nonzeroNone.expectedInventoryHash = bytes32(uint256(1));
        (bool nonzeroNoneOk,) = _exit(nonzeroNone);
        assertFalse(nonzeroNoneOk);

        (bool syncOk, bytes memory syncResult) = _exit(_markedCashRequest(10e18, 150e18, 1, 1));
        assertTrue(syncOk, string(syncResult));
        VaultExitReceipt memory syncReceipt = abi.decode(syncResult, (VaultExitReceipt));
        assertFalse(syncReceipt.comparatorEvidence.transitionApplied);
        InventorySnapshot memory synced = vault.getInventory();
        assertEq(synced.cash0, token0.balanceOf(address(router)));
        assertEq(synced.cash1, token1.balanceOf(address(router)));
        assertFalse(synced.comparatorAvailable);
        vm.expectRevert();
        vault.previewDeposit(1e18, 1e18, 0, _mark());

        (bool fullOk, bytes memory fullResult) = _exit(_cashRequest(140e18, 140e18, 2, 2));
        assertTrue(fullOk, string(fullResult));
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        vm.prank(ALICE);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.totalSupply(), 2e18);
        assertEq(vault.getInventory().generation, 2);
    }

    function test_fiveRangeRemovalWithoutPriorPartialRequiresK0CashSync() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _applyFive();
        PlannedPosition[5] memory fixedRows;
        for (uint256 i; i < 5; ++i) {
            fixedRows[i] = rows[i];
        }
        bytes32 originalHash = router.fiveRangePositionSetHash(1);
        bytes32 originalEvidence = router.fiveRangeAllocationEvidenceHash(1);
        _finalizeAndReset();
        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, fixedRows, 0, 0);
        assertEq(router.fiveRangePositionSetHash(1), originalHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), originalEvidence);
        vm.prank(OWNER);
        hook.resetEpoch();
        vm.expectRevert();
        vault.previewDeposit(1e18, 1e18, 0, _mark());
        uint256 recoverySnapshot = vm.snapshotState();
        (bool lastHolderOk, bytes memory lastHolderResult) = _exit(_cashRequest(200e18, 200e18, 0, 0));
        assertTrue(lastHolderOk, string(lastHolderResult));
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        vm.prank(ALICE);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.getInventory().generation, 2);
        vm.revertToState(recoverySnapshot);
        token0.mint(address(router), 3);
        token1.mint(address(router), 3);

        (bool syncOk, bytes memory syncResult) = _exit(_markedCashRequest(10e18, 200e18, 0, 0));
        assertTrue(syncOk, string(syncResult));
        VaultExitReceipt memory syncReceipt = abi.decode(syncResult, (VaultExitReceipt));
        assertTrue(syncReceipt.comparatorEvidence.transitionApplied);
        InventorySnapshot memory synced = vault.getInventory();
        assertEq(synced.cash0, token0.balanceOf(address(router)));
        assertEq(synced.cash1, token1.balanceOf(address(router)));
        assertTrue(synced.comparatorAvailable);
        vm.prank(ALICE);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.totalSupply(), 192e18);
    }
}
