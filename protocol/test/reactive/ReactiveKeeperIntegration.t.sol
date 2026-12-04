// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {V4HarnessBase} from "../integration/V4HarnessBase.t.sol";
import {
    MalformedScoringModule,
    MALFORMED_OCCUPANCY,
    ZERO_WEIGHT,
    MISSUMMED_WEIGHTS,
    ONE_VALID_WEIGHT_MUTATION,
    NONZERO_MISSING_SCORE
} from "../integration/ScoringLifecycle.t.sol";
import {EnsembleReactiveAdapter} from "../../src/reactive/EnsembleReactiveAdapter.sol";
import {AdapterLaneConfig, KeepAction, KeepOutcome} from "../../src/reactive/types/ReactiveKeeperTypes.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";
import {
    CuratorScoreRecord,
    EpochScoreRecord,
    EpochState,
    FinalizeReason,
    Forecast,
    Phase,
    PolicyRecord,
    SCORE_SET_DOMAIN,
    WAD
} from "../../src/types/EnsembleTypes.sol";
import {MockCallbackProxy} from "./mocks/MockCallbackProxy.sol";

contract RevertingScoringModule {
    error ScoreReverted();

    function score(uint256[5] memory, uint256[5] memory, bool, bool, uint256[2] memory, uint64[5] memory)
        external
        pure
        returns (uint256[5] memory, int256[2] memory, uint256[2] memory)
    {
        revert ScoreReverted();
    }
}

contract ToggleRevertingScoringModule {
    error ScoreReverted();

    EnsembleScoring internal immutable _canonical;
    bool public revertScore = true;

    constructor(EnsembleScoring canonical) {
        _canonical = canonical;
    }

    function setRevertScore(bool value) external {
        revertScore = value;
    }

    function score(
        uint256[5] memory qA,
        uint256[5] memory qB,
        bool validA,
        bool validB,
        uint256[2] memory priorWeights,
        uint64[5] memory elapsed
    ) external view returns (uint256[5] memory, int256[2] memory, uint256[2] memory) {
        if (revertScore) revert ScoreReverted();
        return _canonical.score(qA, qB, validA, validB, priorWeights, elapsed);
    }
}

