// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {PoolManager} from "v4-core/src/PoolManager.sol";
import {SqrtPriceMath} from "v4-core/src/libraries/SqrtPriceMath.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {TestSwapRouter, V4HarnessBase} from "./V4HarnessBase.t.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {AllocationMath} from "../../src/libraries/AllocationMath.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";
import {
    AllocationContext,
    AllocationPlan,
    AllocationRequest,
    DirectPositionAction,
    DirectPositionOperation,
    EpochConfig,
    EpochState,
    Phase,
    PlannedPosition,
    PolicyRecord
} from "../../src/types/EnsembleTypes.sol";
import {
    FIVE_RANGE_APPLY_DOMAIN,
    FIVE_RANGE_EVIDENCE_DOMAIN,
    FiveRangeApplyOperation,
    FiveRangeApplyReceipt,
    FiveRangeRemovalReceipt
} from "../../src/types/AllocationExecutionTypes.sol";

contract FiveRangeAllocationLifecycleTest is V4HarnessBase {
    struct Snapshot {
        uint256 router0;
        uint256 router1;
        uint256 manager0;
        uint256 manager1;
        bytes32 stateHash;
    }

    function test_previewDerivesActualContextPolicyDecimalsBalancesAndFivePositiveLegs() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();

        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);

        EpochState memory state = hook.getState();
        assertEq(uint256(state.phase), uint256(Phase.REVEAL));
        assertEq(context.chainId, block.chainid);
        assertEq(context.poolId, hook.poolId());
        assertEq(context.epoch, state.epoch);
        assertEq(context.gridHash, state.gridHash);
        assertEq(context.router, address(router));
        assertEq(context.openingTick, OPENING_TICK);
        assertEq(context.sqrtPriceX96, TickMath.getSqrtPriceAtTick(OPENING_TICK));
        assertEq(context.token0Decimals, 18);
        assertEq(context.token1Decimals, 18);
        assertEq(keccak256(abi.encode(context.config)), keccak256(abi.encode(hook.getConfig())));
        assertEq(plan.sqrtPriceX96, context.sqrtPriceX96);
        assertEq(plan.applicationTick, OPENING_TICK);
        assertEq(plan.totalAmount0, _sumAmount0(plan));
        assertEq(plan.totalAmount1, _sumAmount1(plan));
        assertGt(plan.totalAmount0, 0);
        assertGt(plan.totalAmount1, 0);
        assertLe(plan.totalAmount0, request.available0);
        assertLe(plan.totalAmount1, request.available1);
        for (uint256 i; i < 5; ++i) {
            assertGt(plan.legs[i].position.liquidity, 0);
            assertGt(plan.legs[i].probeLiquidity, 0);
            assertGt(plan.legs[i].quoteValue, 0);
            assertEq(plan.legs[i].position.salt, _expectedSalt(state.epoch, state.gridHash, i));
        }

        AllocationRequest memory differentSource = _copyRequest(request);
        differentSource.sourceIdentity = bytes32(uint256(differentSource.sourceIdentity) ^ 1);
        (AllocationContext memory differentSourceContext, AllocationPlan memory differentSourcePlan) =
            router.previewFiveRangeAllocation(differentSource);
        bytes32 expectedSetHash = keccak256(abi.encode(block.chainid, hook.poolId(), address(router), _rows(plan)));
        bytes32 differentSourceSetHash =
            keccak256(abi.encode(block.chainid, hook.poolId(), address(router), _rows(differentSourcePlan)));
        assertEq(differentSourceSetHash, expectedSetHash);
        assertNotEq(
            _evidenceHash(differentSource, differentSourceContext, differentSourcePlan),
            _evidenceHash(request, context, plan)
        );
    }

    function test_centerApplicationAlsoWritesStateAndPolicyAllocationHash() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        EpochState memory beforeApply = hook.getState();
        DirectPositionOperation memory operation = DirectPositionOperation({
            action: DirectPositionAction.APPLY,
            key: hook.poolKey(),
            poolId: hook.poolId(),
            epoch: beforeApply.epoch,
            gridHash: beforeApply.gridHash,
            rosterHash: beforeApply.rosterHash,
            policyDigest: beforeApply.policyDigest,
            position: hook.previewCenterPosition(1e18),
            token0Limit: type(uint256).max,
            token1Limit: type(uint256).max,
            recipient: address(router)
        });
        bytes32 expectedAllocationHash = _directPositionAllocationHash(operation);
        DirectPositionOperation memory differentLimit = abi.decode(abi.encode(operation), (DirectPositionOperation));
        differentLimit.token0Limit -= 1;
        bytes32 differentLimitAllocationHash = _directPositionAllocationHash(differentLimit);
        assertNotEq(differentLimitAllocationHash, expectedAllocationHash);

        PlannedPosition[] memory rows = new PlannedPosition[](1);
        rows[0] = operation.position;
        bytes32 expectedSetHash =
            DirectPositionRegistry.positionSetHash(block.chainid, operation.poolId, address(router), rows);
        rows[0] = differentLimit.position;
        bytes32 differentLimitSetHash =
            DirectPositionRegistry.positionSetHash(block.chainid, operation.poolId, address(router), rows);
        assertEq(differentLimitSetHash, expectedSetHash);
        assertNotEq(expectedAllocationHash, expectedSetHash);

        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);

        EpochState memory state = hook.getState();
        assertNotEq(state.activePositionSetHash, bytes32(0));
        assertEq(state.activePositionSetHash, expectedSetHash);
        assertEq(state.allocationHash, expectedAllocationHash);
        assertEq(hook.getPolicy(state.epoch).allocationHash, expectedAllocationHash);
        assertNotEq(state.allocationHash, state.activePositionSetHash);
    }

    function test_applyMintsFiveRealPositionsSettlesOnceAndStoresEvidence() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        PlannedPosition[] memory rows = _rows(plan);
        bytes32 expectedSetHash = keccak256(abi.encode(block.chainid, hook.poolId(), address(router), rows));
        bytes32 expectedEvidence = _evidenceHash(request, context, plan);
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));

        vm.warp(1040);
        vm.expectEmit(true, true, true, true, address(router));
        emit EnsembleRouter.FiveRangeAllocationEvidence(
            FIVE_RANGE_EVIDENCE_DOMAIN, hook.poolId(), 1, expectedSetHash, expectedEvidence
        );
        vm.prank(OWNER);
        uint256 applyGasBefore = gasleft();
        FiveRangeApplyReceipt memory receipt = router.applyFiveRangeAllocation(request, plan);
        emit log_named_uint("K=5 apply gas", applyGasBefore - gasleft());

        assertEq(keccak256(abi.encode(receipt.context)), keccak256(abi.encode(context)));
        assertEq(keccak256(abi.encode(receipt.plan)), keccak256(abi.encode(plan)));
        assertEq(receipt.activeSetHash, expectedSetHash);
        assertEq(receipt.evidenceHash, expectedEvidence);
        assertEq(receipt.delta0, -int256(plan.totalAmount0));
        assertEq(receipt.delta1, -int256(plan.totalAmount1));
        assertEq(receipt.settled0, plan.totalAmount0);
        assertEq(receipt.settled1, plan.totalAmount1);
        assertEq(token0.balanceOf(address(router)), request.available0 - plan.totalAmount0);
        assertEq(token1.balanceOf(address(router)), request.available1 - plan.totalAmount1);
        assertEq(token0.balanceOf(address(manager)), manager0Before + plan.totalAmount0);
        assertEq(token1.balanceOf(address(manager)), manager1Before + plan.totalAmount1);
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = plan.legs[i].position;
            (uint128 liquidity,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), position.lower, position.upper, position.salt
            );
            assertEq(liquidity, position.liquidity);
        }
        assertTrue(router.fiveRangeAllocationActive(1));
        assertEq(router.fiveRangePositionSetHash(1), expectedSetHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), expectedEvidence);
        EpochState memory state = hook.getState();
        assertEq(uint256(state.phase), uint256(Phase.ACTIVE));
        assertTrue(state.observationInitialized);
        assertEq(state.activePositionSetHash, expectedSetHash);
        assertEq(state.allocationHash, expectedEvidence);
        assertEq(hook.getPolicy(1).allocationHash, expectedEvidence);
        assertNotEq(state.allocationHash, state.activePositionSetHash);
    }

    function test_previewAuthenticationRejectsWrongPolicySourceStaleMarkBalanceAndReserves() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();

        request.qWad[0] += 1;
        request.qWad[1] -= 1;
        vm.expectRevert(EnsembleRouter.AllocationPolicyMismatch.selector);
        router.previewFiveRangeAllocation(request);
        request = _request();
        request.sourceIdentity = bytes32(0);
        vm.expectRevert(AllocationMath.InvalidSourceIdentity.selector);
        router.previewFiveRangeAllocation(request);
        request = _request();
        request.markTimestamp = 1;
        request.maxMarkAge = 1;
        vm.expectRevert(AllocationMath.StaleMark.selector);
        router.previewFiveRangeAllocation(request);
        request = _request();
        request.available0 -= 1;
        vm.expectRevert(EnsembleRouter.AllocationBalanceMismatch.selector);
        router.previewFiveRangeAllocation(request);
        request = _request();
        request.reserved1 = 1;
        vm.expectRevert(EnsembleRouter.NonzeroReservesUnsupported.selector);
        router.previewFiveRangeAllocation(request);
    }

    function test_applyAndRemoveAreOwnerGatedAndDuplicateOrCenterApplicationReverts() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        PlannedPosition[5] memory positions = _positions(plan);

        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedOwner.selector);
        router.applyFiveRangeAllocation(request, plan);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedOwner.selector);
        router.removeFiveRangeAllocation(1, positions, 0, 0);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);

        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.InvalidAllocationPhase.selector);
        router.applyFiveRangeAllocation(request, plan);
        vm.prank(OWNER);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochController.WrongPhase.selector, Phase.REVEAL, Phase.ACTIVE));
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleRouter.UnauthorizedOwner.selector);
        router.removeFiveRangeAllocation(1, positions, 0, 0);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.InvalidAllocationPhase.selector);
        router.removeFiveRangeAllocation(1, positions, 0, 0);
    }

    function test_tamperedPlanProbeLambdaAmountSaltSourceAndBalanceRollBackAtomically() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        Snapshot memory snapshot = _snapshot();
        vm.warp(1040);

        AllocationPlan memory mutated = _copyPlan(plan);
        mutated.legs[0].probeLiquidity -= 1;
        _expectApplyRevert(request, mutated, snapshot, AllocationMath.ProbeNotMaximal.selector);
        mutated = _copyPlan(plan);
        mutated.lambdaWad -= 1;
        _expectApplyRevert(request, mutated, snapshot, AllocationMath.PlanMismatch.selector);
        mutated = _copyPlan(plan);
        mutated.legs[2].amount0 += 1;
        _expectApplyRevert(request, mutated, snapshot, AllocationMath.PlanMismatch.selector);
        mutated = _copyPlan(plan);
        mutated.legs[2].position.salt = bytes32(uint256(mutated.legs[2].position.salt) ^ 1);
        _expectApplyRevert(request, mutated, snapshot, AllocationMath.PlanMismatch.selector);
        AllocationRequest memory changedRequest = _copyRequest(request);
        changedRequest.sourceIdentity = bytes32(uint256(changedRequest.sourceIdentity) ^ 1);
        _expectApplyRevert(changedRequest, plan, snapshot, AllocationMath.PlanMismatch.selector);
        changedRequest = _copyRequest(request);
        changedRequest.qWad[0] += 1;
        changedRequest.qWad[1] -= 1;
        _expectApplyRevert(changedRequest, plan, snapshot, EnsembleRouter.AllocationPolicyMismatch.selector);
        changedRequest = _copyRequest(request);
        changedRequest.reserved0 = 1;
        _expectApplyRevert(changedRequest, plan, snapshot, EnsembleRouter.NonzeroReservesUnsupported.selector);
        changedRequest = _copyRequest(request);
        changedRequest.markTimestamp = 1;
        changedRequest.maxMarkAge = 1;
        _expectApplyRevert(changedRequest, plan, snapshot, AllocationMath.StaleMark.selector);

        token0.burn(address(router), 1);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.AllocationBalanceMismatch.selector);
        router.applyFiveRangeAllocation(request, plan);
        Snapshot memory burnedSnapshot = snapshot;
        burnedSnapshot.router0 -= 1;
        _assertNoFiveAllocation(plan, burnedSnapshot);
        token0.mint(address(router), 1);
        snapshot = _snapshot();
        _assertNoFiveAllocation(plan, snapshot);

        FiveRangeApplyOperation memory forged = FiveRangeApplyOperation({
            domain: FIVE_RANGE_APPLY_DOMAIN,
            request: request,
            context: context,
            plan: plan,
            evidenceHash: bytes32(uint256(1))
        });
        vm.expectRevert(EnsembleRouter.UnauthorizedManager.selector);
        router.unlockCallback(abi.encode(forged));
        vm.prank(address(manager));
        vm.expectRevert(EnsembleRouter.PendingOperationMismatch.selector);
        router.unlockCallback(abi.encode(forged));
        _assertNoFiveAllocation(plan, snapshot);

        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);
        assertTrue(router.fiveRangeAllocationActive(1));
        assertTrue(hook.observationInitialized());
    }

    function test_lateApplyRollsBackAllFiveMintsAndSettlement() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        Snapshot memory snapshot = _snapshot();

        vm.warp(1100);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleEpochController.ApplicationWindowClosed.selector);
        router.applyFiveRangeAllocation(request, plan);
        _assertNoFiveAllocation(plan, snapshot);
    }

    function _copyPlan(AllocationPlan memory plan) internal pure returns (AllocationPlan memory) {
        return abi.decode(abi.encode(plan), (AllocationPlan));
    }

    function _copyRequest(AllocationRequest memory request) internal pure returns (AllocationRequest memory) {
        return abi.decode(abi.encode(request), (AllocationRequest));
    }

    function _snapshot() internal view returns (Snapshot memory) {
        return Snapshot({
            router0: token0.balanceOf(address(router)),
            router1: token1.balanceOf(address(router)),
            manager0: token0.balanceOf(address(manager)),
            manager1: token1.balanceOf(address(manager)),
            stateHash: keccak256(abi.encode(hook.getState()))
        });
    }

    function _expectApplyRevert(
        AllocationRequest memory request,
        AllocationPlan memory plan,
        Snapshot memory snapshot,
        bytes4 errorSelector
    ) internal {
        vm.prank(OWNER);
        vm.expectRevert(errorSelector);
        router.applyFiveRangeAllocation(request, plan);
        _assertNoFiveAllocation(plan, snapshot);
    }

    function _assertNoFiveAllocation(AllocationPlan memory plan, Snapshot memory snapshot) internal view {
        assertEq(token0.balanceOf(address(router)), snapshot.router0);
        assertEq(token1.balanceOf(address(router)), snapshot.router1);
        assertEq(token0.balanceOf(address(manager)), snapshot.manager0);
        assertEq(token1.balanceOf(address(manager)), snapshot.manager1);
        assertEq(keccak256(abi.encode(hook.getState())), snapshot.stateHash);
        assertFalse(router.fiveRangeAllocationActive(1));
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = plan.legs[i].position;
            (uint128 liquidity,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), position.lower, position.upper, position.salt
            );
            assertEq(liquidity, 0);
        }
    }

    function test_finalizedRemovalTakesAggregatePrincipalAndFeesAndZeroesFiveLegs() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);

        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);
        vm.warp(1050);
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();

        PlannedPosition[5] memory positions;
        for (uint256 i; i < 5; ++i) {
            positions[i] = plan.legs[i].position;
        }
        bytes32 setHash = router.fiveRangePositionSetHash(1);
        bytes32 evidenceHash = router.fiveRangeAllocationEvidenceHash(1);
        uint256 router0Before = token0.balanceOf(address(router));
        uint256 router1Before = token1.balanceOf(address(router));
        uint256 manager0Before = token0.balanceOf(address(manager));
        uint256 manager1Before = token1.balanceOf(address(manager));
        (uint160 sqrtPriceX96,,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));

        vm.prank(OWNER);
        uint256 removeGasBefore = gasleft();
        FiveRangeRemovalReceipt memory receipt = router.removeFiveRangeAllocation(1, positions, 0, 0);
        emit log_named_uint("K=5 remove gas", removeGasBefore - gasleft());

        uint256 expectedTaken0;
        uint256 expectedTaken1;
        uint256 totalFees0;
        uint256 totalFees1;
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = positions[i];
            (uint256 principal0, uint256 principal1) = _principal(position, sqrtPriceX96);
            assertEq(receipt.legs[i].liquidityBefore, position.liquidity);
            assertEq(receipt.legs[i].liquidityAfter, 0);
            assertGe(receipt.legs[i].delta0, 0);
            assertGe(receipt.legs[i].delta1, 0);
            // Principal is bounded by the planned int128 delta domain in this fixture.
            // forge-lint: disable-next-line(unsafe-typecast)
            assertEq(int256(receipt.legs[i].delta0), int256(principal0) + int256(receipt.legs[i].fees0));
            // forge-lint: disable-next-line(unsafe-typecast)
            assertEq(int256(receipt.legs[i].delta1), int256(principal1) + int256(receipt.legs[i].fees1));
            expectedTaken0 += uint256(int256(receipt.legs[i].delta0));
            expectedTaken1 += uint256(int256(receipt.legs[i].delta1));
            totalFees0 += uint256(int256(receipt.legs[i].fees0));
            totalFees1 += uint256(int256(receipt.legs[i].fees1));
            (uint128 liquidity,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), position.lower, position.upper, position.salt
            );
            assertEq(liquidity, 0);
        }
        assertGt(totalFees0 + totalFees1, 0);
        assertEq(receipt.taken0, expectedTaken0);
        assertEq(receipt.taken1, expectedTaken1);
        assertEq(receipt.activeSetHash, setHash);
        assertEq(receipt.evidenceHash, evidenceHash);
        assertEq(token0.balanceOf(address(router)), router0Before + expectedTaken0);
        assertEq(token1.balanceOf(address(router)), router1Before + expectedTaken1);
        assertEq(token0.balanceOf(address(manager)), manager0Before - expectedTaken0);
        assertEq(token1.balanceOf(address(manager)), manager1Before - expectedTaken1);
        assertFalse(router.fiveRangeAllocationActive(1));
        assertEq(router.fiveRangePositionSetHash(1), setHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), evidenceHash);
        assertEq(hook.getState().activePositionSetHash, setHash);
        assertEq(context.epoch, 1);
    }

    function test_wrongRemovalPlanAndExcessiveMinimumRollBackAndAllowExactRetry() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        PlannedPosition[5] memory positions = _positions(plan);
        Snapshot memory snapshot = _snapshot();

        PlannedPosition[5] memory wrong = _copyPositions(positions);
        wrong[0].salt = bytes32(uint256(wrong[0].salt) ^ 1);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.AllocationSetMismatch.selector);
        router.removeFiveRangeAllocation(1, wrong, 0, 0);
        _assertFiveActive(plan, snapshot);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.AllocationEvidenceMismatch.selector);
        router.removeFiveRangeAllocation(2, positions, 0, 0);
        _assertFiveActive(plan, snapshot);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        router.removeFiveRangeAllocation(1, positions, type(uint256).max, 0);
        _assertFiveActive(plan, snapshot);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.TokenLimitExceeded.selector);
        router.removeFiveRangeAllocation(1, positions, 0, type(uint256).max);
        _assertFiveActive(plan, snapshot);

        vm.prank(OWNER);
        FiveRangeRemovalReceipt memory receipt = router.removeFiveRangeAllocation(1, positions, 0, 0);
        assertGt(receipt.taken0, 0);
        assertGt(receipt.taken1, 0);
        assertFalse(router.fiveRangeAllocationActive(1));
        for (uint256 i; i < 5; ++i) {
            assertEq(receipt.legs[i].liquidityAfter, 0);
        }
    }

    function test_realAfterSwapWorksAfterFallbackRefactorAndFiveRangeApply() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);
        TestSwapRouter swapRouter = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapRouter), 1e21);

        vm.warp(1050);
        swapRouter.swapExactInput(hook.poolKey(), true, -1e18);
        (, int24 actualTick,,) = StateLibrary.getSlot0(manager, PoolId.wrap(hook.poolId()));
        EpochState memory state = hook.getState();
        assertEq(state.observationSwapCount, 1);
        assertEq(state.lastTick, actualTick);
        assertEq(state.lastObservedAt, 1050);
        assertEq(uint256(state.phase), uint256(Phase.ACTIVE));
        assertTrue(router.fiveRangeAllocationActive(1));
    }

    function _copyPositions(PlannedPosition[5] memory positions) internal pure returns (PlannedPosition[5] memory) {
        return abi.decode(abi.encode(positions), (PlannedPosition[5]));
    }

    function _assertFiveActive(AllocationPlan memory plan, Snapshot memory snapshot) internal view {
        assertEq(token0.balanceOf(address(router)), snapshot.router0);
        assertEq(token1.balanceOf(address(router)), snapshot.router1);
        assertEq(token0.balanceOf(address(manager)), snapshot.manager0);
        assertEq(token1.balanceOf(address(manager)), snapshot.manager1);
        assertEq(keccak256(abi.encode(hook.getState())), snapshot.stateHash);
        assertTrue(router.fiveRangeAllocationActive(1));
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = plan.legs[i].position;
            (uint128 liquidity,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), position.lower, position.upper, position.salt
            );
            assertEq(liquidity, position.liquidity);
        }
    }

    function test_liveFiveSetBlocksResetAndRemovalAllowsResetReopenWithPreservedEvidence() public {
        _initializeAndOpen();
        _lockSingle();
        token0.mint(address(router), 1e22);
        token1.mint(address(router), 1e22);
        AllocationRequest memory request = _request();
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
        EpochState memory finalized = hook.getState();
        bytes32 historicalSetHash = router.fiveRangePositionSetHash(1);
        bytes32 historicalEvidence = router.fiveRangeAllocationEvidenceHash(1);
        PlannedPosition[5] memory positions = _positions(plan);

        vm.prank(OWNER);
        vm.expectRevert(bytes4(keccak256("FiveRangePositionStillActive()")));
        hook.resetEpoch();
        assertEq(keccak256(abi.encode(hook.getState())), keccak256(abi.encode(finalized)));
        assertTrue(router.fiveRangeAllocationActive(1));

        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, positions, 0, 0);
        vm.prank(OWNER);
        hook.resetEpoch();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.IDLE));
        assertEq(keccak256(abi.encode(hook.getHistoricalState(1))), keccak256(abi.encode(finalized)));
        assertEq(router.fiveRangePositionSetHash(1), historicalSetHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), historicalEvidence);
        assertFalse(router.fiveRangeAllocationActive(1));

        EpochConfig memory config = _config();
        config.activationDeadline = 1400;
        config.fixedCloseCap = 1500;
        bytes32 gridHash = DirectPositionRegistry.centerGridHash(
            block.chainid, hook.poolId(), OPENING_TICK, config.tickSpacing, config.centralHalfWidth
        );
        vm.prank(OWNER);
        hook.openEpoch(config, int24(999), gridHash);
        EpochState memory opened = hook.getState();
        assertEq(opened.epoch, 2);
        assertEq(opened.activePositionSetHash, bytes32(0));
        assertEq(opened.allocationHash, bytes32(0));
        assertFalse(router.fiveRangeAllocationActive(2));
        assertEq(router.fiveRangePositionSetHash(2), bytes32(0));
        assertEq(router.fiveRangeAllocationEvidenceHash(2), bytes32(0));

        uint256[5] memory q = _q();
        bytes32 commitment = ForecastValidation.commitment(
            block.chainid,
            address(hook),
            hook.poolId(),
            opened.epoch,
            opened.openingReferenceTick,
            opened.gridHash,
            opened.rosterHash,
            ALICE,
            q,
            SALT_A
        );
        vm.prank(ALICE);
        hook.commit(commitment);
        vm.warp(opened.commitDeadline);
        hook.beginReveal();
        vm.prank(ALICE);
        hook.reveal(q, SALT_A);
        vm.warp(opened.revealDeadline);
        hook.lockCohort();
        AllocationRequest memory secondRequest = _request();
        (AllocationContext memory secondContext, AllocationPlan memory secondPlan) =
            router.previewFiveRangeAllocation(secondRequest);
        assertEq(secondContext.epoch, 2);
        assertNotEq(secondPlan.legs[0].position.salt, plan.legs[0].position.salt);
        vm.warp(opened.revealDeadline + 1);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(secondRequest, secondPlan);
        assertTrue(router.fiveRangeAllocationActive(2));
        assertNotEq(router.fiveRangePositionSetHash(2), historicalSetHash);
        assertEq(keccak256(abi.encode(hook.getHistoricalState(1))), keccak256(abi.encode(finalized)));
        assertEq(router.fiveRangeAllocationEvidenceHash(1), historicalEvidence);
    }

    function _positions(AllocationPlan memory plan) internal pure returns (PlannedPosition[5] memory positions) {
        for (uint256 i; i < 5; ++i) {
            positions[i] = plan.legs[i].position;
        }
    }

    function _principal(PlannedPosition memory position, uint160 sqrtPriceX96)
        internal
        pure
        returns (uint256 amount0, uint256 amount1)
    {
        uint160 sqrtLower = TickMath.getSqrtPriceAtTick(position.lower);
        uint160 sqrtUpper = TickMath.getSqrtPriceAtTick(position.upper);
        if (sqrtPriceX96 < sqrtLower) {
            return (SqrtPriceMath.getAmount0Delta(sqrtLower, sqrtUpper, position.liquidity, false), 0);
        }
        if (sqrtPriceX96 < sqrtUpper) {
            return (
                SqrtPriceMath.getAmount0Delta(sqrtPriceX96, sqrtUpper, position.liquidity, false),
                SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtPriceX96, position.liquidity, false)
            );
        }
        return (0, SqrtPriceMath.getAmount1Delta(sqrtLower, sqrtUpper, position.liquidity, false));
    }

    function _rows(AllocationPlan memory plan) internal pure returns (PlannedPosition[] memory rows) {
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function _directPositionAllocationHash(DirectPositionOperation memory operation) internal view returns (bytes32) {
        return keccak256(
            abi.encode(
                keccak256("ENSEMBLELP_DIRECT_POSITION_ALLOCATION_EVIDENCE_V1"),
                block.chainid,
                address(router),
                address(hook),
                IPoolManager(address(manager)),
                operation
            )
        );
    }

    function _evidenceHash(
        AllocationRequest memory request,
        AllocationContext memory context,
        AllocationPlan memory plan
    ) internal view returns (bytes32) {
        return keccak256(
            abi.encode(
                FIVE_RANGE_EVIDENCE_DOMAIN,
                block.chainid,
                address(router),
                address(hook),
                IPoolManager(address(manager)),
                hook.poolKey(),
                hook.getState(),
                hook.getConfig(),
                request,
                context,
                plan
            )
        );
    }

    function _request() internal view returns (AllocationRequest memory request) {
        PolicyRecord memory policy = hook.getPolicy(hook.getState().epoch);
        request.qWad = policy.aggregateQWad;
        request.available0 = token0.balanceOf(address(router));
        request.available1 = token1.balanceOf(address(router));
        request.mark0 = 1e18;
        request.mark1 = 1e18;
        request.markDecimals = 18;
        request.quoteDecimals = 18;
        request.markTimestamp = uint64(block.timestamp);
        request.maxMarkAge = 100;
        request.sourceIdentity = keccak256("five-range-fixture-18-18");
    }

    function _expectedSalt(uint64 epoch, bytes32 gridHash, uint256 index) internal view returns (bytes32) {
        return keccak256(
            abi.encode(
                keccak256(abi.encode("ensemblelp.v0.position")),
                block.chainid,
                hook.poolId(),
                epoch,
                gridHash,
                address(router),
                // The fixed five-row loop bounds this conversion to 0..4.
                // forge-lint: disable-next-line(unsafe-typecast)
                uint8(index)
            )
        );
    }

    function _sumAmount0(AllocationPlan memory plan) internal pure returns (uint256 total) {
        for (uint256 i; i < 5; ++i) {
            total += plan.legs[i].amount0;
        }
    }

    function _sumAmount1(AllocationPlan memory plan) internal pure returns (uint256 total) {
        for (uint256 i; i < 5; ++i) {
            total += plan.legs[i].amount1;
        }
    }
}

