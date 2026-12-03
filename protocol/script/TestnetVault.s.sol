// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {console} from "forge-std/console.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {EnsembleHook} from "../src/EnsembleHook.sol";
import {EnsembleRouter} from "../src/EnsembleRouter.sol";
import {EnsembleVault} from "../src/EnsembleVault.sol";
import {Phase, PlannedPosition} from "../src/types/EnsembleTypes.sol";
import {ExitInventoryKind} from "../src/types/DirectExitTypes.sol";
import {CommonMark, VaultExitRequest} from "../src/types/VaultTypes.sol";

/// @notice Cash-only Vault deposit, partial exit, and full exit against an existing testnet hook.
/// @dev Each state-changing stage is its own call so a public node can estimate gas after the previous transaction
///      has been mined. `tools/testnet_live` does not call this script. `run()` reverts so a bare `forge script`
///      broadcast has no transaction to send. The hook must be IDLE, with no live center or five-range inventory,
///      and the router must hold no token0 or token1 before the opening deposit. Marks are the fixed demo prices
///      of 1.0, not an oracle. Tokens must be the lane's mintable mocks.
contract TestnetVault is Script {
    uint256 internal constant DEMO_AMOUNT = 100e18;

    function run() external pure {
        revert("call deployVault, setVault, fundDeposit, deposit, exitPartial, or exitFull");
    }

    function deployVault() external returns (address deployed) {
        address owner = vm.envAddress("LIVE_OWNER");
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LIVE_ROUTER"));
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        uint8 quoteDecimals = uint8(vm.envOr("LIVE_VAULT_QUOTE_DECIMALS", uint256(18)));

        vm.startBroadcast(owner);
        EnsembleVault vault = new EnsembleVault(router, hook, quoteDecimals);
        vm.stopBroadcast();

        console.log("LIVE_VAULT", address(vault));
        return address(vault);
    }

    function setVault() external {
        address owner = vm.envAddress("LIVE_OWNER");
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LIVE_ROUTER"));
        EnsembleVault vault = EnsembleVault(vm.envAddress("LIVE_VAULT"));

        vm.startBroadcast(owner);
        router.setVault(address(vault));
        vm.stopBroadcast();
    }

    function fundDeposit() external {
        address owner = vm.envAddress("LIVE_OWNER");
        EnsembleVault vault = EnsembleVault(vm.envAddress("LIVE_VAULT"));
        uint256 amount0 = vm.envOr("LIVE_VAULT_AMOUNT0", DEMO_AMOUNT);
        uint256 amount1 = vm.envOr("LIVE_VAULT_AMOUNT1", DEMO_AMOUNT);
        require(amount0 > 0 && amount1 > 0, "deposit amounts");

        vm.startBroadcast(owner);
        MockERC20(vault.token0()).mint(owner, amount0);
        MockERC20(vault.token1()).mint(owner, amount1);
        MockERC20(vault.token0()).approve(address(vault), amount0);
        MockERC20(vault.token1()).approve(address(vault), amount1);
        vm.stopBroadcast();
    }

    function deposit() external {
        address owner = vm.envAddress("LIVE_OWNER");
        EnsembleVault vault = EnsembleVault(vm.envAddress("LIVE_VAULT"));
        EnsembleHook hook = vault.hook();
        uint256 amount0 = vm.envOr("LIVE_VAULT_AMOUNT0", DEMO_AMOUNT);
        uint256 amount1 = vm.envOr("LIVE_VAULT_AMOUNT1", DEMO_AMOUNT);
        uint256 minShares = vm.envOr("LIVE_VAULT_MIN_SHARES", uint256(0));
        require(vault.totalSupply() == 0, "opening deposit only");
        require(hook.getState().phase == Phase.IDLE, "hook not idle");
        require(hook.centerPosition(hook.getState().epoch).liquidity == 0, "center inventory");
        require(!vault.router().fiveRangeAllocationActive(hook.getState().epoch), "five-range inventory");
        require(MockERC20(vault.token0()).balanceOf(address(vault.router())) == 0, "router token0");
        require(MockERC20(vault.token1()).balanceOf(address(vault.router())) == 0, "router token1");

        CommonMark memory mark = _demoMark(vault.quoteDecimals());
        vm.startBroadcast(owner);
        vault.deposit(amount0, amount1, minShares, mark);
        vm.stopBroadcast();
        console.log("LIVE_VAULT_SUPPLY", vault.totalSupply());
    }

    function exitPartial() external {
        _exit(false);
    }

    function exitFull() external {
        _exit(true);
    }

    function _exit(bool full) internal {
        address owner = vm.envAddress("LIVE_OWNER");
        EnsembleVault vault = EnsembleVault(vm.envAddress("LIVE_VAULT"));
        uint256 supply = vault.totalSupply();
        uint256 balance = vault.balanceOf(owner);
        uint256 burn = full ? balance : vm.envOr("LIVE_VAULT_PARTIAL_SHARES", balance / 2);
        require(supply > 0 && balance > 0, "no shares");
        if (full) {
            require(burn == supply, "full exit requires the whole supply");
        } else {
            require(burn > 0 && burn < supply && burn <= balance, "partial burn");
        }

        VaultExitRequest memory request;
        request.shareOwner = owner;
        request.sharesBurned = burn;
        request.expectedTotalSupply = supply;
        request.expectedNonce = vault.nextExitNonce(owner);
        request.epoch = vault.hook().getState().epoch;
        request.inventoryKind = ExitInventoryKind.NONE;
        request.positions = new PlannedPosition[](0);
        request.expectedInventoryHash = bytes32(0);
        request.expectedSupportHash = vault.exitSupportHash();
        request.recipient = owner;

        vm.startBroadcast(owner);
        vault.exit(request);
        vm.stopBroadcast();
        console.log("LIVE_VAULT_SUPPLY", vault.totalSupply());
    }

    function _demoMark(uint8 quoteDecimals) internal view returns (CommonMark memory mark) {
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = quoteDecimals;
        mark.sourceIdentity = keccak256("ensemblelp.testnet.vault.owner-mark.v1");
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 1 hours;
    }
}
