// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Vm} from "forge-std/Vm.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {EnsemblePublicSwapRouter} from "../../src/periphery/EnsemblePublicSwapRouter.sol";
import {EpochState, Phase} from "../../src/types/EnsembleTypes.sol";
import {V4HarnessBase} from "./V4HarnessBase.t.sol";

/// @notice The public swap router against the real EnsembleHook on a real PoolManager.
contract PublicSwapRouterHookTest is V4HarnessBase {
    EnsemblePublicSwapRouter internal publicRouter;
    address internal constant TRADER = address(0x3001);
    address internal constant RECIPIENT = address(0x3002);
    uint256 internal constant LIQUIDITY = 1e21;

    event SwapExecuted(
        bytes32 indexed poolId,
        address indexed sender,
        address indexed recipient,
        bool zeroForOne,
        uint256 amountIn,
        uint256 amountOut
    );
    event SwapObserved(
        bytes32 indexed poolId, uint64 indexed epoch, int24 previousTick, int24 currentTick, address sender
    );
    event ObservationFlushed(
        bytes32 indexed poolId,
        uint64 indexed epoch,
        uint64 from,
        uint64 to,
        int24 priorTick,
        uint8 bin,
        uint64 elapsed,
        uint64 binTotalElapsed
    );

    function setUp() public override {
        super.setUp();
        publicRouter = new EnsemblePublicSwapRouter(IPoolManager(address(manager)));
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e24);
        token1.mint(address(router), 1e24);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(uint128(LIQUIDITY), type(uint256).max, type(uint256).max);
        token0.mint(TRADER, 100e18);
        token1.mint(TRADER, 100e18);
        vm.startPrank(TRADER);
        token0.approve(address(publicRouter), type(uint256).max);
        token1.approve(address(publicRouter), type(uint256).max);
        vm.stopPrank();
    }

    function _swap(bool zeroForOne, uint256 amountIn, uint256 minOut) internal returns (uint256) {
        PoolKey memory key = hook.poolKey();
        vm.prank(TRADER);
        return publicRouter.swapExactInput(key, zeroForOne, amountIn, minOut, RECIPIENT, block.timestamp + 60);
    }

    function _routerBalances() internal view returns (uint256, uint256) {
        return (token0.balanceOf(address(publicRouter)), token1.balanceOf(address(publicRouter)));
    }

    function test_immutableManagerAndSmallRuntime() public view {
        assertEq(address(publicRouter.manager()), address(manager));
        assertLt(address(publicRouter).code.length, 6000, "runtime size");
    }

    function test_zeroForOneHappyPath() public {
        uint256 traderBefore = token0.balanceOf(TRADER);
        uint256 managerBefore = token0.balanceOf(address(manager));
        uint256 out = _swap(true, 1e18, 1);
        assertGt(out, 0);
        assertEq(token0.balanceOf(TRADER), traderBefore - 1e18, "payer charged exactly amountIn");
        assertEq(token1.balanceOf(RECIPIENT), out, "recipient receives amountOut");
        assertEq(token0.balanceOf(address(manager)), managerBefore + 1e18, "manager receives input");
        (uint256 b0, uint256 b1) = _routerBalances();
        assertEq(b0, 0);
        assertEq(b1, 0);
        // price for a zeroForOne swap near tick -120 stays close to 1:1 with fee 0.3%.
        assertLt(out, 1e18);
        assertGt(out, 0.98e18);
    }

    function test_oneForZeroHappyPath() public {
        uint256 traderBefore = token1.balanceOf(TRADER);
        uint256 out = _swap(false, 2e18, 1);
        assertGt(out, 0);
        assertEq(token1.balanceOf(TRADER), traderBefore - 2e18);
        assertEq(token0.balanceOf(RECIPIENT), out);
        (uint256 b0, uint256 b1) = _routerBalances();
        assertEq(b0 + b1, 0);
    }

    function test_emitsSwapExecutedAndHookObservesTheSwapWithRouterAsSender() public {
        vm.warp(1070);
        vm.recordLogs();
        uint256 out = _swap(true, 1e18, 0);
        Vm.Log[] memory logs = vm.getRecordedLogs();
        bool observed;
        bool executed;
        for (uint256 i; i < logs.length; ++i) {
            if (logs[i].emitter == address(hook) && logs[i].topics[0] == SwapObserved.selector) {
                (, int24 currentTick, address sender) = abi.decode(logs[i].data, (int24, int24, address));
                assertEq(sender, address(publicRouter));
                assertLt(currentTick, OPENING_TICK, "zeroForOne moves the tick down");
                observed = true;
            }
            if (logs[i].emitter == address(publicRouter) && logs[i].topics[0] == SwapExecuted.selector) {
                (bool zeroForOne, uint256 amountIn, uint256 amountOut) =
                    abi.decode(logs[i].data, (bool, uint256, uint256));
                assertTrue(zeroForOne);
                assertEq(amountIn, 1e18);
                assertEq(amountOut, out);
                assertEq(address(uint160(uint256(logs[i].topics[2]))), TRADER);
                assertEq(address(uint160(uint256(logs[i].topics[3]))), RECIPIENT);
                executed = true;
            }
        }
        assertTrue(observed, "SwapObserved");
        assertTrue(executed, "SwapExecuted");
    }

    function test_occupancyAdvancesAndSwapCountIncrementsPerSwap() public {
        EpochState memory before = hook.getState();
        assertEq(before.observationSwapCount, 0);
        assertEq(uint256(before.phase), uint256(Phase.ACTIVE));
        assertEq(before.lastObservedAt, 1040);

        vm.warp(1060);
        _swap(true, 1e18, 0);
        EpochState memory first = hook.getState();
        assertEq(first.observationSwapCount, 1);
        assertEq(first.lastObservedAt, 1060);
        assertEq(first.elapsedSeconds[2], 20, "20 s accrued in the opening (center) bin");

        vm.warp(1090);
        _swap(false, 1e18, 0);
        EpochState memory second = hook.getState();
        assertEq(second.observationSwapCount, 2);
        assertEq(second.lastObservedAt, 1090);
        uint64 total;
        for (uint256 i; i < 5; ++i) {
            total += second.elapsedSeconds[i];
        }
        assertEq(total, 50, "occupancy seconds equal elapsed observation time");
    }

    function test_swapsKeepWorkingAndAreNotCountedAfterObservationEnds() public {
        vm.warp(1139);
        _swap(true, 1e18, 0);
        assertEq(hook.getState().observationSwapCount, 1);
        vm.warp(1141);
        // Past observationEndsAt the hook flushes to the end and stops counting, but the pool still trades.
        uint256 out = _swap(false, 1e18, 0);
        assertGt(out, 0);
        assertEq(hook.getState().observationSwapCount, 1);
        assertEq(hook.getState().lastObservedAt, hook.getState().observationEndsAt);
    }

    function test_slippageRevertsAtExactlyOneWeiAboveTheQuote() public {
        PoolKey memory key = hook.poolKey();
        uint256 snapshot = vm.snapshotState();
        uint256 quote = _swap(true, 1e18, 0);
        vm.revertToState(snapshot);

        vm.prank(TRADER);
        vm.expectRevert(abi.encodeWithSelector(EnsemblePublicSwapRouter.InsufficientOutput.selector, quote, quote + 1));
        publicRouter.swapExactInput(key, true, 1e18, quote + 1, RECIPIENT, block.timestamp + 60);
        assertEq(token0.balanceOf(TRADER), 100e18, "nothing moved");
        assertEq(hook.getState().observationSwapCount, 0, "nothing observed");

        // The exact quote as the minimum succeeds.
        assertEq(_swap(true, 1e18, quote), quote);
    }

    function test_deadlineReverts() public {
        PoolKey memory key = hook.poolKey();
        vm.prank(TRADER);
        vm.expectRevert(abi.encodeWithSelector(EnsemblePublicSwapRouter.DeadlineExpired.selector, 1039, 1040));
        publicRouter.swapExactInput(key, true, 1e18, 0, RECIPIENT, 1039);
        // deadline == block.timestamp is still valid.
        vm.prank(TRADER);
        publicRouter.swapExactInput(key, true, 1e18, 0, RECIPIENT, 1040);
    }

    function test_zeroAmountAndBadRecipientRevert() public {
        PoolKey memory key = hook.poolKey();
        vm.startPrank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.ZeroAmount.selector);
        publicRouter.swapExactInput(key, true, 0, 0, RECIPIENT, block.timestamp);
        vm.expectRevert(EnsemblePublicSwapRouter.InvalidRecipient.selector);
        publicRouter.swapExactInput(key, true, 1e18, 0, address(0), block.timestamp);
        vm.expectRevert(EnsemblePublicSwapRouter.InvalidRecipient.selector);
        publicRouter.swapExactInput(key, true, 1e18, 0, address(publicRouter), block.timestamp);
        vm.expectRevert(EnsemblePublicSwapRouter.InvalidRecipient.selector);
        publicRouter.swapExactInput(key, true, 1e18, 0, address(manager), block.timestamp);
        vm.expectRevert(EnsemblePublicSwapRouter.AmountTooLarge.selector);
        publicRouter.swapExactInput(key, true, uint256(uint128(type(int128).max)) + 1, 0, RECIPIENT, block.timestamp);
        vm.stopPrank();
    }

    function test_nativeCurrencyIsRejected() public {
        PoolKey memory key = hook.poolKey();
        key.currency0 = Currency.wrap(address(0));
        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.NativeCurrencyUnsupported.selector);
        publicRouter.swapExactInput(key, true, 1e18, 0, RECIPIENT, block.timestamp);
    }

    function test_missingApprovalOrBalanceRevertsWithoutSideEffects() public {
        PoolKey memory key = hook.poolKey();
        address stranger = address(0x4001);
        token0.mint(stranger, 5e18);
        vm.prank(stranger);
        vm.expectRevert();
        publicRouter.swapExactInput(key, true, 1e18, 0, RECIPIENT, block.timestamp);
        assertEq(token0.balanceOf(stranger), 5e18);

        vm.startPrank(stranger);
        token0.approve(address(publicRouter), type(uint256).max);
        vm.expectRevert();
        publicRouter.swapExactInput(key, true, 6e18, 0, RECIPIENT, block.timestamp);
        vm.stopPrank();
        assertEq(token0.balanceOf(stranger), 5e18);
    }

    function test_inputBeyondAvailableLiquidityRevertsInsteadOfDrainingThePool() public {
        PoolKey memory key = hook.poolKey();
        token0.mint(TRADER, 1000e18);
        (, int24 tickBefore,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        vm.prank(TRADER);
        vm.expectRevert();
        publicRouter.swapExactInput(key, true, 900e18, 0, RECIPIENT, block.timestamp);
        (, int24 tickAfter,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertEq(tickAfter, tickBefore, "price untouched");
        assertEq(hook.getState().observationSwapCount, 0);
        (uint256 b0, uint256 b1) = _routerBalances();
        assertEq(b0 + b1, 0);
    }

    function test_unlockCallbackRejectsEveryoneButTheManager() public {
        bytes memory payload = abi.encode(hook.poolKey(), true, uint256(1e18), uint256(0), TRADER, RECIPIENT);

        vm.prank(address(0xBAD));
        vm.expectRevert(EnsemblePublicSwapRouter.NotPoolManager.selector);
        publicRouter.unlockCallback("");

        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.NotPoolManager.selector);
        publicRouter.unlockCallback(payload);

        // The manager itself cannot drive the callback without a committed in-flight payload either.
        vm.prank(address(manager));
        vm.expectRevert(EnsemblePublicSwapRouter.InvalidCallbackContext.selector);
        publicRouter.unlockCallback(payload);
    }

    function test_donatedBalanceIsNotConsumedOrLeaked() public {
        token0.mint(address(publicRouter), 7e18);
        token1.mint(address(publicRouter), 3e18);
        uint256 out = _swap(true, 1e18, 0);
        assertGt(out, 0);
        (uint256 b0, uint256 b1) = _routerBalances();
        assertEq(b0, 7e18, "donation untouched");
        assertEq(b1, 3e18, "donation untouched");
    }

    function test_poolKeepsTradingThroughClosingAndFinalizedWithoutCountingSwaps() public {
        vm.warp(1100);
        _swap(true, 1e18, 0);
        assertEq(hook.getState().observationSwapCount, 1);

        vm.warp(1140);
        hook.requestClose();
        assertEq(uint256(hook.getState().phase), uint256(Phase.CLOSING));
        assertGt(_swap(false, 1e18, 0), 0);
        assertEq(hook.getState().observationSwapCount, 1);

        vm.warp(1170);
        hook.finalizeManual();
        assertEq(uint256(hook.getState().phase), uint256(Phase.FINALIZED));
        assertGt(_swap(true, 1e18, 0), 0);
        assertEq(hook.getState().observationSwapCount, 1);
    }

    function testFuzz_exactInputConservesBalances(bool zeroForOne, uint256 amountIn, uint32 dt) public {
        amountIn = bound(amountIn, 1e6, 3e18);
        vm.warp(1040 + bound(dt, 0, 90));
        PoolKey memory key = hook.poolKey();
        uint256 traderIn = (zeroForOne ? token0 : token1).balanceOf(TRADER);
        uint256 managerIn = (zeroForOne ? token0 : token1).balanceOf(address(manager));
        uint256 managerOut = (zeroForOne ? token1 : token0).balanceOf(address(manager));
        uint256 recipientOut = (zeroForOne ? token1 : token0).balanceOf(RECIPIENT);
        uint64 swapsBefore = hook.getState().observationSwapCount;

        vm.prank(TRADER);
        uint256 out = publicRouter.swapExactInput(key, zeroForOne, amountIn, 0, RECIPIENT, block.timestamp);

        assertEq((zeroForOne ? token0 : token1).balanceOf(TRADER), traderIn - amountIn);
        assertEq((zeroForOne ? token0 : token1).balanceOf(address(manager)), managerIn + amountIn);
        assertEq((zeroForOne ? token1 : token0).balanceOf(address(manager)), managerOut - out);
        assertEq((zeroForOne ? token1 : token0).balanceOf(RECIPIENT), recipientOut + out);
        (uint256 b0, uint256 b1) = _routerBalances();
        assertEq(b0 + b1, 0);
        assertEq(hook.getState().observationSwapCount, swapsBefore + 1);
    }
}
