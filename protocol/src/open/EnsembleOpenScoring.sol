// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {FixedPointScoring} from "../libraries/FixedPointScoring.sol";
import {ForecastValidation} from "../libraries/ForecastValidation.sol";
import {OpenRosterMath} from "./OpenRosterMath.sol";
import {MAX_COHORT} from "./OpenRosterTypes.sol";

/// @notice External home for the open-roster pool and Hedge update, so the hook stays under EIP-170.
contract EnsembleOpenScoring {
    error CohortSize();

    /// @notice Normalize stored influence and return the weighted linear pool of two or more forecasts.
    function pool(uint256[5][] calldata qWad, uint256[] calldata storedInfluence)
        external
        pure
        returns (uint256[5] memory aggregate, uint256[] memory normalizedPriors)
    {
        if (qWad.length != storedInfluence.length || qWad.length < 2 || qWad.length > MAX_COHORT) {
            revert CohortSize();
        }
        uint256 n = qWad.length;
        uint256[5][] memory qs = new uint256[5][](n);
        uint256[] memory stored = new uint256[](n);
        for (uint256 i; i < n; ++i) {
            qs[i] = qWad[i];
            stored[i] = storedInfluence[i];
        }
        normalizedPriors = OpenRosterMath.normalizeToWad(OpenRosterMath.rawPriors(stored));
        aggregate = OpenRosterMath.linearPool(qs, normalizedPriors);
    }

    /// @notice Relative log score against realized occupancy, then the Hedge update when at least two scored.
    function score(uint256[5][] calldata qWad, uint256[] calldata priors, uint64[5] calldata elapsed)
        external
        pure
        returns (uint256[5] memory yWad, int256[] memory scores, uint256[] memory newWeights)
    {
        uint256 n = qWad.length;
        if (n != priors.length || n == 0 || n > MAX_COHORT) revert CohortSize();
        yWad = FixedPointScoring.apportionOccupancy(elapsed);
        uint256[5][] memory qs = new uint256[5][](n);
        uint256[] memory priorMemory = new uint256[](n);
        scores = new int256[](n);
        for (uint256 i; i < n; ++i) {
            qs[i] = qWad[i];
            priorMemory[i] = priors[i];
            ForecastValidation.validate(qs[i]);
            scores[i] = FixedPointScoring.relativeLogScore(qs[i], yWad);
        }
        if (n == 1) {
            newWeights = new uint256[](1);
            newWeights[0] = priorMemory[0];
            return (yWad, scores, newWeights);
        }
        newWeights = OpenRosterMath.hedge(scores, priorMemory);
    }
}
