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
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {EnsembleEpochController} from "./EnsembleEpochController.sol";
import {EnsembleScoring} from "./EnsembleScoring.sol";
import {EnsembleRouter} from "./EnsembleRouter.sol";
import {DirectPositionRegistry} from "./libraries/DirectPositionRegistry.sol";
import {OccupancyMath} from "./libraries/OccupancyMath.sol";
import {CommitReveal} from "./libraries/CommitReveal.sol";
import {
    DirectPositionAction,
    DirectPositionOperation,
    DirectPositionReceipt,
    CuratorScoreRecord,
    EpochScoreRecord,
    EpochConfig,
    FinalizeReason,
    Forecast,
    Phase,
    PlannedPosition,
    SCORE_SET_DOMAIN,
    WAD
} from "./types/EnsembleTypes.sol";

function _fixedPoolKey(address hook, Currency currency0, Currency currency1, uint24 fee, int24 tickSpacing)
    pure
    returns (PoolKey memory)
{
    return
        PoolKey({currency0: currency0, currency1: currency1, fee: fee, tickSpacing: tickSpacing, hooks: IHooks(hook)});
}

contract EnsembleHook is EnsembleEpochController {
    error HookNotImplemented();
    error UnauthorizedManager();
    error ZeroManager();
    error ZeroScoring();
    error InvalidCurrencies();
    error InvalidFee();
    error InvalidTickSpacing();
    error InvalidLiquidity();
    error CenterPositionStillActive();
    error FiveRangePositionStillActive();
    error CenterPositionUnavailable();
    error PoolConfigMismatch();
    error OperationMismatch();
    error ObservationIncomplete();
    error ObservationTimestampRegression();
    error ScoreUnavailable();
    error InvalidScoreResult();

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

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    IPoolManager public immutable manager;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    EnsembleScoring public immutable scoring;
    PoolKey internal _poolKey;
    mapping(uint64 epoch => PlannedPosition position) internal _centerPositions;
    mapping(uint64 epoch => mapping(address curator => CuratorScoreRecord record)) internal _curatorScores;
    mapping(uint64 epoch => EpochScoreRecord record) internal _epochScores;

    constructor(
        IPoolManager manager_,
        address router_,
        EnsembleScoring scoring_,
        Currency currency0_,
        Currency currency1_,
        uint24 fee_,
        int24 tickSpacing_,
        address owner_,
        address[] memory curators,
        uint256[] memory weights
    )
        EnsembleEpochController(
            owner_,
            PoolId.unwrap(_fixedPoolKey(address(this), currency0_, currency1_, fee_, tickSpacing_).toId()),
            router_,
            curators,
            weights
        )
    {
        if (address(manager_) == address(0)) revert ZeroManager();
        if (address(scoring_) == address(0)) revert ZeroScoring();
        if (
            Currency.unwrap(currency0_) == address(0) || Currency.unwrap(currency1_) == address(0)
                || currency0_ >= currency1_
        ) revert InvalidCurrencies();
        if (fee_ == 0 || fee_ == LPFeeLibrary.DYNAMIC_FEE_FLAG || fee_ > LPFeeLibrary.MAX_LP_FEE) revert InvalidFee();
        if (tickSpacing_ < TickMath.MIN_TICK_SPACING || tickSpacing_ > TickMath.MAX_TICK_SPACING) {
            revert InvalidTickSpacing();
        }
        manager = manager_;
        scoring = scoring_;
        _poolKey = _fixedPoolKey(address(this), currency0_, currency1_, fee_, tickSpacing_);
        Hooks.validateHookPermissions(IHooks(address(this)), getHookPermissions());
    }

    function getHookPermissions() public pure returns (Hooks.Permissions memory permissions) {
        permissions.afterSwap = true;
    }

    function poolKey() external view returns (PoolKey memory) {
        return _poolKey;
    }

    function centerPosition(uint64 epoch) external view returns (PlannedPosition memory current) {
        return _centerPositions[epoch];
    }

    function updateCenterPositionAfterExit(uint64 epoch, uint128 liquidityAfter) external {
        if (msg.sender != router) revert UnauthorizedRouter();
        PlannedPosition storage current = _centerPositions[epoch];
        if (epoch != _state.epoch || liquidityAfter > current.liquidity) revert OperationMismatch();
        if (liquidityAfter == 0) {
            delete _centerPositions[epoch];
        } else {
            current.liquidity = liquidityAfter;
        }
    }

    function getCuratorScore(uint64 epoch, address curator) external view returns (CuratorScoreRecord memory record) {
        record = _curatorScores[epoch][curator];
        if (!record.available) revert ScoreUnavailable();
    }

    function getEpochScore(uint64 epoch) external view returns (EpochScoreRecord memory record) {
        record = _epochScores[epoch];
        if (!record.available) revert ScoreUnavailable();
    }

    function initializePool(uint160 sqrtPriceX96) external returns (int24) {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.IDLE) revert WrongPhase(Phase.IDLE, _state.phase);
        return manager.initialize(_poolKey, sqrtPriceX96);
    }

    function openEpoch(EpochConfig memory config, int24, bytes32 gridHash) external override {
        (, int24 actualTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(poolId));
        if (config.tickSpacing != _poolKey.tickSpacing) revert PoolConfigMismatch();
        DirectPositionRegistry.fiveBinCuts(actualTick, config);
        bytes32 expectedGrid = DirectPositionRegistry.centerGridHash(
            block.chainid, poolId, actualTick, config.tickSpacing, config.centralHalfWidth
        );
        if (gridHash != expectedGrid) revert GridMismatch();
        _openEpoch(config, actualTick, gridHash);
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

    function _scoreFinalizedEpoch() internal {
        Forecast storage forecastA = _forecasts[_state.epoch][_curators[0]];
        Forecast storage forecastB = _forecasts[_state.epoch][_curators[1]];
        uint256[2] memory oldWeights = _weights;
        bytes32 priorRosterHash = _rosterHash;
        (uint256[5] memory yWad, int256[2] memory scores, uint256[2] memory newWeights) = scoring.score(
            forecastA.qWad, forecastB.qWad, forecastA.valid, forecastB.valid, oldWeights, _state.elapsedSeconds
        );
        uint256 ySum;
        for (uint256 i; i < 5; ++i) {
            if (yWad[i] > WAD - ySum) revert InvalidScoreResult();
            ySum += yWad[i];
        }
        if (ySum != WAD) revert InvalidScoreResult();
        if (newWeights[0] == 0 || newWeights[0] >= WAD || newWeights[1] != WAD - newWeights[0]) {
            revert InvalidScoreResult();
        }
        if (forecastA.valid != forecastB.valid && (newWeights[0] != oldWeights[0] || newWeights[1] != oldWeights[1])) {
            revert InvalidScoreResult();
        }
        if ((!forecastA.valid && scores[0] != 0) || (!forecastB.valid && scores[1] != 0)) {
            revert InvalidScoreResult();
        }
        bool[2] memory availability = [forecastA.valid, forecastB.valid];
        if (forecastA.valid) {
            forecastA.scored = true;
            _curatorScores[_state.epoch][_curators[0]] = CuratorScoreRecord({
                available: true, score: scores[0], oldWeight: oldWeights[0], newWeight: newWeights[0]
            });
            emit CuratorScored(poolId, _state.epoch, _curators[0], scores[0], oldWeights[0], newWeights[0]);
        }
        if (forecastB.valid) {
            forecastB.scored = true;
            _curatorScores[_state.epoch][_curators[1]] = CuratorScoreRecord({
                available: true, score: scores[1], oldWeight: oldWeights[1], newWeight: newWeights[1]
            });
            emit CuratorScored(poolId, _state.epoch, _curators[1], scores[1], oldWeights[1], newWeights[1]);
        }
        // Canonical ABI hashing binds the complete score/weight transition domain.
        // forge-lint: disable-next-item(asm-keccak256)
        bytes32 scoreSetHash = keccak256(
            abi.encode(
                SCORE_SET_DOMAIN,
                block.chainid,
                address(this),
                poolId,
                _state.epoch,
                _state.gridHash,
                priorRosterHash,
                yWad,
                availability,
                scores,
                oldWeights,
                newWeights
            )
        );
        _epochScores[_state.epoch] = EpochScoreRecord({
            available: true, yWad: yWad, priorRosterHash: priorRosterHash, scoreSetHash: scoreSetHash
        });
        _policies[_state.epoch].predictorScoreSetHash = scoreSetHash;
        _weights = newWeights;
        _rosterHash = CommitReveal.rosterHash(_curators, newWeights);
        emit EpochScored(poolId, _state.epoch, priorRosterHash, _rosterHash, scoreSetHash, yWad, newWeights);
    }

    function requestClose() external override {
        if (
            _state.phase == Phase.ACTIVE && _state.observationInitialized && block.timestamp >= _state.observationEndsAt
        ) {
            _flushObservation(_state.observationEndsAt);
        }
        _requestClose();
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

    function resetEpoch() external override {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.FINALIZED) revert WrongPhase(Phase.FINALIZED, _state.phase);
        if (_centerPositions[_state.epoch].liquidity != 0) revert CenterPositionStillActive();
        if (EnsembleRouter(router).fiveRangeAllocationActive(_state.epoch)) revert FiveRangePositionStillActive();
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

    function previewCenterPosition(uint128 liquidity) external view returns (PlannedPosition memory) {
        return _centerPosition(liquidity);
    }

    function applyCenterPosition(uint128 liquidity, uint256 maxToken0In, uint256 maxToken1In)
        external
        returns (DirectPositionReceipt memory receipt)
    {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.REVEAL) revert WrongPhase(Phase.REVEAL, _state.phase);
        if (!_state.validCohortLocked) revert CohortNotLocked();
        if (liquidity == 0) revert InvalidLiquidity();
        DirectPositionOperation memory operation = DirectPositionOperation({
            action: DirectPositionAction.APPLY,
            key: _poolKey,
            poolId: poolId,
            epoch: _state.epoch,
            gridHash: _state.gridHash,
            rosterHash: _state.rosterHash,
            policyDigest: _state.policyDigest,
            position: _centerPosition(liquidity),
            token0Limit: maxToken0In,
            token1Limit: maxToken1In,
            recipient: router
        });
        bytes memory result = EnsembleRouter(router).applyCenterPosition(operation);
        receipt = abi.decode(result, (DirectPositionReceipt));
        _centerPositions[_state.epoch] = operation.position;
    }

    // FINALIZED-only inventory operations mutate the same router-owned position, never the ACTIVE allocation identity.
    function increaseCenterPosition(uint128 liquidityDelta, uint256 maxToken0In, uint256 maxToken1In)
        external
        returns (DirectPositionReceipt memory)
    {
        return _adjustCenterPosition(DirectPositionAction.INCREASE, liquidityDelta, maxToken0In, maxToken1In);
    }

    function reduceCenterPosition(uint128 liquidityDelta, uint256 minToken0Out, uint256 minToken1Out)
        external
        returns (DirectPositionReceipt memory)
    {
        return _adjustCenterPosition(DirectPositionAction.REDUCE, liquidityDelta, minToken0Out, minToken1Out);
    }

    function _adjustCenterPosition(
        DirectPositionAction action,
        uint128 liquidityDelta,
        uint256 token0Limit,
        uint256 token1Limit
    ) internal returns (DirectPositionReceipt memory receipt) {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.FINALIZED) revert WrongPhase(Phase.FINALIZED, _state.phase);
        if (liquidityDelta == 0) revert InvalidLiquidity();
        PlannedPosition memory position = _centerPositions[_state.epoch];
        if (position.liquidity == 0) revert CenterPositionUnavailable();
        if (action == DirectPositionAction.INCREASE) {
            if (uint256(position.liquidity) + liquidityDelta > type(uint128).max) revert InvalidLiquidity();
        } else if (liquidityDelta >= position.liquidity) {
            revert InvalidLiquidity();
        }
        position.liquidity = liquidityDelta;
        DirectPositionOperation memory operation = DirectPositionOperation({
            action: action,
            key: _poolKey,
            poolId: poolId,
            epoch: _state.epoch,
            gridHash: _state.gridHash,
            rosterHash: _state.rosterHash,
            policyDigest: _state.policyDigest,
            position: position,
            token0Limit: token0Limit,
            token1Limit: token1Limit,
            recipient: router
        });
        bytes memory result = action == DirectPositionAction.INCREASE
            ? EnsembleRouter(router).increaseCenterPosition(operation)
            : EnsembleRouter(router).reduceCenterPosition(operation);
        receipt = abi.decode(result, (DirectPositionReceipt));
        _centerPositions[_state.epoch].liquidity = receipt.liquidityAfter;
    }

    function _centerPosition(uint128 liquidity) internal view returns (PlannedPosition memory) {
        return DirectPositionRegistry.plannedCenter(
            block.chainid,
            poolId,
            _state.epoch,
            _state.gridHash,
            router,
            _state.openingReferenceTick,
            _config,
            liquidity
        );
    }

    function validateDirectPositionOperation(DirectPositionOperation memory operation) external view {
        if (
            keccak256(abi.encode(operation.key)) != keccak256(abi.encode(_poolKey)) || operation.poolId != poolId
                || operation.epoch != _state.epoch || operation.gridHash != _state.gridHash
                || operation.rosterHash != _state.rosterHash || operation.policyDigest != _state.policyDigest
                || operation.recipient != router || operation.position.liquidity == 0
        ) revert OperationMismatch();

        PlannedPosition memory expected;
        if (operation.action == DirectPositionAction.APPLY) {
            if (_state.phase != Phase.REVEAL || !_state.validCohortLocked || _state.observationInitialized) {
                revert OperationMismatch();
            }
            expected = _centerPosition(operation.position.liquidity);
        } else if (operation.action == DirectPositionAction.REMOVE) {
            if (_state.phase != Phase.FINALIZED) revert OperationMismatch();
            expected = _centerPositions[_state.epoch];
        } else if (operation.action == DirectPositionAction.INCREASE || operation.action == DirectPositionAction.REDUCE)
        {
            if (_state.phase != Phase.FINALIZED) revert OperationMismatch();
            expected = _centerPositions[_state.epoch];
            if (expected.liquidity == 0) revert OperationMismatch();
            if (operation.action == DirectPositionAction.INCREASE) {
                if (uint256(expected.liquidity) + operation.position.liquidity > type(uint128).max) {
                    revert OperationMismatch();
                }
            } else if (operation.position.liquidity >= expected.liquidity) {
                revert OperationMismatch();
            }
        } else {
            revert OperationMismatch();
        }
        if (
            operation.position.salt != expected.salt || operation.position.lower != expected.lower
                || operation.position.upper != expected.upper
                || ((operation.action == DirectPositionAction.APPLY || operation.action == DirectPositionAction.REMOVE)
                    && operation.position.liquidity != expected.liquidity)
        ) revert OperationMismatch();
    }

    function removeCenterPosition(uint256 minToken0Out, uint256 minToken1Out)
        external
        returns (DirectPositionReceipt memory receipt)
    {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_state.phase != Phase.FINALIZED) revert WrongPhase(Phase.FINALIZED, _state.phase);
        PlannedPosition memory position = _centerPositions[_state.epoch];
        if (position.liquidity == 0) revert CenterPositionUnavailable();
        DirectPositionOperation memory operation = DirectPositionOperation({
            action: DirectPositionAction.REMOVE,
            key: _poolKey,
            poolId: poolId,
            epoch: _state.epoch,
            gridHash: _state.gridHash,
            rosterHash: _state.rosterHash,
            policyDigest: _state.policyDigest,
            position: position,
            token0Limit: minToken0Out,
            token1Limit: minToken1Out,
            recipient: router
        });
        bytes memory result = EnsembleRouter(router).removeCenterPosition(operation);
        receipt = abi.decode(result, (DirectPositionReceipt));
        delete _centerPositions[_state.epoch];
    }

    fallback() external {
        revert HookNotImplemented();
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
}
