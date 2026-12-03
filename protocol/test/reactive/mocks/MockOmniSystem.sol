// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {ISystemContractMinimal} from "../../../src/reactive/interfaces/IOmniReactiveMinimal.sol";

contract MockOmniSystem is ISystemContractMinimal {
    struct Subscription {
        address subscriber;
        uint256 chainId;
        address contractAddress;
        uint256 topic0;
        uint256 topic1;
        uint256 topic2;
        uint256 topic3;
        bool active;
    }

    Subscription public subscription;
    uint256 public subscribeCalls;
    uint256 public unsubscribeCalls;
    uint256 public requestCount;
    bool public revertRequests;
    bool public rejectPayments;
    address public reenterTarget;
    bytes internal _reenterCalldata;
    CallbackConfiguration_V_1_0 internal _lastCallback;
    CallbackConfiguration_V_1_0[] internal _callbacks;
    mapping(address account => uint256 amount) internal _debt;
    mapping(address account => uint256 amount) internal _reserves;

    event CallbackRequested(address indexed requester, CallbackConfiguration_V_1_0 config);

    function setRevertRequests(bool value) external {
        revertRequests = value;
    }

    /// @dev Makes the next `requestCallbackV_1_0` call `target` (as this system contract) once, to test effect ordering.
    function setReenter(address target, bytes calldata data) external {
        reenterTarget = target;
        _reenterCalldata = data;
    }

    function setRejectPayments(bool value) external {
        rejectPayments = value;
    }

    function setDebt(address account, uint256 amount) external {
        _debt[account] = amount;
    }

    function setReserves(address account, uint256 amount) external {
        _reserves[account] = amount;
    }

    function debt(address account) external view returns (uint256) {
        return _debt[account];
    }

    function reserves(address account) external view returns (uint256) {
        return _reserves[account];
    }

    function subscribe(
        uint256 chainId,
        address contractAddress,
        uint256 topic0,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3
    ) external {
        subscription = Subscription(msg.sender, chainId, contractAddress, topic0, topic1, topic2, topic3, true);
        ++subscribeCalls;
    }

    function unsubscribe(
        uint256 chainId,
        address contractAddress,
        uint256 topic0,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3
    ) external {
        subscription = Subscription(msg.sender, chainId, contractAddress, topic0, topic1, topic2, topic3, false);
        ++unsubscribeCalls;
    }

    function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config) external {
        if (revertRequests) revert("callback request rejected");
        _lastCallback = config;
        _callbacks.push(config);
        ++requestCount;
        emit CallbackRequested(msg.sender, config);
        address target = reenterTarget;
        if (target != address(0)) {
            reenterTarget = address(0);
            (bool ok,) = target.call(_reenterCalldata);
            require(ok, "reentrant call failed");
        }
    }

    function lastCallback() external view returns (CallbackConfiguration_V_1_0 memory) {
        return _lastCallback;
    }

    function callbackAt(uint256 index) external view returns (CallbackConfiguration_V_1_0 memory) {
        return _callbacks[index];
    }

    receive() external payable {
        if (rejectPayments) revert("payment rejected");
    }
}
