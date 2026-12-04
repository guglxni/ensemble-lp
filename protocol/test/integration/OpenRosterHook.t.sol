// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {SwapParams} from "v4-core/src/types/PoolOperation.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {OpenRosterMath} from "../../src/open/OpenRosterMath.sol";
import {EnsembleOpenActivator} from "../../src/open/EnsembleOpenActivator.sol";
import {EnsembleOpenHook} from "../../src/open/EnsembleOpenHook.sol";
import {EnsembleOpenScoring} from "../../src/open/EnsembleOpenScoring.sol";
import {OpenAggregateReason} from "../../src/open/OpenRosterTypes.sol";
import {EnsemblePublicSwapRouter} from "../../src/periphery/EnsemblePublicSwapRouter.sol";
import {EpochConfig, EpochState, Phase, WAD} from "../../src/types/EnsembleTypes.sol";

contract OpenRosterHookTest is Test {
    address internal constant OWNER = address(0x1001);
    address internal constant ALICE = address(0x2001);
    address internal constant BOB = address(0x2002);
    address internal constant TRADER = address(0x3001);
    uint24 internal constant FEE = 3000;
    int24 internal constant TICK_SPACING = 60;
    int24 internal constant OPENING_TICK = -120;

    PoolManager internal manager;
    MockERC20 internal token0;
    MockERC20 internal token1;
    EnsembleOpenScoring internal scoring;
    EnsembleOpenActivator internal activator;
    EnsembleOpenHook internal hook;
    EnsemblePublicSwapRouter internal swapRouter;

    function setUp() public {
        vm.warp(1_000_000);
        manager = new PoolManager(address(this));
        MockERC20 tokenA = new MockERC20("Ensemble Open Alpha", "eALPHA", 18);
        MockERC20 tokenB = new MockERC20("Ensemble Open Beta", "eBETA", 18);
        if (address(tokenA) < address(tokenB)) {
            token0 = tokenA;
            token1 = tokenB;
        } else {
            token0 = tokenB;
            token1 = tokenA;
        }
        scoring = new EnsembleOpenScoring();
        activator = new EnsembleOpenActivator(IPoolManager(address(manager)), OWNER);
        bytes memory initCode = abi.encodePacked(
            type(EnsembleOpenHook).creationCode,
            abi.encode(
                IPoolManager(address(manager)),
                address(activator),
                scoring,
                Currency.wrap(address(token0)),
                Currency.wrap(address(token1)),
                FEE,
                TICK_SPACING,
                OWNER
            )
        );
        (bytes32 salt, address predicted) = _mine(initCode);
        hook = new EnsembleOpenHook{salt: salt}(
            IPoolManager(address(manager)),
            address(activator),
            scoring,
            Currency.wrap(address(token0)),
            Currency.wrap(address(token1)),
            FEE,
            TICK_SPACING,
            OWNER
        );
        assertEq(address(hook), predicted);
        assertEq(uint160(address(hook)) & Hooks.ALL_HOOK_MASK, Hooks.AFTER_SWAP_FLAG);
        vm.prank(OWNER);
        activator.setHook(address(hook));
        swapRouter = new EnsemblePublicSwapRouter(IPoolManager(address(manager)));
    }

    function test_permissionsAreAfterSwapOnly() public view {
        Hooks.Permissions memory permissions = hook.getHookPermissions();
        assertTrue(permissions.afterSwap);
        assertFalse(permissions.beforeSwap);
        assertFalse(permissions.beforeSwapReturnDelta);
        assertFalse(permissions.afterSwapReturnDelta);
        assertFalse(permissions.beforeAddLiquidity);
        assertFalse(permissions.afterAddLiquidity);
        assertFalse(permissions.beforeRemoveLiquidity);
        assertFalse(permissions.afterRemoveLiquidity);
    }

    function test_directCallbackAndEarlySwapRevert() public {
        PoolKey memory key = hook.poolKey();
        vm.expectRevert(EnsembleOpenHook.UnauthorizedManager.selector);
        hook.afterSwap(
            address(this),
            key,
            SwapParams({zeroForOne: true, amountSpecified: -1, sqrtPriceLimitX96: 0}),
            BalanceDelta.wrap(0),
            ""
        );
        _initializeAndOpen();
        token0.mint(TRADER, 1e18);
        vm.startPrank(TRADER);
        token0.approve(address(swapRouter), type(uint256).max);
        vm.expectRevert();
        swapRouter.swapExactInput(key, true, 1e6, 0, TRADER, block.timestamp + 60);
        vm.stopPrank();
    }

    function test_threeVisitorsActivateSwapAndScore() public {
        _initializeAndOpen();
        EpochState memory opened = hook.getState();
        _commit(OWNER, _qA(), bytes32(uint256(0xA1)));
        _commit(ALICE, _qB(), bytes32(uint256(0xA2)));
        _commit(BOB, _qC(), bytes32(uint256(0xA3)));
        vm.warp(opened.commitDeadline);
        hook.beginReveal();
        _reveal(OWNER, _qA(), bytes32(uint256(0xA1)));
        _reveal(ALICE, _qB(), bytes32(uint256(0xA2)));
        _reveal(BOB, _qC(), bytes32(uint256(0xA3)));
        vm.warp(opened.revealDeadline);
        hook.lockCohort();
        assertEq(uint256(hook.getPolicy(opened.epoch).reason), uint256(OpenAggregateReason.COHORT_VALID));

        (uint128[5] memory probes, uint256 lambda) = _probes(hook.getPolicy(opened.epoch).aggregateQWad);
        token0.mint(OWNER, 1e24);
        token1.mint(OWNER, 1e24);
        vm.startPrank(OWNER);
        token0.approve(address(activator), type(uint256).max);
        token1.approve(address(activator), type(uint256).max);
        activator.activate(probes, lambda, 1e24, 1e24);
        vm.stopPrank();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.ACTIVE));
        assertEq(hook.getState().observationSwapCount, 0);

        vm.warp(hook.getState().observationStartedAt + 30);
        token0.mint(TRADER, 1e20);
        vm.startPrank(TRADER);
        token0.approve(address(swapRouter), type(uint256).max);
        uint256 outAmt = swapRouter.swapExactInput(hook.poolKey(), true, 1e15, 0, TRADER, block.timestamp + 60);
        vm.stopPrank();
        assertGt(outAmt, 0);
        assertEq(hook.getState().observationSwapCount, 1);

        vm.warp(hook.getState().observationEndsAt);
        hook.requestClose();
        vm.warp(hook.getState().observationEndsAt + hook.getConfig().callbackGracePeriod);
        hook.finalizeManual();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.FINALIZED));
        uint256 weightSum = hook.getForecasterScore(opened.epoch, OWNER).newWeight
            + hook.getForecasterScore(opened.epoch, ALICE).newWeight
            + hook.getForecasterScore(opened.epoch, BOB).newWeight;
        assertEq(weightSum, WAD);
        assertEq(hook.influenceOf(OWNER) + hook.influenceOf(ALICE) + hook.influenceOf(BOB), WAD);
        assertTrue(hook.getEpochScore(opened.epoch).available);
    }

    function _initializeAndOpen() internal {
        vm.startPrank(OWNER);
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        hook.openEpoch(config, int24(0), gridHash);
        vm.stopPrank();
    }

    function _commit(address who, uint256[5] memory q, bytes32 salt) internal {
        EpochState memory state = hook.getState();
        bytes32 commitment = hook.forecastCommitment(
            state.epoch, state.openingReferenceTick, state.gridHash, state.rosterHash, who, q, salt
        );
        vm.prank(who);
        hook.commit(commitment);
    }

    function _reveal(address who, uint256[5] memory q, bytes32 salt) internal {
        vm.prank(who);
        hook.reveal(q, salt);
    }

    function _probes(uint256[5] memory q) internal pure returns (uint128[5] memory probes, uint256 lambda) {
        lambda = 1e18;
        for (uint256 i; i < 5; ++i) {
            uint256 target = i == 2 ? 1e18 : 1;
            uint256 denom = lambda * q[i];
            uint256 probe = (target * 1e36 + denom - 1) / denom;
            while (OpenRosterMath.liquidityForBin(uint128(probe), q[i], lambda) < target) ++probe;
            probes[i] = uint128(probe);
        }
    }

    function _config() internal view returns (EpochConfig memory config) {
        config.commitDuration = 100;
        config.revealDuration = 100;
        config.observationDuration = 200;
        config.activationDeadline = uint64(block.timestamp + 500);
        config.fixedCloseCap = uint64(block.timestamp + 2_000);
        config.callbackGracePeriod = 30;
        config.tickSpacing = TICK_SPACING;
        config.centralHalfWidth = 120;
        config.passiveAnchorWad = 0;
        config.tickSecondsPackingSafety = 1;
    }

    function _mine(bytes memory initCode) internal view returns (bytes32 salt, address predicted) {
        bytes32 initHash = keccak256(initCode);
        for (uint256 i; i < 100_000; ++i) {
            salt = bytes32(i);
            predicted =
                address(uint160(uint256(keccak256(abi.encodePacked(bytes1(0xff), address(this), salt, initHash)))));
            if (uint160(predicted) & Hooks.ALL_HOOK_MASK == Hooks.AFTER_SWAP_FLAG) return (salt, predicted);
        }
        revert("hook salt not found");
    }

    function _qA() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _qC() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
    }
}