contract ReactiveKeeperIntegrationTest is V4HarnessBase {
    /// @dev Ceiling for the local-EVM gas measurements below. It is NOT the callback gas limit: node-side measurements on
    ///      Ethereum Sepolia are about 4x higher for finalization (verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md).
    uint256 internal constant LOCAL_EVM_GAS_CEILING = 600_000;

    event EpochKeepApplied(
        bytes32 indexed requestKey,
        address indexed hook,
        uint64 indexed epoch,
        KeepAction action,
        Phase priorPhase,
        Phase resultingPhase,
        bytes32 expectedConfigHash
    );
    event EpochKeepIgnored(
        bytes32 indexed requestKey, address indexed hook, uint64 indexed epoch, KeepOutcome outcome, Phase observedPhase
    );

    uint256 internal constant DESTINATION = 11155111;
    address internal constant REACTIVE = address(0x5001);
    bytes32 internal constant CLOSE_KEY = bytes32(uint256(0xc105e));
    bytes32 internal constant FINALIZE_KEY = bytes32(uint256(0xf1a11));
    bytes32 internal constant SALT_B = bytes32(uint256(0xbbbb));

    MockCallbackProxy internal proxy;
    EnsembleVault internal vault;
    EnsembleReactiveAdapter internal adapter;
    EnsembleScoring internal canonicalScoring;

    function setUp() public override {
        super.setUp();
        vm.chainId(DESTINATION);
        canonicalScoring = scoring;
        proxy = new MockCallbackProxy();
    }

    function test_realHookOneValidLifecycleExactScoringReplayAndGas() public {
        _openWithModule(address(0));
        _activateSingle();
        bytes32 locked = _lockedSnapshot();
        bytes32 activeState = keccak256(abi.encode(hook.getState()));

        vm.warp(1139);
        _expectIgnored(CLOSE_KEY, KeepOutcome.NOT_DUE, Phase.ACTIVE);
        _keep(CLOSE_KEY);
        assertFalse(adapter.consumed(CLOSE_KEY));
        assertEq(keccak256(abi.encode(hook.getState())), activeState);
        assertEq(_lockedSnapshot(), locked);

        vm.warp(1140);
        vm.expectEmit(true, true, true, true, address(adapter));
        emit EpochKeepApplied(
            CLOSE_KEY, address(hook), 1, KeepAction.REQUEST_CLOSE, Phase.ACTIVE, Phase.CLOSING, hook.getConfigHash(1)
        );
        uint256 closeGas = _keepMeasured(CLOSE_KEY, "REAL_ADAPTER_CLOSE_ONE_VALID_GAS");
        assertLt(closeGas, LOCAL_EVM_GAS_CEILING);
        assertTrue(adapter.consumed(CLOSE_KEY));
        assertEq(uint256(hook.currentPhase()), uint256(Phase.CLOSING));
        assertEq(hook.getState().lastObservedAt, hook.getState().observationEndsAt);
        assertEq(_elapsedSum(), 100);
        assertEq(_lockedSnapshot(), locked);

        vm.warp(1169);
        _expectIgnored(FINALIZE_KEY, KeepOutcome.NOT_DUE, Phase.CLOSING);
        _keep(FINALIZE_KEY);
        assertFalse(adapter.consumed(FINALIZE_KEY));
        assertEq(_lockedSnapshot(), locked);

        EpochState memory closed = hook.getState();
        (, uint256[2] memory priors,) = hook.getRoster();
        ExpectedScores memory expected = _expectedScores(closed, priors);
        vm.warp(1170);
        uint256 finalizeGas = _keepMeasured(FINALIZE_KEY, "REAL_ADAPTER_FINALIZE_ONE_VALID_GAS");
        assertLt(finalizeGas, LOCAL_EVM_GAS_CEILING);
        _assertExpectedScores(closed, priors, expected);
        assertEq(_lockedSnapshot(), locked);

        bytes32 finalizedState = keccak256(abi.encode(hook.getState()));
        _expectIgnored(CLOSE_KEY, KeepOutcome.DUPLICATE, Phase.FINALIZED);
        uint256 duplicateGas = _keepMeasured(CLOSE_KEY, "REAL_ADAPTER_DUPLICATE_GAS");
        assertEq(keccak256(abi.encode(hook.getState())), finalizedState);
        _expectIgnored(FINALIZE_KEY, KeepOutcome.DUPLICATE, Phase.FINALIZED);
        _keep(FINALIZE_KEY);
        bytes32 alreadySatisfiedKey = bytes32(uint256(0x1a7e2));
        assertFalse(adapter.consumed(alreadySatisfiedKey));
        _expectIgnored(alreadySatisfiedKey, KeepOutcome.ALREADY_SATISFIED, Phase.FINALIZED);
        uint256 alreadyFinalizedGas = _keepMeasured(alreadySatisfiedKey, "REAL_ADAPTER_ALREADY_FINALIZED_GAS");
        assertTrue(adapter.consumed(alreadySatisfiedKey));
        assertGt(alreadyFinalizedGas, duplicateGas);
        assertEq(keccak256(abi.encode(hook.getState())), finalizedState);

        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.CLOSING, Phase.FINALIZED)
        );
        hook.finalizeManual();
    }

    function test_realHookTwoValidLifecycleExactScoringAndGas() public {
        _openWithModule(address(0));
        _activateBoth();
        bytes32 locked = _lockedSnapshot();
        vm.warp(1140);
        uint256 closeGas = _keepMeasured(CLOSE_KEY, "REAL_ADAPTER_CLOSE_TWO_VALID_GAS");
        assertLt(closeGas, LOCAL_EVM_GAS_CEILING);
        EpochState memory closed = hook.getState();
        (, uint256[2] memory priors,) = hook.getRoster();
        ExpectedScores memory expected = _expectedScores(closed, priors);
        vm.warp(1170);
        uint256 finalizeGas = _keepMeasured(FINALIZE_KEY, "REAL_ADAPTER_FINALIZE_TWO_VALID_GAS");
        assertLt(finalizeGas, LOCAL_EVM_GAS_CEILING);
        _assertExpectedScores(closed, priors, expected);
        assertEq(_lockedSnapshot(), locked);
        assertGt(expected.newWeights[0], expected.newWeights[1]);
    }

    function test_realHookZeroValidAlreadyFinalizedNoScoresAndGas() public {
        _openWithModule(address(0));
        EpochState memory opened = hook.getState();
        vm.warp(opened.commitDeadline);
        hook.beginReveal();
        vm.warp(opened.revealDeadline);
        hook.lockCohort();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        assertEq(uint256(hook.getState().finalizeReason), uint256(FinalizeReason.NO_APPLIED_FORECAST));
        _assertNoScoresAndPriorRoster();

        bytes32 locked = _lockedSnapshot();
        bytes32 finalizedState = keccak256(abi.encode(hook.getState()));
        _expectIgnored(CLOSE_KEY, KeepOutcome.ALREADY_SATISFIED, Phase.FINALIZED);
        uint256 noOpGas = _keepMeasured(CLOSE_KEY, "REAL_ADAPTER_ZERO_VALID_ALREADY_FINALIZED_GAS");
        assertLt(noOpGas, LOCAL_EVM_GAS_CEILING);
        assertTrue(adapter.consumed(CLOSE_KEY));
        assertEq(keccak256(abi.encode(hook.getState())), finalizedState);
        assertEq(_lockedSnapshot(), locked);
        _assertNoScoresAndPriorRoster();
    }

    function test_realHookFailedAndExpiredAllocationNoAppliedForecastNoScores() public {
        _openWithModule(address(0));
        _lockSingle();
        vm.prank(address(router));
        hook.markAllocationFailed();
        _assertNoScoresAndPriorRoster();
        _keep(CLOSE_KEY);
        assertTrue(adapter.consumed(CLOSE_KEY));
        _assertNoScoresAndPriorRoster();
    }

    function test_realHookExpiredAllocationNoAppliedForecastNoScores() public {
        _openWithModule(address(0));
        _lockSingle();
        vm.warp(1100);
        hook.expireAllocation();
        assertEq(uint256(hook.getState().finalizeReason), uint256(FinalizeReason.NO_APPLIED_FORECAST));
        _assertNoScoresAndPriorRoster();
        _keep(CLOSE_KEY);
        assertTrue(adapter.consumed(CLOSE_KEY));
        _assertNoScoresAndPriorRoster();
    }

    function test_realHookManualCloseAndFinalizeRaces() public {
        _openWithModule(address(0));
        _activateSingle();
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1169);
        _expectIgnored(CLOSE_KEY, KeepOutcome.NOT_DUE, Phase.CLOSING);
        _keep(CLOSE_KEY);
        assertFalse(adapter.consumed(CLOSE_KEY));
        vm.warp(1170);
        hook.finalizeManual();
        bytes32 finalizedState = keccak256(abi.encode(hook.getState()));
        _expectIgnored(FINALIZE_KEY, KeepOutcome.ALREADY_SATISFIED, Phase.FINALIZED);
        _keep(FINALIZE_KEY);
        assertEq(keccak256(abi.encode(hook.getState())), finalizedState);

        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.ACTIVE, Phase.FINALIZED)
        );
        hook.requestClose();
    }

    function test_realHookMalformedOccupancyRollsBackAdapter() public {
        _assertMalformedRollback(MALFORMED_OCCUPANCY, true);
    }

    function test_realHookMalformedZeroWeightRollsBackAdapter() public {
        _assertMalformedRollback(ZERO_WEIGHT, true);
    }

    function test_realHookMalformedMissummedWeightsRollsBackAdapter() public {
        _assertMalformedRollback(MISSUMMED_WEIGHTS, true);
    }

    function test_realHookMalformedOneValidWeightMutationRollsBackAdapter() public {
        _assertMalformedRollback(ONE_VALID_WEIGHT_MUTATION, false);
    }

    function test_realHookMalformedMissingScoreRollsBackAdapter() public {
        _assertMalformedRollback(NONZERO_MISSING_SCORE, false);
    }

    function test_realHookRevertingScoringRollsBackAdapter() public {
        _openWithModule(address(new RevertingScoringModule()));
        _activateBoth();
        vm.warp(1140);
        _keep(CLOSE_KEY);
        bytes32 closingState = keccak256(abi.encode(hook.getState()));
        bytes32 locked = _lockedSnapshot();
        vm.warp(1170);
        vm.recordLogs();
        bytes32 configHash = hook.getConfigHash(1);
        vm.prank(address(proxy));
        vm.expectRevert(RevertingScoringModule.ScoreReverted.selector);
        adapter.keepEpoch(REACTIVE, address(hook), 1, configHash, FINALIZE_KEY);
        assertEq(vm.getRecordedLogs().length, 0);
        _assertFinalizationRollback(closingState, locked);
    }

    function test_realHookScoringRetryAfterOperationalRepair() public {
        ToggleRevertingScoringModule module = new ToggleRevertingScoringModule(canonicalScoring);
        _openWithModule(address(module));
        _activateBoth();
        vm.warp(1140);
        _keep(CLOSE_KEY);
        bytes32 closingState = keccak256(abi.encode(hook.getState()));
        bytes32 locked = _lockedSnapshot();
        vm.warp(1170);
        bytes32 configHash = hook.getConfigHash(1);
        vm.prank(address(proxy));
        vm.expectRevert(ToggleRevertingScoringModule.ScoreReverted.selector);
        adapter.keepEpoch(REACTIVE, address(hook), 1, configHash, FINALIZE_KEY);
        _assertFinalizationRollback(closingState, locked);

        module.setRevertScore(false);
        _keep(FINALIZE_KEY);
        assertTrue(adapter.consumed(FINALIZE_KEY));
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        assertEq(_lockedSnapshot(), locked);
    }

    struct ExpectedScores {
        uint256[5] yWad;
        int256[2] scores;
        uint256[2] newWeights;
        bytes32 scoreSetHash;
        bytes32 newRosterHash;
    }

    function _openWithModule(address module) internal {
        scoring = module == address(0) ? canonicalScoring : EnsembleScoring(module);
        _deployHook();
        scoring = canonicalScoring;
        vault = new EnsembleVault(router, hook, 6);
        _initializeAndOpen();
        adapter = new EnsembleReactiveAdapter(
            AdapterLaneConfig({
                destinationChainId: DESTINATION,
                callbackProxy: address(proxy),
                reactive: REACTIVE,
                hook: address(hook),
                poolId: hook.poolId(),
                epoch: 1,
                expectedConfigHash: hook.getConfigHash(1)
            })
        );
    }

    function _activateSingle() internal {
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
    }

    function _activateBoth() internal {
        _lockBoth();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
    }

    function _lockBoth() internal {
        uint256[5] memory qA = _q();
        uint256[5] memory qB = _qB();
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

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _keep(bytes32 key) internal {
        bytes32 configHash = hook.getConfigHash(1);
        vm.prank(address(proxy));
        adapter.keepEpoch(REACTIVE, address(hook), 1, configHash, key);
    }

    function _keepMeasured(bytes32 key, string memory label) internal returns (uint256 used) {
        bytes32 configHash = hook.getConfigHash(1);
        vm.prank(address(proxy));
        uint256 gasBefore = gasleft();
        adapter.keepEpoch(REACTIVE, address(hook), 1, configHash, key);
        used = gasBefore - gasleft();
        emit log_named_uint(label, used);
    }

    function _expectIgnored(bytes32 key, KeepOutcome outcome, Phase phase) internal {
        vm.expectEmit(true, true, true, true, address(adapter));
        emit EpochKeepIgnored(key, address(hook), 1, outcome, phase);
    }

    function _lockedSnapshot() internal view returns (bytes32) {
        EpochState memory state = hook.getState();
        PolicyRecord memory policy = hook.getPolicy(1);
        return keccak256(
            abi.encode(
                state.policyDigest,
                hook.getPolicyDigest(1),
                policy.aggregateQWad,
                policy.gridHash,
                policy.rosterHash,
                policy.allocationHash,
                policy.reason,
                state.rosterHash,
                state.gridHash,
                state.configHash,
                state.activePositionSetHash,
                state.allocationHash,
                hook.centerPosition(1).liquidity,
                token0.balanceOf(address(router)),
                token1.balanceOf(address(router)),
                token0.balanceOf(address(vault)),
                token1.balanceOf(address(vault)),
                token0.balanceOf(address(hook)),
                token1.balanceOf(address(hook)),
                vault.totalSupply()
            )
        );
    }

    function _elapsedSum() internal view returns (uint256 sum) {
        uint64[5] memory elapsed = hook.getState().elapsedSeconds;
        for (uint256 i; i < 5; ++i) {
            sum += elapsed[i];
        }
    }

    function _expectedScores(EpochState memory closed, uint256[2] memory priors)
        internal
        view
        returns (ExpectedScores memory expected)
    {
        Forecast memory forecastA = hook.getForecast(1, ALICE);
        Forecast memory forecastB = hook.getForecast(1, BOB);
        (expected.yWad, expected.scores, expected.newWeights) = canonicalScoring.score(
            forecastA.qWad, forecastB.qWad, forecastA.valid, forecastB.valid, priors, closed.elapsedSeconds
        );
        bool[2] memory availability = [forecastA.valid, forecastB.valid];
        expected.scoreSetHash = keccak256(
            abi.encode(
                SCORE_SET_DOMAIN,
                block.chainid,
                address(hook),
                hook.poolId(),
                closed.epoch,
                closed.gridHash,
                closed.rosterHash,
                expected.yWad,
                availability,
                expected.scores,
                priors,
                expected.newWeights
            )
        );
        address[2] memory curators = [ALICE, BOB];
        expected.newRosterHash = keccak256(abi.encode(curators, expected.newWeights));
    }

    function _assertExpectedScores(EpochState memory closed, uint256[2] memory priors, ExpectedScores memory expected)
        internal
    {
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        assertEq(hook.getPolicy(1).predictorScoreSetHash, expected.scoreSetHash);
        assertEq(hook.getPolicyDigest(1), closed.policyDigest);
        assertEq(hook.getState().policyDigest, closed.policyDigest);
        assertEq(hook.getState().rosterHash, closed.rosterHash);
        Forecast memory forecastA = hook.getForecast(1, ALICE);
        Forecast memory forecastB = hook.getForecast(1, BOB);
        assertTrue(forecastA.scored);
        assertEq(forecastB.scored, forecastB.valid);
        _assertCuratorScore(ALICE, expected.scores[0], priors[0], expected.newWeights[0]);
        if (forecastB.valid) {
            _assertCuratorScore(BOB, expected.scores[1], priors[1], expected.newWeights[1]);
        } else {
            vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
            hook.getCuratorScore(1, BOB);
        }
        EpochScoreRecord memory epochScore = hook.getEpochScore(1);
        assertTrue(epochScore.available);
        assertEq(epochScore.priorRosterHash, closed.rosterHash);
        assertEq(epochScore.scoreSetHash, expected.scoreSetHash);
        for (uint256 i; i < 5; ++i) {
            assertEq(epochScore.yWad[i], expected.yWad[i]);
        }
        (, uint256[2] memory weights, bytes32 rosterHash) = hook.getRoster();
        assertEq(weights[0], expected.newWeights[0]);
        assertEq(weights[1], expected.newWeights[1]);
        assertEq(rosterHash, expected.newRosterHash);
    }

    function _assertCuratorScore(address curator, int256 score, uint256 oldWeight, uint256 newWeight) internal view {
        CuratorScoreRecord memory record = hook.getCuratorScore(1, curator);
        assertTrue(record.available);
        assertEq(record.score, score);
        assertEq(record.oldWeight, oldWeight);
        assertEq(record.newWeight, newWeight);
    }

    function _assertNoScoresAndPriorRoster() internal {
        assertEq(hook.getPolicy(1).predictorScoreSetHash, bytes32(0));
        assertFalse(hook.getForecast(1, ALICE).scored);
        assertFalse(hook.getForecast(1, BOB).scored);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getEpochScore(1);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, ALICE);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, BOB);
        (, uint256[2] memory weights, bytes32 rosterHash) = hook.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
        address[2] memory curators = [ALICE, BOB];
        assertEq(rosterHash, keccak256(abi.encode(curators, weights)));
    }

    function _assertMalformedRollback(uint256 mode, bool both) internal {
        _openWithModule(address(new MalformedScoringModule(mode)));
        if (both) _activateBoth();
        else _activateSingle();
        vm.warp(1140);
        _keep(CLOSE_KEY);
        bytes32 closingState = keccak256(abi.encode(hook.getState()));
        bytes32 locked = _lockedSnapshot();
        vm.warp(1170);
        vm.recordLogs();
        bytes32 configHash = hook.getConfigHash(1);
        vm.prank(address(proxy));
        vm.expectRevert(EnsembleHook.InvalidScoreResult.selector);
        adapter.keepEpoch(REACTIVE, address(hook), 1, configHash, FINALIZE_KEY);
        assertEq(vm.getRecordedLogs().length, 0);
        _assertFinalizationRollback(closingState, locked);
    }

    function _assertFinalizationRollback(bytes32 closingState, bytes32 locked) internal {
        assertEq(keccak256(abi.encode(hook.getState())), closingState);
        assertEq(_lockedSnapshot(), locked);
        assertFalse(adapter.consumed(FINALIZE_KEY));
        assertEq(hook.getPolicy(1).predictorScoreSetHash, bytes32(0));
        assertFalse(hook.getForecast(1, ALICE).scored);
        assertFalse(hook.getForecast(1, BOB).scored);
        (, uint256[2] memory weights, bytes32 currentRosterHash) = hook.getRoster();
        assertEq(weights[0], WAD / 2);
        assertEq(weights[1], WAD / 2);
        address[2] memory curators = [ALICE, BOB];
        assertEq(currentRosterHash, keccak256(abi.encode(curators, weights)));
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getEpochScore(1);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, ALICE);
        vm.expectRevert(EnsembleHook.ScoreUnavailable.selector);
        hook.getCuratorScore(1, BOB);
    }
}
