// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IUnlockCallback} from "v4-core/src/interfaces/callback/IUnlockCallback.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {FixedPoint128} from "v4-core/src/libraries/FixedPoint128.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {ModifyLiquidityParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";

/// @notice TEST-ONLY non-production claim source used to measure actual non-position claim collection.
interface IExitPreflightClaimSource {
    function collect(Currency currency, uint256 expectedAmount) external returns (uint256 collected);
}

struct ExitPreflightPosition {
    int24 lower;
    int24 upper;
    bytes32 salt;
}

struct ExitPreflightLegReceipt {
    uint128 liquidityBefore;
    uint128 liquidityBurn;
    uint128 liquidityAfter;
    uint256 attributableFee0;
    uint256 attributableFee1;
    uint256 collectionCallerDelta0;
    uint256 collectionCallerDelta1;
    uint256 burnFee0;
    uint256 burnFee1;
    uint256 reductionPrincipal0;
    uint256 reductionPrincipal1;
    uint256 positionFeePay0;
    uint256 positionFeePay1;
}

struct ExitPreflightReceipt {
    uint256 preExitFreeCash0;
    uint256 preExitFreeCash1;
    uint256 collectedFee0;
    uint256 collectedFee1;
    uint256 reductionPrincipal0;
    uint256 reductionPrincipal1;
    uint256 coreTaken0;
    uint256 coreTaken1;
    uint256 collectedNonPositionClaim0;
    uint256 collectedNonPositionClaim1;
    uint256 namedObligation0;
    uint256 namedObligation1;
    uint256 positionFeePay0;
    uint256 positionFeePay1;
    uint256 positionExitPay0;
    uint256 positionExitPay1;
    uint256 cashClaimPay0;
    uint256 cashClaimPay1;
    uint256 payout0;
    uint256 payout1;
    uint256 routerResidual0;
    uint256 routerResidual1;
    ExitPreflightLegReceipt[] legs;
}

struct ExitPreflightRequest {
    PoolKey key;
    ExitPreflightPosition[] positions;
    uint256 sharesBurned;
    uint256 totalSharesBefore;
    address recipient;
    uint256 minToken0Out;
    uint256 minToken1Out;
    IExitPreflightClaimSource claimSource;
    uint256 expectedClaim0;
    uint256 expectedClaim1;
    uint256 namedObligation0;
    uint256 namedObligation1;
    address obligationRecipient;
}

