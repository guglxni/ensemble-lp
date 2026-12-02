// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, TestSwapRouter, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";
import {VaultExitReceipt} from "../../src/types/VaultTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";

contract DirectExitGasTest is DirectExitTestBase {
    function _measure(VaultExitRequest memory request, string memory label)
        internal
        returns (bool ok, bytes memory result)
    {
        bytes memory data = _exitCalldata(request);
        vm.prank(request.shareOwner);
        uint256 gasBefore = gasleft();
        (ok, result) = address(vault).call(data);
        emit log_named_uint(label, gasBefore - gasleft());
    }

    function _openCenter() internal returns (PlannedPosition[] memory rows) {
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(1);
    }

    function _openFive() internal returns (PlannedPosition[] memory rows) {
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
        allocation.sourceIdentity = keccak256("direct-exit-gas");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(allocation);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(allocation, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function test_measureK0PartialAndFullExit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        (bool partialOk, bytes memory partialResult) = _measure(_cashRequest(50e18, 200e18, 0, 0), "K0_partial_gas");
        assertTrue(partialOk, string(partialResult));
        (bool fullOk, bytes memory fullResult) = _measure(_cashRequest(150e18, 150e18, 1, 1), "K0_full_gas");
        assertTrue(fullOk, string(fullResult));
    }

    function test_measureK1PartialAndFullExit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenter();
        (bool partialOk, bytes memory partialResult) =
            _measure(_requestWithPositions(50e18, 200e18, 0, 0, 1, rows), "K1_partial_gas");
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory receipt = abi.decode(partialResult, (VaultExitReceipt));
        rows[0].liquidity = receipt.technical.legs[0].liquidityAfter;
        (bool fullOk, bytes memory fullResult) =
            _measure(_requestWithPositions(150e18, 150e18, 1, 1, 1, rows), "K1_full_gas");
        assertTrue(fullOk, string(fullResult));
    }

    function test_measureK5PartialAndFullExit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openFive();
        (bool partialOk, bytes memory partialResult) =
            _measure(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows), "K5_partial_gas");
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory receipt = abi.decode(partialResult, (VaultExitReceipt));
        for (uint256 i; i < 5; ++i) {
            rows[i].liquidity = receipt.technical.legs[i].liquidityAfter;
        }
        (bool fullOk, bytes memory fullResult) =
            _measure(_requestWithPositions(150e18, 150e18, 1, 1, 2, rows), "K5_full_gas");
        assertTrue(fullOk, string(fullResult));
    }

    function test_measureCrossedTickK5PartialAndFullExit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openFive();
        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 200e18);
        token1.mint(address(swapper), 200e18);
        swapper.swapExactInput(hook.poolKey(), true, -100e18);
        (bool partialOk, bytes memory partialResult) =
            _measure(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows), "K5_crossed_partial_gas");
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory receipt = abi.decode(partialResult, (VaultExitReceipt));
        for (uint256 i; i < 5; ++i) {
            rows[i].liquidity = receipt.technical.legs[i].liquidityAfter;
        }
        swapper.swapExactInput(hook.poolKey(), false, -100e18);
        (bool fullOk, bytes memory fullResult) =
            _measure(_requestWithPositions(150e18, 150e18, 1, 1, 2, rows), "K5_crossed_full_gas");
        assertTrue(fullOk, string(fullResult));
    }
}
