// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {stdError} from "forge-std/StdError.sol";
import {EnsembleReactiveAdapter} from "../../src/reactive/EnsembleReactiveAdapter.sol";
import {AdapterLaneConfig, KeepAction, KeepOutcome} from "../../src/reactive/types/ReactiveKeeperTypes.sol";
import {EpochConfig, EpochState, Phase} from "../../src/types/EnsembleTypes.sol";
import {KEEP_EPOCH_SELECTOR} from "../../src/reactive/interfaces/IOmniReactiveMinimal.sol";
import {MockCallbackProxy} from "./mocks/MockCallbackProxy.sol";
import {MockKeeperHook} from "./mocks/MockKeeperHook.sol";
import {MockFeeToken} from "./mocks/MockFeeToken.sol";

contract EnsembleReactiveAdapterTest is Test {
    event EpochKeepApplied(
        bytes32 indexed requestKey,
        address indexed hook,
        uint64 indexed epoch,
        KeepAction action,
        Phase priorPhase,
        Phase resultingPhase,
        bytes32 expectedConfigHash
    );
    event EpochKeepIgnored(
        bytes32 indexed requestKey, address indexed hook, uint64 indexed epoch, KeepOutcome outcome, Phase observedPhase
    );
    uint256 internal constant DESTINATION = 11155111;
    address internal constant REACTIVE = address(0x5001);
    bytes32 internal constant POOL_ID = bytes32(uint256(1));
    uint64 internal constant EPOCH = 1;
    bytes32 internal constant CONFIG_HASH = bytes32(uint256(2));
    bytes32 internal constant KEY = bytes32(uint256(3));

    MockCallbackProxy internal proxy;
    MockKeeperHook internal hook;

    function setUp() public {
        vm.chainId(DESTINATION);
        proxy = new MockCallbackProxy();
        hook = new MockKeeperHook(POOL_ID, _config(), _state(Phase.ACTIVE));
    }

    function test_constructorBindsExactImmutableDomain() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        assertEq(adapter.DESTINATION_CHAIN_ID(), DESTINATION);
        assertEq(adapter.HOOK(), address(hook));
        assertEq(adapter.POOL_ID(), POOL_ID);
        assertEq(adapter.EPOCH(), EPOCH);
        assertEq(adapter.EXPECTED_CONFIG_HASH(), CONFIG_HASH);
        assertEq(adapter._SERVICE_PROVIDER(), address(proxy));
        assertEq(adapter._CALLBACK_SENDER(), REACTIVE);
    }

    function test_constructorRejectsWrongChainAndZeroFields() public {
        AdapterLaneConfig memory lane = _lane();
        vm.chainId(1);
        _expectInvalidAdapter(lane);
        vm.chainId(DESTINATION);
        lane.callbackProxy = address(0);
        _expectInvalidAdapter(lane);
        lane = _lane();
        lane.reactive = address(0);
        _expectInvalidAdapter(lane);
        lane = _lane();
        lane.hook = address(0);
        _expectInvalidAdapter(lane);
        lane = _lane();
        lane.poolId = bytes32(0);
        _expectInvalidAdapter(lane);
        lane = _lane();
        lane.epoch = 0;
        _expectInvalidAdapter(lane);
        lane = _lane();
        lane.expectedConfigHash = bytes32(0);
        _expectInvalidAdapter(lane);
    }

    function test_callbackRequiresExactProxyBeforeHookAccess() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.NotAuthorized.selector, address(this), address(proxy))
        );
        adapter.keepEpoch(REACTIVE, address(0xdead), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));
    }

    function test_directEoaCannotForgeReactive() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.warp(200);
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.NotAuthorized.selector, address(this), address(proxy))
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(uint256(hook.getState().phase), uint256(Phase.ACTIVE));
    }

    function test_callbackRequiresExactInjectedReactive() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.warp(200);
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.CallbackNotAuthorized.selector, address(0xbad), REACTIVE)
        );
        adapter.keepEpoch(address(0xbad), address(hook), EPOCH, CONFIG_HASH, KEY);
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(hook.finalizeManualCalls(), 0);
    }

    function test_callbackRejectsEveryDomainMismatch() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.HookMismatch.selector, address(hook), address(0xdead))
        );
        adapter.keepEpoch(REACTIVE, address(0xdead), EPOCH, CONFIG_HASH, KEY);

        hook.setPoolId(bytes32(uint256(9)));
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.PoolMismatch.selector, POOL_ID, bytes32(uint256(9)))
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        hook.setPoolId(POOL_ID);

        vm.prank(address(proxy));
        vm.expectRevert(abi.encodeWithSelector(EnsembleReactiveAdapter.EpochMismatch.selector, EPOCH, uint64(2)));
        adapter.keepEpoch(REACTIVE, address(hook), 2, CONFIG_HASH, KEY);

        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.ConfigMismatch.selector, CONFIG_HASH, bytes32(uint256(9)))
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, bytes32(uint256(9)), KEY);

        hook.setStoredConfigHash(bytes32(uint256(9)));
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.ConfigMismatch.selector, CONFIG_HASH, bytes32(uint256(9)))
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        hook.setStoredConfigHash(CONFIG_HASH);

        EpochState memory wrongState = _state(Phase.ACTIVE);
        wrongState.configHash = bytes32(uint256(9));
        hook.setState(wrongState);
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.ConfigMismatch.selector, CONFIG_HASH, bytes32(uint256(9)))
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);

        wrongState.configHash = CONFIG_HASH;
        wrongState.epoch = 2;
        hook.setState(wrongState);
        vm.prank(address(proxy));
        vm.expectRevert(abi.encodeWithSelector(EnsembleReactiveAdapter.EpochMismatch.selector, EPOCH, uint64(2)));
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));
    }

    function test_zeroRequestKeyReverts() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.prank(address(proxy));
        vm.expectRevert(EnsembleReactiveAdapter.ZeroRequestKey.selector);
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, bytes32(0));
    }

    function test_nonActionablePhasesAndEarlyCallsDoNotConsume() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        Phase[3] memory phases = [Phase.IDLE, Phase.COMMIT, Phase.REVEAL];
        for (uint256 i; i < phases.length; ++i) {
            hook.setState(_state(phases[i]));
            _expectIgnored(adapter, KEY, KeepOutcome.PHASE_NOT_ACTIONABLE, phases[i]);
            _keep(adapter, KEY);
            assertFalse(adapter.consumed(KEY));
        }

        hook.setState(_state(Phase.ACTIVE));
        vm.warp(199);
        _expectIgnored(adapter, KEY, KeepOutcome.NOT_DUE, Phase.ACTIVE);
        _keep(adapter, KEY);
        assertFalse(adapter.consumed(KEY));

        hook.setState(_state(Phase.CLOSING));
        vm.warp(229);
        _expectIgnored(adapter, KEY, KeepOutcome.NOT_DUE, Phase.CLOSING);
        _keep(adapter, KEY);
        assertFalse(adapter.consumed(KEY));
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(hook.finalizeManualCalls(), 0);
    }

    function test_dueActiveClosesAndConsumesAtomically() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.warp(200);
        vm.expectEmit(true, true, true, true, address(adapter));
        emit EpochKeepApplied(
            KEY, address(hook), EPOCH, KeepAction.REQUEST_CLOSE, Phase.ACTIVE, Phase.CLOSING, CONFIG_HASH
        );
        _keep(adapter, KEY);
        assertTrue(adapter.consumed(KEY));
        assertEq(hook.requestCloseCalls(), 1);
        assertEq(hook.finalizeManualCalls(), 0);
        assertEq(uint256(hook.getState().phase), uint256(Phase.CLOSING));

        _expectIgnored(adapter, KEY, KeepOutcome.DUPLICATE, Phase.CLOSING);
        _keep(adapter, KEY);
        assertEq(hook.requestCloseCalls(), 1);
    }

    function test_dueClosingRequiresCompleteObservationThenFinalizes() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        EpochState memory closing = _state(Phase.CLOSING);
        closing.lastObservedAt = 199;
        hook.setState(closing);
        vm.warp(230);
        vm.prank(address(proxy));
        vm.expectRevert(abi.encodeWithSelector(EnsembleReactiveAdapter.ObservationIncomplete.selector, 200, 199));
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));
        assertEq(hook.finalizeManualCalls(), 0);

        closing.lastObservedAt = 200;
        hook.setState(closing);
        vm.expectEmit(true, true, true, true, address(adapter));
        emit EpochKeepApplied(
            KEY, address(hook), EPOCH, KeepAction.FINALIZE_MANUAL, Phase.CLOSING, Phase.FINALIZED, CONFIG_HASH
        );
        _keep(adapter, KEY);
        assertTrue(adapter.consumed(KEY));
        assertEq(hook.finalizeManualCalls(), 1);
        assertEq(uint256(hook.getState().phase), uint256(Phase.FINALIZED));
    }

    function test_finalizedNoOpConsumesAndExactDuplicateIsIgnored() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        hook.setState(_state(Phase.FINALIZED));
        _expectIgnored(adapter, KEY, KeepOutcome.ALREADY_SATISFIED, Phase.FINALIZED);
        _keep(adapter, KEY);
        assertTrue(adapter.consumed(KEY));
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(hook.finalizeManualCalls(), 0);

        _expectIgnored(adapter, KEY, KeepOutcome.DUPLICATE, Phase.FINALIZED);
        _keep(adapter, KEY);
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(hook.finalizeManualCalls(), 0);
    }

    function test_postTransitionMismatchAndHookRevertRollBackConsumption() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        hook.setNoOps(true, false);
        vm.warp(200);
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.PostTransitionMismatch.selector, Phase.CLOSING, Phase.ACTIVE)
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));

        hook.setNoOps(false, true);
        hook.setState(_state(Phase.CLOSING));
        vm.warp(230);
        vm.prank(address(proxy));
        vm.expectRevert(
            abi.encodeWithSelector(
                EnsembleReactiveAdapter.PostTransitionMismatch.selector, Phase.FINALIZED, Phase.CLOSING
            )
        );
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));

        hook.setState(_state(Phase.ACTIVE));
        vm.warp(200);
        hook.setNoOps(false, false);
        hook.setReverts(true, false);
        vm.recordLogs();
        vm.prank(address(proxy));
        vm.expectRevert(MockKeeperHook.CloseRejected.selector);
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));
        assertEq(vm.getRecordedLogs().length, 0);
    }

    function test_distinctKeysAndManualRacesCannotRepeatTransitions() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.warp(200);
        hook.requestClose();
        _expectIgnored(adapter, KEY, KeepOutcome.NOT_DUE, Phase.CLOSING);
        _keep(adapter, KEY);
        assertEq(hook.requestCloseCalls(), 1);

        vm.warp(230);
        _keep(adapter, KEY);
        assertEq(hook.finalizeManualCalls(), 1);
        _expectIgnored(adapter, bytes32(uint256(4)), KeepOutcome.ALREADY_SATISFIED, Phase.FINALIZED);
        _keep(adapter, bytes32(uint256(4)));
        assertEq(hook.finalizeManualCalls(), 1);

        _expectIgnored(adapter, KEY, KeepOutcome.DUPLICATE, Phase.FINALIZED);
        _keep(adapter, KEY);
        assertEq(hook.requestCloseCalls(), 1);
        assertEq(hook.finalizeManualCalls(), 1);
    }

    function test_finalizeDeadlineOverflowRevertsWithoutConsumption() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        EpochState memory closing = _state(Phase.CLOSING);
        closing.observationEndsAt = type(uint64).max;
        closing.lastObservedAt = type(uint64).max;
        hook.setState(closing);
        hook.setGracePeriod(1);
        vm.warp(type(uint64).max);
        vm.prank(address(proxy));
        vm.expectRevert(stdError.arithmeticError);
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        assertFalse(adapter.consumed(KEY));
        assertEq(hook.finalizeManualCalls(), 0);
    }

    function test_outOfGasHookCallLeavesNoAppliedState() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.warp(200);
        bytes memory callData =
            abi.encodeWithSelector(KEEP_EPOCH_SELECTOR, REACTIVE, address(hook), EPOCH, CONFIG_HASH, KEY);
        vm.prank(address(proxy));
        (bool success,) = address(adapter).call{gas: 30000}(callData);
        assertFalse(success);
        assertFalse(adapter.consumed(KEY));
        assertEq(hook.requestCloseCalls(), 0);
        assertEq(uint256(hook.getState().phase), uint256(Phase.ACTIVE));
    }

    function test_adapterPayAndCoverDebtUseOnlyCallbackProxy() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter{value: 3 ether}(_lane());
        vm.expectRevert(
            abi.encodeWithSelector(EnsembleReactiveAdapter.NotAuthorized.selector, address(this), address(proxy))
        );
        adapter.pay(1 ether);

        vm.prank(address(proxy));
        adapter.pay(1 ether);
        assertEq(address(proxy).balance, 1 ether);

        proxy.setDebt(address(adapter), 1 ether);
        vm.prank(address(0xbeef));
        adapter.coverDebt();
        assertEq(address(proxy).balance, 2 ether);
        assertEq(address(adapter).balance, 1 ether);
    }

    function test_adapterPaymentFailuresRevert() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.prank(address(proxy));
        vm.expectRevert(abi.encodeWithSelector(EnsembleReactiveAdapter.InsufficientFunds.selector, 1 ether, 0));
        adapter.pay(1 ether);

        vm.deal(address(adapter), 1 ether);
        proxy.setRejectPayments(true);
        vm.prank(address(proxy));
        vm.expectRevert(EnsembleReactiveAdapter.TransferFailed.selector);
        adapter.pay(1 ether);

        proxy.setDebt(address(adapter), 2 ether);
        vm.expectRevert(abi.encodeWithSelector(EnsembleReactiveAdapter.InsufficientFunds.selector, 2 ether, 1 ether));
        adapter.coverDebt();
    }

    function test_maliciousHookReentryIsRejected() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        bytes32 otherKey = bytes32(uint256(4));
        hook.configureReentry(adapter, REACTIVE, otherKey);
        vm.warp(200);
        _keep(adapter, KEY);

        assertTrue(hook.reentryRejected());
        assertTrue(adapter.consumed(KEY));
        assertFalse(adapter.consumed(otherKey));
        assertEq(hook.requestCloseCalls(), 1);
        assertEq(hook.finalizeManualCalls(), 0);
        assertEq(uint256(hook.getState().phase), uint256(Phase.CLOSING));
    }

    function test_callbackConservesTokenAndNativeValue() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter{value: 7 ether}(_lane());
        MockFeeToken token = new MockFeeToken();
        address recipient = address(0x6666);
        token.mint(address(hook), 100);
        token.mint(address(adapter), 50);
        token.mint(recipient, 5);
        vm.deal(address(hook), 3 ether);
        hook.configureValueTransfer(token, recipient, 1, 1 ether);
        bytes32 before = keccak256(
            abi.encode(
                token.balanceOf(address(hook)),
                token.balanceOf(address(adapter)),
                token.balanceOf(recipient),
                address(hook).balance,
                address(adapter).balance,
                recipient.balance
            )
        );

        vm.warp(200);
        _keep(adapter, KEY);

        bytes32 afterSnapshot = keccak256(
            abi.encode(
                token.balanceOf(address(hook)),
                token.balanceOf(address(adapter)),
                token.balanceOf(recipient),
                address(hook).balance,
                address(adapter).balance,
                recipient.balance
            )
        );
        assertEq(afterSnapshot, before, "unexpected value transfer");
    }

    function test_adapterNoOpGasMeasurements() public {
        EnsembleReactiveAdapter adapter = new EnsembleReactiveAdapter(_lane());
        vm.warp(199);
        uint256 gasBefore = gasleft();
        _keep(adapter, KEY);
        emit log_named_uint("ADAPTER_NOT_DUE_GAS", gasBefore - gasleft());

        hook.setState(_state(Phase.FINALIZED));
        gasBefore = gasleft();
        _keep(adapter, KEY);
        emit log_named_uint("ADAPTER_ALREADY_SATISFIED_GAS", gasBefore - gasleft());
        gasBefore = gasleft();
        _keep(adapter, KEY);
        emit log_named_uint("ADAPTER_DUPLICATE_GAS", gasBefore - gasleft());
    }

    function _keep(EnsembleReactiveAdapter adapter, bytes32 key) internal {
        vm.prank(address(proxy));
        adapter.keepEpoch(REACTIVE, address(hook), EPOCH, CONFIG_HASH, key);
    }

    function _expectIgnored(EnsembleReactiveAdapter adapter, bytes32 key, KeepOutcome outcome, Phase phase) internal {
        vm.expectEmit(true, true, true, true, address(adapter));
        emit EpochKeepIgnored(key, address(hook), EPOCH, outcome, phase);
    }

    function _expectInvalidAdapter(AdapterLaneConfig memory lane) internal {
        vm.expectRevert(EnsembleReactiveAdapter.InvalidAdapterConfig.selector);
        new EnsembleReactiveAdapter(lane);
    }

    function _lane() internal view returns (AdapterLaneConfig memory) {
        return AdapterLaneConfig({
            destinationChainId: DESTINATION,
            callbackProxy: address(proxy),
            reactive: REACTIVE,
            hook: address(hook),
            poolId: POOL_ID,
            epoch: EPOCH,
            expectedConfigHash: CONFIG_HASH
        });
    }

    function _config() internal pure returns (EpochConfig memory config) {
        config.callbackGracePeriod = 30;
    }

    function _state(Phase phase) internal pure returns (EpochState memory state) {
        state.phase = phase;
        state.epoch = EPOCH;
        state.observationInitialized = true;
        state.observationStartedAt = 100;
        state.observationEndsAt = 200;
        state.lastObservedAt = 200;
        state.configHash = CONFIG_HASH;
    }
}
