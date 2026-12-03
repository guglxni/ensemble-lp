// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

// Open-roster limits and the cohort hash domain. v1 types stay untouched.
uint256 constant MAX_COHORT = 32;

// 30 days. A judge epoch opened on 2026-12-04 still reaches Demo Day.
uint64 constant MAX_COMMIT_DURATION = 30 days;

// 30 days.
uint64 constant MAX_REVEAL_DURATION = 30 days;

// 30 days.
uint64 constant MAX_OBSERVATION_DURATION = 30 days;

// 7 days.
uint64 constant MAX_CALLBACK_GRACE = 7 days;

// Domain for the per-epoch roster hash substituted into the v1 commitment preimage.
bytes32 constant OPEN_ROSTER_DOMAIN = keccak256("ENSEMBLELP_OPEN_ROSTER_V1");

/// @notice Why the locked cohort produced the stored aggregate.
enum OpenAggregateReason {
    NONE,
    NO_APPLIED_FORECAST,
    SINGLE_VALID,
    COHORT_VALID
}

struct OpenPolicy {
    uint256[5] aggregateQWad;
    bytes32 gridHash;
    bytes32 rosterHash;
    bytes32 predictorScoreSetHash;
    bytes32 allocationHash;
    uint8 validCount;
    OpenAggregateReason reason;
}

struct OpenEpochScore {
    bool available;
    uint256[5] yWad;
    bytes32 rosterHash;
    bytes32 scoreSetHash;
    uint8 validCount;
}

struct ForecasterScore {
    bool available;
    int256 score;
    uint256 oldWeight;
    uint256 newWeight;
}
