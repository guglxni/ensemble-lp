// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {console} from "forge-std/console.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {EnsembleHook} from "../src/EnsembleHook.sol";
import {EnsembleRouter} from "../src/EnsembleRouter.sol";
import {DirectPositionRegistry} from "../src/libraries/DirectPositionRegistry.sol";
import {EpochConfig, EpochState, AllocationPlan, PlannedPosition} from "../src/types/EnsembleTypes.sol";
import {FiveRangeRemovalReceipt} from "../src/types/AllocationExecutionTypes.sol";
import {TestnetDemo} from "./TestnetDemo.s.sol";

/// @notice Epoch-2 stages for the Reactive keeper testnet exercise (issue #6).
/// @dev Testnet only. Reuses every `TestnetDemo` stage (commit, reveal, lock, apply, swap, manual close/finalize).
///      Epoch 1 on an existing lane is already FINALIZED, so the owner resets it to IDLE and opens a new epoch at the
///      pool's *current* tick: `TestnetDemo.openEpoch` hard-codes the opening tick of the first lifecycle, which no
///      longer matches the pool after earlier swaps. The Reactive keeper itself is deployed with `forge create`
///      (adapter on the lane, Reactive contract on Lasna); nothing here touches either contract.
contract ReactiveTestnet is TestnetDemo {
    function resetEpochStage() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.resetEpoch();
        vm.stopBroadcast();
    }

    function openNextEpoch() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        IPoolManager manager = IPoolManager(vm.envAddress("LIVE_MANAGER"));
        (, int24 tick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), tick, config.tickSpacing, config.centralHalfWidth
        );
        vm.startBroadcast(_owner());
        hook.openEpoch(config, tick, gridHash);
        vm.stopBroadcast();
        console.log("LIVE_OPENING_TICK", tick);
    }

    /// @dev Removes the five positions of the epoch the hook is currently in (the reactive epoch), not epoch 1.
    function removeCurrentAllocation() external {
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LIVE_ROUTER"));
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        AllocationPlan memory plan = abi.decode(vm.envBytes("LIVE_PLAN"), (AllocationPlan));
        PlannedPosition[5] memory positions;
        for (uint256 i; i < 5; ++i) {
            positions[i] = plan.legs[i].position;
        }
        EpochState memory state = hook.getState();
        vm.startBroadcast(_owner());
        FiveRangeRemovalReceipt memory receipt = router.removeFiveRangeAllocation(state.epoch, positions, 0, 0);
        vm.stopBroadcast();
        console.log("LIVE_REMOVED0", receipt.taken0);
        console.log("LIVE_REMOVED1", receipt.taken1);
        for (uint256 i; i < 5; ++i) {
            require(receipt.legs[i].liquidityAfter == 0, "live inventory");
        }
    }
}
