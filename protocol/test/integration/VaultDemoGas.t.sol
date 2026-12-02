// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {console} from "forge-std/console.sol";
import {DirectExitTestBase, TestSwapRouter, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {DirectExitClaimSource} from "../fixtures/DirectExitAdversaries.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";
import {ExitClaimDescriptor, ExitObligationDescriptor} from "../../src/types/DirectExitTypes.sol";
import {
    CommonMark,
    ComparatorEvaluationStatus,
    DepositReceipt,
    InventorySnapshot,
    VaultExitReceipt
} from "../../src/types/VaultTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";

/// @notice Operation-gas instrumentation for the integrated demo's production Vault flows.
/// @dev Each record is emitted only after gasleft() samples immediately surrounding the real
///      external vault.deposit or vault.exit call. No Vault subclass or storage injection is used.
contract VaultDemoGasTest is DirectExitTestBase {
    bytes32 private constant CLAIM_ID = 0x7661756c742d64656d6f2d636c61696d2d300000000000000000000000000000;
    bytes32 private constant OBLIGATION_ID = 0x7661756c742d64656d6f2d6f626c69676174696f6e2d31000000000000000000;

    function _logOperationGas(string memory label, uint256 gasBefore, uint256 gasAfter) internal pure {
        assertTrue(bytes(label).length != 0, "empty gas label");
        assertGt(gasBefore, gasAfter, "non-positive operation gas");
        console.log(
            string.concat(
                "VAULT_DEMO_OP_GAS|label=",
                label,
                "|before=",
                vm.toString(gasBefore),
                "|after=",
                vm.toString(gasAfter),
                "|gas=",
                vm.toString(gasBefore - gasAfter)
            )
        );
    }

    function _measureDeposit(
        string memory label,
        uint256 amount0,
        uint256 amount1,
        uint256 minShares,
        CommonMark memory mark
    ) internal returns (DepositReceipt memory receipt) {
        vm.prank(ALICE);
        uint256 gasBefore = gasleft();
        receipt = vault.deposit(amount0, amount1, minShares, mark);
        uint256 gasAfter = gasleft();
        _logOperationGas(label, gasBefore, gasAfter);
    }

    function _measureExit(string memory label, VaultExitRequest memory request)
        internal
        returns (VaultExitReceipt memory receipt)
    {
        bytes memory data = _exitCalldata(request);
        vm.prank(request.shareOwner);
        uint256 gasBefore = gasleft();
        (bool ok, bytes memory result) = address(vault).call(data);
        uint256 gasAfter = gasleft();
        _logOperationGas(label, gasBefore, gasAfter);
        assertTrue(ok, string(result));
        receipt = abi.decode(result, (VaultExitReceipt));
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
        allocation.sourceIdentity = keccak256("vault-demo-gas-five-range");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(allocation);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(allocation, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function _swapPair() internal {
        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 8e18);
        token1.mint(address(swapper), 8e18);
        swapper.swapExactInput(hook.poolKey(), true, -1e18);
        swapper.swapExactInput(hook.poolKey(), false, -2e18);
    }

    function _finalizeAndReset() internal {
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
    }

    function _reset() internal {
        vm.prank(OWNER);
        hook.resetEpoch();
    }

    function _refreshRows(PlannedPosition[] memory rows, VaultExitReceipt memory receipt) internal pure {
        for (uint256 i; i < rows.length; ++i) {
            rows[i].liquidity = receipt.technical.legs[i].liquidityAfter;
        }
    }

    function _supportHash(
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
    {
        vm.prank(OWNER);
        (bool ok, bytes memory result) = address(vault)
            .call(
                abi.encodeWithSignature(
                    "configureExitSupport((bytes32,address,uint8,uint256)[],(bytes32,address,uint8,uint256)[])",
                    claims,
                    obligations
                )
            );
        assertTrue(ok, string(result));
    }

    function _assertCashSynchronized() internal view {
        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.cash0, token0.balanceOf(address(router)));
        assertEq(inventory.cash1, token1.balanceOf(address(router)));
    }

    function test_k0CanonicalDepositAndExitGas() public {
        CommonMark memory unitMark = _mark();
        DepositReceipt memory inception = _measureDeposit("k0_inception_deposit", 50, 50, 100, unitMark);
        assertEq(inception.actualMint, 100);
        assertEq(inception.syntheticMint, 100);
        assertEq(inception.generation, 1);

        CommonMark memory changedMark = _mark();
        changedMark.mark0 = 2e18;
        DepositReceipt memory nonDivisible = _measureDeposit("k0_later_non_divisible_deposit", 30, 76, 90, changedMark);
        assertEq(nonDivisible.actualMint, 90);
        assertEq(nonDivisible.syntheticMint, 90);
        assertEq(nonDivisible.evidence.actualRemainder, 100);
        assertEq(nonDivisible.evidence.syntheticRemainder, 100);

        VaultExitRequest memory exactRequest = _cashRequest(96, 190, 0, 0);
        exactRequest.updateComparator = true;
        exactRequest.comparatorMark = unitMark;
        exactRequest.minToken0Out = 40;
        exactRequest.minToken1Out = 63;
        VaultExitReceipt memory exact = _measureExit("k0_exact_partial_exit", exactRequest);
        assertEq(exact.technical.payout0, 40);
        assertEq(exact.technical.payout1, 63);
        assertEq(exact.comparatorEvidence.syntheticBurn, 95);
        assertEq(exact.comparatorEvidence.syntheticWithdrawalRemainder, 0);
        assertTrue(exact.comparatorEvidence.transitionApplied);
        assertTrue(exact.comparatorAvailable);

        DepositReceipt memory continued = _measureDeposit("k0_post_exact_partial_deposit", 17, 19, 32, unitMark);
        assertEq(continued.actualMint, 32);
        assertEq(continued.syntheticMint, 33);
        assertEq(continued.evidence.actualRemainder, 88);
        assertEq(continued.evidence.syntheticRemainder, 21);

        VaultExitRequest memory quarantineRequest = _cashRequest(3, 126, 1, 1);
        quarantineRequest.updateComparator = true;
        quarantineRequest.comparatorMark = unitMark;
        quarantineRequest.minToken0Out = 1;
        quarantineRequest.minToken1Out = 1;
        VaultExitReceipt memory quarantine = _measureExit("k0_quarantine_exit", quarantineRequest);
        assertEq(quarantine.technical.payout0, 1);
        assertEq(quarantine.technical.payout1, 1);
        assertEq(quarantine.comparatorEvidence.syntheticBurn, 1);
        assertEq(quarantine.comparatorEvidence.syntheticWithdrawalRemainder, 117);
        assertFalse(quarantine.comparatorEvidence.transitionApplied);
        assertFalse(quarantine.comparatorAvailable);

        VaultExitRequest memory fullRequest = _cashRequest(123, 123, 2, 2);
        fullRequest.updateComparator = true;
        fullRequest.comparatorMark = unitMark;
        fullRequest.minToken0Out = 56;
        fullRequest.minToken1Out = 81;
        VaultExitReceipt memory full = _measureExit("k0_full_exit", fullRequest);
        assertEq(full.technical.payout0, 56);
        assertEq(full.technical.payout1, 81);
        assertEq(full.technical.routerResidual0, 0);
        assertEq(full.technical.routerResidual1, 0);
        assertEq(full.actualSupplyAfter, 0);
        assertEq(full.benchmarkSupplyAfter, 0);
        assertFalse(full.comparatorClosureExact);
        assertEq(vault.totalSupply(), 0);
    }

    function test_k1ClaimsAndOwnerRemovalSyncGas() public {
        _measureDeposit("k1_inception_deposit", 100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenter();
        _swapPair();

        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({id: CLAIM_ID, source: address(source), tokenIndex: 0, expectedAmount: 5e18});
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](1);
        obligations[0] = ExitObligationDescriptor({id: OBLIGATION_ID, recipient: BOB, tokenIndex: 1, amount: 3e18});
        _configureSupport(claims, obligations);

        VaultExitRequest memory partialRequest = _requestWithPositions(50e18, 200e18, 0, 0, 1, rows);
        partialRequest.expectedSupportHash = _supportHash(0, claims, obligations);
        VaultExitReceipt memory partialReceipt = _measureExit("k1_partial_claims_obligations_exit", partialRequest);
        assertEq(partialReceipt.technical.collectedNonPositionClaim0, 5e18);
        assertEq(partialReceipt.technical.namedObligation1, 3e18);
        assertEq(partialReceipt.technical.legs.length, 1);
        assertTrue(partialReceipt.technical.legs[0].liquidityAfter != 0);
        assertEq(
            uint256(partialReceipt.comparatorEvidence.evaluationStatus),
            uint256(ComparatorEvaluationStatus.NOT_REQUESTED)
        );
        assertTrue(vault.consumedClaimIds(CLAIM_ID));
        assertTrue(vault.consumedObligationIds(OBLIGATION_ID));
        _refreshRows(rows, partialReceipt);

        _finalizeAndReset();
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        _reset();

        VaultExitReceipt memory sync = _measureExit("k1_owner_removal_k0_sync_exit", _cashRequest(75e18, 150e18, 1, 1));
        assertEq(sync.technical.sharesBurned, 75e18);
        assertFalse(sync.comparatorAvailable);
        _assertCashSynchronized();

        VaultExitReceipt memory full = _measureExit("k1_owner_removal_k0_full_exit", _cashRequest(75e18, 75e18, 2, 2));
        assertEq(full.technical.routerResidual0, 0);
        assertEq(full.technical.routerResidual1, 0);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_k5PartialAndOwnerRemovalFullGas() public {
        _measureDeposit("k5_inception_deposit", 100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openFive();
        _swapPair();

        VaultExitReceipt memory partialReceipt =
            _measureExit("k5_partial_exit", _requestWithPositions(50e18, 200e18, 0, 0, 2, rows));
        assertEq(partialReceipt.technical.legs.length, 5);
        assertTrue(partialReceipt.technical.collectedFee0 != 0);
        assertTrue(partialReceipt.technical.collectedFee1 != 0);
        assertEq(
            uint256(partialReceipt.comparatorEvidence.evaluationStatus),
            uint256(ComparatorEvaluationStatus.NOT_REQUESTED)
        );
        _refreshRows(rows, partialReceipt);

        PlannedPosition[5] memory fixedRows;
        for (uint256 i; i < 5; ++i) {
            fixedRows[i] = rows[i];
            assertTrue(rows[i].liquidity != 0);
        }
        _finalizeAndReset();
        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, fixedRows, 0, 0);
        _reset();

        VaultExitReceipt memory full = _measureExit("k5_owner_removal_k0_full_exit", _cashRequest(150e18, 150e18, 1, 1));
        assertEq(full.technical.routerResidual0, 0);
        assertEq(full.technical.routerResidual1, 0);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }
}
