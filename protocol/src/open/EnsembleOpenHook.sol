// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IHooks} from "v4-core/src/interfaces/IHooks.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {LPFeeLibrary} from "v4-core/src/libraries/LPFeeLibrary.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {SwapParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {CommitReveal} from "../libraries/CommitReveal.sol";
import {DirectPositionRegistry} from "../libraries/DirectPositionRegistry.sol";
import {OccupancyMath} from "../libraries/OccupancyMath.sol";
import {EnsembleOpenEpoch} from "./EnsembleOpenEpoch.sol";
import {EnsembleOpenScoring} from "./EnsembleOpenScoring.sol";
import {MAX_COHORT, ForecasterScore, OpenEpochScore} from "./OpenRosterTypes.sol";
import {EpochConfig, FinalizeReason, Phase, SCORE_SET_DOMAIN, WAD} from "../types/EnsembleTypes.sol";

interface IOpenAllocation {
    function allocationActive(uint64 epoch) external view returns (bool);
}

function _openPoolKey(address hook, Currency currency0, Currency currency1, uint24 fee, int24 tickSpacing)
    pure
    returns (PoolKey memory)
{
    return
        PoolKey({currency0: currency0, currency1: currency1, fee: fee, tickSpacing: tickSpacing, hooks: IHooks(hook)});
}

