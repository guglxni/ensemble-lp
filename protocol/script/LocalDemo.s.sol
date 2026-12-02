// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {console} from "forge-std/console.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IUnlockCallback} from "v4-core/src/interfaces/callback/IUnlockCallback.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {SwapParams} from "v4-core/src/types/PoolOperation.sol";
import {EnsembleHook} from "../src/EnsembleHook.sol";
import {EnsembleRouter} from "../src/EnsembleRouter.sol";
import {EnsembleScoring} from "../src/EnsembleScoring.sol";
import {DirectPositionRegistry} from "../src/libraries/DirectPositionRegistry.sol";
import {ForecastValidation} from "../src/libraries/ForecastValidation.sol";
import {
    AllocationContext,
    AllocationPlan,
    AllocationRequest,
    EpochConfig,
    EpochState,
    PlannedPosition,
    PolicyRecord,
    WAD
} from "../src/types/EnsembleTypes.sol";
import {FiveRangeApplyReceipt, FiveRangeRemovalReceipt} from "../src/types/AllocationExecutionTypes.sol";

/// @notice Minimal real PoolManager swap callback used only by the local demo.
contract LocalSwapRouter is IUnlockCallback {
    IPoolManager internal immutable _manager;

    constructor(IPoolManager manager_) {
        _manager = manager_;
    }

    function swapExactInput(PoolKey memory key, bool zeroForOne, int256 amountSpecified)
        external
        returns (BalanceDelta delta)
    {
        SwapParams memory params = SwapParams({
            zeroForOne: zeroForOne,
            amountSpecified: amountSpecified,
            sqrtPriceLimitX96: zeroForOne ? TickMath.MIN_SQRT_PRICE + 1 : TickMath.MAX_SQRT_PRICE - 1
        });
        delta = abi.decode(_manager.unlock(abi.encode(key, params)), (BalanceDelta));
    }

    function unlockCallback(bytes calldata data) external returns (bytes memory) {
        require(msg.sender == address(_manager), "only manager");
        (PoolKey memory key, SwapParams memory params) = abi.decode(data, (PoolKey, SwapParams));
        BalanceDelta delta = _manager.swap(key, params, "");
        _resolve(key.currency0, delta.amount0());
        _resolve(key.currency1, delta.amount1());
        return abi.encode(delta);
    }

    function _resolve(Currency currency, int128 delta) internal {
        if (delta == 0) return;
        if (delta < 0) {
            uint256 amount = uint256(int256(-delta));
            _manager.sync(currency);
            require(IERC20Minimal(Currency.unwrap(currency)).transfer(address(_manager), amount), "transfer failed");
            require(_manager.settle() == amount, "settle mismatch");
        } else {
            _manager.take(currency, address(this), uint256(int256(delta)));
        }
    }
}

