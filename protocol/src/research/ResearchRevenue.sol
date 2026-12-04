// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

/// Fee recipient for a dedicated Flaunch research allocation on Base Sepolia.
/// Attribute income to a launch only after matching its external claim receipt.
contract ResearchRevenue {
    using SafeERC20 for IERC20;

    address payable public immutable researchBudget;
    IERC20 public immutable revenueToken;
    uint256 public nativeForwarded;
    uint256 public tokenForwarded;
    event Forwarded(address indexed asset, address indexed budget, uint256 amount);
    error InvalidFunding();

    constructor(address payable budget, IERC20 token) {
        if (
            block.chainid != 84532 || budget == address(0) || budget == address(this) || address(token).code.length == 0
        ) revert InvalidFunding();
        researchBudget = budget;
        revenueToken = token;
    }

    receive() external payable {}

    function forwardNative() external {
        uint256 amount = address(this).balance;
        if (amount == 0) revert InvalidFunding();
        nativeForwarded += amount;
        (bool sent,) = researchBudget.call{value: amount}("");
        if (!sent) revert InvalidFunding();
        emit Forwarded(address(0), researchBudget, amount);
    }

    function forwardToken() external {
        uint256 amount = revenueToken.balanceOf(address(this));
        if (amount == 0) revert InvalidFunding();
        uint256 beforeBalance = revenueToken.balanceOf(researchBudget);
        revenueToken.safeTransfer(researchBudget, amount);
        uint256 received = revenueToken.balanceOf(researchBudget) - beforeBalance;
        tokenForwarded += received;
        emit Forwarded(address(revenueToken), researchBudget, received);
    }
}
