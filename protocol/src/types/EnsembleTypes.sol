// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {PoolKey} from "v4-core/src/types/PoolKey.sol";

// Number of ordered forecast bins: far-below, below, center, above, far-above.
uint256 constant K = 5;

// Fixed-point unit used by probabilities and weights.
uint256 constant WAD = 1e18;

// Minimum probability mass allowed in each forecast bin.
uint256 constant Q_MIN_WAD = 1e12;

// Domain separator for EnsembleLP occupancy forecast commitments.
bytes32 constant FORECAST_DOMAIN = keccak256("ENSEMBLELP_OCCUPANCY_V1");

// Domain separator for deterministic direct-core position salts.
bytes32 constant POSITION_DOMAIN = keccak256(abi.encode("ensemblelp.v0.position"));

// Domain separator for finalized predictor scores and persistent influence transitions.
bytes32 constant SCORE_SET_DOMAIN = keccak256("ENSEMBLELP_PREDICTOR_SCORE_SET_V1");

struct CuratorScoreRecord {
    bool available;
    int256 score;
    uint256 oldWeight;
    uint256 newWeight;
}

struct EpochScoreRecord {
    bool available;
    uint256[5] yWad;
    bytes32 priorRosterHash;
    bytes32 scoreSetHash;
}

struct PlannedPosition {
    bytes32 salt;
    int24 lower;
    int24 upper;
    uint128 liquidity;
}

struct DirectPositionReceipt {
    int128 delta0;
    int128 delta1;
    int128 fees0;
    int128 fees1;
    uint256 settled0;
    uint256 settled1;
    uint256 taken0;
    uint256 taken1;
    uint128 liquidityAfter;
}

enum DirectPositionAction {
    APPLY,
    REMOVE,
    INCREASE,
    REDUCE
}

struct DirectPositionOperation {
    DirectPositionAction action;
    PoolKey key;
    bytes32 poolId;
    uint64 epoch;
    bytes32 gridHash;
    bytes32 rosterHash;
    bytes32 policyDigest;
    PlannedPosition position;
    uint256 token0Limit;
    uint256 token1Limit;
    address recipient;
}

enum Phase {
    IDLE,
    COMMIT,
    REVEAL,
    ACTIVE,
    CLOSING,
    FINALIZED
}

enum FinalizeReason {
    NONE,
    NO_APPLIED_FORECAST,
    OBSERVATION_COMPLETE
}

enum AggregateReason {
    NONE,
    NO_APPLIED_FORECAST,
    SINGLE_VALID,
    TWO_VALID
}

struct EpochConfig {
    uint64 commitDuration;
    uint64 revealDuration;
    uint64 observationDuration;
    uint64 activationDeadline;
    uint64 fixedCloseCap;
    uint64 callbackGracePeriod;
    int24 tickSpacing;
    int24 centralHalfWidth;
    uint256 passiveAnchorWad;
    uint16 tickSecondsPackingSafety;
}

struct Forecast {
    bytes32 commitment;
    uint256[5] qWad;
    bool revealed;
    bool valid;
    bool scored;
}

struct PolicyRecord {
    uint256[5] aggregateQWad;
    bytes32 gridHash;
    bytes32 rosterHash;
    bytes32 predictorScoreSetHash;
    bytes32 allocationHash;
    AggregateReason reason;
}

struct EpochState {
    Phase phase;
    uint64 epoch;
    uint64 generation;
    int24 openingReferenceTick;
    uint64 openedAt;
    uint64 commitDeadline;
    uint64 revealDeadline;
    uint64 activationDeadline;
    uint64 fixedCloseCap;
    bool observationInitialized;
    uint64 observationStartedAt;
    int24 startingTick;
    bytes32 activePositionSetHash;
    uint64 observationEndsAt;
    bytes32 gridHash;
    bytes32 rosterHash;
    bytes32 allocationHash;
    bytes32 configHash;
    bytes32 policyDigest;
    uint64 lastObservedAt;
    int24 lastTick;
    uint64 observationSwapCount;
    uint64[5] elapsedSeconds;
    bool validCohortLocked;
    FinalizeReason finalizeReason;
}

struct AllocationContext {
    uint256 chainId;
    bytes32 poolId;
    uint64 epoch;
    bytes32 gridHash;
    address router;
    int24 openingTick;
    EpochConfig config;
    uint160 sqrtPriceX96;
    uint8 token0Decimals;
    uint8 token1Decimals;
}

struct AllocationRequest {
    uint256[5] qWad;
    uint256 available0;
    uint256 available1;
    uint256 reserved0;
    uint256 reserved1;
    uint256 mark0;
    uint256 mark1;
    uint8 markDecimals;
    uint8 quoteDecimals;
    uint64 markTimestamp;
    uint64 maxMarkAge;
    bytes32 sourceIdentity;
}

struct AllocationLeg {
    PlannedPosition position;
    uint128 probeLiquidity;
    uint256 amount0;
    uint256 amount1;
    uint256 quoteValue;
}

struct AllocationPlan {
    AllocationLeg[5] legs;
    uint256 lambdaWad;
    uint256 totalAmount0;
    uint256 totalAmount1;
    uint256 quoteBudget;
    uint256 quoteSpend;
    uint256 quoteResidual;
    uint256 token0Residual;
    uint256 token1Residual;
    uint160 sqrtPriceX96;
    int24 applicationTick;
    uint256 reserved0;
    uint256 reserved1;
    bytes32 sourceIdentity;
}
