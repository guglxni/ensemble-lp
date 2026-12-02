// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {K, Q_MIN_WAD, WAD} from "../types/EnsembleTypes.sol";

library FixedPointScoring {
    int256 internal constant LN2_WAD = 693147180559945309;
    int256 internal constant WAD_SIGNED = 1e18;
    uint256 internal constant MAX_LN_TERMS = 48;
    int256 internal constant ETA_WAD = 0.2e18;
    uint256 internal constant TAU_WAD = 0.01e18;
    int256 internal constant LOSS_CAP_WAD = 2e18;
    int256 internal constant EXPONENT_BOUND_WAD = 0.4e18;
    uint256 internal constant MAX_EXP_TERMS = 32;

    error EmptyObservation();
    error InvalidLogRatio();
    error InvalidExponent();
    error RoundedWeightVanished();

    function apportionOccupancy(uint64[5] memory elapsed) internal pure returns (uint256[5] memory yWad) {
        uint256 total;
        for (uint256 i; i < K; ++i) {
            total += elapsed[i];
        }
        if (total == 0) revert EmptyObservation();

        uint256[K] memory remainders;
        uint256 floorSum;
        for (uint256 i; i < K; ++i) {
            yWad[i] = FullMath.mulDiv(elapsed[i], WAD, total);
            remainders[i] = mulmod(elapsed[i], WAD, total);
            floorSum += yWad[i];
        }

        uint256 remaining = WAD - floorSum;
        bool[K] memory selected;
        for (uint256 unit; unit < remaining; ++unit) {
            uint256 best = K;
            for (uint256 i; i < K; ++i) {
                if (!selected[i] && (best == K || remainders[i] > remainders[best])) {
                    best = i;
                }
            }
            yWad[best] += 1;
            selected[best] = true;
        }
    }

    function relativeLogScore(uint256[5] memory qWad, uint256[5] memory yWad) internal pure returns (int256 score) {
        for (uint256 i; i < K; ++i) {
            int256 logRatio = lnWad(qWad[i] * K);
            // Solidity signed division truncates toward zero, independently for each weighted bin term.
            score += int256(yWad[i]) * logRatio / WAD_SIGNED;
        }
    }

    function lnWad(uint256 ratioWad) internal pure returns (int256) {
        if (ratioWad < Q_MIN_WAD * K || ratioWad > K * WAD) revert InvalidLogRatio();

        uint256 reduced = ratioWad;
        int256 powerOfTwo;
        // The declared ratio domain needs at most 18 upward and 2 downward reductions.
        for (uint256 i; i < 20; ++i) {
            if (reduced < WAD) {
                reduced *= 2;
                --powerOfTwo;
            } else if (reduced >= 2 * WAD) {
                reduced /= 2;
                ++powerOfTwo;
            }
        }
        if (reduced < WAD || reduced >= 2 * WAD) revert InvalidLogRatio();

        uint256 y = FullMath.mulDiv(reduced - WAD, WAD, reduced + WAD);
        uint256 ySquared = FullMath.mulDiv(y, y, WAD);
        uint256 term = y;
        uint256 sum = y;
        for (uint256 n = 1; n < MAX_LN_TERMS; ++n) {
            term = FullMath.mulDiv(term, ySquared, WAD);
            uint256 addend = term / (2 * n + 1);
            if (addend == 0) break;
            sum += addend;
        }
        // The reduced atanh sum is below ln(2), so the positive cast cannot truncate.
        // forge-lint: disable-next-line(unsafe-typecast)
        return int256(2 * sum) + powerOfTwo * LN2_WAD;
    }

    function updatedWeights(int256[2] memory scores, uint256[2] memory priorWeights)
        internal
        pure
        returns (uint256[2] memory newWeights)
    {
        uint256 first = _unnormalizedWeight(scores[0], priorWeights[0]);
        uint256 second = _unnormalizedWeight(scores[1], priorWeights[1]);
        uint256 normalizer = first + second;
        uint256 validWeightSum = priorWeights[0] + priorWeights[1];

        // Ordered cumulative boundaries: floor the first prefix and telescope the final boundary.
        newWeights[0] = FullMath.mulDiv(first, validWeightSum, normalizer);
        newWeights[1] = validWeightSum - newWeights[0];
        if (newWeights[0] == 0 || newWeights[1] == 0) revert RoundedWeightVanished();
    }

    function _unnormalizedWeight(int256 score, uint256 priorWeight) internal pure returns (uint256) {
        int256 loss = -score;
        if (loss > LOSS_CAP_WAD) loss = LOSS_CAP_WAD;
        if (loss < -LOSS_CAP_WAD) loss = -LOSS_CAP_WAD;
        int256 exponent = -ETA_WAD * loss / WAD_SIGNED;
        uint256 factor = expWad(exponent);

        // One final floor preserves a positive one-unit prior when factor == WAD.
        return FullMath.mulDiv(priorWeight, (WAD - TAU_WAD) * factor + TAU_WAD * WAD, WAD * WAD);
    }

    function expWad(int256 exponent) internal pure returns (uint256) {
        if (exponent < -EXPONENT_BOUND_WAD || exponent > EXPONENT_BOUND_WAD) revert InvalidExponent();

        int256 term = WAD_SIGNED;
        int256 sum = term;
        for (uint256 n = 1; n < MAX_EXP_TERMS; ++n) {
            // Signed recurrence truncates toward zero at each Taylor term.
            // The loop cap of 32 makes the signed denominator cast safe.
            // forge-lint: disable-next-line(unsafe-typecast)
            term = term * exponent / (WAD_SIGNED * int256(n));
            if (term == 0) break;
            sum += term;
        }
        if (sum <= 0) revert InvalidExponent();
        // The positivity check above makes this cast exact.
        // forge-lint: disable-next-line(unsafe-typecast)
        return uint256(sum);
    }
}
