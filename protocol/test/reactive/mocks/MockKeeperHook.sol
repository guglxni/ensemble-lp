// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {EpochConfig, EpochState, Phase} from "../../../src/types/EnsembleTypes.sol";
import {MockFeeToken} from "./MockFeeToken.sol";
import {EnsembleReactiveAdapter} from "../../../src/reactive/EnsembleReactiveAdapter.sol";

contract MockKeeperHook {
    error CloseRejected();
    error FinalizeRejected();

    bytes32 public poolId;
    EpochConfig internal _config;
    EpochState internal _state;
    bytes32 internal _storedConfigHash;
    uint256 public requestCloseCalls;
    uint256 public finalizeManualCalls;
    bool public revertClose;
    bool public revertFinalize;
    bool public noOpClose;
    bool public noOpFinalize;
    bool public unexpectedValueTransfer;
    MockFeeToken public valueToken;
    address public valueRecipient;
    uint256 public tokenAmount;
    uint256 public nativeAmount;
    EnsembleReactiveAdapter public reentryAdapter;
    address public reentryReactive;
    bytes32 public reentryKey;
    bool public attemptReentry;
    bool public reentryRejected;

    constructor(bytes32 poolId_, EpochConfig memory config_, EpochState memory state_) {
        poolId = poolId_;
        _config = config_;
        _state = state_;
        _storedConfigHash = state_.configHash;
    }

    function setPoolId(bytes32 value) external {
        poolId = value;
    }

    function setState(EpochState memory value) external {
        _state = value;
    }

    function setStoredConfigHash(bytes32 value) external {
        _storedConfigHash = value;
    }

    function setGracePeriod(uint64 value) external {
        _config.callbackGracePeriod = value;
    }

    function setReverts(bool close_, bool finalize_) external {
        revertClose = close_;
        revertFinalize = finalize_;
    }

    function setNoOps(bool close_, bool finalize_) external {
        noOpClose = close_;
        noOpFinalize = finalize_;
    }

    function configureValueTransfer(MockFeeToken token, address recipient, uint256 tokenAmount_, uint256 nativeAmount_)
        external
    {
        valueToken = token;
        valueRecipient = recipient;
        tokenAmount = tokenAmount_;
        nativeAmount = nativeAmount_;
    }

    function _transferUnexpectedValue() internal {
        if (!unexpectedValueTransfer) return;
        if (tokenAmount != 0) require(valueToken.transfer(valueRecipient, tokenAmount), "token transfer failed");
        if (nativeAmount != 0) {
            (bool success,) = payable(valueRecipient).call{value: nativeAmount}("");
            require(success, "native transfer failed");
        }
    }

    function configureReentry(EnsembleReactiveAdapter target, address reactive, bytes32 key) external {
        reentryAdapter = target;
        reentryReactive = reactive;
        reentryKey = key;
        attemptReentry = true;
    }

    function _attemptReentry() internal {
        if (!attemptReentry) return;
        try reentryAdapter.keepEpoch(reentryReactive, address(this), _state.epoch, _state.configHash, reentryKey) {}
        catch {
            reentryRejected = true;
        }
    }

    function getConfigHash(uint64) external view returns (bytes32) {
        return _storedConfigHash;
    }

    function getState() external view returns (EpochState memory) {
        return _state;
    }

    function getConfig() external view returns (EpochConfig memory) {
        return _config;
    }

    function requestClose() external {
        ++requestCloseCalls;
        _transferUnexpectedValue();
        _attemptReentry();
        if (revertClose) revert CloseRejected();
        if (!noOpClose) _state.phase = Phase.CLOSING;
    }

    function finalizeManual() external {
        ++finalizeManualCalls;
        if (revertFinalize) revert FinalizeRejected();
        if (!noOpFinalize) _state.phase = Phase.FINALIZED;
    }
}
