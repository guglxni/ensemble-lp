// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, TestSwapRouter, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {DirectExitComparatorVault} from "../fixtures/DirectExitAdversaries.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";
import {
    ComparatorRetirementRecord,
    ComparatorSnapshot,
    ComparatorExitEvidence,
    ComparatorEvaluationStatus,
    InventorySnapshot,
    VaultExitReceipt,
    DepositReceipt
} from "../../src/types/VaultTypes.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {ExitClaimDescriptor, ExitObligationDescriptor} from "../../src/types/DirectExitTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {stdStorage, StdStorage} from "forge-std/StdStorage.sol";

abstract contract DirectExitRepairBase is DirectExitTestBase {
    using stdStorage for StdStorage;

    function _createVault() internal override returns (EnsembleVault) {
        return new DirectExitComparatorVault(router, hook, _quoteDecimals());
    }

    function _emptyClaims() internal pure returns (ExitClaimDescriptor[] memory claims) {
        return new ExitClaimDescriptor[](0);
    }

    function _emptyObligations() internal pure returns (ExitObligationDescriptor[] memory obligations) {
        return new ExitObligationDescriptor[](0);
    }

    function _supportHashVersion(
        uint64 version,
        ExitClaimDescriptor[] memory claims,
        ExitObligationDescriptor[] memory obligations
    ) internal view returns (bytes32) {
        return keccak256(
            abi.encode(
                keccak256("ENSEMBLELP_DIRECT_EXIT_SUPPORT_V1"),
                block.chainid,
                address(vault),
                address(router),
                hook.poolId(),
                version,
                claims,
                obligations
            )
        );
    }

    function _configureSupport(ExitClaimDescriptor[] memory claims, ExitObligationDescriptor[] memory obligations)
        internal
        returns (bool ok, bytes memory result)
    {
        vm.prank(OWNER);
        (ok, result) = address(vault)
            .call(
                abi.encodeWithSignature(
                    "configureExitSupport((bytes32,address,uint8,uint256)[],(bytes32,address,uint8,uint256)[])",
                    claims,
                    obligations
                )
            );
    }

    function _withSupportVersion(
        VaultExitRequest memory request,
        uint64 version,
        ExitClaimDescriptor[] memory claims,
        ExitObligationDescriptor[] memory obligations
    ) internal view returns (VaultExitRequest memory) {
        request.expectedSupportHash = _supportHashVersion(version, claims, obligations);
        return request;
    }

    function _markedRequest(uint256 burn, uint256 supply, uint64 nonce, uint64 version)
        internal
        view
        returns (VaultExitRequest memory request)
    {
        request = _cashRequest(burn, supply, nonce, version);
        request.updateComparator = true;
        request.comparatorMark = _mark();
    }

    function _openCenterRepair() internal returns (PlannedPosition[] memory rows) {
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(1);
    }

    function _openFiveRepair() internal returns (PlannedPosition[] memory rows) {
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
        allocation.sourceIdentity = keccak256("direct-exit-repair");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(allocation);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(allocation, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function _swapPairRepair(uint256 amount) internal {
        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), amount * 4);
        token1.mint(address(swapper), amount * 4);
        swapper.swapExactInput(hook.poolKey(), true, -int256(amount));
        swapper.swapExactInput(hook.poolKey(), false, -int256(amount));
    }

    function _refreshRows(PlannedPosition[] memory rows, VaultExitReceipt memory receipt) internal pure {
        for (uint256 i; i < rows.length; ++i) {
            rows[i].liquidity = receipt.technical.legs[i].liquidityAfter;
        }
    }

    function _finalizeRepair() internal {
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
    }

    function _resetRepair() internal {
        vm.prank(OWNER);
        hook.resetEpoch();
    }

    function _retirement(uint64 generation) internal view returns (ComparatorRetirementRecord memory record) {
        (
            bytes32 digest,
            uint64 recordGeneration,
            bytes32 inceptionHash,
            ComparatorSnapshot memory before,
            ComparatorSnapshot memory afterAttempt,
            bool updateRequested,
            ComparatorExitEvidence memory evidence,
            bool exactClosure
        ) = vault.comparatorRetirements(generation);
        record.operationDigest = digest;
        record.generation = recordGeneration;
        record.inceptionHash = inceptionHash;
        record.before = before;
        record.afterAttempt = afterAttempt;
        record.updateRequested = updateRequested;
        record.withdrawalEvidence = evidence;
        record.exactClosure = exactClosure;
    }

    function _pinnedPositionSlot(PlannedPosition memory row) internal view returns (bytes32 slot) {
        bytes32 positionKey = keccak256(abi.encodePacked(address(router), row.lower, row.upper, row.salt));
        for (uint256 poolsSlot; poolsSlot < 24; ++poolsSlot) {
            bytes32 poolBase = keccak256(abi.encode(hook.poolId(), bytes32(poolsSlot)));
            bytes32 candidate = keccak256(abi.encode(positionKey, bytes32(uint256(poolBase) + 6)));
            if (uint128(uint256(vm.load(address(manager), candidate))) == row.liquidity) return candidate;
        }
        revert("pinned PoolManager position slot not found");
    }

    function _zeroFiveRow(PlannedPosition[] memory rows, uint256 index) internal {
        uint128 oldLiquidity = rows[index].liquidity;
        require(oldLiquidity != 0, "zero-row fixture requires live row");
        bytes32 positionKey =
            keccak256(abi.encodePacked(address(router), rows[index].lower, rows[index].upper, rows[index].salt));
        bool found;
        for (uint256 poolsSlot; poolsSlot < 24; ++poolsSlot) {
            bytes32 poolBase = keccak256(abi.encode(hook.poolId(), bytes32(poolsSlot)));
            bytes32 positionSlot = keccak256(abi.encode(positionKey, bytes32(uint256(poolBase) + 6)));
            if (uint128(uint256(vm.load(address(manager), positionSlot))) == oldLiquidity) {
                vm.store(address(manager), positionSlot, bytes32(0));
                found = true;
                break;
            }
        }
        assertTrue(found, "pinned PoolManager position slot");
        (uint128 actual,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), rows[index].lower, rows[index].upper, rows[index].salt
        );
        assertEq(actual, 0);
        rows[index].liquidity = 0;
        bytes32 currentHash =
            DirectPositionRegistry.positionSetHash(block.chainid, hook.poolId(), address(router), rows);
        stdstore.target(address(router)).sig("fiveRangeCurrentPositionSetHash(uint64)").with_key(uint256(1))
            .checked_write(currentHash);
        assertEq(router.fiveRangeCurrentPositionSetHash(1), currentHash);
    }

    function _assertActualRows(PlannedPosition[] memory rows) internal view {
        for (uint256 i; i < rows.length; ++i) {
            (uint128 actual,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), rows[i].lower, rows[i].upper, rows[i].salt
            );
            assertEq(actual, rows[i].liquidity);
        }
    }

    function _assertCashSynchronized() internal view {
        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.cash0, token0.balanceOf(address(router)));
        assertEq(inventory.cash1, token1.balanceOf(address(router)));
    }

    function _assertExactComparatorTransition(InventorySnapshot memory before, VaultExitReceipt memory receipt)
        internal
        view
    {
        InventorySnapshot memory afterTransition = vault.getInventory();
        assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertTrue(receipt.comparatorEvidence.transitionApplied);
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        if (receipt.comparatorEvidence.actualWithdrawalQuote != 0) {
            assertTrue(receipt.comparatorEvidence.syntheticBurn != 0);
        }
        assertEq(afterTransition.passiveBasket0, before.passiveBasket0 - receipt.technical.payout0);
        assertEq(afterTransition.passiveBasket1, before.passiveBasket1 - receipt.technical.payout1);
        assertEq(afterTransition.benchmarkShares, before.benchmarkShares - receipt.comparatorEvidence.syntheticBurn);
        assertEq(afterTransition.actualRemainderTotal, before.actualRemainderTotal);
        assertEq(afterTransition.syntheticRemainderTotal, before.syntheticRemainderTotal);
        uint256 beforeQuote = before.passiveBasket0 + before.passiveBasket1;
        uint256 afterQuote = afterTransition.passiveBasket0 + afterTransition.passiveBasket1;
        assertEq(beforeQuote * afterTransition.benchmarkShares, afterQuote * before.benchmarkShares);
        assertTrue(afterTransition.comparatorAvailable);
    }

    function _depositAndAssertExact(uint256 amount0, uint256 amount1) internal returns (DepositReceipt memory receipt) {
        InventorySnapshot memory before = vault.getInventory();
        uint256 actualSupplyBefore = vault.totalSupply();
        uint256 flow = amount0 + amount1;
        uint256 actualNav = before.cash0 + before.cash1;
        uint256 benchmarkNav = before.passiveBasket0 + before.passiveBasket1;
        uint256 expectedActualMint = FullMath.mulDiv(flow, actualSupplyBefore, actualNav);
        uint256 expectedSyntheticMint = FullMath.mulDiv(flow, before.benchmarkShares, benchmarkNav);
        uint256 expectedActualRemainder = mulmod(flow, actualSupplyBefore, actualNav);
        uint256 expectedSyntheticRemainder = mulmod(flow, before.benchmarkShares, benchmarkNav);
        vm.prank(ALICE);
        receipt = vault.deposit(amount0, amount1, 0, _mark());
        assertEq(receipt.actualMint, expectedActualMint);
        assertEq(receipt.syntheticMint, expectedSyntheticMint);
        assertEq(receipt.evidence.actualRemainder, expectedActualRemainder);
        assertEq(receipt.evidence.syntheticRemainder, expectedSyntheticRemainder);
        InventorySnapshot memory afterTransition = vault.getInventory();
        assertEq(afterTransition.generation, before.generation);
        assertEq(afterTransition.inceptionHash, before.inceptionHash);
        assertEq(afterTransition.actualRemainderTotal, before.actualRemainderTotal + expectedActualRemainder);
        assertEq(afterTransition.syntheticRemainderTotal, before.syntheticRemainderTotal + expectedSyntheticRemainder);
        assertEq(afterTransition.benchmarkShares, before.benchmarkShares + expectedSyntheticMint);
        assertTrue(afterTransition.comparatorAvailable);
        _assertCashSynchronized();
    }
}
