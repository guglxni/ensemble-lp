// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IHooks} from "v4-core/src/interfaces/IHooks.sol";
import {FixedPoint128} from "v4-core/src/libraries/FixedPoint128.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {SqrtPriceMath} from "v4-core/src/libraries/SqrtPriceMath.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {TestSwapRouter} from "./V4HarnessBase.t.sol";
import {
    ExitPreflightLegReceipt,
    ExitPreflightPosition,
    ExitPreflightReceipt,
    ExitPreflightRequest,
    ExitPreflightRouter,
    IExitPreflightClaimSource
} from "../fixtures/ExitPreflightRouter.sol";

contract ExitPreflightClaimSource is IExitPreflightClaimSource {
    error ClaimUnavailable();

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    MockERC20 public immutable token0;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    MockERC20 public immutable token1;
    uint256 public mode;

    constructor(MockERC20 token0_, MockERC20 token1_) {
        token0 = token0_;
        token1 = token1_;
    }

    function setMode(uint256 mode_) external {
        mode = mode_;
    }

    function collect(Currency currency, uint256 expectedAmount) external returns (uint256 collected) {
        if (mode == 1) revert ClaimUnavailable();
        collected = mode == 2 && expectedAmount != 0 ? expectedAmount - 1 : expectedAmount;
        MockERC20 token = Currency.unwrap(currency) == address(token0) ? token0 : token1;
        require(Currency.unwrap(currency) == address(token0) || Currency.unwrap(currency) == address(token1));
        if (collected != 0) require(token.transfer(msg.sender, collected), "claim transfer failed");
    }
}

