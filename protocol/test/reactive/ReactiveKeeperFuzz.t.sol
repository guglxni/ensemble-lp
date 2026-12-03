// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {EnsembleEpochReactive} from "../../src/reactive/EnsembleEpochReactive.sol";
import {EnsembleReactiveAdapter} from "../../src/reactive/EnsembleReactiveAdapter.sol";
import {ReactiveLaneConfig, AdapterLaneConfig} from "../../src/reactive/types/ReactiveKeeperTypes.sol";
import {
    CRON100_TOPIC_0,
    CRON_EMITTER,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    SYSTEM
} from "../../src/reactive/interfaces/IOmniReactiveMinimal.sol";
import {EpochConfig, EpochState, Phase} from "../../src/types/EnsembleTypes.sol";
import {MockOmniSystem} from "./mocks/MockOmniSystem.sol";
import {MockCallbackProxy} from "./mocks/MockCallbackProxy.sol";
import {MockKeeperHook} from "./mocks/MockKeeperHook.sol";

contract ReactiveKeeperFuzzTest is Test {
    uint256 internal constant DESTINATION = 11155111;
    address internal constant REACTIVE = address(0x5001);
    bytes32 internal constant POOL_ID = bytes32(uint256(1));
    bytes32 internal constant CONFIG_HASH = bytes32(uint256(2));

    function testFuzz_cronFilterNeverSpendsOnMalformedIdentity(
        uint256 chainId,
        address emitter,
        uint256 topic0,
        uint256 opCode,
        uint256 blockNumber,
        uint256 dataWord,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3,
        uint8 dataLength,
        bool forceRealShape
    ) public {
        vm.chainId(LASNA_CHAIN_ID);
        MockOmniSystem implementation = new MockOmniSystem();
        vm.etch(SYSTEM, address(implementation).code);
        MockOmniSystem system = MockOmniSystem(payable(SYSTEM));
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_reactiveLane());
        keeper.setCallback(address(0x3001));

        OmniLogRecord memory tick;
        tick.chainId = chainId;
        tick.contractAddress = emitter;
        tick.topic0 = topic0;
        tick.topic1 = topic1;
        tick.topic2 = topic2;
        tick.topic3 = topic3;
        tick.blockNumber = blockNumber;
        tick.opCode = opCode;
        dataLength = uint8(bound(dataLength, 0, 64));
        tick.data = dataLength == 32 ? abi.encode(dataWord) : new bytes(dataLength);
        if (forceRealShape) {
            // Start from the real shape so the valid branch is actually reached, then let the random topic2, topic3,
            // opCode and data inputs corrupt it in some runs (valid is recomputed from the final record).
            tick.chainId = LASNA_CHAIN_ID;
            tick.contractAddress = CRON_EMITTER;
            tick.topic0 = CRON100_TOPIC_0;
            tick.topic1 = blockNumber;
            tick.topic2 = topic2 % 2 == 0 ? 0 : topic2;
            tick.topic3 = topic3 % 2 == 0 ? 0 : topic3;
            tick.opCode = opCode % 3 == 0 ? opCode : 2;
            tick.data = dataLength % 2 == 0 ? bytes("") : tick.data;
        }
        // Real Lasna Cron100 shape: opCode 2, indexed block number in topic1, no extra topics, empty data.
        bool valid = tick.chainId == LASNA_CHAIN_ID && tick.contractAddress == CRON_EMITTER
            && tick.topic0 == CRON100_TOPIC_0 && tick.opCode == 2 && tick.topic1 == tick.blockNumber && tick.topic2 == 0
            && tick.topic3 == 0 && tick.data.length == 0;

        vm.prank(SYSTEM);
        keeper.react(tick);
        assertEq(system.requestCount(), valid ? 1 : 0);
        assertEq(keeper.remainingRequests(), valid ? 3 : 4);
    }

    function testFuzz_realCron100ShapeAlwaysRequestsOneCallback(
        uint256 blockNumber,
        uint256 blockHash,
        uint256 txHash,
        uint256 logIndex
    ) public {
        vm.chainId(LASNA_CHAIN_ID);
        MockOmniSystem implementation = new MockOmniSystem();
        vm.etch(SYSTEM, address(implementation).code);
        MockOmniSystem system = MockOmniSystem(payable(SYSTEM));
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_reactiveLane());
        keeper.setCallback(address(0x3001));

        OmniLogRecord memory tick;
        tick.chainId = LASNA_CHAIN_ID;
        tick.contractAddress = CRON_EMITTER;
        tick.topic0 = CRON100_TOPIC_0;
        tick.topic1 = blockNumber;
        tick.blockNumber = blockNumber;
        tick.opCode = 2;
        tick.blockHash = blockHash;
        tick.txHash = txHash;
        tick.logIndex = logIndex;

        vm.prank(SYSTEM);
        keeper.react(tick);
        assertEq(system.requestCount(), 1);
        assertEq(keeper.remainingRequests(), 3);
    }

    function testFuzz_adapterPhaseAndTimeSafety(uint8 rawPhase, uint64 timestamp, bytes32 key) public {
        rawPhase = uint8(bound(rawPhase, 0, uint8(Phase.FINALIZED)));
        timestamp = uint64(bound(timestamp, 0, 500));
        vm.assume(key != bytes32(0));
        vm.chainId(DESTINATION);
        vm.warp(timestamp);
        MockCallbackProxy proxy = new MockCallbackProxy();
        EpochState memory state = _state(Phase(rawPhase));
        MockKeeperHook hook = new MockKeeperHook(POOL_ID, _config(), state);
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_adapterLane(proxy, hook));

        vm.prank(address(proxy));
        adapter.keepEpoch(REACTIVE, address(hook), 1, CONFIG_HASH, key);
        Phase resulting = hook.getState().phase;
        if (rawPhase <= uint8(Phase.REVEAL)) {
            assertEq(uint256(resulting), rawPhase);
            assertFalse(adapter.consumed(key));
        } else if (Phase(rawPhase) == Phase.ACTIVE) {
            if (timestamp < 200) {
                assertEq(uint256(resulting), uint256(Phase.ACTIVE));
                assertFalse(adapter.consumed(key));
            } else {
                assertEq(uint256(resulting), uint256(Phase.CLOSING));
                assertTrue(adapter.consumed(key));
            }
        } else if (Phase(rawPhase) == Phase.CLOSING) {
            if (timestamp < 230) {
                assertEq(uint256(resulting), uint256(Phase.CLOSING));
                assertFalse(adapter.consumed(key));
            } else {
                assertEq(uint256(resulting), uint256(Phase.FINALIZED));
                assertTrue(adapter.consumed(key));
            }
        } else {
            assertEq(uint256(resulting), uint256(Phase.FINALIZED));
            assertTrue(adapter.consumed(key));
        }
    }

    function testFuzz_twoSidedAuthenticationRejectsBeforeHook(address caller, address injected, bytes32 key) public {
        vm.assume(caller != address(0) && injected != address(0));
        vm.chainId(DESTINATION);
        MockCallbackProxy proxy = new MockCallbackProxy();
        MockKeeperHook hook = new MockKeeperHook(POOL_ID, _config(), _state(Phase.ACTIVE));
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_adapterLane(proxy, hook));
        vm.assume(caller != address(proxy) || injected != REACTIVE);

        if (caller != address(proxy)) {
            vm.prank(caller);
            vm.expectRevert(
                abi.encodeWithSelector(EnsembleReactiveAdapter.NotAuthorized.selector, caller, address(proxy))
            );
            adapter.keepEpoch(injected, address(hook), 1, CONFIG_HASH, key);
        } else {
            vm.prank(caller);
            vm.expectRevert(
                abi.encodeWithSelector(EnsembleReactiveAdapter.CallbackNotAuthorized.selector, injected, REACTIVE)
            );
            adapter.keepEpoch(injected, address(hook), 1, CONFIG_HASH, key);
        }
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(hook.finalizeManualCalls(), 0);
        assertFalse(adapter.consumed(key));
    }

    function testFuzz_paymentAmountsAreBoundedByBalance(uint128 funding, uint128 amount) public {
        funding = uint128(bound(funding, 0, 1e24));
        amount = uint128(bound(amount, 0, 1e24));
        vm.chainId(DESTINATION);
        MockCallbackProxy proxy = new MockCallbackProxy();
        MockKeeperHook hook = new MockKeeperHook(POOL_ID, _config(), _state(Phase.ACTIVE));
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter{value: funding}(_adapterLane(proxy, hook));
        vm.prank(address(proxy));
        if (amount > funding) {
            vm.expectRevert(
                abi.encodeWithSelector(EnsembleReactiveAdapter.InsufficientFunds.selector, amount, uint256(funding))
            );
            adapter.pay(amount);
            assertEq(address(proxy).balance, 0);
        } else {
            adapter.pay(amount);
            assertEq(address(proxy).balance, amount);
            assertEq(address(adapter).balance, funding - amount);
        }
    }

    function _reactiveLane() internal pure returns (ReactiveLaneConfig memory) {
        return ReactiveLaneConfig({
            destinationChainId: DESTINATION,
            hook: address(0x1001),
            poolId: POOL_ID,
            epoch: 1,
            expectedConfigHash: CONFIG_HASH,
            maxRequests: 4
        });
    }

    function _adapterLane(MockCallbackProxy proxy, MockKeeperHook hook)
        internal
        pure
        returns (AdapterLaneConfig memory)
    {
        return AdapterLaneConfig({
            destinationChainId: DESTINATION,
            callbackProxy: address(proxy),
            reactive: REACTIVE,
            hook: address(hook),
            poolId: POOL_ID,
            epoch: 1,
            expectedConfigHash: CONFIG_HASH
        });
    }

    function _config() internal pure returns (EpochConfig memory config) {
        config.callbackGracePeriod = 30;
    }

    function _state(Phase phase) internal pure returns (EpochState memory state) {
        state.phase = phase;
        state.epoch = 1;
        state.observationInitialized = true;
        state.observationStartedAt = 100;
        state.observationEndsAt = 200;
        state.lastObservedAt = 200;
        state.configHash = CONFIG_HASH;
    }
}
