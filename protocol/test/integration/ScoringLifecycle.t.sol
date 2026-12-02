// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {V4HarnessBase} from "./V4HarnessBase.t.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {
    CuratorScoreRecord,
    EpochScoreRecord,
    EpochConfig,
    EpochState,
    Phase,
    SCORE_SET_DOMAIN,
    WAD
} from "../../src/types/EnsembleTypes.sol";

uint256 constant MALFORMED_OCCUPANCY = 1;
uint256 constant ZERO_WEIGHT = 2;
uint256 constant MISSUMMED_WEIGHTS = 3;
uint256 constant ONE_VALID_WEIGHT_MUTATION = 4;
uint256 constant NONZERO_MISSING_SCORE = 5;

contract MalformedScoringModule {
    uint256 internal immutable MODE;

    constructor(uint256 mode_) {
        MODE = mode_;
    }

    function score(uint256[5] memory, uint256[5] memory, bool, bool, uint256[2] memory, uint64[5] memory)
        external
        view
        returns (uint256[5] memory yWad, int256[2] memory scores, uint256[2] memory newWeights)
    {
        yWad = [uint256(0), 0, WAD, 0, 0];
        scores = [int256(123), -456];
        newWeights = [uint256(WAD / 2), WAD / 2];
        if (MODE == MALFORMED_OCCUPANCY) yWad = [uint256(0), 0, 0, 0, 0];
        if (MODE == ZERO_WEIGHT) newWeights = [uint256(0), WAD];
        if (MODE == MISSUMMED_WEIGHTS) newWeights = [uint256(WAD / 2), WAD / 2 - 1];
        if (MODE == ONE_VALID_WEIGHT_MUTATION) newWeights = [uint256(WAD / 4), 3 * WAD / 4];
        if (MODE == NONZERO_MISSING_SCORE) scores[1] = 1;
    }
}

