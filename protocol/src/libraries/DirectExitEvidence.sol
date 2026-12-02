// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DirectExitOperation, DirectExitReceipt, ExitInventoryKind} from "../types/DirectExitTypes.sol";
import {
    ComparatorEvaluationStatus,
    ComparatorExitEvidence,
    ComparatorQuarantineReason,
    ComparatorRetirementRecord,
    ComparatorSnapshot,
    CommonMark,
    VaultExitEventData,
    VaultExitReceipt
} from "../types/VaultTypes.sol";
import {ComparatorExitComputation} from "./DirectExitComparatorMath.sol";
import {Inventory} from "./Inventory.sol";

interface IEnsembleVaultExitEvidence {
    function totalSupply() external view returns (uint256);

    function applyComparatorExit(DirectExitReceipt calldata technical, CommonMark calldata mark)
        external
        returns (bool applied, ComparatorExitEvidence memory evidence);
}

/// @notice Stateless canonical exit-event encoder. Public library calls preserve the Vault/Router emitter identity.
library DirectExitEvidenceLib {
    event DirectExitEvidence(
        bytes32 indexed operationDigest,
        uint64 indexed epoch,
        ExitInventoryKind indexed inventoryKind,
        DirectExitOperation operation,
        DirectExitReceipt receipt
    );

    event DirectExit(
        bytes32 indexed operationDigest, address indexed shareOwner, address indexed recipient, VaultExitEventData data
    );

    event ComparatorAvailabilityChanged(
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        bytes32 indexed operationDigest,
        bool available,
        ComparatorEvaluationStatus status,
        ComparatorQuarantineReason reason
    );

    event ComparatorQuarantined(
        bytes32 indexed operationDigest,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        ComparatorSnapshot before,
        ComparatorExitEvidence evidence,
        ComparatorQuarantineReason reason
    );

    event ComparatorWithdrawalEvaluated(
        bytes32 indexed operationDigest,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        CommonMark mark,
        uint256 actualEntitlementQuote,
        uint256 actualWithdrawalQuote,
        uint256 actualWithdrawalResidue,
        uint256 syntheticBurn,
        uint256 syntheticWithdrawalRemainder,
        bool transitionApplied
    );

    event ComparatorExactWithdrawal(
        bytes32 indexed operationDigest,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        uint256 quoteBefore,
        uint256 supplyBefore,
        uint256 quoteAfter,
        uint256 supplyAfter,
        uint256 syntheticWithdrawalRemainder,
        uint256 actualRemainderTotal,
        uint256 syntheticRemainderTotal
    );

    event ComparatorRetired(
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        bytes32 indexed operationDigest,
        ComparatorRetirementRecord record
    );

    function emitRouterExit(DirectExitOperation calldata operation, DirectExitReceipt calldata receipt) external {
        emit DirectExitEvidence(receipt.operationDigest, receipt.epoch, receipt.inventoryKind, operation, receipt);
    }

    function emitComparatorAttempt(
        DirectExitReceipt calldata technical,
        Inventory.State calldata before,
        ComparatorExitComputation calldata computation
    ) external {
        ComparatorExitEvidence calldata evidence = computation.evidence;
        emit ComparatorWithdrawalEvaluated(
            technical.operationDigest,
            before.generation,
            before.inceptionHash,
            evidence.mark,
            evidence.actualEntitlementQuote,
            evidence.actualWithdrawalQuote,
            evidence.actualWithdrawalResidue,
            evidence.syntheticBurn,
            evidence.syntheticWithdrawalRemainder,
            computation.applied
        );
        if (computation.applied && technical.sharesBurned != technical.totalSharesBefore) {
            emit ComparatorExactWithdrawal(
                technical.operationDigest,
                before.generation,
                before.inceptionHash,
                computation.quoteBefore,
                computation.supplyBefore,
                computation.quoteAfter,
                computation.postSupply,
                evidence.syntheticWithdrawalRemainder,
                before.actualRemainderTotal,
                before.syntheticRemainderTotal
            );
        }
    }

    function finalizeExit(
        Inventory.State storage inventory,
        mapping(uint64 => ComparatorRetirementRecord) storage retirements,
        DirectExitReceipt calldata technical,
        bool updateComparator,
        CommonMark calldata mark,
        address shareOwner,
        address recipient,
        uint64 supportVersionAfter,
        bytes32 supportHashAfter,
        ComparatorSnapshot calldata before
    ) public returns (VaultExitReceipt memory receipt) {
        ComparatorExitEvidence memory evidence;
        bool applied;
        if (updateComparator) {
            try IEnsembleVaultExitEvidence(address(this)).applyComparatorExit(technical, mark) returns (
                bool attemptApplied, ComparatorExitEvidence memory attemptEvidence
            ) {
                applied = attemptApplied;
                evidence = attemptEvidence;
            } catch {
                evidence.evaluationStatus = ComparatorEvaluationStatus.UNAVAILABLE;
            }
        }
        bool fullExit = technical.sharesBurned == technical.totalSharesBefore;
        ComparatorRetirementRecord memory retirement;
        if (fullExit) {
            inventory.comparatorAvailable = false;
            ComparatorSnapshot memory afterAttempt = _snapshot(inventory);
            bool exactClosure = applied && evidence.transitionApplied;
            retirement = ComparatorRetirementRecord({
                operationDigest: technical.operationDigest,
                generation: before.generation,
                inceptionHash: before.inceptionHash,
                before: before,
                afterAttempt: afterAttempt,
                updateRequested: updateComparator,
                withdrawalEvidence: evidence,
                exactClosure: exactClosure
            });
            retirements[before.generation] = retirement;
            inventory.passiveBasket0 = 0;
            inventory.passiveBasket1 = 0;
            inventory.benchmarkShares = 0;
            inventory.actualRemainderTotal = 0;
            inventory.syntheticRemainderTotal = 0;
            inventory.inceptionHash = bytes32(0);
            receipt.comparatorClosureExact = exactClosure;
        } else {
            inventory.comparatorAvailable = applied && evidence.transitionApplied
                && evidence.evaluationStatus == ComparatorEvaluationStatus.EVALUATED;
        }
        receipt.technical = technical;
        receipt.actualSupplyAfter = IEnsembleVaultExitEvidence(address(this)).totalSupply();
        receipt.benchmarkSupplyAfter = inventory.benchmarkShares;
        receipt.generation = before.generation;
        receipt.inceptionHash = before.inceptionHash;
        receipt.comparatorAvailable = inventory.comparatorAvailable;
        receipt.comparatorEvidence = evidence;
        VaultExitEventData memory data = VaultExitEventData({
            operationDigest: technical.operationDigest,
            epoch: technical.epoch,
            inventoryKind: technical.inventoryKind,
            sharesBurned: technical.sharesBurned,
            totalSharesBefore: technical.totalSharesBefore,
            payout0: technical.payout0,
            payout1: technical.payout1,
            routerResidual0: technical.routerResidual0,
            routerResidual1: technical.routerResidual1,
            actualSupplyAfter: receipt.actualSupplyAfter,
            benchmarkSupplyAfter: receipt.benchmarkSupplyAfter,
            inventoryHashBefore: technical.inventoryHashBefore,
            inventoryHashAfter: technical.inventoryHashAfter,
            supportHashBefore: technical.supportHashBefore,
            supportHashAfter: supportHashAfter,
            supportVersionAfter: supportVersionAfter,
            generation: receipt.generation,
            inceptionHash: receipt.inceptionHash,
            comparatorEvidence: evidence,
            comparatorClosureExact: receipt.comparatorClosureExact,
            comparatorAvailable: receipt.comparatorAvailable
        });
        _emitVaultExit(data, shareOwner, recipient, before, retirement, fullExit);
    }

    function _snapshot(Inventory.State storage inventory) internal view returns (ComparatorSnapshot memory snapshot) {
        snapshot.passiveBasket0 = inventory.passiveBasket0;
        snapshot.passiveBasket1 = inventory.passiveBasket1;
        snapshot.benchmarkShares = inventory.benchmarkShares;
        snapshot.actualRemainderTotal = inventory.actualRemainderTotal;
        snapshot.syntheticRemainderTotal = inventory.syntheticRemainderTotal;
        snapshot.generation = inventory.generation;
        snapshot.inceptionHash = inventory.inceptionHash;
        snapshot.available = inventory.comparatorAvailable;
    }

    function _emitVaultExit(
        VaultExitEventData memory data,
        address shareOwner,
        address recipient,
        ComparatorSnapshot memory before,
        ComparatorRetirementRecord memory retirement,
        bool fullExit
    ) internal {
        ComparatorQuarantineReason reason = _reason(data);
        if (fullExit) {
            emit ComparatorRetired(before.generation, before.inceptionHash, data.operationDigest, retirement);
        } else if (!data.comparatorAvailable) {
            emit ComparatorQuarantined(
                data.operationDigest, before.generation, before.inceptionHash, before, data.comparatorEvidence, reason
            );
        }
        emit ComparatorAvailabilityChanged(
            before.generation,
            before.inceptionHash,
            data.operationDigest,
            data.comparatorAvailable,
            data.comparatorEvidence.evaluationStatus,
            reason
        );
        emit DirectExit(data.operationDigest, shareOwner, recipient, data);
    }

    function _reason(VaultExitEventData memory data) internal pure returns (ComparatorQuarantineReason) {
        if (data.comparatorClosureExact) return ComparatorQuarantineReason.EXACT_CLOSURE;
        if (data.comparatorAvailable) return ComparatorQuarantineReason.EXACT_PROPORTIONAL_APPLIED;
        ComparatorExitEvidence memory evidence = data.comparatorEvidence;
        if (evidence.evaluationStatus == ComparatorEvaluationStatus.NOT_REQUESTED) {
            return ComparatorQuarantineReason.NOT_REQUESTED;
        }
        if (evidence.evaluationStatus == ComparatorEvaluationStatus.UNAVAILABLE) {
            return ComparatorQuarantineReason.UNAVAILABLE;
        }
        if (evidence.actualWithdrawalQuote != 0 && evidence.syntheticBurn == 0) {
            return ComparatorQuarantineReason.ZERO_SYNTHETIC_BURN;
        }
        if (evidence.syntheticWithdrawalRemainder != 0) {
            return ComparatorQuarantineReason.NONZERO_SYNTHETIC_WITHDRAWAL_REMAINDER;
        }
        return ComparatorQuarantineReason.EVALUATED_REJECTED;
    }
}
