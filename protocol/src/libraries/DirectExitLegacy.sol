// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {BalanceDelta} from "v4-core/src/types/BalanceDelta.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {ModifyLiquidityParams} from "v4-core/src/types/PoolOperation.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {DirectPositionRegistry} from "./DirectPositionRegistry.sol";
import {
    DirectPositionAction,
    DirectPositionOperation,
    DirectPositionReceipt,
    AllocationContext,
    EpochState,
    Phase,
    PlannedPosition
} from "../types/EnsembleTypes.sol";
import {
    DIRECT_POSITION_ALLOCATION_EVIDENCE_DOMAIN,
    FiveRangeAllocationExecution,
    FiveRangeApplyOperation,
    FiveRangeApplyReceipt,
    FiveRangeRemoveOperation,
    FiveRangeRemovalLegReceipt,
    FiveRangeRemovalReceipt,
    IEnsembleHookAllocationView
} from "../types/AllocationExecutionTypes.sol";

interface IEnsembleLegacyHook {
    function validateDirectPositionOperation(DirectPositionOperation memory operation) external view;
}

interface IEnsembleLegacyHookCallback {
    function markAllocationApplied(
        bytes32 poolId_,
        uint64 epoch,
        bytes32 gridHash,
        bytes32 rosterHash_,
        bytes32 policyDigest_,
        bytes32 activePositionSetHash_,
        bytes32 allocationHash_,
        int24 startingTick_
    ) external;
}

interface IEnsembleLegacyRouterView {
    function fiveRangeAllocationActive(uint64 epoch) external view returns (bool);
    function fiveRangePositionSetHash(uint64 epoch) external view returns (bytes32);
    function fiveRangeCurrentPositionSetHash(uint64 epoch) external view returns (bytes32);
    function fiveRangeAllocationEvidenceHash(uint64 epoch) external view returns (bytes32);
}

