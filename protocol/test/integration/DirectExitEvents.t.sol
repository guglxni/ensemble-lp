// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Vm} from "forge-std/Vm.sol";
import {DirectExitTestBase, VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {DirectExitComparatorVault} from "../fixtures/DirectExitAdversaries.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {
    DIRECT_EXIT_DOMAIN,
    DirectExitOperation,
    DirectExitReceipt,
    DirectExitRequest,
    ExitClaimDescriptor,
    ExitInventoryKind,
    ExitObligationDescriptor
} from "../../src/types/DirectExitTypes.sol";
import {
    ComparatorEvaluationStatus,
    ComparatorExitEvidence,
    ComparatorRetirementRecord,
    ComparatorSnapshot,
    InventorySnapshot,
    VaultExitEventData,
    VaultExitReceipt
} from "../../src/types/VaultTypes.sol";

contract DirectExitEventsTest is DirectExitTestBase {
    uint8 internal constant REASON_NOT_REQUESTED = 1;
    uint8 internal constant REASON_UNAVAILABLE = 2;
    uint8 internal constant REASON_ZERO_SYNTHETIC_BURN = 3;
    uint8 internal constant REASON_NONZERO_SYNTHETIC_REMAINDER = 4;
    uint8 internal constant REASON_EXACT_PROPORTIONAL_APPLIED = 6;
    uint8 internal constant REASON_EXACT_CLOSURE = 7;

    event DirectExitEvidence(
        bytes32 indexed operationDigest,
        uint64 indexed epoch,
        ExitInventoryKind indexed inventoryKind,
        DirectExitOperation operation,
        DirectExitReceipt receipt
    );
    event DirectExit(
        bytes32 indexed operationDigest, address indexed shareOwner, address indexed recipient, VaultExitEventData data
    );
    event ComparatorAvailabilityChanged(
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        bytes32 indexed operationDigest,
        bool available,
        ComparatorEvaluationStatus status,
        uint8 reason
    );
    event ComparatorQuarantined(
        bytes32 indexed operationDigest,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        ComparatorSnapshot before,
        ComparatorExitEvidence evidence,
        uint8 reason
    );
    event ComparatorWithdrawalEvaluated(
        bytes32 indexed operationDigest,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        CommonMarkEventMark mark,
        uint256 actualEntitlementQuote,
        uint256 actualWithdrawalQuote,
        uint256 actualWithdrawalResidue,
        uint256 syntheticBurn,
        uint256 syntheticWithdrawalRemainder,
        bool transitionApplied
    );
    event ComparatorExactWithdrawal(
        bytes32 indexed operationDigest,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        uint256 quoteBefore,
        uint256 supplyBefore,
        uint256 quoteAfter,
        uint256 supplyAfter,
        uint256 syntheticWithdrawalRemainder,
        uint256 actualRemainderTotal,
        uint256 syntheticRemainderTotal
    );
    event ComparatorRetired(
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        bytes32 indexed operationDigest,
        ComparatorRetirementRecord record
    );

    // ABI-equivalent local declaration keeps this schema test independent of production event declarations.
    struct CommonMarkEventMark {
        uint256 mark0;
        uint256 mark1;
        uint8 markDecimals;
        uint8 quoteDecimals;
        bytes32 sourceIdentity;
        uint64 observedAt;
        uint64 maxAge;
    }

    function _createVault() internal override returns (EnsembleVault) {
        return new DirectExitComparatorVault(router, hook, _quoteDecimals());
    }

    function _openComparatorGeneration(uint256 syntheticSupply) internal {
        vm.prank(ALICE);
        vault.deposit(50e18, 50e18, 100e18, _mark());
        DirectExitComparatorVault(address(vault)).setComparatorForTest(50e18, 50e18, syntheticSupply, 0, 0);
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

    function _snapshot(InventorySnapshot memory inventory) internal pure returns (ComparatorSnapshot memory snapshot) {
        snapshot.passiveBasket0 = inventory.passiveBasket0;
        snapshot.passiveBasket1 = inventory.passiveBasket1;
        snapshot.benchmarkShares = inventory.benchmarkShares;
        snapshot.actualRemainderTotal = inventory.actualRemainderTotal;
        snapshot.syntheticRemainderTotal = inventory.syntheticRemainderTotal;
        snapshot.generation = inventory.generation;
        snapshot.inceptionHash = inventory.inceptionHash;
        snapshot.available = inventory.comparatorAvailable;
    }

    function _log(Vm.Log[] memory logs, bytes32 signature, address emitter, uint256 occurrence)
        internal
        pure
        returns (Vm.Log memory found)
    {
        uint256 seen;
        for (uint256 i; i < logs.length; ++i) {
            if (logs[i].emitter == emitter && logs[i].topics.length != 0 && logs[i].topics[0] == signature) {
                if (seen == occurrence) return logs[i];
                ++seen;
            }
        }
        revert("required event not emitted");
    }

    function _routerEventSignature() internal returns (bytes32) {
        DirectExitOperation memory operation;
        DirectExitReceipt memory receipt;
        vm.recordLogs();
        emit DirectExitEvidence(bytes32(0), 0, ExitInventoryKind.NONE, operation, receipt);
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _vaultExitEventSignature() internal returns (bytes32) {
        VaultExitEventData memory data;
        vm.recordLogs();
        emit DirectExit(bytes32(0), address(0), address(0), data);
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _availabilityEventSignature() internal returns (bytes32) {
        vm.recordLogs();
        emit ComparatorAvailabilityChanged(
            0, bytes32(0), bytes32(0), false, ComparatorEvaluationStatus.NOT_REQUESTED, 0
        );
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _quarantinedEventSignature() internal returns (bytes32) {
        ComparatorSnapshot memory before;
        ComparatorExitEvidence memory evidence;
        vm.recordLogs();
        emit ComparatorQuarantined(bytes32(0), 0, bytes32(0), before, evidence, 0);
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _evaluatedEventSignature() internal returns (bytes32) {
        CommonMarkEventMark memory mark;
        vm.recordLogs();
        emit ComparatorWithdrawalEvaluated(bytes32(0), 0, bytes32(0), mark, 0, 0, 0, 0, 0, false);
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _exactEventSignature() internal returns (bytes32) {
        vm.recordLogs();
        emit ComparatorExactWithdrawal(bytes32(0), 0, bytes32(0), 0, 0, 0, 0, 0, 0, 0);
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _retiredEventSignature() internal returns (bytes32) {
        ComparatorRetirementRecord memory record;
        vm.recordLogs();
        emit ComparatorRetired(0, bytes32(0), bytes32(0), record);
        return vm.getRecordedLogs()[0].topics[0];
    }

    function _assertNoLog(Vm.Log[] memory logs, bytes32 signature, address emitter) internal pure {
        for (uint256 i; i < logs.length; ++i) {
            assertFalse(logs[i].emitter == emitter && logs[i].topics.length != 0 && logs[i].topics[0] == signature);
        }
    }

    function _assertAvailability(
        Vm.Log[] memory logs,
        VaultExitReceipt memory receipt,
        bool available,
        ComparatorEvaluationStatus status,
        uint8 reason
    ) internal {
        Vm.Log memory entry = _log(logs, _availabilityEventSignature(), address(vault), 0);
        assertEq(entry.topics.length, 4);
        assertEq(entry.topics[1], bytes32(uint256(receipt.generation)));
        assertEq(entry.topics[2], receipt.inceptionHash);
        assertEq(entry.topics[3], receipt.technical.operationDigest);
        assertEq(entry.data, abi.encode(available, status, reason));
    }

    function _assertVaultExit(VaultExitRequest memory request, VaultExitReceipt memory receipt, Vm.Log[] memory logs)
        internal
    {
        // This canonical fixture starts at support version zero and consumes one support version.
        uint64 versionAfter = uint64(request.expectedNonce + 1);
        Vm.Log memory entry = _log(logs, _vaultExitEventSignature(), address(vault), 0);
        assertEq(entry.topics[1], receipt.technical.operationDigest);
        assertEq(entry.topics[2], bytes32(uint256(uint160(request.shareOwner))));
        assertEq(entry.topics[3], bytes32(uint256(uint160(request.recipient))));
        VaultExitEventData memory expected = VaultExitEventData({
            operationDigest: receipt.technical.operationDigest,
            epoch: receipt.technical.epoch,
            inventoryKind: receipt.technical.inventoryKind,
            sharesBurned: receipt.technical.sharesBurned,
            totalSharesBefore: receipt.technical.totalSharesBefore,
            payout0: receipt.technical.payout0,
            payout1: receipt.technical.payout1,
            routerResidual0: receipt.technical.routerResidual0,
            routerResidual1: receipt.technical.routerResidual1,
            actualSupplyAfter: receipt.actualSupplyAfter,
            benchmarkSupplyAfter: receipt.benchmarkSupplyAfter,
            inventoryHashBefore: receipt.technical.inventoryHashBefore,
            inventoryHashAfter: receipt.technical.inventoryHashAfter,
            supportHashBefore: receipt.technical.supportHashBefore,
            supportHashAfter: _emptySupportHash(versionAfter),
            supportVersionAfter: versionAfter,
            generation: receipt.generation,
            inceptionHash: receipt.inceptionHash,
            comparatorEvidence: receipt.comparatorEvidence,
            comparatorClosureExact: receipt.comparatorClosureExact,
            comparatorAvailable: receipt.comparatorAvailable
        });
        assertEq(entry.data, abi.encode(expected));
    }

    function test_routerAndVaultCanonicalEventsBindCompleteAppliedExitEvidence() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        VaultExitRequest memory request = _markedRequest(50e18, 200e18, 0, 0);
        uint256 cash0 = token0.balanceOf(address(router));
        uint256 cash1 = token1.balanceOf(address(router));
        DirectExitRequest memory directRequest = DirectExitRequest({
            epoch: request.epoch,
            inventoryKind: ExitInventoryKind.NONE,
            positions: request.positions,
            sharesBurned: request.sharesBurned,
            totalSharesBefore: request.expectedTotalSupply,
            nonce: request.expectedNonce,
            supportVersion: 0,
            shareOwner: request.shareOwner,
            initiator: request.shareOwner,
            recipient: request.recipient,
            minToken0Out: 0,
            minToken1Out: 0,
            expectedInventoryHash: request.expectedInventoryHash,
            expectedSupportHash: request.expectedSupportHash,
            claims: new ExitClaimDescriptor[](0),
            obligations: new ExitObligationDescriptor[](0)
        });
        DirectExitOperation memory operation = DirectExitOperation({
            domain: DIRECT_EXIT_DOMAIN,
            router: address(router),
            vault: address(vault),
            key: hook.poolKey(),
            poolId: hook.poolId(),
            request: directRequest,
            preExitFreeCash0: cash0,
            preExitFreeCash1: cash1
        });
        bytes32 digest = keccak256(abi.encode(block.chainid, address(router), address(hook), manager, operation));

        vm.recordLogs();
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        Vm.Log[] memory logs = vm.getRecordedLogs();
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(receipt.technical.operationDigest, digest);
        assertTrue(receipt.comparatorEvidence.transitionApplied);

        Vm.Log memory routerEvent = _log(logs, _routerEventSignature(), address(router), 0);
        assertEq(routerEvent.topics.length, 4);
        assertEq(routerEvent.topics[1], digest);
        assertEq(routerEvent.topics[2], bytes32(uint256(request.epoch)));
        assertEq(routerEvent.topics[3], bytes32(uint256(uint8(ExitInventoryKind.NONE))));
        assertEq(routerEvent.data, abi.encode(operation, receipt.technical));

        _assertVaultExit(request, receipt, logs);
        _assertAvailability(
            logs, receipt, true, ComparatorEvaluationStatus.EVALUATED, REASON_EXACT_PROPORTIONAL_APPLIED
        );
        Vm.Log memory exact = _log(logs, _exactEventSignature(), address(vault), 0);
        assertEq(exact.topics[1], digest);
        assertEq(exact.topics[2], bytes32(uint256(receipt.generation)));
        assertEq(exact.topics[3], receipt.inceptionHash);
        assertEq(exact.data, abi.encode(200e18, 200e18, 150e18, 150e18, 0, 0, 0));
    }

    function test_comparatorEventsDistinguishEvaluatedRejectionsAndReasons() public {
        _openComparatorGeneration(10);
        uint256 initial = vm.snapshotState();
        for (uint256 scenario; scenario < 2; ++scenario) {
            if (scenario != 0) vm.revertToState(initial);
            uint256 burn = scenario == 0 ? 5e18 : 15e18;
            uint256 expectedSyntheticBurn = scenario == 0 ? 0 : 1;
            uint8 reason = scenario == 0 ? REASON_ZERO_SYNTHETIC_BURN : REASON_NONZERO_SYNTHETIC_REMAINDER;
            ComparatorSnapshot memory before = _snapshot(vault.getInventory());
            vm.recordLogs();
            (bool ok, bytes memory result) = _exit(_markedRequest(burn, 100e18, 0, 0));
            assertTrue(ok, string(result));
            Vm.Log[] memory logs = vm.getRecordedLogs();
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            ComparatorExitEvidence memory evidence = receipt.comparatorEvidence;
            assertEq(uint256(evidence.evaluationStatus), uint256(ComparatorEvaluationStatus.EVALUATED));
            assertFalse(evidence.transitionApplied);
            assertEq(evidence.syntheticBurn, expectedSyntheticBurn);
            assertEq(evidence.syntheticWithdrawalRemainder, 50e18);
            _assertAvailability(logs, receipt, false, ComparatorEvaluationStatus.EVALUATED, reason);

            Vm.Log memory quarantined = _log(logs, _quarantinedEventSignature(), address(vault), 0);
            assertEq(quarantined.topics[1], receipt.technical.operationDigest);
            assertEq(quarantined.topics[2], bytes32(uint256(receipt.generation)));
            assertEq(quarantined.topics[3], receipt.inceptionHash);
            assertEq(quarantined.data, abi.encode(before, evidence, reason));

            Vm.Log memory evaluated = _log(logs, _evaluatedEventSignature(), address(vault), 0);
            assertEq(evaluated.data, abi.encode(_mark(), burn, burn, 0, expectedSyntheticBurn, 50e18, false));
        }
    }

    function test_comparatorEventsCoverUnavailableNotRequestedExactClosureAndRetirement() public {
        _openComparatorGeneration(10);
        uint256 initial = vm.snapshotState();
        for (uint256 scenario; scenario < 3; ++scenario) {
            if (scenario != 0) vm.revertToState(initial);
            VaultExitRequest memory request;
            if (scenario == 0) {
                request = _markedRequest(5e18, 100e18, 0, 0);
                request.comparatorMark.mark0 = 0;
            } else if (scenario == 1) {
                request = _cashRequest(5e18, 100e18, 0, 0);
            } else {
                request = _cashRequest(100e18, 100e18, 0, 0);
            }
            vm.recordLogs();
            (bool ok, bytes memory result) = _exit(request);
            assertTrue(ok, string(result));
            Vm.Log[] memory logs = vm.getRecordedLogs();
            VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
            ComparatorEvaluationStatus status =
                scenario == 0 ? ComparatorEvaluationStatus.UNAVAILABLE : ComparatorEvaluationStatus.NOT_REQUESTED;
            uint8 reason = scenario == 0 ? REASON_UNAVAILABLE : REASON_NOT_REQUESTED;
            _assertAvailability(logs, receipt, false, status, reason);
            _assertNoLog(logs, _evaluatedEventSignature(), address(vault));
            if (scenario == 2) {
                (bytes32 digest, uint64 generation, bytes32 inceptionHash,,,,,) = vault.comparatorRetirements(1);
                assertEq(digest, receipt.technical.operationDigest);
                assertEq(generation, receipt.generation);
                assertEq(inceptionHash, receipt.inceptionHash);
                Vm.Log memory retired = _log(logs, _retiredEventSignature(), address(vault), 0);
                assertEq(retired.topics[1], bytes32(uint256(generation)));
                assertEq(retired.topics[2], inceptionHash);
                assertEq(retired.topics[3], digest);
                assertFalse(receipt.comparatorClosureExact);
            }
        }
    }

    function test_exactClosureEventRetainsUnconditionalRetirementEvidence() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        VaultExitRequest memory request = _markedRequest(200e18, 200e18, 0, 0);
        vm.recordLogs();
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        Vm.Log[] memory logs = vm.getRecordedLogs();
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertTrue(receipt.comparatorClosureExact);
        assertFalse(receipt.comparatorAvailable);
        _assertAvailability(logs, receipt, false, ComparatorEvaluationStatus.EVALUATED, REASON_EXACT_CLOSURE);
        Vm.Log memory retired = _log(logs, _retiredEventSignature(), address(vault), 0);
        assertEq(retired.topics[1], bytes32(uint256(receipt.generation)));
        assertEq(retired.topics[2], receipt.inceptionHash);
        assertEq(retired.topics[3], receipt.technical.operationDigest);
        (
            bytes32 digest,
            uint64 generation,
            bytes32 inceptionHash,
            ComparatorSnapshot memory before,
            ComparatorSnapshot memory afterAttempt,
            bool updateRequested,
            ComparatorExitEvidence memory withdrawalEvidence,
            bool exactClosure
        ) = vault.comparatorRetirements(receipt.generation);
        assertTrue(exactClosure);
        ComparatorRetirementRecord memory expected = ComparatorRetirementRecord({
            operationDigest: digest,
            generation: generation,
            inceptionHash: inceptionHash,
            before: before,
            afterAttempt: afterAttempt,
            updateRequested: updateRequested,
            withdrawalEvidence: withdrawalEvidence,
            exactClosure: exactClosure
        });
        assertEq(retired.data, abi.encode(expected));
    }
}
