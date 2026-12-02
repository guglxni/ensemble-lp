// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, TestSwapRouter, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";
import {VaultExitReceipt} from "../../src/types/VaultTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";

contract DirectExitMixedDecimalTest is DirectExitTestBase {
    function _tokenADecimals() internal pure override returns (uint8) {
        return 6;
    }

    function _tokenBDecimals() internal pure override returns (uint8) {
        return 18;
    }

    function _measureMixed(VaultExitRequest memory request, string memory label)
        internal
        returns (VaultExitReceipt memory receipt)
    {
        bytes memory data = _exitCalldata(request);
        vm.prank(request.shareOwner);
        uint256 gasBefore = gasleft();
        (bool ok, bytes memory result) = address(vault).call(data);
        emit log_named_uint(label, gasBefore - gasleft());
        assertTrue(ok, string(result));
        receipt = abi.decode(result, (VaultExitReceipt));
    }

    function _openMixedFive() internal returns (PlannedPosition[] memory rows) {
        uint8 decimals0 = token0.decimals();
        uint8 decimals1 = token1.decimals();
        assertTrue(decimals0 != decimals1);
        assertTrue(decimals0 == 6 || decimals1 == 6);
        uint256 unit0 = 10 ** decimals0;
        uint256 unit1 = 10 ** decimals1;
        vm.prank(ALICE);
        vault.deposit(100 * unit0, 100 * unit1, 200e18, _mark());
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
        allocation.sourceIdentity = keccak256("direct-exit-mixed-decimals");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(allocation);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(allocation, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i = 0; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function test_mixedSixEighteenDecimalsUseAtomicUnits() public {
        PlannedPosition[] memory rows = _openMixedFive();

        (bool partialReceiptOk, bytes memory partialReceiptResult) =
            _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows));
        assertTrue(partialReceiptOk, string(partialReceiptResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialReceiptResult, (VaultExitReceipt));
        for (uint256 i = 0; i < 5; ++i) {
            rows[i].liquidity = partialReceipt.technical.legs[i].liquidityAfter;
        }

        uint256 unit0 = 10 ** token0.decimals();
        uint256 unit1 = 10 ** token1.decimals();
        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 100 * unit0);
        token1.mint(address(swapper), 100 * unit1);
        // Both fixtures bound 20 * unit to 2e19, which fits int256.
        // forge-lint: disable-next-line(unsafe-typecast)
        swapper.swapExactInput(hook.poolKey(), true, -int256(20 * unit0));
        // forge-lint: disable-next-line(unsafe-typecast)
        swapper.swapExactInput(hook.poolKey(), false, -int256(20 * unit1));

        (bool fullOk, bytes memory fullResult) = _exit(_requestWithPositions(150e18, 150e18, 1, 1, 2, rows));
        assertTrue(fullOk, string(fullResult));
        VaultExitReceipt memory full = abi.decode(fullResult, (VaultExitReceipt));
        assertTrue(full.technical.collectedFee0 > 0);
        assertTrue(full.technical.collectedFee1 > 0);
        assertEq(full.technical.legs.length, 5);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_measureMixedSixEighteenPartialAndFullExit() public {
        PlannedPosition[] memory rows = _openMixedFive();
        VaultExitReceipt memory partialReceipt =
            _measureMixed(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows), "gas-mixed-6-18-k5-partial");
        for (uint256 i; i < 5; ++i) {
            rows[i].liquidity = partialReceipt.technical.legs[i].liquidityAfter;
        }
        uint256 unit0 = 10 ** token0.decimals();
        uint256 unit1 = 10 ** token1.decimals();
        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 100 * unit0);
        token1.mint(address(swapper), 100 * unit1);
        // forge-lint: disable-next-line(unsafe-typecast)
        swapper.swapExactInput(hook.poolKey(), true, -int256(20 * unit0));
        // forge-lint: disable-next-line(unsafe-typecast)
        swapper.swapExactInput(hook.poolKey(), false, -int256(20 * unit1));
        VaultExitReceipt memory full =
            _measureMixed(_requestWithPositions(150e18, 150e18, 1, 1, 2, rows), "gas-mixed-6-18-k5-full");
        assertTrue(full.technical.collectedFee0 > 0);
        assertTrue(full.technical.collectedFee1 > 0);
        assertEq(vault.totalSupply(), 0);
    }
}
