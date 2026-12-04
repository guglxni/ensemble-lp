// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {
    CRON100_TOPIC_0,
    CRON_EMITTER,
    ISystemContractMinimal,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    REACTIVE_IGNORE,
    SYSTEM
} from "./interfaces/IOmniReactiveMinimal.sol";

/// @notice Emits one Lasna-destination `Callback` from an Omni cron reaction, then unsubscribes.
contract LasnaSelfCallbackProof {
    error NotAuthorized(address caller);
    error WrongChain(uint256 chainId);
    error InsufficientFunds(uint256 required, uint256 available);
    error TransferFailed();
    error NotOwner(address caller);

    event Callback(uint256 indexed chainId, address indexed recipient, uint64 indexed gasLimit, bytes payload);
    event CallbackAccepted(address indexed reactive, uint256 calls);
    event ProofStopped(address indexed caller);

    uint64 public constant GAS_LIMIT = 1_000_000;

    address public immutable owner;
    bool public subscribed;
    bool public requested;
    uint256 public calls;
    address public lastReactive;

    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        _;
    }

    constructor() payable {
        if (block.chainid != LASNA_CHAIN_ID) revert WrongChain(block.chainid);
        owner = msg.sender;
        subscribed = true;
        ISystemContractMinimal(SYSTEM)
            .subscribe(LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE);
    }

    receive() external payable {}

    function stop() external onlyOwner {
        _unsubscribe();
        emit ProofStopped(msg.sender);
    }

    function pay(uint256 amount) external {
        if (msg.sender != SYSTEM && msg.sender != CRON_EMITTER) revert NotAuthorized(msg.sender);
        if (address(this).balance < amount) revert InsufficientFunds(amount, address(this).balance);
        if (amount != 0) {
            (bool ok,) = payable(msg.sender).call{value: amount}("");
            if (!ok) revert TransferFailed();
        }
    }

    /// @dev Accepted from either Lasna callback proxy: the legacy system contract or the Omni system contract.
    function callback(address reactive) external {
        if (msg.sender != SYSTEM && msg.sender != CRON_EMITTER) revert NotAuthorized(msg.sender);
        calls += 1;
        lastReactive = reactive;
        emit CallbackAccepted(reactive, calls);
    }

    function react(OmniLogRecord calldata logRecord) external {
        if (msg.sender != SYSTEM) revert NotAuthorized(msg.sender);
        if (!subscribed || requested) return;
        if (
            logRecord.chainId != LASNA_CHAIN_ID || logRecord.contractAddress != CRON_EMITTER
                || logRecord.topic0 != CRON100_TOPIC_0
        ) return;
        requested = true;
        emit Callback(
            LASNA_CHAIN_ID, address(this), GAS_LIMIT, abi.encodeWithSignature("callback(address)", address(0))
        );
        _unsubscribe();
    }

    function _unsubscribe() internal {
        if (!subscribed) return;
        subscribed = false;
        ISystemContractMinimal(SYSTEM)
            .unsubscribe(
                LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE
            );
    }
}
