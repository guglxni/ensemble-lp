// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitRepairBase} from "./DirectExitRepairBase.t.sol";
import {DirectExitClaimSource} from "../fixtures/DirectExitAdversaries.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {PlannedPosition} from "../../src/types/EnsembleTypes.sol";
import {ExitClaimDescriptor, ExitObligationDescriptor} from "../../src/types/DirectExitTypes.sol";
import {InventorySnapshot, VaultExitReceipt, DepositReceipt} from "../../src/types/VaultTypes.sol";
import {VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {Inventory} from "../../src/libraries/Inventory.sol";

contract DirectExitRepairMatrixTest is DirectExitRepairBase {
    function test_zeroLiquidityResidualRowsAreSkippedNotOmitted() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openFiveRepair();
        _zeroFiveRow(rows, 0);
        bytes32 currentHash =
            DirectPositionRegistry.positionSetHash(block.chainid, hook.poolId(), address(router), rows);
        assertEq(router.fiveRangeCurrentPositionSetHash(1), currentHash);

        (bool partialOk, bytes memory partialResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows));
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialResult, (VaultExitReceipt));
        assertEq(partialReceipt.technical.legs.length, 5);
        assertEq(partialReceipt.technical.legs[0].liquidityBefore, 0);
        assertEq(partialReceipt.technical.legs[0].liquidityBurn, 0);
        assertEq(partialReceipt.technical.legs[0].liquidityAfter, 0);
        assertEq(partialReceipt.technical.legs[0].collectionCallerDelta0, 0);
        assertEq(partialReceipt.technical.legs[0].collectionCallerDelta1, 0);
        _refreshRows(rows, partialReceipt);
        _assertActualRows(rows);
        assertEq(router.fiveRangeCurrentPositionSetHash(1), partialReceipt.technical.inventoryHashAfter);

        (bool fullOk, bytes memory fullResult) = _exit(_requestWithPositions(150e18, 150e18, 1, 1, 2, rows));
        assertTrue(fullOk, string(fullResult));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_legacyRemovalSkipsDefensiveZeroRows() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openFiveRepair();
        _zeroFiveRow(rows, 1);
        PlannedPosition[5] memory fixedRows;
        for (uint256 i; i < 5; ++i) {
            fixedRows[i] = rows[i];
        }
        bytes32 originalHash = router.fiveRangePositionSetHash(1);
        bytes32 originalEvidence = router.fiveRangeAllocationEvidenceHash(1);
        _finalizeRepair();
        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, fixedRows, 0, 0);
        assertFalse(router.fiveRangeAllocationActive(1));
        assertEq(router.fiveRangeCurrentPositionSetHash(1), bytes32(0));
        assertEq(router.fiveRangePositionSetHash(1), originalHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), originalEvidence);
        for (uint256 i; i < 5; ++i) {
            rows[i].liquidity = 0;
        }
        _assertActualRows(rows);
    }

    function test_repeatedPartialExitsUseNewSupplyResidualsAndNoDoubleClaims() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenterRepair();
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        uint256[3] memory burns = [uint256(20e18), 30e18, 40e18];
        uint256[3] memory supplies = [uint256(200e18), 180e18, 150e18];
        uint256 bob0Before = token0.balanceOf(BOB);
        uint256 bob1Before = token1.balanceOf(BOB);

        for (uint256 step; step < 3; ++step) {
            ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](2);
            claims[0] = ExitClaimDescriptor({
                id: keccak256(abi.encode("repeat-claim0", step)),
                source: address(source),
                tokenIndex: 0,
                expectedAmount: 11 + step
            });
            claims[1] = ExitClaimDescriptor({
                id: keccak256(abi.encode("repeat-claim1", step)),
                source: address(source),
                tokenIndex: 1,
                expectedAmount: 13 + step
            });
            ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](2);
            obligations[0] = ExitObligationDescriptor({
                id: keccak256(abi.encode("repeat-obligation0", step)), recipient: BOB, tokenIndex: 0, amount: 2 + step
            });
            obligations[1] = ExitObligationDescriptor({
                id: keccak256(abi.encode("repeat-obligation1", step)), recipient: BOB, tokenIndex: 1, amount: 3 + step
            });
            (bool configured, bytes memory configureResult) = _configureSupport(claims, obligations);
            assertTrue(configured, string(configureResult));
            VaultExitRequest memory request =
                _requestWithPositions(burns[step], supplies[step], uint64(step), uint64(step), 1, rows);
            request = _withSupportVersion(request, uint64(step), claims, obligations);
            (bool ok, bytes memory result) = _exit(request);
            assertTrue(ok, string(result));
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            assertEq(receipt.technical.collectedNonPositionClaim0, 11 + step);
            assertEq(receipt.technical.collectedNonPositionClaim1, 13 + step);
            assertEq(receipt.technical.namedObligation0, 2 + step);
            assertEq(receipt.technical.namedObligation1, 3 + step);
            assertEq(vault.totalSupply(), supplies[step] - burns[step]);
            assertEq(vault.nextExitNonce(ALICE), step + 1);
            assertEq(vault.exitSupportVersion(), step + 1);
            _refreshRows(rows, receipt);
            _assertActualRows(rows);
            _assertCashSynchronized();
            for (uint256 leg; leg < 2; ++leg) {
                assertTrue(vault.consumedClaimIds(claims[leg].id));
                assertTrue(vault.consumedObligationIds(obligations[leg].id));
            }
            (bool replayed,) = _configureSupport(claims, obligations);
            assertFalse(replayed);
            _swapPairRepair(1e18 + step * 0.25e18);
        }
        assertEq(token0.balanceOf(BOB), bob0Before + 9);
        assertEq(token1.balanceOf(BOB), bob1Before + 12);

        ExitClaimDescriptor[] memory finalClaims = new ExitClaimDescriptor[](1);
        finalClaims[0] = ExitClaimDescriptor({
            id: bytes32("repeat-final-claim"), source: address(source), tokenIndex: 0, expectedAmount: 17
        });
        ExitObligationDescriptor[] memory finalObligations = new ExitObligationDescriptor[](1);
        finalObligations[0] = ExitObligationDescriptor({
            id: bytes32("repeat-final-obligation"), recipient: BOB, tokenIndex: 1, amount: 4
        });
        (bool finalConfigured,) = _configureSupport(finalClaims, finalObligations);
        assertTrue(finalConfigured);
        VaultExitRequest memory fullRequest =
            _withSupportVersion(_requestWithPositions(110e18, 110e18, 3, 3, 1, rows), 3, finalClaims, finalObligations);
        (bool fullOk, bytes memory fullResult) = _exit(fullRequest);
        assertTrue(fullOk, string(fullResult));
        VaultExitReceipt memory full = abi.decode(fullResult, (VaultExitReceipt));
        assertEq(full.technical.collectedNonPositionClaim0, 17);
        assertEq(full.technical.namedObligation1, 4);
        assertEq(full.technical.routerResidual0, 0);
        assertEq(full.technical.routerResidual1, 0);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        assertEq(hook.centerPosition(1).liquidity, 0);
        assertEq(_retirement(1).generation, 1);
    }

    function test_centerRemovalWithoutPriorPartialRequiresK0CashSync() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _openCenterRepair();
        _finalizeRepair();
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        _resetRepair();
        vm.expectRevert();
        vault.previewDeposit(1e18, 1e18, 0, _mark());

        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        InventorySnapshot memory beforeSync = vault.getInventory();
        (bool syncOk, bytes memory syncResult) = _exit(_markedRequest(10e18, 200e18, 0, 0));
        assertTrue(syncOk, string(syncResult));
        VaultExitReceipt memory sync = abi.decode(syncResult, (VaultExitReceipt));
        _assertExactComparatorTransition(beforeSync, sync);
        assertTrue(sync.comparatorAvailable);
        _assertCashSynchronized();
        uint64 generation = vault.getInventory().generation;
        _depositAndAssertExact(1e18, 1e18);
        assertEq(vault.getInventory().generation, generation);
        assertTrue(vault.totalSupply() > 190e18);
    }

    function test_centerPartialIncreaseReduceRemovalThenK0SyncAndLaterDeposit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenterRepair();
        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        VaultExitRequest memory partialRequest = _requestWithPositions(50e18, 200e18, 0, 0, 1, rows);
        partialRequest.updateComparator = true;
        partialRequest.comparatorMark = _mark();
        InventorySnapshot memory beforePartial = vault.getInventory();
        (bool partialOk, bytes memory partialResult) = _exit(partialRequest);
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialResult, (VaultExitReceipt));
        _assertExactComparatorTransition(beforePartial, partialReceipt);
        _refreshRows(rows, partialReceipt);
        assertEq(rows[0].liquidity, 0.75e18);

        _finalizeRepair();
        token0.mint(address(router), 10e18);
        token1.mint(address(router), 10e18);
        vm.prank(OWNER);
        hook.increaseCenterPosition(0.1e18, type(uint256).max, type(uint256).max);
        assertEq(hook.centerPosition(1).liquidity, 0.85e18);
        vm.prank(OWNER);
        hook.reduceCenterPosition(0.05e18, 0, 0);
        assertEq(hook.centerPosition(1).liquidity, 0.8e18);
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        _resetRepair();
        vm.expectRevert();
        vault.previewDeposit(1e18, 1e18, 0, _mark());

        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        InventorySnapshot memory beforeSync = vault.getInventory();
        (bool syncOk, bytes memory syncResult) = _exit(_markedRequest(10e18, 150e18, 1, 1));
        assertTrue(syncOk, string(syncResult));
        VaultExitReceipt memory sync = abi.decode(syncResult, (VaultExitReceipt));
        _assertExactComparatorTransition(beforeSync, sync);
        _assertCashSynchronized();
        InventorySnapshot memory beforeDeposit = vault.getInventory();
        uint64 generation = beforeDeposit.generation;
        _depositAndAssertExact(1e18, 1e18);
        InventorySnapshot memory afterSyncDeposit = vault.getInventory();
        assertEq(afterSyncDeposit.generation, generation);
        assertTrue(afterSyncDeposit.benchmarkShares > beforeDeposit.benchmarkShares);
        assertTrue(afterSyncDeposit.comparatorAvailable);
    }

    function test_fiveRangePartialRemovalThenK0SyncAndLaterDeposit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openFiveRepair();
        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        VaultExitRequest memory partialRequest = _requestWithPositions(50e18, 200e18, 0, 0, 2, rows);
        partialRequest.updateComparator = true;
        partialRequest.comparatorMark = _mark();
        InventorySnapshot memory beforePartial = vault.getInventory();
        (bool partialOk, bytes memory partialResult) = _exit(partialRequest);
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialResult, (VaultExitReceipt));
        _assertExactComparatorTransition(beforePartial, partialReceipt);
        _refreshRows(rows, partialReceipt);
        PlannedPosition[5] memory residual;
        for (uint256 i; i < 5; ++i) {
            residual[i] = rows[i];
        }
        bytes32 originalHash = router.fiveRangePositionSetHash(1);
        bytes32 originalEvidence = router.fiveRangeAllocationEvidenceHash(1);
        _finalizeRepair();
        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, residual, 0, 0);
        _resetRepair();
        assertEq(router.fiveRangePositionSetHash(1), originalHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), originalEvidence);
        vm.expectRevert();
        vault.previewDeposit(1e18, 1e18, 0, _mark());

        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        InventorySnapshot memory beforeSync = vault.getInventory();
        (bool syncOk, bytes memory syncResult) = _exit(_markedRequest(10e18, 150e18, 1, 1));
        assertTrue(syncOk, string(syncResult));
        VaultExitReceipt memory sync = abi.decode(syncResult, (VaultExitReceipt));
        _assertExactComparatorTransition(beforeSync, sync);
        _assertCashSynchronized();
        uint64 generation = vault.getInventory().generation;
        _depositAndAssertExact(1e18, 1e18);
        assertEq(vault.getInventory().generation, generation);
        assertTrue(vault.getInventory().comparatorAvailable);
    }

    function test_k0SyncWithoutComparatorUpdateStillBlocksLaterDeposit() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        uint256 initial = vm.snapshotState();
        for (uint256 kind; kind < 2; ++kind) {
            if (kind != 0) vm.revertToState(initial);
            PlannedPosition[] memory rows = kind == 0 ? _openCenterRepair() : _openFiveRepair();
            _finalizeRepair();
            if (kind == 0) {
                vm.prank(OWNER);
                hook.removeCenterPosition(0, 0);
            } else {
                PlannedPosition[5] memory fixedRows;
                for (uint256 i; i < 5; ++i) {
                    fixedRows[i] = rows[i];
                }
                vm.prank(OWNER);
                router.removeFiveRangeAllocation(1, fixedRows, 0, 0);
            }
            _resetRepair();
            InventorySnapshot memory before = vault.getInventory();
            (bool ok, bytes memory result) = _exit(_cashRequest(10e18, 200e18, 0, 0));
            assertTrue(ok, string(result));
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), 0);
            assertFalse(receipt.comparatorEvidence.transitionApplied);
            assertFalse(receipt.comparatorAvailable);
            _assertCashSynchronized();
            InventorySnapshot memory afterSync = vault.getInventory();
            assertEq(afterSync.passiveBasket0, before.passiveBasket0);
            assertEq(afterSync.passiveBasket1, before.passiveBasket1);
            assertEq(afterSync.benchmarkShares, before.benchmarkShares);
            assertEq(afterSync.actualRemainderTotal, before.actualRemainderTotal);
            assertEq(afterSync.syntheticRemainderTotal, before.syntheticRemainderTotal);
            vm.expectRevert(Inventory.ComparatorUnavailable.selector);
            vault.previewDeposit(1e18, 1e18, 0, _mark());
        }
    }

    function test_lastHolderK0FullExitAfterRemovalPaysResidualAndReincepts() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _openCenterRepair();
        _finalizeRepair();
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        _resetRepair();
        uint256 residual0 = token0.balanceOf(address(router));
        uint256 residual1 = token1.balanceOf(address(router));
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        bytes32 oldInception = vault.getInventory().inceptionHash;
        (bool ok, bytes memory result) = _exit(_markedRequest(200e18, 200e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(token0.balanceOf(ALICE) - alice0Before, residual0);
        assertEq(token1.balanceOf(ALICE) - alice1Before, residual1);
        assertEq(receipt.technical.payout0, residual0);
        assertEq(receipt.technical.payout1, residual1);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        InventorySnapshot memory cleared = vault.getInventory();
        assertEq(cleared.cash0, 0);
        assertEq(cleared.cash1, 0);
        assertEq(cleared.passiveBasket0, 0);
        assertEq(cleared.passiveBasket1, 0);
        assertEq(cleared.benchmarkShares, 0);
        assertEq(cleared.inceptionHash, bytes32(0));
        assertFalse(cleared.comparatorAvailable);
        assertEq(_retirement(1).generation, 1);
        vm.prank(ALICE);
        DepositReceipt memory fresh = vault.deposit(50e18, 50e18, 0, _mark());
        assertEq(fresh.generation, 2);
        assertEq(fresh.actualMint, 100e18);
        assertEq(fresh.syntheticMint, 100e18);
        assertTrue(fresh.inceptionHash != oldInception);
        assertTrue(vault.getInventory().comparatorAvailable);
    }
}
