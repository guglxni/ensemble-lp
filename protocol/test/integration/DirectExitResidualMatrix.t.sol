// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitRepairBase} from "./DirectExitRepairBase.t.sol";
import {DirectExitAdversarialToken, DirectExitClaimSource} from "../fixtures/DirectExitAdversaries.sol";
import {PlannedPosition} from "../../src/types/EnsembleTypes.sol";
import {ExitClaimDescriptor, ExitObligationDescriptor} from "../../src/types/DirectExitTypes.sol";
import {VaultExitRequest} from "./DirectExitLifecycle.t.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {DirectExitExecution} from "../../src/libraries/DirectExitExecution.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";

contract DirectExitResidualMatrixTest is DirectExitRepairBase {
    function _etchAdversarial(bool zero) internal returns (DirectExitAdversarialToken adversarial) {
        string memory name_ = zero ? token0.name() : token1.name();
        string memory symbol_ = zero ? token0.symbol() : token1.symbol();
        uint8 decimals_ = zero ? token0.decimals() : token1.decimals();
        DirectExitAdversarialToken implementation =
            new DirectExitAdversarialToken(name_, symbol_, decimals_, address(router), BOB);
        address target = zero ? address(token0) : address(token1);
        vm.etch(target, address(implementation).code);
        adversarial = DirectExitAdversarialToken(target);
    }

    function test_fullExitResidualDetectsEverySupportedAssetLeg() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        PlannedPosition[] memory rows = _openCenterRepair();
        DirectExitClaimSource source0 = new DirectExitClaimSource(token0, token1, address(router));
        DirectExitClaimSource source1 = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](2);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("residual-claim0"), source: address(source0), tokenIndex: 0, expectedAmount: 5
        });
        claims[1] = ExitClaimDescriptor({
            id: bytes32("residual-claim1"), source: address(source1), tokenIndex: 1, expectedAmount: 7
        });
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](2);
        obligations[0] =
            ExitObligationDescriptor({id: bytes32("residual-obligation0"), recipient: BOB, tokenIndex: 0, amount: 3});
        obligations[1] =
            ExitObligationDescriptor({id: bytes32("residual-obligation1"), recipient: BOB, tokenIndex: 1, amount: 4});
        (bool configured, bytes memory configureResult) = _configureSupport(claims, obligations);
        assertTrue(configured, string(configureResult));
        VaultExitRequest memory request =
            _withSupportVersion(_requestWithPositions(200e18, 200e18, 0, 0, 1, rows), 0, claims, obligations);
        DirectExitAdversarialToken adversarial0 = _etchAdversarial(true);
        DirectExitAdversarialToken adversarial1 = _etchAdversarial(false);
        source0.configureResidualLiquidity(address(manager), _pinnedPositionSlot(rows[0]));
        uint256 base = vm.snapshotState();

        for (uint256 scenario; scenario < 9; ++scenario) {
            if (scenario != 0) vm.revertToState(base);
            adversarial0.setMode(DirectExitAdversarialToken.Mode.EXACT);
            adversarial1.setMode(DirectExitAdversarialToken.Mode.EXACT);
            source0.setMode(DirectExitClaimSource.Mode.EXACT, 0);
            source1.setMode(DirectExitClaimSource.Mode.EXACT, 0);
            if (scenario == 0) adversarial0.setMode(DirectExitAdversarialToken.Mode.UNDERPAY_PAYOUT);
            if (scenario == 1) adversarial1.setMode(DirectExitAdversarialToken.Mode.UNDERPAY_PAYOUT);
            if (scenario == 2) source0.setMode(DirectExitClaimSource.Mode.OVERPAY, 0);
            if (scenario == 3) source1.setMode(DirectExitClaimSource.Mode.OVERPAY, 0);
            if (scenario == 4) adversarial0.setMode(DirectExitAdversarialToken.Mode.UNDERPAY_OBLIGATION);
            if (scenario == 5) adversarial1.setMode(DirectExitAdversarialToken.Mode.UNDERPAY_OBLIGATION);
            if (scenario == 6) source0.setMode(DirectExitClaimSource.Mode.DONATE_CROSS_TOKEN, 1);
            if (scenario == 7) source1.setMode(DirectExitClaimSource.Mode.DONATE_CROSS_TOKEN, 1);
            if (scenario == 8) source0.setMode(DirectExitClaimSource.Mode.RESIDUAL_LIQUIDITY, 0);

            uint256 router0Before = token0.balanceOf(address(router));
            uint256 router1Before = token1.balanceOf(address(router));
            uint256 alice0Before = token0.balanceOf(ALICE);
            uint256 alice1Before = token1.balanceOf(ALICE);
            uint256 bob0Before = token0.balanceOf(BOB);
            uint256 bob1Before = token1.balanceOf(BOB);
            bytes memory hookBefore = abi.encode(hook.getState());
            (, uint256 feeLast0, uint256 feeLast1) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), rows[0].lower, rows[0].upper, rows[0].salt
            );
            (bool ok, bytes memory failureResult) = _exit(request);
            assertFalse(ok);
            if (scenario == 0 || scenario == 1 || scenario == 4 || scenario == 5) {
                assertEq(bytes4(failureResult), DirectExitExecution.BalanceMismatch.selector);
            } else if (scenario == 2 || scenario == 3) {
                assertEq(bytes4(failureResult), DirectExitExecution.ClaimMismatch.selector);
            } else if (scenario == 8) {
                assertEq(bytes4(failureResult), EnsembleRouter.DirectExitResidualMismatch.selector);
            } else {
                assertEq(bytes4(failureResult), DirectExitExecution.FullExitResidual.selector);
            }
            assertEq(vault.totalSupply(), 200e18);
            assertEq(vault.nextExitNonce(ALICE), 0);
            assertEq(vault.exitSupportVersion(), 0);
            assertEq(vault.getInventory().cash0, 100e18);
            assertEq(vault.getInventory().cash1, 100e18);
            assertEq(token0.balanceOf(address(router)), router0Before);
            assertEq(token1.balanceOf(address(router)), router1Before);
            assertEq(token0.balanceOf(ALICE), alice0Before);
            assertEq(token1.balanceOf(ALICE), alice1Before);
            assertEq(token0.balanceOf(BOB), bob0Before);
            assertEq(token1.balanceOf(BOB), bob1Before);
            assertEq(keccak256(abi.encode(hook.getState())), keccak256(hookBefore));
            (uint128 liquidityAfterFailure, uint256 feeAfter0, uint256 feeAfter1) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(hook.poolId()), address(router), rows[0].lower, rows[0].upper, rows[0].salt
            );
            assertEq(liquidityAfterFailure, rows[0].liquidity);
            assertEq(feeAfter0, feeLast0);
            assertEq(feeAfter1, feeLast1);
            assertFalse(vault.consumedClaimIds(claims[0].id));
            assertFalse(vault.consumedClaimIds(claims[1].id));
            assertFalse(vault.consumedObligationIds(obligations[0].id));
            assertFalse(vault.consumedObligationIds(obligations[1].id));

            adversarial0.setMode(DirectExitAdversarialToken.Mode.EXACT);
            adversarial1.setMode(DirectExitAdversarialToken.Mode.EXACT);
            source0.setMode(DirectExitClaimSource.Mode.EXACT, 0);
            source1.setMode(DirectExitClaimSource.Mode.EXACT, 0);
            (bool retryOk, bytes memory retryResult) = _exit(request);
            assertTrue(retryOk, string(retryResult));
            assertEq(vault.totalSupply(), 0);
            assertEq(token0.balanceOf(address(router)), 0);
            assertEq(token1.balanceOf(address(router)), 0);
            assertEq(hook.centerPosition(1).liquidity, 0);
            assertTrue(vault.consumedClaimIds(claims[0].id));
            assertTrue(vault.consumedClaimIds(claims[1].id));
            assertTrue(vault.consumedObligationIds(obligations[0].id));
            assertTrue(vault.consumedObligationIds(obligations[1].id));
        }
    }
}
