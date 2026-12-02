// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {DirectExitComparatorVault} from "../fixtures/DirectExitAdversaries.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {Inventory} from "../../src/libraries/Inventory.sol";
import {DirectExitComparatorMath, ComparatorExitComputation} from "../../src/libraries/DirectExitComparatorMath.sol";
import {DirectExitReceipt} from "../../src/types/DirectExitTypes.sol";
import {
    ComparatorEvaluationStatus,
    ComparatorExitEvidence,
    ComparatorSnapshot,
    DepositEvidence,
    InventorySnapshot,
    VaultExitReceipt
} from "../../src/types/VaultTypes.sol";

contract DirectExitComparatorTest is DirectExitTestBase {
    function _createVault() internal override returns (EnsembleVault) {
        return new DirectExitComparatorVault(router, hook, _quoteDecimals());
    }

    function _quoteDecimals() internal pure override returns (uint8) {
        return 18;
    }

    function _openGeneration(uint256 syntheticSupply) internal {
        vm.prank(ALICE);
        vault.deposit(50e18, 50e18, 100e18, _mark());
        DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, syntheticSupply, 0, 0);
    }

    function _comparatorRequest(uint256 burn, uint256 supply, uint64 nonce, uint64 version)
        internal
        view
        returns (VaultExitRequest memory request)
    {
        request = _cashRequest(burn, supply, nonce, version);
        request.updateComparator = true;
        request.comparatorMark = _mark();
    }

    function test_zeroSyntheticBurnWithdrawalQuarantinesWithoutDilution() public {
        _openGeneration(10);
        InventorySnapshot memory before = vault.getInventory();
        (bool ok, bytes memory result) = _exit(_comparatorRequest(5e18, 100e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertFalse(receipt.comparatorEvidence.transitionApplied);
        assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 5e18);
        assertEq(receipt.comparatorEvidence.syntheticBurn, 0);
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 50e18);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, before.passiveBasket0);
        assertEq(afterExit.passiveBasket1, before.passiveBasket1);
        assertEq(afterExit.benchmarkShares, 10);
        assertEq(afterExit.actualRemainderTotal, before.actualRemainderTotal);
        assertEq(afterExit.syntheticRemainderTotal, before.syntheticRemainderTotal);
        assertFalse(afterExit.comparatorAvailable);
        vm.expectRevert(Inventory.ComparatorUnavailable.selector);
        vault.previewDeposit(1e18, 1e18, 0, _mark());
    }

    function test_nonzeroBurnWithNonzeroWithdrawalRemainderQuarantines() public {
        _openGeneration(10);
        (bool ok, bytes memory result) = _exit(_comparatorRequest(15e18, 100e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertFalse(receipt.comparatorEvidence.transitionApplied);
        assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 15e18);
        assertEq(receipt.comparatorEvidence.syntheticBurn, 1);
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 50e18);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, 50e18);
        assertEq(afterExit.passiveBasket1, 50e18);
        assertEq(afterExit.benchmarkShares, 10);
        assertFalse(afterExit.comparatorAvailable);
    }

    function test_exactProportionalWithdrawalPreservesNavAndAllowsLaterDeposit() public {
        _openGeneration(10);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, 10, 120, 50);
        (bool ok, bytes memory result) = _exit(_comparatorRequest(10e18, 100e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertTrue(receipt.comparatorEvidence.transitionApplied);
        assertEq(receipt.comparatorEvidence.actualEntitlementQuote, 10e18);
        assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 10e18);
        assertEq(receipt.comparatorEvidence.actualWithdrawalResidue, 0);
        assertEq(receipt.comparatorEvidence.syntheticBurn, 1);
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.cash0, 45e18);
        assertEq(afterExit.cash1, 45e18);
        assertEq(afterExit.passiveBasket0, 45e18);
        assertEq(afterExit.passiveBasket1, 45e18);
        assertEq(afterExit.benchmarkShares, 9);
        assertEq(afterExit.actualRemainderTotal, 120);
        assertEq(afterExit.syntheticRemainderTotal, 50);
        assertTrue(afterExit.comparatorAvailable);

        DepositEvidence memory preview = vault.previewDeposit(5e18, 5e18, 0, _mark());
        assertEq(preview.actualMint, 10e18);
        assertEq(preview.syntheticMint, 1);
        vm.prank(ALICE);
        vault.deposit(5e18, 5e18, 0, _mark());
        assertEq(vault.totalSupply(), 100e18);
        assertEq(vault.getInventory().benchmarkShares, 10);
    }

    function test_repeatedTinyWithdrawalsCannotDrainAvailableGeneration() public {
        _openGeneration(10);
        (bool firstOk, bytes memory firstResult) = _exit(_comparatorRequest(5e18, 100e18, 0, 0));
        assertTrue(firstOk, string(firstResult));
        (bool secondOk, bytes memory secondResult) = _exit(_comparatorRequest(5e18, 95e18, 1, 1));
        assertTrue(secondOk, string(secondResult));
        VaultExitReceipt memory second = abi.decode(secondResult, (VaultExitReceipt));
        assertEq(uint256(second.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertFalse(second.comparatorEvidence.transitionApplied);
        assertEq(second.comparatorEvidence.syntheticWithdrawalRemainder, 50e18);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, 50e18);
        assertEq(afterExit.passiveBasket1, 50e18);
        assertEq(afterExit.benchmarkShares, 10);
        assertFalse(afterExit.comparatorAvailable);
    }

    function test_invalidExactProportionalAttemptThenFullExitClearsAndReincepts() public {
        _openGeneration(10);
        (bool partialOk,) = _exit(_comparatorRequest(5e18, 100e18, 0, 0));
        assertTrue(partialOk);
        (bool fullOk, bytes memory fullResult) = _exit(_comparatorRequest(95e18, 95e18, 1, 1));
        assertTrue(fullOk, string(fullResult));
        VaultExitReceipt memory full = abi.decode(fullResult, (VaultExitReceipt));
        assertEq(uint256(full.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertFalse(full.comparatorEvidence.transitionApplied);
        assertEq(full.comparatorEvidence.syntheticBurn, 9);
        assertEq(full.comparatorEvidence.syntheticWithdrawalRemainder, 50e18);
        InventorySnapshot memory cleared = vault.getInventory();
        assertEq(cleared.passiveBasket0, 0);
        assertEq(cleared.passiveBasket1, 0);
        assertEq(cleared.benchmarkShares, 0);
        assertEq(cleared.actualRemainderTotal, 0);
        assertEq(cleared.syntheticRemainderTotal, 0);
        assertEq(cleared.inceptionHash, bytes32(0));
        assertFalse(cleared.comparatorAvailable);

        DepositEvidence memory preview = vault.previewDeposit(1e18, 1e18, 0, _mark());
        assertEq(preview.generation, 2);
        vm.prank(ALICE);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.getInventory().generation, 2);
        assertTrue(vault.getInventory().comparatorAvailable);
    }

    function test_exactFullComparatorClosureAndFailureControls() public {
        uint256 initial = vm.snapshotState();
        _openGeneration(100e18);
        (bool fullOk, bytes memory fullResult) = _exit(_comparatorRequest(100e18, 100e18, 0, 0));
        assertTrue(fullOk, string(fullResult));
        VaultExitReceipt memory full = abi.decode(fullResult, (VaultExitReceipt));
        assertTrue(full.comparatorEvidence.transitionApplied);
        assertTrue(full.comparatorClosureExact);
        assertEq(full.comparatorEvidence.syntheticBurn, 100e18);
        assertEq(full.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertFalse(full.comparatorAvailable);
        DepositEvidence memory preview = vault.previewDeposit(1e18, 1e18, 0, _mark());
        assertEq(preview.generation, 2);

        for (uint256 scenario; scenario < 3; ++scenario) {
            vm.revertToState(initial);
            _openGeneration(100e18);
            if (scenario == 0) {
                DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, 100e18, 1, 0);
            } else if (scenario == 1) {
                DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, 100e18, 0, 1);
            } else {
                DirectExitComparatorVault(address(vault)).setComparatorForTest(30e18, 30e18, 10, 0, 0);
            }
            (bool failureOk, bytes memory failureResult) = _exit(_comparatorRequest(100e18, 100e18, 0, 0));
            assertTrue(failureOk, string(failureResult));
            VaultExitReceipt memory failure = abi.decode(failureResult, (VaultExitReceipt));
            assertEq(
                uint256(failure.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED)
            );
            assertFalse(failure.comparatorEvidence.transitionApplied);
            assertFalse(failure.comparatorClosureExact);
            if (scenario == 2) {
                assertEq(failure.comparatorEvidence.syntheticBurn, 16);
                assertEq(failure.comparatorEvidence.syntheticWithdrawalRemainder, 40e18);
            }
            (
                ,,,
                ComparatorSnapshot memory before,
                ComparatorSnapshot memory afterAttempt,,
                ComparatorExitEvidence memory retirementEvidence,
                bool exactClosure
            ) = vault.comparatorRetirements(1);
            assertFalse(exactClosure);
            assertEq(uint256(retirementEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
            assertEq(afterAttempt.passiveBasket0, before.passiveBasket0);
            assertEq(afterAttempt.benchmarkShares, before.benchmarkShares);
            if (scenario == 0) assertEq(afterAttempt.actualRemainderTotal, 1);
            if (scenario == 1) assertEq(afterAttempt.syntheticRemainderTotal, 1);
            assertEq(vault.getInventory().passiveBasket0, 0);
            assertEq(vault.getInventory().benchmarkShares, 0);
            assertEq(vault.getInventory().actualRemainderTotal, 0);
            assertEq(vault.getInventory().syntheticRemainderTotal, 0);
            assertEq(vault.previewDeposit(1e18, 1e18, 0, _mark()).generation, 2);
        }

        DirectExitReceipt memory technical;
        technical.totalSharesBefore = 100;
        technical.sharesBurned = 100;
        technical.preExitFreeCash0 = 50;
        technical.preExitFreeCash1 = 50;
        technical.payout0 = 50;
        technical.payout1 = 50;
        Inventory.State memory state;
        state.passiveBasket0 = 50;
        state.passiveBasket1 = 50;
        state.benchmarkShares = 100;
        state.generation = 1;
        state.inceptionHash = bytes32(uint256(1));
        state.comparatorAvailable = true;
        ComparatorExitComputation memory exact =
            DirectExitComparatorMath.evaluate(technical, _mark(), state, state.inceptionHash, 18, 18, 18);
        assertTrue(exact.applied);
        for (uint256 scenario; scenario < 6; ++scenario) {
            technical.payout0 = 50;
            technical.payout1 = 50;
            state.passiveBasket0 = 50;
            state.passiveBasket1 = 50;
            state.benchmarkShares = 100;
            state.actualRemainderTotal = 0;
            state.syntheticRemainderTotal = 0;
            if (scenario == 0) {
                technical.payout0 = 49;
                state.passiveBasket0 = 49;
                state.benchmarkShares = 99;
            } else if (scenario == 1) {
                technical.payout0 = 25;
                technical.payout1 = 25;
            } else if (scenario == 2) {
                state.passiveBasket0 = 30;
                state.passiveBasket1 = 30;
                state.benchmarkShares = 10;
            } else if (scenario == 3) {
                state.actualRemainderTotal = 1;
            } else if (scenario == 4) {
                state.syntheticRemainderTotal = 1;
            } else {
                state.passiveBasket0 = 51;
                state.benchmarkShares = 101;
            }
            ComparatorExitComputation memory rejected =
                DirectExitComparatorMath.evaluate(technical, _mark(), state, state.inceptionHash, 18, 18, 18);
            assertEq(uint256(rejected.evidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
            assertFalse(rejected.applied);
            assertFalse(rejected.evidence.transitionApplied);
            if (scenario == 0) assertEq(rejected.evidence.actualWithdrawalResidue, 1);
            if (scenario == 1) assertEq(rejected.postSupply, 50);
            if (scenario == 2) assertEq(rejected.evidence.syntheticWithdrawalRemainder, 40);
            if (scenario == 5) assertEq(rejected.postBasket0, 1);
        }
    }

    function test_invalidComparatorNeverRevertsTechnicalExit() public {
        _openGeneration(10);
        VaultExitRequest memory request = _comparatorRequest(5e18, 100e18, 0, 0);
        request.comparatorMark.mark0 = 0;
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.UNAVAILABLE));
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertEq(vault.totalSupply(), 95e18);
        assertFalse(vault.getInventory().comparatorAvailable);
        assertEq(vault.getInventory().benchmarkShares, 10);
    }

    function test_partialExitWithoutComparatorUpdateQuarantinesBenchmark() public {
        _openGeneration(10);
        (bool ok, bytes memory result) = _exit(_cashRequest(5e18, 100e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(
            uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.NOT_REQUESTED)
        );
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, 50e18);
        assertEq(afterExit.passiveBasket1, 50e18);
        assertEq(afterExit.benchmarkShares, 10);
        assertFalse(afterExit.comparatorAvailable);
        vm.expectRevert(Inventory.ComparatorUnavailable.selector);
        vault.previewDeposit(1e18, 1e18, 0, _mark());
    }

    function test_perExitWithdrawalEvidenceIsMarkBoundAndNeverCumulative() public {
        _openGeneration(12);
        token0.burn(address(router), token0.balanceOf(address(router)) - 6);
        token1.burn(address(router), token1.balanceOf(address(router)) - 6);
        DirectExitComparatorVault comparatorVault = DirectExitComparatorVault(address(vault));
        comparatorVault.setActualSharesForTest(ALICE, 4);
        comparatorVault.setComparatorForTest(6, 6, 12, 120, 50);

        (bool firstOk, bytes memory firstResult) = _exit(_comparatorRequest(1, 4, 0, 0));
        assertTrue(firstOk, string(firstResult));
        VaultExitReceipt memory first = abi.decode(firstResult, (VaultExitReceipt));
        assertEq(first.comparatorEvidence.actualEntitlementQuote, 3);
        assertEq(first.comparatorEvidence.actualWithdrawalQuote, 2);
        assertEq(first.comparatorEvidence.actualWithdrawalResidue, 1);
        assertEq(first.comparatorEvidence.syntheticBurn, 2);
        assertEq(first.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertTrue(first.comparatorEvidence.transitionApplied);
        assertEq(first.comparatorEvidence.mark.mark0, 1e18);
        InventorySnapshot memory middle = vault.getInventory();
        assertEq(middle.passiveBasket0, 5);
        assertEq(middle.passiveBasket1, 5);
        assertEq(middle.benchmarkShares, 10);
        assertEq(middle.actualRemainderTotal, 120);
        assertEq(middle.syntheticRemainderTotal, 50);
        assertTrue(middle.comparatorAvailable);

        VaultExitRequest memory secondRequest = _comparatorRequest(1, 3, 1, 1);
        secondRequest.comparatorMark.mark0 = 2e18;
        (bool secondOk, bytes memory secondResult) = _exit(secondRequest);
        assertTrue(secondOk, string(secondResult));
        VaultExitReceipt memory second = abi.decode(secondResult, (VaultExitReceipt));
        assertEq(second.comparatorEvidence.actualEntitlementQuote, 5);
        assertEq(second.comparatorEvidence.actualWithdrawalQuote, 3);
        assertEq(second.comparatorEvidence.actualWithdrawalResidue, 2);
        assertEq(second.comparatorEvidence.syntheticBurn, 2);
        assertEq(second.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertTrue(second.comparatorEvidence.transitionApplied);
        assertEq(second.comparatorEvidence.mark.mark0, 2e18);
        InventorySnapshot memory end = vault.getInventory();
        assertEq(end.passiveBasket0, 4);
        assertEq(end.passiveBasket1, 4);
        assertEq(end.benchmarkShares, 8);
        assertEq(end.actualRemainderTotal, 120);
        assertEq(end.syntheticRemainderTotal, 50);
        assertTrue(end.comparatorAvailable);
    }

    function test_crossFlowOverflowZeroFlowAndZeroResidueControls() public {
        uint256 initial = vm.snapshotState();
        _openGeneration(2);
        token0.burn(address(router), token0.balanceOf(address(router)) - 2);
        token1.burn(address(router), token1.balanceOf(address(router)) - 2);
        DirectExitComparatorVault comparatorVault = DirectExitComparatorVault(address(vault));
        comparatorVault.setActualSharesForTest(ALICE, 3);
        comparatorVault.setComparatorForTest(2, 2, 2, 120, 50);
        (bool ok, bytes memory result) = _exit(_comparatorRequest(1, 3, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(receipt.technical.payout0, 0);
        assertEq(receipt.technical.payout1, 0);
        assertEq(receipt.comparatorEvidence.actualEntitlementQuote, 1);
        assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 0);
        assertEq(receipt.comparatorEvidence.actualWithdrawalResidue, 1);
        assertEq(receipt.comparatorEvidence.syntheticBurn, 0);
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertTrue(receipt.comparatorEvidence.transitionApplied);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, 2);
        assertEq(afterExit.passiveBasket1, 2);
        assertEq(afterExit.benchmarkShares, 2);
        assertEq(afterExit.actualRemainderTotal, 120);
        assertEq(afterExit.syntheticRemainderTotal, 50);
        assertTrue(afterExit.comparatorAvailable);

        vm.revertToState(initial);
        _openGeneration(10);
        comparatorVault = DirectExitComparatorVault(address(vault));
        comparatorVault.setComparatorForTest(0, 0, 10, 120, 50);
        (bool zeroDenominatorOk, bytes memory zeroDenominatorResult) = _exit(_comparatorRequest(5e18, 100e18, 0, 0));
        assertTrue(zeroDenominatorOk, string(zeroDenominatorResult));
        VaultExitReceipt memory zeroDenominator = abi.decode(zeroDenominatorResult, (VaultExitReceipt));
        assertEq(
            uint256(zeroDenominator.comparatorEvidence.evaluationStatus),
            uint256(ComparatorEvaluationStatus.UNAVAILABLE)
        );
        assertEq(vault.totalSupply(), 95e18);
        assertEq(vault.getInventory().benchmarkShares, 10);
        assertEq(vault.getInventory().actualRemainderTotal, 120);
        assertEq(vault.getInventory().syntheticRemainderTotal, 50);

        vm.revertToState(initial);
        _openGeneration(2);
        uint256 tokenAmount = uint256(1) << 249;
        token0.mint(address(router), tokenAmount - token0.balanceOf(address(router)));
        token1.mint(address(router), tokenAmount - token1.balanceOf(address(router)));
        uint256 actualSupply = uint256(1) << 250;
        comparatorVault = DirectExitComparatorVault(address(vault));
        comparatorVault.setActualSharesForTest(ALICE, actualSupply);
        comparatorVault.setComparatorForTest(1, 1, uint256(1) << 200, 120, 50);
        uint256 overflowBurn = uint256(1) << 200;
        (bool overflowOk, bytes memory overflowResult) = _exit(_comparatorRequest(overflowBurn, actualSupply, 0, 0));
        assertTrue(overflowOk, string(overflowResult));
        VaultExitReceipt memory overflow = abi.decode(overflowResult, (VaultExitReceipt));
        assertEq(uint256(overflow.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.UNAVAILABLE));
        assertEq(vault.totalSupply(), actualSupply - overflowBurn);
        assertEq(vault.getInventory().benchmarkShares, uint256(1) << 200);
        assertEq(vault.getInventory().actualRemainderTotal, 120);
        assertEq(vault.getInventory().syntheticRemainderTotal, 50);
    }

    function test_comparatorFullWidthMulDivMulModAndTokenLegBounds() public {
        _openGeneration(10);
        uint256 tokenAmount = uint256(1) << 249;
        token0.mint(address(router), tokenAmount - token0.balanceOf(address(router)));
        token1.mint(address(router), tokenAmount - token1.balanceOf(address(router)));
        uint256 actualSupply = uint256(1) << 250;
        DirectExitComparatorVault comparatorVault = DirectExitComparatorVault(address(vault));
        comparatorVault.setActualSharesForTest(ALICE, actualSupply);
        comparatorVault.setComparatorForTest(tokenAmount, tokenAmount, uint256(1) << 100, 120, 50);
        (bool ok, bytes memory result) = _exit(_comparatorRequest(uint256(1) << 200, actualSupply, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(receipt.technical.payout0, uint256(1) << 199);
        assertEq(receipt.technical.payout1, uint256(1) << 199);
        assertEq(receipt.comparatorEvidence.actualEntitlementQuote, uint256(1) << 200);
        assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, uint256(1) << 200);
        assertEq(receipt.comparatorEvidence.actualWithdrawalResidue, 0);
        assertEq(receipt.comparatorEvidence.syntheticBurn, uint256(1) << 50);
        assertEq(receipt.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertTrue(receipt.comparatorEvidence.transitionApplied);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, tokenAmount - (uint256(1) << 199));
        assertEq(afterExit.passiveBasket1, tokenAmount - (uint256(1) << 199));
        assertEq(afterExit.benchmarkShares, (uint256(1) << 100) - (uint256(1) << 50));
        uint256 quoteBefore = uint256(1) << 250;
        uint256 quoteAfter = quoteBefore - (uint256(1) << 200);
        assertEq(quoteBefore / (uint256(1) << 100), quoteAfter / afterExit.benchmarkShares);
        assertEq(afterExit.actualRemainderTotal, 120);
        assertEq(afterExit.syntheticRemainderTotal, 50);
        assertTrue(afterExit.comparatorAvailable);
    }

    function test_comparatorTokenLegBoundsRejectWithoutTechnicalRevert() public {
        _openGeneration(10);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(1e18, 1e18, 2e18, 120, 50);
        (bool ok, bytes memory result) = _exit(_comparatorRequest(10e18, 100e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertFalse(receipt.comparatorEvidence.transitionApplied);
        assertEq(receipt.comparatorEvidence.actualWithdrawalQuote, 10e18);
        InventorySnapshot memory afterExit = vault.getInventory();
        assertEq(afterExit.passiveBasket0, 1e18);
        assertEq(afterExit.passiveBasket1, 1e18);
        assertEq(afterExit.benchmarkShares, 2e18);
        assertEq(afterExit.actualRemainderTotal, 120);
        assertEq(afterExit.syntheticRemainderTotal, 50);
        assertFalse(afterExit.comparatorAvailable);
    }

    function test_fullExitWithoutComparatorUpdateClearsAndReincepts() public {
        _openGeneration(10);
        (bool ok, bytes memory result) = _exit(_cashRequest(100e18, 100e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(
            uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.NOT_REQUESTED)
        );
        assertFalse(receipt.comparatorClosureExact);
        (
            ,,,
            ComparatorSnapshot memory before,
            ComparatorSnapshot memory afterAttempt,
            bool updateRequested,
            ComparatorExitEvidence memory retirementEvidence,
            bool exactClosure
        ) = vault.comparatorRetirements(1);
        assertEq(before.passiveBasket0, 50e18);
        assertEq(afterAttempt.passiveBasket0, 50e18);
        assertEq(afterAttempt.benchmarkShares, 10);
        assertFalse(updateRequested);
        assertEq(uint256(retirementEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.NOT_REQUESTED));
        assertFalse(exactClosure);
        InventorySnapshot memory cleared = vault.getInventory();
        assertEq(cleared.passiveBasket0, 0);
        assertEq(cleared.benchmarkShares, 0);
        assertEq(cleared.inceptionHash, bytes32(0));
        vm.prank(ALICE);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.getInventory().generation, 2);
    }

    function test_fullExitInvalidMarksClearAndReincept() public {
        for (uint256 i; i < 5; ++i) {
            _openGeneration(10);
            // The loop bound is five, so both conversions fit uint64.
            // forge-lint: disable-next-line(unsafe-typecast)
            VaultExitRequest memory request = _comparatorRequest(100e18, 100e18, uint64(i), uint64(i));
            if (i == 0) request.comparatorMark.observedAt = uint64(block.timestamp - 101);
            if (i == 1) request.comparatorMark.observedAt = uint64(block.timestamp + 1);
            if (i == 2) request.comparatorMark.mark0 = 0;
            if (i == 3) request.comparatorMark.quoteDecimals = 17;
            if (i == 4) request.comparatorMark.sourceIdentity = bytes32(0);
            (bool ok, bytes memory result) = _exit(request);
            assertTrue(ok, string(result));
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            assertEq(
                uint256(receipt.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.UNAVAILABLE)
            );
            assertEq(vault.totalSupply(), 0);
            assertEq(vault.getInventory().passiveBasket0, 0);
            assertEq(vault.getInventory().benchmarkShares, 0);
            assertFalse(vault.getInventory().comparatorAvailable);
        }
        vm.prank(ALICE);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.getInventory().generation, 6);
    }
}
