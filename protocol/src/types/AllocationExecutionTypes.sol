// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {AllocationMath} from "../libraries/AllocationMath.sol";
import {
    AllocationContext,
    AllocationPlan,
    AllocationRequest,
    EpochConfig,
    EpochState,
    Phase,
    PlannedPosition,
    PolicyRecord
} from "./EnsembleTypes.sol";

bytes32 constant FIVE_RANGE_APPLY_DOMAIN = keccak256("ENSEMBLELP_FIVE_RANGE_APPLY_V1");
bytes32 constant FIVE_RANGE_REMOVE_DOMAIN = keccak256("ENSEMBLELP_FIVE_RANGE_REMOVE_V1");
bytes32 constant FIVE_RANGE_EVIDENCE_DOMAIN = keccak256("ENSEMBLELP_FIVE_RANGE_EVIDENCE_V1");
bytes32 constant DIRECT_POSITION_ALLOCATION_EVIDENCE_DOMAIN =
    keccak256("ENSEMBLELP_DIRECT_POSITION_ALLOCATION_EVIDENCE_V1");

struct FiveRangeApplyOperation {
    bytes32 domain;
    AllocationRequest request;
    AllocationContext context;
    AllocationPlan plan;
    bytes32 evidenceHash;
}

struct FiveRangeRemoveOperation {
    bytes32 domain;
    uint64 epoch;
    PlannedPosition[5] positions;
    uint256 minToken0Out;
    uint256 minToken1Out;
    bytes32 activePositionSetHash;
}

struct FiveRangeApplyReceipt {
    AllocationContext context;
    AllocationPlan plan;
    bytes32 activeSetHash;
    bytes32 evidenceHash;
    int256 delta0;
    int256 delta1;
    uint256 settled0;
    uint256 settled1;
}

struct FiveRangeRemovalLegReceipt {
    PlannedPosition position;
    uint128 liquidityBefore;
    uint128 liquidityAfter;
    int128 delta0;
    int128 delta1;
    int128 fees0;
    int128 fees1;
}

struct FiveRangeRemovalReceipt {
    FiveRangeRemovalLegReceipt[5] legs;
    bytes32 activeSetHash;
    bytes32 evidenceHash;
    uint256 taken0;
    uint256 taken1;
}

interface IEnsembleHookAllocationView {
    function poolKey() external view returns (PoolKey memory);
    function poolId() external view returns (bytes32);
    function getState() external view returns (EpochState memory);
    function getConfig() external view returns (EpochConfig memory);
    function getPolicy(uint64 epoch) external view returns (PolicyRecord memory);
}

interface IERC20Decimals {
    function decimals() external view returns (uint8);
}

