// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {FixedPoint128} from "v4-core/src/libraries/FixedPoint128.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {SqrtPriceMath} from "v4-core/src/libraries/SqrtPriceMath.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {ModifyLiquidityParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {DirectPositionRegistry} from "./DirectPositionRegistry.sol";
import {EpochState, PlannedPosition} from "../types/EnsembleTypes.sol";
import {
    DIRECT_EXIT_DOMAIN,
    DIRECT_EXIT_SUPPORT_DOMAIN,
    DirectExitLegReceipt,
    DirectExitOperation,
    DirectExitReceipt,
    ExitClaimDescriptor,
    ExitInventoryKind,
    ExitObligationDescriptor,
    IEnsembleExitClaimSource
} from "../types/DirectExitTypes.sol";

interface IEnsembleExitHookView {
    function getState() external view returns (EpochState memory);
    function centerPosition(uint64 epoch) external view returns (PlannedPosition memory);
    function poolKey() external view returns (PoolKey memory);
    function poolId() external view returns (bytes32);
}

interface IEnsembleExitRouterView {
    function fiveRangeAllocationActive(uint64 epoch) external view returns (bool);
    function fiveRangeCurrentPositionSetHash(uint64 epoch) external view returns (bytes32);
}

library DirectExitExecution {
    error InvalidExecutionContext();
    error InvalidExitOperation();
    error InvalidShares();
    error InvalidRecipient();
    error TooManyPositions();
    error InvalidPositionSet();
    error PositionOrderMismatch();
    error InventoryMismatch();
    error LiveInventoryOmitted();
    error DirectExitInventoryConflict();
    error PositionLiquidityMismatch();
    error FeeAttributionMismatch();
    error PrincipalFeeDecompositionMismatch();
    error DeltaOverflow();
    error NegativeOutput();
    error InvalidExitSupport();
    error DuplicateClaim();
    error DuplicateObligation();
    error ClaimMismatch();
    error ObligationsExceedNetCash();
    error MinOutNotMet();
    error InsufficientTokenBalance();
    error ERC20TransferFailed();
    error SettlementMismatch();
    error BalanceMismatch();
    error FullExitResidual();

    function validateInventory(
        IPoolManager manager,
        address router,
        address hook,
        uint64 epoch,
        ExitInventoryKind kind,
        PlannedPosition[] memory positions
    ) public view returns (bytes32 currentHash) {
        if (positions.length > 5) revert TooManyPositions();
        PlannedPosition memory center = IEnsembleExitHookView(hook).centerPosition(epoch);
        bool fiveLive = IEnsembleExitRouterView(router).fiveRangeAllocationActive(epoch);
        if (center.liquidity != 0 && fiveLive) revert DirectExitInventoryConflict();
        bytes32 poolId = IEnsembleExitHookView(hook).poolId();
        if (kind == ExitInventoryKind.NONE) {
            if (positions.length != 0) revert InvalidPositionSet();
            if (center.liquidity != 0 || fiveLive) revert LiveInventoryOmitted();
            if (IEnsembleExitRouterView(router).fiveRangeCurrentPositionSetHash(epoch) != bytes32(0)) {
                revert InventoryMismatch();
            }
            return bytes32(0);
        }
        if (kind == ExitInventoryKind.CENTER) {
            if (fiveLive) revert DirectExitInventoryConflict();
            if (positions.length != 1 || positions[0].liquidity == 0 || center.liquidity == 0) {
                revert InvalidPositionSet();
            }
            if (keccak256(abi.encode(positions[0])) != keccak256(abi.encode(center))) revert InventoryMismatch();
            _validateRow(manager, poolId, router, positions[0]);
            return DirectPositionRegistry.positionSetHash(block.chainid, poolId, router, positions);
        }
        if (kind == ExitInventoryKind.FIVE_RANGE) {
            if (center.liquidity != 0) revert DirectExitInventoryConflict();
            if (!fiveLive || positions.length != 5) revert InvalidPositionSet();
            _validateOrder(positions);
            currentHash = DirectPositionRegistry.positionSetHash(block.chainid, poolId, router, positions);
            if (IEnsembleExitRouterView(router).fiveRangeCurrentPositionSetHash(epoch) != currentHash) {
                revert InventoryMismatch();
            }
            for (uint256 i; i < 5; ++i) {
                _validateRow(manager, poolId, router, positions[i]);
            }
            return currentHash;
        }
        revert InvalidPositionSet();
    }

    function execute(IPoolManager manager, address hook, DirectExitOperation memory operation, bytes32 operationDigest)
        public
        returns (DirectExitReceipt memory receipt)
    {
        if (address(this) != operation.router) revert InvalidExecutionContext();
        _validateOperation(manager, hook, operation, operationDigest);
        DirectExitRequestValidation memory request = DirectExitRequestValidation({
            sharesBurned: operation.request.sharesBurned, totalSharesBefore: operation.request.totalSharesBefore
        });
        receipt.operationDigest = operationDigest;
        receipt.epoch = operation.request.epoch;
        receipt.inventoryKind = operation.request.inventoryKind;
        receipt.inventoryHashBefore = operation.request.expectedInventoryHash;
        receipt.supportHashBefore = operation.request.expectedSupportHash;
        receipt.sharesBurned = request.sharesBurned;
        receipt.totalSharesBefore = request.totalSharesBefore;
        receipt.preExitFreeCash0 = operation.preExitFreeCash0;
        receipt.preExitFreeCash1 = operation.preExitFreeCash1;
        receipt.legs = new DirectExitLegReceipt[](operation.request.positions.length);

        int256 aggregate0;
        int256 aggregate1;
        (uint160 sqrtPriceX96,,,) = StateLibrary.getSlot0(manager, PoolId.wrap(operation.poolId));
        for (uint256 i; i < operation.request.positions.length; ++i) {
            PlannedPosition memory position = operation.request.positions[i];
            DirectExitLegReceipt memory leg;
            leg.position = position;
            (uint128 liquidityBefore, uint256 feeGrowthInside0LastX128, uint256 feeGrowthInside1LastX128) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(operation.poolId), address(this), position.lower, position.upper, position.salt
            );
            if (liquidityBefore != position.liquidity) revert PositionLiquidityMismatch();
            leg.liquidityBefore = liquidityBefore;
            if (liquidityBefore == 0) {
                receipt.legs[i] = leg;
                continue;
            }
            (leg.fullPrincipal0, leg.fullPrincipal1) = _principal(position, liquidityBefore, sqrtPriceX96);
            receipt.preExitPositionPrincipal0 += leg.fullPrincipal0;
            receipt.preExitPositionPrincipal1 += leg.fullPrincipal1;
            (uint256 inside0, uint256 inside1) =
                StateLibrary.getFeeGrowthInside(manager, PoolId.wrap(operation.poolId), position.lower, position.upper);
            unchecked {
                leg.attributableFee0 =
                    FullMath.mulDiv(inside0 - feeGrowthInside0LastX128, liquidityBefore, FixedPoint128.Q128);
                leg.attributableFee1 =
                    FullMath.mulDiv(inside1 - feeGrowthInside1LastX128, liquidityBefore, FixedPoint128.Q128);
            }
            (BalanceDelta collectionDelta, BalanceDelta collectionFees) = manager.modifyLiquidity(
                operation.key,
                ModifyLiquidityParams({
                    tickLower: position.lower, tickUpper: position.upper, liquidityDelta: 0, salt: position.salt
                }),
                ""
            );
            if (
                collectionFees.amount0() < 0 || collectionFees.amount1() < 0
                    || uint256(int256(collectionFees.amount0())) != leg.attributableFee0
                    || uint256(int256(collectionFees.amount1())) != leg.attributableFee1
                    || collectionDelta.amount0() != collectionFees.amount0()
                    || collectionDelta.amount1() != collectionFees.amount1()
            ) revert FeeAttributionMismatch();
            leg.collectionCallerDelta0 = uint256(int256(collectionDelta.amount0()));
            leg.collectionCallerDelta1 = uint256(int256(collectionDelta.amount1()));
            (uint128 afterCollection,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(operation.poolId), address(this), position.lower, position.upper, position.salt
            );
            if (afterCollection != liquidityBefore) revert PositionLiquidityMismatch();

            uint128 liquidityBurn = request.sharesBurned == request.totalSharesBefore
                ? liquidityBefore
                : uint128(FullMath.mulDiv(request.sharesBurned, liquidityBefore, request.totalSharesBefore));
            leg.liquidityBurn = liquidityBurn;
            if (liquidityBurn != 0) {
                (uint256 expectedPrincipal0, uint256 expectedPrincipal1) =
                    _principal(position, liquidityBurn, sqrtPriceX96);
                (BalanceDelta burnDelta, BalanceDelta burnFees) = manager.modifyLiquidity(
                    operation.key,
                    ModifyLiquidityParams({
                        tickLower: position.lower,
                        tickUpper: position.upper,
                        liquidityDelta: -int256(uint256(liquidityBurn)),
                        salt: position.salt
                    }),
                    ""
                );
                if (burnFees.amount0() != 0 || burnFees.amount1() != 0) {
                    revert PrincipalFeeDecompositionMismatch();
                }
                if (burnDelta.amount0() < 0 || burnDelta.amount1() < 0) revert NegativeOutput();
                leg.reductionPrincipal0 = uint256(int256(burnDelta.amount0()));
                leg.reductionPrincipal1 = uint256(int256(burnDelta.amount1()));
                if (leg.reductionPrincipal0 != expectedPrincipal0 || leg.reductionPrincipal1 != expectedPrincipal1) {
                    revert PrincipalFeeDecompositionMismatch();
                }
                (uint128 afterBurn,,) = StateLibrary.getPositionInfo(
                    manager, PoolId.wrap(operation.poolId), address(this), position.lower, position.upper, position.salt
                );
                if (afterBurn != liquidityBefore - liquidityBurn) revert PositionLiquidityMismatch();
                leg.liquidityAfter = afterBurn;
                aggregate0 = _checkedAdd(aggregate0, burnDelta.amount0());
                aggregate1 = _checkedAdd(aggregate1, burnDelta.amount1());
            } else {
                leg.liquidityAfter = liquidityBefore;
            }
            leg.positionFeePay0 = FullMath.mulDiv(request.sharesBurned, leg.attributableFee0, request.totalSharesBefore);
            leg.positionFeePay1 = FullMath.mulDiv(request.sharesBurned, leg.attributableFee1, request.totalSharesBefore);
            receipt.legs[i] = leg;
            receipt.collectedFee0 += leg.attributableFee0;
            receipt.collectedFee1 += leg.attributableFee1;
            receipt.reductionPrincipal0 += leg.reductionPrincipal0;
            receipt.reductionPrincipal1 += leg.reductionPrincipal1;
            receipt.positionFeePay0 += leg.positionFeePay0;
            receipt.positionFeePay1 += leg.positionFeePay1;
            aggregate0 = _checkedAdd(aggregate0, collectionDelta.amount0());
            aggregate1 = _checkedAdd(aggregate1, collectionDelta.amount1());
        }

        receipt.coreTaken0 = _takeOutput(manager, operation.key.currency0, aggregate0);
        receipt.coreTaken1 = _takeOutput(manager, operation.key.currency1, aggregate1);
        if (
            receipt.coreTaken0 != receipt.collectedFee0 + receipt.reductionPrincipal0
                || receipt.coreTaken1 != receipt.collectedFee1 + receipt.reductionPrincipal1
        ) revert PrincipalFeeDecompositionMismatch();

        for (uint256 i; i < operation.request.claims.length; ++i) {
            ExitClaimDescriptor memory claim = operation.request.claims[i];
            Currency currency = claim.tokenIndex == 0 ? operation.key.currency0 : operation.key.currency1;
            address token = Currency.unwrap(currency);
            uint256 beforeBalance = IERC20Minimal(token).balanceOf(address(this));
            uint256 returned = IEnsembleExitClaimSource(claim.source).collect(claim.id, currency, claim.expectedAmount);
            uint256 afterBalance = IERC20Minimal(token).balanceOf(address(this));
            if (afterBalance < beforeBalance) revert ClaimMismatch();
            uint256 collected = afterBalance - beforeBalance;
            if (returned != claim.expectedAmount || collected != claim.expectedAmount) revert ClaimMismatch();
            if (claim.tokenIndex == 0) {
                receipt.collectedNonPositionClaim0 += collected;
            } else {
                receipt.collectedNonPositionClaim1 += collected;
            }
        }
        for (uint256 i; i < operation.request.obligations.length; ++i) {
            ExitObligationDescriptor memory obligation = operation.request.obligations[i];
            if (obligation.tokenIndex == 0) {
                receipt.namedObligation0 += obligation.amount;
            } else {
                receipt.namedObligation1 += obligation.amount;
            }
        }
        uint256 grossCash0 = operation.preExitFreeCash0 + receipt.collectedNonPositionClaim0;
        uint256 grossCash1 = operation.preExitFreeCash1 + receipt.collectedNonPositionClaim1;
        if (grossCash0 < receipt.namedObligation0 || grossCash1 < receipt.namedObligation1) {
            revert ObligationsExceedNetCash();
        }
        uint256 netCash0 = grossCash0 - receipt.namedObligation0;
        uint256 netCash1 = grossCash1 - receipt.namedObligation1;
        receipt.positionExitPay0 = receipt.reductionPrincipal0 + receipt.positionFeePay0;
        receipt.positionExitPay1 = receipt.reductionPrincipal1 + receipt.positionFeePay1;
        receipt.cashClaimPay0 = FullMath.mulDiv(request.sharesBurned, netCash0, request.totalSharesBefore);
        receipt.cashClaimPay1 = FullMath.mulDiv(request.sharesBurned, netCash1, request.totalSharesBefore);
        receipt.payout0 = receipt.positionExitPay0 + receipt.cashClaimPay0;
        receipt.payout1 = receipt.positionExitPay1 + receipt.cashClaimPay1;
        if (receipt.payout0 < operation.request.minToken0Out || receipt.payout1 < operation.request.minToken1Out) {
            revert MinOutNotMet();
        }
        _transferExact(operation.key.currency0, operation.request.recipient, receipt.payout0);
        _transferExact(operation.key.currency1, operation.request.recipient, receipt.payout1);
        for (uint256 i; i < operation.request.obligations.length; ++i) {
            ExitObligationDescriptor memory obligation = operation.request.obligations[i];
            _transferExact(
                obligation.tokenIndex == 0 ? operation.key.currency0 : operation.key.currency1,
                obligation.recipient,
                obligation.amount
            );
        }
        receipt.expectedResidual0 =
            (receipt.collectedFee0 - receipt.positionFeePay0) + (netCash0 - receipt.cashClaimPay0);
        receipt.expectedResidual1 =
            (receipt.collectedFee1 - receipt.positionFeePay1) + (netCash1 - receipt.cashClaimPay1);
        receipt.routerResidual0 = IERC20Minimal(Currency.unwrap(operation.key.currency0)).balanceOf(address(this));
        receipt.routerResidual1 = IERC20Minimal(Currency.unwrap(operation.key.currency1)).balanceOf(address(this));
        if (receipt.routerResidual0 < receipt.expectedResidual0 || receipt.routerResidual1 < receipt.expectedResidual1)
        {
            revert BalanceMismatch();
        }
        receipt.donation0 = receipt.routerResidual0 - receipt.expectedResidual0;
        receipt.donation1 = receipt.routerResidual1 - receipt.expectedResidual1;

        PlannedPosition[] memory residualRows = new PlannedPosition[](operation.request.positions.length);
        bool fullExit = request.sharesBurned == request.totalSharesBefore;
        for (uint256 i; i < residualRows.length; ++i) {
            residualRows[i] = operation.request.positions[i];
            residualRows[i].liquidity = receipt.legs[i].liquidityAfter;
            if (fullExit && receipt.legs[i].liquidityAfter != 0) revert FullExitResidual();
        }
        if (!fullExit && residualRows.length != 0) {
            receipt.inventoryHashAfter =
                DirectPositionRegistry.positionSetHash(block.chainid, operation.poolId, operation.router, residualRows);
        }
        if (fullExit && (receipt.routerResidual0 != 0 || receipt.routerResidual1 != 0)) {
            revert FullExitResidual();
        }
    }

    struct DirectExitRequestValidation {
        uint256 sharesBurned;
        uint256 totalSharesBefore;
    }

    function _validateOperation(
        IPoolManager manager,
        address hook,
        DirectExitOperation memory operation,
        bytes32 operationDigest
    ) internal view {
        EpochState memory state = IEnsembleExitHookView(hook).getState();
        if (
            operation.domain != DIRECT_EXIT_DOMAIN || operation.router != address(this) || operation.vault == address(0)
                || operationDigest == bytes32(0) || PoolId.unwrap(operation.key.toId()) != operation.poolId
                || operation.poolId != IEnsembleExitHookView(hook).poolId()
                || keccak256(abi.encode(operation.key)) != keccak256(abi.encode(IEnsembleExitHookView(hook).poolKey()))
                || operation.request.epoch != state.epoch
        ) revert InvalidExitOperation();
        if (
            operation.request.totalSharesBefore == 0 || operation.request.sharesBurned == 0
                || operation.request.sharesBurned > operation.request.totalSharesBefore
        ) revert InvalidShares();
        if (
            operation.request.recipient == address(0) || operation.request.recipient == operation.router
                || operation.request.recipient == operation.vault || operation.request.recipient == address(manager)
        ) revert InvalidRecipient();
        _validateSupport(manager, operation);
        bytes32 supportHash = keccak256(
            abi.encode(
                DIRECT_EXIT_SUPPORT_DOMAIN,
                block.chainid,
                operation.vault,
                operation.router,
                operation.poolId,
                operation.request.supportVersion,
                operation.request.claims,
                operation.request.obligations
            )
        );
        if (supportHash != operation.request.expectedSupportHash) revert InvalidExitOperation();
        bytes32 currentHash = validateInventory(
            manager,
            operation.router,
            hook,
            operation.request.epoch,
            operation.request.inventoryKind,
            operation.request.positions
        );
        if (currentHash != operation.request.expectedInventoryHash) revert InventoryMismatch();
        if (
            IERC20Minimal(Currency.unwrap(operation.key.currency0)).balanceOf(address(this))
                    != operation.preExitFreeCash0
                || IERC20Minimal(Currency.unwrap(operation.key.currency1)).balanceOf(address(this))
                    != operation.preExitFreeCash1
        ) revert BalanceMismatch();
    }

    function _validateSupport(IPoolManager manager, DirectExitOperation memory operation) internal pure {
        if (operation.request.claims.length > 2 || operation.request.obligations.length > 2) {
            revert InvalidExitSupport();
        }
        uint8 claimTokens;
        uint8 obligationTokens;
        for (uint256 i; i < operation.request.claims.length; ++i) {
            ExitClaimDescriptor memory claim = operation.request.claims[i];
            if (
                claim.id == bytes32(0) || claim.source == address(0) || claim.expectedAmount == 0
                    || claim.tokenIndex > 1 || (claimTokens & _tokenMask(claim.tokenIndex)) != 0
            ) revert InvalidExitSupport();
            for (uint256 j; j < i; ++j) {
                if (operation.request.claims[j].id == claim.id) revert DuplicateClaim();
            }
            claimTokens |= _tokenMask(claim.tokenIndex);
        }
        for (uint256 i; i < operation.request.obligations.length; ++i) {
            ExitObligationDescriptor memory obligation = operation.request.obligations[i];
            if (
                obligation.id == bytes32(0) || obligation.recipient == address(0)
                    || obligation.recipient == operation.router || obligation.recipient == address(manager)
                    || obligation.amount == 0 || obligation.tokenIndex > 1
                    || (obligationTokens & _tokenMask(obligation.tokenIndex)) != 0
            ) revert InvalidExitSupport();
            for (uint256 j; j < i; ++j) {
                if (operation.request.obligations[j].id == obligation.id) revert DuplicateObligation();
            }
            obligationTokens |= _tokenMask(obligation.tokenIndex);
        }
    }

    function _tokenMask(uint8 tokenIndex) internal pure returns (uint8) {
        return tokenIndex == 0 ? 1 : 2;
    }

    function _validateRow(IPoolManager manager, bytes32 poolId, address router, PlannedPosition memory row)
        internal
        view
    {
        if (row.lower >= row.upper) revert InvalidPositionSet();
        (uint128 actual,,) =
            StateLibrary.getPositionInfo(manager, PoolId.wrap(poolId), router, row.lower, row.upper, row.salt);
        if (actual != row.liquidity) revert PositionLiquidityMismatch();
    }

    function _validateOrder(PlannedPosition[] memory positions) internal pure {
        for (uint256 i; i < positions.length; ++i) {
            if (positions[i].lower >= positions[i].upper) revert InvalidPositionSet();
            if (i != 0) {
                PlannedPosition memory previous = positions[i - 1];
                PlannedPosition memory current = positions[i];
                bool ordered = previous.lower < current.lower
                    || (previous.lower == current.lower && previous.upper < current.upper)
                    || (previous.lower == current.lower
                        && previous.upper == current.upper
                        && uint256(previous.salt) < uint256(current.salt));
                if (!ordered) revert PositionOrderMismatch();
            }
        }
    }

    function _principal(PlannedPosition memory position, uint128 liquidity, uint160 sqrtPriceX96)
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

    function _checkedAdd(int256 total, int128 delta) internal pure returns (int256) {
        int256 value = int256(delta);
        if ((value > 0 && total > type(int256).max - value) || (value < 0 && total < type(int256).min - value)) {
            revert DeltaOverflow();
        }
        return total + value;
    }

    function _takeOutput(IPoolManager manager, Currency currency, int256 delta) internal returns (uint256 amount) {
        if (delta == 0) return 0;
        if (delta < 0) revert NegativeOutput();
        // The negative branch reverts above, so this conversion cannot change sign or truncate.
        // forge-lint: disable-next-line(unsafe-typecast)
        amount = uint256(delta);
        address token = Currency.unwrap(currency);
        uint256 managerBefore = IERC20Minimal(token).balanceOf(address(manager));
        uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
        manager.take(currency, address(this), amount);
        if (
            IERC20Minimal(token).balanceOf(address(manager)) != managerBefore - amount
                || IERC20Minimal(token).balanceOf(address(this)) != routerBefore + amount
        ) revert SettlementMismatch();
    }

    function _transferExact(Currency currency, address recipient, uint256 amount) internal {
        if (amount == 0) return;
        address token = Currency.unwrap(currency);
        uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
        uint256 recipientBefore = IERC20Minimal(token).balanceOf(recipient);
        if (routerBefore < amount) revert InsufficientTokenBalance();
        if (!IERC20Minimal(token).transfer(recipient, amount)) revert ERC20TransferFailed();
        if (
            IERC20Minimal(token).balanceOf(address(this)) != routerBefore - amount
                || IERC20Minimal(token).balanceOf(recipient) != recipientBefore + amount
        ) revert BalanceMismatch();
    }
}
