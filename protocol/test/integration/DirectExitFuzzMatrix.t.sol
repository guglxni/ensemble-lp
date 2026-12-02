// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitRepairBase} from "./DirectExitRepairBase.t.sol";
import {DirectExitClaimSource} from "../fixtures/DirectExitAdversaries.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {PlannedPosition} from "../../src/types/EnsembleTypes.sol";
import {ComparatorEvaluationStatus, VaultExitReceipt} from "../../src/types/VaultTypes.sol";
import {ExitClaimDescriptor, ExitObligationDescriptor} from "../../src/types/DirectExitTypes.sol";
import {VaultExitRequest} from "./DirectExitLifecycle.t.sol";

contract DirectExitFuzzMatrixTest is DirectExitRepairBase {
    /// forge-config: default.fuzz.runs = 32
    function testFuzz_realCenterPartialDustSwapAndFullBoundaryMatrix(uint256 burnSeed, uint256 swapSeed) public {
        uint256 burn = bound(burnSeed, 1, 200e18);
        uint256 swapAmount = bound(swapSeed, 1e12, 2e18);
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenterRepair();
        _swapPairRepair(swapAmount);
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        bytes memory hookBefore = abi.encode(hook.getState());

        (bool ok, bytes memory result) = _exit(_requestWithPositions(burn, 200e18, 0, 0, 1, rows));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(vault.totalSupply(), 200e18 - burn);
        assertEq(vault.balanceOf(ALICE), 200e18 - burn);
        assertEq(vault.nextExitNonce(ALICE), 1);
        assertEq(token0.balanceOf(ALICE) - alice0Before, receipt.technical.payout0);
        assertEq(token1.balanceOf(ALICE) - alice1Before, receipt.technical.payout1);
        assertEq(keccak256(abi.encode(hook.getState())), keccak256(hookBefore));
        assertEq(
            uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.NOT_REQUESTED)
        );
        assertFalse(receipt.comparatorEvidence.transitionApplied);
        assertFalse(receipt.comparatorAvailable);
        _refreshRows(rows, receipt);
        _assertActualRows(rows);
        _assertCashSynchronized();
        if (burn == 200e18) {
            assertEq(rows[0].liquidity, 0);
            assertEq(token0.balanceOf(address(router)), 0);
            assertEq(token1.balanceOf(address(router)), 0);
            assertEq(receipt.technical.inventoryHashAfter, bytes32(0));
            assertEq(_retirement(1).generation, 1);
        } else {
            bytes32 residualHash =
                DirectPositionRegistry.positionSetHash(block.chainid, hook.poolId(), address(router), rows);
            assertEq(receipt.technical.inventoryHashAfter, residualHash);
            assertEq(hook.centerPosition(1).liquidity, rows[0].liquidity);
            assertEq(receipt.technical.legs[0].liquidityBurn, burn / 200);
            if (burn < 200) assertEq(receipt.technical.legs[0].liquidityBurn, 0);
        }
    }

    /// forge-config: default.fuzz.runs = 32
    function testFuzz_realCashClaimsObligationsAndFullBoundaryMatrix(
        uint256 burnSeed,
        uint256 claimSeed,
        uint256 obligationSeed
    ) public {
        uint256 burn = bound(burnSeed, 1, 200e18);
        uint256 claim0 = bound(claimSeed, 1, 1e6);
        uint256 claim1 = bound(claimSeed >> 64, 1, 1e6);
        uint256 obligation0 = bound(obligationSeed, 1, 1e6);
        uint256 obligation1 = bound(obligationSeed >> 64, 1, 1e6);
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](2);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("fuzz-claim0"), source: address(source), tokenIndex: 0, expectedAmount: claim0
        });
        claims[1] = ExitClaimDescriptor({
            id: bytes32("fuzz-claim1"), source: address(source), tokenIndex: 1, expectedAmount: claim1
        });
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](2);
        obligations[0] = ExitObligationDescriptor({
            id: bytes32("fuzz-obligation0"), recipient: BOB, tokenIndex: 0, amount: obligation0
        });
        obligations[1] = ExitObligationDescriptor({
            id: bytes32("fuzz-obligation1"), recipient: BOB, tokenIndex: 1, amount: obligation1
        });
        (bool configured, bytes memory configureResult) = _configureSupport(claims, obligations);
        assertTrue(configured, string(configureResult));
        VaultExitRequest memory request = _withSupportVersion(_cashRequest(burn, 200e18, 0, 0), 0, claims, obligations);
        uint256 bob0Before = token0.balanceOf(BOB);
        uint256 bob1Before = token1.balanceOf(BOB);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(vault.totalSupply(), 200e18 - burn);
        assertEq(vault.nextExitNonce(ALICE), 1);
        assertEq(vault.exitSupportVersion(), 1);
        assertEq(receipt.technical.collectedNonPositionClaim0, claim0);
        assertEq(receipt.technical.collectedNonPositionClaim1, claim1);
        assertEq(receipt.technical.namedObligation0, obligation0);
        assertEq(receipt.technical.namedObligation1, obligation1);
        assertEq(token0.balanceOf(BOB) - bob0Before, obligation0);
        assertEq(token1.balanceOf(BOB) - bob1Before, obligation1);
        assertTrue(vault.consumedClaimIds(claims[0].id));
        assertTrue(vault.consumedClaimIds(claims[1].id));
        assertTrue(vault.consumedObligationIds(obligations[0].id));
        assertTrue(vault.consumedObligationIds(obligations[1].id));
        _assertCashSynchronized();
        if (burn == 200e18) {
            assertEq(token0.balanceOf(address(router)), 0);
            assertEq(token1.balanceOf(address(router)), 0);
            assertEq(vault.getInventory().cash0, 0);
            assertEq(vault.getInventory().cash1, 0);
            assertEq(_retirement(1).generation, 1);
        }
    }
}
