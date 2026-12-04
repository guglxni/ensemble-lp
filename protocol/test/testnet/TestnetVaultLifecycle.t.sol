// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {V4HarnessBase} from "../integration/V4HarnessBase.t.sol";
import {TestnetVault} from "../../script/TestnetVault.s.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {Phase} from "../../src/types/EnsembleTypes.sol";

/// @notice Fork-free exercise of the cash-only testnet vault stages.
/// @dev `vm.startBroadcast` inside the script is local to this test. There is no fork URL and no RPC broadcast.
contract TestnetVaultLifecycleTest is V4HarnessBase {
    TestnetVault internal stage;

    function setUp() public override {
        super.setUp();
        _deployHook();
        stage = new TestnetVault();
        vm.deal(OWNER, 100 ether);
        vm.setEnv("LIVE_OWNER", vm.toString(OWNER));
        vm.setEnv("LIVE_ROUTER", vm.toString(address(router)));
        vm.setEnv("LIVE_HOOK", vm.toString(address(hook)));
        vm.setEnv("LIVE_VAULT_AMOUNT0", vm.toString(uint256(100e18)));
        vm.setEnv("LIVE_VAULT_AMOUNT1", vm.toString(uint256(100e18)));
        vm.setEnv("LIVE_VAULT_MIN_SHARES", vm.toString(uint256(200e18)));
    }

    function test_defaultRunRevertsBeforeAStage() public {
        vm.expectRevert(
            abi.encodeWithSignature(
                "Error(string)", "call deployVault, setVault, fundDeposit, deposit, exitPartial, or exitFull"
            )
        );
        stage.run();
    }

    function test_cashOnlyDepositPartialExitAndFullExit() public {
        address deployed = stage.deployVault();
        vm.setEnv("LIVE_VAULT", vm.toString(deployed));
        stage.setVault();

        EnsembleVault vault = EnsembleVault(deployed);
        assertEq(router.vault(), deployed, "router vault");
        assertEq(uint8(hook.getState().phase), uint8(Phase.IDLE), "idle before deposit");

        stage.fundDeposit();
        assertEq(token0.balanceOf(OWNER), 100e18, "funded token0");
        assertEq(token1.balanceOf(OWNER), 100e18, "funded token1");

        stage.deposit();
        assertEq(vault.totalSupply(), 200e18, "opening shares");
        assertEq(vault.balanceOf(OWNER), 200e18, "owner shares");
        assertEq(token0.balanceOf(address(router)), 100e18, "router token0 after deposit");
        assertEq(token1.balanceOf(address(router)), 100e18, "router token1 after deposit");
        assertEq(token0.balanceOf(OWNER), 0, "owner token0 after deposit");
        assertEq(token1.balanceOf(OWNER), 0, "owner token1 after deposit");

        stage.exitPartial();
        assertEq(vault.totalSupply(), 100e18, "supply after partial exit");
        assertEq(vault.balanceOf(OWNER), 100e18, "shares after partial exit");
        assertEq(token0.balanceOf(OWNER), 50e18, "token0 after partial exit");
        assertEq(token1.balanceOf(OWNER), 50e18, "token1 after partial exit");
        assertEq(token0.balanceOf(address(router)), 50e18, "router token0 after partial exit");
        assertEq(token1.balanceOf(address(router)), 50e18, "router token1 after partial exit");
        assertEq(vault.nextExitNonce(OWNER), 1, "nonce after partial exit");

        stage.exitFull();
        assertEq(vault.totalSupply(), 0, "supply after full exit");
        assertEq(vault.balanceOf(OWNER), 0, "shares after full exit");
        assertEq(token0.balanceOf(OWNER), 100e18, "token0 restored");
        assertEq(token1.balanceOf(OWNER), 100e18, "token1 restored");
        assertEq(token0.balanceOf(address(router)), 0, "router token0 cleared");
        assertEq(token1.balanceOf(address(router)), 0, "router token1 cleared");
        assertEq(vault.nextExitNonce(OWNER), 2, "nonce after full exit");
        assertEq(uint8(hook.getState().phase), uint8(Phase.IDLE), "hook stays idle");
    }
}