library DirectExitLegacy {
    error PositionLiquidityMismatch();
    error TokenLimitExceeded();
    error ERC20TransferFailed();
    error SettlementMismatch();
    error InsufficientTokenBalance();
    error BalanceMismatch();
    error InvalidAllocationPhase();
    error AllocationEvidenceMismatch();
    error FiveRangeAllocationNotActive();
    error AllocationSetMismatch();
    error PoolIdMismatch();
    error DeltaOverflow();
    error ApplicationTickMismatch();

    function executeFiveRangeApply(IPoolManager manager, address hook, FiveRangeApplyOperation memory operation)
        public
        returns (FiveRangeApplyReceipt memory receipt)
    {
        (AllocationContext memory context, PoolKey memory key, EpochState memory state, bytes32 evidenceHash) =
            FiveRangeAllocationExecution.proveApply(manager, hook, operation.request, operation.plan);
        if (
            keccak256(abi.encode(context)) != keccak256(abi.encode(operation.context))
                || evidenceHash != operation.evidenceHash
        ) revert AllocationEvidenceMismatch();
        int256 aggregate0;
        int256 aggregate1;
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = operation.plan.legs[i].position;
            (uint128 liquidityBefore,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(context.poolId), address(this), position.lower, position.upper, position.salt
            );
            (BalanceDelta callerDelta, BalanceDelta feesAccrued) = manager.modifyLiquidity(
                key,
                ModifyLiquidityParams({
                    tickLower: position.lower,
                    tickUpper: position.upper,
                    liquidityDelta: int256(uint256(position.liquidity)),
                    salt: position.salt
                }),
                ""
            );
            (uint128 liquidityAfter,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(context.poolId), address(this), position.lower, position.upper, position.salt
            );
            if (liquidityBefore != 0 || liquidityAfter != position.liquidity) revert PositionLiquidityMismatch();
            if (feesAccrued.amount0() != 0 || feesAccrued.amount1() != 0) revert SettlementMismatch();
            if (
                int256(callerDelta.amount0()) != -int256(operation.plan.legs[i].amount0)
                    || int256(callerDelta.amount1()) != -int256(operation.plan.legs[i].amount1)
            ) revert SettlementMismatch();
            aggregate0 = _checkedAdd(aggregate0, callerDelta.amount0());
            aggregate1 = _checkedAdd(aggregate1, callerDelta.amount1());
        }
        (uint256 settled0,) =
            _resolveDelta(manager, key.currency0, aggregate0, operation.plan.totalAmount0, true, address(this));
        (uint256 settled1,) =
            _resolveDelta(manager, key.currency1, aggregate1, operation.plan.totalAmount1, true, address(this));
        if (settled0 != operation.plan.totalAmount0 || settled1 != operation.plan.totalAmount1) {
            revert SettlementMismatch();
        }
        PlannedPosition[] memory rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = operation.plan.legs[i].position;
        }
        bytes32 activeSetHash =
            DirectPositionRegistry.positionSetHash(block.chainid, context.poolId, address(this), rows);
        (, int24 allocationTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(context.poolId));
        if (allocationTick != operation.plan.applicationTick) revert ApplicationTickMismatch();
        IEnsembleLegacyHookCallback(hook)
            .markAllocationApplied(
                context.poolId,
                context.epoch,
                state.gridHash,
                state.rosterHash,
                state.policyDigest,
                activeSetHash,
                evidenceHash,
                allocationTick
            );
        receipt = FiveRangeApplyReceipt({
            context: context,
            plan: operation.plan,
            activeSetHash: activeSetHash,
            evidenceHash: evidenceHash,
            delta0: aggregate0,
            delta1: aggregate1,
            settled0: settled0,
            settled1: settled1
        });
    }

    function executeFiveRangeRemoval(IPoolManager manager, address hook, FiveRangeRemoveOperation memory operation)
        public
        returns (FiveRangeRemovalReceipt memory receipt)
    {
        (PoolKey memory key, EpochState memory state) = validateFiveRangeRemoval(manager, hook, operation);
        receipt.activeSetHash = state.activePositionSetHash;
        receipt.evidenceHash = IEnsembleLegacyRouterView(address(this)).fiveRangeAllocationEvidenceHash(operation.epoch);
        int256 aggregate0;
        int256 aggregate1;
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = operation.positions[i];
            (uint128 liquidityBefore,,) = StateLibrary.getPositionInfo(
                manager,
                PoolId.wrap(IEnsembleHookAllocationView(hook).poolId()),
                address(this),
                position.lower,
                position.upper,
                position.salt
            );
            if (liquidityBefore != position.liquidity) revert PositionLiquidityMismatch();
            if (liquidityBefore == 0) {
                receipt.legs[i] = FiveRangeRemovalLegReceipt({
                    position: position, liquidityBefore: 0, liquidityAfter: 0, delta0: 0, delta1: 0, fees0: 0, fees1: 0
                });
                continue;
            }
            (BalanceDelta callerDelta, BalanceDelta feesAccrued) = manager.modifyLiquidity(
                key,
                ModifyLiquidityParams({
                    tickLower: position.lower,
                    tickUpper: position.upper,
                    liquidityDelta: -int256(uint256(position.liquidity)),
                    salt: position.salt
                }),
                ""
            );
            (uint128 liquidityAfter,,) = StateLibrary.getPositionInfo(
                manager,
                PoolId.wrap(IEnsembleHookAllocationView(hook).poolId()),
                address(this),
                position.lower,
                position.upper,
                position.salt
            );
            if (liquidityAfter != 0) revert PositionLiquidityMismatch();
            if (callerDelta.amount0() < 0 || callerDelta.amount1() < 0) revert SettlementMismatch();
            receipt.legs[i] = FiveRangeRemovalLegReceipt({
                position: position,
                liquidityBefore: liquidityBefore,
                liquidityAfter: liquidityAfter,
                delta0: callerDelta.amount0(),
                delta1: callerDelta.amount1(),
                fees0: feesAccrued.amount0(),
                fees1: feesAccrued.amount1()
            });
            aggregate0 = _checkedAdd(aggregate0, callerDelta.amount0());
            aggregate1 = _checkedAdd(aggregate1, callerDelta.amount1());
        }
        (, receipt.taken0) =
            _resolveDelta(manager, key.currency0, aggregate0, operation.minToken0Out, false, address(this));
        (, receipt.taken1) =
            _resolveDelta(manager, key.currency1, aggregate1, operation.minToken1Out, false, address(this));
    }

    function validateFiveRangeRemoval(IPoolManager manager, address hook, FiveRangeRemoveOperation memory operation)
        public
        view
        returns (PoolKey memory key, EpochState memory state)
    {
        manager;
        IEnsembleHookAllocationView allocationHook = IEnsembleHookAllocationView(hook);
        key = allocationHook.poolKey();
        bytes32 actualPoolId = PoolId.unwrap(key.toId());
        if (actualPoolId != allocationHook.poolId()) revert PoolIdMismatch();
        state = allocationHook.getState();
        if (state.phase != Phase.FINALIZED) revert InvalidAllocationPhase();
        if (operation.epoch != state.epoch) revert AllocationEvidenceMismatch();
        IEnsembleLegacyRouterView router = IEnsembleLegacyRouterView(address(this));
        if (!router.fiveRangeAllocationActive(operation.epoch)) revert FiveRangeAllocationNotActive();
        PlannedPosition[] memory rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = operation.positions[i];
        }
        bytes32 actualSetHash = DirectPositionRegistry.positionSetHash(block.chainid, actualPoolId, address(this), rows);
        if (
            operation.activePositionSetHash != actualSetHash
                || router.fiveRangeCurrentPositionSetHash(operation.epoch) != actualSetHash
                || router.fiveRangePositionSetHash(operation.epoch) != state.activePositionSetHash
        ) revert AllocationSetMismatch();
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = operation.positions[i];
            (uint128 actual,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(actualPoolId), address(this), position.lower, position.upper, position.salt
            );
            if (actual != position.liquidity) revert PositionLiquidityMismatch();
        }
    }

    function executeCenter(IPoolManager manager, address hook, DirectPositionOperation memory operation)
        public
        returns (DirectPositionReceipt memory receipt)
    {
        IEnsembleLegacyHook(hook).validateDirectPositionOperation(operation);
        PlannedPosition memory position = operation.position;
        (uint128 liquidityBefore,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(operation.poolId), address(this), position.lower, position.upper, position.salt
        );
        bool isApply = operation.action == DirectPositionAction.APPLY;
        bool isIncrease = operation.action == DirectPositionAction.INCREASE;
        bool isReduce = operation.action == DirectPositionAction.REDUCE;
        bool isInput = isApply || isIncrease;
        int256 liquidityDelta = isInput ? int256(uint256(position.liquidity)) : -int256(uint256(position.liquidity));
        (BalanceDelta callerDelta, BalanceDelta feesAccrued) = manager.modifyLiquidity(
            operation.key,
            ModifyLiquidityParams({
                tickLower: position.lower,
                tickUpper: position.upper,
                liquidityDelta: liquidityDelta,
                salt: position.salt
            }),
            ""
        );
        (uint128 liquidityAfter,,) = StateLibrary.getPositionInfo(
            manager, PoolId.wrap(operation.poolId), address(this), position.lower, position.upper, position.salt
        );
        if (isApply) {
            if (liquidityBefore != 0 || liquidityAfter != position.liquidity) revert PositionLiquidityMismatch();
        } else if (isIncrease) {
            if (uint256(liquidityAfter) != uint256(liquidityBefore) + position.liquidity) {
                revert PositionLiquidityMismatch();
            }
        } else if (isReduce) {
            if (liquidityBefore <= position.liquidity || liquidityAfter != liquidityBefore - position.liquidity) {
                revert PositionLiquidityMismatch();
            }
        } else if (liquidityBefore != position.liquidity || liquidityAfter != 0) {
            revert PositionLiquidityMismatch();
        }
        receipt.delta0 = callerDelta.amount0();
        receipt.delta1 = callerDelta.amount1();
        receipt.fees0 = feesAccrued.amount0();
        receipt.fees1 = feesAccrued.amount1();
        (receipt.settled0, receipt.taken0) = _resolveDelta(
            manager, operation.key.currency0, receipt.delta0, operation.token0Limit, isInput, operation.recipient
        );
        (receipt.settled1, receipt.taken1) = _resolveDelta(
            manager, operation.key.currency1, receipt.delta1, operation.token1Limit, isInput, operation.recipient
        );
        receipt.liquidityAfter = liquidityAfter;
        if (isApply) {
            PlannedPosition[] memory positions = new PlannedPosition[](1);
            positions[0] = position;
            bytes32 activeSetHash =
                DirectPositionRegistry.positionSetHash(block.chainid, operation.poolId, address(this), positions);
            bytes32 allocationHash = keccak256(
                abi.encode(
                    DIRECT_POSITION_ALLOCATION_EVIDENCE_DOMAIN, block.chainid, address(this), hook, manager, operation
                )
            );
            (, int24 currentTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(operation.poolId));
            IEnsembleLegacyHookCallback(hook)
                .markAllocationApplied(
                    operation.poolId,
                    operation.epoch,
                    operation.gridHash,
                    operation.rosterHash,
                    operation.policyDigest,
                    activeSetHash,
                    allocationHash,
                    currentTick
                );
        }
    }

    function _checkedAdd(int256 total, int128 delta) internal pure returns (int256) {
        int256 value = int256(delta);
        if ((value > 0 && total > type(int256).max - value) || (value < 0 && total < type(int256).min - value)) {
            revert DeltaOverflow();
        }
        return total + value;
    }

    function _resolveDelta(
        IPoolManager manager,
        Currency currency,
        int256 delta,
        uint256 limit,
        bool isInput,
        address recipient
    ) internal returns (uint256 settled, uint256 taken) {
        if (delta == 0) {
            if (!isInput && limit > 0) revert TokenLimitExceeded();
            return (0, 0);
        }
        address token = Currency.unwrap(currency);
        uint256 managerBefore = IERC20Minimal(token).balanceOf(address(manager));
        if (delta < 0) {
            // The negative branch is explicit, so the signed magnitude fits uint256.
            // forge-lint: disable-next-line(unsafe-typecast)
            settled = uint256(int256(-delta));
            if (isInput && settled > limit) revert TokenLimitExceeded();
            uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
            if (routerBefore < settled) revert InsufficientTokenBalance();
            manager.sync(currency);
            if (!IERC20Minimal(token).transfer(address(manager), settled)) revert ERC20TransferFailed();
            if (manager.settle() != settled) revert SettlementMismatch();
            if (IERC20Minimal(token).balanceOf(address(manager)) != managerBefore + settled) revert BalanceMismatch();
            if (IERC20Minimal(token).balanceOf(address(this)) != routerBefore - settled) revert BalanceMismatch();
        } else {
            // The positive branch proves this conversion cannot change sign or truncate.
            // forge-lint: disable-next-line(unsafe-typecast)
            taken = uint256(int256(delta));
            if (!isInput && taken < limit) revert TokenLimitExceeded();
            uint256 recipientBefore = IERC20Minimal(token).balanceOf(recipient);
            manager.take(currency, recipient, taken);
            if (IERC20Minimal(token).balanceOf(address(manager)) != managerBefore - taken) revert BalanceMismatch();
            if (IERC20Minimal(token).balanceOf(recipient) != recipientBefore + taken) revert BalanceMismatch();
        }
    }
}