contract ScoringLifecycleTest is V4HarnessBase {
    event CuratorScored(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        address indexed curator,
        int256 score,
        uint256 oldWeight,
        uint256 newWeight
    );
    event EpochScored(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        bytes32 priorRosterHash,
        bytes32 newRosterHash,
        bytes32 scoreSetHash,
        uint256[5] yWad,
        uint256[2] newWeights
    );

    bytes32 internal constant SALT_B = bytes32(uint256(0xbbbb));

    function test_finalizationUpdatesPersistentWeightsAndMarksValidForecasts() public {
        _finalizeBoth();

        (, uint256[2] memory weights,) = hook.getRoster();
        assertGt(weights[0], weights[1]);
        assertEq(weights[0] + weights[1], WAD);
        assertTrue(hook.getForecast(1, ALICE).scored);
        assertTrue(hook.getForecast(1, BOB).scored);
    }

    function test_finalizationStoresAvailableRecordsAndDomainBoundScoreSetHash() public {
        _closeBoth();
        EpochState memory closed = hook.getState();
        bytes32 lockedPolicyDigest = closed.policyDigest;
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        (uint256[5] memory expectedY, int256[2] memory expectedScores, uint256[2] memory expectedWeights) =
            scoring.score(_q(), _qB(), true, true, priors, closed.elapsedSeconds);
        bool[2] memory availability = [true, true];
        bytes32 expectedHash = keccak256(
            abi.encode(
                SCORE_SET_DOMAIN,
                block.chainid,
                address(hook),
                hook.poolId(),
                closed.epoch,
                closed.gridHash,
                closed.rosterHash,
                expectedY,
                availability,
                expectedScores,
                priors,
                expectedWeights
            )
        );

        address[2] memory curators = [ALICE, BOB];
        bytes32 expectedNewRosterHash = keccak256(abi.encode(curators, expectedWeights));
        vm.warp(1170);
        vm.expectEmit(true, true, true, true, address(hook));
        emit CuratorScored(hook.poolId(), 1, ALICE, expectedScores[0], priors[0], expectedWeights[0]);
        vm.expectEmit(true, true, true, true, address(hook));
        emit CuratorScored(hook.poolId(), 1, BOB, expectedScores[1], priors[1], expectedWeights[1]);
        vm.expectEmit(true, true, false, true, address(hook));
        emit EpochScored(
            hook.poolId(), 1, closed.rosterHash, expectedNewRosterHash, expectedHash, expectedY, expectedWeights
        );
        hook.finalizeManual();

        CuratorScoreRecord memory scoreA = hook.getCuratorScore(1, ALICE);
        CuratorScoreRecord memory scoreB = hook.getCuratorScore(1, BOB);
        assertTrue(scoreA.available);
        assertTrue(scoreB.available);
        assertEq(scoreA.score, expectedScores[0]);
        assertEq(scoreB.score, expectedScores[1]);
        assertEq(scoreA.oldWeight, priors[0]);
        assertEq(scoreB.oldWeight, priors[1]);
        assertEq(scoreA.newWeight, expectedWeights[0]);
        assertEq(scoreB.newWeight, expectedWeights[1]);

        EpochScoreRecord memory epochScore = hook.getEpochScore(1);
        assertTrue(epochScore.available);
        assertEq(epochScore.priorRosterHash, closed.rosterHash);
        assertEq(epochScore.scoreSetHash, expectedHash);
        for (uint256 i; i < 5; ++i) {
            assertEq(epochScore.yWad[i], expectedY[i]);
        }
        assertEq(hook.getPolicy(1).predictorScoreSetHash, expectedHash);
        assertEq(hook.getPolicyDigest(1), lockedPolicyDigest);
        assertEq(hook.getState().policyDigest, lockedPolicyDigest);
        assertEq(hook.getState().rosterHash, closed.rosterHash);
    }

    function test_singleValidPreservesMissingWeightAndScoreUnavailable() public {
        _applyDefaultCenter();
        bytes32 priorRosterHash = hook.getState().rosterHash;
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();

        (, uint256[2] memory weights, bytes32 currentRosterHash) = hook.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
        assertEq(currentRosterHash, priorRosterHash);
        assertTrue(hook.getForecast(1, ALICE).scored);
        assertFalse(hook.getForecast(1, BOB).scored);

        CuratorScoreRecord memory scoreA = hook.getCuratorScore(1, ALICE);
        assertTrue(scoreA.available);
        assertEq(scoreA.score, 693147180559945309);
        assertEq(scoreA.oldWeight, WAD / 2);
        assertEq(scoreA.newWeight, WAD / 2);
        vm.expectRevert(bytes4(keccak256("ScoreUnavailable()")));
        hook.getCuratorScore(1, BOB);

        EpochScoreRecord memory epochScore = hook.getEpochScore(1);
        assertTrue(epochScore.available);
        assertEq(epochScore.yWad[2], WAD);
        assertEq(epochScore.yWad[0] + epochScore.yWad[1] + epochScore.yWad[3] + epochScore.yWad[4], 0);
    }

    function test_nextEpochCommitmentsAndAggregationUseUpdatedWeights() public {
        _finalizeBoth();
        uint256 expectedWeightA = hook.getCuratorScore(1, ALICE).newWeight;
        uint256 expectedWeightB = hook.getCuratorScore(1, BOB).newWeight;
        bytes32 epochOnePolicyDigest = hook.getPolicyDigest(1);
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        vm.prank(OWNER);
        hook.resetEpoch();

        vm.warp(1200);
        EpochConfig memory config = _config();
        config.activationDeadline = 1400;
        config.fixedCloseCap = 1500;
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        hook.openEpoch(config, int24(999), gridHash);
        EpochState memory opened = hook.getState();
        address[2] memory curators = [ALICE, BOB];
        uint256[2] memory expectedWeights = [expectedWeightA, expectedWeightB];
        assertEq(opened.rosterHash, keccak256(abi.encode(curators, expectedWeights)));

        _lockBoth();
        uint256[5] memory expectedAggregate =
            ForecastValidation.aggregate(_q(), _qB(), expectedWeightA, expectedWeightB);
        uint256[5] memory actualAggregate = hook.getPolicy(2).aggregateQWad;
        for (uint256 i; i < 5; ++i) {
            assertEq(actualAggregate[i], expectedAggregate[i]);
        }
        assertEq(hook.getState().rosterHash, opened.rosterHash);
        assertEq(hook.getPolicyDigest(1), epochOnePolicyDigest);
        assertEq(hook.getHistoricalState(1).epoch, 1);
        assertTrue(hook.getHistoricalState(1).observationInitialized);
        assertTrue(hook.getForecast(1, ALICE).scored);
        assertTrue(hook.getCuratorScore(1, ALICE).available);
        assertTrue(hook.getEpochScore(1).available);
    }

    function test_consecutiveMissingAndReentryUseExactStoredWeights() public {
        _finalizeBoth();
        uint256[2] memory weightsAfterFirst =
            [hook.getCuratorScore(1, ALICE).newWeight, hook.getCuratorScore(1, BOB).newWeight];
        _removeAndReset();
        _reopen(1200, 1400, 1500);
        _lockAliceCurrent();
        _applyCloseFinalizeCurrent(1240);

        (, uint256[2] memory weightsAfterMissing,) = hook.getRoster();
        assertEq(weightsAfterMissing[0], weightsAfterFirst[0]);
        assertEq(weightsAfterMissing[1], weightsAfterFirst[1]);
        CuratorScoreRecord memory secondA = hook.getCuratorScore(2, ALICE);
        assertEq(secondA.oldWeight, weightsAfterFirst[0]);
        assertEq(secondA.newWeight, weightsAfterFirst[0]);
        assertFalse(hook.getForecast(2, BOB).scored);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(2, BOB);

        _removeAndReset();
        _reopen(1400, 1600, 1700);
        _lockBoth();
        uint256[5] memory expectedAggregate =
            ForecastValidation.aggregate(_q(), _qB(), weightsAfterFirst[0], weightsAfterFirst[1]);
        uint256[5] memory reentryAggregate = hook.getPolicy(3).aggregateQWad;
        for (uint256 i; i < 5; ++i) {
            assertEq(reentryAggregate[i], expectedAggregate[i]);
        }
        assertTrue(hook.getEpochScore(1).available);
        assertTrue(hook.getEpochScore(2).available);
        assertTrue(hook.getHistoricalState(1).observationInitialized);
        assertTrue(hook.getHistoricalState(2).observationInitialized);
    }

    function test_constructorRejectsZeroScoringAndExposesModule() public {
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes memory initCode = abi.encodePacked(
            type(EnsembleHook).creationCode,
            abi.encode(
                IPoolManager(address(manager)),
                address(router),
                EnsembleScoring(address(0)),
                currency0,
                currency1,
                FEE,
                TICK_SPACING,
                OWNER,
                curators,
                weights
            )
        );
        (bytes32 salt,) = _mineHookAddress(initCode);
        vm.expectRevert(EnsembleHook.ZeroScoring.selector);
        new EnsembleHook{salt: salt}(
            IPoolManager(address(manager)),
            address(router),
            EnsembleScoring(address(0)),
            currency0,
            currency1,
            FEE,
            TICK_SPACING,
            OWNER,
            curators,
            weights
        );

        _deployHook();
        assertEq(address(hook.scoring()), address(scoring));
    }

    function test_zeroValidEpochNeverCreatesScores() public {
        _initializeAndOpen();
        EpochState memory opened = hook.getState();
        vm.warp(opened.commitDeadline);
        hook.beginReveal();
        vm.warp(opened.revealDeadline);
        hook.lockCohort();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        assertEq(hook.getPolicy(1).predictorScoreSetHash, bytes32(0));
        assertFalse(hook.getForecast(1, ALICE).scored);
        assertFalse(hook.getForecast(1, BOB).scored);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getEpochScore(1);
    }

    function test_failedAllocationNeverCreatesScores() public {
        _initializeAndOpen();
        _lockSingle();
        vm.prank(address(router));
        hook.markAllocationFailed();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        assertEq(hook.getPolicy(1).predictorScoreSetHash, bytes32(0));
        assertFalse(hook.getForecast(1, ALICE).scored);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getEpochScore(1);
        (, uint256[2] memory weights,) = hook.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
    }

    function test_scoringFailureRollsBackEntireFinalization() public {
        _deployHookWithPriors(1, WAD - 1);
        vm.prank(OWNER);
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        hook.openEpoch(config, int24(999), gridHash);
        _lockForecasts(_qLowCenter(), _qHighCenter());
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.warp(1140);
        hook.requestClose();
        bytes32 closingState = keccak256(abi.encode(hook.getState()));
        (, uint256[2] memory priorWeights, bytes32 priorRosterHash) = hook.getRoster();

        vm.warp(1170);
        vm.expectRevert(bytes4(keccak256("RoundedWeightVanished()")));
        hook.finalizeManual();

        assertEq(keccak256(abi.encode(hook.getState())), closingState);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.CLOSING));
        (, uint256[2] memory unchangedWeights, bytes32 unchangedRosterHash) = hook.getRoster();
        assertEq(unchangedWeights[0], priorWeights[0]);
        assertEq(unchangedWeights[1], priorWeights[1]);
        assertEq(unchangedRosterHash, priorRosterHash);
        assertFalse(hook.getForecast(1, ALICE).scored);
        assertFalse(hook.getForecast(1, BOB).scored);
        assertEq(hook.getPolicy(1).predictorScoreSetHash, bytes32(0));
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getEpochScore(1);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, ALICE);
    }

    function test_invalidScoreResultRejectsMalformedOccupancy() public {
        _deployHookWithMalformedResult(MALFORMED_OCCUPANCY);
        _closeBoth();
        _assertInvalidScoreResultRollsBack();
    }

    function test_invalidScoreResultRejectsZeroWeight() public {
        _deployHookWithMalformedResult(ZERO_WEIGHT);
        _closeBoth();
        _assertInvalidScoreResultRollsBack();
    }

    function test_invalidScoreResultRejectsMissummedWeights() public {
        _deployHookWithMalformedResult(MISSUMMED_WEIGHTS);
        _closeBoth();
        _assertInvalidScoreResultRollsBack();
    }

    function test_invalidScoreResultRejectsOneValidWeightMutation() public {
        _deployHookWithMalformedResult(ONE_VALID_WEIGHT_MUTATION);
        _closeSingle();
        _assertInvalidScoreResultRollsBack();
    }

    function test_invalidScoreResultRejectsNonzeroMissingScorePlaceholder() public {
        _deployHookWithMalformedResult(NONZERO_MISSING_SCORE);
        _closeSingle();
        _assertInvalidScoreResultRollsBack();
    }

    function _assertInvalidScoreResultRollsBack() internal {
        bytes32 closingState = keccak256(abi.encode(hook.getState()));
        (, uint256[2] memory priorWeights, bytes32 priorRosterHash) = hook.getRoster();

        vm.warp(1170);
        vm.expectRevert(EnsembleHook.InvalidScoreResult.selector);
        hook.finalizeManual();

        assertEq(keccak256(abi.encode(hook.getState())), closingState);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.CLOSING));
        (, uint256[2] memory unchangedWeights, bytes32 unchangedRosterHash) = hook.getRoster();
        assertEq(unchangedWeights[0], priorWeights[0]);
        assertEq(unchangedWeights[1], priorWeights[1]);
        assertEq(unchangedRosterHash, priorRosterHash);
        assertEq(hook.getPolicy(1).predictorScoreSetHash, bytes32(0));
        assertFalse(hook.getForecast(1, ALICE).scored);
        assertFalse(hook.getForecast(1, BOB).scored);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getEpochScore(1);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, ALICE);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, BOB);
    }

    function _deployHookWithMalformedResult(uint256 mode) internal {
        MalformedScoringModule malformed = new MalformedScoringModule(mode);
        EnsembleScoring module = EnsembleScoring(address(malformed));
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes memory initCode = abi.encodePacked(
            type(EnsembleHook).creationCode,
            abi.encode(
                IPoolManager(address(manager)),
                address(router),
                module,
                currency0,
                currency1,
                FEE,
                TICK_SPACING,
                OWNER,
                curators,
                weights
            )
        );
        (bytes32 salt, address predicted) = _mineHookAddress(initCode);
        EnsembleHook deployed = new EnsembleHook{salt: salt}(
            IPoolManager(address(manager)),
            address(router),
            module,
            currency0,
            currency1,
            FEE,
            TICK_SPACING,
            OWNER,
            curators,
            weights
        );
        assertEq(address(deployed), predicted);
        vm.prank(OWNER);
        router.setHook(address(deployed));
        hook = deployed;
    }

    function _closeSingle() internal {
        _applyDefaultCenter();
        vm.warp(1140);
        hook.requestClose();
    }

    function _finalizeBoth() internal {
        _closeBoth();
        vm.warp(1170);
        hook.finalizeManual();
    }

    function _closeBoth() internal {
        _initializeAndOpen();
        _lockBoth();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.warp(1140);
        hook.requestClose();
    }

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _qLowCenter() internal pure returns (uint256[5] memory q) {
        q = [uint256(1e12), 1e12, 1e12, 1e12, 999996000000000000];
    }

    function _qHighCenter() internal pure returns (uint256[5] memory q) {
        q = [uint256(1e12), 1e12, 999996000000000000, 1e12, 1e12];
    }

    function _deployHookWithPriors(uint256 priorA, uint256 priorB) internal {
        (address[] memory curators,) = _roster();
        uint256[] memory weights = new uint256[](2);
        weights[0] = priorA;
        weights[1] = priorB;
        bytes memory initCode = _hookInitCode(curators, weights);
        (bytes32 salt, address predicted) = _mineHookAddress(initCode);
        EnsembleHook deployed = new EnsembleHook{salt: salt}(
            IPoolManager(address(manager)),
            address(router),
            scoring,
            currency0,
            currency1,
            FEE,
            TICK_SPACING,
            OWNER,
            curators,
            weights
        );
        assertEq(address(deployed), predicted);
        assertEq(uint160(address(deployed)) & Hooks.ALL_HOOK_MASK, Hooks.AFTER_SWAP_FLAG);
        vm.prank(OWNER);
        router.setHook(address(deployed));
        hook = deployed;
    }

    function _removeAndReset() internal {
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        vm.prank(OWNER);
        hook.resetEpoch();
    }

    function _reopen(uint64 openedAt, uint64 activationDeadline, uint64 fixedCloseCap) internal {
        vm.warp(openedAt);
        EpochConfig memory config = _config();
        config.activationDeadline = activationDeadline;
        config.fixedCloseCap = fixedCloseCap;
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        hook.openEpoch(config, int24(999), gridHash);
    }

    function _applyCloseFinalizeCurrent(uint64 applyAt) internal {
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(applyAt);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        EpochState memory active = hook.getState();
        vm.warp(active.observationEndsAt);
        hook.requestClose();
        vm.warp(active.observationEndsAt + hook.getConfig().callbackGracePeriod);
        hook.finalizeManual();
    }

    function _lockAliceCurrent() internal {
        uint256[5] memory q = _q();
        EpochState memory state = hook.getState();
        bytes32 commitment = ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            state.epoch,
            state.openingReferenceTick,
            state.gridHash,
            state.rosterHash,
            ALICE,
            q,
            SALT_A
        );
        vm.prank(ALICE);
        hook.commit(commitment);
        vm.warp(state.commitDeadline);
        hook.beginReveal();
        vm.prank(ALICE);
        hook.reveal(q, SALT_A);
        vm.warp(state.revealDeadline);
        hook.lockCohort();
    }

    function _lockBoth() internal {
        _lockForecasts(_q(), _qB());
    }

    function _lockForecasts(uint256[5] memory qA, uint256[5] memory qB) internal {
        EpochState memory state = hook.getState();
        bytes32 commitmentA = ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            state.epoch,
            state.openingReferenceTick,
            state.gridHash,
            state.rosterHash,
            ALICE,
            qA,
            SALT_A
        );
        bytes32 commitmentB = ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            state.epoch,
            state.openingReferenceTick,
            state.gridHash,
            state.rosterHash,
            BOB,
            qB,
            SALT_B
        );
        vm.prank(ALICE);
        hook.commit(commitmentA);
        vm.prank(BOB);
        hook.commit(commitmentB);
        vm.warp(state.commitDeadline);
        hook.beginReveal();
        vm.prank(ALICE);
        hook.reveal(qA, SALT_A);
        vm.prank(BOB);
        hook.reveal(qB, SALT_B);
        vm.warp(state.revealDeadline);
        hook.lockCohort();
    }
}
