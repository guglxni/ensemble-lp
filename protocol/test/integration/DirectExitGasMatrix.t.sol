// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitRepairBase} from "./DirectExitRepairBase.t.sol";
import {
    DirectExitAdversarialToken,
    DirectExitClaimSource,
    DirectExitComparatorVault
} from "../fixtures/DirectExitAdversaries.sol";
import {PlannedPosition} from "../../src/types/EnsembleTypes.sol";
import {ComparatorEvaluationStatus, DepositReceipt, VaultExitReceipt} from "../../src/types/VaultTypes.sol";
import {ExitClaimDescriptor, ExitObligationDescriptor} from "../../src/types/DirectExitTypes.sol";
import {VaultExitRequest} from "./DirectExitLifecycle.t.sol";

contract DirectExitGasMatrixTest is DirectExitRepairBase {
    function _measureExit(string memory label, VaultExitRequest memory request)
        internal
        returns (VaultExitReceipt memory receipt)
    {
        bytes memory data = _exitCalldata(request);
        vm.prank(request.shareOwner);
        uint256 gasBefore = gasleft();
        (bool ok, bytes memory result) = address(vault).call(data);
        uint256 used = gasBefore - gasleft();
        emit log_named_uint(label, used);
        assertTrue(ok, string(result));
        receipt = abi.decode(result, (VaultExitReceipt));
    }

    function _measureDeposit(string memory label, uint256 amount0, uint256 amount1)
        internal
        returns (DepositReceipt memory receipt)
    {
        bytes memory data = abi.encodeWithSignature(
            "deposit(uint256,uint256,uint256,(uint256,uint256,uint8,uint8,bytes32,uint64,uint64))",
            amount0,
            amount1,
            0,
            _mark()
        );
        vm.prank(ALICE);
        uint256 gasBefore = gasleft();
        (bool ok, bytes memory result) = address(vault).call(data);
        uint256 used = gasBefore - gasleft();
        emit log_named_uint(label, used);
        assertTrue(ok, string(result));
        receipt = abi.decode(result, (DepositReceipt));
    }

    function _configurePair(bytes32 tag)
        internal
        returns (ExitClaimDescriptor[] memory claims, ExitObligationDescriptor[] memory obligations)
    {
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        claims = new ExitClaimDescriptor[](2);
        claims[0] = ExitClaimDescriptor({
            id: keccak256(abi.encode(tag, "claim0")), source: address(source), tokenIndex: 0, expectedAmount: 11
        });
        claims[1] = ExitClaimDescriptor({
            id: keccak256(abi.encode(tag, "claim1")), source: address(source), tokenIndex: 1, expectedAmount: 13
        });
        obligations = new ExitObligationDescriptor[](2);
        obligations[0] = ExitObligationDescriptor({
            id: keccak256(abi.encode(tag, "obligation0")), recipient: BOB, tokenIndex: 0, amount: 2
        });
        obligations[1] = ExitObligationDescriptor({
            id: keccak256(abi.encode(tag, "obligation1")), recipient: BOB, tokenIndex: 1, amount: 3
        });
        (bool configured, bytes memory result) = _configureSupport(claims, obligations);
        assertTrue(configured, string(result));
    }

    function _measureSupportedPartial(string memory label, uint256 burn, PlannedPosition[] memory rows)
        internal
        returns (VaultExitReceipt memory receipt)
    {
        uint64 version = vault.exitSupportVersion();
        (ExitClaimDescriptor[] memory claims, ExitObligationDescriptor[] memory obligations) =
            _configurePair(keccak256(abi.encode(label, version)));
        VaultExitRequest memory request = _requestWithPositions(
            burn, vault.totalSupply(), vault.nextExitNonce(ALICE), version, rows.length == 1 ? 1 : 2, rows
        );
        request = _withSupportVersion(request, version, claims, obligations);
        receipt = _measureExit(label, request);
        _refreshRows(rows, receipt);
    }

    function test_gasClaimsObligationsDustRepeatedPartialsAndFullAfterPartials() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenterRepair();
        _swapPairRepair(1e18);
        VaultExitReceipt memory dust = _measureSupportedPartial("gas-k1-dust-claims-obligations", 100, rows);
        assertEq(dust.technical.legs[0].liquidityBurn, 0);
        _swapPairRepair(1.1e18);
        _measureSupportedPartial("gas-k1-repeat-partial-1", 25e18, rows);
        _swapPairRepair(1.2e18);
        _measureSupportedPartial("gas-k1-repeat-partial-2", 25e18, rows);
        _swapPairRepair(1.3e18);
        VaultExitReceipt memory full = _measureSupportedPartial("gas-k1-full-after-partials", vault.totalSupply(), rows);
        assertEq(full.technical.routerResidual0, 0);
        assertEq(full.technical.routerResidual1, 0);
        assertEq(vault.totalSupply(), 0);
    }

    function test_gasComparatorOutcomeMatrix() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        uint256 initial = vm.snapshotState();

        VaultExitReceipt memory exact =
            _measureExit("gas-comparator-exact-proportional", _markedRequest(50e18, 200e18, 0, 0));
        assertTrue(exact.comparatorEvidence.transitionApplied);
        _measureDeposit("gas-later-deposit-accumulator-continuation", 1e18, 1e18);

        vm.revertToState(initial);
        VaultExitReceipt memory zeroFlow = _measureExit("gas-comparator-zero-flow", _markedRequest(1, 200e18, 0, 0));
        assertEq(zeroFlow.comparatorEvidence.actualWithdrawalQuote, 0);
        assertTrue(zeroFlow.comparatorEvidence.transitionApplied);

        vm.revertToState(initial);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, 10, 0, 0);
        VaultExitReceipt memory zeroBurn =
            _measureExit("gas-comparator-zero-burn-quarantine", _markedRequest(5e18, 200e18, 0, 0));
        assertEq(zeroBurn.comparatorEvidence.syntheticBurn, 0);
        assertEq(zeroBurn.comparatorEvidence.syntheticWithdrawalRemainder, 50e18);
        assertFalse(zeroBurn.comparatorEvidence.transitionApplied);

        vm.revertToState(initial);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, 10, 0, 0);
        VaultExitReceipt memory remainder =
            _measureExit("gas-comparator-nonzero-burn-remainder", _markedRequest(15e18, 200e18, 0, 0));
        assertEq(remainder.comparatorEvidence.syntheticBurn, 1);
        assertEq(remainder.comparatorEvidence.syntheticWithdrawalRemainder, 50e18);
        assertFalse(remainder.comparatorEvidence.transitionApplied);

        vm.revertToState(initial);
        VaultExitReceipt memory notRequested =
            _measureExit("gas-comparator-not-requested", _cashRequest(50e18, 200e18, 0, 0));
        assertEq(
            uint256(notRequested.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.NOT_REQUESTED)
        );

        vm.revertToState(initial);
        VaultExitRequest memory invalidRequest = _markedRequest(50e18, 200e18, 0, 0);
        invalidRequest.comparatorMark.mark0 = 0;
        VaultExitReceipt memory invalid = _measureExit("gas-comparator-invalid-mark-unavailable", invalidRequest);
        assertEq(uint256(invalid.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.UNAVAILABLE));

        vm.revertToState(initial);
        uint256 tokenAmount = uint256(1) << 249;
        token0.mint(address(router), tokenAmount - token0.balanceOf(address(router)));
        token1.mint(address(router), tokenAmount - token1.balanceOf(address(router)));
        uint256 actualSupply = uint256(1) << 250;
        DirectExitComparatorVault(address(vault)).setActualSharesForTest(ALICE, actualSupply);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(1, 1, uint256(1) << 200, 120, 50);
        VaultExitReceipt memory forcedRevert = _measureExit(
            "gas-comparator-forced-revert-overflow", _markedRequest(uint256(1) << 200, actualSupply, 0, 0)
        );
        assertEq(
            uint256(forcedRevert.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.UNAVAILABLE)
        );

        vm.revertToState(initial);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(1, 1, 1, 0, 0);
        VaultExitReceipt memory rejected =
            _measureExit("gas-comparator-evaluated-leg-rejection", _markedRequest(50e18, 200e18, 0, 0));
        assertEq(uint256(rejected.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
        assertFalse(rejected.comparatorEvidence.transitionApplied);

        vm.revertToState(initial);
        VaultExitReceipt memory closure =
            _measureExit("gas-comparator-exact-closure", _markedRequest(200e18, 200e18, 0, 0));
        assertTrue(closure.comparatorClosureExact);

        vm.revertToState(initial);
        DirectExitComparatorVault(address(vault)).setComparatorForTest(100e18, 100e18, 200e18, 1, 1);
        VaultExitReceipt memory history = _measureExit(
            "gas-comparator-nonzero-deposit-history-closure-failure", _markedRequest(200e18, 200e18, 0, 0)
        );
        assertFalse(history.comparatorClosureExact);
        assertEq(uint256(history.comparatorEvidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
    }

    function test_gasOwnerRemovalK0RecoveryMatrix() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        uint256 initial = vm.snapshotState();

        _openCenterRepair();
        _finalizeRepair();
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        _resetRepair();
        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        VaultExitReceipt memory center =
            _measureExit("gas-center-removal-k0-remaining-sync", _markedRequest(10e18, 200e18, 0, 0));
        assertTrue(center.comparatorEvidence.transitionApplied);

        vm.revertToState(initial);
        _openCenterRepair();
        _finalizeRepair();
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        _resetRepair();
        _measureExit("gas-center-removal-k0-last-holder-full", _markedRequest(200e18, 200e18, 0, 0));
        DepositReceipt memory fresh = _measureDeposit("gas-owner-removal-fresh-inception-deposit", 50e18, 50e18);
        assertEq(fresh.generation, 2);

        vm.revertToState(initial);
        PlannedPosition[] memory rows = _openFiveRepair();
        PlannedPosition[5] memory fixedRows;
        for (uint256 i; i < 5; ++i) {
            fixedRows[i] = rows[i];
        }
        _finalizeRepair();
        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, fixedRows, 0, 0);
        _resetRepair();
        token0.mint(address(router), 3);
        token1.mint(address(router), 3);
        VaultExitReceipt memory five =
            _measureExit("gas-five-removal-k0-remaining-sync", _markedRequest(10e18, 200e18, 0, 0));
        assertTrue(five.comparatorEvidence.transitionApplied);
    }

    function _etchCounted(bool zero) internal returns (DirectExitAdversarialToken counted) {
        string memory name_ = zero ? token0.name() : token1.name();
        string memory symbol_ = zero ? token0.symbol() : token1.symbol();
        uint8 decimals_ = zero ? token0.decimals() : token1.decimals();
        DirectExitAdversarialToken implementation =
            new DirectExitAdversarialToken(name_, symbol_, decimals_, address(router), BOB);
        address target = zero ? address(token0) : address(token1);
        vm.etch(target, address(implementation).code);
        counted = DirectExitAdversarialToken(target);
        counted.setMode(DirectExitAdversarialToken.Mode.COUNTED);
    }

    function test_gasAdversarialTokenMatrixSeparateLabels() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        uint256 initial = vm.snapshotState();
        DirectExitAdversarialToken counted0 = _etchCounted(true);
        DirectExitAdversarialToken counted1 = _etchCounted(false);
        _measureExit("gas-adversarial-token-k0-partial", _cashRequest(50e18, 200e18, 0, 0));
        _measureExit("gas-adversarial-token-k0-full", _cashRequest(150e18, 150e18, 1, 1));
        assertTrue(counted0.transferCounter() != 0);
        assertTrue(counted1.transferCounter() != 0);

        vm.revertToState(initial);
        PlannedPosition[] memory rows = _openCenterRepair();
        counted0 = _etchCounted(true);
        counted1 = _etchCounted(false);
        VaultExitReceipt memory partialReceipt =
            _measureExit("gas-adversarial-token-k1-partial", _requestWithPositions(50e18, 200e18, 0, 0, 1, rows));
        _refreshRows(rows, partialReceipt);
        _measureExit("gas-adversarial-token-k1-full", _requestWithPositions(150e18, 150e18, 1, 1, 1, rows));
        assertTrue(counted0.transferCounter() != 0);
        assertTrue(counted1.transferCounter() != 0);
    }
}
