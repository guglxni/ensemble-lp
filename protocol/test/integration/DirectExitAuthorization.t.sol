// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitTestBase, VaultExitRequest} from "./DirectExitLifecycle.t.sol";

contract DirectExitAuthorizationTest is DirectExitTestBase {
    function test_minOutFailureRetriesAndOperatorAllowanceIsConsumed() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        VaultExitRequest memory request = _cashRequest(50e18, 200e18, 0, 0);
        request.recipient = BOB;
        request.minToken0Out = 25e18 + 1;
        request.minToken1Out = 25e18;
        (bool blocked,) = _exit(request);
        assertFalse(blocked);
        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        assertEq(token0.balanceOf(address(router)), 100e18);
        assertEq(token1.balanceOf(address(router)), 100e18);

        request.minToken0Out = 25e18;
        request.minToken1Out = 25e18 + 1;
        (bool token1Blocked,) = _exit(request);
        assertFalse(token1Blocked);
        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        request.minToken1Out = 25e18;
        uint256 bob0Before = token0.balanceOf(BOB);
        uint256 bob1Before = token1.balanceOf(BOB);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertEq(token0.balanceOf(BOB), bob0Before + 25e18);
        assertEq(token1.balanceOf(BOB), bob1Before + 25e18);
        assertEq(vault.totalSupply(), 150e18);
        assertEq(vault.nextExitNonce(ALICE), 1);

        VaultExitRequest memory operatorRequest = _cashRequest(25e18, 150e18, 1, 1);
        operatorRequest.recipient = BOB;
        (bool unauthorized,) = _exitAs(operatorRequest, BOB);
        assertFalse(unauthorized);
        assertEq(vault.totalSupply(), 150e18);
        vm.prank(ALICE);
        vault.approve(BOB, 25e18);
        (bool operatorOk, bytes memory operatorResult) = _exitAs(operatorRequest, BOB);
        assertTrue(operatorOk, string(operatorResult));
        assertEq(vault.allowance(ALICE, BOB), 0);
        assertEq(vault.balanceOf(ALICE), 125e18);
        assertEq(vault.nextExitNonce(ALICE), 2);
        assertEq(token0.balanceOf(BOB), bob0Before + 37.5e18);
        assertEq(token1.balanceOf(BOB), bob1Before + 37.5e18);

        (bool staleReplay,) = _exitAs(operatorRequest, BOB);
        assertFalse(staleReplay);
        assertEq(vault.totalSupply(), 125e18);
        (bool fullOk, bytes memory fullResult) = _exit(_cashRequest(125e18, 125e18, 2, 2));
        assertTrue(fullOk, string(fullResult));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_requestBindingFailuresAreAtomicAndRetryable() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        VaultExitRequest memory valid = _cashRequest(50e18, 200e18, 0, 0);

        VaultExitRequest memory wrongSupply = _cashRequest(50e18, 200e18, 0, 0);
        wrongSupply.expectedTotalSupply = 199e18;
        (bool supplyOk,) = _exit(wrongSupply);
        assertFalse(supplyOk);

        VaultExitRequest memory wrongEpoch = _cashRequest(50e18, 200e18, 0, 0);
        wrongEpoch.epoch += 1;
        (bool epochOk,) = _exit(wrongEpoch);
        assertFalse(epochOk);

        VaultExitRequest memory wrongSupport = _cashRequest(50e18, 200e18, 0, 0);
        wrongSupport.expectedSupportHash = bytes32(uint256(1));
        (bool supportOk,) = _exit(wrongSupport);
        assertFalse(supportOk);

        VaultExitRequest memory wrongRecipient = _cashRequest(50e18, 200e18, 0, 0);
        wrongRecipient.recipient = address(0);
        (bool recipientOk,) = _exit(wrongRecipient);
        assertFalse(recipientOk);

        VaultExitRequest memory zeroShares = _cashRequest(50e18, 200e18, 0, 0);
        zeroShares.sharesBurned = 0;
        (bool zeroOk,) = _exit(zeroShares);
        assertFalse(zeroOk);

        VaultExitRequest memory excessShares = _cashRequest(50e18, 200e18, 0, 0);
        excessShares.sharesBurned = 201e18;
        (bool excessOk,) = _exit(excessShares);
        assertFalse(excessOk);

        assertEq(vault.totalSupply(), 200e18);
        assertEq(vault.nextExitNonce(ALICE), 0);
        assertEq(token0.balanceOf(address(router)), 100e18);
        assertEq(token1.balanceOf(address(router)), 100e18);
        (bool retryOk, bytes memory retryResult) = _exit(valid);
        assertTrue(retryOk, string(retryResult));
        assertEq(vault.totalSupply(), 150e18);
        assertEq(vault.nextExitNonce(ALICE), 1);
    }
}