abstract contract ExitPreflightHarness is Test {
    uint24 internal constant FEE = 3000;
    int24 internal constant TICK_SPACING = 60;
    address internal constant RECIPIENT = address(0x5101);
    address internal constant OBLIGATION_RECIPIENT = address(0x5102);
    uint256 internal constant FREE_CASH0 = 1001;
    uint256 internal constant FREE_CASH1 = 2003;
    uint256 internal constant CLAIM0 = 107;
    uint256 internal constant CLAIM1 = 211;
    uint256 internal constant OBLIGATION0 = 7;
    uint256 internal constant OBLIGATION1 = 11;

    struct ExpectedLeg {
        uint128 liquidityBefore;
        uint128 liquidityBurn;
        uint256 fee0;
        uint256 fee1;
        uint256 principal0;
        uint256 principal1;
    }

    struct PositionState {
        uint128 liquidity;
        uint256 feeGrowthInside0LastX128;
        uint256 feeGrowthInside1LastX128;
    }

    struct BalanceState {
        uint256 probe0;
        uint256 probe1;
        uint256 manager0;
        uint256 manager1;
        uint256 recipient0;
        uint256 recipient1;
        uint256 obligation0;
        uint256 obligation1;
        uint256 source0;
        uint256 source1;
    }

    PoolManager internal manager;
    MockERC20 internal token0;
    MockERC20 internal token1;
    PoolKey internal key;
    ExitPreflightRouter internal probe;
    TestSwapRouter internal swapRouter;
    ExitPreflightClaimSource internal claimSource;

    function setUp() public virtual {
        _initializeFixture();
    }

    function _decimals() internal pure virtual returns (uint8, uint8) {
        return (18, 18);
    }

    function _initializeFixture() internal {
        (uint8 decimalsA, uint8 decimalsB) = _decimals();
        manager = new PoolManager(address(this));
        MockERC20 tokenA = new MockERC20("Synthetic Exit Alpha", "sEXITA", decimalsA);
        MockERC20 tokenB = new MockERC20("Synthetic Exit Beta", "sEXITB", decimalsB);
        if (address(tokenA) < address(tokenB)) {
            token0 = tokenA;
            token1 = tokenB;
        } else {
            token0 = tokenB;
            token1 = tokenA;
        }
        key = PoolKey({
            currency0: Currency.wrap(address(token0)),
            currency1: Currency.wrap(address(token1)),
            fee: FEE,
            tickSpacing: TICK_SPACING,
            hooks: IHooks(address(0))
        });
        manager.initialize(key, TickMath.getSqrtPriceAtTick(0));
        probe = new ExitPreflightRouter(IPoolManager(address(manager)));
        swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        claimSource = new ExitPreflightClaimSource(token0, token1);
    }

    function _positions(uint256 count)
        internal
        pure
        returns (ExitPreflightPosition[] memory positions, uint128[] memory liquidity)
    {
        positions = new ExitPreflightPosition[](count);
        liquidity = new uint128[](count);
        for (uint256 i; i < count; ++i) {
            // forge-lint: disable-next-line(unsafe-typecast)
            int24 width = int24(uint24(600 * (count - i)));
            positions[i] = ExitPreflightPosition({lower: -width, upper: width, salt: bytes32(uint256(0x51000) + i)});
            // Every partial burn has a nonzero floor residue for B=25,T=100.
            // The fixture bounds count to six and i to 0..5, far below uint128.max.
            // forge-lint: disable-next-line(unsafe-typecast)
            liquidity[i] = uint128(1e18 + i * 1e15 + 3);
        }
    }

    function _setup(uint256 count)
        internal
        returns (ExitPreflightPosition[] memory positions, uint128[] memory liquidity)
    {
        (positions, liquidity) = _positions(count);
        token0.mint(address(probe), 1e22);
        token1.mint(address(probe), 1e22);
        probe.setup(key, positions, liquidity);
        for (uint256 i; i < count; ++i) {
            (uint128 owned,,) = StateLibrary.getPositionInfo(
                manager,
                PoolId.wrap(probe.poolId()),
                address(probe),
                positions[i].lower,
                positions[i].upper,
                positions[i].salt
            );
            (uint128 wrongOwner,,) = StateLibrary.getPositionInfo(
                manager,
                PoolId.wrap(probe.poolId()),
                address(this),
                positions[i].lower,
                positions[i].upper,
                positions[i].salt
            );
            assertEq(owned, liquidity[i]);
            assertEq(wrongOwner, 0);
        }
    }

    function _generateFees(uint256 amount, bool requireWideCrossing) internal {
        token0.mint(address(swapRouter), 2e21);
        token1.mint(address(swapRouter), 2e21);
        // Both call sites use positive amounts <=1e20, so the signed conversion is exact.
        // forge-lint: disable-next-line(unsafe-typecast)
        swapRouter.swapExactInput(key, true, -int256(amount));
        (, int24 firstTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(probe.poolId()));
        // forge-lint: disable-next-line(unsafe-typecast)
        swapRouter.swapExactInput(key, false, -int256(amount));
        (, int24 secondTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(probe.poolId()));
        assertNotEq(firstTick, secondTick);
        if (requireWideCrossing) {
            assertLt(firstTick, -3000, "high-work swap crossed every lower initialized tick");
            assertGt(secondTick, firstTick, "opposite swap crossed back through initialized ranges");
        }
    }

    function _prepareCashClaimsAndObligations() internal {
        token0.burn(address(probe), token0.balanceOf(address(probe)) - FREE_CASH0);
        token1.burn(address(probe), token1.balanceOf(address(probe)) - FREE_CASH1);
        token0.mint(address(claimSource), CLAIM0);
        token1.mint(address(claimSource), CLAIM1);
    }

    function _request(ExitPreflightPosition[] memory positions, uint256 sharesBurned, uint256 totalSharesBefore)
        internal
        view
        returns (ExitPreflightRequest memory request)
    {
        request.key = key;
        request.positions = positions;
        request.sharesBurned = sharesBurned;
        request.totalSharesBefore = totalSharesBefore;
        request.recipient = RECIPIENT;
        request.claimSource = claimSource;
        request.expectedClaim0 = CLAIM0;
        request.expectedClaim1 = CLAIM1;
        request.namedObligation0 = OBLIGATION0;
        request.namedObligation1 = OBLIGATION1;
        request.obligationRecipient = OBLIGATION_RECIPIENT;
    }

    function _copyRequest(ExitPreflightRequest memory request) internal pure returns (ExitPreflightRequest memory) {
        return abi.decode(abi.encode(request), (ExitPreflightRequest));
    }

    function _expectedLegs(ExitPreflightPosition[] memory positions, uint256 sharesBurned, uint256 totalSharesBefore)
        internal
        view
        returns (ExpectedLeg[] memory expected)
    {
        expected = new ExpectedLeg[](positions.length);
        (uint160 sqrtPriceX96,,,) = StateLibrary.getSlot0(manager, PoolId.wrap(probe.poolId()));
        for (uint256 i; i < positions.length; ++i) {
            ExitPreflightPosition memory position = positions[i];
            (uint128 liquidityBefore, uint256 feeGrowthInside0LastX128, uint256 feeGrowthInside1LastX128) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(probe.poolId()), address(probe), position.lower, position.upper, position.salt
            );
            (uint256 inside0, uint256 inside1) =
                StateLibrary.getFeeGrowthInside(manager, PoolId.wrap(probe.poolId()), position.lower, position.upper);
            ExpectedLeg memory leg;
            leg.liquidityBefore = liquidityBefore;
            leg.liquidityBurn = sharesBurned == totalSharesBefore
                ? liquidityBefore
                : uint128(FullMath.mulDiv(sharesBurned, liquidityBefore, totalSharesBefore));
            leg.fee0 = FullMath.mulDiv(inside0 - feeGrowthInside0LastX128, liquidityBefore, FixedPoint128.Q128);
            leg.fee1 = FullMath.mulDiv(inside1 - feeGrowthInside1LastX128, liquidityBefore, FixedPoint128.Q128);
            (leg.principal0, leg.principal1) = _principal(position, leg.liquidityBurn, sqrtPriceX96);
            expected[i] = leg;
        }
    }

    function _principal(ExitPreflightPosition memory position, uint128 liquidity, uint160 sqrtPriceX96)
        internal
        pure
        returns (uint256 amount0, uint256 amount1)
    {
        uint160 sqrtLower = TickMath.getSqrtPriceAtTick(position.lower);
        uint160 sqrtUpper = TickMath.getSqrtPriceAtTick(position.upper);
        if (sqrtPriceX96 < sqrtLower) {
            return (SqrtPriceMath.getAmount0Delta(sqrtLower, sqrtUpper, liquidity, false), 0);
        }
        if (sqrtPriceX96 < sqrtUpper) {
            return (
                SqrtPriceMath.getAmount0Delta(sqrtPriceX96, sqrtUpper, liquidity, false),
                SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtPriceX96, liquidity, false)
            );
        }
        return (0, SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtUpper, liquidity, false));
    }

    function _positionStates(ExitPreflightPosition[] memory positions)
        internal
        view
        returns (PositionState[] memory states)
    {
        states = new PositionState[](positions.length);
        for (uint256 i; i < positions.length; ++i) {
            (states[i].liquidity, states[i].feeGrowthInside0LastX128, states[i].feeGrowthInside1LastX128) =
                StateLibrary.getPositionInfo(
                    manager,
                    PoolId.wrap(probe.poolId()),
                    address(probe),
                    positions[i].lower,
                    positions[i].upper,
                    positions[i].salt
                );
        }
    }

    function _balances() internal view returns (BalanceState memory state) {
        state.probe0 = token0.balanceOf(address(probe));
        state.probe1 = token1.balanceOf(address(probe));
        state.manager0 = token0.balanceOf(address(manager));
        state.manager1 = token1.balanceOf(address(manager));
        state.recipient0 = token0.balanceOf(RECIPIENT);
        state.recipient1 = token1.balanceOf(RECIPIENT);
        state.obligation0 = token0.balanceOf(OBLIGATION_RECIPIENT);
        state.obligation1 = token1.balanceOf(OBLIGATION_RECIPIENT);
        state.source0 = token0.balanceOf(address(claimSource));
        state.source1 = token1.balanceOf(address(claimSource));
    }

    function _assertUnchanged(
        ExitPreflightPosition[] memory positions,
        PositionState[] memory positionStates,
        BalanceState memory balances
    ) internal view {
        assertEq(keccak256(abi.encode(_positionStates(positions))), keccak256(abi.encode(positionStates)));
        assertEq(keccak256(abi.encode(_balances())), keccak256(abi.encode(balances)));
    }

    function _expectedPayout(
        ExpectedLeg[] memory expected,
        ExitPreflightRequest memory request,
        BalanceState memory before
    ) internal pure returns (uint256 payout0, uint256 payout1) {
        uint256 netCash0 = before.probe0 + request.expectedClaim0 - request.namedObligation0;
        uint256 netCash1 = before.probe1 + request.expectedClaim1 - request.namedObligation1;
        payout0 = FullMath.mulDiv(request.sharesBurned, netCash0, request.totalSharesBefore);
        payout1 = FullMath.mulDiv(request.sharesBurned, netCash1, request.totalSharesBefore);
        for (uint256 i; i < expected.length; ++i) {
            payout0 += expected[i].principal0
            + FullMath.mulDiv(request.sharesBurned, expected[i].fee0, request.totalSharesBefore);
            payout1 += expected[i].principal1
            + FullMath.mulDiv(request.sharesBurned, expected[i].fee1, request.totalSharesBefore);
        }
    }

    function _assertReceipt(
        ExitPreflightRequest memory request,
        ExpectedLeg[] memory expected,
        BalanceState memory before,
        ExitPreflightReceipt memory receipt
    ) internal view {
        assertEq(receipt.preExitFreeCash0, before.probe0);
        assertEq(receipt.preExitFreeCash1, before.probe1);
        assertEq(receipt.collectedNonPositionClaim0, request.expectedClaim0);
        assertEq(receipt.collectedNonPositionClaim1, request.expectedClaim1);
        assertEq(receipt.namedObligation0, request.namedObligation0);
        assertEq(receipt.namedObligation1, request.namedObligation1);
        assertEq(receipt.legs.length, expected.length);

        uint256 fee0;
        uint256 fee1;
        uint256 principal0;
        uint256 principal1;
        uint256 feePay0;
        uint256 feePay1;
        for (uint256 i; i < expected.length; ++i) {
            ExitPreflightLegReceipt memory actual = receipt.legs[i];
            ExpectedLeg memory want = expected[i];
            assertEq(actual.liquidityBefore, want.liquidityBefore);
            assertEq(actual.liquidityBurn, want.liquidityBurn);
            assertEq(actual.liquidityAfter, want.liquidityBefore - want.liquidityBurn);
            assertGt(actual.liquidityBurn, 0);
            assertEq(actual.attributableFee0, want.fee0, "independent pre-exit fee attribution token0");
            assertEq(actual.attributableFee1, want.fee1, "independent pre-exit fee attribution token1");
            assertGt(actual.attributableFee0, 0, "actual token0 swap fee");
            assertGt(actual.attributableFee1, 0, "actual token1 swap fee");
            assertEq(actual.collectionCallerDelta0, want.fee0, "zero-liq caller delta is fee only");
            assertEq(actual.collectionCallerDelta1, want.fee1, "zero-liq caller delta is fee only");
            assertEq(actual.burnFee0, 0, "subsequent burn has no further token0 fee");
            assertEq(actual.burnFee1, 0, "subsequent burn has no further token1 fee");
            assertEq(actual.reductionPrincipal0, want.principal0, "reduction-only token0 principal");
            assertEq(actual.reductionPrincipal1, want.principal1, "reduction-only token1 principal");
            assertEq(
                actual.positionFeePay0, FullMath.mulDiv(request.sharesBurned, want.fee0, request.totalSharesBefore)
            );
            assertEq(
                actual.positionFeePay1, FullMath.mulDiv(request.sharesBurned, want.fee1, request.totalSharesBefore)
            );
            fee0 += want.fee0;
            fee1 += want.fee1;
            principal0 += want.principal0;
            principal1 += want.principal1;
            feePay0 += actual.positionFeePay0;
            feePay1 += actual.positionFeePay1;
        }
        assertEq(receipt.collectedFee0, fee0);
        assertEq(receipt.collectedFee1, fee1);
        assertEq(receipt.reductionPrincipal0, principal0);
        assertEq(receipt.reductionPrincipal1, principal1);
        assertEq(receipt.positionFeePay0, feePay0);
        assertEq(receipt.positionFeePay1, feePay1);
        assertEq(receipt.coreTaken0, fee0 + principal0);
        assertEq(receipt.coreTaken1, fee1 + principal1);
        assertEq(receipt.positionExitPay0, principal0 + feePay0);
        assertEq(receipt.positionExitPay1, principal1 + feePay1);

        uint256 netCash0 = before.probe0 + request.expectedClaim0 - request.namedObligation0;
        uint256 netCash1 = before.probe1 + request.expectedClaim1 - request.namedObligation1;
        assertEq(
            receipt.cashClaimPay0,
            FullMath.mulDiv(request.sharesBurned, netCash0, request.totalSharesBefore),
            "cash excludes in-flight principal and fees"
        );
        assertEq(
            receipt.cashClaimPay1,
            FullMath.mulDiv(request.sharesBurned, netCash1, request.totalSharesBefore),
            "cash excludes in-flight principal and fees"
        );
        (uint256 expectedPayout0, uint256 expectedPayout1) = _expectedPayout(expected, request, before);
        assertEq(receipt.payout0, expectedPayout0);
        assertEq(receipt.payout1, expectedPayout1);
        assertGe(receipt.payout0, request.minToken0Out);
        assertGe(receipt.payout1, request.minToken1Out);

        BalanceState memory afterBalances = _balances();
        assertEq(afterBalances.manager0, before.manager0 - receipt.coreTaken0);
        assertEq(afterBalances.manager1, before.manager1 - receipt.coreTaken1);
        assertEq(afterBalances.recipient0, before.recipient0 + receipt.payout0);
        assertEq(afterBalances.recipient1, before.recipient1 + receipt.payout1);
        assertEq(afterBalances.obligation0, before.obligation0 + request.namedObligation0);
        assertEq(afterBalances.obligation1, before.obligation1 + request.namedObligation1);
        assertEq(afterBalances.source0, before.source0 - request.expectedClaim0);
        assertEq(afterBalances.source1, before.source1 - request.expectedClaim1);
        uint256 expectedResidual0 = fee0 - feePay0 + netCash0 - receipt.cashClaimPay0;
        uint256 expectedResidual1 = fee1 - feePay1 + netCash1 - receipt.cashClaimPay1;
        assertEq(receipt.routerResidual0, expectedResidual0);
        assertEq(receipt.routerResidual1, expectedResidual1);
        assertEq(afterBalances.probe0, expectedResidual0);
        assertEq(afterBalances.probe1, expectedResidual1);
        if (request.sharesBurned == request.totalSharesBefore) {
            assertEq(afterBalances.probe0, 0, "full exit leaves no supported token0 cash");
            assertEq(afterBalances.probe1, 0, "full exit leaves no supported token1 cash");
            for (uint256 i; i < receipt.legs.length; ++i) {
                assertEq(receipt.legs[i].liquidityAfter, 0);
            }
        }
    }
}

