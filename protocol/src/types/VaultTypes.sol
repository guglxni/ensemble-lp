// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitReceipt, ExitInventoryKind} from "./DirectExitTypes.sol";
import {PlannedPosition} from "./EnsembleTypes.sol";

bytes32 constant VAULT_INCEPTION_DOMAIN = keccak256("ENSEMBLELP_VAULT_INCEPTION_V1");

struct CommonMark {
    uint256 mark0;
    uint256 mark1;
    uint8 markDecimals;
    uint8 quoteDecimals;
    bytes32 sourceIdentity;
    uint64 observedAt;
    uint64 maxAge;
}

struct DepositEvidence {
    uint256 actualNav;
    uint256 actualNavPerShare;
    uint256 benchmarkNav;
    uint256 benchmarkNavPerShare;
    uint256 flowQuote;
    uint256 actualMint;
    uint256 syntheticMint;
    uint256 actualRemainder;
    uint256 syntheticRemainder;
    uint256 actualSupplyBefore;
    uint256 benchmarkSupplyBefore;
    bytes32 sourceIdentity;
    uint64 observedAt;
    uint64 maxAge;
    uint64 generation;
    bytes32 inceptionHash;
}

struct DepositReceipt {
    uint256 amount0;
    uint256 amount1;
    uint256 actualMint;
    uint256 syntheticMint;
    uint256 actualSupplyAfter;
    uint256 benchmarkSupplyAfter;
    uint64 generation;
    bytes32 inceptionHash;
    DepositEvidence evidence;
}

struct InceptionRecord {
    uint64 generation;
    uint64 observedAt;
    bytes32 inceptionHash;
    uint256 openingQuote;
    uint256 openingShares;
    uint256 openingActualNavPerShare;
    uint256 openingBenchmarkNavPerShare;
}

struct InventorySnapshot {
    uint256 cash0;
    uint256 cash1;
    uint256 passiveBasket0;
    uint256 passiveBasket1;
    uint256 benchmarkShares;
    uint256 actualRemainderTotal;
    uint256 syntheticRemainderTotal;
    uint64 generation;
    bytes32 inceptionHash;
    bool comparatorAvailable;
}

struct VaultExitRequest {
    address shareOwner;
    uint256 sharesBurned;
    uint256 expectedTotalSupply;
    uint64 expectedNonce;
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    PlannedPosition[] positions;
    bytes32 expectedInventoryHash;
    bytes32 expectedSupportHash;
    address recipient;
    uint256 minToken0Out;
    uint256 minToken1Out;
    bool updateComparator;
    CommonMark comparatorMark;
}

enum ComparatorEvaluationStatus {
    NOT_REQUESTED,
    UNAVAILABLE,
    EVALUATED
}

enum ComparatorQuarantineReason {
    NONE,
    NOT_REQUESTED,
    UNAVAILABLE,
    ZERO_SYNTHETIC_BURN,
    NONZERO_SYNTHETIC_WITHDRAWAL_REMAINDER,
    EVALUATED_REJECTED,
    EXACT_PROPORTIONAL_APPLIED,
    EXACT_CLOSURE
}

struct ComparatorExitEvidence {
    ComparatorEvaluationStatus evaluationStatus;
    bool transitionApplied;
    CommonMark mark;
    uint256 actualEntitlementQuote;
    uint256 actualWithdrawalQuote;
    uint256 actualWithdrawalResidue;
    uint256 syntheticBurn;
    uint256 syntheticWithdrawalRemainder;
}

struct VaultExitReceipt {
    DirectExitReceipt technical;
    uint256 actualSupplyAfter;
    uint256 benchmarkSupplyAfter;
    uint64 generation;
    bytes32 inceptionHash;
    bool comparatorAvailable;
    ComparatorExitEvidence comparatorEvidence;
    bool comparatorClosureExact;
}

struct VaultExitEventData {
    bytes32 operationDigest;
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    uint256 sharesBurned;
    uint256 totalSharesBefore;
    uint256 payout0;
    uint256 payout1;
    uint256 routerResidual0;
    uint256 routerResidual1;
    uint256 actualSupplyAfter;
    uint256 benchmarkSupplyAfter;
    bytes32 inventoryHashBefore;
    bytes32 inventoryHashAfter;
    bytes32 supportHashBefore;
    bytes32 supportHashAfter;
    uint64 supportVersionAfter;
    uint64 generation;
    bytes32 inceptionHash;
    ComparatorExitEvidence comparatorEvidence;
    bool comparatorClosureExact;
    bool comparatorAvailable;
}

struct ComparatorSnapshot {
    uint256 passiveBasket0;
    uint256 passiveBasket1;
    uint256 benchmarkShares;
    uint256 actualRemainderTotal;
    uint256 syntheticRemainderTotal;
    uint64 generation;
    bytes32 inceptionHash;
    bool available;
}

struct ComparatorRetirementRecord {
    bytes32 operationDigest;
    uint64 generation;
    bytes32 inceptionHash;
    ComparatorSnapshot before;
    ComparatorSnapshot afterAttempt;
    bool updateRequested;
    ComparatorExitEvidence withdrawalEvidence;
    bool exactClosure;
}

