// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {console} from "forge-std/console.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {EnsemblePublicSwapRouter} from "../src/periphery/EnsemblePublicSwapRouter.sol";

/// @notice Deploys the hook-agnostic public swap router against a canonical Uniswap v4 PoolManager.
/// @dev Testnet demo helper. Reads `LIVE_MANAGER` and `LIVE_OWNER` (the broadcaster) from the environment.
contract DeployPublicSwapRouter is Script {
    function deploy() external {
        IPoolManager manager = IPoolManager(vm.envAddress("LIVE_MANAGER"));
        require(address(manager).code.length != 0, "manager has no code");
        vm.startBroadcast(vm.envAddress("LIVE_OWNER"));
        EnsemblePublicSwapRouter router = new EnsemblePublicSwapRouter(manager);
        vm.stopBroadcast();
        console.log("LIVE_CHAIN_ID", block.chainid);
        console.log("LIVE_PUBLIC_ROUTER", address(router));
    }
}
