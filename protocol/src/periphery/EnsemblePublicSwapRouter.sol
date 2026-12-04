// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IUnlockCallback} from "v4-core/src/interfaces/callback/IUnlockCallback.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId, PoolIdLibrary} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {SwapParams} from "v4-core/src/types/PoolOperation.sol";

/// @title EnsemblePublicSwapRouter
/// @notice Minimal, stateless, pull-based exact-input swap router for the EnsembleLP public demo pools.
/// @dev UNAUDITED DEMO HELPER. Testnet use only. It exists so that any wallet can trade against the live demo pool,
///      which is what makes the hook's occupancy observation visible to visitors.
///
///      Properties:
///      - No owner, no admin, no upgrade path, no fee, no persistent storage. The only mutable state is a transient
///        (EIP-1153) lock that is always zero outside a call.
///      - ERC20 currencies only. Native currency pools are rejected.
///      - Pull model: `amountIn` of the input token is pulled from `msg.sender` (which must have approved this router),
///        settled to the PoolManager from the router balance, and the output is taken straight to `recipient`.
///      - Exact input only and fully filled or reverted: if the pool cannot absorb all of `amountIn` the call reverts
///        instead of draining the pool to its price limit and refunding the remainder.
///      - The router must end every call with exactly the token balances it started with (asserted).
///      - The unlock callback only accepts the PoolManager and only the exact payload hash committed by the in-flight
///        `swapExactInput` call, so it cannot be invoked directly or replayed.
contract EnsemblePublicSwapRouter is IUnlockCallback {
    using PoolIdLibrary for PoolKey;

    error NotPoolManager();
    error InvalidCallbackContext();
    error Reentrancy();
    error DeadlineExpired(uint256 deadline, uint256 timestamp);
    error ZeroAmount();
    error AmountTooLarge();
    error InvalidRecipient();
    error NativeCurrencyUnsupported();
    error InputNotFullyConsumed(uint256 requested, uint256 consumed);
    error ZeroOutput();
    error InsufficientOutput(uint256 amountOut, uint256 amountOutMin);
    error SettleMismatch(uint256 expected, uint256 settled);
    error TransferFailed();
    error FeeOnTransferToken();
    error BalanceInvariantBroken();

    event SwapExecuted(
        bytes32 indexed poolId,
        address indexed sender,
        address indexed recipient,
        bool zeroForOne,
        uint256 amountIn,
        uint256 amountOut
    );

    struct CallbackData {
        PoolKey key;
        bool zeroForOne;
        uint256 amountIn;
        uint256 amountOutMin;
        address payer;
        address recipient;
    }

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    IPoolManager public immutable manager;

    /// @dev Transient slot: 0 = idle, 1 = locked or consumed, otherwise keccak256 of the committed callback payload.
    bytes32 private constant _CONTEXT_SLOT =
        bytes32(uint256(keccak256("ensemblelp.EnsemblePublicSwapRouter.context")) - 1);

    constructor(IPoolManager manager_) {
        manager = manager_;
    }

    /// @notice Swap an exact `amountIn` of the input token for the output token of `key`, paying `recipient`.
    /// @dev The caller must have approved this router for `amountIn` of the input currency. Reverts if the pool cannot
    ///      fill the whole input, if the output is below `amountOutMin`, or after `deadline`.
    function swapExactInput(
        PoolKey calldata key,
        bool zeroForOne,
        uint256 amountIn,
        uint256 amountOutMin,
        address recipient,
        uint256 deadline
    ) external returns (uint256 amountOut) {
        if (_context() != bytes32(0)) revert Reentrancy();
        _setContext(bytes32(uint256(1)));

        if (block.timestamp > deadline) revert DeadlineExpired(deadline, block.timestamp);
        if (amountIn == 0) revert ZeroAmount();
        if (amountIn > uint256(uint128(type(int128).max))) revert AmountTooLarge();
        if (recipient == address(0) || recipient == address(this) || recipient == address(manager)) {
            revert InvalidRecipient();
        }
        if (Currency.unwrap(key.currency0) == address(0) || Currency.unwrap(key.currency1) == address(0)) {
            revert NativeCurrencyUnsupported();
        }

        address tokenIn = Currency.unwrap(zeroForOne ? key.currency0 : key.currency1);
        uint256 before0 = _balance(Currency.unwrap(key.currency0));
        uint256 before1 = _balance(Currency.unwrap(key.currency1));

        // Pull first. Measuring the received amount rejects fee-on-transfer tokens before anything touches the pool.
        uint256 beforeIn = zeroForOne ? before0 : before1;
        _safeTransferFrom(tokenIn, msg.sender, address(this), amountIn);
        if (_balance(tokenIn) - beforeIn != amountIn) revert FeeOnTransferToken();

        bytes memory data = abi.encode(
            CallbackData({
                key: key,
                zeroForOne: zeroForOne,
                amountIn: amountIn,
                amountOutMin: amountOutMin,
                payer: msg.sender,
                recipient: recipient
            })
        );
        _setContext(keccak256(data));
        amountOut = abi.decode(manager.unlock(data), (uint256));
        _setContext(bytes32(0));

        if (_balance(Currency.unwrap(key.currency0)) != before0 || _balance(Currency.unwrap(key.currency1)) != before1) revert BalanceInvariantBroken();
        emit SwapExecuted(PoolId.unwrap(key.toId()), msg.sender, recipient, zeroForOne, amountIn, amountOut);
    }

    /// @inheritdoc IUnlockCallback
    function unlockCallback(bytes calldata data) external returns (bytes memory) {
        if (msg.sender != address(manager)) revert NotPoolManager();
        bytes32 committed = _context();
        if (committed <= bytes32(uint256(1)) || keccak256(data) != committed) revert InvalidCallbackContext();
        _setContext(bytes32(uint256(1)));

        CallbackData memory request = abi.decode(data, (CallbackData));
        Currency currencyIn = request.zeroForOne ? request.key.currency0 : request.key.currency1;
        Currency currencyOut = request.zeroForOne ? request.key.currency1 : request.key.currency0;

        BalanceDelta delta = manager.swap(
            request.key,
            SwapParams({
                zeroForOne: request.zeroForOne,
                // forge-lint: disable-next-line(unsafe-typecast)
                amountSpecified: -int256(request.amountIn),
                sqrtPriceLimitX96: request.zeroForOne ? TickMath.MIN_SQRT_PRICE + 1 : TickMath.MAX_SQRT_PRICE - 1
            }),
            ""
        );
        int128 deltaIn = request.zeroForOne ? delta.amount0() : delta.amount1();
        int128 deltaOut = request.zeroForOne ? delta.amount1() : delta.amount0();

        // `amountIn` is bounded by int128.max above, so the negation cannot overflow.
        // forge-lint: disable-next-line(unsafe-typecast)
        if (deltaIn != -int128(int256(request.amountIn))) {
            // forge-lint: disable-next-line(unsafe-typecast)
            revert InputNotFullyConsumed(request.amountIn, deltaIn < 0 ? uint256(uint128(-deltaIn)) : 0);
        }
        if (deltaOut <= 0) revert ZeroOutput();
        // `deltaOut` is strictly positive here, so the conversion is exact.
        // forge-lint: disable-next-line(unsafe-typecast)
        uint256 amountOut = uint256(uint128(deltaOut));
        if (amountOut < request.amountOutMin) revert InsufficientOutput(amountOut, request.amountOutMin);

        manager.sync(currencyIn);
        _safeTransfer(Currency.unwrap(currencyIn), address(manager), request.amountIn);
        uint256 settled = manager.settle();
        if (settled != request.amountIn) revert SettleMismatch(request.amountIn, settled);
        manager.take(currencyOut, request.recipient, amountOut);
        return abi.encode(amountOut);
    }

    function _context() private view returns (bytes32 value) {
        bytes32 slot = _CONTEXT_SLOT;
        assembly ("memory-safe") {
            value := tload(slot)
        }
    }

    function _setContext(bytes32 value) private {
        bytes32 slot = _CONTEXT_SLOT;
        assembly ("memory-safe") {
            tstore(slot, value)
        }
    }

    function _balance(address token) private view returns (uint256) {
        return IERC20Minimal(token).balanceOf(address(this));
    }

    function _safeTransferFrom(address token, address from, address to, uint256 amount) private {
        _checkedCall(token, abi.encodeCall(IERC20Minimal.transferFrom, (from, to, amount)));
    }

    function _safeTransfer(address token, address to, uint256 amount) private {
        _checkedCall(token, abi.encodeCall(IERC20Minimal.transfer, (to, amount)));
    }

    /// @dev Bubbles the token's revert data, treats an empty return as success (non-standard tokens) and a `false`
    ///      return as failure. A target without code is a failure.
    function _checkedCall(address token, bytes memory payload) private {
        if (token.code.length == 0) revert TransferFailed();
        (bool ok, bytes memory result) = token.call(payload);
        if (!ok) {
            if (result.length == 0) revert TransferFailed();
            assembly ("memory-safe") {
                revert(add(result, 32), mload(result))
            }
        }
        if (result.length != 0 && (result.length != 32 || abi.decode(result, (uint256)) != 1)) revert TransferFailed();
    }
}
