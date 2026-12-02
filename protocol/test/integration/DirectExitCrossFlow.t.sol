// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {Inventory} from "../../src/libraries/Inventory.sol";
import {
    CommonMark,
    ComparatorEvaluationStatus,
    ComparatorExitEvidence,
    ComparatorSnapshot,
    DepositEvidence,
    DepositReceipt,
    InceptionRecord,
    InventorySnapshot,
    VaultExitReceipt
} from "../../src/types/VaultTypes.sol";

contract DirectExitCrossFlowTest is DirectExitTestBase {
    function test_crossFlowDepositAccumulatorsIgnoreWithdrawalResidues() public {
        uint256 initialAlice0 = token0.balanceOf(ALICE);
        uint256 initialAlice1 = token1.balanceOf(ALICE);
        CommonMark memory openingMark = _mark();
        bytes32 generationOneInception;

        // Real inception: 100 quoteAtomic shares backed by 50 + 50 token atoms.
        {
            vm.prank(ALICE);
            DepositReceipt memory receipt = vault.deposit(50, 50, 100, openingMark);
            assertEq(receipt.actualMint, 100);
            assertEq(receipt.syntheticMint, 100);
            assertEq(receipt.actualSupplyAfter, 100);
            assertEq(receipt.benchmarkSupplyAfter, 100);
            assertEq(receipt.generation, 1);
            InventorySnapshot memory opened = vault.getInventory();
            generationOneInception = opened.inceptionHash;
            assertTrue(generationOneInception != bytes32(0));
            assertEq(opened.cash0, 50);
            assertEq(opened.cash1, 50);
            assertEq(opened.passiveBasket0, 50);
            assertEq(opened.passiveBasket1, 50);
            assertEq(opened.benchmarkShares, 100);
            assertEq(opened.actualRemainderTotal, 0);
            assertEq(opened.syntheticRemainderTotal, 0);
            assertTrue(opened.comparatorAvailable);
            assertEq(token0.balanceOf(address(router)), 50);
            assertEq(token1.balanceOf(address(router)), 50);
        }

        // At marks 2/1, pre-flow NAV is 150 while each supply is 100.
        // 136 * 100 = 90 * 150 + 100 in quoteAtomic-times-share units.
        {
            CommonMark memory depositMark = _mark();
            depositMark.mark0 = 2e18;
            DepositEvidence memory preview = vault.previewDeposit(30, 76, 90, depositMark);
            assertEq(preview.actualNav, 150);
            assertEq(preview.benchmarkNav, 150);
            assertEq(preview.flowQuote, 136);
            assertEq(preview.actualMint, 90);
            assertEq(preview.syntheticMint, 90);
            assertEq(preview.actualRemainder, 100);
            assertEq(preview.syntheticRemainder, 100);
            assertEq(preview.actualSupplyBefore, 100);
            assertEq(preview.benchmarkSupplyBefore, 100);
            assertEq(uint256(136) * 100, uint256(90) * 150 + 100);

            vm.prank(ALICE);
            DepositReceipt memory receipt = vault.deposit(30, 76, 90, depositMark);
            assertEq(receipt.actualMint, 90);
            assertEq(receipt.syntheticMint, 90);
            assertEq(receipt.actualSupplyAfter, 190);
            assertEq(receipt.benchmarkSupplyAfter, 190);
            assertEq(receipt.evidence.actualRemainder, 100);
            assertEq(receipt.evidence.syntheticRemainder, 100);
            InventorySnapshot memory deposited = vault.getInventory();
            assertEq(deposited.cash0, 80);
            assertEq(deposited.cash1, 126);
            assertEq(deposited.passiveBasket0, 80);
            assertEq(deposited.passiveBasket1, 126);
            assertEq(deposited.benchmarkShares, 190);
            assertEq(deposited.actualRemainderTotal, 100);
            assertEq(deposited.syntheticRemainderTotal, 100);
            assertEq(deposited.generation, 1);
            assertEq(deposited.inceptionHash, generationOneInception);
            assertTrue(deposited.comparatorAvailable);
            assertEq(vault.totalSupply(), 190);
            assertEq(vault.balanceOf(ALICE), 190);
            assertEq(token0.balanceOf(address(router)), 80);
            assertEq(token1.balanceOf(address(router)), 126);
        }

        // At marks 1/1, B=96 pays 40 + 63 atoms. E=104 and F=103 leave one
        // quoteAtomic of actual residue; 103 * 190 = 95 * 206 exactly.
        {
            uint256 alice0Before = token0.balanceOf(ALICE);
            uint256 alice1Before = token1.balanceOf(ALICE);
            VaultExitRequest memory request = _cashRequest(96, 190, 0, 0);
            request.updateComparator = true;
            request.comparatorMark = openingMark;
            request.minToken0Out = 40;
            request.minToken1Out = 63;
            (bool ok, bytes memory result) = _exit(request);
            assertTrue(ok, string(result));
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            assertEq(receipt.technical.totalSharesBefore, 190);
            assertEq(receipt.technical.sharesBurned, 96);
            assertEq(receipt.technical.preExitFreeCash0, 80);
            assertEq(receipt.technical.preExitFreeCash1, 126);
            assertEq(receipt.technical.payout0, 40);
            assertEq(receipt.technical.payout1, 63);
            assertEq(receipt.technical.routerResidual0, 40);
            assertEq(receipt.technical.routerResidual1, 63);
            assertEq(
                uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED)
            );
            assertTrue(receipt.comparatorEvidence.transitionApplied);
            assertEq(receipt.comparatorEvidence.mark.mark0, 1e18);
            assertEq(receipt.comparatorEvidence.mark.mark1, 1e18);
            assertEq(receipt.comparatorEvidence.actualEntitlementQuote, 104);
            assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 103);
            assertEq(receipt.comparatorEvidence.actualWithdrawalResidue, 1);
            assertEq(receipt.comparatorEvidence.syntheticBurn, 95);
            assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 0);
            assertEq(uint256(103) * 190, uint256(95) * 206);
            assertEq(receipt.actualSupplyAfter, 94);
            assertEq(receipt.benchmarkSupplyAfter, 95);
            assertEq(receipt.generation, 1);
            assertEq(receipt.inceptionHash, generationOneInception);
            assertTrue(receipt.comparatorAvailable);
            assertFalse(receipt.comparatorClosureExact);

            InventorySnapshot memory afterExit = vault.getInventory();
            assertEq(afterExit.cash0, 40);
            assertEq(afterExit.cash1, 63);
            assertEq(afterExit.passiveBasket0, 40);
            assertEq(afterExit.passiveBasket1, 63);
            assertEq(afterExit.benchmarkShares, 95);
            assertEq(afterExit.actualRemainderTotal, 100);
            assertEq(afterExit.syntheticRemainderTotal, 100);
            assertTrue(afterExit.comparatorAvailable);
            assertEq(vault.totalSupply(), 94);
            assertEq(vault.balanceOf(ALICE), 94);
            assertEq(token0.balanceOf(ALICE), alice0Before + 40);
            assertEq(token1.balanceOf(ALICE), alice1Before + 63);
            assertEq(token0.balanceOf(address(router)), 40);
            assertEq(token1.balanceOf(address(router)), 63);
        }

        // Only this later deposit adds residues: 36 * 94 = 32 * 103 + 88 and
        // 36 * 95 = 33 * 103 + 21, continuing the totals to 188 and 121.
        {
            DepositEvidence memory preview = vault.previewDeposit(17, 19, 32, openingMark);
            assertEq(preview.actualNav, 103);
            assertEq(preview.benchmarkNav, 103);
            assertEq(preview.flowQuote, 36);
            assertEq(preview.actualMint, 32);
            assertEq(preview.syntheticMint, 33);
            assertEq(preview.actualRemainder, 88);
            assertEq(preview.syntheticRemainder, 21);
            assertEq(preview.actualSupplyBefore, 94);
            assertEq(preview.benchmarkSupplyBefore, 95);
            assertEq(preview.generation, 1);
            assertEq(preview.inceptionHash, generationOneInception);
            assertEq(uint256(36) * 94, uint256(32) * 103 + 88);
            assertEq(uint256(36) * 95, uint256(33) * 103 + 21);

            vm.prank(ALICE);
            DepositReceipt memory receipt = vault.deposit(17, 19, 32, openingMark);
            assertEq(receipt.actualMint, 32);
            assertEq(receipt.syntheticMint, 33);
            assertEq(receipt.actualSupplyAfter, 126);
            assertEq(receipt.benchmarkSupplyAfter, 128);
            InventorySnapshot memory continued = vault.getInventory();
            assertEq(continued.cash0, 57);
            assertEq(continued.cash1, 82);
            assertEq(continued.passiveBasket0, 57);
            assertEq(continued.passiveBasket1, 82);
            assertEq(continued.benchmarkShares, 128);
            assertEq(continued.actualRemainderTotal, 188);
            assertEq(continued.syntheticRemainderTotal, 121);
            assertEq(continued.generation, 1);
            assertEq(continued.inceptionHash, generationOneInception);
            assertTrue(continued.comparatorAvailable);
            assertEq(vault.totalSupply(), 126);
            assertEq(vault.balanceOf(ALICE), 126);
            assertEq(token0.balanceOf(address(router)), 57);
            assertEq(token1.balanceOf(address(router)), 82);
        }

        // B=3 technically pays one atom per leg. The synthetic numerator is
        // 2 * 128 = 1 * 139 + 117, so only the comparator is rejected.
        {
            uint256 alice0Before = token0.balanceOf(ALICE);
            uint256 alice1Before = token1.balanceOf(ALICE);
            VaultExitRequest memory request = _cashRequest(3, 126, 1, 1);
            request.updateComparator = true;
            request.comparatorMark = openingMark;
            request.minToken0Out = 1;
            request.minToken1Out = 1;
            (bool ok, bytes memory result) = _exit(request);
            assertTrue(ok, string(result));
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            assertEq(receipt.technical.totalSharesBefore, 126);
            assertEq(receipt.technical.sharesBurned, 3);
            assertEq(receipt.technical.preExitFreeCash0, 57);
            assertEq(receipt.technical.preExitFreeCash1, 82);
            assertEq(receipt.technical.payout0, 1);
            assertEq(receipt.technical.payout1, 1);
            assertEq(receipt.technical.routerResidual0, 56);
            assertEq(receipt.technical.routerResidual1, 81);
            assertEq(
                uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED)
            );
            assertFalse(receipt.comparatorEvidence.transitionApplied);
            assertEq(receipt.comparatorEvidence.actualEntitlementQuote, 3);
            assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 2);
            assertEq(receipt.comparatorEvidence.actualWithdrawalResidue, 1);
            assertEq(receipt.comparatorEvidence.syntheticBurn, 1);
            assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 117);
            assertEq(uint256(2) * 128, uint256(1) * 139 + 117);
            assertEq(receipt.actualSupplyAfter, 123);
            assertEq(receipt.benchmarkSupplyAfter, 128);
            assertFalse(receipt.comparatorAvailable);
            assertFalse(receipt.comparatorClosureExact);

            InventorySnapshot memory rejected = vault.getInventory();
            assertEq(rejected.cash0, 56);
            assertEq(rejected.cash1, 81);
            assertEq(rejected.passiveBasket0, 57);
            assertEq(rejected.passiveBasket1, 82);
            assertEq(rejected.benchmarkShares, 128);
            assertEq(rejected.actualRemainderTotal, 188);
            assertEq(rejected.syntheticRemainderTotal, 121);
            assertEq(rejected.generation, 1);
            assertEq(rejected.inceptionHash, generationOneInception);
            assertFalse(rejected.comparatorAvailable);
            assertEq(vault.totalSupply(), 123);
            assertEq(vault.balanceOf(ALICE), 123);
            assertEq(token0.balanceOf(ALICE), alice0Before + 1);
            assertEq(token1.balanceOf(ALICE), alice1Before + 1);
            assertEq(token0.balanceOf(address(router)), 56);
            assertEq(token1.balanceOf(address(router)), 81);

            vm.expectRevert(Inventory.ComparatorUnavailable.selector);
            vault.previewDeposit(1, 1, 0, openingMark);
            vm.prank(ALICE);
            vm.expectRevert(Inventory.ComparatorUnavailable.selector);
            vault.deposit(1, 1, 0, openingMark);
            assertEq(vault.totalSupply(), 123);
            assertEq(token0.balanceOf(address(router)), 56);
            assertEq(token1.balanceOf(address(router)), 81);
        }

        // Full retirement snapshots the historical scaled deposit totals before
        // clearing active state. Closure is non-exact even though E=F here.
        {
            uint256 alice0Before = token0.balanceOf(ALICE);
            uint256 alice1Before = token1.balanceOf(ALICE);
            VaultExitRequest memory request = _cashRequest(123, 123, 2, 2);
            request.updateComparator = true;
            request.comparatorMark = openingMark;
            request.minToken0Out = 56;
            request.minToken1Out = 81;
            (bool ok, bytes memory result) = _exit(request);
            assertTrue(ok, string(result));
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            assertEq(receipt.technical.totalSharesBefore, 123);
            assertEq(receipt.technical.sharesBurned, 123);
            assertEq(receipt.technical.preExitFreeCash0, 56);
            assertEq(receipt.technical.preExitFreeCash1, 81);
            assertEq(receipt.technical.payout0, 56);
            assertEq(receipt.technical.payout1, 81);
            assertEq(receipt.technical.routerResidual0, 0);
            assertEq(receipt.technical.routerResidual1, 0);
            assertEq(
                uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED)
            );
            assertFalse(receipt.comparatorEvidence.transitionApplied);
            assertEq(receipt.comparatorEvidence.actualEntitlementQuote, 137);
            assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 137);
            assertEq(receipt.comparatorEvidence.actualWithdrawalResidue, 0);
            assertEq(receipt.comparatorEvidence.syntheticBurn, 126);
            assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 22);
            assertEq(uint256(137) * 128, uint256(126) * 139 + 22);
            assertEq(receipt.actualSupplyAfter, 0);
            assertEq(receipt.benchmarkSupplyAfter, 0);
            assertEq(receipt.generation, 1);
            assertEq(receipt.inceptionHash, generationOneInception);
            assertFalse(receipt.comparatorAvailable);
            assertFalse(receipt.comparatorClosureExact);

            (
                bytes32 operationDigest,
                uint64 generation,
                bytes32 inceptionHash,
                ComparatorSnapshot memory before,
                ComparatorSnapshot memory afterAttempt,
                bool updateRequested,
                ComparatorExitEvidence memory retirementEvidence,
                bool exactClosure
            ) = vault.comparatorRetirements(1);
            assertEq(operationDigest, receipt.technical.operationDigest);
            assertEq(generation, 1);
            assertEq(inceptionHash, generationOneInception);
            assertTrue(updateRequested);
            assertFalse(exactClosure);
            assertEq(before.passiveBasket0, 57);
            assertEq(before.passiveBasket1, 82);
            assertEq(before.benchmarkShares, 128);
            assertEq(before.actualRemainderTotal, 188);
            assertEq(before.syntheticRemainderTotal, 121);
            assertEq(before.generation, 1);
            assertEq(before.inceptionHash, generationOneInception);
            assertFalse(before.available);
            assertEq(afterAttempt.passiveBasket0, 57);
            assertEq(afterAttempt.passiveBasket1, 82);
            assertEq(afterAttempt.benchmarkShares, 128);
            assertEq(afterAttempt.actualRemainderTotal, 188);
            assertEq(afterAttempt.syntheticRemainderTotal, 121);
            assertFalse(afterAttempt.available);
            assertEq(uint256(retirementEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
            assertFalse(retirementEvidence.transitionApplied);
            assertEq(retirementEvidence.actualEntitlementQuote, 137);
            assertEq(retirementEvidence.actualWithdrawalQuote, 137);
            assertEq(retirementEvidence.syntheticBurn, 126);
            assertEq(retirementEvidence.syntheticWithdrawalRemainder, 22);

            InventorySnapshot memory cleared = vault.getInventory();
            assertEq(cleared.cash0, 0);
            assertEq(cleared.cash1, 0);
            assertEq(cleared.passiveBasket0, 0);
            assertEq(cleared.passiveBasket1, 0);
            assertEq(cleared.benchmarkShares, 0);
            assertEq(cleared.actualRemainderTotal, 0);
            assertEq(cleared.syntheticRemainderTotal, 0);
            assertEq(cleared.generation, 1);
            assertEq(cleared.inceptionHash, bytes32(0));
            assertFalse(cleared.comparatorAvailable);
            assertEq(vault.totalSupply(), 0);
            assertEq(vault.balanceOf(ALICE), 0);
            assertEq(token0.balanceOf(ALICE), alice0Before + 56);
            assertEq(token1.balanceOf(ALICE), alice1Before + 81);
            assertEq(token0.balanceOf(ALICE), initialAlice0);
            assertEq(token1.balanceOf(ALICE), initialAlice1);
            assertEq(token0.balanceOf(address(router)), 0);
            assertEq(token1.balanceOf(address(router)), 0);
            InceptionRecord memory historicalInception = vault.getInceptionRecord(1);
            assertEq(historicalInception.generation, 1);
            assertEq(historicalInception.inceptionHash, generationOneInception);
            assertEq(historicalInception.openingQuote, 100);
            assertEq(historicalInception.openingShares, 100);
        }

        // A fresh public inception creates generation 2 with a new hash and no
        // carry-over of either historical deposit accumulator.
        {
            DepositEvidence memory preview = vault.previewDeposit(1, 1, 2, openingMark);
            assertEq(preview.actualMint, 2);
            assertEq(preview.syntheticMint, 2);
            assertEq(preview.actualRemainder, 0);
            assertEq(preview.syntheticRemainder, 0);
            assertEq(preview.actualSupplyBefore, 0);
            assertEq(preview.benchmarkSupplyBefore, 0);
            assertEq(preview.generation, 2);
            assertTrue(preview.inceptionHash != generationOneInception);

            vm.prank(ALICE);
            DepositReceipt memory receipt = vault.deposit(1, 1, 2, openingMark);
            assertEq(receipt.actualMint, 2);
            assertEq(receipt.syntheticMint, 2);
            assertEq(receipt.actualSupplyAfter, 2);
            assertEq(receipt.benchmarkSupplyAfter, 2);
            assertEq(receipt.generation, 2);
            assertEq(receipt.inceptionHash, preview.inceptionHash);
            InventorySnapshot memory fresh = vault.getInventory();
            assertEq(fresh.cash0, 1);
            assertEq(fresh.cash1, 1);
            assertEq(fresh.passiveBasket0, 1);
            assertEq(fresh.passiveBasket1, 1);
            assertEq(fresh.benchmarkShares, 2);
            assertEq(fresh.actualRemainderTotal, 0);
            assertEq(fresh.syntheticRemainderTotal, 0);
            assertEq(fresh.generation, 2);
            assertEq(fresh.inceptionHash, preview.inceptionHash);
            assertTrue(fresh.comparatorAvailable);
            assertEq(vault.totalSupply(), 2);
            assertEq(vault.balanceOf(ALICE), 2);
            assertEq(token0.balanceOf(address(router)), 1);
            assertEq(token1.balanceOf(address(router)), 1);
            assertEq(token0.balanceOf(ALICE), initialAlice0 - 1);
            assertEq(token1.balanceOf(ALICE), initialAlice1 - 1);
            InceptionRecord memory freshInception = vault.getInceptionRecord();
            assertEq(freshInception.generation, 2);
            assertEq(freshInception.inceptionHash, preview.inceptionHash);
            assertEq(freshInception.openingQuote, 2);
            assertEq(freshInception.openingShares, 2);
            assertEq(vault.getInceptionRecord(1).inceptionHash, generationOneInception);
        }
    }
}