/// @notice Staged broadcasts let the stdlib runner advance the owned Anvil clock between phases.
contract LocalDemo is Script {
    uint24 internal constant FEE = 3000;
    int24 internal constant TICK_SPACING = 60;
    int24 internal constant OPENING_TICK = -120;
    uint256 internal constant CAPITAL = 1e22;
    bytes32 internal constant SALT_A = bytes32(uint256(0xaaaa));
    bytes32 internal constant SALT_B = bytes32(uint256(0xbbbb));

    function deployCore() external {
        address owner = _owner();
        vm.startBroadcast(owner);
        PoolManager manager = new PoolManager(owner);
        MockERC20 tokenA = new MockERC20("Local Alpha", "lALPHA", 18);
        MockERC20 tokenB = new MockERC20("Local Beta", "lBETA", 18);
        EnsembleRouter router = new EnsembleRouter(IPoolManager(address(manager)), owner);
        EnsembleScoring scoring = new EnsembleScoring();
        vm.stopBroadcast();

        (MockERC20 token0, MockERC20 token1) = address(tokenA) < address(tokenB) ? (tokenA, tokenB) : (tokenB, tokenA);
        console.log("LOCAL_MANAGER", address(manager));
        console.log("LOCAL_TOKEN_A", address(tokenA));
        console.log("LOCAL_TOKEN_B", address(tokenB));
        console.log("LOCAL_TOKEN0", address(token0));
        console.log("LOCAL_TOKEN1", address(token1));
        console.log("LOCAL_ROUTER", address(router));
        console.log("LOCAL_SCORING", address(scoring));
    }

    function logHookInitCode() external view {
        IPoolManager manager = IPoolManager(vm.envAddress("LOCAL_MANAGER"));
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LOCAL_ROUTER"));
        EnsembleScoring scoring = EnsembleScoring(vm.envAddress("LOCAL_SCORING"));
        Currency currency0 = Currency.wrap(vm.envAddress("LOCAL_TOKEN0"));
        Currency currency1 = Currency.wrap(vm.envAddress("LOCAL_TOKEN1"));
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes memory initCode = abi.encodePacked(
            type(EnsembleHook).creationCode,
            abi.encode(
                manager, address(router), scoring, currency0, currency1, FEE, TICK_SPACING, _owner(), curators, weights
            )
        );
        console.log("LOCAL_HOOK_INITCODE");
        console.logBytes(initCode);
    }

    function deployHook() external {
        address owner = _owner();
        IPoolManager manager = IPoolManager(vm.envAddress("LOCAL_MANAGER"));
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LOCAL_ROUTER"));
        EnsembleScoring scoring = EnsembleScoring(vm.envAddress("LOCAL_SCORING"));
        Currency currency0 = Currency.wrap(vm.envAddress("LOCAL_TOKEN0"));
        Currency currency1 = Currency.wrap(vm.envAddress("LOCAL_TOKEN1"));
        bytes32 salt = vm.envBytes32("LOCAL_HOOK_SALT");
        address predicted = vm.envAddress("LOCAL_HOOK_PREDICTED");
        (address[] memory curators, uint256[] memory weights) = _roster();

        vm.startBroadcast(owner);
        EnsembleHook hook = new EnsembleHook{salt: salt}(
            manager, address(router), scoring, currency0, currency1, FEE, TICK_SPACING, owner, curators, weights
        );
        require(address(hook) == predicted, "CREATE2 prediction mismatch");
        require(uint160(address(hook)) & Hooks.ALL_HOOK_MASK == Hooks.AFTER_SWAP_FLAG, "hook flags");
        router.setHook(address(hook));
        LocalSwapRouter swapRouter = new LocalSwapRouter(manager);
        vm.stopBroadcast();

        console.log("LOCAL_HOOK", address(hook));
        console.log("LOCAL_SWAP_ROUTER", address(swapRouter));
        console.log("LOCAL_POOL_ID");
        console.logBytes32(hook.poolId());
    }

    function openAndCommit() external {
        address owner = _owner();
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );

        vm.startBroadcast(owner);
        int24 actualTick = hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        require(actualTick == OPENING_TICK, "opening tick");
        hook.openEpoch(config, int24(999), gridHash);
        vm.stopBroadcast();

        EpochState memory state = hook.getState();
        vm.startBroadcast(_alice());
        hook.commit(_commitment(hook, state, _alice(), _qA(), SALT_A));
        vm.stopBroadcast();
        vm.startBroadcast(_bob());
        hook.commit(_commitment(hook, state, _bob(), _qB(), SALT_B));
        vm.stopBroadcast();
        console.log("LOCAL_EPOCH", state.epoch);
        console.log("LOCAL_COMMIT_DEADLINE", state.commitDeadline);
        console.log("LOCAL_REVEAL_DEADLINE", state.revealDeadline);
    }

    function beginRevealAndReveal() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        vm.startBroadcast(_owner());
        hook.beginReveal();
        vm.stopBroadcast();
        vm.startBroadcast(_alice());
        hook.reveal(_qA(), SALT_A);
        vm.stopBroadcast();
        vm.startBroadcast(_bob());
        hook.reveal(_qB(), SALT_B);
        vm.stopBroadcast();
    }

    function lockCohort() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        vm.startBroadcast(_owner());
        hook.lockCohort();
        vm.stopBroadcast();
        console.log("LOCAL_LOCKED_EPOCH", hook.getState().epoch);
    }

    function applyAllocation() external {
        address owner = _owner();
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LOCAL_ROUTER"));
        MockERC20 token0 = MockERC20(vm.envAddress("LOCAL_TOKEN0"));
        MockERC20 token1 = MockERC20(vm.envAddress("LOCAL_TOKEN1"));
        address swapRouter = vm.envAddress("LOCAL_SWAP_ROUTER");

        vm.startBroadcast(owner);
        token0.mint(address(router), CAPITAL);
        token1.mint(address(router), CAPITAL);
        token0.mint(swapRouter, CAPITAL);
        token1.mint(swapRouter, CAPITAL);
        vm.stopBroadcast();

        PolicyRecord memory policy = hook.getPolicy(hook.getState().epoch);
        AllocationRequest memory request;
        request.qWad = policy.aggregateQWad;
        request.available0 = token0.balanceOf(address(router));
        request.available1 = token1.balanceOf(address(router));
        request.mark0 = 1e18;
        request.mark1 = 1e18;
        request.markDecimals = 18;
        request.quoteDecimals = 18;
        request.markTimestamp = uint64(block.timestamp);
        request.maxMarkAge = 100;
        request.sourceIdentity = keccak256("local-anvil-owner-marks-v1");
        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);

        console.log("LOCAL_REQUEST");
        console.logBytes(abi.encode(request));
        console.log("LOCAL_PLAN");
        console.logBytes(abi.encode(plan));
        vm.startBroadcast(owner);
        FiveRangeApplyReceipt memory receipt = router.applyFiveRangeAllocation(request, plan);
        vm.stopBroadcast();
        require(receipt.activeSetHash != bytes32(0) && receipt.evidenceHash != bytes32(0), "empty evidence");
        console.log("LOCAL_ACTIVE_SET");
        console.logBytes32(receipt.activeSetHash);
        console.log("LOCAL_ALLOCATION_EVIDENCE");
        console.logBytes32(receipt.evidenceHash);
        console.log("LOCAL_APPLICATION_TICK", context.openingTick);
        console.log("LOCAL_TOTAL_AMOUNT0", plan.totalAmount0);
        console.log("LOCAL_TOTAL_AMOUNT1", plan.totalAmount1);
    }

    function swapOne() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        LocalSwapRouter swapRouter = LocalSwapRouter(vm.envAddress("LOCAL_SWAP_ROUTER"));
        vm.startBroadcast(_owner());
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        vm.stopBroadcast();
    }

    function swapTwo() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        LocalSwapRouter swapRouter = LocalSwapRouter(vm.envAddress("LOCAL_SWAP_ROUTER"));
        vm.startBroadcast(_owner());
        swapRouter.swapExactInput(hook.poolKey(), false, 2e18);
        vm.stopBroadcast();
    }

    function closeEpoch() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        vm.startBroadcast(_owner());
        hook.requestClose();
        vm.stopBroadcast();
    }

    function finalizeEpoch() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        vm.startBroadcast(_owner());
        hook.finalizeManual();
        vm.stopBroadcast();
        console.log("LOCAL_FINALIZED_EPOCH", hook.getState().epoch);
    }

    function removeAllocation() external {
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LOCAL_ROUTER"));
        AllocationPlan memory plan = abi.decode(vm.envBytes("LOCAL_PLAN"), (AllocationPlan));
        PlannedPosition[5] memory positions;
        for (uint256 i; i < 5; ++i) {
            positions[i] = plan.legs[i].position;
        }
        vm.startBroadcast(_owner());
        FiveRangeRemovalReceipt memory receipt = router.removeFiveRangeAllocation(1, positions, 0, 0);
        vm.stopBroadcast();
        console.log("LOCAL_REMOVED0", receipt.taken0);
        console.log("LOCAL_REMOVED1", receipt.taken1);
        for (uint256 i; i < 5; ++i) {
            require(receipt.legs[i].liquidityAfter == 0, "live inventory");
        }
    }

    function resetAndReopen() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LOCAL_HOOK"));
        IPoolManager manager = IPoolManager(vm.envAddress("LOCAL_MANAGER"));
        vm.startBroadcast(_owner());
        hook.resetEpoch();
        (, int24 currentTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), currentTick, config.tickSpacing, config.centralHalfWidth
        );
        hook.openEpoch(config, int24(999), gridHash);
        vm.stopBroadcast();
        console.log("LOCAL_REOPENED_EPOCH", hook.getState().epoch);
        console.log("LOCAL_REOPENED_TICK", currentTick);
    }

    function _config() internal view returns (EpochConfig memory config) {
        uint64 openedAt = uint64(block.timestamp);
        config.commitDuration = 10;
        config.revealDuration = 20;
        config.observationDuration = 100;
        config.activationDeadline = openedAt + 100;
        config.fixedCloseCap = openedAt + 200;
        config.callbackGracePeriod = 30;
        config.tickSpacing = TICK_SPACING;
        config.centralHalfWidth = 120;
        config.passiveAnchorWad = 0;
        config.tickSecondsPackingSafety = 1;
    }

    function _commitment(EnsembleHook hook, EpochState memory state, address curator, uint256[5] memory q, bytes32 salt)
        internal
        view
        returns (bytes32)
    {
        return ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            state.epoch,
            state.openingReferenceTick,
            state.gridHash,
            state.rosterHash,
            curator,
            q,
            salt
        );
    }

    function _roster() internal view returns (address[] memory curators, uint256[] memory weights) {
        curators = new address[](2);
        curators[0] = _alice();
        curators[1] = _bob();
        weights = new uint256[](2);
        weights[0] = WAD / 2;
        weights[1] = WAD / 2;
    }

    function _qA() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _owner() internal view returns (address) {
        return vm.envAddress("LOCAL_OWNER");
    }

    function _alice() internal view returns (address) {
        return vm.envAddress("LOCAL_ALICE");
    }

    function _bob() internal view returns (address) {
        return vm.envAddress("LOCAL_BOB");
    }
}
