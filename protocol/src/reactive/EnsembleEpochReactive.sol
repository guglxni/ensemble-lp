// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {ReactiveLaneConfig} from "./types/ReactiveKeeperTypes.sol";
import {
    CALLBACK_GAS_LIMIT,
    CRON100_TOPIC_0,
    CRON_EMITTER,
    ISystemContractMinimal,
    KEEP_EPOCH_SELECTOR,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    REACTIVE_IGNORE,
    REACTIVE_KEEPER_DOMAIN,
    SYSTEM
} from "./interfaces/IOmniReactiveMinimal.sol";

contract EnsembleEpochReactive {
    error NotOwner(address caller);
    error NotAuthorized(address caller, address provider);
    error InvalidLaneConfig();
    error CallbackAlreadySet(address callback);
    error CallbackNotSet();
    error NoRequestsRemaining();
    error InsufficientFunds(uint256 required, uint256 available);
    error TransferFailed();

    event CallbackRecipientSet(
        address indexed callback,
        uint256 indexed destinationChainId,
        address indexed hook,
        uint64 epoch,
        bytes32 expectedConfigHash
    );
    event KeeperPaused(address indexed owner);
    event KeeperResumed(address indexed owner, uint256 remainingRequests);
    event DebtCovered(address indexed caller, uint256 amount);
    event EpochCallbackRequested(
        bytes32 indexed requestKey,
        address indexed callback,
        address indexed hook,
        uint64 epoch,
        bytes32 expectedConfigHash,
        uint256 destinationChainId,
        uint256 cronBlockNumber,
        uint256 cronBlockHash,
        uint256 cronTxHash,
        uint256 cronLogIndex,
        uint64 gasLimit,
        uint256 remainingRequests
    );

    address public immutable owner;
    uint256 public immutable DESTINATION_CHAIN_ID;
    address public immutable HOOK;
    bytes32 public immutable POOL_ID;
    uint64 public immutable EPOCH;
    bytes32 public immutable EXPECTED_CONFIG_HASH;
    uint32 public immutable MAX_REQUESTS;

    address public callback;
    uint256 public remainingRequests;
    bool public subscribed;

    /// @dev Constructor lane plus these two is the three-destination maximum. One Cron100 subscription covers all of them.
    uint8 public constant MAX_EXTRA_LANES = 2;

    struct ExtraLane {
        uint256 destinationChainId;
        address hook;
        bytes32 poolId;
        uint64 epoch;
        bytes32 expectedConfigHash;
        address callback;
    }
    ExtraLane[2] private _extraLanes;
    uint8 public extraLaneCount;

    constructor(ReactiveLaneConfig memory config) payable {
        if (
            block.chainid != LASNA_CHAIN_ID || config.hook == address(0) || config.poolId == bytes32(0)
                || config.epoch == 0 || config.expectedConfigHash == bytes32(0) || config.maxRequests == 0
                || !_supportedDestination(config.destinationChainId)
        ) revert InvalidLaneConfig();

        owner = msg.sender;
        DESTINATION_CHAIN_ID = config.destinationChainId;
        HOOK = config.hook;
        POOL_ID = config.poolId;
        EPOCH = config.epoch;
        EXPECTED_CONFIG_HASH = config.expectedConfigHash;
        MAX_REQUESTS = config.maxRequests;
        remainingRequests = config.maxRequests;
        ISystemContractMinimal(SYSTEM)
            .subscribe(block.chainid, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE);
        subscribed = true;
    }

    modifier onlySystem() {
        if (msg.sender != SYSTEM) revert NotAuthorized(msg.sender, SYSTEM);
        _;
    }

    function setCallback(address callback_) external {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        if (callback_ == address(0)) revert InvalidLaneConfig();
        if (callback != address(0)) revert CallbackAlreadySet(callback);
        callback = callback_;
        emit CallbackRecipientSet(callback_, DESTINATION_CHAIN_ID, HOOK, EPOCH, EXPECTED_CONFIG_HASH);
    }

    /// @notice Add a second or third destination. The constructor lane stays the first. Does not subscribe again.
    function addDestination(ReactiveLaneConfig calldata config) external {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        if (extraLaneCount >= MAX_EXTRA_LANES) revert InvalidLaneConfig();
        if (
            config.hook == address(0) || config.poolId == bytes32(0) || config.epoch == 0
                || config.expectedConfigHash == bytes32(0) || !_supportedDestination(config.destinationChainId)
        ) revert InvalidLaneConfig();
        if (_sameLane(config.destinationChainId, config.hook, config.epoch, DESTINATION_CHAIN_ID, HOOK, EPOCH)) {
            revert InvalidLaneConfig();
        }
        for (uint8 i; i < extraLaneCount; ++i) {
            ExtraLane storage existing = _extraLanes[i];
            if (_sameLane(
                    config.destinationChainId,
                    config.hook,
                    config.epoch,
                    existing.destinationChainId,
                    existing.hook,
                    existing.epoch
                )) {
                revert InvalidLaneConfig();
            }
        }
        _extraLanes[extraLaneCount] = ExtraLane({
            destinationChainId: config.destinationChainId,
            hook: config.hook,
            poolId: config.poolId,
            epoch: config.epoch,
            expectedConfigHash: config.expectedConfigHash,
            callback: address(0)
        });
        ++extraLaneCount;
    }

    function setExtraCallback(uint8 index, address callback_) external {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        if (index >= extraLaneCount) revert InvalidLaneConfig();
        if (callback_ == address(0)) revert InvalidLaneConfig();
        ExtraLane storage lane = _extraLanes[index];
        if (lane.callback != address(0)) revert CallbackAlreadySet(lane.callback);
        lane.callback = callback_;
        emit CallbackRecipientSet(callback_, lane.destinationChainId, lane.hook, lane.epoch, lane.expectedConfigHash);
    }

    function extraLane(uint8 index) external view returns (ExtraLane memory) {
        if (index >= extraLaneCount) revert InvalidLaneConfig();
        return _extraLanes[index];
    }

    function pause() external {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        ISystemContractMinimal(SYSTEM)
            .unsubscribe(
                LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE
            );
        subscribed = false;
        emit KeeperPaused(msg.sender);
    }

    function resume() external payable {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        if (callback == address(0)) revert CallbackNotSet();
        if (remainingRequests == 0) revert NoRequestsRemaining();
        _coverDebt();
        ISystemContractMinimal(SYSTEM)
            .subscribe(LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE);
        subscribed = true;
        emit KeeperResumed(msg.sender, remainingRequests);
    }

    function coverDebt() external {
        _coverDebt();
    }

    function pay(uint256 amount) external {
        if (msg.sender != SYSTEM) revert NotAuthorized(msg.sender, SYSTEM);
        _pay(amount);
    }

    receive() external payable {}

    function _coverDebt() internal {
        uint256 amount = ISystemContractMinimal(SYSTEM).debt(address(this));
        _pay(amount);
        emit DebtCovered(msg.sender, amount);
    }

    function _pay(uint256 amount) internal {
        if (address(this).balance < amount) revert InsufficientFunds(amount, address(this).balance);
        if (amount != 0) {
            (bool success,) = payable(SYSTEM).call{value: amount}("");
            if (!success) revert TransferFailed();
        }
    }

    function react(OmniLogRecord calldata logRecord) external onlySystem {
        if (!subscribed || remainingRequests == 0) return;
        // No configured recipient at all: same early return as the single-lane contract.
        if (callback == address(0) && extraLaneCount == 0) return;
        // Real Lasna Cron100 log (HOOK-10-REACTIVE-FILTER-DESIGN-02): two topics, the second being the indexed block
        // number, and an empty data payload, so `opCode` (the topic count) is 2.
        if (
            logRecord.chainId != LASNA_CHAIN_ID || logRecord.contractAddress != CRON_EMITTER
                || logRecord.topic0 != CRON100_TOPIC_0 || logRecord.opCode != 2
                || logRecord.topic1 != logRecord.blockNumber || logRecord.topic2 != 0 || logRecord.topic3 != 0
                || logRecord.data.length != 0
        ) return;

        _dispatch(logRecord, DESTINATION_CHAIN_ID, callback, HOOK, POOL_ID, EPOCH, EXPECTED_CONFIG_HASH);
        uint8 count = extraLaneCount;
        for (uint8 i; i < count; ++i) {
            ExtraLane storage lane = _extraLanes[i];
            _dispatch(
                logRecord,
                lane.destinationChainId,
                lane.callback,
                lane.hook,
                lane.poolId,
                lane.epoch,
                lane.expectedConfigHash
            );
        }
    }

    function _dispatch(
        OmniLogRecord calldata logRecord,
        uint256 destinationChainId,
        address recipient,
        address hook,
        bytes32 poolId,
        uint64 epoch,
        bytes32 expectedConfigHash
    ) internal {
        if (recipient == address(0) || remainingRequests == 0) return;
        bytes32 requestKey = keccak256(
            abi.encode(
                REACTIVE_KEEPER_DOMAIN,
                address(this),
                logRecord.chainId,
                logRecord.contractAddress,
                logRecord.topic0,
                logRecord.blockNumber,
                logRecord.blockHash,
                logRecord.txHash,
                logRecord.logIndex,
                destinationChainId,
                recipient,
                hook,
                poolId,
                epoch,
                expectedConfigHash
            )
        );
        // Decrement before the external call so a reentering react() cannot exceed the budget.
        --remainingRequests;
        ISystemContractMinimal(SYSTEM)
            .requestCallbackV_1_0(
                ISystemContractMinimal.CallbackConfiguration_V_1_0({
                    chainId: destinationChainId,
                    recipient: recipient,
                    gasLimit: CALLBACK_GAS_LIMIT,
                    payload: abi.encodeWithSelector(
                        KEEP_EPOCH_SELECTOR, address(0), hook, epoch, expectedConfigHash, requestKey
                    )
                })
            );
        emit EpochCallbackRequested(
            requestKey,
            recipient,
            hook,
            epoch,
            expectedConfigHash,
            destinationChainId,
            logRecord.blockNumber,
            logRecord.blockHash,
            logRecord.txHash,
            logRecord.logIndex,
            CALLBACK_GAS_LIMIT,
            remainingRequests
        );
    }

    function _sameLane(uint256 chainA, address hookA, uint64 epochA, uint256 chainB, address hookB, uint64 epochB)
        internal
        pure
        returns (bool)
    {
        return chainA == chainB && hookA == hookB && epochA == epochB;
    }

    function _supportedDestination(uint256 chainId) internal pure returns (bool) {
        return chainId == 11155111 || chainId == 1301 || chainId == 84532;
    }
}
