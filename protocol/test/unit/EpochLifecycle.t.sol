// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {
    AggregateReason,
    EpochConfig,
    EpochState,
    FinalizeReason,
    Forecast,
    Phase,
    PolicyRecord,
    WAD
} from "../../src/types/EnsembleTypes.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {CommitReveal} from "../../src/libraries/CommitReveal.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";

contract EpochLifecycleTest is Test {
    address internal constant OWNER = address(0x1001);
    address internal constant ROUTER = address(0x1002);
    address internal constant ALICE = address(0x2001);
    address internal constant BOB = address(0x2002);
    bytes32 internal constant POOL_ID = bytes32(uint256(0x1111));
    bytes32 internal constant GRID_HASH = bytes32(uint256(0x2222));
    int24 internal constant OPENING_REFERENCE_TICK = -120;
    bytes32 internal constant SALT_A = bytes32(uint256(0xaaaa));
    bytes32 internal constant SALT_B = bytes32(uint256(0xbbbb));
    bytes32 internal constant ALLOCATION_HASH = bytes32(uint256(0x6666));

    EnsembleEpochController internal controller;

    function setUp() public {
        address[] memory curators = new address[](2);
        curators[0] = ALICE;
        curators[1] = BOB;
        uint256[] memory weights = new uint256[](2);
        weights[0] = WAD / 2;
        weights[1] = WAD / 2;
        controller = new EnsembleEpochController(OWNER, POOL_ID, ROUTER, curators, weights);
    }

    function test_constructorRejectsWeightSumOverflow() public {
        address[] memory curators = new address[](2);
        curators[0] = ALICE;
        curators[1] = BOB;
        uint256[] memory weights = new uint256[](2);
        weights[0] = type(uint256).max;
        weights[1] = 1;
        vm.expectRevert(EnsembleEpochController.InvalidRosterWeights.selector);
        new EnsembleEpochController(OWNER, POOL_ID, ROUTER, curators, weights);
    }

    function test_constructorRejectsZeroOwner() public {
        (address[] memory curators, uint256[] memory weights) = _validRoster();
        vm.expectRevert(EnsembleEpochController.ZeroOwner.selector);
        new EnsembleEpochController(address(0), POOL_ID, ROUTER, curators, weights);
    }

    function test_constructorRejectsZeroRouter() public {
        (address[] memory curators, uint256[] memory weights) = _validRoster();
        vm.expectRevert(EnsembleEpochController.ZeroRouter.selector);
        new EnsembleEpochController(OWNER, POOL_ID, address(0), curators, weights);
    }

    function test_constructorRejectsZeroPoolId() public {
        (address[] memory curators, uint256[] memory weights) = _validRoster();
        vm.expectRevert(EnsembleEpochController.ZeroPoolId.selector);
        new EnsembleEpochController(OWNER, bytes32(0), ROUTER, curators, weights);
    }

    function test_markAllocationAppliedEnforcesAndTruncatesAtFixedCloseCap() public {
        vm.warp(1000);
        EpochConfig memory config = _config();
        config.activationDeadline = 1200;
        vm.prank(OWNER);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();
        bytes32 digest = controller.getPolicyDigest(1);
        bytes32 rosterHash = controller.getState().rosterHash;
        bytes32 positionHash = bytes32(uint256(0x5555));

        vm.warp(1200);
        vm.prank(ROUTER);
        vm.expectRevert(EnsembleEpochController.ApplicationWindowClosed.selector);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60);
        assertFalse(controller.observationInitialized());

        vm.warp(1150);
        vm.prank(ROUTER);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60);
        EpochState memory state = controller.getState();
        assertEq(state.observationStartedAt, 1150);
        assertEq(state.observationEndsAt, 1200);
    }

    function test_commitRejectsZeroCommitment() public {
        vm.warp(1000);
        _open();
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.InvalidCommitment.selector);
        controller.commit(bytes32(0));
        assertEq(controller.getForecast(1, ALICE).commitment, bytes32(0));
    }

    function test_resetAndReopenStartsFreshEpochWithoutCarryingObservation() public {
        _applySingle();
        bytes32 oldConfigHash = controller.getConfigHash(1);
        bytes32 oldPolicyDigest = controller.getPolicyDigest(1);
        Forecast memory oldForecast = controller.getForecast(1, ALICE);
        PolicyRecord memory oldPolicy = controller.getPolicy(1);
        vm.prank(OWNER);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.FINALIZED, Phase.ACTIVE)
        );
        controller.resetEpoch();
        vm.warp(1140);
        controller.requestClose();
        vm.warp(1170);
        controller.finalizeManual();

        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        vm.prank(ALICE);
        controller.resetEpoch();
        vm.prank(OWNER);
        controller.resetEpoch();
        assertEq(uint256(controller.currentPhase()), uint256(Phase.IDLE));
        assertFalse(controller.observationInitialized());
        vm.expectRevert(EnsembleEpochController.ObservationUnavailable.selector);
        controller.getObservation();
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.FINALIZED, Phase.IDLE)
        );
        vm.prank(OWNER);
        controller.resetEpoch();

        vm.warp(2000);
        EpochConfig memory config = _config();
        config.activationDeadline = 2100;
        config.fixedCloseCap = 2200;
        vm.prank(OWNER);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);
        EpochState memory state = controller.getState();
        assertEq(state.epoch, 2);
        assertEq(state.generation, 2);
        assertEq(uint256(state.phase), uint256(Phase.COMMIT));
        assertFalse(state.observationInitialized);
        assertEq(state.observationStartedAt, 0);
        assertEq(state.observationEndsAt, 0);
        assertEq(state.activePositionSetHash, bytes32(0));
        assertEq(controller.getForecast(2, ALICE).commitment, bytes32(0));
        assertEq(abi.encode(controller.getForecast(1, ALICE)), abi.encode(oldForecast));
        assertEq(abi.encode(controller.getPolicy(1)), abi.encode(oldPolicy));
        assertEq(controller.getConfigHash(1), oldConfigHash);
        assertEq(controller.getPolicyDigest(1), oldPolicyDigest);
        (, uint256[2] memory weights,) = controller.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
    }

    function test_resetAndReopenPreservesFinalizedHistoricalObservation() public {
        _applySingle();
        bytes32 oldConfigHash = controller.getConfigHash(1);
        bytes32 oldPolicyDigest = controller.getPolicyDigest(1);
        Forecast memory oldForecast = controller.getForecast(1, ALICE);
        PolicyRecord memory oldPolicy = controller.getPolicy(1);
        vm.warp(1140);
        controller.requestClose();
        vm.warp(1170);
        controller.finalizeManual();
        EpochState memory finalized = controller.getState();

        vm.prank(OWNER);
        controller.resetEpoch();
        vm.expectRevert(EnsembleEpochController.ObservationUnavailable.selector);
        controller.getObservation();
        _assertHistoricalObservation(_getHistoricalState(1), finalized);
        assertEq(abi.encode(controller.getForecast(1, ALICE)), abi.encode(oldForecast));
        assertEq(abi.encode(controller.getPolicy(1)), abi.encode(oldPolicy));
        assertEq(controller.getConfigHash(1), oldConfigHash);
        assertEq(controller.getPolicyDigest(1), oldPolicyDigest);

        vm.warp(2000);
        EpochConfig memory config = _config();
        config.activationDeadline = 2100;
        config.fixedCloseCap = 2200;
        vm.prank(OWNER);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);
        EpochState memory reopened = controller.getState();
        assertEq(reopened.epoch, 2);
        assertEq(reopened.generation, 2);
        assertFalse(reopened.observationInitialized);
        vm.expectRevert(EnsembleEpochController.ObservationUnavailable.selector);
        controller.getObservation();
        _assertHistoricalObservation(_getHistoricalState(1), finalized);
        assertEq(abi.encode(controller.getForecast(1, ALICE)), abi.encode(oldForecast));
        assertEq(abi.encode(controller.getPolicy(1)), abi.encode(oldPolicy));
        assertEq(controller.getConfigHash(1), oldConfigHash);
        assertEq(controller.getPolicyDigest(1), oldPolicyDigest);
    }

    function test_finalizeManualWaitsForGraceAndRunsExactlyOnce() public {
        _applySingle();
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.CLOSING, Phase.ACTIVE)
        );
        controller.finalizeManual();
        vm.warp(1140);
        controller.requestClose();
        vm.warp(1169);
        vm.expectRevert(EnsembleEpochController.GracePeriodActive.selector);
        controller.finalizeManual();

        vm.warp(1170);
        controller.finalizeManual();
        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.FINALIZED));
        assertEq(uint256(state.finalizeReason), uint256(FinalizeReason.OBSERVATION_COMPLETE));
        assertEq(state.observationStartedAt, 1040);
        assertEq(state.observationEndsAt, 1140);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.CLOSING, Phase.FINALIZED)
        );
        controller.finalizeManual();
    }

    function test_requestCloseWaitsForExclusiveEndAndPreservesOrigin() public {
        _applySingle();
        vm.expectRevert(EnsembleEpochController.CloseWindowOpen.selector);
        controller.requestClose();
        vm.warp(1139);
        vm.expectRevert(EnsembleEpochController.CloseWindowOpen.selector);
        controller.requestClose();

        vm.warp(1140);
        controller.requestClose();
        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.CLOSING));
        assertTrue(state.observationInitialized);
        assertEq(state.observationStartedAt, 1040);
        assertEq(state.observationEndsAt, 1140);
        assertEq(state.fixedCloseCap, 1200);
        assertEq(state.startingTick, -60);
        assertEq(state.lastObservedAt, 1040);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.ACTIVE, Phase.CLOSING)
        );
        controller.requestClose();
    }

    function test_expireAllocationRequiresLockedCohortAndDeadline() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.expectRevert(EnsembleEpochController.CohortNotLocked.selector);
        controller.expireAllocation();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();

        vm.warp(1099);
        vm.expectRevert(EnsembleEpochController.ApplicationWindowOpen.selector);
        controller.expireAllocation();
        vm.warp(1100);
        controller.expireAllocation();
        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.FINALIZED));
        assertEq(uint256(state.finalizeReason), uint256(FinalizeReason.NO_APPLIED_FORECAST));
        assertEq(uint256(controller.getPolicy(1).reason), uint256(AggregateReason.NO_APPLIED_FORECAST));
        assertFalse(state.observationInitialized);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.REVEAL, Phase.FINALIZED)
        );
        controller.expireAllocation();
    }

    function test_markAllocationFailedFinalizesWithoutObservation() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.expectRevert(EnsembleEpochController.CohortNotLocked.selector);
        vm.prank(ROUTER);
        controller.markAllocationFailed();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();

        vm.expectRevert(EnsembleEpochController.UnauthorizedRouter.selector);
        vm.prank(ALICE);
        controller.markAllocationFailed();
        vm.prank(ROUTER);
        controller.markAllocationFailed();

        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.FINALIZED));
        assertEq(uint256(state.finalizeReason), uint256(FinalizeReason.NO_APPLIED_FORECAST));
        assertEq(uint256(controller.getPolicy(1).reason), uint256(AggregateReason.NO_APPLIED_FORECAST));
        assertFalse(state.observationInitialized);
        assertEq(state.observationStartedAt, 0);
        assertEq(state.observationEndsAt, 0);
        assertEq(state.activePositionSetHash, bytes32(0));
        assertFalse(controller.getForecast(1, ALICE).scored);
        vm.expectRevert(EnsembleEpochController.ObservationUnavailable.selector);
        controller.getObservation();
    }

    function test_markAllocationAppliedRejectsObservationEndOverflow() public {
        uint64 start = type(uint64).max - 100;
        vm.warp(start);
        EpochConfig memory config = _config();
        config.activationDeadline = type(uint64).max;
        config.fixedCloseCap = type(uint64).max;
        vm.prank(OWNER);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(start + 10);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(start + 30);
        controller.lockCohort();
        bytes32 digest = controller.getPolicyDigest(1);
        bytes32 rosterHash = controller.getState().rosterHash;

        vm.warp(start + 50);
        vm.prank(ROUTER);
        vm.expectRevert(CommitReveal.TimestampOverflow.selector);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, rosterHash, digest, bytes32(uint256(0x5555)), ALLOCATION_HASH, -60
        );
        assertFalse(controller.observationInitialized());
    }

    function test_markAllocationAppliedRejectsActivationDeadlineAndCloseCap() public {
        (bytes32 digest, bytes32 rosterHash) = _lockSingle();
        bytes32 positionHash = bytes32(uint256(0x5555));
        vm.warp(1100);
        vm.prank(ROUTER);
        vm.expectRevert(EnsembleEpochController.ApplicationWindowClosed.selector);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60);
        assertFalse(controller.observationInitialized());

        vm.warp(1200);
        vm.prank(ROUTER);
        vm.expectRevert(EnsembleEpochController.ApplicationWindowClosed.selector);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60);
        assertFalse(controller.observationInitialized());
        vm.expectRevert(EnsembleEpochController.ObservationUnavailable.selector);
        controller.getObservation();
    }

    function test_markAllocationAppliedRequiresRouterLockedCohortAndExactDomain() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        bytes32 rosterHash = controller.getState().rosterHash;
        bytes32 positionHash = bytes32(uint256(0x5555));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.REVEAL, Phase.COMMIT));
        vm.prank(ROUTER);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, rosterHash, bytes32(0), positionHash, ALLOCATION_HASH, -60
        );

        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.expectRevert(EnsembleEpochController.CohortNotLocked.selector);
        vm.prank(ROUTER);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, rosterHash, bytes32(0), positionHash, ALLOCATION_HASH, -60
        );

        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();
        bytes32 digest = controller.getPolicyDigest(1);

        vm.expectRevert(EnsembleEpochController.UnauthorizedRouter.selector);
        vm.prank(ALICE);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60);

        vm.startPrank(ROUTER);
        vm.expectRevert(EnsembleEpochController.PoolMismatch.selector);
        controller.markAllocationApplied(
            bytes32(uint256(POOL_ID) ^ 1), 1, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60
        );
        vm.expectRevert(EnsembleEpochController.EpochMismatch.selector);
        controller.markAllocationApplied(POOL_ID, 2, GRID_HASH, rosterHash, digest, positionHash, ALLOCATION_HASH, -60);
        vm.expectRevert(EnsembleEpochController.GridMismatch.selector);
        controller.markAllocationApplied(
            POOL_ID, 1, bytes32(uint256(GRID_HASH) ^ 1), rosterHash, digest, positionHash, ALLOCATION_HASH, -60
        );
        vm.expectRevert(EnsembleEpochController.RosterMismatch.selector);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, bytes32(uint256(rosterHash) ^ 1), digest, positionHash, ALLOCATION_HASH, -60
        );
        vm.expectRevert(EnsembleEpochController.PolicyMismatch.selector);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, rosterHash, bytes32(uint256(digest) ^ 1), positionHash, ALLOCATION_HASH, -60
        );
        vm.expectRevert(EnsembleEpochController.EmptyPositionSet.selector);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, bytes32(0), ALLOCATION_HASH, -60);
        vm.expectRevert(EnsembleEpochController.EmptyAllocationHash.selector);
        controller.markAllocationApplied(POOL_ID, 1, GRID_HASH, rosterHash, digest, positionHash, bytes32(0), -60);
        vm.stopPrank();
        assertFalse(controller.observationInitialized());
    }

    function test_markAllocationAppliedStartsCanonicalObservationOrigin() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();
        bytes32 policyDigest = controller.getPolicyDigest(1);
        bytes32 rosterHash = controller.getState().rosterHash;
        bytes32 positionHash = bytes32(uint256(0x5555));

        vm.warp(1040);
        vm.expectEmit(true, true, false, true, address(controller));
        emit EnsembleEpochController.ALLOCATION_APPLIED(
            POOL_ID, 1, GRID_HASH, policyDigest, positionHash, -60, 1040, 1140
        );
        vm.prank(ROUTER);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, rosterHash, policyDigest, positionHash, ALLOCATION_HASH, -60
        );

        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.ACTIVE));
        assertTrue(state.observationInitialized);
        assertTrue(controller.observationInitialized());
        assertEq(state.observationStartedAt, 1040);
        assertEq(state.observationEndsAt, 1140);
        assertEq(state.startingTick, -60);
        assertEq(state.lastObservedAt, 1040);
        assertEq(state.lastTick, -60);
        assertEq(state.activePositionSetHash, positionHash);
        assertEq(state.allocationHash, ALLOCATION_HASH);
        assertEq(controller.getPolicy(1).allocationHash, ALLOCATION_HASH);
        assertNotEq(state.allocationHash, state.activePositionSetHash);
        assertEq(state.observationSwapCount, 0);
        for (uint256 i; i < 5; ++i) {
            assertEq(state.elapsedSeconds[i], 0);
        }
        (
            uint64 startedAt,
            uint64 endsAt,
            int24 startingTick,
            uint64 lastObservedAt,
            int24 lastTick,
            bytes32 storedHash
        ) = controller.getObservation();
        assertEq(startedAt, 1040);
        assertEq(endsAt, 1140);
        assertEq(startingTick, -60);
        assertEq(lastObservedAt, 1040);
        assertEq(lastTick, -60);
        assertEq(storedHash, positionHash);
    }

    function test_lockCohortWithTwoValidUsesCanonicalWeightedAggregate() public {
        vm.warp(1000);
        _open();
        uint256[5] memory qA = _aInitial();
        uint256[5] memory qB = _b();
        bytes32 commitmentA = _commitment(1, ALICE, qA, SALT_A);
        bytes32 commitmentB = _commitment(1, BOB, qB, SALT_B);
        vm.prank(ALICE);
        controller.commit(commitmentA);
        vm.prank(BOB);
        controller.commit(commitmentB);
        vm.warp(1010);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(qA, SALT_A);
        vm.prank(BOB);
        controller.reveal(qB, SALT_B);
        vm.warp(1030);
        controller.lockCohort();

        PolicyRecord memory policy = controller.getPolicy(1);
        uint256[5] memory expected = [uint256(0.1e18), 0.15e18, 0.3e18, 0.225e18, 0.225e18];
        assertEq(uint256(policy.reason), uint256(AggregateReason.TWO_VALID));
        for (uint256 i; i < 5; ++i) {
            assertEq(policy.aggregateQWad[i], expected[i]);
        }
        (, uint256[2] memory weights,) = controller.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
    }

    function test_lockCohortWithOneValidUsesExactForecastAndPreservesWeights() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();

        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.REVEAL));
        assertTrue(state.validCohortLocked);
        PolicyRecord memory policy = controller.getPolicy(1);
        assertEq(uint256(policy.reason), uint256(AggregateReason.SINGLE_VALID));
        assertEq(policy.gridHash, GRID_HASH);
        assertEq(policy.rosterHash, state.rosterHash);
        for (uint256 i; i < 5; ++i) {
            assertEq(policy.aggregateQWad[i], q[i]);
        }
        bytes32 expectedDigest =
            keccak256(abi.encode(POOL_ID, uint64(1), GRID_HASH, state.rosterHash, q, state.configHash));
        assertEq(state.policyDigest, expectedDigest);
        assertEq(controller.getPolicyDigest(1), expectedDigest);
        (, uint256[2] memory weights,) = controller.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
        assertFalse(controller.getForecast(1, BOB).valid);
        assertFalse(controller.getForecast(1, BOB).scored);

        vm.expectRevert(EnsembleEpochController.CohortAlreadyLocked.selector);
        controller.lockCohort();
    }

    function test_lockCohortRequiresRevealPhaseAndDeadline() public {
        vm.warp(1000);
        _open();
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.REVEAL, Phase.COMMIT));
        controller.lockCohort();

        vm.warp(1010);
        controller.beginReveal();
        vm.warp(1029);
        vm.expectRevert(EnsembleEpochController.RevealWindowOpen.selector);
        controller.lockCohort();
        assertFalse(controller.getState().validCohortLocked);
    }

    function test_lockCohortWithZeroValidFinalizesWithoutAggregateOrObservation() public {
        vm.warp(1000);
        _open();
        vm.warp(1010);
        controller.beginReveal();
        vm.warp(1030);
        controller.lockCohort();

        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.FINALIZED));
        assertEq(uint256(state.finalizeReason), uint256(FinalizeReason.NO_APPLIED_FORECAST));
        assertTrue(state.validCohortLocked);
        assertFalse(state.observationInitialized);
        assertEq(state.policyDigest, bytes32(0));
        PolicyRecord memory policy = controller.getPolicy(1);
        assertEq(uint256(policy.reason), uint256(AggregateReason.NO_APPLIED_FORECAST));
        for (uint256 i; i < 5; ++i) {
            assertEq(policy.aggregateQWad[i], 0);
        }
        vm.expectRevert(EnsembleEpochController.ObservationUnavailable.selector);
        controller.getObservation();
    }

    function test_revealRejectsWrongSaltForecastAndInvalidCommittedVector() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        uint256[5] memory invalid = _b();
        invalid[0] = 0;
        bytes32 commitmentA = _commitment(1, ALICE, q, SALT_A);
        bytes32 commitmentB = _commitment(1, BOB, invalid, SALT_B);
        vm.prank(ALICE);
        controller.commit(commitmentA);
        vm.prank(BOB);
        controller.commit(commitmentB);
        vm.warp(1010);
        controller.beginReveal();

        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.ForecastDomainMismatch.selector);
        controller.reveal(q, SALT_B);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.ForecastDomainMismatch.selector);
        controller.reveal(_b(), SALT_A);
        assertFalse(controller.getForecast(1, ALICE).revealed);
        assertFalse(controller.getForecast(1, ALICE).valid);

        vm.prank(BOB);
        vm.expectRevert(
            abi.encodeWithSelector(ForecastValidation.ProbabilityBelowMinimum.selector, uint256(0), uint256(0))
        );
        controller.reveal(invalid, SALT_B);
        assertFalse(controller.getForecast(1, BOB).revealed);
        assertFalse(controller.getForecast(1, BOB).valid);
    }

    function test_revealRejectsWrongPhaseCuratorMissingDuplicateAndLateCalls() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitmentA = _commitment(1, ALICE, q, SALT_A);

        vm.prank(ALICE);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.REVEAL, Phase.COMMIT));
        controller.reveal(q, SALT_A);

        vm.prank(ALICE);
        controller.commit(commitmentA);
        vm.warp(1010);
        controller.beginReveal();

        vm.prank(address(0x3333));
        vm.expectRevert(EnsembleEpochController.WrongCurator.selector);
        controller.reveal(q, SALT_A);

        vm.prank(BOB);
        vm.expectRevert(EnsembleEpochController.MissingCommitment.selector);
        controller.reveal(_b(), SALT_B);

        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.RevealExists.selector);
        controller.reveal(q, SALT_A);

        vm.warp(1030);
        vm.prank(BOB);
        vm.expectRevert(EnsembleEpochController.RevealWindowClosed.selector);
        controller.reveal(_b(), SALT_B);
        assertFalse(controller.getForecast(1, BOB).valid);
    }

    function test_revealStoresOnlyExactValidCommittedForecast() public {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);

        Forecast memory forecast = controller.getForecast(1, ALICE);
        assertTrue(forecast.revealed);
        assertTrue(forecast.valid);
        assertFalse(forecast.scored);
        for (uint256 i; i < 5; ++i) {
            assertEq(forecast.qWad[i], q[i]);
        }
    }

    function test_beginRevealOpensOnlyAtCommitDeadline() public {
        vm.warp(1000);
        _open();
        vm.warp(1009);
        vm.expectRevert(EnsembleEpochController.CommitWindowOpen.selector);
        controller.beginReveal();

        vm.warp(1010);
        controller.beginReveal();
        assertEq(uint256(controller.currentPhase()), uint256(Phase.REVEAL));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.COMMIT, Phase.REVEAL));
        controller.beginReveal();
    }

    function test_commitRejectsWrongPhaseCuratorDuplicateAndLateCalls() public {
        vm.warp(1000);
        vm.prank(ALICE);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.COMMIT, Phase.IDLE));
        controller.commit(bytes32(uint256(1)));

        _open();
        vm.prank(address(0x3333));
        vm.expectRevert(EnsembleEpochController.WrongCurator.selector);
        controller.commit(bytes32(uint256(1)));

        vm.prank(ALICE);
        controller.commit(bytes32(uint256(1)));
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.CommitmentExists.selector);
        controller.commit(bytes32(uint256(2)));

        vm.warp(1010);
        vm.prank(BOB);
        vm.expectRevert(EnsembleEpochController.CommitWindowClosed.selector);
        controller.commit(bytes32(uint256(2)));
    }

    function test_commitStoresImmutableCommitmentWithoutRevealData() public {
        vm.warp(1000);
        _open();
        bytes32 commitment = bytes32(uint256(0xaaaa));
        vm.prank(ALICE);
        controller.commit(commitment);

        Forecast memory forecast = controller.getForecast(1, ALICE);
        assertEq(forecast.commitment, commitment);
        assertFalse(forecast.revealed);
        assertFalse(forecast.valid);
        assertFalse(forecast.scored);
        for (uint256 i; i < 5; ++i) {
            assertEq(forecast.qWad[i], 0);
        }
    }

    function test_openEpochRejectsTimestampOverflow() public {
        vm.warp(uint256(type(uint64).max) + 1);
        vm.prank(OWNER);
        vm.expectRevert(CommitReveal.TimestampOverflow.selector);
        controller.openEpoch(_config(), OPENING_REFERENCE_TICK, GRID_HASH);

        vm.warp(type(uint64).max - 5);
        EpochConfig memory config = _config();
        config.activationDeadline = type(uint64).max;
        config.fixedCloseCap = type(uint64).max;
        vm.prank(OWNER);
        vm.expectRevert(CommitReveal.TimestampOverflow.selector);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);
    }

    function test_openEpochRejectsInvalidTimeConfiguration() public {
        vm.warp(1000);
        EpochConfig memory config = _config();
        config.commitDuration = 0;
        _expectInvalidOpen(config);

        config = _config();
        config.revealDuration = 0;
        _expectInvalidOpen(config);

        config = _config();
        config.observationDuration = 0;
        _expectInvalidOpen(config);

        config = _config();
        config.fixedCloseCap = 0;
        _expectInvalidOpen(config);

        config = _config();
        config.fixedCloseCap = 1030;
        config.activationDeadline = 1030;
        _expectInvalidOpen(config);

        config = _config();
        config.activationDeadline = 1030;
        _expectInvalidOpen(config);

        config = _config();
        config.activationDeadline = 1201;
        _expectInvalidOpen(config);
    }

    function test_openEpochRequiresOwnerAndIdlePhase() public {
        vm.warp(1000);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        controller.openEpoch(_config(), OPENING_REFERENCE_TICK, GRID_HASH);

        _open();
        vm.prank(OWNER);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.IDLE, Phase.COMMIT));
        controller.openEpoch(_config(), OPENING_REFERENCE_TICK, GRID_HASH);
    }

    function test_openEpochBindsConfigAndInitializesOnlySetupClock() public {
        vm.warp(1000);
        EpochConfig memory config = _config();
        vm.prank(OWNER);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);

        EpochState memory state = controller.getState();
        assertEq(uint256(state.phase), uint256(Phase.COMMIT));
        assertEq(state.epoch, 1);
        assertEq(state.generation, 1);
        assertEq(state.openedAt, 1000);
        assertEq(state.commitDeadline, 1010);
        assertEq(state.revealDeadline, 1030);
        assertEq(state.activationDeadline, 1100);
        assertEq(state.fixedCloseCap, 1200);
        assertEq(state.openingReferenceTick, OPENING_REFERENCE_TICK);
        assertEq(state.gridHash, GRID_HASH);
        assertFalse(state.observationInitialized);
        assertEq(state.observationStartedAt, 0);
        assertEq(state.observationEndsAt, 0);

        EpochConfig memory stored = controller.getConfig();
        assertEq(abi.encode(stored), abi.encode(config));
        (, uint256[2] memory weights, bytes32 rosterHash) = controller.getRoster();
        assertEq(weights[0] + weights[1], WAD);
        bytes32 expectedConfigHash = keccak256(
            abi.encode(
                block.chainid,
                address(controller),
                POOL_ID,
                uint64(1),
                uint64(1),
                OPENING_REFERENCE_TICK,
                GRID_HASH,
                rosterHash,
                config
            )
        );
        assertEq(controller.getConfigHash(1), expectedConfigHash);
        assertEq(state.configHash, expectedConfigHash);
    }

    function test_constructorRejectsInvalidRoster() public {
        address[] memory curators = new address[](1);
        curators[0] = ALICE;
        uint256[] memory weights = new uint256[](1);
        weights[0] = WAD;
        vm.expectRevert(EnsembleEpochController.RosterMismatch.selector);
        new EnsembleEpochController(OWNER, POOL_ID, ROUTER, curators, weights);

        curators = new address[](2);
        curators[0] = ALICE;
        curators[1] = ALICE;
        weights = new uint256[](2);
        weights[0] = WAD / 2;
        weights[1] = WAD / 2;
        vm.expectRevert(EnsembleEpochController.RosterMismatch.selector);
        new EnsembleEpochController(OWNER, POOL_ID, ROUTER, curators, weights);

        curators[1] = BOB;
        weights[0] = 0;
        weights[1] = WAD;
        vm.expectRevert(EnsembleEpochController.InvalidRosterWeights.selector);
        new EnsembleEpochController(OWNER, POOL_ID, ROUTER, curators, weights);

        weights[0] = WAD / 2;
        weights[1] = WAD / 2 - 1;
        vm.expectRevert(EnsembleEpochController.InvalidRosterWeights.selector);
        new EnsembleEpochController(OWNER, POOL_ID, ROUTER, curators, weights);
    }

    function test_constructorBindsDomainAndOrderedRoster() public view {
        assertEq(controller.owner(), OWNER);
        assertEq(controller.poolId(), POOL_ID);
        assertEq(controller.router(), ROUTER);
        assertEq(uint256(controller.currentPhase()), uint256(Phase.IDLE));

        (address[2] memory curators, uint256[2] memory weights, bytes32 rosterHash) = controller.getRoster();
        assertEq(curators[0], ALICE);
        assertEq(curators[1], BOB);
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
        assertEq(rosterHash, keccak256(abi.encode(curators, weights)));
    }

    function _getHistoricalState(uint64 epoch) internal view returns (EpochState memory state) {
        (bool success, bytes memory data) =
            address(controller).staticcall(abi.encodeWithSignature("getHistoricalState(uint64)", epoch));
        assertTrue(success, "historical state view unavailable");
        state = abi.decode(data, (EpochState));
    }

    function _assertHistoricalObservation(EpochState memory historical, EpochState memory finalized) internal pure {
        assertEq(uint256(historical.phase), uint256(Phase.FINALIZED));
        assertEq(historical.epoch, 1);
        assertEq(historical.generation, 1);
        assertTrue(historical.observationInitialized);
        assertEq(historical.observationStartedAt, 1040);
        assertEq(historical.observationEndsAt, 1140);
        assertEq(historical.startingTick, -60);
        assertEq(historical.lastObservedAt, 1040);
        assertEq(historical.lastTick, -60);
        assertEq(historical.activePositionSetHash, bytes32(uint256(0x5555)));
        assertEq(historical.observationSwapCount, finalized.observationSwapCount);
        for (uint256 i; i < 5; ++i) {
            assertEq(historical.elapsedSeconds[i], finalized.elapsedSeconds[i]);
        }
        assertEq(abi.encode(historical), abi.encode(finalized));
    }

    function _validRoster() internal pure returns (address[] memory curators, uint256[] memory weights) {
        curators = new address[](2);
        curators[0] = ALICE;
        curators[1] = BOB;
        weights = new uint256[](2);
        weights[0] = WAD / 2;
        weights[1] = WAD / 2;
    }

    function _applySingle() internal {
        (bytes32 digest, bytes32 rosterHash) = _lockSingle();
        vm.warp(1040);
        vm.prank(ROUTER);
        controller.markAllocationApplied(
            POOL_ID, 1, GRID_HASH, rosterHash, digest, bytes32(uint256(0x5555)), ALLOCATION_HASH, -60
        );
    }

    function _lockSingle() internal returns (bytes32 digest, bytes32 rosterHash) {
        vm.warp(1000);
        _open();
        uint256[5] memory q = _aInitial();
        bytes32 commitment = _commitment(1, ALICE, q, SALT_A);
        vm.prank(ALICE);
        controller.commit(commitment);
        vm.warp(1010);
        controller.beginReveal();
        vm.prank(ALICE);
        controller.reveal(q, SALT_A);
        vm.warp(1030);
        controller.lockCohort();
        return (controller.getPolicyDigest(1), controller.getState().rosterHash);
    }

    function _commitment(uint64 epoch, address curator, uint256[5] memory q, bytes32 salt)
        internal
        view
        returns (bytes32)
    {
        EpochState memory state = controller.getState();
        return ForecastValidation.commitment(
            block.chainid,
            address(controller),
            POOL_ID,
            epoch,
            state.openingReferenceTick,
            state.gridHash,
            state.rosterHash,
            curator,
            q,
            salt
        );
    }

    function _aInitial() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _b() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _expectInvalidOpen(EpochConfig memory config) internal {
        vm.prank(OWNER);
        vm.expectRevert(EnsembleEpochController.InvalidTimeConfig.selector);
        controller.openEpoch(config, OPENING_REFERENCE_TICK, GRID_HASH);
    }

    function _open() internal {
        vm.prank(OWNER);
        controller.openEpoch(_config(), OPENING_REFERENCE_TICK, GRID_HASH);
    }

    function _config() internal pure returns (EpochConfig memory config) {
        config.commitDuration = 10;
        config.revealDuration = 20;
        config.observationDuration = 100;
        config.activationDeadline = 1100;
        config.fixedCloseCap = 1200;
        config.callbackGracePeriod = 30;
        config.tickSpacing = 60;
        config.centralHalfWidth = 120;
        config.passiveAnchorWad = 0;
        config.tickSecondsPackingSafety = 1;
    }
}
