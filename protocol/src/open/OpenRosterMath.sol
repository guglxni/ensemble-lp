// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {FullMath} from "v4-core/src/libraries/FullMath.sol";
import {AllocationMath} from "../libraries/AllocationMath.sol";
import {FixedPointScoring} from "../libraries/FixedPointScoring.sol";
import {ForecastValidation} from "../libraries/ForecastValidation.sol";
import {MAX_COHORT} from "./OpenRosterTypes.sol";
import {WAD} from "../types/EnsembleTypes.sol";

/// @notice N-forecaster forms of the v1 linear pool, Hedge update, and liquidity row.
/// @dev The two-forecaster case is tested to match ForecastValidation.aggregate and
///      FixedPointScoring.updatedWeights exactly. v1 libraries are not modified.
library OpenRosterMath {
    error CohortSize();
    error ZeroWeight();
    error WeightsNotNormalized(uint256 actualSum);
    error NormalizationFailed();
    error RoundedWeightVanished();
    error ZeroLiquidity();

    /// @notice Unit prior for a first-time forecaster, or the mean stored weight of returners.
    function rawPriors(uint256[] memory stored) internal pure returns (uint256[] memory raw) {
        uint256 n = stored.length;
        if (n == 0 || n > MAX_COHORT) revert CohortSize();
        uint256 knownSum;
        uint256 knownCount;
        for (uint256 i; i < n; ++i) {
            if (stored[i] != 0) {
                knownSum += stored[i];
                ++knownCount;
            }
        }
        uint256 fresh = knownCount == 0 ? WAD : knownSum / knownCount;
        if (fresh == 0) fresh = 1;
        raw = new uint256[](n);
        for (uint256 i; i < n; ++i) {
            raw[i] = stored[i] == 0 ? fresh : stored[i];
        }
    }

    /// @notice Largest-remainder normalization onto WAD. Lower index wins a tie, matching v1.
    function normalizeToWad(uint256[] memory raw) internal pure returns (uint256[] memory out) {
        uint256 n = raw.length;
        if (n == 0 || n > MAX_COHORT) revert CohortSize();
        uint256 total;
        for (uint256 i; i < n; ++i) {
            if (raw[i] == 0) revert ZeroWeight();
            total += raw[i];
        }
        out = new uint256[](n);
        uint256[] memory remainders = new uint256[](n);
        uint256 floorSum;
        for (uint256 i; i < n; ++i) {
            out[i] = FullMath.mulDiv(raw[i], WAD, total);
            remainders[i] = mulmod(raw[i], WAD, total);
            floorSum += out[i];
        }
        uint256 remaining = WAD - floorSum;
        bool[] memory selected = new bool[](n);
        for (uint256 unit; unit < remaining; ++unit) {
            uint256 best = n;
            for (uint256 i; i < n; ++i) {
                if (!selected[i] && (best == n || remainders[i] > remainders[best])) best = i;
            }
            if (best == n) revert NormalizationFailed();
            out[best] += 1;
            selected[best] = true;
        }
        for (uint256 i; i < n; ++i) {
            if (out[i] == 0) revert ZeroWeight();
        }
    }

    /// @notice Weighted linear pool. Weights must already sum to WAD and each q must be a valid forecast.
    function linearPool(uint256[5][] memory qWad, uint256[] memory weights)
        internal
        pure
        returns (uint256[5] memory aggregated)
    {
        uint256 n = qWad.length;
        if (n != weights.length || n == 0 || n > MAX_COHORT) revert CohortSize();
        uint256 weightSum;
        for (uint256 j; j < n; ++j) {
            if (weights[j] == 0) revert ZeroWeight();
            weightSum += weights[j];
            ForecastValidation.validate(qWad[j]);
        }
        if (weightSum != WAD) revert WeightsNotNormalized(weightSum);

        uint256[5] memory x;
        uint256 z;
        for (uint256 i; i < 5; ++i) {
            for (uint256 j; j < n; ++j) {
                x[i] += weights[j] * qWad[j][i];
            }
            z += x[i];
        }
        uint256[5] memory remainders;
        uint256 floorSum;
        for (uint256 i; i < 5; ++i) {
            aggregated[i] = FullMath.mulDiv(x[i], WAD, z);
            remainders[i] = mulmod(x[i], WAD, z);
            floorSum += aggregated[i];
        }
        uint256 remaining = WAD - floorSum;
        bool[5] memory selected;
        for (uint256 unit; unit < remaining; ++unit) {
            uint256 best = 5;
            for (uint256 i; i < 5; ++i) {
                if (!selected[i] && (best == 5 || remainders[i] > remainders[best])) best = i;
            }
            aggregated[best] += 1;
            selected[best] = true;
        }
    }

    /// @notice Ordered cumulative Hedge update. For two priors this matches FixedPointScoring.updatedWeights.
    function hedge(int256[] memory scores, uint256[] memory priors)
        internal
        pure
        returns (uint256[] memory newWeights)
    {
        uint256 n = scores.length;
        if (n != priors.length || n < 2 || n > MAX_COHORT) revert CohortSize();
        uint256[] memory unnormalized = new uint256[](n);
        uint256 normalizer;
        uint256 validSum;
        for (uint256 i; i < n; ++i) {
            if (priors[i] == 0) revert ZeroWeight();
            unnormalized[i] = _unnormalizedWeight(scores[i], priors[i]);
            normalizer += unnormalized[i];
            validSum += priors[i];
        }
        if (normalizer == 0) revert RoundedWeightVanished();

        newWeights = new uint256[](n);
        uint256 assigned;
        uint256 cumulative;
        for (uint256 i; i + 1 < n; ++i) {
            cumulative += unnormalized[i];
            uint256 boundary = FullMath.mulDiv(cumulative, validSum, normalizer);
            if (boundary < assigned) revert RoundedWeightVanished();
            newWeights[i] = boundary - assigned;
            if (newWeights[i] == 0) revert RoundedWeightVanished();
            assigned = boundary;
        }
        newWeights[n - 1] = validSum - assigned;
        if (newWeights[n - 1] == 0) revert RoundedWeightVanished();
    }

    /// @notice L = floor(probe * lambdaWad * qWad / 1e36), the v1 row formula.
    function liquidityForBin(uint128 probeLiquidity, uint256 qWad, uint256 lambdaWad) internal pure returns (uint128) {
        return AllocationMath.liquidityForLambda(probeLiquidity, qWad, lambdaWad);
    }

    function amountsForBin(int24 lower, int24 upper, uint160 sqrtPriceX96, uint128 liquidity)
        internal
        pure
        returns (uint256 amount0, uint256 amount1)
    {
        return AllocationMath.amountsForLiquidity(lower, upper, sqrtPriceX96, liquidity);
    }

    /// @notice Exactly five positive liquidities. The cohort cap is separate; the position cap is K = 5.
    function planLiquidities(uint128[5] memory probes, uint256[5] memory qWad, uint256 lambdaWad)
        internal
        pure
        returns (uint128[5] memory liquidity)
    {
        for (uint256 i; i < 5; ++i) {
            liquidity[i] = liquidityForBin(probes[i], qWad[i], lambdaWad);
            if (liquidity[i] == 0) revert ZeroLiquidity();
        }
    }

    function _unnormalizedWeight(int256 score, uint256 priorWeight) private pure returns (uint256) {
        int256 loss = -score;
        if (loss > FixedPointScoring.LOSS_CAP_WAD) loss = FixedPointScoring.LOSS_CAP_WAD;
        if (loss < -FixedPointScoring.LOSS_CAP_WAD) loss = -FixedPointScoring.LOSS_CAP_WAD;
        int256 exponent = -FixedPointScoring.ETA_WAD * loss / FixedPointScoring.WAD_SIGNED;
        uint256 factor = FixedPointScoring.expWad(exponent);
        return FullMath.mulDiv(
            priorWeight, (WAD - FixedPointScoring.TAU_WAD) * factor + FixedPointScoring.TAU_WAD * WAD, WAD * WAD
        );
    }
}
