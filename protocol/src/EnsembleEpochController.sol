// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {
    AggregateReason,
    EpochConfig,
    EpochState,
    FinalizeReason,
    Forecast,
    Phase,
    PolicyRecord,
    WAD
} from "./types/EnsembleTypes.sol";
import {CommitReveal} from "./libraries/CommitReveal.sol";
import {ForecastValidation} from "./libraries/ForecastValidation.sol";

contract EnsembleEpochController {
    // This slice intentionally supports only the fixed two-curator demo roster.
    // The hook orchestrates scoring; these stored weights bind every later opening and aggregation.
    error RosterMismatch();
    error InvalidRosterWeights();
    error ZeroOwner();
    error ZeroRouter();
    error ZeroPoolId();
    error UnauthorizedOwner();
    error WrongPhase(Phase expected, Phase actual);
    error InvalidTimeConfig();
    error WrongCurator();
    error CommitmentExists();
    error InvalidCommitment();
    error CommitWindowClosed();
    error CommitWindowOpen();
    error RevealWindowClosed();
    error RevealWindowOpen();
    error MissingCommitment();
    error RevealExists();
    error ForecastDomainMismatch();
    error ObservationUnavailable();
    error CohortAlreadyLocked();
    error CohortNotLocked();
    error UnauthorizedRouter();
    error PoolMismatch();
    error EpochMismatch();
    error GridMismatch();
    error PolicyMismatch();
    error EmptyPositionSet();
    error EmptyAllocationHash();
    error NoValidForecast();
    error ApplicationWindowClosed();
    error ApplicationWindowOpen();
    error InvalidObservationWindow();
    error CloseWindowOpen();
    error GracePeriodActive();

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

    // Lowercase immutable getters are the stable external API used by the tests and later router.
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    address public immutable owner;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    bytes32 public immutable poolId;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    address public immutable router;

    address[2] internal _curators;
    uint256[2] internal _weights;
    bytes32 internal _rosterHash;
    EpochConfig internal _config;
    EpochState internal _state;
    mapping(uint64 epoch => bytes32 configHash) internal _configHashes;
    mapping(uint64 epoch => mapping(address curator => Forecast forecast)) internal _forecasts;
    mapping(uint64 epoch => PolicyRecord policy) internal _policies;
    mapping(uint64 epoch => bytes32 policyDigest) internal _policyDigests;
    mapping(uint64 epoch => EpochState state) internal _historicalStates;

    constructor(address owner_, bytes32 poolId_, address router_, address[] memory curators, uint256[] memory weights) {
        if (owner_ == address(0)) revert ZeroOwner();
        if (router_ == address(0)) revert ZeroRouter();
        if (poolId_ == bytes32(0)) revert ZeroPoolId();
        if (curators.length != 2 || weights.length != 2) revert RosterMismatch();
        if (curators[0] == address(0) || curators[1] == address(0) || curators[0] == curators[1]) {
            revert RosterMismatch();
        }
        if (weights[0] == 0 || weights[1] == 0 || weights[0] > WAD || weights[1] != WAD - weights[0]) {
            revert InvalidRosterWeights();
        }
        owner = owner_;
        poolId = poolId_;
        router = router_;
        _curators = [curators[0], curators[1]];
        _weights = [weights[0], weights[1]];
        _rosterHash = CommitReveal.rosterHash(_curators, _weights);
    }

    // Canonical ABI encoding binds every opening identity and immutable config field.
    // forge-lint: disable-next-item(asm-keccak256)
    function openEpoch(EpochConfig memory config, int24 openingReferenceTick, bytes32 gridHash) external virtual {
        _openEpoch(config, openingReferenceTick, gridHash);
    }

    function _openEpoch(EpochConfig memory config, int24 openingReferenceTick, bytes32 gridHash) internal {
        // Fail closed: revealDeadline < activationDeadline <= fixedCloseCap leaves a bounded application window.
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.IDLE) revert WrongPhase(Phase.IDLE, _state.phase);
        if (config.commitDuration == 0 || config.revealDuration == 0 || config.observationDuration == 0) {
            revert InvalidTimeConfig();
        }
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
        bytes32 configHash = keccak256(
            abi.encode(
                block.chainid,
                address(this),
                poolId,
                epoch,
                generation,
                openingReferenceTick,
                gridHash,
                _rosterHash,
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
            rosterHash: _rosterHash,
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
    }

    function resetEpoch() external virtual {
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

    function finalizeManual() external virtual {
        _finalizeManual();
    }

    function _finalizeManual() internal {
        if (_state.phase != Phase.CLOSING) revert WrongPhase(Phase.CLOSING, _state.phase);
        if (!_state.observationInitialized) revert ObservationUnavailable();
        uint64 finalizeAt = CommitReveal.checkedAdd(_state.observationEndsAt, _config.callbackGracePeriod);
        if (CommitReveal.checkedTimestamp(block.timestamp) < finalizeAt) revert GracePeriodActive();
        _state.finalizeReason = FinalizeReason.OBSERVATION_COMPLETE;
        _state.phase = Phase.FINALIZED;
    }

    function requestClose() external virtual {
        _requestClose();
    }

    function _requestClose() internal {
        if (_state.phase != Phase.ACTIVE) revert WrongPhase(Phase.ACTIVE, _state.phase);
        if (!_state.observationInitialized) revert ObservationUnavailable();
        if (CommitReveal.checkedTimestamp(block.timestamp) < _state.observationEndsAt) revert CloseWindowOpen();
        _state.phase = Phase.CLOSING;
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

    // Post-success router callback only. Transaction hash and log index are offchain receipt data:
    // the EVM cannot read them here, so they are deliberately not trusted inputs or stored fields.
    function markAllocationApplied(
        bytes32 poolId_,
        uint64 epoch,
        bytes32 gridHash,
        bytes32 rosterHash_,
        bytes32 policyDigest_,
        bytes32 activePositionSetHash_,
        bytes32 allocationHash_,
        int24 startingTick_
    ) external {
        if (msg.sender != router) revert UnauthorizedRouter();
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (!_state.validCohortLocked) revert CohortNotLocked();
        AggregateReason reason = _policies[_state.epoch].reason;
        if (reason != AggregateReason.SINGLE_VALID && reason != AggregateReason.TWO_VALID) revert NoValidForecast();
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

    function observationInitialized() external view returns (bool) {
        return _state.observationInitialized;
    }

    function lockCohort() external {
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) < _state.revealDeadline) revert RevealWindowOpen();
        if (_state.validCohortLocked) revert CohortAlreadyLocked();

        Forecast storage forecastA = _forecasts[_state.epoch][_curators[0]];
        Forecast storage forecastB = _forecasts[_state.epoch][_curators[1]];
        uint256 validCount = (forecastA.valid ? 1 : 0) + (forecastB.valid ? 1 : 0);
        _state.validCohortLocked = true;
        if (validCount == 0) {
            _finalizeNoAppliedForecast();
            return;
        }

        uint256[5] memory aggregate;
        AggregateReason reason;
        if (validCount == 1) {
            aggregate = forecastA.valid ? forecastA.qWad : forecastB.qWad;
            reason = AggregateReason.SINGLE_VALID;
        } else {
            aggregate = ForecastValidation.aggregate(forecastA.qWad, forecastB.qWad, _weights[0], _weights[1]);
            reason = AggregateReason.TWO_VALID;
        }
        _storePolicy(aggregate, reason);
    }

    function reveal(uint256[5] memory qWad, bytes32 salt) external {
        // Reveal calldata is public; this mechanism provides commit/reveal ordering, not permanent privacy.
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) >= _state.revealDeadline) revert RevealWindowClosed();
        if (msg.sender != _curators[0] && msg.sender != _curators[1]) revert WrongCurator();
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
    }

    function beginReveal() external {
        if (_state.phase != Phase.COMMIT) revert WrongPhase(Phase.COMMIT, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) < _state.commitDeadline) revert CommitWindowOpen();
        _state.phase = Phase.REVEAL;
    }

    function commit(bytes32 commitment) external {
        if (_state.phase != Phase.COMMIT) revert WrongPhase(Phase.COMMIT, _state.phase);
        if (CommitReveal.checkedTimestamp(block.timestamp) >= _state.commitDeadline) revert CommitWindowClosed();
        if (msg.sender != _curators[0] && msg.sender != _curators[1]) revert WrongCurator();
        if (commitment == bytes32(0)) revert InvalidCommitment();
        if (_forecasts[_state.epoch][msg.sender].commitment != bytes32(0)) revert CommitmentExists();
        _forecasts[_state.epoch][msg.sender].commitment = commitment;
    }

    function _storePolicy(uint256[5] memory aggregate, AggregateReason reason) internal {
        PolicyRecord storage policy = _policies[_state.epoch];
        policy.aggregateQWad = aggregate;
        policy.gridHash = _state.gridHash;
        policy.rosterHash = _state.rosterHash;
        policy.reason = reason;
        bytes32 digest = CommitReveal.policyDigest(
            poolId, _state.epoch, _state.gridHash, _state.rosterHash, aggregate, _state.configHash
        );
        _policyDigests[_state.epoch] = digest;
        _state.policyDigest = digest;
    }

    function _finalizeNoAppliedForecast() internal {
        _policies[_state.epoch].reason = AggregateReason.NO_APPLIED_FORECAST;
        _state.finalizeReason = FinalizeReason.NO_APPLIED_FORECAST;
        _state.phase = Phase.FINALIZED;
    }

    function getPolicy(uint64 epoch) external view returns (PolicyRecord memory) {
        return _policies[epoch];
    }

    function getPolicyDigest(uint64 epoch) external view returns (bytes32) {
        return _policyDigests[epoch];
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

    function getForecast(uint64 epoch, address curator) external view returns (Forecast memory) {
        return _forecasts[epoch][curator];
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

    function getRoster() external view returns (address[2] memory curators, uint256[2] memory weights, bytes32 hash) {
        return (_curators, _weights, _rosterHash);
    }
}
