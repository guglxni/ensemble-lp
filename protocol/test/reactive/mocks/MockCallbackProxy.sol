// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPayableMinimal} from "../../../src/reactive/interfaces/IOmniReactiveMinimal.sol";

contract MockCallbackProxy is IPayableMinimal {
    mapping(address account => uint256 amount) internal _debt;
    mapping(address account => uint256 amount) internal _reserves;
    bool public rejectPayments;

    function setDebt(address account, uint256 amount) external {
        _debt[account] = amount;
    }

    function setReserves(address account, uint256 amount) external {
        _reserves[account] = amount;
    }

    function setRejectPayments(bool value) external {
        rejectPayments = value;
    }

    function debt(address account) external view returns (uint256) {
        return _debt[account];
    }

    function reserves(address account) external view returns (uint256) {
        return _reserves[account];
    }

    receive() external payable {
        if (rejectPayments) revert("payment rejected");
    }
}
