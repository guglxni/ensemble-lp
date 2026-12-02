// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {EpochConfig, EpochState, Phase} from "../../types/EnsembleTypes.sol";

struct ReactiveLaneConfig {
    uint256 destinationChainId;
    address hook;
    bytes32 poolId;
    uint64 epoch;
    bytes32 expectedConfigHash;
    uint32 maxRequests;
}

struct AdapterLaneConfig {
    uint256 destinationChainId;
    address callbackProxy;
    address reactive;
    address hook;
    bytes32 poolId;
    uint64 epoch;
    bytes32 expectedConfigHash;
}

enum KeepAction {
    NONE,
    REQUEST_CLOSE,
    FINALIZE_MANUAL
}

enum KeepOutcome {
    DUPLICATE,
    NOT_DUE,
    PHASE_NOT_ACTIONABLE,
    ALREADY_SATISFIED
}
