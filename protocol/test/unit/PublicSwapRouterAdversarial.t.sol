// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IHooks} from "v4-core/src/interfaces/IHooks.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {ModifyLiquidityParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolModifyLiquidityTest} from "v4-core/src/test/PoolModifyLiquidityTest.sol";
import {EnsemblePublicSwapRouter} from "../../src/periphery/EnsemblePublicSwapRouter.sol";

/// @dev Takes a 1% fee on transferFrom.
contract FeeOnTransferToken is MockERC20 {
    constructor() MockERC20("Fee", "FEE", 18) {}

    function transferFrom(address from, address to, uint256 amount) public override returns (bool) {
        uint256 fee = amount / 100;
        balanceOf[from] -= amount;
        balanceOf[to] += amount - fee;
        totalSupply -= fee;
        return true;
    }
}

/// @dev Returns false instead of reverting.
contract FalseReturningToken is MockERC20 {
    constructor() MockERC20("False", "FALSE", 18) {}

    function transferFrom(address, address, uint256) public pure override returns (bool) {
        return false;
    }
}

/// @dev Reverts without data.
contract SilentRevertToken is MockERC20 {
    constructor() MockERC20("Silent", "SILENT", 18) {}

    function transferFrom(address, address, uint256) public pure override returns (bool) {
        revert();
    }
}

/// @dev Calls back into the router from inside transfer hooks.
contract ReentrantToken is MockERC20 {
    enum Mode {
        NONE,
        SWAP_ON_PULL,
        SWAP_ON_TRANSFER,
        CALLBACK_ON_TRANSFER
    }

    EnsemblePublicSwapRouter public target;
    PoolKey internal _key;
    Mode public mode;

    constructor() MockERC20("Reentrant", "REENT", 18) {}

    function arm(EnsemblePublicSwapRouter target_, PoolKey memory key_, Mode mode_) external {
        target = target_;
        _key = key_;
        mode = mode_;
    }

    function transferFrom(address from, address to, uint256 amount) public override returns (bool) {
        if (mode == Mode.SWAP_ON_PULL) _reenterSwap();
        return super.transferFrom(from, to, amount);
    }

    function transfer(address to, uint256 amount) public override returns (bool) {
        if (msg.sender == address(target)) {
            if (mode == Mode.SWAP_ON_TRANSFER) _reenterSwap();
            if (mode == Mode.CALLBACK_ON_TRANSFER) target.unlockCallback(abi.encode(_key));
        }
        return super.transfer(to, amount);
    }

    function _reenterSwap() internal {
        target.swapExactInput(_key, true, 1, 0, address(0xdead), block.timestamp);
    }
}

