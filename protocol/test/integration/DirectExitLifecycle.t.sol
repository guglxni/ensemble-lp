// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {V4HarnessBase, TestSwapRouter} from "./V4HarnessBase.t.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {CommonMark, VaultExitReceipt} from "../../src/types/VaultTypes.sol";
import {
    PlannedPosition,
    AllocationPlan,
    AllocationRequest,
    PolicyRecord,
    Phase
} from "../../src/types/EnsembleTypes.sol";
import {DirectPositionRegistry} from "../../src/libraries/DirectPositionRegistry.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";

struct ExitClaimDescriptor {
    bytes32 id;
    address source;
    uint8 tokenIndex;
    uint256 expectedAmount;
}

struct ExitObligationDescriptor {
    bytes32 id;
    address recipient;
    uint8 tokenIndex;
    uint256 amount;
}

struct VaultExitRequest {
    address shareOwner;
    uint256 sharesBurned;
    uint256 expectedTotalSupply;
    uint64 expectedNonce;
    uint64 epoch;
    uint8 inventoryKind;
    PlannedPosition[] positions;
    bytes32 expectedInventoryHash;
    bytes32 expectedSupportHash;
    address recipient;
    uint256 minToken0Out;
    uint256 minToken1Out;
    bool updateComparator;
    CommonMark comparatorMark;
}

abstract contract DirectExitTestBase is V4HarnessBase {
    EnsembleVault internal vault;

    function setUp() public virtual override {
        super.setUp();
        _deployHook();
        vault = _createVault();
        token0.mint(ALICE, 1000e18);
        token1.mint(ALICE, 1000e18);
        vm.startPrank(ALICE);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
        vm.prank(OWNER);
        (bool configured,) = address(router).call(abi.encodeWithSignature("setVault(address)", address(vault)));
        assertTrue(configured, "Router vault configuration");
    }

    function _createVault() internal virtual returns (EnsembleVault) {
        return new EnsembleVault(router, hook, _quoteDecimals());
    }

    function _quoteDecimals() internal pure virtual returns (uint8) {
        return 18;
    }

    function _mark() internal view returns (CommonMark memory mark) {
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = _quoteDecimals();
        mark.sourceIdentity = bytes32(uint256(0x5a11));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;
    }

    function _emptySupportHash(uint64 version) internal view returns (bytes32) {
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](0);
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](0);
        return keccak256(
            abi.encode(
                keccak256("ENSEMBLELP_DIRECT_EXIT_SUPPORT_V1"),
                block.chainid,
                address(vault),
                address(router),
                hook.poolId(),
                version,
                claims,
                obligations
            )
        );
    }

    function _cashRequest(uint256 burn, uint256 supply, uint64 nonce, uint64 supportVersion)
        internal
        view
        returns (VaultExitRequest memory request)
    {
        request.shareOwner = ALICE;
        request.sharesBurned = burn;
        request.expectedTotalSupply = supply;
        request.expectedNonce = nonce;
        request.epoch = hook.getState().epoch;
        request.inventoryKind = 0;
        request.positions = new PlannedPosition[](0);
        request.expectedInventoryHash = bytes32(0);
        request.expectedSupportHash = _emptySupportHash(supportVersion);
        request.recipient = ALICE;
    }

    function _requestWithPositions(
        uint256 burn,
        uint256 supply,
        uint64 nonce,
        uint64 supportVersion,
        uint8 kind,
        PlannedPosition[] memory positions
    ) internal view returns (VaultExitRequest memory request) {
        request = _cashRequest(burn, supply, nonce, supportVersion);
        request.inventoryKind = kind;
        request.positions = positions;
        if (kind != 0) {
            request.expectedInventoryHash =
                DirectPositionRegistry.positionSetHash(block.chainid, hook.poolId(), address(router), positions);
        }
    }

    function _exit(VaultExitRequest memory request) internal returns (bool ok, bytes memory result) {
        return _exitAs(request, request.shareOwner);
    }

    function _exitCalldata(VaultExitRequest memory request) internal pure returns (bytes memory) {
        bytes4 selector = bytes4(
            keccak256(
                "exit((address,uint256,uint256,uint64,uint64,uint8,(bytes32,int24,int24,uint128)[],bytes32,bytes32,address,uint256,uint256,bool,(uint256,uint256,uint8,uint8,bytes32,uint64,uint64)))"
            )
        );
        return abi.encodeWithSelector(selector, request);
    }

    function _exitAs(VaultExitRequest memory request, address caller) internal returns (bool ok, bytes memory result) {
        vm.prank(caller);
        (ok, result) = address(vault).call(_exitCalldata(request));
    }
}

