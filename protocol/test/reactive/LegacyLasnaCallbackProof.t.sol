// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {LegacyLasnaCallbackProof} from "../../src/reactive/LegacyLasnaCallbackProof.sol";
import {
    CRON100_TOPIC_0,
    CRON_EMITTER,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    REACTIVE_IGNORE
} from "../../src/reactive/interfaces/IOmniReactiveMinimal.sol";
import {MockOmniSystem} from "./mocks/MockOmniSystem.sol";

contract LegacyLasnaCallbackProofTest is Test {
    event Callback(uint256 indexed chainId, address indexed recipient, uint64 indexed gasLimit, bytes payload);

    MockOmniSystem internal service;

    function setUp() public {
        vm.chainId(LASNA_CHAIN_ID);
        MockOmniSystem implementation = new MockOmniSystem();
        vm.etch(CRON_EMITTER, address(implementation).code);
        service = MockOmniSystem(payable(CRON_EMITTER));
    }

    function test_networkCopySubscribesToLegacyCron() public {
        LegacyLasnaCallbackProof proof = new LegacyLasnaCallbackProof();
        assertFalse(proof.vm());
        assertTrue(proof.subscribed());
        (address subscriber, uint256 chainId, address emitter, uint256 topic0,,,, bool active) = service.subscription();
        assertEq(subscriber, address(proof));
        assertEq(chainId, LASNA_CHAIN_ID);
        assertEq(emitter, CRON_EMITTER);
        assertEq(topic0, CRON100_TOPIC_0);
        assertTrue(active);
        assertEq(service.subscribeCalls(), 1);
    }

    function test_vmCopyDoesNotSubscribeAndEmitsOneCallback() public {
        vm.etch(CRON_EMITTER, "");
        LegacyLasnaCallbackProof proof = new LegacyLasnaCallbackProof();
        assertTrue(proof.vm());
        assertFalse(proof.subscribed());

        bytes memory payload = abi.encodeWithSignature("callback(address)", address(0));
        vm.expectEmit(true, true, true, true, address(proof));
        emit Callback(LASNA_CHAIN_ID, address(proof), proof.GAS_LIMIT(), payload);
        proof.react(_tick());
        assertTrue(proof.emitted());

        proof.react(_tick());
        assertTrue(proof.emitted());
    }

    function test_networkCopyReactDoesNotEmit() public {
        LegacyLasnaCallbackProof proof = new LegacyLasnaCallbackProof();
        proof.react(_tick());
        assertFalse(proof.emitted());
    }

    function test_callbackOnlyLegacySystem() public {
        LegacyLasnaCallbackProof proof = new LegacyLasnaCallbackProof();
        vm.prank(CRON_EMITTER);
        proof.callback(address(0xB0B));
        assertEq(proof.calls(), 1);
        assertEq(proof.lastReactive(), address(0xB0B));
        vm.expectRevert(abi.encodeWithSelector(LegacyLasnaCallbackProof.NotAuthorized.selector, address(this)));
        proof.callback(address(0xB0B));
    }

    function test_ownerStopUnsubscribesOnce() public {
        LegacyLasnaCallbackProof proof = new LegacyLasnaCallbackProof();
        proof.stop();
        assertFalse(proof.subscribed());
        assertEq(service.unsubscribeCalls(), 1);
        proof.stop();
        assertEq(service.unsubscribeCalls(), 1);
    }

    function test_payOnlyLegacySystem() public {
        LegacyLasnaCallbackProof proof = new LegacyLasnaCallbackProof();
        vm.deal(address(proof), 1 ether);
        vm.prank(CRON_EMITTER);
        proof.pay(0.2 ether);
        assertEq(CRON_EMITTER.balance, 0.2 ether);
    }

    function _tick() internal pure returns (OmniLogRecord memory tick) {
        tick.chainId = LASNA_CHAIN_ID;
        tick.contractAddress = CRON_EMITTER;
        tick.topic0 = CRON100_TOPIC_0;
        tick.topic1 = REACTIVE_IGNORE;
    }
}