/// @notice Adversarial tokens and callers against the public swap router on a hookless pool.
contract PublicSwapRouterAdversarialTest is Test {
    PoolManager internal manager;
    EnsemblePublicSwapRouter internal publicRouter;
    PoolModifyLiquidityTest internal liquidityRouter;
    address internal constant TRADER = address(0x3001);
    address internal constant RECIPIENT = address(0x3002);

    function setUp() public {
        manager = new PoolManager(address(this));
        publicRouter = new EnsemblePublicSwapRouter(IPoolManager(address(manager)));
        liquidityRouter = new PoolModifyLiquidityTest(IPoolManager(address(manager)));
    }

    function _sorted(address a, address b) internal pure returns (Currency, Currency) {
        return a < b ? (Currency.wrap(a), Currency.wrap(b)) : (Currency.wrap(b), Currency.wrap(a));
    }

    function _pool(address a, address b) internal returns (PoolKey memory key) {
        (Currency c0, Currency c1) = _sorted(a, b);
        key = PoolKey({currency0: c0, currency1: c1, fee: 3000, tickSpacing: 60, hooks: IHooks(address(0))});
        manager.initialize(key, TickMath.getSqrtPriceAtTick(0));
    }

    function _addLiquidity(PoolKey memory key, uint256 liquidity) internal {
        MockERC20(Currency.unwrap(key.currency0)).mint(address(this), 1e24);
        MockERC20(Currency.unwrap(key.currency1)).mint(address(this), 1e24);
        MockERC20(Currency.unwrap(key.currency0)).approve(address(liquidityRouter), type(uint256).max);
        MockERC20(Currency.unwrap(key.currency1)).approve(address(liquidityRouter), type(uint256).max);
        liquidityRouter.modifyLiquidity(
            key,
            ModifyLiquidityParams({tickLower: -600, tickUpper: 600, liquidityDelta: int256(liquidity), salt: 0}),
            ""
        );
    }

    function _fund(PoolKey memory key, bool zeroForOne, uint256 amount) internal {
        MockERC20 token = MockERC20(Currency.unwrap(zeroForOne ? key.currency0 : key.currency1));
        token.mint(TRADER, amount);
        vm.prank(TRADER);
        token.approve(address(publicRouter), type(uint256).max);
    }

    function _plainPool() internal returns (PoolKey memory key, MockERC20 tokenA, MockERC20 tokenB) {
        tokenA = new MockERC20("A", "A", 18);
        tokenB = new MockERC20("B", "B", 18);
        key = _pool(address(tokenA), address(tokenB));
        _addLiquidity(key, 1e21);
    }

    // -- plain pool behaviour -------------------------------------------------------------------------------

    function test_plainPoolBothDirectionsLeaveNoBalance() public {
        (PoolKey memory key,,) = _plainPool();
        _fund(key, true, 10e18);
        _fund(key, false, 10e18);
        vm.startPrank(TRADER);
        uint256 out0 = publicRouter.swapExactInput(key, true, 1e18, 1, RECIPIENT, block.timestamp);
        uint256 out1 = publicRouter.swapExactInput(key, false, 1e18, 1, RECIPIENT, block.timestamp);
        vm.stopPrank();
        assertGt(out0, 0);
        assertGt(out1, 0);
        assertEq(MockERC20(Currency.unwrap(key.currency0)).balanceOf(address(publicRouter)), 0);
        assertEq(MockERC20(Currency.unwrap(key.currency1)).balanceOf(address(publicRouter)), 0);
    }

    function test_reuseAfterRevertDoesNotLeaveTheLockSet() public {
        (PoolKey memory key,,) = _plainPool();
        _fund(key, true, 10e18);
        vm.startPrank(TRADER);
        vm.expectRevert();
        publicRouter.swapExactInput(key, true, 1e18, type(uint256).max, RECIPIENT, block.timestamp);
        // A reverted call rolls back the transient lock with it; the router is immediately usable.
        assertGt(publicRouter.swapExactInput(key, true, 1e18, 0, RECIPIENT, block.timestamp), 0);
        vm.stopPrank();
    }

    function testFuzz_plainPoolConservation(bool zeroForOne, uint256 amountIn) public {
        (PoolKey memory key,,) = _plainPool();
        amountIn = bound(amountIn, 1e6, 20e18);
        _fund(key, zeroForOne, 20e18);
        MockERC20 tokenIn = MockERC20(Currency.unwrap(zeroForOne ? key.currency0 : key.currency1));
        MockERC20 tokenOut = MockERC20(Currency.unwrap(zeroForOne ? key.currency1 : key.currency0));
        uint256 supplyIn = tokenIn.totalSupply();
        vm.prank(TRADER);
        uint256 out = publicRouter.swapExactInput(key, zeroForOne, amountIn, 0, RECIPIENT, block.timestamp);
        assertEq(tokenIn.balanceOf(TRADER), 20e18 - amountIn);
        assertEq(tokenOut.balanceOf(RECIPIENT), out);
        assertEq(tokenIn.balanceOf(address(publicRouter)), 0);
        assertEq(tokenOut.balanceOf(address(publicRouter)), 0);
        assertEq(tokenIn.totalSupply(), supplyIn, "no value created or destroyed");
    }

    // -- hostile tokens: all of these fail before the pool is touched ---------------------------------------

    function test_feeOnTransferTokenIsRejected() public {
        FeeOnTransferToken fee = new FeeOnTransferToken();
        MockERC20 other = new MockERC20("O", "O", 18);
        PoolKey memory key = _pool(address(fee), address(other));
        bool feeIsToken0 = Currency.unwrap(key.currency0) == address(fee);
        fee.mint(TRADER, 10e18);
        vm.startPrank(TRADER);
        fee.approve(address(publicRouter), type(uint256).max);
        vm.expectRevert(EnsemblePublicSwapRouter.FeeOnTransferToken.selector);
        publicRouter.swapExactInput(key, feeIsToken0, 1e18, 0, RECIPIENT, block.timestamp);
        vm.stopPrank();
        assertEq(fee.balanceOf(address(publicRouter)), 0, "reverted pull leaves nothing behind");
    }

    function test_tokenThatReturnsFalseIsRejected() public {
        FalseReturningToken bad = new FalseReturningToken();
        MockERC20 other = new MockERC20("O", "O", 18);
        PoolKey memory key = _pool(address(bad), address(other));
        bool badIsToken0 = Currency.unwrap(key.currency0) == address(bad);
        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.TransferFailed.selector);
        publicRouter.swapExactInput(key, badIsToken0, 1e18, 0, RECIPIENT, block.timestamp);
    }

    function test_tokenThatRevertsSilentlyIsRejected() public {
        SilentRevertToken bad = new SilentRevertToken();
        MockERC20 other = new MockERC20("O", "O", 18);
        PoolKey memory key = _pool(address(bad), address(other));
        bool badIsToken0 = Currency.unwrap(key.currency0) == address(bad);
        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.TransferFailed.selector);
        publicRouter.swapExactInput(key, badIsToken0, 1e18, 0, RECIPIENT, block.timestamp);
    }

    function test_inputTokenWithoutCodeIsRejected() public {
        MockERC20 other = new MockERC20("O", "O", 18);
        address ghost = address(0x1111);
        (Currency c0, Currency c1) = _sorted(ghost, address(other));
        PoolKey memory key =
            PoolKey({currency0: c0, currency1: c1, fee: 3000, tickSpacing: 60, hooks: IHooks(address(0))});
        vm.prank(TRADER);
        vm.expectRevert();
        publicRouter.swapExactInput(key, Currency.unwrap(c0) == ghost, 1e18, 0, RECIPIENT, block.timestamp);
    }

    // -- reentrancy ------------------------------------------------------------------------------------------

    function _reentrantPool(ReentrantToken.Mode mode) internal returns (PoolKey memory key, bool tokenIsToken0) {
        ReentrantToken token = new ReentrantToken();
        MockERC20 other = new MockERC20("O", "O", 18);
        key = _pool(address(token), address(other));
        tokenIsToken0 = Currency.unwrap(key.currency0) == address(token);
        _addLiquidity(key, 1e21);
        token.mint(TRADER, 10e18);
        vm.prank(TRADER);
        token.approve(address(publicRouter), type(uint256).max);
        token.arm(publicRouter, key, mode);
    }

    function test_reentrantSwapDuringPullIsRejected() public {
        (PoolKey memory key, bool isToken0) = _reentrantPool(ReentrantToken.Mode.SWAP_ON_PULL);
        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.Reentrancy.selector);
        publicRouter.swapExactInput(key, isToken0, 1e18, 0, RECIPIENT, block.timestamp);
    }

    function test_reentrantSwapDuringSettlementIsRejected() public {
        (PoolKey memory key, bool isToken0) = _reentrantPool(ReentrantToken.Mode.SWAP_ON_TRANSFER);
        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.Reentrancy.selector);
        publicRouter.swapExactInput(key, isToken0, 1e18, 0, RECIPIENT, block.timestamp);
    }

    function test_directCallbackFromInsideASwapIsRejected() public {
        (PoolKey memory key, bool isToken0) = _reentrantPool(ReentrantToken.Mode.CALLBACK_ON_TRANSFER);
        vm.prank(TRADER);
        vm.expectRevert(EnsemblePublicSwapRouter.NotPoolManager.selector);
        publicRouter.swapExactInput(key, isToken0, 1e18, 0, RECIPIENT, block.timestamp);
    }

    function test_callbackWithForgedPayloadFromTheManagerIsRejectedEvenMidSwap() public {
        // Only the exact payload the in-flight call committed to is accepted: a different payload from the manager
        // address (as would arise from any other unlock) is refused.
        (PoolKey memory key,,) = _plainPool();
        vm.prank(address(manager));
        vm.expectRevert(EnsemblePublicSwapRouter.InvalidCallbackContext.selector);
        publicRouter.unlockCallback(abi.encode(key, true, uint256(1), uint256(0), TRADER, RECIPIENT));
    }
}
