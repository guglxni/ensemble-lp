// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {console} from "forge-std/console.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {Hooks} from "v4-core/src/libraries/Hooks.sol";
import {TickMath} from "v4-core/src/libraries/TickMath.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {DirectPositionRegistry} from "../src/libraries/DirectPositionRegistry.sol";
import {EnsembleOpenActivator} from "../src/open/EnsembleOpenActivator.sol";
import {EnsembleOpenHook} from "../src/open/EnsembleOpenHook.sol";
import {EnsembleOpenScoring} from "../src/open/EnsembleOpenScoring.sol";
import {EpochConfig, EpochState} from "../src/types/EnsembleTypes.sol";

/// @notice Staged open-roster deployment. Each function is one broadcast so the runner can wait on real timestamps.
contract DeployOpenRoster is Script {
    uint24 internal constant FEE = 3000;
    int24 internal constant TICK_SPACING = 60;
    int24 internal constant HALF_WIDTH = 120;
    int24 internal constant OPENING_TICK = -120;
    address internal constant ALICE = 0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC;
    address internal constant BOB = 0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F;
    bytes32 internal constant SALT_OWNER = bytes32(uint256(0xA11CE));
    bytes32 internal constant SALT_ALICE = bytes32(uint256(0xB0B));
    bytes32 internal constant SALT_BOB = bytes32(uint256(0xC0C));

    function deployTokenA() external {
        vm.startBroadcast(_owner());
        MockERC20 token = new MockERC20("Ensemble Open Alpha", "eALPHA", 18);
        vm.stopBroadcast();
        console.log("LIVE_TOKEN_A", address(token));
    }

    function deployTokenB() external {
        vm.startBroadcast(_owner());
        MockERC20 token = new MockERC20("Ensemble Open Beta", "eBETA", 18);
        vm.stopBroadcast();
        console.log("LIVE_TOKEN_B", address(token));
    }

    function deployScoring() external {
        vm.startBroadcast(_owner());
        EnsembleOpenScoring scoring = new EnsembleOpenScoring();
        vm.stopBroadcast();
        console.log("LIVE_SCORING", address(scoring));
    }

    function deployActivator() external {
        vm.startBroadcast(_owner());
        EnsembleOpenActivator activator = new EnsembleOpenActivator(IPoolManager(_manager()), _owner());
        vm.stopBroadcast();
        console.log("LIVE_ACTIVATOR", address(activator));
    }

    function logHookInitCode() external view {
        (
            IPoolManager manager,
            address router,
            EnsembleOpenScoring scoring,
            Currency currency0,
            Currency currency1,
            uint24 fee,
            int24 tickSpacing,
            address owner
        ) = _hookArgs();
        bytes memory initCode = abi.encodePacked(
            type(EnsembleOpenHook).creationCode,
            abi.encode(manager, router, scoring, currency0, currency1, fee, tickSpacing, owner)
        );
        console.log("LIVE_HOOK_INITCODE");
        console.logBytes(initCode);
    }

    function deployHook() external {
        bytes32 salt = vm.envBytes32("LIVE_HOOK_SALT");
        address predicted = vm.envAddress("LIVE_HOOK_PREDICTED");
        (
            IPoolManager manager,
            address router,
            EnsembleOpenScoring scoring,
            Currency currency0,
            Currency currency1,
            uint24 fee,
            int24 tickSpacing,
            address owner
        ) = _hookArgs();
        vm.startBroadcast(owner);
        EnsembleOpenHook hook =
            new EnsembleOpenHook{salt: salt}(manager, router, scoring, currency0, currency1, fee, tickSpacing, owner);
        vm.stopBroadcast();
        require(address(hook) == predicted, "CREATE2 prediction mismatch");
        require(uint160(address(hook)) & Hooks.ALL_HOOK_MASK == Hooks.AFTER_SWAP_FLAG, "hook flags");
        console.log("LIVE_HOOK", address(hook));
        console.log("LIVE_POOL_ID");
        console.logBytes32(hook.poolId());
    }

    function setHook() external {
        EnsembleOpenActivator activator = EnsembleOpenActivator(vm.envAddress("LIVE_ACTIVATOR"));
        vm.startBroadcast(_owner());
        activator.setHook(vm.envAddress("LIVE_HOOK"));
        vm.stopBroadcast();
    }

    function initializePool() external {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        int24 tick = hook.initializePool(TickMath.getSqrtPriceAtTick(OPENING_TICK));
        vm.stopBroadcast();
        require(tick == OPENING_TICK, "opening tick");
    }

    function openRehearsal() external {
        uint64 now_ = uint64(block.timestamp);
        uint64 commit = uint64(vm.envUint("LIVE_COMMIT_SECONDS"));
        uint64 reveal = uint64(vm.envUint("LIVE_REVEAL_SECONDS"));
        uint64 gap = uint64(vm.envUint("LIVE_ACTIVATION_GAP"));
        uint64 tail = uint64(vm.envUint("LIVE_CLOSE_TAIL"));
        EpochConfig memory config = _geometry();
        config.commitDuration = commit;
        config.revealDuration = reveal;
        config.observationDuration = uint64(vm.envUint("LIVE_OBSERVATION_SECONDS"));
        config.callbackGracePeriod = uint64(vm.envUint("LIVE_GRACE_SECONDS"));
        config.activationDeadline = now_ + commit + reveal + gap;
        config.fixedCloseCap = config.activationDeadline + tail;
        _open(config);
    }

    function openJudge() external {
        uint64 now_ = uint64(block.timestamp);
        uint64 commitDeadline = uint64(vm.envUint("LIVE_COMMIT_DEADLINE"));
        uint64 revealDeadline = uint64(vm.envUint("LIVE_REVEAL_DEADLINE"));
        require(commitDeadline > now_ && revealDeadline > commitDeadline, "judge windows");
        EpochConfig memory config = _geometry();
        config.commitDuration = commitDeadline - now_;
        config.revealDuration = revealDeadline - commitDeadline;
        config.activationDeadline = uint64(vm.envUint("LIVE_ACTIVATION_DEADLINE"));
        config.fixedCloseCap = uint64(vm.envUint("LIVE_CLOSE_CAP"));
        config.observationDuration = uint64(vm.envUint("LIVE_OBSERVATION_SECONDS"));
        config.callbackGracePeriod = uint64(vm.envUint("LIVE_GRACE_SECONDS"));
        _open(config);
    }

    function commitDeployer() external {
        _commit(_owner(), _qOwner(), SALT_OWNER);
    }

    function commitAlice() external {
        _commit(ALICE, _qAlice(), SALT_ALICE);
    }

    function commitBob() external {
        _commit(BOB, _qBob(), SALT_BOB);
    }

    function beginReveal() external {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.beginReveal();
        vm.stopBroadcast();
    }

    function revealDeployer() external {
        _reveal(_owner(), _qOwner(), SALT_OWNER);
    }

    function revealAlice() external {
        _reveal(ALICE, _qAlice(), SALT_ALICE);
    }

    function revealBob() external {
        _reveal(BOB, _qBob(), SALT_BOB);
    }

    function lockCohort() external {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.lockCohort();
        vm.stopBroadcast();
    }

    function expireAllocation() external {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.expireAllocation();
        vm.stopBroadcast();
    }

    function resetEpoch() external {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(_owner());
        hook.resetEpoch();
        vm.stopBroadcast();
    }

    function _open(EpochConfig memory config) internal {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        bytes32 gridHash =
            DirectPositionRegistry.centerGridHash(block.chainid, hook.poolId(), OPENING_TICK, TICK_SPACING, HALF_WIDTH);
        vm.startBroadcast(_owner());
        hook.openEpoch(config, OPENING_TICK, gridHash);
        vm.stopBroadcast();
        EpochState memory state = hook.getState();
        console.log("LIVE_EPOCH", state.epoch);
        console.log("LIVE_OPENED_AT", state.openedAt);
        console.log("LIVE_COMMIT_DEADLINE", state.commitDeadline);
        console.log("LIVE_REVEAL_DEADLINE", state.revealDeadline);
        console.log("LIVE_ACTIVATION_DEADLINE", state.activationDeadline);
        console.log("LIVE_CLOSE_CAP", state.fixedCloseCap);
        console.log("LIVE_CONFIG_HASH");
        console.logBytes32(state.configHash);
        console.log("LIVE_ROSTER_HASH");
        console.logBytes32(state.rosterHash);
    }

    function _commit(address who, uint256[5] memory q, bytes32 salt) internal {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        EpochState memory state = hook.getState();
        bytes32 commitment = hook.forecastCommitment(
            state.epoch, state.openingReferenceTick, state.gridHash, state.rosterHash, who, q, salt
        );
        vm.startBroadcast(who);
        hook.commit(commitment);
        vm.stopBroadcast();
    }

    function _reveal(address who, uint256[5] memory q, bytes32 salt) internal {
        EnsembleOpenHook hook = EnsembleOpenHook(vm.envAddress("LIVE_HOOK"));
        vm.startBroadcast(who);
        hook.reveal(q, salt);
        vm.stopBroadcast();
    }

    function _geometry() internal pure returns (EpochConfig memory config) {
        config.tickSpacing = TICK_SPACING;
        config.centralHalfWidth = HALF_WIDTH;
        config.passiveAnchorWad = 0;
        config.tickSecondsPackingSafety = 1;
    }

    function _hookArgs()
        internal
        view
        returns (
            IPoolManager manager,
            address router,
            EnsembleOpenScoring scoring,
            Currency currency0,
            Currency currency1,
            uint24 fee,
            int24 tickSpacing,
            address owner
        )
    {
        manager = IPoolManager(_manager());
        router = vm.envAddress("LIVE_ACTIVATOR");
        scoring = EnsembleOpenScoring(vm.envAddress("LIVE_SCORING"));
        currency0 = Currency.wrap(vm.envAddress("LIVE_TOKEN0"));
        currency1 = Currency.wrap(vm.envAddress("LIVE_TOKEN1"));
        fee = FEE;
        tickSpacing = TICK_SPACING;
        owner = _owner();
    }

    function _owner() internal view returns (address) {
        return vm.envAddress("LIVE_OWNER");
    }

    function _manager() internal view returns (address) {
        return vm.envAddress("LIVE_MANAGER");
    }

    function _qOwner() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _qAlice() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _qBob() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
    }
}