contract MixedDecimalFiveRangeAllocationTest is V4HarnessBase {
    function setUp() public override {
        vm.warp(1000);
        manager = new PoolManager(address(this));
        MockERC20 tokenA = new MockERC20("Synthetic Six", "sSIX", 6);
        MockERC20 tokenB = new MockERC20("Synthetic Eighteen", "sEIGHTEEN", 18);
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

    function test_mixedSixEighteenActualDecimalsPreviewApplyControl() public {
        _initializeAndOpen();
        _lockSingle();
        uint256 available0 = 1e6 * 10 ** uint256(token0.decimals());
        uint256 available1 = 1e6 * 10 ** uint256(token1.decimals());
        token0.mint(address(router), available0);
        token1.mint(address(router), available1);
        AllocationRequest memory request;
        request.qWad = hook.getPolicy(1).aggregateQWad;
        request.available0 = available0;
        request.available1 = available1;
        request.mark0 = 1e6;
        request.mark1 = 1e6;
        request.markDecimals = 6;
        request.quoteDecimals = 6;
        request.markTimestamp = uint64(block.timestamp);
        request.maxMarkAge = 100;
        request.sourceIdentity = keccak256("five-range-fixture-6-18");

        (AllocationContext memory context, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        assertEq(context.token0Decimals, token0.decimals());
        assertEq(context.token1Decimals, token1.decimals());
        assertTrue(
            (context.token0Decimals == 6 && context.token1Decimals == 18)
                || (context.token0Decimals == 18 && context.token1Decimals == 6)
        );
        assertGt(plan.totalAmount0, 0);
        assertGt(plan.totalAmount1, 0);
        vm.warp(1040);
        vm.prank(OWNER);
        FiveRangeApplyReceipt memory receipt = router.applyFiveRangeAllocation(request, plan);
        assertEq(receipt.settled0, plan.totalAmount0);
        assertEq(receipt.settled1, plan.totalAmount1);
        assertEq(token0.balanceOf(address(router)), available0 - plan.totalAmount0);
        assertEq(token1.balanceOf(address(router)), available1 - plan.totalAmount1);
        for (uint256 i; i < 5; ++i) {
            PlannedPosition memory position = plan.legs[i].position;
            (uint128 liquidity,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), position.lower, position.upper, position.salt
            );
            assertEq(liquidity, position.liquidity);
        }
    }
}
