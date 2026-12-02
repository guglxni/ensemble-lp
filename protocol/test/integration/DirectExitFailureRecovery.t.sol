// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {
    DirectExitTestBase,
    ExitClaimDescriptor,
    ExitObligationDescriptor,
    VaultExitRequest
} from "./DirectExitLifecycle.t.sol";
import {DirectExitClaimSource} from "../fixtures/DirectExitAdversaries.sol";
import {VaultExitReceipt} from "../../src/types/VaultTypes.sol";

contract DirectExitFailureRecoveryTest is DirectExitTestBase {
    function _supportHash(
        uint64 version,
        ExitClaimDescriptor[] memory claims,
        ExitObligationDescriptor[] memory obligations
    ) internal view returns (bytes32) {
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

    function _configure(ExitClaimDescriptor[] memory claims, ExitObligationDescriptor[] memory obligations)
        internal
        returns (bool ok, bytes memory result)
    {
        vm.prank(OWNER);
        (ok, result) = address(vault)
            .call(
                abi.encodeWithSignature(
                    "configureExitSupport((bytes32,address,uint8,uint256)[],(bytes32,address,uint8,uint256)[])",
                    claims,
                    obligations
                )
            );
    }

    function _withSupport(
        VaultExitRequest memory request,
        ExitClaimDescriptor[] memory claims,
        ExitObligationDescriptor[] memory obligations
    ) internal view returns (VaultExitRequest memory) {
        request.expectedSupportHash = _supportHash(0, claims, obligations);
        return request;
    }

    function _emptyClaims() internal pure returns (ExitClaimDescriptor[] memory claims) {
        return new ExitClaimDescriptor[](0);
    }

    function _emptyObligations() internal pure returns (ExitObligationDescriptor[] memory obligations) {
        return new ExitObligationDescriptor[](0);
    }

    function test_namedObligationsPaidExactlyOnceAndCoverageFailureRollsBack() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] =
            ExitClaimDescriptor({id: bytes32("claim-1"), source: address(source), tokenIndex: 0, expectedAmount: 5e18});
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](1);
        obligations[0] =
            ExitObligationDescriptor({id: bytes32("obligation-1"), recipient: BOB, tokenIndex: 1, amount: 3e18});
        (bool configured, bytes memory configureResult) = _configure(claims, obligations);
        assertTrue(configured, string(configureResult));
        uint256 bob1Before = token1.balanceOf(BOB);
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        VaultExitRequest memory request = _withSupport(_cashRequest(50e18, 200e18, 0, 0), claims, obligations);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertEq(token0.balanceOf(ALICE), alice0Before + 26.25e18);
        assertEq(token1.balanceOf(ALICE), alice1Before + 24.25e18);
        assertEq(token1.balanceOf(BOB), bob1Before + 3e18);
        assertEq(token0.balanceOf(address(router)), 78.75e18);
        assertEq(token1.balanceOf(address(router)), 72.75e18);
        assertTrue(vault.consumedClaimIds(bytes32("claim-1")));
        assertTrue(vault.consumedObligationIds(bytes32("obligation-1")));

        (bool replayConfigured,) = _configure(claims, obligations);
        assertFalse(replayConfigured);
        (bool fullOk, bytes memory fullResult) = _exit(_cashRequest(150e18, 150e18, 1, 1));
        assertTrue(fullOk, string(fullResult));
        assertEq(token1.balanceOf(BOB), bob1Before + 3e18);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_revertingShortOverpayingAndWrongTokenClaimsRollback() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("claim-matrix"), source: address(source), tokenIndex: 0, expectedAmount: 5e18
        });
        (bool configured,) = _configure(claims, _emptyObligations());
        assertTrue(configured);
        VaultExitRequest memory request = _withSupport(_cashRequest(50e18, 200e18, 0, 0), claims, _emptyObligations());
        uint256 base = vm.snapshotState();
        DirectExitClaimSource.Mode[5] memory modes = [
            DirectExitClaimSource.Mode.REVERT,
            DirectExitClaimSource.Mode.SHORT,
            DirectExitClaimSource.Mode.LYING,
            DirectExitClaimSource.Mode.OVERPAY,
            DirectExitClaimSource.Mode.WRONG_TOKEN
        ];
        for (uint256 i; i < modes.length; ++i) {
            if (i != 0) vm.revertToState(base);
            source.setMode(modes[i], 0);
            bytes32 supportBefore = vault.exitSupportHash();
            (bool mismatchOk,) = _exit(request);
            assertFalse(mismatchOk);
            assertEq(vault.totalSupply(), 200e18);
            assertEq(vault.nextExitNonce(ALICE), 0);
            assertEq(vault.exitSupportVersion(), 0);
            assertEq(vault.exitSupportHash(), supportBefore);
            assertEq(token0.balanceOf(address(router)), 100e18);
            assertEq(token1.balanceOf(address(router)), 100e18);
            assertFalse(vault.consumedClaimIds(bytes32("claim-matrix")));

            source.setMode(DirectExitClaimSource.Mode.EXACT, 0);
            (bool retryOk, bytes memory retryResult) = _exit(request);
            assertTrue(retryOk, string(retryResult));
            assertEq(vault.totalSupply(), 150e18);
            assertEq(vault.nextExitNonce(ALICE), 1);
            assertTrue(vault.consumedClaimIds(bytes32("claim-matrix")));
        }
    }

    function test_partialCrossTokenDonationIsDeferredBacking() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        source.setMode(DirectExitClaimSource.Mode.DONATE_CROSS_TOKEN, 1);
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("claim-donation"), source: address(source), tokenIndex: 0, expectedAmount: 5e18
        });
        (bool configured,) = _configure(claims, _emptyObligations());
        assertTrue(configured);
        VaultExitRequest memory request = _withSupport(_cashRequest(50e18, 200e18, 0, 0), claims, _emptyObligations());
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(receipt.technical.donation1, 1);
        assertEq(receipt.technical.payout1, 25e18);
        assertEq(token1.balanceOf(address(router)), 75e18 + 1);

        (bool fullOk, bytes memory fullResult) = _exit(_cashRequest(150e18, 150e18, 1, 1));
        assertTrue(fullOk, string(fullResult));
        VaultExitReceipt memory fullReceipt = abi.decode(fullResult, (VaultExitReceipt));
        assertEq(fullReceipt.technical.preExitFreeCash1, 75e18 + 1);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_fullExitRejectsLateDonationAndExactRetrySucceeds() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        source.setMode(DirectExitClaimSource.Mode.DONATE_CROSS_TOKEN, 1);
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("claim-late-donation"), source: address(source), tokenIndex: 0, expectedAmount: 5e18
        });
        (bool configured,) = _configure(claims, _emptyObligations());
        assertTrue(configured);
        VaultExitRequest memory request = _withSupport(_cashRequest(200e18, 200e18, 0, 0), claims, _emptyObligations());
        (bool ok,) = _exit(request);
        assertFalse(ok);
        assertEq(vault.totalSupply(), 200e18);
        assertEq(token0.balanceOf(address(router)), 100e18);
        assertEq(token1.balanceOf(address(router)), 100e18);
        source.setMode(DirectExitClaimSource.Mode.EXACT, 0);
        (bool retryOk, bytes memory retryResult) = _exit(request);
        assertTrue(retryOk, string(retryResult));
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_supportDescriptorBoundsFailClosed() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory threeClaims = new ExitClaimDescriptor[](3);
        (bool tooManyClaims,) = _configure(threeClaims, _emptyObligations());
        assertFalse(tooManyClaims);
        ExitObligationDescriptor[] memory threeObligations = new ExitObligationDescriptor[](3);
        (bool tooManyObligations,) = _configure(_emptyClaims(), threeObligations);
        assertFalse(tooManyObligations);

        ExitClaimDescriptor[] memory duplicateToken = new ExitClaimDescriptor[](2);
        duplicateToken[0] =
            ExitClaimDescriptor({id: bytes32("c0"), source: address(source), tokenIndex: 0, expectedAmount: 1e18});
        duplicateToken[1] =
            ExitClaimDescriptor({id: bytes32("c1"), source: address(source), tokenIndex: 0, expectedAmount: 1e18});
        (bool duplicateTokenOk,) = _configure(duplicateToken, _emptyObligations());
        assertFalse(duplicateTokenOk);

        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](2);
        claims[0] =
            ExitClaimDescriptor({id: bytes32("claim-0"), source: address(source), tokenIndex: 0, expectedAmount: 1e18});
        claims[1] =
            ExitClaimDescriptor({id: bytes32("claim-1"), source: address(source), tokenIndex: 1, expectedAmount: 1e18});
        ExitObligationDescriptor[] memory obligations = new ExitObligationDescriptor[](2);
        obligations[0] =
            ExitObligationDescriptor({id: bytes32("obligation-0"), recipient: BOB, tokenIndex: 0, amount: 1e18});
        obligations[1] =
            ExitObligationDescriptor({id: bytes32("obligation-1"), recipient: BOB, tokenIndex: 1, amount: 1e18});
        (bool configured, bytes memory configureResult) = _configure(claims, obligations);
        assertTrue(configured, string(configureResult));
        (bool ok, bytes memory result) = _exit(_withSupport(_cashRequest(50e18, 200e18, 0, 0), claims, obligations));
        assertTrue(ok, string(result));
        assertTrue(vault.consumedClaimIds(bytes32("claim-0")));
        assertTrue(vault.consumedClaimIds(bytes32("claim-1")));
        assertTrue(vault.consumedObligationIds(bytes32("obligation-0")));
        assertTrue(vault.consumedObligationIds(bytes32("obligation-1")));
    }

    function test_preSnapshotDonationIsCurrentFreeCash() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        token0.mint(address(router), 4);
        token1.mint(address(router), 8);
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        (bool ok, bytes memory result) = _exit(_cashRequest(50e18, 200e18, 0, 0));
        assertTrue(ok, string(result));
        VaultExitReceipt memory receipt = abi.decode(result, (VaultExitReceipt));
        assertEq(receipt.technical.preExitFreeCash0, 100e18 + 4);
        assertEq(receipt.technical.preExitFreeCash1, 100e18 + 8);
        assertEq(receipt.technical.payout0, 25e18 + 1);
        assertEq(receipt.technical.payout1, 25e18 + 2);
        assertEq(token0.balanceOf(ALICE), alice0Before + 25e18 + 1);
        assertEq(token1.balanceOf(ALICE), alice1Before + 25e18 + 2);
        (bool fullOk, bytes memory fullResult) = _exit(_cashRequest(150e18, 150e18, 1, 1));
        assertTrue(fullOk, string(fullResult));
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_reentrantClaimCannotDoubleExitOrDoubleCollect() public {
        vm.prank(ALICE);
        vault.deposit(100e18, 100e18, 200e18, _mark());
        DirectExitClaimSource source = new DirectExitClaimSource(token0, token1, address(router));
        ExitClaimDescriptor[] memory claims = new ExitClaimDescriptor[](1);
        claims[0] = ExitClaimDescriptor({
            id: bytes32("claim-reentry"), source: address(source), tokenIndex: 0, expectedAmount: 5e18
        });
        (bool configured,) = _configure(claims, _emptyObligations());
        assertTrue(configured);
        VaultExitRequest memory request = _withSupport(_cashRequest(50e18, 200e18, 0, 0), claims, _emptyObligations());
        source.configureReentry(vault, _exitCalldata(request));
        source.setMode(DirectExitClaimSource.Mode.REENTER_AND_PAY, 0);
        (bool ok, bytes memory result) = _exit(request);
        assertTrue(ok, string(result));
        assertEq(vault.totalSupply(), 150e18);
        assertEq(vault.nextExitNonce(ALICE), 1);
        assertTrue(vault.consumedClaimIds(bytes32("claim-reentry")));
        (bool secondOk, bytes memory secondResult) = _exit(_cashRequest(150e18, 150e18, 1, 1));
        assertTrue(secondOk, string(secondResult));
        assertEq(token0.balanceOf(address(router)), 0);
    }
}