/// @title ExitPreflightRouter
/// @notice TEST-ONLY direct-core probe. This is not a vault, share ledger, production router, or exit implementation.
/// @dev B/T are supplied as test evidence only. No shares are minted/burned and no production ledger is updated.
/// The fixture supports one configured pool, at most five ordered positions, ordinary ERC20 tokens, one measured
/// non-position claim source, and explicitly paid named obligations. It deliberately has no production authorization.
contract ExitPreflightRouter is IUnlockCallback {
    bytes32 internal constant SETUP_DOMAIN = keccak256("ENSEMBLELP_HOOK5_PREFLIGHT_SETUP_V1");
    bytes32 internal constant EXIT_DOMAIN = keccak256("ENSEMBLELP_HOOK5_PREFLIGHT_EXIT_V1");

    error UnauthorizedManager();
    error AlreadyConfigured();
    error NotConfigured();
    error InvalidOperation();
    error EmptyPositionSet();
    error TooManyPositions();
    error InvalidPositionSet();
    error PositionOrderMismatch();
    error PoolMismatch();
    error InvalidShares();
    error InvalidRecipient();
    error InvalidLiquidity();
    error PositionLiquidityMismatch();
    error FeeAttributionMismatch();
    error PrincipalFeeDecompositionMismatch();
    error DeltaOverflow();
    error NegativeOutput();
    error ClaimMismatch();
    error ObligationsExceedNetCash();
    error MinOutNotMet();
    error InsufficientTokenBalance();
    error ERC20TransferFailed();
    error SettlementMismatch();
    error BalanceMismatch();
    error FullExitResidual();

    struct SetupOperation {
        PoolKey key;
        ExitPreflightPosition[] positions;
        uint128[] liquidity;
    }

    struct ExitOperation {
        ExitPreflightRequest request;
        uint256 preExitFreeCash0;
        uint256 preExitFreeCash1;
    }

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    IPoolManager public immutable manager;
    PoolKey internal _poolKey;
    PoolId internal _poolId;
    bool public configured;
    ExitPreflightPosition[] internal _authoritativePositions;

    constructor(IPoolManager manager_) {
        manager = manager_;
    }

    function poolId() external view returns (bytes32) {
        return PoolId.unwrap(_poolId);
    }

    function authoritativePosition(uint256 index) external view returns (ExitPreflightPosition memory) {
        return _authoritativePositions[index];
    }

    /// @notice Test fixture setup only; mints a fresh authoritative ordered position set through real direct-core calls.
    function setup(PoolKey calldata key, ExitPreflightPosition[] calldata positions, uint128[] calldata liquidity)
        external
    {
        if (configured) revert AlreadyConfigured();
        if (positions.length == 0) revert EmptyPositionSet();
        if (positions.length > 5) revert TooManyPositions();
        if (positions.length != liquidity.length) revert InvalidPositionSet();
        _validateOrder(key, positions);
        for (uint256 i; i < positions.length; ++i) {
            if (liquidity[i] == 0) revert InvalidLiquidity();
        }

        _poolKey = key;
        _poolId = key.toId();
        for (uint256 i; i < positions.length; ++i) {
            _authoritativePositions.push(positions[i]);
        }
        configured = true;
        manager.unlock(abi.encode(SETUP_DOMAIN, SetupOperation({key: key, positions: positions, liquidity: liquidity})));
    }

    /// @notice Executes the bounded test-only exit sequence. B/T are evidence inputs, not a share-token operation.
    function exit(ExitPreflightRequest calldata request) external returns (ExitPreflightReceipt memory) {
        if (!configured) revert NotConfigured();
        if (request.positions.length > 5) revert TooManyPositions();
        _validateExitSet(request.key, request.positions);
        if (request.sharesBurned == 0 || request.sharesBurned > request.totalSharesBefore) revert InvalidShares();
        if (request.recipient == address(0)) revert InvalidRecipient();
        if (
            (request.namedObligation0 != 0 || request.namedObligation1 != 0)
                && request.obligationRecipient == address(0)
        ) revert InvalidRecipient();

        uint256 preExitFreeCash0 = IERC20Minimal(Currency.unwrap(request.key.currency0)).balanceOf(address(this));
        uint256 preExitFreeCash1 = IERC20Minimal(Currency.unwrap(request.key.currency1)).balanceOf(address(this));
        bytes memory result = manager.unlock(
            abi.encode(
                EXIT_DOMAIN,
                ExitOperation({
                    request: request, preExitFreeCash0: preExitFreeCash0, preExitFreeCash1: preExitFreeCash1
                })
            )
        );
        return abi.decode(result, (ExitPreflightReceipt));
    }

    function unlockCallback(bytes calldata data) external returns (bytes memory) {
        if (msg.sender != address(manager)) revert UnauthorizedManager();
        bytes32 domain = abi.decode(data, (bytes32));
        if (domain == SETUP_DOMAIN) {
            SetupOperation memory operation;
            (, operation) = abi.decode(data, (bytes32, SetupOperation));
            return _unlockSetup(operation);
        }
        if (domain == EXIT_DOMAIN) {
            ExitOperation memory operation;
            (, operation) = abi.decode(data, (bytes32, ExitOperation));
            return _unlockExit(operation);
        }
        revert InvalidOperation();
    }

    function _unlockSetup(SetupOperation memory operation) internal returns (bytes memory) {
        if (!configured || PoolId.unwrap(operation.key.toId()) != PoolId.unwrap(_poolId)) revert InvalidOperation();
        _validateExitSet(operation.key, operation.positions);
        if (operation.positions.length != operation.liquidity.length) revert InvalidPositionSet();

        int256 aggregate0;
        int256 aggregate1;
        for (uint256 i; i < operation.positions.length; ++i) {
            ExitPreflightPosition memory position = operation.positions[i];
            (uint128 beforeLiquidity,,) = StateLibrary.getPositionInfo(
                manager, _poolId, address(this), position.lower, position.upper, position.salt
            );
            (BalanceDelta callerDelta, BalanceDelta feesAccrued) = manager.modifyLiquidity(
                operation.key,
                ModifyLiquidityParams({
                    tickLower: position.lower,
                    tickUpper: position.upper,
                    liquidityDelta: int256(uint256(operation.liquidity[i])),
                    salt: position.salt
                }),
                ""
            );
            (uint128 afterLiquidity,,) = StateLibrary.getPositionInfo(
                manager, _poolId, address(this), position.lower, position.upper, position.salt
            );
            if (beforeLiquidity != 0 || afterLiquidity != operation.liquidity[i]) {
                revert PositionLiquidityMismatch();
            }
            if (feesAccrued.amount0() != 0 || feesAccrued.amount1() != 0) {
                revert PrincipalFeeDecompositionMismatch();
            }
            aggregate0 = _checkedAdd(aggregate0, callerDelta.amount0());
            aggregate1 = _checkedAdd(aggregate1, callerDelta.amount1());
        }
        _settleInput(operation.key.currency0, aggregate0);
        _settleInput(operation.key.currency1, aggregate1);
        return "";
    }

    function _unlockExit(ExitOperation memory operation) internal returns (bytes memory) {
        ExitPreflightRequest memory request = operation.request;
        _validateExitSet(request.key, request.positions);
        if (request.sharesBurned == 0 || request.sharesBurned > request.totalSharesBefore) revert InvalidShares();

        ExitPreflightReceipt memory receipt;
        receipt.preExitFreeCash0 = operation.preExitFreeCash0;
        receipt.preExitFreeCash1 = operation.preExitFreeCash1;
        receipt.namedObligation0 = request.namedObligation0;
        receipt.namedObligation1 = request.namedObligation1;
        receipt.legs = new ExitPreflightLegReceipt[](request.positions.length);

        int256 aggregate0;
        int256 aggregate1;
        for (uint256 i; i < request.positions.length; ++i) {
            ExitPreflightPosition memory position = request.positions[i];
            ExitPreflightLegReceipt memory leg;
            (uint128 liquidityBefore, uint256 feeGrowthInside0LastX128, uint256 feeGrowthInside1LastX128) = StateLibrary.getPositionInfo(
                manager, _poolId, address(this), position.lower, position.upper, position.salt
            );
            if (liquidityBefore == 0) revert InvalidLiquidity();
            (uint256 feeGrowthInside0X128, uint256 feeGrowthInside1X128) =
                StateLibrary.getFeeGrowthInside(manager, _poolId, position.lower, position.upper);
            leg.liquidityBefore = liquidityBefore;
            unchecked {
                leg.attributableFee0 = FullMath.mulDiv(
                    feeGrowthInside0X128 - feeGrowthInside0LastX128, liquidityBefore, FixedPoint128.Q128
                );
                leg.attributableFee1 = FullMath.mulDiv(
                    feeGrowthInside1X128 - feeGrowthInside1LastX128, liquidityBefore, FixedPoint128.Q128
                );
            }

            // Call 2i: collect all currently attributable fees without changing principal liquidity.
            (BalanceDelta collectionDelta, BalanceDelta collectionFees) = manager.modifyLiquidity(
                request.key,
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
            (uint128 liquidityAfterCollection,,) = StateLibrary.getPositionInfo(
                manager, _poolId, address(this), position.lower, position.upper, position.salt
            );
            if (liquidityAfterCollection != liquidityBefore) revert PositionLiquidityMismatch();

            uint128 liquidityBurn = request.sharesBurned == request.totalSharesBefore
                ? liquidityBefore
                : uint128(FullMath.mulDiv(request.sharesBurned, liquidityBefore, request.totalSharesBefore));
            if (liquidityBurn == 0 || liquidityBurn > liquidityBefore) revert InvalidLiquidity();
            leg.liquidityBurn = liquidityBurn;

            // Call 2i+1: after fee checkpointing, the negative burn must return reduction principal only.
            (BalanceDelta burnDelta, BalanceDelta burnFees) = manager.modifyLiquidity(
                request.key,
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
            leg.burnFee0 = uint256(int256(burnFees.amount0()));
            leg.burnFee1 = uint256(int256(burnFees.amount1()));
            leg.reductionPrincipal0 = uint256(int256(burnDelta.amount0()));
            leg.reductionPrincipal1 = uint256(int256(burnDelta.amount1()));
            (uint128 liquidityAfterBurn,,) = StateLibrary.getPositionInfo(
                manager, _poolId, address(this), position.lower, position.upper, position.salt
            );
            if (liquidityAfterBurn != liquidityBefore - liquidityBurn) revert PositionLiquidityMismatch();
            leg.liquidityAfter = liquidityAfterBurn;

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
            aggregate0 = _checkedAdd(aggregate0, burnDelta.amount0());
            aggregate1 = _checkedAdd(aggregate1, collectionDelta.amount1());
            aggregate1 = _checkedAdd(aggregate1, burnDelta.amount1());
        }

        // Exactly one core take per token; all in-flight fees and reduction principal stay out of pre-exit free cash.
        receipt.coreTaken0 = _takeOutput(request.key.currency0, aggregate0);
        receipt.coreTaken1 = _takeOutput(request.key.currency1, aggregate1);
        if (
            receipt.coreTaken0 != receipt.collectedFee0 + receipt.reductionPrincipal0
                || receipt.coreTaken1 != receipt.collectedFee1 + receipt.reductionPrincipal1
        ) revert PrincipalFeeDecompositionMismatch();

        // A late unsupported/uncollectable claim reverts the entire unlock, including all preceding core mutations.
        receipt.collectedNonPositionClaim0 =
            _collectClaim(request.claimSource, request.key.currency0, request.expectedClaim0);
        receipt.collectedNonPositionClaim1 =
            _collectClaim(request.claimSource, request.key.currency1, request.expectedClaim1);

        uint256 netCash0 =
            _netCash(receipt.preExitFreeCash0, receipt.collectedNonPositionClaim0, request.namedObligation0);
        uint256 netCash1 =
            _netCash(receipt.preExitFreeCash1, receipt.collectedNonPositionClaim1, request.namedObligation1);
        receipt.positionExitPay0 = receipt.reductionPrincipal0 + receipt.positionFeePay0;
        receipt.positionExitPay1 = receipt.reductionPrincipal1 + receipt.positionFeePay1;
        receipt.cashClaimPay0 = FullMath.mulDiv(request.sharesBurned, netCash0, request.totalSharesBefore);
        receipt.cashClaimPay1 = FullMath.mulDiv(request.sharesBurned, netCash1, request.totalSharesBefore);
        receipt.payout0 = receipt.positionExitPay0 + receipt.cashClaimPay0;
        receipt.payout1 = receipt.positionExitPay1 + receipt.cashClaimPay1;
        if (receipt.payout0 < request.minToken0Out || receipt.payout1 < request.minToken1Out) {
            revert MinOutNotMet();
        }

        _transferExact(request.key.currency0, request.recipient, receipt.payout0);
        _transferExact(request.key.currency1, request.recipient, receipt.payout1);
        _transferExact(request.key.currency0, request.obligationRecipient, request.namedObligation0);
        _transferExact(request.key.currency1, request.obligationRecipient, request.namedObligation1);
        receipt.routerResidual0 = IERC20Minimal(Currency.unwrap(request.key.currency0)).balanceOf(address(this));
        receipt.routerResidual1 = IERC20Minimal(Currency.unwrap(request.key.currency1)).balanceOf(address(this));

        if (request.sharesBurned == request.totalSharesBefore) {
            for (uint256 i; i < receipt.legs.length; ++i) {
                if (receipt.legs[i].liquidityAfter != 0) revert FullExitResidual();
            }
            if (receipt.routerResidual0 != 0 || receipt.routerResidual1 != 0) revert FullExitResidual();
        }
        return abi.encode(receipt);
    }

    function _validateOrder(PoolKey calldata key, ExitPreflightPosition[] calldata positions) internal pure {
        if (key.tickSpacing <= 0) revert InvalidPositionSet();
        for (uint256 i; i < positions.length; ++i) {
            ExitPreflightPosition memory current = positions[i];
            if (
                current.lower >= current.upper || current.lower % key.tickSpacing != 0
                    || current.upper % key.tickSpacing != 0
            ) revert InvalidPositionSet();
            if (i != 0) {
                ExitPreflightPosition memory previous = positions[i - 1];
                bool ordered = previous.lower < current.lower
                    || (previous.lower == current.lower && previous.upper < current.upper)
                    || (previous.lower == current.lower
                        && previous.upper == current.upper
                        && uint256(previous.salt) < uint256(current.salt));
                if (!ordered) revert PositionOrderMismatch();
            }
        }
    }

    function _validateExitSet(PoolKey memory key, ExitPreflightPosition[] memory positions) internal view {
        if (!configured) revert NotConfigured();
        if (
            PoolId.unwrap(key.toId()) != PoolId.unwrap(_poolId)
                || keccak256(abi.encode(key)) != keccak256(abi.encode(_poolKey))
        ) {
            revert PoolMismatch();
        }
        if (positions.length != _authoritativePositions.length) revert InvalidPositionSet();
        for (uint256 i; i < positions.length; ++i) {
            if (keccak256(abi.encode(positions[i])) != keccak256(abi.encode(_authoritativePositions[i]))) {
                revert InvalidPositionSet();
            }
        }
    }

    function _checkedAdd(int256 total, int128 delta) internal pure returns (int256) {
        int256 value = int256(delta);
        if ((value > 0 && total > type(int256).max - value) || (value < 0 && total < type(int256).min - value)) {
            revert DeltaOverflow();
        }
        return total + value;
    }

    function _settleInput(Currency currency, int256 delta) internal {
        if (delta == 0) return;
        if (delta >= 0) revert SettlementMismatch();
        // The negative branch excludes zero and proves the magnitude fits int256/uint256.
        // forge-lint: disable-next-line(unsafe-typecast)
        uint256 amount = uint256(-delta);
        address token = Currency.unwrap(currency);
        uint256 managerBefore = IERC20Minimal(token).balanceOf(address(manager));
        uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
        if (routerBefore < amount) revert InsufficientTokenBalance();
        manager.sync(currency);
        if (!IERC20Minimal(token).transfer(address(manager), amount)) revert ERC20TransferFailed();
        if (manager.settle() != amount) revert SettlementMismatch();
        if (IERC20Minimal(token).balanceOf(address(manager)) != managerBefore + amount) revert BalanceMismatch();
        if (IERC20Minimal(token).balanceOf(address(this)) != routerBefore - amount) revert BalanceMismatch();
    }

    function _takeOutput(Currency currency, int256 delta) internal returns (uint256 amount) {
        if (delta == 0) return 0;
        if (delta < 0) revert NegativeOutput();
        // The positive branch proves this conversion cannot change sign or truncate.
        // forge-lint: disable-next-line(unsafe-typecast)
        amount = uint256(delta);
        address token = Currency.unwrap(currency);
        uint256 managerBefore = IERC20Minimal(token).balanceOf(address(manager));
        uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
        manager.take(currency, address(this), amount);
        if (IERC20Minimal(token).balanceOf(address(manager)) != managerBefore - amount) revert BalanceMismatch();
        if (IERC20Minimal(token).balanceOf(address(this)) != routerBefore + amount) revert BalanceMismatch();
    }

    function _collectClaim(IExitPreflightClaimSource source, Currency currency, uint256 expected)
        internal
        returns (uint256 collected)
    {
        if (address(source) == address(0)) {
            if (expected != 0) revert ClaimMismatch();
            return 0;
        }
        address token = Currency.unwrap(currency);
        uint256 beforeBalance = IERC20Minimal(token).balanceOf(address(this));
        uint256 returned = source.collect(currency, expected);
        uint256 afterBalance = IERC20Minimal(token).balanceOf(address(this));
        if (afterBalance < beforeBalance) revert ClaimMismatch();
        collected = afterBalance - beforeBalance;
        if (returned != expected || collected != expected) revert ClaimMismatch();
    }

    function _netCash(uint256 freeCash, uint256 claim, uint256 obligation) internal pure returns (uint256) {
        uint256 gross = freeCash + claim;
        if (gross < obligation) revert ObligationsExceedNetCash();
        return gross - obligation;
    }

    function _transferExact(Currency currency, address recipient, uint256 amount) internal {
        if (amount == 0) return;
        if (recipient == address(0)) revert InvalidRecipient();
        address token = Currency.unwrap(currency);
        uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
        uint256 recipientBefore = IERC20Minimal(token).balanceOf(recipient);
        if (routerBefore < amount) revert InsufficientTokenBalance();
        if (!IERC20Minimal(token).transfer(recipient, amount)) revert ERC20TransferFailed();
        if (IERC20Minimal(token).balanceOf(address(this)) != routerBefore - amount) revert BalanceMismatch();
        if (IERC20Minimal(token).balanceOf(recipient) != recipientBefore + amount) revert BalanceMismatch();
    }
}
