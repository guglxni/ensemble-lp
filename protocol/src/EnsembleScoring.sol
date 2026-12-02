// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {FixedPointScoring} from "./libraries/FixedPointScoring.sol";
import {ForecastValidation} from "./libraries/ForecastValidation.sol";
import {WAD} from "./types/EnsembleTypes.sol";

contract EnsembleScoring {
    error InvalidRosterWeights();

    function score(
        uint256[5] memory qA,
        uint256[5] memory qB,
        bool validA,
        bool validB,
        uint256[2] memory priorWeights,
        uint64[5] memory elapsed
    ) external pure returns (uint256[5] memory yWad, int256[2] memory scores, uint256[2] memory newWeights) {
        if (
            priorWeights[0] == 0 || priorWeights[1] == 0 || priorWeights[0] > WAD
                || priorWeights[1] != WAD - priorWeights[0]
        ) {
            revert InvalidRosterWeights();
        }
        yWad = FixedPointScoring.apportionOccupancy(elapsed);
        if (validA) {
            ForecastValidation.validate(qA);
            scores[0] = FixedPointScoring.relativeLogScore(qA, yWad);
        }
        if (validB) {
            ForecastValidation.validate(qB);
            scores[1] = FixedPointScoring.relativeLogScore(qB, yWad);
        }
        newWeights = priorWeights;
        if (validA && validB) newWeights = FixedPointScoring.updatedWeights(scores, priorWeights);
    }
}
