// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {CommonMark, DepositEvidence} from "../types/VaultTypes.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {AllocationMath} from "./AllocationMath.sol";

library ReturnAccounting {
    error InvalidMark();
    error UnsupportedDecimals();
    error InvalidSourceIdentity();
    error InvalidMarkTime();
    error FutureMark();
    error StaleMark();
    error QuoteDecimalsMismatch();
    error InvalidInception();
    error InceptionSupplyMismatch();
    error ZeroNav();
    error ZeroSupply();
    error ZeroNavPerShare();
    error ZeroFlow();
    error ZeroMint();

    function validateMark(CommonMark memory mark, uint8 expectedQuoteDecimals) internal view {
        if (mark.markDecimals > 36 || mark.quoteDecimals > 36 || expectedQuoteDecimals > 36) {
            revert UnsupportedDecimals();
        }
        if (mark.mark0 == 0 || mark.mark1 == 0) revert InvalidMark();
        if (mark.sourceIdentity == bytes32(0)) revert InvalidSourceIdentity();
        if (mark.observedAt == 0 || mark.maxAge == 0) revert InvalidMarkTime();
        if (mark.observedAt > block.timestamp) revert FutureMark();
        if (block.timestamp - mark.observedAt > mark.maxAge) revert StaleMark();
        if (mark.quoteDecimals != expectedQuoteDecimals) revert QuoteDecimalsMismatch();
    }

    function quotePair(uint256 amount0, uint8 decimals0, uint256 amount1, uint8 decimals1, CommonMark memory mark)
        internal
        pure
        returns (uint256)
    {
        return AllocationMath.quoteAtomic(amount0, decimals0, mark.quoteDecimals, mark.mark0, mark.markDecimals)
            + AllocationMath.quoteAtomic(amount1, decimals1, mark.quoteDecimals, mark.mark1, mark.markDecimals);
    }

    function openingPerShare(uint256 openingQuote, uint256 actualShares, uint256 benchmarkShares)
        internal
        pure
        returns (uint256, uint256)
    {
        if (openingQuote == 0 || actualShares == 0 || benchmarkShares == 0) revert InvalidInception();
        if (actualShares != benchmarkShares) revert InceptionSupplyMismatch();
        return (openingQuote / actualShares, openingQuote / benchmarkShares);
    }

    function inceptionDeposit(
        uint256 amount0,
        uint256 amount1,
        uint8 decimals0,
        uint8 decimals1,
        CommonMark memory mark
    ) internal view returns (DepositEvidence memory evidence) {
        validateMark(mark, mark.quoteDecimals);
        if (amount0 == 0 || amount1 == 0) revert InvalidInception();
        uint256 openingQuote = quotePair(amount0, decimals0, amount1, decimals1, mark);
        (evidence.actualNavPerShare, evidence.benchmarkNavPerShare) =
            openingPerShare(openingQuote, openingQuote, openingQuote);
        evidence.actualNav = openingQuote;
        evidence.benchmarkNav = openingQuote;
        evidence.flowQuote = openingQuote;
        evidence.actualMint = openingQuote;
        evidence.syntheticMint = openingQuote;
        evidence.sourceIdentity = mark.sourceIdentity;
        evidence.observedAt = mark.observedAt;
        evidence.maxAge = mark.maxAge;
    }

    function laterDeposit(
        uint256 cash0,
        uint256 cash1,
        uint256 basket0,
        uint256 basket1,
        uint256 actualSupply,
        uint256 benchmarkSupply,
        uint256 deposit0,
        uint256 deposit1,
        uint8 decimals0,
        uint8 decimals1,
        CommonMark memory mark
    ) internal view returns (DepositEvidence memory evidence) {
        validateMark(mark, mark.quoteDecimals);
        evidence.actualNav = quotePair(cash0, decimals0, cash1, decimals1, mark);
        evidence.benchmarkNav = quotePair(basket0, decimals0, basket1, decimals1, mark);
        evidence.flowQuote = quotePair(deposit0, decimals0, deposit1, decimals1, mark);
        if (actualSupply == 0 || benchmarkSupply == 0) revert ZeroSupply();
        if (evidence.actualNav == 0 || evidence.benchmarkNav == 0) revert ZeroNav();
        if (evidence.flowQuote == 0) revert ZeroFlow();
        // Floored NAV/share is diagnostic and positive-availability evidence, never an issuance denominator.
        evidence.actualNavPerShare = evidence.actualNav / actualSupply;
        evidence.benchmarkNavPerShare = evidence.benchmarkNav / benchmarkSupply;
        if (evidence.actualNavPerShare == 0 || evidence.benchmarkNavPerShare == 0) revert ZeroNavPerShare();
        evidence.actualMint = FullMath.mulDiv(evidence.flowQuote, actualSupply, evidence.actualNav);
        evidence.syntheticMint = FullMath.mulDiv(evidence.flowQuote, benchmarkSupply, evidence.benchmarkNav);
        if (evidence.actualMint == 0 || evidence.syntheticMint == 0) revert ZeroMint();
        // Exact quoteAtomic-times-share numerator residues, not quoteAtomic:
        // flowQuote * supply = mint * preFlowNav + remainder.
        evidence.actualRemainder = _fullPrecisionMulMod(evidence.flowQuote, actualSupply, evidence.actualNav);
        evidence.syntheticRemainder = _fullPrecisionMulMod(evidence.flowQuote, benchmarkSupply, evidence.benchmarkNav);
        evidence.actualSupplyBefore = actualSupply;
        evidence.benchmarkSupplyBefore = benchmarkSupply;
        evidence.sourceIdentity = mark.sourceIdentity;
        evidence.observedAt = mark.observedAt;
        evidence.maxAge = mark.maxAge;
    }

    function _fullPrecisionMulMod(uint256 a, uint256 b, uint256 denominator) private pure returns (uint256 remainder) {
        // EVM mulmod evaluates the full-precision product without a 256-bit intermediate overflow.
        assembly {
            remainder := mulmod(a, b, denominator)
        }
    }
}
