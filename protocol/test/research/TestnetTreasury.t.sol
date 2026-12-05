// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {ResearchRevenue} from "../../src/research/ResearchRevenue.sol";
import {Test} from "forge-std/Test.sol";
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {TestnetTreasury, IAcrossSpoke, ITokenMessengerV2} from "../../src/research/TestnetTreasury.sol";

contract MockUSDC is ERC20 {
    constructor() ERC20("Test USDC", "TUSDC") {
        _mint(msg.sender, 10e6);
    }
}

contract ResearchRails is IAcrossSpoke, ITokenMessengerV2 {
    bytes32 public lastRelayer;
    uint32 public lastExclusivity;

    function depositForBurn(
        uint256 amount,
        uint32 domain,
        bytes32 recipient,
        address token,
        bytes32 caller,
        uint256 fee,
        uint32 finality
    ) external {
        require(domain == 3 && recipient == bytes32(uint256(7)) && caller == 0 && fee == 0 && finality == 2000);
        MockUSDC(token).transferFrom(msg.sender, address(this), amount);
    }

    function deposit(
        bytes32 depositor,
        bytes32 receiver,
        bytes32 token,
        bytes32 outputToken,
        uint256 amount,
        uint256 output,
        uint256 destination,
        bytes32 relayer,
        uint32 quoteTime,
        uint32 deadline,
        uint32 exclusive,
        bytes calldata message
    ) external payable {
        require(depositor != 0 && receiver == bytes32(uint256(7)) && outputToken == bytes32(uint256(8)));
        require(
            destination == 421614 && quoteTime == block.timestamp && deadline > block.timestamp && message.length == 0
                && output == amount
        );
        lastRelayer = relayer;
        lastExclusivity = exclusive;
        MockUSDC(address(uint160(uint256(token)))).transferFrom(msg.sender, address(this), amount);
    }
}

contract TestnetTreasuryTest is Test {
    function testQuotedDepositPreservesExclusiveTerms() public {
        vm.chainId(84532);
        vm.warp(1_800_000_000);
        MockUSDC coin = new MockUSDC();
        ResearchRails across = new ResearchRails();
        TestnetTreasury treasury = new TestnetTreasury(
            address(this), address(7), coin, address(8), address(new ResearchRails()), address(across)
        );
        coin.approve(address(treasury), 1e6);
        bytes32 op = bytes32(uint256(1));
        address relayer = address(42);
        uint32 nowTime = uint32(block.timestamp);
        vm.expectRevert(TestnetTreasury.InvalidTransfer.selector);
        treasury.depositQuoted(op, 1e6, 1e6, nowTime, nowTime + 60, relayer, nowTime + 61);
        assertFalse(treasury.initiated(op));
        treasury.depositQuoted(op, 1e6, 1e6, nowTime, nowTime + 60, relayer, nowTime + 30);
        assertEq(across.lastRelayer(), bytes32(uint256(uint160(relayer))));
        assertEq(across.lastExclusivity(), nowTime + 30);
    }

    function testBothRailsShareOperationIDsAndBudget() public {
        vm.chainId(84532);
        MockUSDC coin = new MockUSDC();
        ResearchRails circle = new ResearchRails();
        ResearchRails across = new ResearchRails();
        TestnetTreasury treasury =
            new TestnetTreasury(address(this), address(7), coin, address(8), address(circle), address(across));
        coin.approve(address(treasury), 6e6);
        treasury.burn(bytes32(uint256(1)), 1e6, 0);
        vm.expectRevert();
        treasury.deposit(bytes32(uint256(1)), 1e6, 1e6, uint32(block.timestamp), uint32(block.timestamp + 60));
        for (uint256 i = 2; i <= 5; ++i) {
            treasury.deposit(bytes32(i), 1e6, 1e6, uint32(block.timestamp), uint32(block.timestamp + 60));
        }
        vm.expectRevert();
        treasury.burn(bytes32(uint256(6)), 1e6, 0);
        assertEq(coin.balanceOf(address(circle)), 1e6);
        assertEq(coin.balanceOf(address(across)), 4e6);
        assertEq(coin.balanceOf(address(treasury)), 0);
        assertEq(coin.allowance(address(treasury), address(across)), 0);
        assertEq(treasury.spent(), 5e6);
    }

    function testPermissionlessForwardPaysOnlyConfiguredBudget() public {
        vm.chainId(84532);
        MockUSDC coin = new MockUSDC();
        address payable budget = payable(address(123));
        ResearchRevenue receiver = new ResearchRevenue(budget, coin);
        coin.transfer(address(receiver), 200);
        vm.deal(address(receiver), 10);
        vm.startPrank(address(999));
        receiver.forwardToken();
        receiver.forwardNative();
        vm.stopPrank();
        assertEq(coin.balanceOf(budget), 200);
        assertEq(budget.balance, 10);
        assertEq(receiver.nativeForwarded(), 10);
        assertEq(receiver.tokenForwarded(), 200);
    }

    function testProviderFailureRollsBack() public {
        vm.chainId(84532);
        MockUSDC coin = new MockUSDC();
        TestnetTreasury treasury = new TestnetTreasury(
            address(this), address(7), coin, address(8), address(new ResearchRails()), address(new ResearchRails())
        );
        coin.approve(address(treasury), 1e6);
        bytes32 op = bytes32(uint256(1));
        vm.expectRevert();
        treasury.burn(op, 1e6, 1);
        assertFalse(treasury.initiated(op));
        assertEq(treasury.spent(), 0);
        assertEq(coin.balanceOf(address(this)), 10e6);
    }
}
