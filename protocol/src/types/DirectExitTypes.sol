// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {PlannedPosition} from "./EnsembleTypes.sol";

bytes32 constant DIRECT_EXIT_DOMAIN = keccak256("ENSEMBLELP_DIRECT_EXIT_V1");
bytes32 constant DIRECT_EXIT_SUPPORT_DOMAIN = keccak256("ENSEMBLELP_DIRECT_EXIT_SUPPORT_V1");

enum ExitInventoryKind {
    NONE,
    CENTER,
    FIVE_RANGE
}

struct ExitClaimDescriptor {
    bytes32 id;
    address source;
    uint8 tokenIndex;
    uint256 expectedAmount;
}

struct ExitObligationDescriptor {
    bytes32 id;
    address recipient;
    uint8 tokenIndex;
    uint256 amount;
}

struct DirectExitRequest {
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    PlannedPosition[] positions;
    uint256 sharesBurned;
    uint256 totalSharesBefore;
    uint64 nonce;
    uint64 supportVersion;
    address shareOwner;
    address initiator;
    address recipient;
    uint256 minToken0Out;
    uint256 minToken1Out;
    bytes32 expectedInventoryHash;
    bytes32 expectedSupportHash;
    ExitClaimDescriptor[] claims;
    ExitObligationDescriptor[] obligations;
}

struct DirectExitOperation {
    bytes32 domain;
    address router;
    address vault;
    PoolKey key;
    bytes32 poolId;
    DirectExitRequest request;
    uint256 preExitFreeCash0;
    uint256 preExitFreeCash1;
}

struct DirectExitLegReceipt {
    PlannedPosition position;
    uint128 liquidityBefore;
    uint128 liquidityBurn;
    uint128 liquidityAfter;
    uint256 fullPrincipal0;
    uint256 fullPrincipal1;
    uint256 attributableFee0;
    uint256 attributableFee1;
    uint256 collectionCallerDelta0;
    uint256 collectionCallerDelta1;
    uint256 burnFee0;
    uint256 burnFee1;
    uint256 reductionPrincipal0;
    uint256 reductionPrincipal1;
    uint256 positionFeePay0;
    uint256 positionFeePay1;
}

struct DirectExitReceipt {
    bytes32 operationDigest;
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    bytes32 inventoryHashBefore;
    bytes32 inventoryHashAfter;
    bytes32 supportHashBefore;
    uint256 sharesBurned;
    uint256 totalSharesBefore;
    uint256 preExitFreeCash0;
    uint256 preExitFreeCash1;
    uint256 preExitPositionPrincipal0;
    uint256 preExitPositionPrincipal1;
    uint256 collectedFee0;
    uint256 collectedFee1;
    uint256 reductionPrincipal0;
    uint256 reductionPrincipal1;
    uint256 coreTaken0;
    uint256 coreTaken1;
    uint256 collectedNonPositionClaim0;
    uint256 collectedNonPositionClaim1;
    uint256 namedObligation0;
    uint256 namedObligation1;
    uint256 positionFeePay0;
    uint256 positionFeePay1;
    uint256 positionExitPay0;
    uint256 positionExitPay1;
    uint256 cashClaimPay0;
    uint256 cashClaimPay1;
    uint256 payout0;
    uint256 payout1;
    uint256 expectedResidual0;
    uint256 expectedResidual1;
    uint256 donation0;
    uint256 donation1;
    uint256 routerResidual0;
    uint256 routerResidual1;
    DirectExitLegReceipt[] legs;
}

interface IEnsembleExitClaimSource {
    function collect(bytes32 claimId, Currency currency, uint256 expectedAmount) external returns (uint256 collected);
}