contract DirectExitLifecycleTest is DirectExitTestBase {
    function _applyFiveRange() internal returns (PlannedPosition[] memory rows) {
        _initializeAndOpen();
        _lockSingle();
        PolicyRecord memory policy = hook.getPolicy(hook.getState().epoch);
        AllocationRequest memory request;
        request.qWad = policy.aggregateQWad;
        request.available0 = token0.balanceOf(address(router));
        request.available1 = token1.balanceOf(address(router));
        request.mark0 = 1e18;
        request.mark1 = 1e18;
        request.markDecimals = 18;
        request.quoteDecimals = 18;
        request.markTimestamp = uint64(block.timestamp);
        request.maxMarkAge = 100;
        request.sourceIdentity = keccak256("direct-exit-five-range");
        (, AllocationPlan memory plan) = router.previewFiveRangeAllocation(request);
        vm.warp(1040);
        vm.prank(OWNER);
        router.applyFiveRangeAllocation(request, plan);
        rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = plan.legs[i].position;
        }
    }

    function _applyCenter() internal returns (PlannedPosition[] memory rows) {
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(1);
    }

    function _finalizeEpoch() internal {
        vm.warp(1140);
        hook.requestClose();
        vm.warp(1170);
        hook.finalizeManual();
    }

    function test_cashOnlyExitWorksInIdleCommitAndRevealWithoutMarksOrScore() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);

        (bool partialOk, bytes memory partialResult) = _exit(_cashRequest(50e18, 200e18, 0, 0));
        assertTrue(partialOk, string(partialResult));
        assertEq(vault.totalSupply(), 150e18);
        assertEq(vault.balanceOf(ALICE), 150e18);
        assertEq(token0.balanceOf(ALICE), alice0Before + 25e18);
        assertEq(token1.balanceOf(ALICE), alice1Before + 25e18);
        assertEq(token0.balanceOf(address(router)), 75e18);
        assertEq(token1.balanceOf(address(router)), 75e18);

        (bool fullOk, bytes memory fullResult) = _exit(_cashRequest(150e18, 150e18, 1, 1));
        assertTrue(fullOk, string(fullResult));
        assertEq(vault.totalSupply(), 0);
        assertEq(vault.balanceOf(ALICE), 0);
        assertEq(token0.balanceOf(ALICE), alice0Before + 100e18);
        assertEq(token1.balanceOf(ALICE), alice1Before + 100e18);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);

        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _initializeAndOpen();
        assertEq(uint256(hook.getState().phase), uint256(Phase.COMMIT));
        uint256 commitSnapshot = vm.snapshotState();
        (bool commitPartialOk, bytes memory commitPartialResult) = _exit(_cashRequest(50e18, 200e18, 2, 2));
        assertTrue(commitPartialOk, string(commitPartialResult));
        assertEq(uint256(hook.getState().phase), uint256(Phase.COMMIT));
        (bool commitFullOk, bytes memory commitFullResult) = _exit(_cashRequest(150e18, 150e18, 3, 3));
        assertTrue(commitFullOk, string(commitFullResult));
        assertEq(uint256(hook.getState().phase), uint256(Phase.COMMIT));

        vm.revertToState(commitSnapshot);
        vm.warp(1010);
        hook.beginReveal();
        assertEq(uint256(hook.getState().phase), uint256(Phase.REVEAL));
        (bool revealPartialOk, bytes memory revealPartialResult) = _exit(_cashRequest(50e18, 200e18, 2, 2));
        assertTrue(revealPartialOk, string(revealPartialResult));
        assertEq(uint256(hook.getState().phase), uint256(Phase.REVEAL));
        (bool revealFullOk, bytes memory revealFullResult) = _exit(_cashRequest(150e18, 150e18, 3, 3));
        assertTrue(revealFullOk, string(revealFullResult));
        assertEq(uint256(hook.getState().phase), uint256(Phase.REVEAL));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_activeCenterPartialExitPreservesObservationAndLaterSwaps() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        PlannedPosition[] memory rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(hook.getState().epoch);
        bytes memory observationBefore = abi.encode(hook.getState());

        (bool partialOk, bytes memory partialResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, rows));
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialResult, (VaultExitReceipt));
        assertEq(partialReceipt.technical.legs.length, 1);
        assertEq(partialReceipt.technical.legs[0].liquidityBefore, 1e18);
        assertEq(partialReceipt.technical.legs[0].liquidityBurn, 0.25e18);
        assertEq(partialReceipt.technical.legs[0].liquidityAfter, 0.75e18);
        assertEq(hook.centerPosition(hook.getState().epoch).liquidity, 0.75e18);
        assertEq(keccak256(abi.encode(hook.getState())), keccak256(observationBefore));

        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 10e18);
        token1.mint(address(swapper), 10e18);
        swapper.swapExactInput(hook.poolKey(), true, -1e18);
        assertEq(hook.getState().observationSwapCount, 1);

        rows[0].liquidity = 0.75e18;
        (bool fullOk, bytes memory fullResult) = _exit(_requestWithPositions(150e18, 150e18, 1, 1, 1, rows));
        assertTrue(fullOk, string(fullResult));
        assertEq(hook.centerPosition(hook.getState().epoch).liquidity, 0);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_closingAndFinalizedExitNeedNoCallbackOrFinalization() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _applyCenter();
        vm.warp(1140);
        hook.requestClose();
        assertEq(uint256(hook.getState().phase), uint256(Phase.CLOSING));
        (bool closingOk, bytes memory closingResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, rows));
        assertTrue(closingOk, string(closingResult));
        VaultExitReceipt memory closingReceipt = abi.decode(closingResult, (VaultExitReceipt));
        rows[0].liquidity = closingReceipt.technical.legs[0].liquidityAfter;
        vm.warp(1170);
        hook.finalizeManual();
        assertEq(uint256(hook.getState().phase), uint256(Phase.FINALIZED));
        (bool finalizedOk, bytes memory finalizedResult) = _exit(_requestWithPositions(150e18, 150e18, 1, 1, 1, rows));
        assertTrue(finalizedOk, string(finalizedResult));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_activeFullExitStillClosesAndFinalizesNormally() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _applyCenter();
        bytes32 originalHash = hook.getState().activePositionSetHash;
        (bool fullOk, bytes memory fullResult) = _exit(_requestWithPositions(200e18, 200e18, 0, 0, 1, rows));
        assertTrue(fullOk, string(fullResult));
        assertEq(hook.centerPosition(1).liquidity, 0);
        assertEq(hook.getState().activePositionSetHash, originalHash);
        _finalizeEpoch();
        assertEq(uint256(hook.getState().phase), uint256(Phase.FINALIZED));
        assertEq(hook.getState().activePositionSetHash, originalHash);
        vm.prank(OWNER);
        hook.resetEpoch();
        assertEq(uint256(hook.getState().phase), uint256(Phase.IDLE));
    }

    function test_dustPartialCollectsFeesWithoutBurnAndCanRepeat() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        _initializeAndOpen();
        _lockSingle();
        vm.warp(1040);
        vm.prank(OWNER);
        hook.applyCenterPosition(1e18, type(uint256).max, type(uint256).max);
        PlannedPosition[] memory rows = new PlannedPosition[](1);
        rows[0] = hook.centerPosition(hook.getState().epoch);
        (bool partialOk, bytes memory partialResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, rows));
        assertTrue(partialOk, string(partialResult));

        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 20e18);
        token1.mint(address(swapper), 20e18);
        swapper.swapExactInput(hook.poolKey(), true, -1e18);
        swapper.swapExactInput(hook.poolKey(), false, -1e18);
        rows[0].liquidity = 0.75e18;
        uint128 beforeDust = hook.centerPosition(hook.getState().epoch).liquidity;
        (bool dustOk, bytes memory dustResult) = _exit(_requestWithPositions(1, 150e18, 1, 1, 1, rows));
        assertTrue(dustOk, string(dustResult));
        VaultExitReceipt memory dust = abi.decode(dustResult, (VaultExitReceipt));
        assertEq(dust.technical.legs[0].liquidityBurn, 0);
        assertEq(dust.technical.legs[0].liquidityAfter, beforeDust);
        assertTrue(dust.technical.collectedFee0 > 0 || dust.technical.collectedFee1 > 0);
        assertEq(hook.centerPosition(hook.getState().epoch).liquidity, beforeDust);

        (bool repeatOk, bytes memory repeatResult) = _exit(_requestWithPositions(1, 150e18 - 1, 2, 2, 1, rows));
        assertTrue(repeatOk, string(repeatResult));
        VaultExitReceipt memory repeated = abi.decode(repeatResult, (VaultExitReceipt));
        assertEq(repeated.technical.collectedFee0, 0);
        assertEq(repeated.technical.collectedFee1, 0);
        assertEq(repeated.technical.legs[0].liquidityBurn, 0);
    }

    function test_activeFiveRangePartialExitPreservesObservation() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _applyFiveRange();
        bytes32 originalHash = router.fiveRangePositionSetHash(hook.getState().epoch);
        bytes32 originalEvidence = router.fiveRangeAllocationEvidenceHash(hook.getState().epoch);
        bytes memory observationBefore = abi.encode(hook.getState());

        (bool partialOk, bytes memory partialResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows));
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialResult, (VaultExitReceipt));
        assertEq(partialReceipt.technical.legs.length, 5);
        assertEq(router.fiveRangeCurrentPositionSetHash(1), partialReceipt.technical.inventoryHashAfter);
        assertEq(router.fiveRangePositionSetHash(1), originalHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), originalEvidence);
        assertEq(keccak256(abi.encode(hook.getState())), keccak256(observationBefore));
        for (uint256 i; i < 5; ++i) {
            assertEq(partialReceipt.technical.legs[i].liquidityBurn, rows[i].liquidity / 4);
            rows[i].liquidity = partialReceipt.technical.legs[i].liquidityAfter;
        }

        TestSwapRouter swapper = new TestSwapRouter(IPoolManager(address(manager)));
        token0.mint(address(swapper), 100e18);
        token1.mint(address(swapper), 100e18);
        swapper.swapExactInput(hook.poolKey(), true, -20e18);
        swapper.swapExactInput(hook.poolKey(), false, -20e18);
        (bool fullOk, bytes memory fullResult) = _exit(_requestWithPositions(150e18, 150e18, 1, 1, 2, rows));
        assertTrue(fullOk, string(fullResult));
        VaultExitReceipt memory fullReceipt = abi.decode(fullResult, (VaultExitReceipt));
        assertTrue(fullReceipt.technical.collectedFee0 > 0);
        assertTrue(fullReceipt.technical.collectedFee1 > 0);
        assertFalse(router.fiveRangeAllocationActive(1));
        assertEq(router.fiveRangeCurrentPositionSetHash(1), bytes32(0));
        assertEq(router.fiveRangePositionSetHash(1), originalHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), originalEvidence);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_centerIncreaseReduceAfterPartialUseResidual() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _applyCenter();
        (bool partialOk, bytes memory partialResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 1, rows));
        assertTrue(partialOk, string(partialResult));
        assertEq(hook.centerPosition(1).liquidity, 0.75e18);
        _finalizeEpoch();
        token0.mint(address(router), 10e18);
        token1.mint(address(router), 10e18);
        vm.prank(OWNER);
        hook.increaseCenterPosition(0.1e18, type(uint256).max, type(uint256).max);
        assertEq(hook.centerPosition(1).liquidity, 0.85e18);
        vm.prank(OWNER);
        hook.reduceCenterPosition(0.05e18, 0, 0);
        assertEq(hook.centerPosition(1).liquidity, 0.8e18);
        vm.prank(OWNER);
        hook.removeCenterPosition(0, 0);
        assertEq(hook.centerPosition(1).liquidity, 0);
    }

    function test_fiveRangeLegacyRemovalAfterPartialUsesCurrentRows() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _applyFiveRange();
        (bool partialOk, bytes memory partialResult) = _exit(_requestWithPositions(50e18, 200e18, 0, 0, 2, rows));
        assertTrue(partialOk, string(partialResult));
        VaultExitReceipt memory partialReceipt = abi.decode(partialResult, (VaultExitReceipt));
        PlannedPosition[5] memory residual;
        for (uint256 i; i < 5; ++i) {
            residual[i] = partialReceipt.technical.legs[i].position;
            residual[i].liquidity = partialReceipt.technical.legs[i].liquidityAfter;
        }
        bytes32 originalHash = router.fiveRangePositionSetHash(1);
        bytes32 originalEvidence = router.fiveRangeAllocationEvidenceHash(1);
        _finalizeEpoch();
        vm.prank(OWNER);
        router.removeFiveRangeAllocation(1, residual, 0, 0);
        assertFalse(router.fiveRangeAllocationActive(1));
        assertEq(router.fiveRangeCurrentPositionSetHash(1), bytes32(0));
        assertEq(router.fiveRangePositionSetHash(1), originalHash);
        assertEq(router.fiveRangeAllocationEvidenceHash(1), originalEvidence);
        for (uint256 i; i < 5; ++i) {
            (uint128 liquidity,,) = StateLibrary.getPositionInfo(
                manager,
                PoolId.wrap(hook.poolId()),
                address(router),
                residual[i].lower,
                residual[i].upper,
                residual[i].salt
            );
            assertEq(liquidity, 0);
        }
    }
}
