// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IHooks} from "v4-core/src/interfaces/IHooks.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {SwapParams} from "v4-core/src/types/PoolOperation.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {EpochConfig, EpochState, Phase} from "../../src/types/EnsembleTypes.sol";
import {TestSwapRouter, V4HarnessBase} from "./V4HarnessBase.t.sol";
import {Vm} from "forge-std/Vm.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {Currency} from "v4-core/src/types/Currency.sol";

contract IncompleteObservationHook is EnsembleHook {
    constructor(
        IPoolManager manager_,
        address router_,
        EnsembleScoring scoring_,
        Currency currency0_,
        Currency currency1_,
        uint24 fee_,
        int24 tickSpacing_,
        address owner_,
        address[] memory curators,
        uint256[] memory weights
    )
        EnsembleHook(manager_, router_, scoring_, currency0_, currency1_, fee_, tickSpacing_, owner_, curators, weights)
    {}

    function requestCloseWithoutFlush() external {
        _requestClose();
    }
}

contract OccupancyLifecycleTest is V4HarnessBase {
    function test_closeAndFinalizeRemainSingleShotOnRealHook() public {
        _applyDefaultCenter();
        vm.warp(1140);
        hook.requestClose();
        bytes32 closing = keccak256(abi.encode(hook.getState()));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.ACTIVE, Phase.CLOSING)
        );
        hook.requestClose();
        assertEq(keccak256(abi.encode(hook.getState())), closing);

        vm.warp(1170);
        hook.finalizeManual();
        bytes32 finalized = keccak256(abi.encode(hook.getState()));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.CLOSING, Phase.FINALIZED)
        );
        hook.finalizeManual();
        assertEq(keccak256(abi.encode(hook.getState())), finalized);
    }

    function test_afterSwapRejectsTimestampRegressionWithoutMutation() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);
        vm.warp(1050);
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        bytes32 before = keccak256(abi.encode(hook.getState()));
        PoolKey memory key = hook.poolKey();
        SwapParams memory params =
            SwapParams({zeroForOne: true, amountSpecified: -1, sqrtPriceLimitX96: TickMath.MIN_SQRT_PRICE + 1});
        vm.warp(1049);
        vm.prank(address(manager));
        vm.expectRevert(EnsembleHook.ObservationTimestampRegression.selector);
        hook.afterSwap(address(swapRouter), key, params, BalanceDelta.wrap(0), "");
        assertEq(keccak256(abi.encode(hook.getState())), before);
    }

    function test_finalizeRejectsIncompleteInitializedObservation() public {
        IncompleteObservationHook incomplete = _deployIncompleteObservationHook();
        _applyDefaultCenter();
        vm.warp(1140);
        incomplete.requestCloseWithoutFlush();
        assertEq(hook.getState().lastObservedAt, 1040);
        vm.warp(1170);
        vm.expectRevert(EnsembleHook.ObservationIncomplete.selector);
        hook.finalizeManual();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.CLOSING));
    }

    function _deployIncompleteObservationHook() internal returns (IncompleteObservationHook deployed) {
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes memory initCode = abi.encodePacked(
            type(IncompleteObservationHook).creationCode,
            abi.encode(
                IPoolManager(address(manager)),
                address(router),
                scoring,
                currency0,
                currency1,
                FEE,
                TICK_SPACING,
                OWNER,
                curators,
                weights
            )
        );
        (bytes32 salt, address predicted) = _mineHookAddress(initCode);
        deployed = new IncompleteObservationHook{salt: salt}(
            IPoolManager(address(manager)),
            address(router),
            scoring,
            currency0,
            currency1,
            FEE,
            TICK_SPACING,
            OWNER,
            curators,
            weights
        );
        assertEq(address(deployed), predicted);
        vm.prank(OWNER);
        router.setHook(address(deployed));
        hook = deployed;
    }

    function test_closeEmitsPreciseObservationFlushedEvidence() public {
        _applyDefaultCenter();
        vm.warp(1140);
        vm.expectEmit(true, true, false, true, address(hook));
        emit EnsembleHook.ObservationFlushed(hook.poolId(), 1, 1040, 1140, OPENING_TICK, 2, 100, 100);
        hook.requestClose();
    }

    function test_postCloseSwapsAreNoOpsInClosingAndFinalized() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e22);
        token1.mint(address(swapRouter), 1e22);
        vm.warp(1140);
        hook.requestClose();
        bytes32 closingState = keccak256(abi.encode(hook.getState()));

        vm.warp(1150);
        vm.recordLogs();
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        assertEq(_swapObservedCount(vm.getRecordedLogs()), 0);
        assertEq(keccak256(abi.encode(hook.getState())), closingState);

        vm.warp(1170);
        hook.finalizeManual();
        bytes32 finalizedState = keccak256(abi.encode(hook.getState()));
        vm.warp(1180);
        vm.recordLogs();
        swapRouter.swapExactInput(hook.poolKey(), false, 2e18);
        assertEq(_swapObservedCount(vm.getRecordedLogs()), 0);
        assertEq(keccak256(abi.encode(hook.getState())), finalizedState);
    }

    function test_swapAtOrAfterEndFlushesOnceWithoutAdvancingObservation() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);

        vm.warp(1140);
        vm.recordLogs();
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        assertEq(_swapObservedCount(vm.getRecordedLogs()), 0, "late swap must not emit a current-tick observation");
        EpochState memory late = hook.getState();
        assertEq(late.lastObservedAt, 1140);
        assertEq(late.lastTick, OPENING_TICK);
        assertEq(late.observationSwapCount, 0);
        assertEq(late.elapsedSeconds[2], 100);
        assertEq(_elapsedSum(late), 100);

        SwapParams memory params =
            SwapParams({zeroForOne: true, amountSpecified: -1, sqrtPriceLimitX96: TickMath.MIN_SQRT_PRICE + 1});
        vm.warp(1141);
        PoolKey memory key = hook.poolKey();
        vm.prank(address(manager));
        (bytes4 selector, int128 delta) =
            hook.afterSwap(address(swapRouter), key, params, BalanceDelta.wrap(0), hex"deadbeef");
        assertEq(selector, IHooks.afterSwap.selector);
        assertEq(delta, 0);
        assertEq(keccak256(abi.encode(hook.getState())), keccak256(abi.encode(late)));

        hook.requestClose();
        EpochState memory closed = hook.getState();
        assertEq(uint256(closed.phase), uint256(Phase.CLOSING));
        assertEq(closed.lastObservedAt, late.lastObservedAt);
        assertEq(closed.lastTick, late.lastTick);
        assertEq(closed.observationSwapCount, late.observationSwapCount);
        assertEq(keccak256(abi.encode(closed.elapsedSeconds)), keccak256(abi.encode(late.elapsedSeconds)));
    }

    function _swapObservedCount(Vm.Log[] memory logs) internal view returns (uint256 count) {
        bytes32 expectedTopic = keccak256("SwapObserved(bytes32,uint64,int24,int24,address)");
        for (uint256 i; i < logs.length; ++i) {
            if (logs[i].emitter == address(hook) && logs[i].topics[0] == expectedTopic) ++count;
        }
    }

    function test_sameTimestampSwapsAddZeroAndFinalTickOwnsTail() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e22);
        token1.mint(address(swapRouter), 1e22);
        PoolKey memory key = hook.poolKey();

        vm.warp(1050);
        swapRouter.swapExactInput(key, true, -1e18);
        swapRouter.swapExactInput(key, false, 2e18);
        (, int24 finalTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        EpochState memory afterSwaps = hook.getState();
        assertEq(afterSwaps.lastObservedAt, 1050);
        assertEq(afterSwaps.lastTick, finalTick);
        assertEq(afterSwaps.observationSwapCount, 2);
        assertEq(afterSwaps.elapsedSeconds[0], 0);
        assertEq(afterSwaps.elapsedSeconds[2], 10);
        assertEq(afterSwaps.elapsedSeconds[4], 0);

        vm.warp(1140);
        hook.requestClose();
        EpochState memory closed = hook.getState();
        assertEq(closed.elapsedSeconds[0], 0);
        assertEq(closed.elapsedSeconds[2], 10);
        assertEq(closed.elapsedSeconds[4], 90);
        assertEq(closed.observationSwapCount, 2);
        assertEq(_elapsedSum(closed), 100);
    }

    function test_realSwapsAccruePreSwapIntervalsAcrossFarTails() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e22);
        token1.mint(address(swapRouter), 1e22);
        PoolKey memory key = hook.poolKey();

        vm.warp(1050);
        vm.recordLogs();
        swapRouter.swapExactInput(key, true, -1e18);
        (int24 firstPrevious, int24 firstCurrent) = _onlySwapObserved(vm.getRecordedLogs());
        (, int24 actualAfterFirst,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertEq(firstPrevious, OPENING_TICK);
        assertEq(firstCurrent, actualAfterFirst);
        assertLt(actualAfterFirst, -480, "first swap must reach far-below tail");

        vm.warp(1070);
        vm.recordLogs();
        swapRouter.swapExactInput(key, false, 2e18);
        (int24 secondPrevious, int24 secondCurrent) = _onlySwapObserved(vm.getRecordedLogs());
        (, int24 actualAfterSecond,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertEq(secondPrevious, actualAfterFirst);
        assertEq(secondCurrent, actualAfterSecond);
        assertGt(actualAfterSecond, 240, "second swap must reach far-above tail");

        vm.warp(1140);
        hook.requestClose();
        EpochState memory state = hook.getState();
        assertEq(state.elapsedSeconds[0], 20);
        assertEq(state.elapsedSeconds[1], 0);
        assertEq(state.elapsedSeconds[2], 10);
        assertEq(state.elapsedSeconds[3], 0);
        assertEq(state.elapsedSeconds[4], 70);
        assertEq(state.lastObservedAt, 1140);
        assertEq(state.lastTick, actualAfterSecond);
        assertEq(state.observationSwapCount, 2);
        assertEq(_elapsedSum(state), 100);
    }

    function _onlySwapObserved(Vm.Log[] memory logs) internal view returns (int24 previousTick, int24 currentTick) {
        bytes32 expectedTopic = keccak256("SwapObserved(bytes32,uint64,int24,int24,address)");
        uint256 count;
        for (uint256 i; i < logs.length; ++i) {
            if (logs[i].emitter == address(hook) && logs[i].topics[0] == expectedTopic) {
                ++count;
                (previousTick, currentTick,) = abi.decode(logs[i].data, (int24, int24, address));
            }
        }
        assertEq(count, 1);
    }

    function test_noSwapCloseFlushesEntireWindowToStartingCenterBin() public {
        _applyDefaultCenter();
        vm.warp(1140);
        hook.requestClose();

        EpochState memory state = hook.getState();
        assertEq(uint256(state.phase), uint256(Phase.CLOSING));
        assertEq(state.lastObservedAt, 1140);
        assertEq(state.lastTick, OPENING_TICK);
        assertEq(state.observationSwapCount, 0);
        assertEq(state.elapsedSeconds[0], 0);
        assertEq(state.elapsedSeconds[1], 0);
        assertEq(state.elapsedSeconds[2], 100);
        assertEq(state.elapsedSeconds[3], 0);
        assertEq(state.elapsedSeconds[4], 0);
        assertEq(_elapsedSum(state), state.observationEndsAt - state.observationStartedAt);
    }

    function _elapsedSum(EpochState memory state) internal pure returns (uint64 sum) {
        for (uint256 i; i < 5; ++i) {
            sum += state.elapsedSeconds[i];
        }
    }

    function test_openEpochRejectsInvalidFullGridBeforeCommit() public {
        _deployHook();
        int24 nearEdgeTick = -887100;
        vm.prank(OWNER);
        hook.initializePool(TickMath.getSqrtPriceAtTick(nearEdgeTick));
        EpochConfig memory config = _config();
        config.centralHalfWidth = 60;
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), nearEdgeTick, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        hook.openEpoch(config, int24(999), gridHash);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.IDLE));
    }
}