/// @notice AFTER_SWAP-only open-roster hook. Swap observation records the pool tick. It does not take a fee or a delta.
contract EnsembleOpenHook is EnsembleOpenEpoch {
    error HookNotImplemented();
    error UnauthorizedManager();
    error ZeroManager();
    error InvalidCurrencies();
    error InvalidFee();
    error InvalidTickSpacing();
    error PoolConfigMismatch();
    error PoolNotInitialized();
    error ObservationIncomplete();
    error ObservationTimestampRegression();
    error ScoreUnavailable();
    error InvalidScoreResult();
    error TickMismatch(int24 expected, int24 actual);
    error AllocationStillActive();

    event ObservationFlushed(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        uint64 from,
        uint64 to,
        int24 priorTick,
        uint8 bin,
        uint64 elapsed,
        uint64 binTotalElapsed
    );
    event SwapObserved(
        bytes32 indexed poolId, uint64 indexed epoch, int24 previousTick, int24 currentTick, address sender
    );
    event ForecasterScored(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        address indexed forecaster,
        int256 score,
        uint256 oldWeight,
        uint256 newWeight
    );
    event EpochScored(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        bytes32 rosterHash,
        bytes32 scoreSetHash,
        uint256[5] yWad,
        uint8 validCount
    );

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    IPoolManager public immutable manager;
    PoolKey internal _poolKey;
    mapping(uint64 epoch => mapping(address forecaster => ForecasterScore record)) internal _forecasterScores;
    mapping(uint64 epoch => OpenEpochScore record) internal _epochScores;

    constructor(
        IPoolManager manager_,
        address router_,
        EnsembleOpenScoring scoring_,
        Currency currency0_,
        Currency currency1_,
        uint24 fee_,
        int24 tickSpacing_,
        address owner_
    )
        EnsembleOpenEpoch(
            owner_,
            PoolId.unwrap(_openPoolKey(address(this), currency0_, currency1_, fee_, tickSpacing_).toId()),
            router_,
            scoring_
        )
    {
        if (address(manager_) == address(0)) revert ZeroManager();
        if (
            Currency.unwrap(currency0_) == address(0) || Currency.unwrap(currency1_) == address(0)
                || currency0_ >= currency1_
        ) revert InvalidCurrencies();
        if (fee_ == 0 || fee_ == LPFeeLibrary.DYNAMIC_FEE_FLAG || fee_ > LPFeeLibrary.MAX_LP_FEE) revert InvalidFee();
        if (tickSpacing_ < TickMath.MIN_TICK_SPACING || tickSpacing_ > TickMath.MAX_TICK_SPACING) {
            revert InvalidTickSpacing();
        }
        manager = manager_;
        _poolKey = _openPoolKey(address(this), currency0_, currency1_, fee_, tickSpacing_);
        Hooks.validateHookPermissions(IHooks(address(this)), getHookPermissions());
    }

    function getHookPermissions() public pure returns (Hooks.Permissions memory permissions) {
        permissions.afterSwap = true;
    }

    function poolKey() external view returns (PoolKey memory) {
        return _poolKey;
    }

    function getForecasterScore(uint64 epoch, address forecaster)
        external
        view
        returns (ForecasterScore memory record)
    {
        record = _forecasterScores[epoch][forecaster];
        if (!record.available) revert ScoreUnavailable();
    }

    function getEpochScore(uint64 epoch) external view returns (OpenEpochScore memory record) {
        record = _epochScores[epoch];
        if (!record.available) revert ScoreUnavailable();
    }

    function initializePool(uint160 sqrtPriceX96) external returns (int24) {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.IDLE) revert WrongPhase(Phase.IDLE, _state.phase);
        return manager.initialize(_poolKey, sqrtPriceX96);
    }

    function openEpoch(EpochConfig memory config, int24, bytes32 gridHash) external override {
        if (config.tickSpacing != _poolKey.tickSpacing) revert PoolConfigMismatch();
        (uint160 sqrtPrice, int24 actualTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(poolId));
        if (sqrtPrice == 0) revert PoolNotInitialized();
        DirectPositionRegistry.fiveBinCuts(actualTick, config);
        bytes32 expectedGrid = DirectPositionRegistry.centerGridHash(
            block.chainid, poolId, actualTick, config.tickSpacing, config.centralHalfWidth
        );
        if (gridHash != expectedGrid) revert GridMismatch();
        _openEpoch(config, actualTick, gridHash);
    }

    function resetEpoch() external override {
        if (router.code.length != 0 && IOpenAllocation(router).allocationActive(_state.epoch)) {
            revert AllocationStillActive();
        }
        _resetEpoch();
    }

    function requestClose() external override {
        if (
            _state.phase == Phase.ACTIVE && _state.observationInitialized && block.timestamp >= _state.observationEndsAt
        ) {
            _flushObservation(_state.observationEndsAt);
        }
        _requestClose();
    }

    function finalizeManual() external override {
        if (
            _state.phase == Phase.CLOSING && _state.observationInitialized
                && _state.lastObservedAt != _state.observationEndsAt
        ) revert ObservationIncomplete();
        _finalizeManual();
        if (
            _state.observationInitialized && _state.validCohortLocked
                && _state.finalizeReason == FinalizeReason.OBSERVATION_COMPLETE
        ) {
            _scoreFinalizedEpoch();
        }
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
    ) external override {
        (, int24 actualTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(poolId));
        if (startingTick_ != actualTick) revert TickMismatch(actualTick, startingTick_);
        _markAllocationApplied(
            poolId_, epoch, gridHash, rosterHash_, policyDigest_, activePositionSetHash_, allocationHash_, actualTick
        );
    }

    function afterSwap(address sender, PoolKey calldata key, SwapParams calldata, BalanceDelta, bytes calldata)
        external
        returns (bytes4, int128)
    {
        if (msg.sender != address(manager)) revert UnauthorizedManager();
        if (PoolId.unwrap(key.toId()) != poolId) revert PoolMismatch();
        if ((_state.phase == Phase.CLOSING || _state.phase == Phase.FINALIZED) && _state.observationInitialized) {
            return (IHooks.afterSwap.selector, 0);
        }
        if (_state.phase != Phase.ACTIVE) revert WrongPhase(Phase.ACTIVE, _state.phase);
        if (!_state.observationInitialized) revert ObservationUnavailable();
        uint64 effectiveNow = CommitReveal.checkedTimestamp(block.timestamp);
        if (effectiveNow < _state.lastObservedAt) revert ObservationTimestampRegression();
        if (effectiveNow >= _state.observationEndsAt) {
            _flushObservation(_state.observationEndsAt);
            return (IHooks.afterSwap.selector, 0);
        }
        _flushObservation(effectiveNow);
        _state.observationSwapCount = CommitReveal.checkedAdd(_state.observationSwapCount, 1);
        (, int24 currentTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(poolId));
        emit SwapObserved(poolId, _state.epoch, _state.lastTick, currentTick, sender);
        _state.lastTick = currentTick;
        return (IHooks.afterSwap.selector, 0);
    }

    fallback() external {
        revert HookNotImplemented();
    }

    function _flushObservation(uint64 to) internal {
        uint64 from = _state.lastObservedAt;
        if (from == to) return;
        uint64 elapsed = to - from;
        int24[4] memory cuts = DirectPositionRegistry.fiveBinCuts(_state.openingReferenceTick, _config);
        uint8 bin = OccupancyMath.binForTick(_state.lastTick, cuts);
        _state.elapsedSeconds[bin] = CommitReveal.checkedAdd(_state.elapsedSeconds[bin], elapsed);
        _state.lastObservedAt = to;
        emit ObservationFlushed(
            poolId, _state.epoch, from, to, _state.lastTick, bin, elapsed, _state.elapsedSeconds[bin]
        );
    }

    function _scoreFinalizedEpoch() internal {
        uint64 epoch = _state.epoch;
        address[] storage people = _validForecasters[epoch];
        uint256 n = people.length;
        if (n == 0 || n != _epochPriors[epoch].length) revert InvalidScoreResult();
        uint256[5][] memory qs = new uint256[5][](n);
        uint256[] memory priors = new uint256[](n);
        address[] memory cohort = new address[](n);
        for (uint256 i; i < n; ++i) {
            cohort[i] = people[i];
            qs[i] = _forecasts[epoch][people[i]].qWad;
            priors[i] = _epochPriors[epoch][i];
        }
        (uint256[5] memory yWad, int256[] memory scores, uint256[] memory newWeights) =
            scoring.score(qs, priors, _state.elapsedSeconds);
        if (scores.length != n || newWeights.length != n) revert InvalidScoreResult();
        uint256 ySum;
        for (uint256 i; i < 5; ++i) {
            if (yWad[i] > WAD - ySum) revert InvalidScoreResult();
            ySum += yWad[i];
        }
        if (ySum != WAD) revert InvalidScoreResult();
        uint256 priorSum;
        uint256 newSum;
        for (uint256 i; i < n; ++i) {
            if (newWeights[i] == 0) revert InvalidScoreResult();
            priorSum += priors[i];
            newSum += newWeights[i];
        }
        if (newSum != priorSum) revert InvalidScoreResult();
        if (n == 1 && newWeights[0] != priors[0]) revert InvalidScoreResult();

        for (uint256 i; i < n; ++i) {
            _forecasts[epoch][cohort[i]].scored = true;
            _forecasterScores[epoch][cohort[i]] =
                ForecasterScore({available: true, score: scores[i], oldWeight: priors[i], newWeight: newWeights[i]});
            if (n >= 2) _influence[cohort[i]] = newWeights[i];
            emit ForecasterScored(poolId, epoch, cohort[i], scores[i], priors[i], newWeights[i]);
        }
        // forge-lint: disable-next-line(asm-keccak256)
        bytes32 scoreSetHash = keccak256(
            abi.encode(
                SCORE_SET_DOMAIN,
                block.chainid,
                address(this),
                poolId,
                epoch,
                _state.gridHash,
                _state.rosterHash,
                yWad,
                cohort,
                scores,
                priors,
                newWeights
            )
        );
        _policies[epoch].predictorScoreSetHash = scoreSetHash;
        if (n > MAX_COHORT) revert InvalidScoreResult();
        _epochScores[epoch] = OpenEpochScore({
            available: true,
            yWad: yWad,
            rosterHash: _state.rosterHash,
            scoreSetHash: scoreSetHash,
            // forge-lint: disable-next-line(unsafe-typecast)
            validCount: uint8(n)
        });
        emit EpochScored(poolId, epoch, _state.rosterHash, scoreSetHash, yWad, uint8(n));
    }
}
