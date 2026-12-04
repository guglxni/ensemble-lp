// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {
    CRON100_TOPIC_0,
    CRON_EMITTER,
    ISystemContractMinimal,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    REACTIVE_IGNORE
} from "./interfaces/IOmniReactiveMinimal.sol";

/// @notice Subscribes to Cron100 on the legacy system contract.
/// @dev `react` emits one Lasna-destination `Callback` only on the copy where that contract has no code.
contract LegacyLasnaCallbackProof {
    error NotAuthorized(address caller);
    error WrongChain(uint256 chainId);
    error InsufficientFunds(uint256 required, uint256 available);
    error TransferFailed();
    error NotOwner(address caller);

    event Callback(uint256 indexed chainId, address indexed recipient, uint64 indexed gasLimit, bytes payload);
    event CallbackAccepted(address indexed reactive, uint256 calls);

    uint64 public constant GAS_LIMIT = 1_000_000;
    ISystemContractMinimal internal constant SERVICE = ISystemContractMinimal(CRON_EMITTER);

    address public immutable owner;
    bool public vm;
    bool public subscribed;
    bool public emitted;
    uint256 public calls;
    address public lastReactive;

    modifier onlyOwner() {
        if (msg.sender != owner) revert NotOwner(msg.sender);
        _;
    }

    constructor() payable {
        uint256 size;
        assembly {
            size := extcodesize(0x0000000000000000000000000000000000fffFfF)
        }
        vm = size == 0;
        owner = msg.sender;
        if (!vm) {
            if (block.chainid != LASNA_CHAIN_ID) revert WrongChain(block.chainid);
            subscribed = true;
            SERVICE.subscribe(
                LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE
            );
        }
    }

    receive() external payable {}

    function stop() external onlyOwner {
        if (vm || !subscribed) return;
        subscribed = false;
        SERVICE.unsubscribe(
            LASNA_CHAIN_ID, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE
        );
    }

    function pay(uint256 amount) external {
        if (msg.sender != CRON_EMITTER) revert NotAuthorized(msg.sender);
        if (address(this).balance < amount) revert InsufficientFunds(amount, address(this).balance);
        if (amount != 0) {
            (bool ok,) = payable(msg.sender).call{value: amount}("");
            if (!ok) revert TransferFailed();
        }
    }

    function callback(address reactive) external {
        if (msg.sender != CRON_EMITTER) revert NotAuthorized(msg.sender);
        calls += 1;
        lastReactive = reactive;
        emit CallbackAccepted(reactive, calls);
    }

    function react(OmniLogRecord calldata logRecord) external {
        if (!vm || emitted) return;
        if (
            logRecord.chainId != LASNA_CHAIN_ID || logRecord.contractAddress != CRON_EMITTER
                || logRecord.topic0 != CRON100_TOPIC_0
        ) return;
        emitted = true;
        emit Callback(
            LASNA_CHAIN_ID, address(this), GAS_LIMIT, abi.encodeWithSignature("callback(address)", address(0))
        );
    }
}
