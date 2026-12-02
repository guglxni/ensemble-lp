// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase} from "./DirectExitLifecycle.t.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {EnsembleEpochController} from "../../src/EnsembleEpochController.sol";
import {DirectExitExecution} from "../../src/libraries/DirectExitExecution.sol";
import {DIRECT_EXIT_DOMAIN, DirectExitOperation, DirectExitRequest} from "../../src/types/DirectExitTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";

contract DirectExitRouterBoundaryTest is DirectExitTestBase {
    function test_onlyVaultCanEnterRouterExitAndVaultWiringIsOneTime() public {
        DirectExitRequest memory request;
        vm.expectRevert(EnsembleRouter.UnauthorizedVault.selector);
        router.exit(request);

        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.VaultAlreadySet.selector);
        router.setVault(address(vault));

        vm.expectRevert(EnsembleRouter.UnauthorizedOwner.selector);
        router.setVault(address(0));

        EnsembleRouter fresh = new EnsembleRouter(IPoolManager(address(manager)), OWNER);
        vm.prank(OWNER);
        vm.expectRevert(EnsembleRouter.ZeroVault.selector);
        fresh.setVault(address(0));
    }

    function test_directLibraryCallCannotImpersonateRouter() public {
        DirectExitOperation memory operation;
        vm.expectRevert(DirectExitExecution.InvalidExecutionContext.selector);
        DirectExitExecution.execute(IPoolManager(address(manager)), address(hook), operation, bytes32(uint256(1)));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_forgedCallbackAndSelfCallAreRejected() public {
        vm.expectRevert(EnsembleRouter.UnauthorizedManager.selector);
        router.unlockCallback("");

        vm.prank(address(manager));
        vm.expectRevert(EnsembleRouter.PendingOperationMismatch.selector);
        router.unlockCallback(abi.encode(DIRECT_EXIT_DOMAIN));

        DirectExitOperation memory operation;
        vm.expectRevert(EnsembleRouter.UnauthorizedSelfCall.selector);
        router.executeDirectExit(operation);

        vm.expectRevert(EnsembleEpochController.UnauthorizedRouter.selector);
        hook.updateCenterPositionAfterExit(1, 0);
    }
}
