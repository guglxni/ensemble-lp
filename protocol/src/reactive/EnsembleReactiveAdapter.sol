// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {AdapterLaneConfig, KeepAction, KeepOutcome} from "./types/ReactiveKeeperTypes.sol";
import {EpochState, Phase} from "../types/EnsembleTypes.sol";
import {IEnsembleEpochKeeperHook} from "./interfaces/IEnsembleEpochKeeperHook.sol";
import {IPayableMinimal} from "./interfaces/IOmniReactiveMinimal.sol";

contract EnsembleReactiveAdapter {
    error NotAuthorized(address caller, address provider);
    error CallbackNotAuthorized(address sender, address expectedSender);
    error InvalidAdapterConfig();
    error HookMismatch(address expected, address actual);
    error PoolMismatch(bytes32 expected, bytes32 actual);
    error EpochMismatch(uint64 expected, uint64 actual);
    error ConfigMismatch(bytes32 expected, bytes32 actual);
    error ZeroRequestKey();
    error ObservationIncomplete(uint64 expectedEnd, uint64 actualCursor);
    error PostTransitionMismatch(Phase expected, Phase actual);
    error InsufficientFunds(uint256 required, uint256 available);
    error TransferFailed();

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

    event DebtCovered(address indexed caller, uint256 amount);

    uint256 public immutable DESTINATION_CHAIN_ID;
    address public immutable HOOK;
    bytes32 public immutable POOL_ID;
    uint64 public immutable EPOCH;
    bytes32 public immutable EXPECTED_CONFIG_HASH;
    address public immutable _SERVICE_PROVIDER;
    address public immutable _CALLBACK_SENDER;
    mapping(bytes32 requestKey => bool isConsumed) public consumed;

    modifier onlyServiceProvider() {
        if (msg.sender != _SERVICE_PROVIDER) revert NotAuthorized(msg.sender, _SERVICE_PROVIDER);
        _;
    }

    modifier onlyCallbackSender(address reactive) {
        if (reactive != _CALLBACK_SENDER) revert CallbackNotAuthorized(reactive, _CALLBACK_SENDER);
        _;
    }

    constructor(AdapterLaneConfig memory config) payable {
        if (
            block.chainid != config.destinationChainId || config.callbackProxy == address(0)
                || config.reactive == address(0) || config.hook == address(0) || config.poolId == bytes32(0)
                || config.epoch == 0 || config.expectedConfigHash == bytes32(0)
        ) revert InvalidAdapterConfig();

        DESTINATION_CHAIN_ID = config.destinationChainId;
        HOOK = config.hook;
        POOL_ID = config.poolId;
        EPOCH = config.epoch;
        EXPECTED_CONFIG_HASH = config.expectedConfigHash;
        _SERVICE_PROVIDER = config.callbackProxy;
        _CALLBACK_SENDER = config.reactive;
    }

    function coverDebt() external {
        uint256 amount = IPayableMinimal(_SERVICE_PROVIDER).debt(address(this));
        _pay(amount);
        emit DebtCovered(msg.sender, amount);
    }

    function pay(uint256 amount) external onlyServiceProvider {
        _pay(amount);
    }

    receive() external payable {}

    function _pay(uint256 amount) internal {
        if (address(this).balance < amount) revert InsufficientFunds(amount, address(this).balance);
        if (amount != 0) {
            (bool success,) = payable(_SERVICE_PROVIDER).call{value: amount}("");
            if (!success) revert TransferFailed();
        }
    }

    function keepEpoch(address reactive, address hook, uint64 epoch, bytes32 expectedConfigHash, bytes32 requestKey)
        external
        onlyServiceProvider
        onlyCallbackSender(reactive)
    {
        if (requestKey == bytes32(0)) revert ZeroRequestKey();
        if (hook != HOOK) revert HookMismatch(HOOK, hook);
        IEnsembleEpochKeeperHook target = IEnsembleEpochKeeperHook(HOOK);
        bytes32 actualPoolId = target.poolId();
        if (actualPoolId != POOL_ID) revert PoolMismatch(POOL_ID, actualPoolId);
        if (epoch != EPOCH) revert EpochMismatch(EPOCH, epoch);
        if (expectedConfigHash != EXPECTED_CONFIG_HASH) {
            revert ConfigMismatch(EXPECTED_CONFIG_HASH, expectedConfigHash);
        }
        bytes32 storedConfigHash = target.getConfigHash(epoch);
        if (storedConfigHash != EXPECTED_CONFIG_HASH) {
            revert ConfigMismatch(EXPECTED_CONFIG_HASH, storedConfigHash);
        }
        EpochState memory state = target.getState();
        if (state.configHash != EXPECTED_CONFIG_HASH) revert ConfigMismatch(EXPECTED_CONFIG_HASH, state.configHash);
        if (state.epoch != epoch) revert EpochMismatch(epoch, state.epoch);

        if (consumed[requestKey]) {
            emit EpochKeepIgnored(requestKey, HOOK, epoch, KeepOutcome.DUPLICATE, state.phase);
            return;
        }
        if (state.phase == Phase.FINALIZED) {
            consumed[requestKey] = true;
            emit EpochKeepIgnored(requestKey, HOOK, epoch, KeepOutcome.ALREADY_SATISFIED, state.phase);
            return;
        }
        if (state.phase == Phase.IDLE || state.phase == Phase.COMMIT || state.phase == Phase.REVEAL) {
            emit EpochKeepIgnored(requestKey, HOOK, epoch, KeepOutcome.PHASE_NOT_ACTIONABLE, state.phase);
            return;
        }
        if (state.phase == Phase.ACTIVE) {
            if (block.timestamp < state.observationEndsAt) {
                emit EpochKeepIgnored(requestKey, HOOK, epoch, KeepOutcome.NOT_DUE, state.phase);
                return;
            }
            consumed[requestKey] = true;
            target.requestClose();
            Phase closeResult = target.getState().phase;
            if (closeResult != Phase.CLOSING) revert PostTransitionMismatch(Phase.CLOSING, closeResult);
            emit EpochKeepApplied(
                requestKey, HOOK, epoch, KeepAction.REQUEST_CLOSE, Phase.ACTIVE, closeResult, EXPECTED_CONFIG_HASH
            );
            return;
        }

        uint64 finalizeAt = state.observationEndsAt + target.getConfig().callbackGracePeriod;
        if (block.timestamp < finalizeAt) {
            emit EpochKeepIgnored(requestKey, HOOK, epoch, KeepOutcome.NOT_DUE, state.phase);
            return;
        }
        if (state.lastObservedAt != state.observationEndsAt) {
            revert ObservationIncomplete(state.observationEndsAt, state.lastObservedAt);
        }
        consumed[requestKey] = true;
        target.finalizeManual();
        Phase finalizeResult = target.getState().phase;
        if (finalizeResult != Phase.FINALIZED) revert PostTransitionMismatch(Phase.FINALIZED, finalizeResult);
        emit EpochKeepApplied(
            requestKey, HOOK, epoch, KeepAction.FINALIZE_MANUAL, Phase.CLOSING, finalizeResult, EXPECTED_CONFIG_HASH
        );
    }
}
