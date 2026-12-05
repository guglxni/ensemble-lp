// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

interface ITokenMessengerV2 {
    function depositForBurn(
        uint256 amount,
        uint32 domain,
        bytes32 recipient,
        address burnToken,
        bytes32 destinationCaller,
        uint256 maxFee,
        uint32 minFinalityThreshold
    ) external;
}

interface IAcrossSpoke {
    function deposit(
        bytes32 depositor,
        bytes32 recipient,
        bytes32 inputToken,
        bytes32 outputToken,
        uint256 inputAmount,
        uint256 outputAmount,
        uint256 destinationChainId,
        bytes32 exclusiveRelayer,
        uint32 quoteTimestamp,
        uint32 fillDeadline,
        uint32 exclusivityParameter,
        bytes calldata message
    ) external payable;
}

/// Isolated Base Sepolia -> Arbitrum Sepolia research canary; pulls only the operator's approved test USDC.
contract TestnetTreasury {
    using SafeERC20 for IERC20;
    uint256 public constant DESTINATION_CHAIN = 421614;
    uint32 public constant DESTINATION_DOMAIN = 3;
    uint256 public constant TOTAL_BUDGET = 5_000_000; // five test USDC, lifetime cap
    uint256 public constant TRANSFER_LIMIT = 1_000_000;
    address public immutable operator;
    address public immutable receiver;
    IERC20 public immutable usdc;
    address public immutable outputUsdc;
    address public immutable messenger;
    address public immutable spoke;
    uint256 public spent;
    mapping(bytes32 operation => bool) public initiated;

    event Initiated(bytes32 indexed operation, address indexed provider, uint256 amount, uint256 minimumReceived);
    error InvalidTransfer();

    constructor(
        address owner,
        address recipient,
        IERC20 token,
        address destinationToken,
        address circle,
        address across
    ) {
        if (
            block.chainid != 84532 || owner == address(0) || recipient == address(0) || destinationToken == address(0)
                || address(token).code.length == 0 || circle.code.length == 0 || across.code.length == 0
                || circle == across
        ) revert InvalidTransfer();
        operator = owner;
        receiver = recipient;
        usdc = token;
        outputUsdc = destinationToken;
        messenger = circle;
        spoke = across;
    }

    function burn(bytes32 operation, uint256 amount, uint256 maxFee) external {
        if (maxFee >= amount) revert InvalidTransfer();
        uint256 priorBalance = _fund(operation, messenger, amount);
        ITokenMessengerV2(messenger)
            .depositForBurn(amount, DESTINATION_DOMAIN, _word(receiver), address(usdc), 0, maxFee, 2000);
        _finish(operation, messenger, priorBalance, amount, amount - maxFee);
    }

    function deposit(bytes32 operation, uint256 amount, uint256 output, uint32 quoteTime, uint32 deadline) external {
        _deposit(operation, amount, output, quoteTime, deadline, address(0), 0);
    }

    function depositQuoted(
        bytes32 operation,
        uint256 amount,
        uint256 output,
        uint32 quoteTime,
        uint32 deadline,
        address relayer,
        uint32 exclusivityDeadline
    ) external {
        _deposit(operation, amount, output, quoteTime, deadline, relayer, exclusivityDeadline);
    }

    function _deposit(
        bytes32 operation,
        uint256 amount,
        uint256 output,
        uint32 quoteTime,
        uint32 deadline,
        address relayer,
        uint32 exclusivityDeadline
    ) private {
        if (
            output == 0 || quoteTime > block.timestamp || block.timestamp - quoteTime > 5 minutes
                || deadline <= block.timestamp || deadline > block.timestamp + 6 hours
                || (relayer == address(0) && exclusivityDeadline != 0)
                || (relayer != address(0) && (exclusivityDeadline <= block.timestamp || exclusivityDeadline > deadline))
        ) revert InvalidTransfer();
        uint256 priorBalance = _fund(operation, spoke, amount);
        IAcrossSpoke(spoke)
            .deposit(
                _word(operator),
                _word(receiver),
                _word(address(usdc)),
                _word(outputUsdc),
                amount,
                output,
                DESTINATION_CHAIN,
                _word(relayer),
                quoteTime,
                deadline,
                exclusivityDeadline,
                ""
            );
        _finish(operation, spoke, priorBalance, amount, output);
    }

    function _fund(bytes32 operation, address provider, uint256 amount) private returns (uint256 balance) {
        if (
            msg.sender != operator || operation == 0 || initiated[operation] || amount == 0 || amount > TRANSFER_LIMIT
                || spent + amount > TOTAL_BUDGET
        ) revert InvalidTransfer();
        initiated[operation] = true;
        spent += amount;
        balance = usdc.balanceOf(address(this));
        usdc.safeTransferFrom(operator, address(this), amount);
        if (usdc.balanceOf(address(this)) != balance + amount) revert InvalidTransfer();
        usdc.forceApprove(provider, amount);
    }

    function _finish(bytes32 operation, address provider, uint256 priorBalance, uint256 amount, uint256 minimum)
        private
    {
        usdc.forceApprove(provider, 0);
        if (usdc.balanceOf(address(this)) != priorBalance) revert InvalidTransfer();
        emit Initiated(operation, provider, amount, minimum);
    }

    function _word(address account) private pure returns (bytes32) {
        return bytes32(uint256(uint160(account)));
    }
}
