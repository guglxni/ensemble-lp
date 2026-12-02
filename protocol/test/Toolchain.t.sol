// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";

/// @notice Proves the local harness compiles and executes the exact pinned v4 source.
/// @dev This is toolchain evidence only, not an EnsembleLP hook or product integration.
contract ToolchainTest is Test {
    function test_afterSwapPermissionMatchesPinnedCore() public pure {
        assertEq(Hooks.AFTER_SWAP_FLAG, uint160(1) << 6);
    }

    function test_pinnedPoolManagerDeploys() public {
        PoolManager manager = new PoolManager(address(this));
        assertGt(address(manager).code.length, 0);
        assertEq(manager.owner(), address(this));
    }
}
