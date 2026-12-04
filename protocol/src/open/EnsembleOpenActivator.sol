// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IUnlockCallback} from "v4-core/src/interfaces/callback/IUnlockCallback.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {ModifyLiquidityParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {DirectPositionRegistry} from "../libraries/DirectPositionRegistry.sol";
import {OpenRosterMath} from "./OpenRosterMath.sol";
import {OpenAggregateReason, OpenPolicy} from "./OpenRosterTypes.sol";
import {EpochConfig, EpochState, Phase, PlannedPosition} from "../types/EnsembleTypes.sol";

interface IOpenRosterHook {
    function owner() external view returns (address);
    function router() external view returns (address);
    function manager() external view returns (IPoolManager);
    function poolId() external view returns (bytes32);
    function poolKey() external view returns (PoolKey memory);
    function getState() external view returns (EpochState memory);
    function getConfig() external view returns (EpochConfig memory);
    function getPolicy(uint64 epoch) external view returns (OpenPolicy memory);
    function markAllocationApplied(
        bytes32 poolId,
        uint64 epoch,
        bytes32 gridHash,
        bytes32 rosterHash,
        bytes32 policyDigest,
        bytes32 activePositionSetHash,
        bytes32 allocationHash,
        int24 startingTick
    ) external;
}

/// @notice Places the five planner rows and starts observation. Testnet demo helper. Owner-activated.
contract EnsembleOpenActivator is IUnlockCallback {
    error UnauthorizedOwner();
    error ZeroManager();
    error ZeroOwner();
    error ZeroHook();
    error HookAlreadySet();
    error HookMismatch();
    error HookNotConfigured();
    error Reentrancy();
    error NotPoolManager();
    error InvalidCallbackContext();
    error NoPolicy();
    error QuoteExceedsMax(uint256 needed, uint256 maximum);
    error TransferFailed();
    error FeeOnTransferToken();
    error SettleMismatch(uint256 expected, uint256 settled);
    error UnexpectedDebt();
    error MinOutNotMet(uint256 received, uint256 minimum);
    error AllocationInactive();
    error WrongPhase(Phase actual);

    event AllocationActivated(
        bytes32 indexed poolId, uint64 indexed epoch, bytes32 positionSetHash, uint256 amount0, uint256 amount1
    );
    event AllocationRemoved(bytes32 indexed poolId, uint64 indexed epoch, uint256 amount0, uint256 amount1);

    bytes32 internal constant ALLOCATION_DOMAIN = keccak256("ENSEMBLELP_OPEN_ALLOCATION_V1");
    bytes32 internal constant CONSUMED = bytes32(uint256(1));

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    IPoolManager public immutable manager;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    address public immutable owner;

    address public hook;
    mapping(uint64 epoch => bool active) public allocationActive;
    mapping(uint64 epoch => PlannedPosition[5] rows) internal _rows;

    bool internal _entered;
    bytes32 internal _pending;

    constructor(IPoolManager manager_, address owner_) {
        if (address(manager_) == address(0)) revert ZeroManager();
        if (owner_ == address(0)) revert ZeroOwner();
        manager = manager_;
        owner = owner_;
    }

    modifier onlyOwner() {
        if (msg.sender != owner) revert UnauthorizedOwner();
        _;
    }

    function setHook(address hook_) external onlyOwner {
        if (hook != address(0)) revert HookAlreadySet();
        if (hook_ == address(0)) revert ZeroHook();
        IOpenRosterHook bound = IOpenRosterHook(hook_);
        if (bound.router() != address(this) || bound.owner() != owner || address(bound.manager()) != address(manager)) {
            revert HookMismatch();
        }
        hook = hook_;
    }

    function preview(uint128[5] calldata probes, uint256 lambdaWad)
        external
        view
        returns (PlannedPosition[5] memory rows, uint256 amount0, uint256 amount1, uint160 sqrtPriceX96, int24 tick)
    {
        if (hook == address(0)) revert HookNotConfigured();
        IOpenRosterHook bound = IOpenRosterHook(hook);
        EpochState memory state = bound.getState();
        OpenPolicy memory policy = bound.getPolicy(state.epoch);
        if (policy.reason != OpenAggregateReason.SINGLE_VALID && policy.reason != OpenAggregateReason.COHORT_VALID) {
            revert NoPolicy();
        }
        (uint160 price, int24 currentTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(bound.poolId()));
        rows = _buildRows(bound, state, probes, lambdaWad, policy.aggregateQWad);
        for (uint256 i; i < 5; ++i) {
            (uint256 leg0, uint256 leg1) =
                OpenRosterMath.amountsForBin(rows[i].lower, rows[i].upper, price, rows[i].liquidity);
            amount0 = _checkedAdd(amount0, leg0);
            amount1 = _checkedAdd(amount1, leg1);
        }
        return (rows, amount0, amount1, price, currentTick);
    }

    function activate(uint128[5] calldata probes, uint256 lambdaWad, uint256 maxToken0, uint256 maxToken1)
        external
        onlyOwner
    {
        if (_entered) revert Reentrancy();
        _entered = true;
        if (hook == address(0)) revert HookNotConfigured();
        IOpenRosterHook bound = IOpenRosterHook(hook);
        EpochState memory state = bound.getState();
        OpenPolicy memory policy = bound.getPolicy(state.epoch);
        if (policy.reason != OpenAggregateReason.SINGLE_VALID && policy.reason != OpenAggregateReason.COHORT_VALID) {
            revert NoPolicy();
        }
        PoolKey memory key = bound.poolKey();
        (uint160 price, int24 tick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(bound.poolId()));
        PlannedPosition[5] memory rows = _buildRows(bound, state, probes, lambdaWad, policy.aggregateQWad);
        uint256 need0;
        uint256 need1;
        for (uint256 i; i < 5; ++i) {
            (uint256 leg0, uint256 leg1) =
                OpenRosterMath.amountsForBin(rows[i].lower, rows[i].upper, price, rows[i].liquidity);
            need0 = _checkedAdd(need0, leg0);
            need1 = _checkedAdd(need1, leg1);
        }
        if (need0 > maxToken0) revert QuoteExceedsMax(need0, maxToken0);
        if (need1 > maxToken1) revert QuoteExceedsMax(need1, maxToken1);
        _pull(Currency.unwrap(key.currency0), msg.sender, maxToken0);
        _pull(Currency.unwrap(key.currency1), msg.sender, maxToken1);

        bytes memory data = abi.encode(uint256(1), rows);
        // forge-lint: disable-next-line(asm-keccak256)
        _pending = keccak256(data);
        manager.unlock(data);
        _pending = bytes32(0);
        _refund(Currency.unwrap(key.currency0), msg.sender);
        _refund(Currency.unwrap(key.currency1), msg.sender);

        PlannedPosition[] memory dynamicRows = _asDynamic(rows);
        bytes32 setHash =
            DirectPositionRegistry.positionSetHash(block.chainid, bound.poolId(), address(this), dynamicRows);
        // forge-lint: disable-next-line(asm-keccak256)
        bytes32 allocationHash = keccak256(abi.encode(ALLOCATION_DOMAIN, probes, lambdaWad, _liquidities(rows)));
        bound.markAllocationApplied(
            bound.poolId(),
            state.epoch,
            state.gridHash,
            state.rosterHash,
            state.policyDigest,
            setHash,
            allocationHash,
            tick
        );
        for (uint256 i; i < 5; ++i) {
            _rows[state.epoch][i] = rows[i];
        }
        allocationActive[state.epoch] = true;
        _entered = false;
        emit AllocationActivated(bound.poolId(), state.epoch, setHash, need0, need1);
    }

    function remove(uint64 epoch, uint256 minToken0, uint256 minToken1) external onlyOwner {
        if (_entered) revert Reentrancy();
        _entered = true;
        if (!allocationActive[epoch]) revert AllocationInactive();
        IOpenRosterHook bound = IOpenRosterHook(hook);
        EpochState memory state = bound.getState();
        if (state.phase != Phase.FINALIZED || state.epoch != epoch) revert WrongPhase(state.phase);
        PlannedPosition[5] memory rows = _load(epoch);
        bytes memory data = abi.encode(uint256(2), rows);
        // forge-lint: disable-next-line(asm-keccak256)
        _pending = keccak256(data);
        bytes memory result = manager.unlock(data);
        _pending = bytes32(0);
        (uint256 amount0, uint256 amount1) = abi.decode(result, (uint256, uint256));
        if (amount0 < minToken0) revert MinOutNotMet(amount0, minToken0);
        if (amount1 < minToken1) revert MinOutNotMet(amount1, minToken1);
        allocationActive[epoch] = false;
        _entered = false;
        emit AllocationRemoved(bound.poolId(), epoch, amount0, amount1);
    }

    function unlockCallback(bytes calldata data) external returns (bytes memory) {
        if (msg.sender != address(manager)) revert NotPoolManager();
        if (_pending == bytes32(0) || _pending == CONSUMED || keccak256(data) != _pending) {
            revert InvalidCallbackContext();
        }
        _pending = CONSUMED;
        (uint256 kind, PlannedPosition[5] memory rows) = abi.decode(data, (uint256, PlannedPosition[5]));
        PoolKey memory key = IOpenRosterHook(hook).poolKey();
        int256 sum0;
        int256 sum1;
        int256 direction = kind == 1 ? int256(1) : -int256(1);
        for (uint256 i; i < 5; ++i) {
            (BalanceDelta delta,) = manager.modifyLiquidity(
                key,
                ModifyLiquidityParams({
                    tickLower: rows[i].lower,
                    tickUpper: rows[i].upper,
                    liquidityDelta: direction * int256(uint256(rows[i].liquidity)),
                    salt: rows[i].salt
                }),
                ""
            );
            sum0 += int256(delta.amount0());
            sum1 += int256(delta.amount1());
        }
        if (kind == 1) {
            _settle(key.currency0, sum0);
            _settle(key.currency1, sum1);
            return "";
        }
        uint256 out0 = _takePositive(key.currency0, sum0, owner);
        uint256 out1 = _takePositive(key.currency1, sum1, owner);
        return abi.encode(out0, out1);
    }

    function _buildRows(
        IOpenRosterHook bound,
        EpochState memory state,
        uint128[5] memory probes,
        uint256 lambdaWad,
        uint256[5] memory qWad
    ) internal view returns (PlannedPosition[5] memory rows) {
        EpochConfig memory config = bound.getConfig();
        uint128[5] memory liquidity = OpenRosterMath.planLiquidities(probes, qWad, lambdaWad);
        int24[4] memory cuts = DirectPositionRegistry.fiveBinCuts(state.openingReferenceTick, config);
        (int24 tailLower, int24 tailUpper) = DirectPositionRegistry.fiveBinTailBounds(config.tickSpacing);
        for (uint8 i; i < 5; ++i) {
            rows[i] = PlannedPosition({
                salt: DirectPositionRegistry.positionSalt(
                    block.chainid, bound.poolId(), state.epoch, state.gridHash, address(this), i
                ),
                lower: i == 0 ? tailLower : cuts[i - 1],
                upper: i == 4 ? tailUpper : cuts[i],
                liquidity: liquidity[i]
            });
        }
    }

    function _load(uint64 epoch) internal view returns (PlannedPosition[5] memory rows) {
        for (uint256 i; i < 5; ++i) {
            rows[i] = _rows[epoch][i];
        }
    }

    function _asDynamic(PlannedPosition[5] memory rows) internal pure returns (PlannedPosition[] memory out) {
        out = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            out[i] = rows[i];
        }
    }

    function _liquidities(PlannedPosition[5] memory rows) internal pure returns (uint128[5] memory liquidity) {
        for (uint256 i; i < 5; ++i) {
            liquidity[i] = rows[i].liquidity;
        }
    }

    function _settle(Currency currency, int256 delta) internal {
        if (delta == 0) return;
        if (delta > 0) {
            manager.take(currency, address(this), uint256(delta));
            return;
        }
        uint256 amount = uint256(-delta);
        manager.sync(currency);
        _safeTransfer(Currency.unwrap(currency), address(manager), amount);
        uint256 settled = manager.settle();
        if (settled != amount) revert SettleMismatch(amount, settled);
    }

    function _takePositive(Currency currency, int256 delta, address to) internal returns (uint256 received) {
        if (delta < 0) revert UnexpectedDebt();
        if (delta == 0) return 0;
        received = uint256(delta);
        manager.take(currency, to, received);
    }

    function _pull(address token, address from, uint256 amount) internal {
        if (amount == 0) return;
        uint256 beforeBalance = IERC20Minimal(token).balanceOf(address(this));
        _safeTransferFrom(token, from, address(this), amount);
        if (IERC20Minimal(token).balanceOf(address(this)) - beforeBalance != amount) revert FeeOnTransferToken();
    }

    function _refund(address token, address to) internal {
        uint256 balance = IERC20Minimal(token).balanceOf(address(this));
        if (balance > 0) _safeTransfer(token, to, balance);
    }

    function _safeTransferFrom(address token, address from, address to, uint256 amount) internal {
        _checkedCall(token, abi.encodeCall(IERC20Minimal.transferFrom, (from, to, amount)));
    }

    function _safeTransfer(address token, address to, uint256 amount) internal {
        _checkedCall(token, abi.encodeCall(IERC20Minimal.transfer, (to, amount)));
    }

    function _checkedCall(address token, bytes memory payload) internal {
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

    function _checkedAdd(uint256 a, uint256 b) internal pure returns (uint256) {
        if (b > type(uint256).max - a) revert QuoteExceedsMax(a, b);
        return a + b;
    }
}