/// @dev Public library calls delegatecall from EnsembleRouter: address(this) remains the router,
/// while msg.sender remains the original external caller and is unused by these view proofs.
library FiveRangeAllocationExecution {
    error HookNotConfigured();
    error InvalidAllocationPhase();
    error CohortNotLocked();
    error ObservationAlreadyInitialized();
    error AllocationPolicyMismatch();
    error AllocationBalanceMismatch();
    error NonzeroReservesUnsupported();
    error PoolIdMismatch();
    error ApplicationTickMismatch();
    error AllocationDeltaOverflow();

    function preview(IPoolManager manager, address hook, AllocationRequest calldata request)
        public
        view
        returns (AllocationContext memory context, AllocationPlan memory plan)
    {
        PoolKey memory key;
        EpochState memory state;
        int24 currentTick;
        (context, key, state, currentTick) = _deriveContext(manager, hook);
        _authenticateRequest(hook, request, key, state);
        plan = AllocationMath.computePlan(request, context);
        if (currentTick != plan.applicationTick) revert ApplicationTickMismatch();
        _validateSettlementBounds(plan);
    }

    function proveApply(
        IPoolManager manager,
        address hook,
        AllocationRequest memory request,
        AllocationPlan memory plan
    )
        public
        view
        returns (AllocationContext memory context, PoolKey memory key, EpochState memory state, bytes32 evidenceHash)
    {
        int24 currentTick;
        (context, key, state, currentTick) = _deriveContext(manager, hook);
        _authenticateRequest(hook, request, key, state);
        AllocationMath.verifyPlan(request, context, plan);
        if (currentTick != plan.applicationTick) revert ApplicationTickMismatch();
        _validateSettlementBounds(plan);
        evidenceHash = _evidenceHash(manager, hook, key, state, request, context, plan);
    }

    function _deriveContext(IPoolManager manager, address hook)
        internal
        view
        returns (AllocationContext memory context, PoolKey memory key, EpochState memory state, int24 currentTick)
    {
        if (hook == address(0)) {
            revert HookNotConfigured();
        }
        IEnsembleHookAllocationView allocationHook = IEnsembleHookAllocationView(hook);
        key = allocationHook.poolKey();
        bytes32 actualPoolId = PoolId.unwrap(key.toId());
        if (actualPoolId != allocationHook.poolId()) revert PoolIdMismatch();
        state = allocationHook.getState();
        EpochConfig memory config = allocationHook.getConfig();
        (uint160 sqrtPriceX96, int24 slot0Tick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(actualPoolId));
        currentTick = slot0Tick;
        context = AllocationContext({
            chainId: block.chainid,
            poolId: actualPoolId,
            epoch: state.epoch,
            gridHash: state.gridHash,
            router: address(this),
            openingTick: state.openingReferenceTick,
            config: config,
            sqrtPriceX96: sqrtPriceX96,
            token0Decimals: IERC20Decimals(Currency.unwrap(key.currency0)).decimals(),
            token1Decimals: IERC20Decimals(Currency.unwrap(key.currency1)).decimals()
        });
    }

    function _authenticateRequest(
        address hook,
        AllocationRequest memory request,
        PoolKey memory key,
        EpochState memory state
    ) internal view {
        if (state.phase != Phase.REVEAL) revert InvalidAllocationPhase();
        if (!state.validCohortLocked) revert CohortNotLocked();
        if (state.observationInitialized) revert ObservationAlreadyInitialized();
        PolicyRecord memory policy = IEnsembleHookAllocationView(hook).getPolicy(state.epoch);
        for (uint256 i; i < 5; ++i) {
            if (request.qWad[i] != policy.aggregateQWad[i]) revert AllocationPolicyMismatch();
        }
        if (
            request.available0 != IERC20Minimal(Currency.unwrap(key.currency0)).balanceOf(address(this))
                || request.available1 != IERC20Minimal(Currency.unwrap(key.currency1)).balanceOf(address(this))
        ) revert AllocationBalanceMismatch();
        if (request.reserved0 != 0 || request.reserved1 != 0) revert NonzeroReservesUnsupported();
    }

    function _validateSettlementBounds(AllocationPlan memory plan) internal pure {
        uint256 maxInt128 = uint256(int256(type(int128).max));
        if (plan.totalAmount0 > uint256(type(int256).max) || plan.totalAmount1 > uint256(type(int256).max)) {
            revert AllocationDeltaOverflow();
        }
        for (uint256 i; i < 5; ++i) {
            if (plan.legs[i].amount0 > maxInt128 || plan.legs[i].amount1 > maxInt128) {
                revert AllocationDeltaOverflow();
            }
        }
    }

    function _evidenceHash(
        IPoolManager manager,
        address hook,
        PoolKey memory key,
        EpochState memory state,
        AllocationRequest memory request,
        AllocationContext memory context,
        AllocationPlan memory plan
    ) internal view returns (bytes32) {
        // forge-lint: disable-next-item(asm-keccak256)
        return keccak256(
            abi.encode(
                FIVE_RANGE_EVIDENCE_DOMAIN,
                block.chainid,
                address(this),
                hook,
                manager,
                key,
                state,
                IEnsembleHookAllocationView(hook).getConfig(),
                request,
                context,
                plan
            )
        );
    }
}
