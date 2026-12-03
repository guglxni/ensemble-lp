// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {CommitReveal} from "../../src/libraries/CommitReveal.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";
import {EnsembleOpenEpoch} from "../../src/open/EnsembleOpenEpoch.sol";
import {EnsembleOpenScoring} from "../../src/open/EnsembleOpenScoring.sol";
import {MAX_COHORT, OpenAggregateReason, OpenPolicy} from "../../src/open/OpenRosterTypes.sol";
import {EpochConfig, EpochState, FinalizeReason, Phase, WAD} from "../../src/types/EnsembleTypes.sol";

contract OpenRosterEpochTest is Test {
    address internal constant OWNER = address(0x1001);
    address internal constant ROUTER = address(0x1002);
    bytes32 internal constant GRID = bytes32(uint256(0x2222));
    int24 internal constant TICK = -120;

    EnsembleOpenEpoch internal epoch;
    EnsembleOpenScoring internal scoring;

    function setUp() public {
        vm.warp(1_000_000);
        scoring = new EnsembleOpenScoring();
        epoch = new EnsembleOpenEpoch(OWNER, bytes32(uint256(0x1111)), ROUTER, scoring);
    }

    function test_anyWalletCanCommitOnceAndAThirtyThirdIsRejected() public {
        _open();
        for (uint256 i; i < MAX_COHORT; ++i) {
            address who = vm.addr(i + 1);
            vm.prank(who);
            epoch.commit(bytes32(uint256(i + 1)));
        }
        assertEq(epoch.getParticipants(1).length, MAX_COHORT);
        vm.prank(vm.addr(1));
        vm.expectRevert(EnsembleOpenEpoch.CommitmentExists.selector);
        epoch.commit(bytes32(uint256(999)));
        vm.prank(vm.addr(MAX_COHORT + 1));
        vm.expectRevert(EnsembleOpenEpoch.CohortFull.selector);
        epoch.commit(bytes32(uint256(1000)));
    }

    function test_commitRejectsZeroLateAndWrongPhase() public {
        vm.prank(OWNER);
        vm.expectRevert(abi.encodeWithSelector(EnsembleOpenEpoch.WrongPhase.selector, Phase.COMMIT, Phase.IDLE));
        epoch.commit(bytes32(uint256(1)));
        _open();
        vm.prank(address(0xBEEF));
        vm.expectRevert(EnsembleOpenEpoch.InvalidCommitment.selector);
        epoch.commit(bytes32(0));
        vm.warp(epoch.getState().commitDeadline);
        vm.prank(address(0xBEEF));
        vm.expectRevert(EnsembleOpenEpoch.CommitWindowClosed.selector);
        epoch.commit(bytes32(uint256(1)));
    }

    function test_revealBindsTheSenderHashAndTheBins() public {
        _open();
        uint256[5] memory q = _qA();
        bytes32 salt = bytes32(uint256(0xA11CE));
        address alice = vm.addr(1);
        bytes32 commitment = epoch.forecastCommitment(1, TICK, GRID, epoch.rosterHashFor(1), alice, q, salt);
        vm.prank(alice);
        epoch.commit(commitment);
        vm.warp(epoch.getState().commitDeadline);
        epoch.beginReveal();

        uint256[5] memory other = _qB();
        vm.prank(alice);
        vm.expectRevert(EnsembleOpenEpoch.ForecastDomainMismatch.selector);
        epoch.reveal(other, salt);
        vm.prank(vm.addr(2));
        vm.expectRevert(EnsembleOpenEpoch.MissingCommitment.selector);
        epoch.reveal(q, salt);

        vm.prank(alice);
        epoch.reveal(q, salt);
        assertTrue(epoch.getForecast(1, alice).valid);
        vm.prank(alice);
        vm.expectRevert(EnsembleOpenEpoch.RevealExists.selector);
        epoch.reveal(q, salt);
    }

    function test_threeVisitorsLockIntoACohortPool() public {
        _open();
        address[3] memory people = [vm.addr(1), vm.addr(2), vm.addr(3)];
        uint256[5] memory qA = _qA();
        uint256[5] memory qB = _qB();
        uint256[5] memory qC = _qC();
        uint256[5][3] memory qs = [qA, qB, qC];
        for (uint256 i; i < 3; ++i) {
            bytes32 salt = bytes32(uint256(100 + i));
            bytes32 commitment =
                epoch.forecastCommitment(1, TICK, GRID, epoch.getState().rosterHash, people[i], qs[i], salt);
            vm.prank(people[i]);
            epoch.commit(commitment);
        }
        EpochState memory state = epoch.getState();
        vm.warp(state.commitDeadline);
        epoch.beginReveal();
        for (uint256 i; i < 3; ++i) {
            vm.prank(people[i]);
            epoch.reveal(qs[i], bytes32(uint256(100 + i)));
        }
        vm.expectRevert(EnsembleOpenEpoch.RevealWindowOpen.selector);
        epoch.lockCohort();
        vm.warp(state.revealDeadline);
        epoch.lockCohort();
        OpenPolicy memory policy = epoch.getPolicy(1);
        assertEq(uint256(policy.reason), uint256(OpenAggregateReason.COHORT_VALID));
        assertEq(policy.validCount, 3);
        uint256 sum;
        for (uint256 i; i < 5; ++i) {
            sum += policy.aggregateQWad[i];
        }
        assertEq(sum, WAD);
        assertEq(epoch.getValidForecasters(1).length, 3);
        assertEq(uint256(epoch.currentPhase()), uint256(Phase.REVEAL));
    }

    function test_emptyCohortFinalizesWithoutAForecast() public {
        _open();
        EpochState memory state = epoch.getState();
        vm.warp(state.commitDeadline);
        epoch.beginReveal();
        vm.warp(state.revealDeadline);
        epoch.lockCohort();
        assertEq(uint256(epoch.currentPhase()), uint256(Phase.FINALIZED));
        assertEq(uint256(epoch.getState().finalizeReason), uint256(FinalizeReason.NO_APPLIED_FORECAST));
    }

    function test_durationCapAndOrdering() public {
        EpochConfig memory config = _config();
        config.commitDuration = epoch.MAX_COMMIT_DURATION_SECONDS() + 1;
        vm.prank(OWNER);
        vm.expectRevert(EnsembleOpenEpoch.InvalidTimeConfig.selector);
        epoch.openEpoch(config, TICK, GRID);

        config = _config();
        config.activationDeadline = uint64(block.timestamp + 50);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleOpenEpoch.InvalidTimeConfig.selector);
        epoch.openEpoch(config, TICK, GRID);

        vm.expectRevert(EnsembleOpenEpoch.UnauthorizedOwner.selector);
        epoch.openEpoch(_config(), TICK, GRID);
    }

    function test_requestCloseAndFinalizeStayPermissionlessAfterTheirWindows() public {
        _open();
        _lockSingle(vm.addr(4), _qA());
        bytes32 positionHash = bytes32(uint256(0x5555));
        bytes32 allocationHash = bytes32(uint256(0x6666));
        EpochState memory state = epoch.getState();
        bytes32 digest = epoch.getPolicyDigest(1);
        bytes32 pool = epoch.poolId();
        vm.warp(state.activationDeadline);
        vm.prank(ROUTER);
        vm.expectRevert(EnsembleOpenEpoch.ApplicationWindowClosed.selector);
        epoch.markAllocationApplied(pool, 1, GRID, state.rosterHash, digest, positionHash, allocationHash, TICK);
        vm.warp(state.revealDeadline + 1);
        vm.prank(ROUTER);
        epoch.markAllocationApplied(pool, 1, GRID, state.rosterHash, digest, positionHash, allocationHash, TICK);
        assertEq(uint256(epoch.currentPhase()), uint256(Phase.ACTIVE));
        vm.expectRevert(EnsembleOpenEpoch.CloseWindowOpen.selector);
        epoch.requestClose();
        vm.warp(epoch.getState().observationEndsAt);
        epoch.requestClose();
        vm.expectRevert(EnsembleOpenEpoch.GracePeriodActive.selector);
        epoch.finalizeManual();
        vm.warp(epoch.getState().observationEndsAt + epoch.getConfig().callbackGracePeriod);
        epoch.finalizeManual();
        assertEq(uint256(epoch.currentPhase()), uint256(Phase.FINALIZED));
    }

    function test_ownerCanAbortAStuckRevealAndReopen() public {
        _open();
        vm.prank(vm.addr(1));
        epoch.commit(bytes32(uint256(1)));
        vm.prank(vm.addr(1));
        vm.expectRevert(EnsembleOpenEpoch.UnauthorizedOwner.selector);
        epoch.abortEpoch();
        vm.prank(OWNER);
        epoch.abortEpoch();
        assertEq(uint256(epoch.currentPhase()), uint256(Phase.FINALIZED));
        vm.prank(OWNER);
        epoch.resetEpoch();
        assertEq(uint256(epoch.currentPhase()), uint256(Phase.IDLE));
        _open();
        assertEq(epoch.getState().epoch, 2);
        assertEq(epoch.rosterHashFor(2), epoch.getState().rosterHash);
        assertTrue(
            epoch.rosterHashFor(2) != CommitReveal.rosterHash([address(0x1), address(0x2)], [uint256(WAD / 2), WAD / 2])
        );
    }

    function test_rosterHashMatchesTheCommitmentDomain() public view {
        bytes32 hash = epoch.rosterHashFor(7);
        bytes32 again = keccak256(
            abi.encode(
                keccak256("ENSEMBLELP_OPEN_ROSTER_V1"),
                block.chainid,
                address(epoch),
                epoch.poolId(),
                uint64(7),
                MAX_COHORT
            )
        );
        assertEq(hash, again);
        uint256[5] memory q = _qA();
        assertEq(
            epoch.forecastCommitment(7, TICK, GRID, hash, address(0xBEEF), q, bytes32(uint256(1))),
            ForecastValidation.commitment(
                block.chainid,
                address(epoch),
                epoch.poolId(),
                7,
                TICK,
                GRID,
                hash,
                address(0xBEEF),
                q,
                bytes32(uint256(1))
            )
        );
    }

    function _open() internal {
        vm.prank(OWNER);
        epoch.openEpoch(_config(), TICK, GRID);
    }

    function _lockSingle(address who, uint256[5] memory q) internal {
        bytes32 salt = bytes32(uint256(0x51));
        bytes32 commitment = epoch.forecastCommitment(1, TICK, GRID, epoch.getState().rosterHash, who, q, salt);
        vm.prank(who);
        epoch.commit(commitment);
        vm.warp(epoch.getState().commitDeadline);
        epoch.beginReveal();
        vm.prank(who);
        epoch.reveal(q, salt);
        vm.warp(epoch.getState().revealDeadline);
        epoch.lockCohort();
        assertEq(uint256(epoch.getPolicy(1).reason), uint256(OpenAggregateReason.SINGLE_VALID));
    }

    function _config() internal view returns (EpochConfig memory config) {
        config.commitDuration = 100;
        config.revealDuration = 100;
        config.observationDuration = 100;
        config.activationDeadline = uint64(block.timestamp + 400);
        config.fixedCloseCap = uint64(block.timestamp + 800);
        config.callbackGracePeriod = 30;
        config.tickSpacing = 60;
        config.centralHalfWidth = 120;
        config.passiveAnchorWad = 0;
        config.tickSecondsPackingSafety = 1;
    }

    function _qA() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _qC() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
    }
}