contract ExitPreflightTest is ExitPreflightHarness {
    function test_zeroLiquidityCollectionThenNegativeBurnK1Partial() public {
        (ExitPreflightPosition[] memory positions,) = _setup(1);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        BalanceState memory before = _balances();
        ExitPreflightRequest memory request = _request(positions, 25, 100);
        (request.minToken0Out, request.minToken1Out) = _expectedPayout(expected, request, before);

        ExitPreflightReceipt memory receipt = probe.exit(request);

        _assertReceipt(request, expected, before, receipt);
        assertEq(positions[0].lower, -600);
        assertEq(positions[0].upper, 600);
        assertEq(uint256(receipt.legs[0].liquidityBurn), uint256(1e18 + 3) / 4);
        assertEq(uint256(receipt.legs[0].liquidityAfter), uint256(1e18 + 3) - uint256(1e18 + 3) / 4);
        assertGt(receipt.routerResidual0, 0, "unredeemed fees and floor residue remain backing");
        assertGt(receipt.routerResidual1, 0, "unredeemed fees and floor residue remain backing");
    }

    function test_k1FullExitLeavesNoEnumeratedPositionOrSupportedCashResidual() public {
        (ExitPreflightPosition[] memory positions,) = _setup(1);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExpectedLeg[] memory expected = _expectedLegs(positions, 100, 100);
        BalanceState memory before = _balances();
        ExitPreflightRequest memory request = _request(positions, 100, 100);
        (request.minToken0Out, request.minToken1Out) = _expectedPayout(expected, request, before);

        ExitPreflightReceipt memory receipt = probe.exit(request);

        _assertReceipt(request, expected, before, receipt);
        assertEq(receipt.legs[0].liquidityBurn, receipt.legs[0].liquidityBefore);
        assertEq(receipt.positionFeePay0, receipt.collectedFee0);
        assertEq(receipt.positionFeePay1, receipt.collectedFee1);
        assertEq(receipt.cashClaimPay0, FREE_CASH0 + CLAIM0 - OBLIGATION0);
        assertEq(receipt.cashClaimPay1, FREE_CASH1 + CLAIM1 - OBLIGATION1);
    }

    function test_k5PartialExitReconcilesEveryLegAndRetainsFloorResidues() public {
        (ExitPreflightPosition[] memory positions,) = _setup(5);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        BalanceState memory before = _balances();
        ExitPreflightRequest memory request = _request(positions, 25, 100);

        ExitPreflightReceipt memory receipt = probe.exit(request);

        _assertReceipt(request, expected, before, receipt);
        assertEq(receipt.legs.length, 5);
        assertEq((FREE_CASH0 + CLAIM0 - OBLIGATION0) % 4, 1);
        assertEq((FREE_CASH1 + CLAIM1 - OBLIGATION1) % 4, 3);
        bool feeFloorResidue;
        for (uint256 i; i < 5; ++i) {
            assertEq(receipt.legs[i].liquidityBefore % 4, 3);
            if (receipt.legs[i].attributableFee0 % 4 != 0 || receipt.legs[i].attributableFee1 % 4 != 0) {
                feeFloorResidue = true;
            }
        }
        assertTrue(feeFloorResidue, "at least one actual fee division has a retained floor residue");
    }

    function test_k5FullExitLeavesNoEnumeratedPositionOrSupportedCashResidual() public {
        (ExitPreflightPosition[] memory positions,) = _setup(5);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExpectedLeg[] memory expected = _expectedLegs(positions, 100, 100);
        BalanceState memory before = _balances();
        ExitPreflightRequest memory request = _request(positions, 100, 100);

        ExitPreflightReceipt memory receipt = probe.exit(request);

        _assertReceipt(request, expected, before, receipt);
        assertEq(receipt.legs.length, 5);
        for (uint256 i; i < 5; ++i) {
            assertEq(receipt.legs[i].liquidityBurn, receipt.legs[i].liquidityBefore);
            assertEq(receipt.legs[i].liquidityAfter, 0);
        }
    }

    function test_minOutFailureRollsBackCoreClaimsAndAllowsExactRetry() public {
        (ExitPreflightPosition[] memory positions,) = _setup(1);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExitPreflightRequest memory request = _request(positions, 25, 100);
        request.minToken0Out = type(uint256).max;
        PositionState[] memory positionStates = _positionStates(positions);
        BalanceState memory before = _balances();

        vm.expectRevert(ExitPreflightRouter.MinOutNotMet.selector);
        probe.exit(request);
        _assertUnchanged(positions, positionStates, before);

        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        request.minToken0Out = 0;
        request.minToken1Out = type(uint256).max;
        vm.expectRevert(ExitPreflightRouter.MinOutNotMet.selector);
        probe.exit(request);
        _assertUnchanged(positions, positionStates, before);

        request.minToken1Out = 0;
        ExitPreflightReceipt memory receipt = probe.exit(request);
        _assertReceipt(request, expected, before, receipt);
    }

    function test_omittedWrongPositionAndWrongPoolAreAtomicWithValidRetry() public {
        (ExitPreflightPosition[] memory positions,) = _setup(5);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExitPreflightRequest memory request = _request(positions, 25, 100);
        PositionState[] memory positionStates = _positionStates(positions);
        BalanceState memory before = _balances();

        ExitPreflightRequest memory omitted = _copyRequest(request);
        omitted.positions = new ExitPreflightPosition[](4);
        for (uint256 i; i < 4; ++i) {
            omitted.positions[i] = positions[i];
        }
        vm.expectRevert(ExitPreflightRouter.InvalidPositionSet.selector);
        probe.exit(omitted);
        _assertUnchanged(positions, positionStates, before);

        ExitPreflightRequest memory wrong = _copyRequest(request);
        wrong.positions[2].salt = bytes32(uint256(wrong.positions[2].salt) ^ 1);
        vm.expectRevert(ExitPreflightRouter.InvalidPositionSet.selector);
        probe.exit(wrong);
        _assertUnchanged(positions, positionStates, before);

        ExitPreflightRequest memory wrongPool = _copyRequest(request);
        wrongPool.key.fee = FEE + 1;
        vm.expectRevert(ExitPreflightRouter.PoolMismatch.selector);
        probe.exit(wrongPool);
        _assertUnchanged(positions, positionStates, before);

        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        ExitPreflightReceipt memory receipt = probe.exit(request);
        _assertReceipt(request, expected, before, receipt);
    }

    function test_kAboveFiveRejectedBeforeMutationAndValidRetrySucceeds() public {
        (ExitPreflightPosition[] memory sixPositions, uint128[] memory sixLiquidity) = _positions(6);
        token0.mint(address(probe), 1e22);
        token1.mint(address(probe), 1e22);
        BalanceState memory initialBalances = _balances();
        vm.expectRevert(ExitPreflightRouter.TooManyPositions.selector);
        probe.setup(key, sixPositions, sixLiquidity);
        assertFalse(probe.configured());
        assertEq(keccak256(abi.encode(_balances())), keccak256(abi.encode(initialBalances)));

        (ExitPreflightPosition[] memory positions,) = _setup(5);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExitPreflightRequest memory request = _request(positions, 25, 100);
        PositionState[] memory positionStates = _positionStates(positions);
        BalanceState memory before = _balances();
        ExitPreflightRequest memory tooMany = _copyRequest(request);
        tooMany.positions = sixPositions;
        vm.expectRevert(ExitPreflightRouter.TooManyPositions.selector);
        probe.exit(tooMany);
        _assertUnchanged(positions, positionStates, before);

        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        ExitPreflightReceipt memory receipt = probe.exit(request);
        _assertReceipt(request, expected, before, receipt);
    }

    function test_uncollectableAndShortClaimsRollBackCoreAndAllowValidRetry() public {
        (ExitPreflightPosition[] memory positions,) = _setup(1);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        ExitPreflightRequest memory request = _request(positions, 25, 100);
        PositionState[] memory positionStates = _positionStates(positions);
        BalanceState memory before = _balances();

        claimSource.setMode(1);
        vm.expectRevert(ExitPreflightClaimSource.ClaimUnavailable.selector);
        probe.exit(request);
        _assertUnchanged(positions, positionStates, before);

        claimSource.setMode(2);
        vm.expectRevert(ExitPreflightRouter.ClaimMismatch.selector);
        probe.exit(request);
        _assertUnchanged(positions, positionStates, before);

        claimSource.setMode(0);
        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        ExitPreflightReceipt memory receipt = probe.exit(request);
        _assertReceipt(request, expected, before, receipt);
    }

    function test_gasK1ThroughK5PartialAndFull() public {
        for (uint256 count = 1; count <= 5; ++count) {
            for (uint256 full; full < 2; ++full) {
                _initializeFixture();
                (ExitPreflightPosition[] memory positions,) = _setup(count);
                _generateFees(2e18, false);
                _prepareCashClaimsAndObligations();
                uint256 sharesBurned = full == 1 ? 100 : 25;
                ExpectedLeg[] memory expected = _expectedLegs(positions, sharesBurned, 100);
                BalanceState memory before = _balances();
                ExitPreflightRequest memory request = _request(positions, sharesBurned, 100);

                uint256 gasBefore = gasleft();
                ExitPreflightReceipt memory receipt = probe.exit(request);
                uint256 gasUsed = gasBefore - gasleft();
                emit log_named_uint(
                    string.concat("HOOK5_GAS_K", vm.toString(count), full == 1 ? "_FULL" : "_PARTIAL"), gasUsed
                );
                _assertReceipt(request, expected, before, receipt);
            }
        }
    }

    function test_highWorkK5CrossedTickPartialAndFullGas() public {
        for (uint256 full; full < 2; ++full) {
            _initializeFixture();
            (ExitPreflightPosition[] memory positions,) = _setup(5);
            _generateFees(1e20, true);
            _prepareCashClaimsAndObligations();
            uint256 sharesBurned = full == 1 ? 100 : 25;
            ExpectedLeg[] memory expected = _expectedLegs(positions, sharesBurned, 100);
            BalanceState memory before = _balances();
            ExitPreflightRequest memory request = _request(positions, sharesBurned, 100);

            uint256 gasBefore = gasleft();
            ExitPreflightReceipt memory receipt = probe.exit(request);
            uint256 gasUsed = gasBefore - gasleft();
            emit log_named_uint(full == 1 ? "HOOK5_HIGH_WORK_K5_FULL" : "HOOK5_HIGH_WORK_K5_PARTIAL", gasUsed);
            _assertReceipt(request, expected, before, receipt);
        }
    }
}

contract MixedDecimalExitPreflightTest is ExitPreflightHarness {
    function _decimals() internal pure override returns (uint8, uint8) {
        return (6, 18);
    }

    function test_mixedSixEighteenDecimalPartialExitUsesAtomicUnits() public {
        (ExitPreflightPosition[] memory positions,) = _setup(1);
        _generateFees(2e18, false);
        _prepareCashClaimsAndObligations();
        assertTrue(
            (token0.decimals() == 6 && token1.decimals() == 18) || (token0.decimals() == 18 && token1.decimals() == 6)
        );
        ExpectedLeg[] memory expected = _expectedLegs(positions, 25, 100);
        BalanceState memory before = _balances();
        ExitPreflightRequest memory request = _request(positions, 25, 100);

        ExitPreflightReceipt memory receipt = probe.exit(request);

        _assertReceipt(request, expected, before, receipt);
        assertEq(receipt.preExitFreeCash0, 1001, "token0 atoms are not decimal-normalized");
        assertEq(receipt.preExitFreeCash1, 2003, "token1 atoms are not decimal-normalized");
    }
}
