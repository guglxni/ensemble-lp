// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {EnsembleEpochReactive} from "../../src/reactive/EnsembleEpochReactive.sol";
import {ReactiveLaneConfig} from "../../src/reactive/types/ReactiveKeeperTypes.sol";
import {
    CALLBACK_GAS_LIMIT,
    CRON100_TOPIC_0,
    CRON_EMITTER,
    KEEP_EPOCH_SELECTOR,
    KEEP_EPOCH_SIGNATURE,
    ISystemContractMinimal,
    LASNA_CHAIN_ID,
    OmniLogRecord,
    REACTIVE_IGNORE,
    REACTIVE_KEEPER_DOMAIN,
    SYSTEM
} from "../../src/reactive/interfaces/IOmniReactiveMinimal.sol";
import {MockOmniSystem} from "./mocks/MockOmniSystem.sol";

contract EnsembleEpochReactiveTest is Test {
    event CallbackRecipientSet(
        address indexed callback,
        uint256 indexed destinationChainId,
        address indexed hook,
        uint64 epoch,
        bytes32 expectedConfigHash
    );
    event EpochCallbackRequested(
        bytes32 indexed requestKey,
        address indexed callback,
        address indexed hook,
        uint64 epoch,
        bytes32 expectedConfigHash,
        uint256 destinationChainId,
        uint256 cronBlockNumber,
        uint256 cronBlockHash,
        uint256 cronTxHash,
        uint256 cronLogIndex,
        uint64 gasLimit,
        uint256 remainingRequests
    );

    MockOmniSystem internal system;

    function setUp() public {
        vm.chainId(LASNA_CHAIN_ID);
        MockOmniSystem implementation = new MockOmniSystem();
        vm.etch(SYSTEM, address(implementation).code);
        system = MockOmniSystem(payable(SYSTEM));
    }

    function test_constructorRejectsWrongChain() public {
        vm.chainId(1);
        vm.expectRevert(EnsembleEpochReactive.InvalidLaneConfig.selector);
        new EnsembleEpochReactive(_lane());
    }

    function test_constructorPerformsExactRcOwnedCronSubscription() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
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
        assertEq(subscriber, address(keeper));
        assertEq(chainId, LASNA_CHAIN_ID);
        assertEq(emitter, CRON_EMITTER);
        assertEq(topic0, CRON100_TOPIC_0);
        assertEq(topic1, REACTIVE_IGNORE);
        assertEq(topic2, REACTIVE_IGNORE);
        assertEq(topic3, REACTIVE_IGNORE);
        assertTrue(active);
        assertTrue(keeper.subscribed());
        assertEq(system.subscribeCalls(), 1);
        assertEq(keeper.owner(), address(this));
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS());
    }

    function test_exactTickRequestsCanonicalBoundedCallback() public {
        ReactiveLaneConfig memory lane = _lane();
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        address recipient = address(0x3001);
        keeper.setCallback(recipient);
        OmniLogRecord memory tick = _tick();
        bytes32 expectedKey = _requestKey(keeper, tick, lane, recipient);
        bytes memory expectedPayload = abi.encodeWithSelector(
            bytes4(keccak256(bytes(KEEP_EPOCH_SIGNATURE))),
            address(0),
            lane.hook,
            lane.epoch,
            lane.expectedConfigHash,
            expectedKey
        );
        assertEq(KEEP_EPOCH_SELECTOR, bytes4(keccak256(bytes(KEEP_EPOCH_SIGNATURE))));

        vm.expectEmit(true, true, true, true, address(keeper));
        emit EpochCallbackRequested(
            expectedKey,
            recipient,
            lane.hook,
            lane.epoch,
            lane.expectedConfigHash,
            lane.destinationChainId,
            tick.blockNumber,
            tick.blockHash,
            tick.txHash,
            tick.logIndex,
            CALLBACK_GAS_LIMIT,
            lane.maxRequests - 1
        );
        vm.prank(SYSTEM);
        uint256 gasBefore = gasleft();
        keeper.react(tick);
        emit log_named_uint("REACTIVE_REACT_EXACT_TICK_GAS", gasBefore - gasleft());

        assertEq(system.requestCount(), 1);
        assertEq(keeper.remainingRequests(), lane.maxRequests - 1);
        ISystemContractMinimal.CallbackConfiguration_V_1_0 memory requested = system.lastCallback();
        assertEq(requested.chainId, lane.destinationChainId);
        assertEq(requested.recipient, recipient);
        assertEq(requested.gasLimit, CALLBACK_GAS_LIMIT);
        assertEq(requested.payload, expectedPayload);
    }

    function test_pauseUnsubscribesAndStopsCallbacks() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        keeper.pause();

        assertFalse(keeper.subscribed());
        assertEq(system.unsubscribeCalls(), 1);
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
        assertEq(subscriber, address(keeper));
        assertEq(chainId, LASNA_CHAIN_ID);
        assertEq(emitter, CRON_EMITTER);
        assertEq(topic0, CRON100_TOPIC_0);
        assertEq(topic1, REACTIVE_IGNORE);
        assertEq(topic2, REACTIVE_IGNORE);
        assertEq(topic3, REACTIVE_IGNORE);
        assertFalse(active);
        vm.prank(SYSTEM);
        keeper.react(_tick());
        assertEq(system.requestCount(), 0);
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS());
    }

    function test_resumeCoversDebtAndPreservesRequestBudget() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        vm.prank(SYSTEM);
        keeper.react(_tick());
        uint256 remaining = keeper.remainingRequests();
        keeper.pause();
        system.setDebt(address(keeper), 2 ether);
        keeper.resume{value: 3 ether}();

        assertTrue(keeper.subscribed());
        assertEq(keeper.remainingRequests(), remaining);
        assertEq(system.debt(address(keeper)), 2 ether);
        assertEq(SYSTEM.balance, 2 ether);
        assertEq(address(keeper).balance, 1 ether);
        assertEq(system.subscribeCalls(), 2);
        assertEq(system.unsubscribeCalls(), 1);
    }

    function test_resumeRequiresConfiguredCallbackAndRemainingBudget() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.pause();
        vm.expectRevert(EnsembleEpochReactive.CallbackNotSet.selector);
        keeper.resume();

        ReactiveLaneConfig memory lane = _lane();
        lane.maxRequests = 1;
        EnsembleEpochReactive exhausted = new EnsembleEpochReactive(lane);
        exhausted.setCallback(address(0x3001));
        vm.prank(SYSTEM);
        exhausted.react(_tick());
        exhausted.pause();
        vm.expectRevert(EnsembleEpochReactive.NoRequestsRemaining.selector);
        exhausted.resume();
    }

    function test_pauseAndResumeAreOwnerOnly() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        vm.startPrank(address(0xbad));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.NotOwner.selector, address(0xbad)));
        keeper.pause();
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.NotOwner.selector, address(0xbad)));
        keeper.resume();
        vm.stopPrank();
    }

    function test_payAndCoverDebtUseOnlySystemProvider() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive{value: 3 ether}(_lane());
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.NotAuthorized.selector, address(this), SYSTEM));
        keeper.pay(1 ether);

        vm.prank(SYSTEM);
        keeper.pay(1 ether);
        assertEq(SYSTEM.balance, 1 ether);

        system.setDebt(address(keeper), 1 ether);
        vm.prank(address(0xbeef));
        keeper.coverDebt();
        assertEq(SYSTEM.balance, 2 ether);
        assertEq(address(keeper).balance, 1 ether);
    }

    function test_paymentFailuresRevert() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        vm.prank(SYSTEM);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.InsufficientFunds.selector, 1 ether, 0));
        keeper.pay(1 ether);

        vm.deal(address(keeper), 1 ether);
        system.setRejectPayments(true);
        vm.prank(SYSTEM);
        vm.expectRevert(EnsembleEpochReactive.TransferFailed.selector);
        keeper.pay(1 ether);

        system.setDebt(address(keeper), 2 ether);
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.InsufficientFunds.selector, 2 ether, 1 ether));
        keeper.coverDebt();
    }

    function test_constructorRejectsZeroAndUnsupportedLaneFields() public {
        ReactiveLaneConfig memory lane = _lane();
        lane.hook = address(0);
        _expectInvalidLane(lane);
        lane = _lane();
        lane.poolId = bytes32(0);
        _expectInvalidLane(lane);
        lane = _lane();
        lane.epoch = 0;
        _expectInvalidLane(lane);
        lane = _lane();
        lane.expectedConfigHash = bytes32(0);
        _expectInvalidLane(lane);
        lane = _lane();
        lane.maxRequests = 0;
        _expectInvalidLane(lane);
        lane = _lane();
        lane.destinationChainId = 0;
        _expectInvalidLane(lane);
        lane.destinationChainId = 1;
        _expectInvalidLane(lane);
    }

    function test_reactRejectsNonSystemCaller() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.NotAuthorized.selector, address(this), SYSTEM));
        keeper.react(_tick());
        assertEq(system.requestCount(), 0);
    }

    function test_unsetAndExhaustedConfigurationsReturnWithoutCallback() public {
        ReactiveLaneConfig memory lane = _lane();
        lane.maxRequests = 1;
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        vm.prank(SYSTEM);
        keeper.react(_tick());
        assertEq(system.requestCount(), 0);
        assertEq(keeper.remainingRequests(), 1);

        keeper.setCallback(address(0x3001));
        vm.prank(SYSTEM);
        keeper.react(_tick());
        vm.prank(SYSTEM);
        keeper.react(_tick());
        assertEq(system.requestCount(), 1);
        assertEq(keeper.remainingRequests(), 0);
    }

    function test_capturedRealLasnaCron100RecordRequestsCallback() public {
        ReactiveLaneConfig memory lane = _lane();
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        address recipient = address(0x3001);
        keeper.setCallback(recipient);
        (address rcArgument, OmniLogRecord memory captured) =
            abi.decode(_capturedLasnaArguments(), (address, OmniLogRecord));

        // The capture is the real network's record, not a fixture shaped by the spec.
        assertEq(rcArgument, 0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF);
        assertEq(captured.chainId, LASNA_CHAIN_ID);
        assertEq(captured.contractAddress, CRON_EMITTER);
        assertEq(captured.topic0, CRON100_TOPIC_0);
        assertEq(captured.topic1, 9804500);
        assertEq(captured.topic2, 0);
        assertEq(captured.topic3, 0);
        assertEq(captured.blockNumber, 9804500);
        assertEq(captured.opCode, 2);
        assertEq(captured.data.length, 0);
        assertEq(captured.logIndex, 2);

        bytes32 expectedKey = _requestKey(keeper, captured, lane, recipient);
        vm.prank(SYSTEM);
        keeper.react(captured);

        assertEq(system.requestCount(), 1);
        assertEq(keeper.remainingRequests(), lane.maxRequests - 1);
        ISystemContractMinimal.CallbackConfiguration_V_1_0 memory requested = system.lastCallback();
        assertEq(requested.chainId, lane.destinationChainId);
        assertEq(requested.recipient, recipient);
        assertEq(requested.gasLimit, CALLBACK_GAS_LIMIT);
        assertEq(uint256(requested.gasLimit), 2_550_000); // literal, not the constant compared to itself (HOOK-10-REACTIVE-GAS-DESIGN-03)
        assertEq(
            requested.payload,
            abi.encodeWithSelector(
                KEEP_EPOCH_SELECTOR, address(0), lane.hook, lane.epoch, lane.expectedConfigHash, expectedKey
            )
        );
        assertEq(_lastRequestKey(), expectedKey);
    }

    /// @dev Node-side Ethereum Sepolia measurements, not Forge figures (Forge under-measures this path about 4x). With the
    ///      epoch-3 Hook state reconstructed from storage on the live node, the proxy's `deliverCallback` finalized the
    ///      epoch at a 2,003,515 callback gas limit (bisected to within 500: it still failed at 2,003,125); the adapter
    ///      frame alone needed about 1,737,000. See verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md.
    uint256 internal constant LIVE_PROXY_PATH_MIN_GAS = 2_003_515;

    function test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin() public pure {
        // limit >= 1.25 x the smallest live limit at which the whole proxy path finalized
        assertGe(uint256(CALLBACK_GAS_LIMIT) * 100, LIVE_PROXY_PATH_MIN_GAS * 125);
        // the old 600000 limit and the first raised value (2.5M, 24.8% margin) are both below the rule
        assertLt(600_000 * 100, LIVE_PROXY_PATH_MIN_GAS * 125);
        assertLt(uint256(2_500_000) * 100, LIVE_PROXY_PATH_MIN_GAS * 125);
        // stays inside Reactive's documented minimum and a single transaction's cap on the destination (EIP-7825)
        assertGe(CALLBACK_GAS_LIMIT, 100_000);
        assertLe(CALLBACK_GAS_LIMIT, 16_777_216);
        // and is not an open-ended bump: at most 30% over the measured requirement
        assertLe(uint256(CALLBACK_GAS_LIMIT) * 100, LIVE_PROXY_PATH_MIN_GAS * 130);
    }

    function test_budgetIsDecrementedBeforeTheSystemCallSoReentryCannotExceedIt() public {
        ReactiveLaneConfig memory lane = _lane();
        lane.maxRequests = 1;
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        keeper.setCallback(address(0x3001));
        system.setReenter(address(keeper), abi.encodeCall(keeper.react, (_tick())));

        vm.prank(SYSTEM);
        keeper.react(_tick());

        assertEq(system.requestCount(), 1);
        assertEq(keeper.remainingRequests(), 0);
    }

    function test_replayOfCapturedRecordYieldsIdenticalRequestKey() public {
        ReactiveLaneConfig memory lane = _lane();
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        keeper.setCallback(address(0x3001));
        (, OmniLogRecord memory captured) = abi.decode(_capturedLasnaArguments(), (address, OmniLogRecord));
        vm.prank(SYSTEM);
        keeper.react(captured);
        bytes32 first = _lastRequestKey();
        vm.prank(SYSTEM);
        keeper.react(captured);
        assertEq(_lastRequestKey(), first);
    }

    function test_supersededShapeNoLongerRequestsCallback() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        _assertIgnoredTick(keeper, _supersededTick());
        assertEq(system.requestCount(), 0);
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS());
    }

    function test_malformedOrMismatchedCronLogsReturnWithoutCallback() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        OmniLogRecord memory tick = _tick();

        tick.chainId = 1;
        _assertIgnoredTick(keeper, tick, "wrong chain");
        tick = _tick();
        tick.contractAddress = address(0xbad);
        _assertIgnoredTick(keeper, tick, "wrong emitter");
        tick = _tick();
        tick.topic0 = 1;
        _assertIgnoredTick(keeper, tick, "wrong topic0");
        // wrong opCode: fewer, the superseded 1, and more topics than the real two
        tick = _tick();
        tick.opCode = 0;
        _assertIgnoredTick(keeper, tick, "opCode 0");
        tick = _tick();
        tick.opCode = 1;
        _assertIgnoredTick(keeper, tick, "opCode 1 (superseded)");
        tick = _tick();
        tick.opCode = 3;
        _assertIgnoredTick(keeper, tick, "opCode 3");
        // missing / mismatched indexed block number
        tick = _tick();
        tick.topic1 = 0;
        _assertIgnoredTick(keeper, tick, "topic1 zero");
        tick = _tick();
        tick.topic1 = 12344;
        _assertIgnoredTick(keeper, tick, "topic1 below blockNumber");
        tick = _tick();
        tick.topic1 = 12346;
        _assertIgnoredTick(keeper, tick, "topic1 above blockNumber");
        tick = _tick();
        tick.blockNumber = 12346;
        _assertIgnoredTick(keeper, tick, "blockNumber differs from topic1");
        // extra topics
        tick = _tick();
        tick.topic2 = 1;
        _assertIgnoredTick(keeper, tick, "topic2 nonzero");
        tick = _tick();
        tick.topic3 = 1;
        _assertIgnoredTick(keeper, tick, "topic3 nonzero");
        // non-empty data, including the superseded 32-byte block-number payload
        tick = _tick();
        tick.data = abi.encode(uint256(12345));
        _assertIgnoredTick(keeper, tick, "32-byte data (superseded)");
        tick = _tick();
        tick.data = new bytes(1);
        _assertIgnoredTick(keeper, tick, "1-byte data");
        tick = _tick();
        tick.data = new bytes(31);
        _assertIgnoredTick(keeper, tick, "31-byte data");

        assertEq(system.requestCount(), 0);
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS());
    }

    function test_unsetCallbackAndNonSystemCallerOnRealShape() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        // callback unset: returns without a request
        vm.prank(SYSTEM);
        keeper.react(_tick());
        assertEq(system.requestCount(), 0);

        keeper.setCallback(address(0x3001));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.NotAuthorized.selector, address(this), SYSTEM));
        keeper.react(_tick());
        assertEq(system.requestCount(), 0);
    }

    function test_requestKeyBindsCronIdentityAndExactDuplicate() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        OmniLogRecord memory tick = _tick();
        vm.prank(SYSTEM);
        keeper.react(tick);
        bytes32 baseline = _lastRequestKey();

        tick.blockHash = uint256(0xabd);
        vm.prank(SYSTEM);
        keeper.react(tick);
        bytes32 blockHashKey = _lastRequestKey();
        assertNotEq(blockHashKey, baseline);

        tick = _tick();
        tick.txHash = uint256(0xdee);
        vm.prank(SYSTEM);
        keeper.react(tick);
        bytes32 txHashKey = _lastRequestKey();
        assertNotEq(txHashKey, baseline);

        tick = _tick();
        tick.logIndex = 8;
        vm.prank(SYSTEM);
        keeper.react(tick);
        bytes32 logIndexKey = _lastRequestKey();
        assertNotEq(logIndexKey, baseline);
        assertNotEq(logIndexKey, txHashKey);

        ReactiveLaneConfig memory lane = _lane();
        lane.maxRequests = 5;
        EnsembleEpochReactive duplicates = new EnsembleEpochReactive(lane);
        duplicates.setCallback(address(0x3001));
        vm.prank(SYSTEM);
        duplicates.react(_tick());
        bytes32 duplicateKey = _lastRequestKey();
        vm.prank(SYSTEM);
        duplicates.react(_tick());
        assertEq(_lastRequestKey(), duplicateKey);
    }

    function test_requestKeyBindsEveryLaneField() public {
        ReactiveLaneConfig memory lane = _lane();
        EnsembleEpochReactive baselineKeeper = new EnsembleEpochReactive(lane);
        baselineKeeper.setCallback(address(0x3001));
        vm.prank(SYSTEM);
        baselineKeeper.react(_tick());
        bytes32 baseline = _lastRequestKey();

        lane = _lane();
        lane.destinationChainId = 1301;
        assertNotEq(_keyForLane(lane, address(0x3001)), baseline);
        lane = _lane();
        lane.hook = address(0x1002);
        assertNotEq(_keyForLane(lane, address(0x3001)), baseline);
        lane = _lane();
        lane.poolId = bytes32(uint256(3));
        assertNotEq(_keyForLane(lane, address(0x3001)), baseline);
        lane = _lane();
        lane.epoch = 2;
        assertNotEq(_keyForLane(lane, address(0x3001)), baseline);
        lane = _lane();
        lane.expectedConfigHash = bytes32(uint256(3));
        assertNotEq(_keyForLane(lane, address(0x3001)), baseline);
        assertNotEq(_keyForLane(_lane(), address(0x3002)), baseline);
    }

    function test_systemRequestRevertRollsBackBudget() public {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(_lane());
        keeper.setCallback(address(0x3001));
        system.setRevertRequests(true);
        vm.prank(SYSTEM);
        vm.expectRevert("callback request rejected");
        keeper.react(_tick());
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS());
        assertEq(system.requestCount(), 0);

        system.setRevertRequests(false);
        vm.prank(SYSTEM);
        keeper.react(_tick());
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS() - 1);
    }

    function test_setCallbackIsOwnerOnlyNonzeroOneTimeAndEmitsLane() public {
        ReactiveLaneConfig memory lane = _lane();
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        vm.prank(address(0xbad));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.NotOwner.selector, address(0xbad)));
        keeper.setCallback(address(0x3001));
        vm.expectRevert(EnsembleEpochReactive.InvalidLaneConfig.selector);
        keeper.setCallback(address(0));

        vm.expectEmit(true, true, true, true, address(keeper));
        emit CallbackRecipientSet(
            address(0x3001), lane.destinationChainId, lane.hook, lane.epoch, lane.expectedConfigHash
        );
        keeper.setCallback(address(0x3001));
        assertEq(keeper.callback(), address(0x3001));
        vm.expectRevert(abi.encodeWithSelector(EnsembleEpochReactive.CallbackAlreadySet.selector, address(0x3001)));
        keeper.setCallback(address(0x3002));
    }

    function _expectInvalidLane(ReactiveLaneConfig memory lane) internal {
        vm.expectRevert(EnsembleEpochReactive.InvalidLaneConfig.selector);
        new EnsembleEpochReactive(lane);
    }

    function _assertIgnoredTick(EnsembleEpochReactive keeper, OmniLogRecord memory tick) internal {
        _assertIgnoredTick(keeper, tick, "ignored");
    }

    function _assertIgnoredTick(EnsembleEpochReactive keeper, OmniLogRecord memory tick, string memory label) internal {
        vm.prank(SYSTEM);
        keeper.react(tick);
        assertEq(system.requestCount(), 0, label);
        assertEq(keeper.remainingRequests(), keeper.MAX_REQUESTS(), label);
    }

    function _keyForLane(ReactiveLaneConfig memory lane, address recipient) internal returns (bytes32) {
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(lane);
        keeper.setCallback(recipient);
        vm.prank(SYSTEM);
        keeper.react(_tick());
        return _lastRequestKey();
    }

    function _lastRequestKey() internal view returns (bytes32 requestKey) {
        bytes memory payload = system.lastCallback().payload;
        bytes memory arguments = new bytes(payload.length - 4);
        for (uint256 i; i < arguments.length; ++i) {
            arguments[i] = payload[i + 4];
        }
        (,,,, requestKey) = abi.decode(arguments, (address, address, uint64, bytes32, bytes32));
    }

    function test_oneReactRequestsThreeDestinationsInsideTheReactiveCap() public {
        ReactiveLaneConfig memory ethereum = _lane();
        EnsembleEpochReactive keeper = new EnsembleEpochReactive(ethereum);
        ReactiveLaneConfig memory base = ReactiveLaneConfig({
            destinationChainId: 84532,
            hook: address(0x2002),
            poolId: bytes32(uint256(3)),
            epoch: 2,
            expectedConfigHash: bytes32(uint256(4)),
            maxRequests: 4
        });
        ReactiveLaneConfig memory unichain = ReactiveLaneConfig({
            destinationChainId: 1301,
            hook: address(0x2003),
            poolId: bytes32(uint256(5)),
            epoch: 3,
            expectedConfigHash: bytes32(uint256(6)),
            maxRequests: 4
        });
        keeper.addDestination(base);
        keeper.addDestination(unichain);
        address ethRecipient = address(0x3001);
        address baseRecipient = address(0x3002);
        address uniRecipient = address(0x3003);
        keeper.setCallback(ethRecipient);
        keeper.setExtraCallback(0, baseRecipient);
        keeper.setExtraCallback(1, uniRecipient);
        assertEq(system.subscribeCalls(), 1);
        assertEq(keeper.extraLaneCount(), 2);

        OmniLogRecord memory tick = _tick();
        uint256 gasBefore = gasleft();
        vm.prank(SYSTEM);
        keeper.react(tick);
        uint256 used = gasBefore - gasleft();
        emit log_named_uint("REACTIVE_REACT_THREE_DESTINATIONS_GAS", used);
        // Lasna reactive-transaction cap. This is react(), not the destination callback gasLimit.
        assertLt(used, 900_000);
        assertEq(system.requestCount(), 3);
        assertEq(keeper.remainingRequests(), ethereum.maxRequests - 3);

        ReactiveLaneConfig[3] memory lanes = [ethereum, base, unichain];
        address[3] memory recipients = [ethRecipient, baseRecipient, uniRecipient];
        for (uint256 i; i < 3; ++i) {
            ISystemContractMinimal.CallbackConfiguration_V_1_0 memory requested = system.callbackAt(i);
            bytes32 key = _requestKey(keeper, tick, lanes[i], recipients[i]);
            assertEq(requested.chainId, lanes[i].destinationChainId);
            assertEq(requested.recipient, recipients[i]);
            assertEq(requested.gasLimit, CALLBACK_GAS_LIMIT);
            assertEq(
                requested.payload,
                abi.encodeWithSelector(
                    KEEP_EPOCH_SELECTOR, address(0), lanes[i].hook, lanes[i].epoch, lanes[i].expectedConfigHash, key
                )
            );
        }

        vm.prank(SYSTEM);
        keeper.react(_supersededTick());
        assertEq(system.requestCount(), 3, "superseded cron shape must not request");

        ReactiveLaneConfig memory fourth = base;
        fourth.hook = address(0x2004);
        fourth.epoch = 9;
        vm.expectRevert(EnsembleEpochReactive.InvalidLaneConfig.selector);
        keeper.addDestination(fourth);
    }

    function _requestKey(
        EnsembleEpochReactive keeper,
        OmniLogRecord memory tick,
        ReactiveLaneConfig memory lane,
        address recipient
    ) internal pure returns (bytes32) {
        return keccak256(
            abi.encode(
                REACTIVE_KEEPER_DOMAIN,
                address(keeper),
                tick.chainId,
                tick.contractAddress,
                tick.topic0,
                tick.blockNumber,
                tick.blockHash,
                tick.txHash,
                tick.logIndex,
                lane.destinationChainId,
                recipient,
                lane.hook,
                lane.poolId,
                lane.epoch,
                lane.expectedConfigHash
            )
        );
    }

    /// @dev Real Lasna Cron100 shape: two topics (topic0 plus the indexed block number), empty data, opCode 2.
    function _tick() internal pure returns (OmniLogRecord memory tick) {
        tick.chainId = LASNA_CHAIN_ID;
        tick.contractAddress = CRON_EMITTER;
        tick.topic0 = CRON100_TOPIC_0;
        tick.topic1 = 12345;
        tick.data = "";
        tick.blockNumber = 12345;
        tick.opCode = 2;
        tick.blockHash = uint256(0xabc);
        tick.txHash = uint256(0xdef);
        tick.logIndex = 7;
    }

    /// @dev The superseded shape the original spec assumed (one topic, 32-byte non-indexed payload). Never emitted.
    function _supersededTick() internal pure returns (OmniLogRecord memory tick) {
        tick = _tick();
        tick.topic1 = 0;
        tick.data = abi.encode(uint256(12345));
        tick.opCode = 1;
    }

    /// @dev Exact arguments (after the 4-byte selector) of `trigger(address,LogRecord)` sent by the Lasna system
    ///      contract in Reactive tx 0x7e8b1471878c3df0b417a9f8849656d71b41d2a08da67b5d3b27385c140cb05c (block 9804501),
    ///      delivering the Cron100 log of tx 0xf2cf8f1ade436e3d4d5a9e29d6ef81553106d95adc22d7c51636f5fae4c8d713.
    function _capturedLasnaArguments() internal pure returns (bytes memory) {
        return hex"0000000000000000000000001a7cd2b94ae13d4646528e08332c561b54fbd0df"
            hex"0000000000000000000000000000000000000000000000000000000000000040"
            hex"0000000000000000000000000000000000000000000000000000000000512577"
            hex"0000000000000000000000000000000000000000000000000000000000ffffff"
            hex"b49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70"
            hex"0000000000000000000000000000000000000000000000000000000000959ad4"
            hex"0000000000000000000000000000000000000000000000000000000000000000"
            hex"0000000000000000000000000000000000000000000000000000000000000000"
            hex"0000000000000000000000000000000000000000000000000000000000000180"
            hex"0000000000000000000000000000000000000000000000000000000000959ad4"
            hex"0000000000000000000000000000000000000000000000000000000000000002"
            hex"1ae92644d4e4223ccd0a7f32eb29db098016de7333082dc3f1598da976d43d00"
            hex"f2cf8f1ade436e3d4d5a9e29d6ef81553106d95adc22d7c51636f5fae4c8d713"
            hex"0000000000000000000000000000000000000000000000000000000000000002"
            hex"0000000000000000000000000000000000000000000000000000000000000000";
    }

    function _lane() internal pure returns (ReactiveLaneConfig memory) {
        return ReactiveLaneConfig({
            destinationChainId: 11155111,
            hook: address(0x1001),
            poolId: bytes32(uint256(1)),
            epoch: 1,
            expectedConfigHash: bytes32(uint256(2)),
            maxRequests: 4
        });
    }
}
