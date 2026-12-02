// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {Inventory} from "./Inventory.sol";
import {ReturnAccounting} from "./ReturnAccounting.sol";
import {DirectExitReceipt} from "../types/DirectExitTypes.sol";
import {CommonMark, ComparatorEvaluationStatus, ComparatorExitEvidence} from "../types/VaultTypes.sol";

struct ComparatorExitComputation {
    ComparatorExitEvidence evidence;
    bool applied;
    uint256 postBasket0;
    uint256 postBasket1;
    uint256 postSupply;
    uint256 quoteBefore;
    uint256 supplyBefore;
    uint256 quoteAfter;
}

library DirectExitComparatorMath {
    error ExitRequestMismatch();

    function evaluate(
        DirectExitReceipt calldata technical,
        CommonMark calldata mark,
        Inventory.State calldata before,
        bytes32 historicalInceptionHash,
        uint8 token0Decimals,
        uint8 token1Decimals,
        uint8 quoteDecimals
    ) external view returns (ComparatorExitComputation memory computation) {
        ReturnAccounting.validateMark(mark, quoteDecimals);
        uint256 inventory0 = technical.preExitFreeCash0 + technical.preExitPositionPrincipal0 + technical.collectedFee0
            + technical.collectedNonPositionClaim0;
        uint256 inventory1 = technical.preExitFreeCash1 + technical.preExitPositionPrincipal1 + technical.collectedFee1
            + technical.collectedNonPositionClaim1;
        if (inventory0 < technical.namedObligation0 || inventory1 < technical.namedObligation1) {
            revert ExitRequestMismatch();
        }
        inventory0 -= technical.namedObligation0;
        inventory1 -= technical.namedObligation1;
        uint256 actualNav = ReturnAccounting.quotePair(inventory0, token0Decimals, inventory1, token1Decimals, mark);
        uint256 passiveQuote = ReturnAccounting.quotePair(
            before.passiveBasket0, token0Decimals, before.passiveBasket1, token1Decimals, mark
        );
        uint256 withdrawalQuote =
            ReturnAccounting.quotePair(technical.payout0, token0Decimals, technical.payout1, token1Decimals, mark);
        uint256 supply = before.benchmarkShares;
        if (
            technical.totalSharesBefore == 0 || technical.sharesBurned == 0
                || technical.sharesBurned > technical.totalSharesBefore || supply == 0 || actualNav == 0
                || passiveQuote == 0 || actualNav / technical.totalSharesBefore == 0 || passiveQuote / supply == 0
        ) revert ExitRequestMismatch();
        uint256 entitlement = FullMath.mulDiv(technical.sharesBurned, actualNav, technical.totalSharesBefore);
        if (entitlement < withdrawalQuote) revert ExitRequestMismatch();
        uint256 syntheticBurn = FullMath.mulDiv(withdrawalQuote, supply, passiveQuote);
        uint256 syntheticRemainder;
        assembly {
            syntheticRemainder := mulmod(withdrawalQuote, supply, passiveQuote)
        }
        computation.evidence.evaluationStatus = ComparatorEvaluationStatus.EVALUATED;
        computation.evidence.mark = mark;
        computation.evidence.actualEntitlementQuote = entitlement;
        computation.evidence.actualWithdrawalQuote = withdrawalQuote;
        computation.evidence.actualWithdrawalResidue = entitlement - withdrawalQuote;
        computation.evidence.syntheticBurn = syntheticBurn;
        computation.evidence.syntheticWithdrawalRemainder = syntheticRemainder;

        bool fullExit = technical.sharesBurned == technical.totalSharesBefore;
        bool valid = before.comparatorAvailable && before.generation != 0 && before.inceptionHash != bytes32(0)
            && before.inceptionHash == historicalInceptionHash && withdrawalQuote <= passiveQuote
            && syntheticBurn <= supply && technical.payout0 <= before.passiveBasket0
            && technical.payout1 <= before.passiveBasket1;
        if (withdrawalQuote == 0) {
            valid = valid && technical.payout0 == 0 && technical.payout1 == 0 && syntheticBurn == 0
                && syntheticRemainder == 0;
        } else {
            valid = valid && syntheticBurn != 0 && syntheticRemainder == 0;
        }
        uint256 post0 = before.passiveBasket0;
        uint256 post1 = before.passiveBasket1;
        uint256 postQuote = withdrawalQuote <= passiveQuote ? passiveQuote - withdrawalQuote : 0;
        uint256 postSupply = syntheticBurn <= supply ? supply - syntheticBurn : 0;
        if (valid) {
            post0 -= technical.payout0;
            post1 -= technical.payout1;
            uint256 requoted = ReturnAccounting.quotePair(post0, token0Decimals, post1, token1Decimals, mark);
            valid = requoted == postQuote;
        }
        if (fullExit) {
            valid = valid && withdrawalQuote != 0 && syntheticBurn == supply && syntheticRemainder == 0 && post0 == 0
                && post1 == 0 && postQuote == 0 && postSupply == 0 && entitlement == withdrawalQuote
                && before.actualRemainderTotal == 0 && before.syntheticRemainderTotal == 0;
        } else {
            valid = valid && postSupply != 0 && postQuote != 0 && postQuote / postSupply != 0;
        }
        computation.applied = valid;
        computation.evidence.transitionApplied = valid;
        computation.postBasket0 = post0;
        computation.postBasket1 = post1;
        computation.postSupply = postSupply;
        computation.quoteBefore = passiveQuote;
        computation.supplyBefore = supply;
        computation.quoteAfter = postQuote;
    }
}
