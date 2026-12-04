// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {CommitReveal} from "../libraries/CommitReveal.sol";
import {ForecastValidation} from "../libraries/ForecastValidation.sol";
import {EnsembleOpenScoring} from "./EnsembleOpenScoring.sol";
import {
    MAX_CALLBACK_GRACE,
    MAX_COHORT,
    MAX_COMMIT_DURATION,
    MAX_OBSERVATION_DURATION,
    MAX_REVEAL_DURATION,
    OPEN_ROSTER_DOMAIN,
    OpenAggregateReason,
    OpenPolicy
} from "./OpenRosterTypes.sol";
import {EpochConfig, EpochState, FinalizeReason, Forecast, Phase, WAD} from "../types/EnsembleTypes.sol";

/// @notice v1 epoch machine with one product change: any wallet may commit and reveal, up to 32, with no bond.
contract EnsembleOpenEpoch {
    error ZeroOwner();
    error ZeroRouter();
    error ZeroPoolId();
    error ZeroScoring();
    error ZeroGrid();
    error UnauthorizedOwner();
    error UnauthorizedRouter();
    error WrongPhase(Phase expected, Phase actual);
    error InvalidTimeConfig();
    error InvalidCommitment();
    error CommitmentExists();
    error CommitWindowClosed();
    error CommitWindowOpen();
    error RevealWindowClosed();
    error RevealWindowOpen();
    error MissingCommitment();
    error RevealExists();
    error ForecastDomainMismatch();
    error CohortFull();
    error CohortAlreadyLocked();
    error CohortNotLocked();
    error ObservationUnavailable();
    error ApplicationWindowClosed();
    error ApplicationWindowOpen();
    error InvalidObservationWindow();
    error CloseWindowOpen();
    error GracePeriodActive();
    error NoValidForecast();
    error PoolMismatch();
    error EpochMismatch();
    error GridMismatch();
    error PolicyMismatch();
    error RosterMismatch();
    error EmptyPositionSet();
    error EmptyAllocationHash();
    error AbortNotAllowed(Phase actual);

    event EpochOpened(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        bytes32 gridHash,
        bytes32 rosterHash,
        uint64 commitDeadline,
        uint64 revealDeadline,
        uint64 activationDeadline,
        uint64 fixedCloseCap
    );
    event ForecastCommitted(
        bytes32 indexed poolId, uint64 indexed epoch, address indexed forecaster, bytes32 commitment, uint256 index
    );
    event ForecastRevealed(bytes32 indexed poolId, uint64 indexed epoch, address indexed forecaster);
    event CohortLocked(bytes32 indexed poolId, uint64 indexed epoch, uint256 validCount, OpenAggregateReason reason);
    event ALLOCATION_APPLIED(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        bytes32 gridHash,
        bytes32 policyDigest,
        bytes32 activePositionSetHash,
        int24 startingTick,
        uint64 observationStartedAt,
        uint64 observationEndsAt
    );
    event EpochAborted(bytes32 indexed poolId, uint64 indexed epoch, Phase fromPhase);

    uint64 public constant MAX_COMMIT_DURATION_SECONDS = MAX_COMMIT_DURATION;
    uint64 public constant MAX_REVEAL_DURATION_SECONDS = MAX_REVEAL_DURATION;
    uint64 public constant MAX_OBSERVATION_DURATION_SECONDS = MAX_OBSERVATION_DURATION;
    uint64 public constant MAX_CALLBACK_GRACE_SECONDS = MAX_CALLBACK_GRACE;

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    address public immutable owner;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    bytes32 public immutable poolId;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    address public immutable router;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    EnsembleOpenScoring public immutable scoring;

    EpochConfig internal _config;
    EpochState internal _state;
    mapping(uint64 epoch => bytes32 configHash) internal _configHashes;
    mapping(uint64 epoch => mapping(address forecaster => Forecast forecast)) internal _forecasts;
    mapping(uint64 epoch => OpenPolicy policy) internal _policies;
    mapping(uint64 epoch => bytes32 policyDigest) internal _policyDigests;
    mapping(uint64 epoch => EpochState state) internal _historicalStates;
    mapping(uint64 epoch => address[] participants) internal _participants;
    mapping(uint64 epoch => address[] forecasters) internal _validForecasters;
    mapping(uint64 epoch => uint256[] priors) internal _epochPriors;
    mapping(address forecaster => uint256 weight) internal _influence;

    constructor(address owner_, bytes32 poolId_, address router_, EnsembleOpenScoring scoring_) {
        if (owner_ == address(0)) revert ZeroOwner();
        if (router_ == address(0)) revert ZeroRouter();
        if (poolId_ == bytes32(0)) revert ZeroPoolId();
        if (address(scoring_) == address(0)) revert ZeroScoring();
        owner = owner_;
        poolId = poolId_;
        router = router_;
        scoring = scoring_;
    }

    function cohortCap() external pure returns (uint256) {
        return MAX_COHORT;
    }

    // forge-lint: disable-next-line(asm-keccak256)
    function rosterHashFor(uint64 epoch) public view returns (bytes32) {
        return keccak256(abi.encode(OPEN_ROSTER_DOMAIN, block.chainid, address(this), poolId, epoch, MAX_COHORT));
    }

    function forecastCommitment(
        uint64 epoch,
        int24 openingReferenceTick,
        bytes32 gridHash,
        bytes32 rosterHash_,
        address forecaster,
        uint256[5] calldata qWad,
        bytes32 salt
    ) external view returns (bytes32) {
        return ForecastValidation.commitment(
            block.chainid,
            address(this),
            poolId,
            epoch,
            openingReferenceTick,
            gridHash,
            rosterHash_,
            forecaster,
            qWad,
            salt
        );
    }

    function openEpoch(EpochConfig memory config, int24 openingReferenceTick, bytes32 gridHash) external virtual {
        _openEpoch(config, openingReferenceTick, gridHash);
    }

    function abortEpoch() external {
        if (msg.sender != owner) revert UnauthorizedOwner();
        Phase phase = _state.phase;
        if (phase != Phase.COMMIT && phase != Phase.REVEAL) revert AbortNotAllowed(phase);
        if (_state.observationInitialized) revert ObservationUnavailable();
        emit EpochAborted(poolId, _state.epoch, phase);
        _finalizeNoAppliedForecast();
    }

    function resetEpoch() external virtual {
        _resetEpoch();
    }

    function finalizeManual() external virtual {
        _finalizeManual();
    }

    function requestClose() external virtual {
        _requestClose();
    }

    function expireAllocation() external {
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (!_state.validCohortLocked) revert CohortNotLocked();
        uint64 now_ = CommitReveal.checkedTimestamp(block.timestamp);
        if (now_ < _state.activationDeadline && now_ < _state.fixedCloseCap) revert ApplicationWindowOpen();
        _finalizeNoAppliedForecast();
    }

    function markAllocationFailed() external {
        if (msg.sender != router) revert UnauthorizedRouter();
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (!_state.validCohortLocked) revert CohortNotLocked();
        _finalizeNoAppliedForecast();
    }

    function markAllocationApplied(
        bytes32 poolId_,
        uint64 epoch,
        bytes32 gridHash,
        bytes32 rosterHash_,
        bytes32 policyDigest_,
        bytes32 activePositionSetHash_,
        bytes32 allocationHash_,
        int24 startingTick_
    ) external virtual {
        _markAllocationApplied(
            poolId_, epoch, gridHash, rosterHash_, policyDigest_, activePositionSetHash_, allocationHash_, startingTick_
        );
    }

    function commit(bytes32 commitment) external {
        if (_state.phase != Phase.COMMIT) revert WrongPhase(Phase.COMMIT, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) >= _state.commitDeadline) revert CommitWindowClosed();
        if (commitment == bytes32(0)) revert InvalidCommitment();
        if (_forecasts[_state.epoch][msg.sender].commitment != bytes32(0)) revert CommitmentExists();
        if (_participants[_state.epoch].length == MAX_COHORT) revert CohortFull();
        _forecasts[_state.epoch][msg.sender].commitment = commitment;
        _participants[_state.epoch].push(msg.sender);
        emit ForecastCommitted(poolId, _state.epoch, msg.sender, commitment, _participants[_state.epoch].length - 1);
    }

    function beginReveal() external {
        if (_state.phase != Phase.COMMIT) revert WrongPhase(Phase.COMMIT, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) < _state.commitDeadline) revert CommitWindowOpen();
        _state.phase = Phase.REVEAL;
    }

    function reveal(uint256[5] memory qWad, bytes32 salt) external {
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) >= _state.revealDeadline) revert RevealWindowClosed();
        Forecast storage forecast = _forecasts[_state.epoch][msg.sender];
        if (forecast.commitment == bytes32(0)) revert MissingCommitment();
        if (forecast.revealed) revert RevealExists();
        bytes32 expected = ForecastValidation.commitment(
            block.chainid,
            address(this),
            poolId,
            _state.epoch,
            _state.openingReferenceTick,
            _state.gridHash,
            _state.rosterHash,
            msg.sender,
            qWad,
            salt
        );
        if (forecast.commitment != expected) revert ForecastDomainMismatch();
        ForecastValidation.validate(qWad);
        forecast.qWad = qWad;
        forecast.revealed = true;
        forecast.valid = true;
        emit ForecastRevealed(poolId, _state.epoch, msg.sender);
    }

    function lockCohort() external {
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) < _state.revealDeadline) revert RevealWindowOpen();
        if (_state.validCohortLocked) revert CohortAlreadyLocked();
        _state.validCohortLocked = true;

        uint64 epoch = _state.epoch;
        address[] storage people = _participants[epoch];
        uint256 count;
        for (uint256 i; i < people.length; ++i) {
            if (_forecasts[epoch][people[i]].valid) ++count;
        }
        if (count == 0) {
            _finalizeNoAppliedForecast();
            emit CohortLocked(poolId, epoch, 0, OpenAggregateReason.NO_APPLIED_FORECAST);
            return;
        }

        address[] memory cohort = new address[](count);
        uint256[5][] memory qs = new uint256[5][](count);
        uint256[] memory stored = new uint256[](count);
        uint256 cursor;
        for (uint256 i; i < people.length; ++i) {
            Forecast storage forecast = _forecasts[epoch][people[i]];
            if (!forecast.valid) continue;
            cohort[cursor] = people[i];
            qs[cursor] = forecast.qWad;
            stored[cursor] = _influence[people[i]];
            ++cursor;
        }

        uint256[5] memory aggregate;
        uint256[] memory priors;
        OpenAggregateReason reason;
        if (count == 1) {
            aggregate = qs[0];
            priors = new uint256[](1);
            priors[0] = stored[0] == 0 ? WAD : stored[0];
            reason = OpenAggregateReason.SINGLE_VALID;
        } else {
            (aggregate, priors) = scoring.pool(qs, stored);
            reason = OpenAggregateReason.COHORT_VALID;
        }
        for (uint256 i; i < count; ++i) {
            _validForecasters[epoch].push(cohort[i]);
            _epochPriors[epoch].push(priors[i]);
        }
        _storePolicy(aggregate, reason, count);
        emit CohortLocked(poolId, epoch, count, reason);
    }

    function observationInitialized() external view returns (bool) {
        return _state.observationInitialized;
    }

    function getPolicy(uint64 epoch) external view returns (OpenPolicy memory) {
        return _policies[epoch];
    }

    function getPolicyDigest(uint64 epoch) external view returns (bytes32) {
        return _policyDigests[epoch];
    }

    function getForecast(uint64 epoch, address forecaster) external view returns (Forecast memory) {
        return _forecasts[epoch][forecaster];
    }

    function getParticipants(uint64 epoch) external view returns (address[] memory) {
        return _participants[epoch];
    }

    function getValidForecasters(uint64 epoch) external view returns (address[] memory) {
        return _validForecasters[epoch];
    }

    function getEpochPriors(uint64 epoch) external view returns (uint256[] memory) {
        return _epochPriors[epoch];
    }

    function influenceOf(address forecaster) external view returns (uint256) {
        return _influence[forecaster];
    }

    function getConfig() external view returns (EpochConfig memory) {
        return _config;
    }

    function getState() external view returns (EpochState memory) {
        return _state;
    }

    function getHistoricalState(uint64 epoch) external view returns (EpochState memory) {
        return _historicalStates[epoch];
    }

    function getConfigHash(uint64 epoch) external view returns (bytes32) {
        return _configHashes[epoch];
    }

    function currentPhase() external view returns (Phase) {
        return _state.phase;
    }

    function getObservation()
        external
        view
        returns (
            uint64 startedAt,
            uint64 endsAt,
            int24 startingTick,
            uint64 lastObservedAt,
            int24 lastTick,
            bytes32 activePositionSetHash
        )
    {
        if (!_state.observationInitialized) revert ObservationUnavailable();
        return (
            _state.observationStartedAt,
            _state.observationEndsAt,
            _state.startingTick,
            _state.lastObservedAt,
            _state.lastTick,
            _state.activePositionSetHash
        );
    }

    function _openEpoch(EpochConfig memory config, int24 openingReferenceTick, bytes32 gridHash) internal {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.IDLE) revert WrongPhase(Phase.IDLE, _state.phase);
        if (gridHash == bytes32(0)) revert ZeroGrid();
        if (config.commitDuration == 0 || config.revealDuration == 0 || config.observationDuration == 0) {
            revert InvalidTimeConfig();
        }
        if (
            config.commitDuration > MAX_COMMIT_DURATION || config.revealDuration > MAX_REVEAL_DURATION
                || config.observationDuration > MAX_OBSERVATION_DURATION
                || config.callbackGracePeriod > MAX_CALLBACK_GRACE
        ) revert InvalidTimeConfig();
        if (config.fixedCloseCap == 0) revert InvalidTimeConfig();
        uint64 openedAt = CommitReveal.checkedTimestamp(block.timestamp);
        uint64 commitDeadline = CommitReveal.checkedAdd(openedAt, config.commitDuration);
        uint64 revealDeadline = CommitReveal.checkedAdd(commitDeadline, config.revealDuration);
        if (
            commitDeadline >= revealDeadline || revealDeadline >= config.fixedCloseCap
                || revealDeadline >= config.activationDeadline || config.activationDeadline > config.fixedCloseCap
        ) revert InvalidTimeConfig();

        uint64 epoch = _state.epoch + 1;
        uint64 generation = _state.generation + 1;
        bytes32 rosterHash_ = rosterHashFor(epoch);
        // forge-lint: disable-next-line(asm-keccak256)
        bytes32 configHash = keccak256(
            abi.encode(
                block.chainid,
                address(this),
                poolId,
                epoch,
                generation,
                openingReferenceTick,
                gridHash,
                rosterHash_,
                config
            )
        );
        _config = config;
        _configHashes[epoch] = configHash;
        _state = EpochState({
            phase: Phase.COMMIT,
            epoch: epoch,
            generation: generation,
            openingReferenceTick: openingReferenceTick,
            openedAt: openedAt,
            commitDeadline: commitDeadline,
            revealDeadline: revealDeadline,
            activationDeadline: config.activationDeadline,
            fixedCloseCap: config.fixedCloseCap,
            observationInitialized: false,
            observationStartedAt: 0,
            startingTick: 0,
            activePositionSetHash: bytes32(0),
            observationEndsAt: 0,
            gridHash: gridHash,
            rosterHash: rosterHash_,
            allocationHash: bytes32(0),
            configHash: configHash,
            policyDigest: bytes32(0),
            lastObservedAt: 0,
            lastTick: 0,
            observationSwapCount: 0,
            elapsedSeconds: [uint64(0), 0, 0, 0, 0],
            validCohortLocked: false,
            finalizeReason: FinalizeReason.NONE
        });
        emit EpochOpened(
            poolId,
            epoch,
            gridHash,
            rosterHash_,
            commitDeadline,
            revealDeadline,
            config.activationDeadline,
            config.fixedCloseCap
        );
    }

    function _resetEpoch() internal {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.FINALIZED) revert WrongPhase(Phase.FINALIZED, _state.phase);
        _historicalStates[_state.epoch] = _state;
        _state.phase = Phase.IDLE;
        _state.observationInitialized = false;
        _state.observationStartedAt = 0;
        _state.observationEndsAt = 0;
        _state.startingTick = 0;
        _state.lastObservedAt = 0;
        _state.lastTick = 0;
        _state.activePositionSetHash = bytes32(0);
        _state.observationSwapCount = 0;
        _state.elapsedSeconds = [uint64(0), 0, 0, 0, 0];
        _state.validCohortLocked = false;
    }

    function _finalizeManual() internal {
        if (_state.phase != Phase.CLOSING) revert WrongPhase(Phase.CLOSING, _state.phase);
        if (!_state.observationInitialized) revert ObservationUnavailable();
        uint64 finalizeAt = CommitReveal.checkedAdd(_state.observationEndsAt, _config.callbackGracePeriod);
        if (CommitReveal.checkedTimestamp(block.timestamp) < finalizeAt) revert GracePeriodActive();
        _state.finalizeReason = FinalizeReason.OBSERVATION_COMPLETE;
        _state.phase = Phase.FINALIZED;
    }

    function _requestClose() internal {
        if (_state.phase != Phase.ACTIVE) revert WrongPhase(Phase.ACTIVE, _state.phase);
        if (!_state.observationInitialized) revert ObservationUnavailable();
        if (CommitReveal.checkedTimestamp(block.timestamp) < _state.observationEndsAt) revert CloseWindowOpen();
        _state.phase = Phase.CLOSING;
    }

    function _markAllocationApplied(
        bytes32 poolId_,
        uint64 epoch,
        bytes32 gridHash,
        bytes32 rosterHash_,
        bytes32 policyDigest_,
        bytes32 activePositionSetHash_,
        bytes32 allocationHash_,
        int24 startingTick_
    ) internal {
        if (msg.sender != router) revert UnauthorizedRouter();
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (!_state.validCohortLocked) revert CohortNotLocked();
        OpenAggregateReason reason = _policies[_state.epoch].reason;
        if (reason != OpenAggregateReason.SINGLE_VALID && reason != OpenAggregateReason.COHORT_VALID) {
            revert NoValidForecast();
        }
        if (poolId_ != poolId) revert PoolMismatch();
        if (epoch != _state.epoch) revert EpochMismatch();
        if (gridHash != _state.gridHash) revert GridMismatch();
        if (rosterHash_ != _state.rosterHash) revert RosterMismatch();
        if (policyDigest_ != _state.policyDigest) revert PolicyMismatch();
        if (activePositionSetHash_ == bytes32(0)) revert EmptyPositionSet();
        if (allocationHash_ == bytes32(0)) revert EmptyAllocationHash();
        uint64 now_ = CommitReveal.checkedTimestamp(block.timestamp);
        if (now_ >= _state.activationDeadline || now_ >= _state.fixedCloseCap) revert ApplicationWindowClosed();
        uint64 endCandidate = CommitReveal.checkedAdd(now_, _config.observationDuration);
        uint64 endsAt = endCandidate < _state.fixedCloseCap ? endCandidate : _state.fixedCloseCap;
        if (endsAt <= now_) revert InvalidObservationWindow();
        _state.phase = Phase.ACTIVE;
        _state.observationInitialized = true;
        _state.observationStartedAt = now_;
        _state.observationEndsAt = endsAt;
        _state.startingTick = startingTick_;
        _state.lastObservedAt = now_;
        _state.lastTick = startingTick_;
        _state.activePositionSetHash = activePositionSetHash_;
        _state.allocationHash = allocationHash_;
        _policies[_state.epoch].allocationHash = allocationHash_;
        _state.observationSwapCount = 0;
        emit ALLOCATION_APPLIED(
            poolId_, epoch, gridHash, policyDigest_, activePositionSetHash_, startingTick_, now_, endsAt
        );
    }

    function _storePolicy(uint256[5] memory aggregate, OpenAggregateReason reason, uint256 count) internal {
        if (count > MAX_COHORT) revert CohortFull();
        OpenPolicy storage policy = _policies[_state.epoch];
        policy.aggregateQWad = aggregate;
        policy.gridHash = _state.gridHash;
        policy.rosterHash = _state.rosterHash;
        policy.reason = reason;
        // forge-lint: disable-next-line(unsafe-typecast)
        policy.validCount = uint8(count);
        bytes32 digest = CommitReveal.policyDigest(
            poolId, _state.epoch, _state.gridHash, _state.rosterHash, aggregate, _state.configHash
        );
        _policyDigests[_state.epoch] = digest;
        _state.policyDigest = digest;
    }

    function _finalizeNoAppliedForecast() internal {
        _policies[_state.epoch].reason = OpenAggregateReason.NO_APPLIED_FORECAST;
        _state.finalizeReason = FinalizeReason.NO_APPLIED_FORECAST;
        _state.phase = Phase.FINALIZED;
    }
}
