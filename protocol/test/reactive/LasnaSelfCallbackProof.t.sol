// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {LasnaSelfCallbackProof} from "../../src/reactive/LasnaSelfCallbackProof.sol";
import {
    CRON100_TOPIC_0,
    CRON_EMITTER,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    REACTIVE_IGNORE,
    SYSTEM
} from "../../src/reactive/interfaces/IOmniReactiveMinimal.sol";
import {MockOmniSystem} from "./mocks/MockOmniSystem.sol";

contract LasnaSelfCallbackProofTest is Test {
    event Callback(uint256 indexed chainId, address indexed recipient, uint64 indexed gasLimit, bytes payload);
    event CallbackAccepted(address indexed reactive, uint256 calls);

    MockOmniSystem internal system;
    LasnaSelfCallbackProof internal proof;

    function setUp() public {
        vm.chainId(LASNA_CHAIN_ID);
        MockOmniSystem implementation = new MockOmniSystem();
        vm.etch(SYSTEM, address(implementation).code);
        system = MockOmniSystem(payable(SYSTEM));
        proof = new LasnaSelfCallbackProof();
    }

    function test_constructorSubscribesOnceToCron100() public view {
        (
            address subscriber,
            uint256 chainId,
            address emitter,
            uint256 topic0,
            uint256 topic1,
            uint256 topic2,
            uint256 topic3,
            bool active
        ) = system.subscription();
        assertEq(subscriber, address(proof));
        assertEq(chainId, LASNA_CHAIN_ID);
        assertEq(emitter, CRON_EMITTER);
        assertEq(topic0, CRON100_TOPIC_0);
        assertEq(topic1, REACTIVE_IGNORE);
        assertEq(topic2, REACTIVE_IGNORE);
        assertEq(topic3, REACTIVE_IGNORE);
        assertTrue(active);
        assertEq(system.subscribeCalls(), 1);
        assertTrue(proof.subscribed());
        assertFalse(proof.requested());
    }

    function test_constructorRejectsOtherChains() public {
        vm.chainId(1);
        vm.expectRevert(abi.encodeWithSelector(LasnaSelfCallbackProof.WrongChain.selector, uint256(1)));
        new LasnaSelfCallbackProof();
    }

    function test_cronEmitsOneLasnaSelfCallbackThenUnsubscribes() public {
        bytes memory payload = abi.encodeWithSignature("callback(address)", address(0));
        vm.expectEmit(true, true, true, true, address(proof));
        emit Callback(LASNA_CHAIN_ID, address(proof), proof.GAS_LIMIT(), payload);

        vm.prank(SYSTEM);
        proof.react(_tick());

        assertTrue(proof.requested());
        assertFalse(proof.subscribed());
        assertEq(system.unsubscribeCalls(), 1);
        assertEq(proof.GAS_LIMIT(), 1_000_000);

        vm.prank(SYSTEM);
        proof.react(_tick());
        assertEq(system.unsubscribeCalls(), 1);
    }

    function test_nonCronLogDoesNotRequest() public {
        OmniLogRecord memory tick = _tick();
        tick.topic0 = 1;
        vm.prank(SYSTEM);
        proof.react(tick);
        assertFalse(proof.requested());
        assertTrue(proof.subscribed());
        assertEq(system.unsubscribeCalls(), 0);
    }

    function test_reactRejectsOtherCallers() public {
        vm.expectRevert(abi.encodeWithSelector(LasnaSelfCallbackProof.NotAuthorized.selector, address(this)));
        proof.react(_tick());
    }

    function test_callbackAcceptsBothLasnaProxies() public {
        vm.prank(CRON_EMITTER);
        proof.callback(address(0xB0B));
        assertEq(proof.calls(), 1);
        assertEq(proof.lastReactive(), address(0xB0B));

        vm.prank(SYSTEM);
        proof.callback(address(0xA11));
        assertEq(proof.calls(), 2);
        assertEq(proof.lastReactive(), address(0xA11));
    }

    function test_callbackRejectsOtherCallers() public {
        vm.expectRevert(abi.encodeWithSelector(LasnaSelfCallbackProof.NotAuthorized.selector, address(this)));
        proof.callback(address(0xB0B));
    }

    function test_paySendsBalanceToEitherSystem() public {
        vm.deal(address(proof), 1 ether);
        vm.prank(SYSTEM);
        proof.pay(0.25 ether);
        assertEq(address(SYSTEM).balance, 0.25 ether);
        vm.prank(CRON_EMITTER);
        proof.pay(0.1 ether);
        assertEq(CRON_EMITTER.balance, 0.1 ether);
        assertEq(address(proof).balance, 0.65 ether);
    }

    function test_ownerCanStop() public {
        proof.stop();
        assertFalse(proof.subscribed());
        assertEq(system.unsubscribeCalls(), 1);
        proof.stop();
        assertEq(system.unsubscribeCalls(), 1);
    }

    function _tick() internal pure returns (OmniLogRecord memory tick) {
        tick.chainId = LASNA_CHAIN_ID;
        tick.contractAddress = CRON_EMITTER;
        tick.topic0 = CRON100_TOPIC_0;
        tick.opCode = 2;
        tick.blockNumber = 100;
        tick.topic1 = 100;
    }
}
