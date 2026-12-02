// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Vm} from "forge-std/Vm.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {TestSwapRouter, V4HarnessBase} from "./V4HarnessBase.t.sol";
import {IHooks} from "v4-core/src/interfaces/IHooks.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {SqrtPriceMath} from "v4-core/src/libraries/SqrtPriceMath.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {ModifyLiquidityParams, SwapParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {
    EpochConfig,
    EpochState,
    Phase,
    PlannedPosition,
    DirectPositionAction,
    DirectPositionOperation,
    DirectPositionReceipt,
    POSITION_DOMAIN
} from "../../src/types/EnsembleTypes.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";

contract HookIdentityProbe {
    IPoolManager public immutable manager;
    address public immutable router;

    constructor(IPoolManager manager_, address router_) {
        manager = manager_;
        router = router_;
    }
}

contract NestedUnlockToken is MockERC20 {
    error NestedUnlockRejected();
    error NestedUnlockNotRejected();

    IPoolManager internal _manager;
    bool internal _armed;

    constructor() MockERC20("Synthetic Nested Unlock", "sNEST", 18) {}

    function arm(IPoolManager manager_) external {
        _manager = manager_;
        _armed = true;
    }

    function transfer(address to, uint256 amount) public override returns (bool) {
        if (_armed && to == address(_manager)) {
            _armed = false;
            (bool success, bytes memory result) =
                address(_manager).call(abi.encodeWithSelector(IPoolManager.unlock.selector, bytes("")));
            if (
                success || keccak256(result) != keccak256(abi.encodeWithSelector(IPoolManager.AlreadyUnlocked.selector))
            ) {
                revert NestedUnlockNotRejected();
            }
            revert NestedUnlockRejected();
        }
        return super.transfer(to, amount);
    }
}

contract UnderpayingToken is MockERC20 {
    constructor() MockERC20("Synthetic Underpaying", "sUNDER", 18) {}

    function transfer(address to, uint256 amount) public override returns (bool) {
        return super.transfer(to, amount - 1);
    }
}

contract DirectPositionLifecycleTest is V4HarnessBase {
    struct BalanceSnapshot {
        uint256 router0;
        uint256 router1;
        uint256 manager0;
        uint256 manager1;
    }

    function test_hookInitializesRealPoolAndOpensFromActualSlot0() public {
        _deployHook();

        Hooks.Permissions memory permissions = hook.getHookPermissions();
        assertFalse(permissions.beforeInitialize);
        assertFalse(permissions.afterInitialize);
        assertFalse(permissions.beforeAddLiquidity);
        assertFalse(permissions.afterAddLiquidity);
        assertFalse(permissions.beforeRemoveLiquidity);
        assertFalse(permissions.afterRemoveLiquidity);
        assertFalse(permissions.beforeSwap);
        assertTrue(permissions.afterSwap);
        assertFalse(permissions.beforeDonate);
        assertFalse(permissions.afterDonate);
        assertFalse(permissions.beforeSwapReturnDelta);
        assertFalse(permissions.afterSwapReturnDelta);
        assertFalse(permissions.afterAddLiquidityReturnDelta);
        assertFalse(permissions.afterRemoveLiquidityReturnDelta);

        PoolKey memory key = hook.poolKey();
        assertEq(Currency.unwrap(key.currency0), address(token0));
        assertEq(Currency.unwrap(key.currency1), address(token1));
        assertEq(key.fee, FEE);
        assertEq(key.tickSpacing, TICK_SPACING);
        assertEq(address(key.hooks), address(hook));
        assertEq(address(hook.manager()), address(manager));
        assertEq(hook.router(), address(router));
        assertEq(hook.poolId(), PoolId.unwrap(key.toId()));

        vm.startPrank(OWNER);
        int24 initializedTick = hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        assertEq(initializedTick, OPENING_TICK);
        (uint160 sqrtPriceX96, int24 actualTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertEq(sqrtPriceX96, TickMath.getSqrtPriceAtTick(OPENING_TICK));
        assertEq(actualTick, OPENING_TICK);

        EpochConfig memory config = _config();
        bytes32 expectedGrid = keccak256(
            abi.encode(
                keccak256("ENSEMBLELP_HOOK3_K1_CENTER_GRID_V1"),
                block.chainid,
                hook.poolId(),
                OPENING_TICK,
                TICK_SPACING,
                config.centralHalfWidth
            )
        );
        hook.openEpoch(config, int24(999), expectedGrid);
        vm.stopPrank();

        EpochState memory state = hook.getState();
        assertEq(uint256(state.phase), uint256(Phase.COMMIT));
        assertEq(state.openingReferenceTick, OPENING_TICK, "slot0 tick, not caller tick");
        assertEq(state.gridHash, expectedGrid);
        assertFalse(state.observationInitialized);
    }

    function test_centerMintSettlesRealTokensAndStartsObservationAtomically() public {
        _initializeAndOpen();
        _lockSingle();

        uint128 liquidity = 1e18;
        PlannedPosition memory planned = hook.previewCenterPosition(liquidity);
        assertEq(planned.lower, -240);
        assertEq(planned.upper, 0);
        assertEq(planned.liquidity, liquidity);
        assertEq(
            planned.salt,
            keccak256(
                abi.encode(
                    POSITION_DOMAIN,
                    block.chainid,
                    hook.poolId(),
                    uint64(1),
                    hook.getState().gridHash,
                    address(router),
                    uint8(2)
                )
            )
        );

        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));
        PlannedPosition[] memory rows = new PlannedPosition[](1);
        rows[0] = planned;
        bytes32 expectedSetHash = keccak256(abi.encode(block.chainid, hook.poolId(), address(router), rows));
        bytes32 policyDigest = hook.getState().policyDigest;
        bytes32 rosterHash = hook.getState().rosterHash;
        assertFalse(hook.observationInitialized());

        vm.warp(1040);
        vm.expectEmit(true, true, false, true, address(hook));
        emit EnsembleEpochController.ALLOCATION_APPLIED(
            hook.poolId(), 1, hook.getState().gridHash, policyDigest, expectedSetHash, OPENING_TICK, 1040, 1140
        );
        vm.prank(OWNER);
        DirectPositionReceipt memory receipt = hook.applyCenterPosition(liquidity, type(uint256).max, type(uint256).max);

        assertLt(receipt.delta0, 0);
        assertLt(receipt.delta1, 0);
        assertEq(receipt.fees0, 0);
        assertEq(receipt.fees1, 0);
        assertEq(receipt.settled0, uint256(int256(-receipt.delta0)));
        assertEq(receipt.settled1, uint256(int256(-receipt.delta1)));
        assertEq(receipt.taken0, 0);
        assertEq(receipt.taken1, 0);
        assertEq(receipt.liquidityAfter, liquidity);
        assertGt(receipt.settled0, 0);
        assertGt(receipt.settled1, 0);
        assertEq(token0.balanceOf(address(router)), router0Before - receipt.settled0);
        assertEq(token1.balanceOf(address(router)), router1Before - receipt.settled1);
        assertEq(token0.balanceOf(address(manager)), manager0Before + receipt.settled0);
        assertEq(token1.balanceOf(address(manager)), manager1Before + receipt.settled1);

        (uint128 owned,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        (uint128 wrongOwner,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(this), planned.lower, planned.upper, planned.salt
        );
        (uint128 wrongSalt,,) = StateLibrary.getPositionInfo(
            manager,
            PoolId.wrap(hook.poolId()),
            address(router),
            planned.lower,
            planned.upper,
            bytes32(uint256(planned.salt) ^ 1)
        );
        assertEq(owned, liquidity);
        assertEq(wrongOwner, 0);
        assertEq(wrongSalt, 0);

        EpochState memory state = hook.getState();
        assertEq(uint256(state.phase), uint256(Phase.ACTIVE));
        assertTrue(state.observationInitialized);
        assertEq(state.observationStartedAt, 1040);
        assertEq(state.observationEndsAt, 1140);
        assertEq(state.startingTick, OPENING_TICK);
        assertEq(state.activePositionSetHash, expectedSetHash);
        assertEq(rosterHash, state.rosterHash);
    }

    function test_realSwapInvokesAfterSwapWithZeroHookDelta() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);
        uint256 swap0Before = token0.balanceOf(address(swapRouter));
        uint256 swap1Before = token1.balanceOf(address(swapRouter));
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));

        vm.recordLogs();
        BalanceDelta delta = swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        Vm.Log[] memory logs = vm.getRecordedLogs();
        assertLt(delta.amount0(), 0);
        assertGt(delta.amount1(), 0);
        uint256 paid0 = uint256(int256(-delta.amount0()));
        uint256 received1 = uint256(int256(delta.amount1()));
        assertEq(token0.balanceOf(address(swapRouter)), swap0Before - paid0);
        assertEq(token1.balanceOf(address(swapRouter)), swap1Before + received1);
        assertEq(token0.balanceOf(address(manager)), manager0Before + paid0);
        assertEq(token1.balanceOf(address(manager)), manager1Before - received1);
        assertEq(token0.balanceOf(address(hook)), 0);
        assertEq(token1.balanceOf(address(hook)), 0);

        bytes32 expectedTopic = keccak256("SwapObserved(bytes32,uint64,int24,int24,address)");
        uint256 observedCount;
        int24 previousTick;
        int24 currentTick;
        address observedSender;
        for (uint256 i; i < logs.length; ++i) {
            if (logs[i].emitter == address(hook) && logs[i].topics[0] == expectedTopic) {
                ++observedCount;
                assertEq(logs[i].topics[1], hook.poolId());
                assertEq(uint256(logs[i].topics[2]), 1);
                (previousTick, currentTick, observedSender) = abi.decode(logs[i].data, (int24, int24, address));
            }
        }
        assertEq(observedCount, 1, "exactly one real afterSwap observation");
        assertEq(previousTick, OPENING_TICK);
        (, int24 slot0Tick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertEq(currentTick, slot0Tick);
        assertEq(observedSender, address(swapRouter));

        SwapParams memory params =
            SwapParams({zeroForOne: true, amountSpecified: -1e18, sqrtPriceLimitX96: TickMath.MIN_SQRT_PRICE + 1});
        PoolKey memory key = hook.poolKey();
        vm.prank(address(manager));
        (bytes4 selector, int128 hookDelta) = hook.afterSwap(address(swapRouter), key, params, delta, "");
        assertEq(selector, IHooks.afterSwap.selector);
        assertEq(hookDelta, 0);
    }

    function test_twoRealSwapsChainPreviousTickAndAccrueOccupancy() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);
        token1.mint(address(swapRouter), 1e21);
        PoolKey memory key = hook.poolKey();

        vm.warp(1050);
        vm.recordLogs();
        BalanceDelta firstDelta = swapRouter.swapExactInput(key, true, -1e18);
        Vm.Log[] memory firstLogs = vm.getRecordedLogs();
        (int24 firstPrevious, int24 firstCurrent, address firstSender) = _onlySwapObserved(firstLogs);
        (, int24 actualAfterFirst,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertLt(firstDelta.amount0(), 0);
        assertGt(firstDelta.amount1(), 0);
        assertEq(firstPrevious, OPENING_TICK);
        assertEq(firstCurrent, actualAfterFirst);
        assertEq(firstSender, address(swapRouter));

        vm.warp(1060);
        vm.recordLogs();
        BalanceDelta secondDelta = swapRouter.swapExactInput(key, false, -1e18);
        Vm.Log[] memory secondLogs = vm.getRecordedLogs();
        (int24 secondPrevious, int24 secondCurrent, address secondSender) = _onlySwapObserved(secondLogs);
        (, int24 actualAfterSecond,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertGt(secondDelta.amount0(), 0);
        assertLt(secondDelta.amount1(), 0);
        assertNotEq(actualAfterSecond, actualAfterFirst);
        assertEq(secondPrevious, firstCurrent);
        assertEq(secondPrevious, actualAfterFirst);
        assertEq(secondCurrent, actualAfterSecond);
        assertEq(secondSender, address(swapRouter));

        (,,, uint64 lastObservedAt, int24 storedLastTick,) = hook.getObservation();
        assertEq(storedLastTick, actualAfterSecond);
        assertEq(lastObservedAt, 1060, "second real swap flushes the first post-swap interval");
        EpochState memory state = hook.getState();
        assertEq(state.observationSwapCount, 2);
        assertEq(state.elapsedSeconds[0], 10);
        assertEq(state.elapsedSeconds[1], 0);
        assertEq(state.elapsedSeconds[2], 10);
        assertEq(state.elapsedSeconds[3], 0);
        assertEq(state.elapsedSeconds[4], 0);

        SwapParams memory params =
            SwapParams({zeroForOne: false, amountSpecified: -1e18, sqrtPriceLimitX96: TickMath.MAX_SQRT_PRICE - 1});
        vm.prank(address(manager));
        (bytes4 selector, int128 hookDelta) = hook.afterSwap(address(swapRouter), key, params, secondDelta, "");
        assertEq(selector, IHooks.afterSwap.selector);
        assertEq(hookDelta, 0);
        EpochState memory afterManual = hook.getState();
        assertEq(afterManual.observationSwapCount, 3);
        assertEq(afterManual.lastObservedAt, 1060);
        assertEq(afterManual.elapsedSeconds[0], 10);
        assertEq(afterManual.elapsedSeconds[1], 0);
        assertEq(afterManual.elapsedSeconds[2], 10);
        assertEq(afterManual.elapsedSeconds[3], 0);
        assertEq(afterManual.elapsedSeconds[4], 0);
    }

    function _onlySwapObserved(Vm.Log[] memory logs)
        internal
        view
        returns (int24 previousTick, int24 currentTick, address sender)
    {
        bytes32 expectedTopic = keccak256("SwapObserved(bytes32,uint64,int24,int24,address)");
        uint256 observedCount;
        for (uint256 i; i < logs.length; ++i) {
            if (logs[i].emitter == address(hook) && logs[i].topics[0] == expectedTopic) {
                ++observedCount;
                assertEq(logs[i].topics[1], hook.poolId());
                assertEq(uint256(logs[i].topics[2]), 1);
                (previousTick, currentTick, sender) = abi.decode(logs[i].data, (int24, int24, address));
            }
        }
        assertEq(observedCount, 1, "exactly one real afterSwap observation");
    }

    function test_afterSwapRejectsWrongManagerPoolAndPhaseWithoutStateChanges() public {
        _deployHook();
        PoolKey memory key = hook.poolKey();
        SwapParams memory params =
            SwapParams({zeroForOne: true, amountSpecified: -1, sqrtPriceLimitX96: TickMath.MIN_SQRT_PRICE + 1});
        BalanceDelta zero = BalanceDelta.wrap(0);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleHook.UnauthorizedManager.selector);
        hook.afterSwap(ALICE, key, params, zero, "");
        vm.prank(address(manager));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.ACTIVE, Phase.IDLE));
        hook.afterSwap(ALICE, key, params, zero, "");

        _initializeAndOpen();
        _lockSingle();
        vm.prank(address(manager));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.ACTIVE, Phase.REVEAL));
        hook.afterSwap(ALICE, key, params, zero, "");

        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        bytes32 stateBefore = keccak256(abi.encode(hook.getState()));
        key.fee = FEE + 1;
        vm.prank(address(manager));
        vm.expectRevert(EnsembleEpochController.PoolMismatch.selector);
        hook.afterSwap(ALICE, key, params, zero, "");
        key = hook.poolKey();
        vm.prank(ALICE);
        vm.expectRevert(EnsembleHook.UnauthorizedManager.selector);
        hook.afterSwap(ALICE, key, params, zero, "");
        assertEq(keccak256(abi.encode(hook.getState())), stateBefore);
    }

    function test_finalizedCenterRemovalTakesExactPrincipalAndFees() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e18);
        swapRouter.swapExactInput(hook.poolKey(), true, -1e12);

        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        (uint128 beforeRemoval,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(beforeRemoval, 1e18);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));
        bytes32 activeSetHash = hook.getState().activePositionSetHash;

        vm.prank(OWNER);
        DirectPositionReceipt memory receipt = hook.removeCenterPosition(0, 0);
        assertGt(receipt.delta0, 0);
        assertGt(receipt.delta1, 0);
        assertGt(receipt.fees0, 0);
        assertEq(receipt.fees1, 0);
        assertEq(receipt.settled0, 0);
        assertEq(receipt.settled1, 0);
        assertEq(receipt.taken0, uint256(int256(receipt.delta0)));
        assertEq(receipt.taken1, uint256(int256(receipt.delta1)));
        assertEq(receipt.liquidityAfter, 0);
        assertEq(token0.balanceOf(address(router)), router0Before + receipt.taken0);
        assertEq(token1.balanceOf(address(router)), router1Before + receipt.taken1);
        assertEq(token0.balanceOf(address(manager)), manager0Before - receipt.taken0);
        assertEq(token1.balanceOf(address(manager)), manager1Before - receipt.taken1);
        (uint128 afterRemoval,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(afterRemoval, 0);
        assertEq(hook.getState().activePositionSetHash, activeSetHash, "historical origin hash preserved");
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
    }

    function test_removalReceiptReconcilesPrincipalAndFeesExactly() public {
        _applyDefaultCenter();
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e18);
        swapRouter.swapExactInput(hook.poolKey(), true, -1e12);
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        (uint160 sqrtPriceX96, int24 currentTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertGe(currentTick, planned.lower);
        assertLt(currentTick, planned.upper);
        uint256 principal0 = SqrtPriceMath.getAmount0Delta(
            sqrtPriceX96, TickMath.getSqrtPriceAtTick(planned.upper), planned.liquidity, false
        );
        uint256 principal1 = SqrtPriceMath.getAmount1Delta(
            TickMath.getSqrtPriceAtTick(planned.lower), sqrtPriceX96, planned.liquidity, false
        );
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));

        vm.prank(OWNER);
        DirectPositionReceipt memory receipt = hook.removeCenterPosition(0, 0);
        assertGt(receipt.fees0, 0);
        assertEq(receipt.fees1, 0);
        assertEq(int256(receipt.delta0), int256(principal0) + int256(receipt.fees0));
        assertEq(int256(receipt.delta1), int256(principal1) + int256(receipt.fees1));
        assertEq(receipt.taken0, principal0 + uint256(int256(receipt.fees0)));
        assertEq(receipt.taken1, principal1 + uint256(int256(receipt.fees1)));
        assertEq(token0.balanceOf(address(router)), router0Before + receipt.taken0);
        assertEq(token1.balanceOf(address(router)), router1Before + receipt.taken1);
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
    }

    function test_removalMinimumRollsBackAndAllowsExactRetry() public {
        _applyDefaultCenter();
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        hook.removeCenterPosition(type(uint256).max, 0);
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 1e18);
        assertEq(token0.balanceOf(address(router)), router0Before);
        assertEq(token1.balanceOf(address(router)), router1Before);
        assertEq(token0.balanceOf(address(manager)), manager0Before);
        assertEq(token1.balanceOf(address(manager)), manager1Before);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        (liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
    }

    function test_finalizedCenterIncreasePartialReduceAndFullRemoveLifecycle() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        PlannedPosition memory position = hook.previewCenterPosition(1e18);
        BalanceSnapshot memory balances = _balanceSnapshot();

        vm.warp(1040);
        vm.prank(OWNER);
        DirectPositionReceipt memory applied = hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        _assertInputReceipt(applied, 1e18, balances);
        assertEq(_centerLiquidity(position), 1e18);
        bytes32 activeSetHash = hook.getState().activePositionSetHash;

        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));

        balances = _balanceSnapshot();
        vm.prank(OWNER);
        DirectPositionReceipt memory increased = hook.increaseCenterPosition(5e17, type(uint256).max, type(uint256).max);
        _assertInputReceipt(increased, 1.5e18, balances);
        assertEq(_centerLiquidity(position), 1.5e18);
        assertEq(hook.getState().activePositionSetHash, activeSetHash);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));

        balances = _balanceSnapshot();
        vm.prank(OWNER);
        DirectPositionReceipt memory reduced = hook.reduceCenterPosition(6e17, 0, 0);
        _assertOutputReceipt(reduced, 9e17, balances);
        assertEq(_centerLiquidity(position), 9e17);
        assertEq(hook.getState().activePositionSetHash, activeSetHash);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));

        balances = _balanceSnapshot();
        vm.prank(OWNER);
        DirectPositionReceipt memory removed = hook.removeCenterPosition(0, 0);
        _assertOutputReceipt(removed, 0, balances);
        assertEq(_centerLiquidity(position), 0);
        assertEq(hook.getState().activePositionSetHash, activeSetHash);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
    }

    function test_finalizedInventoryOperationsEnforceOwnerPhaseAndExactDelta() public {
        _applyDefaultCenter();
        PlannedPosition memory position = hook.previewCenterPosition(1e18);
        DirectPositionOperation memory operation = _validInventoryOperation(DirectPositionAction.INCREASE, 1e18);

        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.increaseCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(OWNER);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.FINALIZED, Phase.ACTIVE)
        );
        hook.increaseCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(OWNER);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.FINALIZED, Phase.ACTIVE)
        );
        hook.reduceCenterPosition(1e18, 0, 0);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedHook.selector);
        router.increaseCenterPosition(operation);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedHook.selector);
        router.reduceCenterPosition(operation);

        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        BalanceSnapshot memory balances = _balanceSnapshot();
        bytes32 stateHash = keccak256(abi.encode(hook.getState()));

        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.increaseCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.reduceCenterPosition(1e18, 0, 0);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.InvalidLiquidity.selector);
        hook.increaseCenterPosition(0, type(uint256).max, type(uint256).max);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.InvalidLiquidity.selector);
        hook.reduceCenterPosition(0, 0, 0);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.InvalidLiquidity.selector);
        hook.reduceCenterPosition(1e18, 0, 0);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.InvalidLiquidity.selector);
        hook.reduceCenterPosition(1e18 + 1, 0, 0);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.InvalidLiquidity.selector);
        hook.increaseCenterPosition(type(uint128).max, type(uint256).max, type(uint256).max);
        _assertInventoryUnchanged(position, 1e18, balances, stateHash);

        operation.position.lower -= 60;
        _expectInventoryMutation(operation, position, true);
        operation = _validInventoryOperation(DirectPositionAction.INCREASE, 1e18);
        operation.position.upper += 60;
        _expectInventoryMutation(operation, position, true);
        operation = _validInventoryOperation(DirectPositionAction.INCREASE, 1e18);
        operation.position.salt = bytes32(uint256(operation.position.salt) ^ 1);
        _expectInventoryMutation(operation, position, true);
        operation = _validInventoryOperation(DirectPositionAction.INCREASE, 1e18);
        operation.recipient = address(this);
        _expectInventoryMutation(operation, position, true);
        operation = _validInventoryOperation(DirectPositionAction.REDUCE, 1e17);
        operation.position.lower -= 60;
        _expectInventoryMutation(operation, position, false);
        operation = _validInventoryOperation(DirectPositionAction.REDUCE, 1e17);
        operation.position.upper += 60;
        _expectInventoryMutation(operation, position, false);
        operation = _validInventoryOperation(DirectPositionAction.REDUCE, 1e17);
        operation.position.salt = bytes32(uint256(operation.position.salt) ^ 1);
        _expectInventoryMutation(operation, position, false);
        operation = _validInventoryOperation(DirectPositionAction.REDUCE, 1e17);
        operation.recipient = address(this);
        _expectInventoryMutation(operation, position, false);
        _assertInventoryUnchanged(position, 1e18, balances, stateHash);

        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        balances = _balanceSnapshot();
        stateHash = keccak256(abi.encode(hook.getState()));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.CenterPositionUnavailable.selector);
        hook.increaseCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.CenterPositionUnavailable.selector);
        hook.reduceCenterPosition(1e17, 0, 0);
        _assertInventoryUnchanged(position, 0, balances, stateHash);
    }

    function test_inventoryTokenLimitsAndInsufficientFundsRollback() public {
        _applyDefaultCenter();
        PlannedPosition memory position = hook.previewCenterPosition(1e18);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        (uint160 sqrtPriceX96,,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        uint256 increase0 =
            SqrtPriceMath.getAmount0Delta(sqrtPriceX96, TickMath.getSqrtPriceAtTick(position.upper), 1e18, true);
        uint256 increase1 =
            SqrtPriceMath.getAmount1Delta(TickMath.getSqrtPriceAtTick(position.lower), sqrtPriceX96, 1e18, true);
        BalanceSnapshot memory balances = _balanceSnapshot();
        bytes32 stateHash = keccak256(abi.encode(hook.getState()));

        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        hook.increaseCenterPosition(1e18, increase0 - 1, increase1);
        _assertInventoryUnchanged(position, 1e18, balances, stateHash);

        uint256 reduce0 =
            SqrtPriceMath.getAmount0Delta(sqrtPriceX96, TickMath.getSqrtPriceAtTick(position.upper), 5e17, false);
        uint256 reduce1 =
            SqrtPriceMath.getAmount1Delta(TickMath.getSqrtPriceAtTick(position.lower), sqrtPriceX96, 5e17, false);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        hook.reduceCenterPosition(5e17, reduce0 + 1, reduce1);
        _assertInventoryUnchanged(position, 1e18, balances, stateHash);

        token1.burn(address(router), token1.balanceOf(address(router)));
        balances = _balanceSnapshot();
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.InsufficientTokenBalance.selector);
        hook.increaseCenterPosition(1e18, increase0, increase1);
        _assertInventoryUnchanged(position, 1e18, balances, stateHash);

        token1.mint(address(router), increase1);
        balances = _balanceSnapshot();
        vm.prank(OWNER);
        DirectPositionReceipt memory increased = hook.increaseCenterPosition(1e18, increase0, increase1);
        _assertInputReceipt(increased, 2e18, balances);
        assertEq(increased.settled0, increase0);
        assertEq(increased.settled1, increase1);
        assertEq(_centerLiquidity(position), 2e18);

        balances = _balanceSnapshot();
        vm.prank(OWNER);
        DirectPositionReceipt memory reduced = hook.reduceCenterPosition(5e17, reduce0, reduce1);
        _assertOutputReceipt(reduced, 1.5e18, balances);
        assertEq(reduced.taken0, reduce0);
        assertEq(reduced.taken1, reduce1);
        assertEq(_centerLiquidity(position), 1.5e18);
        assertEq(keccak256(abi.encode(hook.getState())), stateHash);
    }

    function test_zeroOutputMinimumRejectsReduceAndRemoveAtomically() public {
        _applyDefaultCenter();
        PlannedPosition memory position = hook.previewCenterPosition(1e18);
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        (, int24 currentTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        assertLt(currentTick, position.lower);

        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();

        vm.prank(OWNER);
        DirectPositionReceipt memory feeCollection = hook.reduceCenterPosition(1e17, 0, 0);
        assertGt(feeCollection.fees0, 0);
        assertEq(feeCollection.delta1, 0);
        assertEq(feeCollection.taken1, 0);
        assertEq(feeCollection.liquidityAfter, 9e17);
        assertEq(_centerLiquidity(position), 9e17);
        _assertStoredCenterPosition(9e17);

        BalanceSnapshot memory balances = _balanceSnapshot();
        bytes32 stateHash = keccak256(abi.encode(hook.getState()));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        hook.reduceCenterPosition(1e17, 0, 1);
        _assertInventoryUnchanged(position, 9e17, balances, stateHash);
        _assertStoredCenterPosition(9e17);

        vm.prank(OWNER);
        DirectPositionReceipt memory reduced = hook.reduceCenterPosition(1e17, 0, 0);
        assertGt(reduced.delta0, 0);
        assertEq(reduced.delta1, 0);
        assertEq(reduced.taken0, uint256(int256(reduced.delta0)));
        assertEq(reduced.taken1, 0);
        assertEq(reduced.liquidityAfter, 8e17);
        assertEq(_centerLiquidity(position), 8e17);
        _assertStoredCenterPosition(8e17);
        assertEq(token0.balanceOf(address(router)), balances.router0 + reduced.taken0);
        assertEq(token1.balanceOf(address(router)), balances.router1);
        assertEq(token0.balanceOf(address(manager)), balances.manager0 - reduced.taken0);
        assertEq(token1.balanceOf(address(manager)), balances.manager1);

        balances = _balanceSnapshot();
        stateHash = keccak256(abi.encode(hook.getState()));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        hook.removeCenterPosition(0, 1);
        _assertInventoryUnchanged(position, 8e17, balances, stateHash);
        _assertStoredCenterPosition(8e17);

        vm.prank(OWNER);
        DirectPositionReceipt memory removed = hook.removeCenterPosition(0, 0);
        assertGt(removed.delta0, 0);
        assertEq(removed.delta1, 0);
        assertEq(removed.taken0, uint256(int256(removed.delta0)));
        assertEq(removed.taken1, 0);
        assertEq(removed.liquidityAfter, 0);
        assertEq(_centerLiquidity(position), 0);
        assertEq(token0.balanceOf(address(router)), balances.router0 + removed.taken0);
        assertEq(token1.balanceOf(address(router)), balances.router1);
        assertEq(token0.balanceOf(address(manager)), balances.manager0 - removed.taken0);
        assertEq(token1.balanceOf(address(manager)), balances.manager1);
        assertEq(keccak256(abi.encode(hook.getState())), stateHash);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.CenterPositionUnavailable.selector);
        hook.removeCenterPosition(0, 0);
    }

    function _validInventoryOperation(DirectPositionAction action, uint128 liquidityDelta)
        internal
        view
        returns (DirectPositionOperation memory)
    {
        EpochState memory state = hook.getState();
        return DirectPositionOperation({
            action: action,
            key: hook.poolKey(),
            poolId: hook.poolId(),
            epoch: state.epoch,
            gridHash: state.gridHash,
            rosterHash: state.rosterHash,
            policyDigest: state.policyDigest,
            position: hook.previewCenterPosition(liquidityDelta),
            token0Limit: action == DirectPositionAction.INCREASE ? type(uint256).max : 0,
            token1Limit: action == DirectPositionAction.INCREASE ? type(uint256).max : 0,
            recipient: address(router)
        });
    }

    function _assertStoredCenterPosition(uint128 liquidity) internal view {
        DirectPositionOperation memory operation = _validInventoryOperation(DirectPositionAction.REMOVE, liquidity);
        hook.validateDirectPositionOperation(operation);
    }

    function _expectInventoryMutation(
        DirectPositionOperation memory operation,
        PlannedPosition memory position,
        bool isIncrease
    ) internal {
        BalanceSnapshot memory balances = _balanceSnapshot();
        bytes32 stateHash = keccak256(abi.encode(hook.getState()));
        vm.prank(address(hook));
        vm.expectRevert(EnsembleHook.OperationMismatch.selector);
        if (isIncrease) {
            router.increaseCenterPosition(operation);
        } else {
            router.reduceCenterPosition(operation);
        }
        _assertInventoryUnchanged(position, 1e18, balances, stateHash);
    }

    function _assertInventoryUnchanged(
        PlannedPosition memory position,
        uint128 expectedLiquidity,
        BalanceSnapshot memory balances,
        bytes32 stateHash
    ) internal view {
        assertEq(_centerLiquidity(position), expectedLiquidity);
        assertEq(keccak256(abi.encode(hook.getState())), stateHash);
        assertEq(token0.balanceOf(address(router)), balances.router0);
        assertEq(token1.balanceOf(address(router)), balances.router1);
        assertEq(token0.balanceOf(address(manager)), balances.manager0);
        assertEq(token1.balanceOf(address(manager)), balances.manager1);
    }

    function _balanceSnapshot() internal view returns (BalanceSnapshot memory) {
        return BalanceSnapshot({
            router0: token0.balanceOf(address(router)),
            router1: token1.balanceOf(address(router)),
            manager0: token0.balanceOf(address(manager)),
            manager1: token1.balanceOf(address(manager))
        });
    }

    function _assertInputReceipt(
        DirectPositionReceipt memory receipt,
        uint128 expectedLiquidity,
        BalanceSnapshot memory before
    ) internal view {
        assertLt(receipt.delta0, 0);
        assertLt(receipt.delta1, 0);
        assertEq(receipt.fees0, 0);
        assertEq(receipt.fees1, 0);
        assertEq(receipt.settled0, uint256(int256(-receipt.delta0)));
        assertEq(receipt.settled1, uint256(int256(-receipt.delta1)));
        assertEq(receipt.taken0, 0);
        assertEq(receipt.taken1, 0);
        assertEq(receipt.liquidityAfter, expectedLiquidity);
        assertEq(token0.balanceOf(address(router)), before.router0 - receipt.settled0);
        assertEq(token1.balanceOf(address(router)), before.router1 - receipt.settled1);
        assertEq(token0.balanceOf(address(manager)), before.manager0 + receipt.settled0);
        assertEq(token1.balanceOf(address(manager)), before.manager1 + receipt.settled1);
    }

    function _assertOutputReceipt(
        DirectPositionReceipt memory receipt,
        uint128 expectedLiquidity,
        BalanceSnapshot memory before
    ) internal view {
        assertGt(receipt.delta0, 0);
        assertGt(receipt.delta1, 0);
        assertEq(receipt.fees0, 0);
        assertEq(receipt.fees1, 0);
        assertEq(receipt.settled0, 0);
        assertEq(receipt.settled1, 0);
        assertEq(receipt.taken0, uint256(int256(receipt.delta0)));
        assertEq(receipt.taken1, uint256(int256(receipt.delta1)));
        assertEq(receipt.liquidityAfter, expectedLiquidity);
        assertEq(token0.balanceOf(address(router)), before.router0 + receipt.taken0);
        assertEq(token1.balanceOf(address(router)), before.router1 + receipt.taken1);
        assertEq(token0.balanceOf(address(manager)), before.manager0 - receipt.taken0);
        assertEq(token1.balanceOf(address(manager)), before.manager1 - receipt.taken1);
    }

    function test_resetReopenRequiresFullFinalizedRemovalAndPreservesHistory() public {
        _applyDefaultCenter();
        PlannedPosition memory epochOnePosition = hook.previewCenterPosition(1e18);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        EpochState memory finalizedEpochOne = hook.getState();

        vm.prank(OWNER);
        vm.expectRevert(bytes4(keccak256("CenterPositionStillActive()")));
        hook.resetEpoch();
        assertEq(keccak256(abi.encode(hook.getState())), keccak256(abi.encode(finalizedEpochOne)));
        assertEq(_centerLiquidity(epochOnePosition), 1e18);

        vm.prank(OWNER);
        DirectPositionReceipt memory epochOneRemoval = hook.removeCenterPosition(0, 0);
        assertEq(epochOneRemoval.liquidityAfter, 0);
        assertEq(_centerLiquidity(epochOnePosition), 0);

        vm.prank(OWNER);
        hook.resetEpoch();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.IDLE));
        assertEq(keccak256(abi.encode(hook.getHistoricalState(1))), keccak256(abi.encode(finalizedEpochOne)));

        EpochConfig memory config = _config();
        config.activationDeadline = 1400;
        config.fixedCloseCap = 1500;
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        hook.openEpoch(config, int24(999), gridHash);
        EpochState memory openedEpochTwo = hook.getState();
        assertEq(openedEpochTwo.epoch, 2);
        assertEq(openedEpochTwo.generation, 2);
        assertFalse(openedEpochTwo.observationInitialized);
        assertEq(openedEpochTwo.activePositionSetHash, bytes32(0));

        uint256[5] memory q = _q();
        bytes32 commitment = ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            openedEpochTwo.epoch,
            openedEpochTwo.openingReferenceTick,
            openedEpochTwo.gridHash,
            openedEpochTwo.rosterHash,
            ALICE,
            q,
            SALT_A
        );
        vm.prank(ALICE);
        hook.commit(commitment);
        vm.warp(openedEpochTwo.commitDeadline);
        hook.beginReveal();
        vm.prank(ALICE);
        hook.reveal(q, SALT_A);
        vm.warp(openedEpochTwo.revealDeadline);
        hook.lockCohort();

        PlannedPosition memory epochTwoPosition = hook.previewCenterPosition(2e18);
        assertNotEq(epochTwoPosition.salt, epochOnePosition.salt);
        vm.warp(openedEpochTwo.revealDeadline + 1);
        vm.prank(OWNER);
        hook.applyCenterPosition(2e18, type(uint256).max, type(uint256).max);
        assertEq(_centerLiquidity(epochOnePosition), 0);
        assertEq(_centerLiquidity(epochTwoPosition), 2e18);
        PlannedPosition[] memory rows = new PlannedPosition[](1);
        rows[0] = epochTwoPosition;
        assertEq(
            hook.getState().activePositionSetHash,
            keccak256(abi.encode(block.chainid, hook.poolId(), address(router), rows))
        );
        assertEq(keccak256(abi.encode(hook.getHistoricalState(1))), keccak256(abi.encode(finalizedEpochOne)));

        EpochState memory activeEpochTwo = hook.getState();
        vm.warp(activeEpochTwo.observationEndsAt);
        hook.requestClose();
        vm.warp(activeEpochTwo.observationEndsAt + config.callbackGracePeriod);
        hook.finalizeManual();
        vm.prank(OWNER);
        DirectPositionReceipt memory epochTwoRemoval = hook.removeCenterPosition(0, 0);
        assertEq(epochTwoRemoval.liquidityAfter, 0);
        assertEq(_centerLiquidity(epochOnePosition), 0);
        assertEq(_centerLiquidity(epochTwoPosition), 0);
        assertEq(keccak256(abi.encode(hook.getHistoricalState(1))), keccak256(abi.encode(finalizedEpochOne)));
    }

    function _centerLiquidity(PlannedPosition memory position) internal view returns (uint128 liquidity) {
        (liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), position.lower, position.upper, position.salt
        );
    }

    function test_hookConstructorRejectsWrongPermissionAddress() public {
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes32 initCodeHash = keccak256(_hookInitCode(curators, weights));
        bytes32 salt;
        address predicted;
        for (uint256 i; i < 1000; ++i) {
            salt = bytes32(i);
            predicted =
                address(uint160(uint256(keccak256(abi.encodePacked(bytes1(0xff), address(this), salt, initCodeHash)))));
            if (uint160(predicted) & Hooks.ALL_HOOK_MASK != Hooks.AFTER_SWAP_FLAG) break;
        }
        assertTrue(uint160(predicted) & Hooks.ALL_HOOK_MASK != Hooks.AFTER_SWAP_FLAG);
        vm.expectRevert(abi.encodeWithSelector(Hooks.HookAddressNotValid.selector, predicted));
        new EnsembleHook{salt: salt}(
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
    }

    function test_unusedHookEntrypointsAlwaysRevertTyped() public {
        _deployHook();
        PoolKey memory key = hook.poolKey();
        ModifyLiquidityParams memory modify =
            ModifyLiquidityParams({tickLower: -60, tickUpper: 60, liquidityDelta: 1, salt: bytes32(0)});
        SwapParams memory swap = SwapParams({zeroForOne: true, amountSpecified: -1, sqrtPriceLimitX96: 1});
        BalanceDelta zero = BalanceDelta.wrap(0);
        _assertUnusedHookReverts(abi.encodeCall(IHooks.beforeInitialize, (address(this), key, uint160(1))));
        _assertUnusedHookReverts(abi.encodeCall(IHooks.afterInitialize, (address(this), key, uint160(1), int24(0))));
        _assertUnusedHookReverts(abi.encodeCall(IHooks.beforeAddLiquidity, (address(this), key, modify, bytes(""))));
        _assertUnusedHookReverts(
            abi.encodeCall(IHooks.afterAddLiquidity, (address(this), key, modify, zero, zero, bytes("")))
        );
        _assertUnusedHookReverts(abi.encodeCall(IHooks.beforeRemoveLiquidity, (address(this), key, modify, bytes(""))));
        _assertUnusedHookReverts(
            abi.encodeCall(IHooks.afterRemoveLiquidity, (address(this), key, modify, zero, zero, bytes("")))
        );
        _assertUnusedHookReverts(abi.encodeCall(IHooks.beforeSwap, (address(this), key, swap, bytes(""))));
        _assertUnusedHookReverts(abi.encodeCall(IHooks.beforeDonate, (address(this), key, uint256(1), 1, bytes(""))));
        _assertUnusedHookReverts(abi.encodeCall(IHooks.afterDonate, (address(this), key, uint256(1), 1, bytes(""))));
    }

    function _assertUnusedHookReverts(bytes memory data) internal {
        (bool success, bytes memory result) = address(hook).call(data);
        assertFalse(success);
        assertEq(result, abi.encodeWithSelector(EnsembleHook.HookNotImplemented.selector));
    }

    function test_hookConstructorRejectsInvalidFixedPool() public {
        _expectInvalidHook(
            IPoolManager(address(0)), currency0, currency1, FEE, TICK_SPACING, EnsembleHook.ZeroManager.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)),
            Currency.wrap(address(0)),
            currency1,
            FEE,
            TICK_SPACING,
            EnsembleHook.InvalidCurrencies.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)),
            currency0,
            Currency.wrap(address(0)),
            FEE,
            TICK_SPACING,
            EnsembleHook.InvalidCurrencies.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)),
            currency1,
            currency0,
            FEE,
            TICK_SPACING,
            EnsembleHook.InvalidCurrencies.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)),
            currency0,
            currency0,
            FEE,
            TICK_SPACING,
            EnsembleHook.InvalidCurrencies.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)), currency0, currency1, 0, TICK_SPACING, EnsembleHook.InvalidFee.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)),
            currency0,
            currency1,
            0x800000,
            TICK_SPACING,
            EnsembleHook.InvalidFee.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)),
            currency0,
            currency1,
            1000001,
            TICK_SPACING,
            EnsembleHook.InvalidFee.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)), currency0, currency1, FEE, 0, EnsembleHook.InvalidTickSpacing.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)), currency0, currency1, FEE, -1, EnsembleHook.InvalidTickSpacing.selector
        );
        _expectInvalidHook(
            IPoolManager(address(manager)), currency0, currency1, FEE, 32768, EnsembleHook.InvalidTickSpacing.selector
        );
    }

    function test_applyTokenLimitRollsBackPositionAndObservation() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        vm.warp(1040);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        hook.applyCenterPosition(1e18, 0, type(uint256).max);
        assertFalse(hook.observationInitialized());
        assertEq(uint256(hook.currentPhase()), uint256(Phase.REVEAL));
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
        assertEq(token0.balanceOf(address(router)), router0Before);
        assertEq(token1.balanceOf(address(router)), router1Before);
        assertEq(token0.balanceOf(address(manager)), 0);
        assertEq(token1.balanceOf(address(manager)), 0);
    }

    function test_lateAllocationRollsBackPositionSettlementAndObservation() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        vm.warp(1100);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleEpochController.ApplicationWindowClosed.selector);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        assertFalse(hook.observationInitialized());
        assertEq(uint256(hook.currentPhase()), uint256(Phase.REVEAL));
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
        assertEq(token0.balanceOf(address(router)), router0Before);
        assertEq(token1.balanceOf(address(router)), router1Before);
        assertEq(token0.balanceOf(address(manager)), 0);
        assertEq(token1.balanceOf(address(manager)), 0);
    }

    function test_applyInsufficientTokensRollsBackEverything() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        vm.warp(1040);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.InsufficientTokenBalance.selector);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        assertFalse(hook.observationInitialized());
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
        assertEq(token0.balanceOf(address(router)), router0Before);
        assertEq(token1.balanceOf(address(router)), router1Before);
        assertEq(token0.balanceOf(address(manager)), 0);
        assertEq(token1.balanceOf(address(manager)), 0);
        assertEq(uint256(hook.currentPhase()), uint256(Phase.REVEAL));
    }

    function test_underpayingTokenSettlementRevertsAtomically() public {
        manager = new PoolManager(address(this));
        UnderpayingToken underpaying = new UnderpayingToken();
        MockERC20 ordinary = new MockERC20("Synthetic Ordinary", "sORD", 18);
        if (address(underpaying) < address(ordinary)) {
            token0 = underpaying;
            token1 = ordinary;
        } else {
            token0 = ordinary;
            token1 = underpaying;
        }
        currency0 = Currency.wrap(address(token0));
        currency1 = Currency.wrap(address(token1));
        router = new EnsembleRouter(IPoolManager(address(manager)), OWNER);
        _deployHook();
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);

        vm.warp(1040);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.SettlementMismatch.selector);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        assertFalse(hook.observationInitialized());
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
        assertEq(token0.balanceOf(address(router)), router0Before);
        assertEq(token1.balanceOf(address(router)), router1Before);
        assertEq(token0.balanceOf(address(manager)), 0);
        assertEq(token1.balanceOf(address(manager)), 0);
    }

    function test_nestedUnlockDuringSettlementRevertsAtomically() public {
        manager = new PoolManager(address(this));
        NestedUnlockToken nested = new NestedUnlockToken();
        MockERC20 ordinary = new MockERC20("Synthetic Ordinary", "sORD", 18);
        if (address(nested) < address(ordinary)) {
            token0 = nested;
            token1 = ordinary;
        } else {
            token0 = ordinary;
            token1 = nested;
        }
        currency0 = Currency.wrap(address(token0));
        currency1 = Currency.wrap(address(token1));
        router = new EnsembleRouter(IPoolManager(address(manager)), OWNER);
        _deployHook();
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        nested.arm(IPoolManager(address(manager)));

        vm.warp(1040);
        vm.prank(OWNER);
        vm.expectRevert(NestedUnlockToken.NestedUnlockRejected.selector);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        assertFalse(hook.observationInitialized());
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
        assertEq(token0.balanceOf(address(router)), router0Before);
        assertEq(token1.balanceOf(address(router)), router1Before);
        assertEq(token0.balanceOf(address(manager)), 0);
        assertEq(token1.balanceOf(address(manager)), 0);
    }

    function test_unlockCallbackRejectsWrongOriginMissingStaleAndArbitraryData() public {
        _initializeAndOpen();
        _lockSingle();
        DirectPositionOperation memory operation = _validApplyOperation(1e18);
        vm.expectRevert(EnsembleRouter.UnauthorizedManager.selector);
        router.unlockCallback(abi.encode(operation));
        vm.prank(address(manager));
        vm.expectRevert(EnsembleRouter.PendingOperationMismatch.selector);
        router.unlockCallback(abi.encode(operation));
        vm.prank(address(manager));
        vm.expectRevert(EnsembleRouter.PendingOperationMismatch.selector);
        router.unlockCallback(bytes("arbitrary"));
        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedHook.selector);
        router.applyCenterPosition(operation);

        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(address(manager));
        vm.expectRevert(EnsembleRouter.PendingOperationMismatch.selector);
        router.unlockCallback(abi.encode(operation));
        assertTrue(hook.observationInitialized());
    }

    function test_routerRejectsMutatedOperationDomainAndPosition() public {
        _initializeAndOpen();
        _lockSingle();
        PlannedPosition memory planned = hook.previewCenterPosition(1e18);
        DirectPositionOperation memory operation = _validApplyOperation(1e18);
        operation.key.fee = FEE + 1;
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.poolId = bytes32(uint256(operation.poolId) ^ 1);
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.epoch = 2;
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.gridHash = bytes32(uint256(operation.gridHash) ^ 1);
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.rosterHash = bytes32(uint256(operation.rosterHash) ^ 1);
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.policyDigest = bytes32(uint256(operation.policyDigest) ^ 1);
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.position.lower -= 60;
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.position.upper += 60;
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.position.salt = bytes32(uint256(operation.position.salt) ^ 1);
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.recipient = address(this);
        _expectOperationMutation(operation, planned);
        operation = _validApplyOperation(1e18);
        operation.action = DirectPositionAction.REMOVE;
        _expectOperationMutation(operation, planned);
    }

    function _validApplyOperation(uint128 liquidity) internal view returns (DirectPositionOperation memory) {
        EpochState memory state = hook.getState();
        return DirectPositionOperation({
            action: DirectPositionAction.APPLY,
            key: hook.poolKey(),
            poolId: hook.poolId(),
            epoch: state.epoch,
            gridHash: state.gridHash,
            rosterHash: state.rosterHash,
            policyDigest: state.policyDigest,
            position: hook.previewCenterPosition(liquidity),
            token0Limit: type(uint256).max,
            token1Limit: type(uint256).max,
            recipient: address(router)
        });
    }

    function _expectOperationMutation(DirectPositionOperation memory operation, PlannedPosition memory planned)
        internal
    {
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));
        vm.prank(address(hook));
        vm.expectRevert(EnsembleHook.OperationMismatch.selector);
        router.applyCenterPosition(operation);
        assertFalse(hook.observationInitialized());
        (uint128 liquidity,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(hook.poolId()), address(router), planned.lower, planned.upper, planned.salt
        );
        assertEq(liquidity, 0);
        assertEq(token0.balanceOf(address(manager)), manager0Before);
        assertEq(token1.balanceOf(address(manager)), manager1Before);
    }

    function test_openEpochRequiresExactCenterGridConfiguration() public {
        _deployHook();
        vm.prank(OWNER);
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        EpochConfig memory config = _config();
        config.tickSpacing = 30;
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.PoolConfigMismatch.selector);
        hook.openEpoch(config, OPENING_TICK, bytes32(0));

        config = _config();
        config.centralHalfWidth = 0;
        vm.prank(OWNER);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        hook.openEpoch(config, OPENING_TICK, bytes32(0));
        config.centralHalfWidth = -60;
        vm.prank(OWNER);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        hook.openEpoch(config, OPENING_TICK, bytes32(0));
        config.centralHalfWidth = 61;
        vm.prank(OWNER);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        hook.openEpoch(config, OPENING_TICK, bytes32(0));
        config.centralHalfWidth = 887272;
        vm.prank(OWNER);
        vm.expectRevert(DirectPositionRegistry.InvalidCenterGeometry.selector);
        hook.openEpoch(config, OPENING_TICK, bytes32(0));

        config = _config();
        vm.prank(OWNER);
        vm.expectRevert(EnsembleEpochController.GridMismatch.selector);
        hook.openEpoch(config, OPENING_TICK, bytes32(uint256(1)));
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        hook.openEpoch(config, OPENING_TICK, gridHash);
        assertEq(hook.getState().gridHash, gridHash);
    }

    function test_hookOwnerAndLifecycleGuards() public {
        _deployHook();
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        vm.prank(OWNER);
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));

        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.openEpoch(config, OPENING_TICK, gridHash);
        vm.prank(OWNER);
        hook.openEpoch(config, OPENING_TICK, gridHash);
        vm.prank(OWNER);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.IDLE, Phase.COMMIT));
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));

        _lockSingle();
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.InvalidLiquidity.selector);
        hook.applyCenterPosition(0, type(uint256).max, type(uint256).max);
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);

        vm.prank(OWNER);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.FINALIZED, Phase.ACTIVE)
        );
        hook.removeCenterPosition(0, 0);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        vm.prank(ALICE);
        vm.expectRevert(EnsembleEpochController.UnauthorizedOwner.selector);
        hook.removeCenterPosition(0, 0);
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleHook.CenterPositionUnavailable.selector);
        hook.removeCenterPosition(0, 0);
    }

    function test_routerConfigurationIsOneTimeAndIdentityChecked() public {
        vm.expectRevert(EnsembleRouter.ZeroManager.selector);
        new EnsembleRouter(IPoolManager(address(0)), OWNER);
        vm.expectRevert(EnsembleRouter.ZeroOwner.selector);
        new EnsembleRouter(IPoolManager(address(manager)), address(0));

        EnsembleRouter fresh = new EnsembleRouter(IPoolManager(address(manager)), OWNER);
        DirectPositionOperation memory operation;
        vm.expectRevert(EnsembleRouter.HookNotConfigured.selector);
        fresh.applyCenterPosition(operation);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedOwner.selector);
        fresh.setHook(address(0x1234));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.ZeroHook.selector);
        fresh.setHook(address(0));

        HookIdentityProbe wrongManager = new HookIdentityProbe(IPoolManager(address(0xdead)), address(fresh));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.HookMismatch.selector);
        fresh.setHook(address(wrongManager));
        HookIdentityProbe wrongRouter = new HookIdentityProbe(IPoolManager(address(manager)), address(0xbeef));
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.HookMismatch.selector);
        fresh.setHook(address(wrongRouter));

        _deployHook();
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.HookAlreadySet.selector);
        router.setHook(address(hook));
    }

    function _expectInvalidHook(
        IPoolManager manager_,
        Currency currency0_,
        Currency currency1_,
        uint24 fee_,
        int24 tickSpacing_,
        bytes4 errorSelector
    ) internal {
        (address[] memory curators, uint256[] memory weights) = _roster();
        vm.expectRevert(errorSelector);
        new EnsembleHook{salt: bytes32(uint256(0x12345))}(
            manager_, address(router), scoring, currency0_, currency1_, fee_, tickSpacing_, OWNER, curators, weights
        );
    }
}
