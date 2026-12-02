// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IUnlockCallback} from "v4-core/src/interfaces/callback/IUnlockCallback.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {SwapParams} from "v4-core/src/types/PoolOperation.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {EpochConfig, EpochState, WAD} from "../../src/types/EnsembleTypes.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";

contract TestSwapRouter is IUnlockCallback {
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
        bytes memory result = _manager.unlock(abi.encode(key, params));
        delta = abi.decode(result, (BalanceDelta));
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
            require(MockERC20(Currency.unwrap(currency)).transfer(address(_manager), amount), "transfer failed");
            require(_manager.settle() == amount, "settle mismatch");
        } else {
            _manager.take(currency, address(this), uint256(int256(delta)));
        }
    }
}

abstract contract V4HarnessBase is Test {
    address internal constant OWNER = address(0x1001);
    address internal constant ALICE = address(0x2001);
    address internal constant BOB = address(0x2002);
    uint24 internal constant FEE = 3000;
    int24 internal constant TICK_SPACING = 60;
    int24 internal constant OPENING_TICK = -120;
    uint160 internal constant OPENING_SQRT_PRICE = 79228162514264337593543950336; // tick 0 control, overridden in tests
    bytes32 internal constant SALT_A = bytes32(uint256(0xaaaa));

    PoolManager internal manager;
    MockERC20 internal token0;
    MockERC20 internal token1;
    Currency internal currency0;
    Currency internal currency1;
    EnsembleRouter internal router;
    EnsembleScoring internal scoring;
    EnsembleHook internal hook;

    function setUp() public virtual {
        vm.warp(1000);
        manager = new PoolManager(address(this));
        MockERC20 tokenA = new MockERC20("Synthetic Alpha", "sALPHA", _tokenADecimals());
        MockERC20 tokenB = new MockERC20("Synthetic Beta", "sBETA", _tokenBDecimals());
        if (address(tokenA) < address(tokenB)) {
            token0 = tokenA;
            token1 = tokenB;
        } else {
            token0 = tokenB;
            token1 = tokenA;
        }
        currency0 = Currency.wrap(address(token0));
        currency1 = Currency.wrap(address(token1));
        router = new EnsembleRouter(IPoolManager(address(manager)), OWNER);
        scoring = new EnsembleScoring();
    }

    function _tokenADecimals() internal pure virtual returns (uint8) {
        return 18;
    }

    function _tokenBDecimals() internal pure virtual returns (uint8) {
        return 18;
    }

    function _deployHook() internal returns (EnsembleHook deployed) {
        (address[] memory curators, uint256[] memory weights) = _roster();
        bytes memory initCode = _hookInitCode(curators, weights);
        (bytes32 salt, address predicted) = _mineHookAddress(initCode);
        deployed = new EnsembleHook{salt: salt}(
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
        assertEq(address(deployed), predicted, "CREATE2 hook address");
        assertEq(uint160(address(deployed)) & Hooks.ALL_HOOK_MASK, Hooks.AFTER_SWAP_FLAG, "exact hook flags");
        vm.prank(OWNER);
        router.setHook(address(deployed));
        hook = deployed;
    }

    function _hookInitCode(address[] memory curators, uint256[] memory weights) internal view returns (bytes memory) {
        return abi.encodePacked(
            type(EnsembleHook).creationCode,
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
    }

    function _mineHookAddress(bytes memory initCode) internal view returns (bytes32 salt, address predicted) {
        bytes32 initCodeHash = keccak256(initCode);
        for (uint256 i; i < 100000; ++i) {
            salt = bytes32(i);
            predicted =
                address(uint160(uint256(keccak256(abi.encodePacked(bytes1(0xff), address(this), salt, initCodeHash)))));
            if (uint160(predicted) & Hooks.ALL_HOOK_MASK == Hooks.AFTER_SWAP_FLAG) return (salt, predicted);
        }
        revert("hook salt not found");
    }

    function _initializeAndOpen() internal {
        if (address(hook) == address(0)) _deployHook();
        vm.startPrank(OWNER);
        hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        EpochConfig memory config = _config();
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        hook.openEpoch(config, int24(999), gridHash);
        vm.stopPrank();
    }

    function _config() internal pure returns (EpochConfig memory config) {
        config.commitDuration = 10;
        config.revealDuration = 20;
        config.observationDuration = 100;
        config.activationDeadline = 1100;
        config.fixedCloseCap = 1200;
        config.callbackGracePeriod = 30;
        config.tickSpacing = TICK_SPACING;
        config.centralHalfWidth = 120;
        config.passiveAnchorWad = 0;
        config.tickSecondsPackingSafety = 1;
    }

    function _roster() internal pure returns (address[] memory curators, uint256[] memory weights) {
        curators = new address[](2);
        curators[0] = ALICE;
        curators[1] = BOB;
        weights = new uint256[](2);
        weights[0] = WAD / 2;
        weights[1] = WAD / 2;
    }

    function _q() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _lockSingle() internal {
        uint256[5] memory q = _q();
        EpochState memory state = hook.getState();
        bytes32 commitment = ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            state.epoch,
            state.openingReferenceTick,
            state.gridHash,
            state.rosterHash,
            ALICE,
            q,
            SALT_A
        );
        vm.prank(ALICE);
        hook.commit(commitment);
        vm.warp(1010);
        hook.beginReveal();
        vm.prank(ALICE);
        hook.reveal(q, SALT_A);
        vm.warp(1030);
        hook.lockCohort();
    }

    function _applyDefaultCenter() internal {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
    }
}
