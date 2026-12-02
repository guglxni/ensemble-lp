// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {console} from "forge-std/console.sol";
import {
    DirectExitTestBase,
    ExitClaimDescriptor,
    ExitObligationDescriptor,
    VaultExitRequest
} from "./DirectExitLifecycle.t.sol";
import {DirectExitClaimSource} from "../fixtures/DirectExitAdversaries.sol";
import {
    VaultDemoReentrantClaimSource,
    VaultDemoDirectLibraryCaller
} from "../fixtures/VaultDemoNegativeAdversaries.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {DirectExitExecution} from "../../src/libraries/DirectExitExecution.sol";
import {Inventory} from "../../src/libraries/Inventory.sol";
import {ReturnAccounting} from "../../src/libraries/ReturnAccounting.sol";
import {DirectExitOperation, DirectExitRequest} from "../../src/types/DirectExitTypes.sol";
import {CommonMark} from "../../src/types/VaultTypes.sol";
import {PlannedPosition, AllocationPlan, AllocationRequest, PolicyRecord} from "../../src/types/EnsembleTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";

/// @notice Isolated fresh-EVM negatives for integrated-demo design section 10.2.
contract VaultDemoNegativeTest is DirectExitTestBase {
    string internal constant TEST_SUITE = "test/integration/VaultDemoNegative.t.sol:VaultDemoNegativeTest::";

    struct NegativeSpec {
        string label;
        string testName;
        address target;
        bytes data;
        address caller;
        bytes expectedRevert;
        string reason;
        string recovery;
        string control;
    }

    function _stateHash() internal view returns (bytes32) {
        uint64 epoch = hook.getState().epoch;
        bytes32 vaultState = keccak256(
            abi.encode(
                vault.totalSupply(),
                vault.balanceOf(ALICE),
                vault.nextExitNonce(ALICE),
                vault.exitSupportVersion(),
                vault.exitSupportHash(),
                vault.getInventory(),
                hook.getState(),
                hook.centerPosition(epoch),
                router.fiveRangeAllocationActive(epoch),
                router.fiveRangeCurrentPositionSetHash(epoch)
            )
        );
        bytes32 tokenState = keccak256(
            abi.encode(
                token0.balanceOf(address(router)),
                token1.balanceOf(address(router)),
                token0.balanceOf(ALICE),
                token1.balanceOf(ALICE),
                token0.balanceOf(BOB),
                token1.balanceOf(BOB),
                token0.totalSupply(),
                token1.totalSupply()
            )
        );
        return keccak256(abi.encode(vaultState, tokenState));
    }

    function _logNegative(NegativeSpec memory spec, bytes memory revertData, bytes32 preState, bytes32 postState)
        internal
        pure
    {
        string memory line = string.concat("VAULT_DEMO_NEGATIVE|label=", spec.label);
        line = string.concat(line, "|test=", TEST_SUITE, spec.testName);
        line = string.concat(line, "|calldata=", vm.toString(spec.data));
        line = string.concat(line, "|calldataHash=", vm.toString(keccak256(spec.data)));
        bytes memory selectorBytes = abi.encodePacked(bytes4(revertData));
        line = string.concat(line, "|revertSelector=", vm.toString(selectorBytes));
        line = string.concat(line, "|revertReason=", spec.reason);
        line = string.concat(line, "|preStateHash=", vm.toString(preState));
        line = string.concat(line, "|postStateHash=", vm.toString(postState));
        line = string.concat(line, "|noPartialMutation=true|recovery=", spec.recovery);
        line = string.concat(line, "|control=", spec.control);
        console.log(line);
    }

    function _runNegative(NegativeSpec memory spec) internal {
        bytes32 before = _stateHash();
        vm.prank(spec.caller);
        (bool ok, bytes memory result) = spec.target.call(spec.data);
        assertFalse(ok, string(result));
        assertEq(bytes4(result), bytes4(spec.expectedRevert), spec.reason);
        assertEq(keccak256(result), keccak256(spec.expectedRevert), spec.reason);
        bytes32 postState = _stateHash();
        assertEq(postState, before, "partial mutation");
        _logNegative(spec, result, before, postState);
    }

    function _expectNegative(
        string memory label,
        string memory testName,
        address target,
        bytes memory data,
        address caller,
        bytes4 selector,
        string memory reason
    ) internal {
        NegativeSpec memory spec;
        spec.label = label;
        spec.testName = testName;
        spec.target = target;
        spec.data = data;
        spec.caller = caller;
        spec.expectedRevert = abi.encodeWithSelector(selector);
        spec.reason = reason;
        spec.recovery = "not_applicable";
        spec.control = "atomic_rollback";
        _runNegative(spec);
    }

    function _depositData(uint256 amount0, uint256 amount1, uint256 minShares, CommonMark memory mark)
        internal
        pure
        returns (bytes memory)
    {
        return abi.encodeWithSignature(
            "deposit(uint256,uint256,uint256,(uint256,uint256,uint8,uint8,bytes32,uint64,uint64))",
            amount0,
            amount1,
            minShares,
            mark
        );
    }

    function _configureData(ExitClaimDescriptor[] memory claims, ExitObligationDescriptor[] memory obligations)
        internal
        pure
        returns (bytes memory)
    {
        return abi.encodeWithSignature(
            "configureExitSupport((bytes32,address,uint8,uint256)[],(bytes32,address,uint8,uint256)[])",
            claims,
            obligations
        );
    }

    function _emptyClaims() internal pure returns (ExitClaimDescriptor[] memory claims) {
        return new ExitClaimDescriptor[](0);
    }

    function _emptyObligations() internal pure returns (ExitObligationDescriptor[] memory obligations) {
        return new ExitObligationDescriptor[](0);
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

    function _configure(ExitClaimDescriptor[] memory claims, ExitObligationDescriptor[] memory obligations) internal {
        vm.prank(OWNER);
        (bool ok, bytes memory result) = address(vault).call(_configureData(claims, obligations));
        assertTrue(ok, string(result));
    }

    function _fund() internal {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
    }

    function _openCenter() internal returns (PlannedPosition[] memory rows) {
        _fund();
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(1);
    }

    function _openFive() internal returns (PlannedPosition[] memory rows) {
        _fund();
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
        allocation.sourceIdentity = keccak256("vault-demo-negative-five-range");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(allocation);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(allocation, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function _claimSetup(bytes32 id)
        internal
        returns (DirectExitClaimSource source, ExitClaimDescriptor[] memory claims, VaultExitRequest memory request)
    {
        _fund();
        source = new DirectExitClaimSource(token0, token1, address(router));
        claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({id: id, source: address(source), tokenIndex: 0, expectedAmount: 5e18});
        _configure(claims, _emptyObligations());
        request = _cashRequest(50e18, 200e18, 0, 0);
        request.expectedSupportHash = _supportHash(0, claims, _emptyObligations());
    }

    function test_staleMarkRejectsDepositAtomically() public {
        CommonMark memory mark = _mark();
        mark.observedAt = uint64(block.timestamp - 101);
        _expectNegative(
            "stale_mark",
            "test_staleMarkRejectsDepositAtomically()",
            address(vault),
            _depositData(1e18, 1e18, 0, mark),
            ALICE,
            ReturnAccounting.StaleMark.selector,
            "StaleMark"
        );
    }

    function test_futureMarkRejectsDepositAtomically() public {
        CommonMark memory mark = _mark();
        mark.observedAt = uint64(block.timestamp + 1);
        _expectNegative(
            "future_mark",
            "test_futureMarkRejectsDepositAtomically()",
            address(vault),
            _depositData(1e18, 1e18, 0, mark),
            ALICE,
            ReturnAccounting.FutureMark.selector,
            "FutureMark"
        );
    }

    function test_zeroMarkRejectsDepositAtomically() public {
        CommonMark memory mark = _mark();
        mark.mark0 = 0;
        _expectNegative(
            "zero_mark",
            "test_zeroMarkRejectsDepositAtomically()",
            address(vault),
            _depositData(1e18, 1e18, 0, mark),
            ALICE,
            ReturnAccounting.InvalidMark.selector,
            "InvalidMark"
        );
    }

    function test_incompatibleMarkRejectsDepositAtomically() public {
        CommonMark memory mark = _mark();
        mark.quoteDecimals = 17;
        _expectNegative(
            "incompatible_mark",
            "test_incompatibleMarkRejectsDepositAtomically()",
            address(vault),
            _depositData(1e18, 1e18, 0, mark),
            ALICE,
            ReturnAccounting.QuoteDecimalsMismatch.selector,
            "QuoteDecimalsMismatch"
        );
    }

    function test_minSharesRejectsDepositAtomically() public {
        NegativeSpec memory spec;
        spec.label = "min_shares";
        spec.testName = "test_minSharesRejectsDepositAtomically()";
        spec.target = address(vault);
        spec.data = _depositData(100e18, 100e18, 200e18 + 1, _mark());
        spec.caller = ALICE;
        spec.expectedRevert = abi.encodeWithSelector(EnsembleVault.MinSharesNotMet.selector, 200e18, 200e18 + 1);
        spec.reason = "MinSharesNotMet";
        spec.recovery = "not_applicable";
        spec.control = "atomic_rollback";
        _runNegative(spec);
    }

    function test_wrongNonceRejectsExitAtomically() public {
        _fund();
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 1, 0);
        _expectNegative(
            "wrong_nonce",
            "test_wrongNonceRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            EnsembleVault.ExitNonceMismatch.selector,
            "ExitNonceMismatch"
        );
    }

    function test_wrongSupplyRejectsExitAtomically() public {
        _fund();
        VaultExitRequest memory request = _cashRequest(50e18, 199e18, 0, 0);
        _expectNegative(
            "wrong_supply",
            "test_wrongSupplyRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            EnsembleVault.ExitRequestMismatch.selector,
            "ExitRequestMismatch"
        );
    }

    function test_wrongEpochRejectsExitAtomically() public {
        _fund();
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.epoch += 1;
        _expectNegative(
            "wrong_epoch",
            "test_wrongEpochRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            EnsembleVault.ExitRequestMismatch.selector,
            "ExitRequestMismatch"
        );
    }

    function test_wrongSupportHashRejectsExitAtomically() public {
        _fund();
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.expectedSupportHash = bytes32(uint256(1));
        _expectNegative(
            "wrong_support_hash",
            "test_wrongSupportHashRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            EnsembleVault.ExitRequestMismatch.selector,
            "ExitRequestMismatch"
        );
    }

    function test_wrongInventoryHashRejectsExitAtomically() public {
        PlannedPosition[] memory rows = _openCenter();
        VaultExitRequest memory request = _requestWithPositions(50e18, 200e18, 0, 0, 1, rows);
        request.expectedInventoryHash = bytes32(uint256(1));
        _expectNegative(
            "wrong_inventory_hash",
            "test_wrongInventoryHashRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            EnsembleVault.ExitRequestMismatch.selector,
            "ExitRequestMismatch"
        );
    }

    function test_positionOmissionRejectsExitAtomically() public {
        _openCenter();
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        _expectNegative(
            "position_omission",
            "test_positionOmissionRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            DirectExitExecution.LiveInventoryOmitted.selector,
            "LiveInventoryOmitted"
        );
    }

    function test_positionOrderRejectsExitAtomically() public {
        PlannedPosition[] memory rows = _openFive();
        PlannedPosition memory first = rows[0];
        rows[0] = rows[1];
        rows[1] = first;
        VaultExitRequest memory request = _requestWithPositions(50e18, 200e18, 0, 0, 2, rows);
        _expectNegative(
            "position_order",
            "test_positionOrderRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            DirectExitExecution.PositionOrderMismatch.selector,
            "PositionOrderMismatch"
        );
    }

    function test_minOutRejectsExitAtomically() public {
        _fund();
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.minToken0Out = 25e18 + 1;
        _expectNegative(
            "min_out",
            "test_minOutRejectsExitAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            DirectExitExecution.MinOutNotMet.selector,
            "MinOutNotMet"
        );
    }

    function test_unauthorizedSupportConfigurationRevertsAtomically() public {
        _expectNegative(
            "unauthorized_support_configuration",
            "test_unauthorizedSupportConfigurationRevertsAtomically()",
            address(vault),
            _configureData(_emptyClaims(), _emptyObligations()),
            ALICE,
            EnsembleVault.UnauthorizedOwner.selector,
            "UnauthorizedOwner"
        );
    }

    function test_unauthorizedOwnerRemovalRevertsAtomically() public {
        _expectNegative(
            "unauthorized_owner_removal",
            "test_unauthorizedOwnerRemovalRevertsAtomically()",
            address(hook),
            abi.encodeCall(hook.removeCenterPosition, (0, 0)),
            ALICE,
            EnsembleEpochController.UnauthorizedOwner.selector,
            "UnauthorizedOwner"
        );
    }

    function test_directLibraryCallRevertsAtomically() public {
        DirectExitOperation memory operation;
        VaultDemoDirectLibraryCaller callerContract = new VaultDemoDirectLibraryCaller();
        bytes memory data = abi.encodeCall(
            callerContract.execute, (IPoolManager(address(manager)), address(hook), operation, bytes32(uint256(1)))
        );
        _expectNegative(
            "direct_library_call",
            "test_directLibraryCallRevertsAtomically()",
            address(callerContract),
            data,
            ALICE,
            DirectExitExecution.InvalidExecutionContext.selector,
            "InvalidExecutionContext"
        );
    }

    function test_forgedCallbackRevertsAtomically() public {
        _expectNegative(
            "forged_callback",
            "test_forgedCallbackRevertsAtomically()",
            address(router),
            abi.encodeCall(router.unlockCallback, (bytes(""))),
            ALICE,
            EnsembleRouter.UnauthorizedManager.selector,
            "UnauthorizedManager"
        );
    }

    function test_wrongVaultIdentityRevertsAtomically() public {
        DirectExitRequest memory request;
        _expectNegative(
            "wrong_vault_identity",
            "test_wrongVaultIdentityRevertsAtomically()",
            address(router),
            abi.encodeCall(router.exit, (request)),
            ALICE,
            EnsembleRouter.UnauthorizedVault.selector,
            "UnauthorizedVault"
        );
    }

    function test_wrongRouterIdentityRevertsAtomically() public {
        EnsembleRouter fresh = new EnsembleRouter(IPoolManager(address(manager)), OWNER);
        _expectNegative(
            "wrong_router_identity",
            "test_wrongRouterIdentityRevertsAtomically()",
            address(fresh),
            abi.encodeCall(fresh.setHook, (address(hook))),
            OWNER,
            EnsembleRouter.HookMismatch.selector,
            "HookMismatch"
        );
        assertEq(fresh.hook(), address(0));
    }

    function _claimNegative(
        DirectExitClaimSource.Mode mode,
        string memory label,
        string memory testName,
        bytes memory expectedRevert,
        string memory reason
    ) internal {
        (DirectExitClaimSource source,, VaultExitRequest memory request) = _claimSetup(keccak256(bytes(label)));
        source.setMode(mode, 0);
        NegativeSpec memory spec;
        spec.label = label;
        spec.testName = testName;
        spec.target = address(vault);
        spec.data = _exitCalldata(request);
        spec.caller = ALICE;
        spec.expectedRevert = expectedRevert;
        spec.reason = reason;
        spec.recovery = "valid_exact_claim_retry";
        spec.control = "atomic_rollback_then_success";
        _runNegative(spec);
        source.setMode(DirectExitClaimSource.Mode.EXACT, 0);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertEq(vault.totalSupply(), 150e18);
        assertEq(vault.nextExitNonce(ALICE), 1);
        assertTrue(vault.consumedClaimIds(keccak256(bytes(label))));
    }

    function test_shortClaimRevertsThenValidRetry() public {
        _claimNegative(
            DirectExitClaimSource.Mode.SHORT,
            "short_claim",
            "test_shortClaimRevertsThenValidRetry()",
            abi.encodeWithSelector(DirectExitExecution.ClaimMismatch.selector),
            "ClaimMismatch"
        );
    }

    function test_overpayingClaimRevertsThenValidRetry() public {
        _claimNegative(
            DirectExitClaimSource.Mode.OVERPAY,
            "overpaying_claim",
            "test_overpayingClaimRevertsThenValidRetry()",
            abi.encodeWithSelector(DirectExitExecution.ClaimMismatch.selector),
            "ClaimMismatch"
        );
    }

    function test_wrongTokenClaimRevertsThenValidRetry() public {
        _claimNegative(
            DirectExitClaimSource.Mode.WRONG_TOKEN,
            "wrong_token_claim",
            "test_wrongTokenClaimRevertsThenValidRetry()",
            abi.encodeWithSelector(DirectExitExecution.ClaimMismatch.selector),
            "ClaimMismatch"
        );
    }

    function test_revertingClaimRevertsThenValidRetry() public {
        _claimNegative(
            DirectExitClaimSource.Mode.REVERT,
            "reverting_claim",
            "test_revertingClaimRevertsThenValidRetry()",
            abi.encodeWithSignature("Error(string)", "claim reverted"),
            "Error(string):claim reverted"
        );
    }

    function negativeStateHash() external view returns (bytes32) {
        return _stateHash();
    }

    function test_reentrantClaimNestedExitRevertsAndOuterControlSucceeds() public {
        _fund();
        VaultDemoReentrantClaimSource source = new VaultDemoReentrantClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("reentrant-claim"), source: address(source), tokenIndex: 0, expectedAmount: 5e18
        });
        _configure(claims, _emptyObligations());
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.expectedSupportHash = _supportHash(0, claims, _emptyObligations());
        bytes memory data = _exitCalldata(request);
        source.configureReentry(vault, data, address(this));
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertFalse(source.nestedOk());
        assertEq(bytes4(source.nestedResult()), EnsembleVault.ReentrantCall.selector);
        assertEq(source.nestedPostState(), source.nestedPreState(), "nested partial mutation");
        assertEq(vault.totalSupply(), 150e18);
        assertEq(vault.nextExitNonce(ALICE), 1);
        assertTrue(vault.consumedClaimIds(bytes32("reentrant-claim")));
        NegativeSpec memory spec;
        spec.label = "reentrant_claim";
        spec.testName = "test_reentrantClaimNestedExitRevertsAndOuterControlSucceeds()";
        spec.data = data;
        spec.reason = "ReentrantCall";
        spec.recovery = "outer_control_success";
        spec.control = "nested_reentry_no_partial_mutation";
        _logNegative(spec, source.nestedResult(), source.nestedPreState(), source.nestedPostState());
    }

    function test_uncoveredObligationRevertsAtomically() public {
        _fund();
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](1);
        obligations[0] =
            ExitObligationDescriptor({id: bytes32("uncovered"), recipient: BOB, tokenIndex: 0, amount: 101e18});
        _configure(_emptyClaims(), obligations);
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.expectedSupportHash = _supportHash(0, _emptyClaims(), obligations);
        _expectNegative(
            "uncovered_obligation",
            "test_uncoveredObligationRevertsAtomically()",
            address(vault),
            _exitCalldata(request),
            ALICE,
            DirectExitExecution.ObligationsExceedNetCash.selector,
            "ObligationsExceedNetCash"
        );
    }

    function test_replayedClaimIdRejectsConfigurationAtomically() public {
        bytes32 id = bytes32("replayed-claim");
        (, ExitClaimDescriptor[] memory claims, VaultExitRequest memory request) = _claimSetup(id);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertTrue(vault.consumedClaimIds(id));
        _expectNegative(
            "replayed_claim_id",
            "test_replayedClaimIdRejectsConfigurationAtomically()",
            address(vault),
            _configureData(claims, _emptyObligations()),
            OWNER,
            EnsembleVault.ClaimAlreadyConsumed.selector,
            "ClaimAlreadyConsumed"
        );
    }

    function test_replayedObligationIdRejectsConfigurationAtomically() public {
        _fund();
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](1);
        obligations[0] =
            ExitObligationDescriptor({id: bytes32("replayed-obligation"), recipient: BOB, tokenIndex: 1, amount: 3e18});
        _configure(_emptyClaims(), obligations);
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.expectedSupportHash = _supportHash(0, _emptyClaims(), obligations);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertTrue(vault.consumedObligationIds(bytes32("replayed-obligation")));
        _expectNegative(
            "replayed_obligation_id",
            "test_replayedObligationIdRejectsConfigurationAtomically()",
            address(vault),
            _configureData(_emptyClaims(), obligations),
            OWNER,
            EnsembleVault.ObligationAlreadyConsumed.selector,
            "ObligationAlreadyConsumed"
        );
    }

    function test_lateDonationFullExitRevertsThenValidRecovery() public {
        (DirectExitClaimSource source, ExitClaimDescriptor[] memory claims,) = _claimSetup(bytes32("late-donation"));
        source.setMode(DirectExitClaimSource.Mode.DONATE_CROSS_TOKEN, 1);
        VaultExitRequest memory request = _cashRequest(200e18, 200e18, 0, 0);
        request.expectedSupportHash = _supportHash(0, claims, _emptyObligations());
        NegativeSpec memory spec;
        spec.label = "late_donation_full_exit";
        spec.testName = "test_lateDonationFullExitRevertsThenValidRecovery()";
        spec.target = address(vault);
        spec.data = _exitCalldata(request);
        spec.caller = ALICE;
        spec.expectedRevert = abi.encodeWithSelector(DirectExitExecution.FullExitResidual.selector);
        spec.reason = "FullExitResidual";
        spec.recovery = "valid_exact_claim_full_exit";
        spec.control = "atomic_rollback_then_zero_residual";
        _runNegative(spec);
        source.setMode(DirectExitClaimSource.Mode.EXACT, 0);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_unrecordedRouterCashRejectsDepositAtomically() public {
        _fund();
        token0.mint(address(router), 1);
        _expectNegative(
            "unrecorded_router_cash_deposit",
            "test_unrecordedRouterCashRejectsDepositAtomically()",
            address(vault),
            _depositData(1e18, 1e18, 0, _mark()),
            ALICE,
            Inventory.UnsupportedInventory.selector,
            "UnsupportedInventory"
        );
    }

    function test_zeroSupplyUnclearedReinceptionRevertsAtomically() public {
        _fund();
        (bool ok, bytes memory result) = _exit(_cashRequest(200e18, 200e18, 0, 0));
        assertTrue(ok, string(result));
        assertEq(vault.totalSupply(), 0);
        token0.mint(address(router), 1);
        _expectNegative(
            "zero_supply_uncleared_reinception",
            "test_zeroSupplyUnclearedReinceptionRevertsAtomically()",
            address(vault),
            _depositData(1e18, 1e18, 0, _mark()),
            ALICE,
            Inventory.UnsupportedInventory.selector,
            "UnsupportedInventory"
        );
        assertEq(vault.totalSupply(), 0);
    }
}
