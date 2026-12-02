// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {console} from "forge-std/console.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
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
import {LocalSwapRouter} from "./LocalDemo.s.sol";

/// @notice Staged testnet lifecycle against a canonical Uniswap v4 PoolManager.
/// @dev Testnet only. Tokens are disposable mintable mocks, marks are owner-supplied demo inputs and the swap helper is
///      a minimal PoolManager unlock callback. Stages are separate calls so an off-chain runner can wait for real
///      block timestamps between phases. Every stage reads its identities from `LIVE_*` environment variables.
contract TestnetDemo is Script {
    uint24 internal constant FEE = 3000;
    int24 internal constant TICK_SPACING = 60;
    int24 internal constant OPENING_TICK = -120;
    uint256 internal constant CAPITAL = 1e22;
    bytes32 internal constant SALT_A = bytes32(uint256(0xaaaa));
    bytes32 internal constant SALT_B = bytes32(uint256(0xbbbb));

    function deployCore() external {
        address owner = _owner();
        IPoolManager manager = IPoolManager(vm.envAddress("LIVE_MANAGER"));
        require(address(manager).code.length != 0, "manager has no code");

        vm.startBroadcast(owner);
        MockERC20 tokenA = new MockERC20("EnsembleLP Alpha", "eALPHA", 18);
        MockERC20 tokenB = new MockERC20("EnsembleLP Beta", "eBETA", 18);
        EnsembleRouter router = new EnsembleRouter(manager, owner);
        EnsembleScoring scoring = new EnsembleScoring();
        vm.stopBroadcast();

        (MockERC20 token0, MockERC20 token1) = address(tokenA) < address(tokenB) ? (tokenA, tokenB) : (tokenB, tokenA);
        console.log("LIVE_CHAIN_ID", block.chainid);
        console.log("LIVE_TOKEN_A", address(tokenA));
        console.log("LIVE_TOKEN_B", address(tokenB));
        console.log("LIVE_TOKEN0", address(token0));
        console.log("LIVE_TOKEN1", address(token1));
        console.log("LIVE_ROUTER", address(router));
        console.log("LIVE_SCORING", address(scoring));
    }

    function logHookInitCode() external view {
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes memory initCode = abi.encodePacked(
            type(EnsembleHook).creationCode,
            abi.encode(
                IPoolManager(vm.envAddress("LIVE_MANAGER")),
                vm.envAddress("LIVE_ROUTER"),
                EnsembleScoring(vm.envAddress("LIVE_SCORING")),
                Currency.wrap(vm.envAddress("LIVE_TOKEN0")),
                Currency.wrap(vm.envAddress("LIVE_TOKEN1")),
                FEE,
                TICK_SPACING,
                _owner(),
                curators,
                weights
            )
        );
        console.log("LIVE_HOOK_INITCODE");
        console.logBytes(initCode);
    }

    function deployHook() external {
        address owner = _owner();
        IPoolManager manager = IPoolManager(vm.envAddress("LIVE_MANAGER"));
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LIVE_ROUTER"));
        EnsembleScoring scoring = EnsembleScoring(vm.envAddress("LIVE_SCORING"));
        Currency currency0 = Currency.wrap(vm.envAddress("LIVE_TOKEN0"));
        Currency currency1 = Currency.wrap(vm.envAddress("LIVE_TOKEN1"));
        bytes32 salt = vm.envBytes32("LIVE_HOOK_SALT");
        address predicted = vm.envAddress("LIVE_HOOK_PREDICTED");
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

        console.log("LIVE_HOOK", address(hook));
        console.log("LIVE_SWAP_ROUTER", address(swapRouter));
        console.log("LIVE_POOL_ID");
        console.logBytes32(hook.poolId());
    }

    // Each state-dependent step is its own script call: with node-side gas estimation every transaction in a call is
    // estimated before the first is mined, so dependent transactions must not share a call.
    function initializePool() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        int24 actualTick = hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        vm.stopBroadcast();
        require(actualTick == OPENING_TICK, "opening tick");
    }

    function openEpoch() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.startBroadcast(_owner());
        hook.openEpoch(config, int24(999), gridHash);
        vm.stopBroadcast();
    }

    function commitAlice() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        EpochState memory state = hook.getState();
        vm.startBroadcast(_alice());
        hook.commit(_commitment(hook, state, _alice(), _qA(), SALT_A));
        vm.stopBroadcast();
    }

    function commitBob() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        EpochState memory state = hook.getState();
        vm.startBroadcast(_bob());
        hook.commit(_commitment(hook, state, _bob(), _qB(), SALT_B));
        vm.stopBroadcast();
    }

    function beginReveal() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.beginReveal();
        vm.stopBroadcast();
    }

    function revealAlice() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_alice());
        hook.reveal(_qA(), SALT_A);
        vm.stopBroadcast();
    }

    function revealBob() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_bob());
        hook.reveal(_qB(), SALT_B);
        vm.stopBroadcast();
    }

    function lockCohort() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.lockCohort();
        vm.stopBroadcast();
        console.log("LIVE_LOCKED_EPOCH", hook.getState().epoch);
    }

    function mintInventory() external {
        MockERC20 token0 = MockERC20(vm.envAddress("LIVE_TOKEN0"));
        MockERC20 token1 = MockERC20(vm.envAddress("LIVE_TOKEN1"));
        address router = vm.envAddress("LIVE_ROUTER");
        address swapRouter = vm.envAddress("LIVE_SWAP_ROUTER");
        vm.startBroadcast(_owner());
        token0.mint(router, CAPITAL);
        token1.mint(router, CAPITAL);
        token0.mint(swapRouter, CAPITAL);
        token1.mint(swapRouter, CAPITAL);
        vm.stopBroadcast();
    }

    function applyAllocation() external {
        address owner = _owner();
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LIVE_ROUTER"));
        MockERC20 token0 = MockERC20(vm.envAddress("LIVE_TOKEN0"));
        MockERC20 token1 = MockERC20(vm.envAddress("LIVE_TOKEN1"));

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
        request.maxMarkAge = 900;
        request.sourceIdentity = keccak256("testnet-owner-marks-v1");
        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);

        console.log("LIVE_PLAN");
        console.logBytes(abi.encode(plan));
        vm.startBroadcast(owner);
        FiveRangeApplyReceipt memory receipt = router.applyFiveRangeAllocation(request, plan);
        vm.stopBroadcast();
        require(receipt.activeSetHash != bytes32(0) && receipt.evidenceHash != bytes32(0), "empty evidence");
        console.log("LIVE_ACTIVE_SET");
        console.logBytes32(receipt.activeSetHash);
        console.log("LIVE_ALLOCATION_EVIDENCE");
        console.logBytes32(receipt.evidenceHash);
        console.log("LIVE_APPLICATION_TICK", context.openingTick);
        console.log("LIVE_TOTAL_AMOUNT0", plan.totalAmount0);
        console.log("LIVE_TOTAL_AMOUNT1", plan.totalAmount1);
    }

    function swapOne() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        LocalSwapRouter swapRouter = LocalSwapRouter(vm.envAddress("LIVE_SWAP_ROUTER"));
        vm.startBroadcast(_owner());
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        vm.stopBroadcast();
    }

    function swapTwo() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        LocalSwapRouter swapRouter = LocalSwapRouter(vm.envAddress("LIVE_SWAP_ROUTER"));
        vm.startBroadcast(_owner());
        swapRouter.swapExactInput(hook.poolKey(), false, 2e18);
        vm.stopBroadcast();
    }

    function closeEpoch() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.requestClose();
        vm.stopBroadcast();
    }

    function finalizeEpoch() external {
        EnsembleHook hook = EnsembleHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.finalizeManual();
        vm.stopBroadcast();
        console.log("LIVE_FINALIZED_EPOCH", hook.getState().epoch);
    }

    function removeAllocation() external {
        EnsembleRouter router = EnsembleRouter(vm.envAddress("LIVE_ROUTER"));
        AllocationPlan memory plan = abi.decode(vm.envBytes("LIVE_PLAN"), (AllocationPlan));
        PlannedPosition[5] memory positions;
        for (uint256 i; i < 5; ++i) {
            positions[i] = plan.legs[i].position;
        }
        vm.startBroadcast(_owner());
        FiveRangeRemovalReceipt memory receipt = router.removeFiveRangeAllocation(1, positions, 0, 0);
        vm.stopBroadcast();
        console.log("LIVE_REMOVED0", receipt.taken0);
        console.log("LIVE_REMOVED1", receipt.taken1);
        for (uint256 i; i < 5; ++i) {
            require(receipt.legs[i].liquidityAfter == 0, "live inventory");
        }
    }

    function _config() internal view returns (EpochConfig memory config) {
        uint64 openedAt = uint64(block.timestamp);
        config.commitDuration = uint64(vm.envOr("LIVE_COMMIT_SECONDS", uint256(420)));
        config.revealDuration = uint64(vm.envOr("LIVE_REVEAL_SECONDS", uint256(480)));
        config.observationDuration = uint64(vm.envOr("LIVE_OBSERVATION_SECONDS", uint256(420)));
        config.activationDeadline = openedAt + uint64(vm.envOr("LIVE_ACTIVATION_SECONDS", uint256(1800)));
        config.fixedCloseCap = openedAt + uint64(vm.envOr("LIVE_CLOSE_CAP_SECONDS", uint256(3000)));
        config.callbackGracePeriod = uint64(vm.envOr("LIVE_GRACE_SECONDS", uint256(30)));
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
        return vm.envAddress("LIVE_OWNER");
    }

    function _alice() internal view returns (address) {
        return vm.envAddress("LIVE_ALICE");
    }

    function _bob() internal view returns (address) {
        return vm.envAddress("LIVE_BOB");
    }
}
