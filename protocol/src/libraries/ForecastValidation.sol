// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {K, WAD, Q_MIN_WAD, FORECAST_DOMAIN} from "../types/EnsembleTypes.sol";
import {FullMath} from "v4-core/src/libraries/FullMath.sol";

library ForecastValidation {
    error ProbabilityBelowMinimum(uint256 index, uint256 value);
    error InvalidProbabilitySum(uint256 actualSum);
    error InvalidWeightSum(uint256 actualSum);

    function validate(uint256[5] memory qWad) public pure {
        uint256 sum;
        for (uint256 i; i < K; ++i) {
            if (qWad[i] < Q_MIN_WAD) {
                revert ProbabilityBelowMinimum(i, qWad[i]);
            }
            sum += qWad[i];
        }
        if (sum != WAD) {
            revert InvalidProbabilitySum(sum);
        }
    }

    // The commitment specification explicitly requires keccak256(abi.encode(...)).
    // forge-lint: disable-next-item(asm-keccak256)
    function commitment(
        uint256 chainId,
        address hook,
        bytes32 poolId,
        uint256 epoch,
        int24 openingReferenceTick,
        bytes32 gridHash,
        bytes32 rosterHash,
        address curator,
        uint256[5] memory qWad,
        bytes32 salt
    ) public pure returns (bytes32) {
        return keccak256(
            abi.encode(
                FORECAST_DOMAIN,
                chainId,
                hook,
                poolId,
                epoch,
                openingReferenceTick,
                gridHash,
                rosterHash,
                curator,
                qWad,
                salt
            )
        );
    }

    function aggregate(uint256[5] memory qA, uint256[5] memory qB, uint256 weightA, uint256 weightB)
        public
        pure
        returns (uint256[5] memory aggregated)
    {
        validate(qA);
        validate(qB);
        uint256 weightSum = weightA + weightB;
        if (weightSum != WAD) {
            revert InvalidWeightSum(weightSum);
        }

        uint256[5] memory x;
        uint256 z;
        for (uint256 i; i < K; ++i) {
            x[i] = weightA * qA[i] + weightB * qB[i];
            z += x[i];
        }
        uint256[5] memory remainders;
        uint256 floorSum;
        for (uint256 i; i < K; ++i) {
            aggregated[i] = FullMath.mulDiv(x[i], WAD, z);
            remainders[i] = mulmod(x[i], WAD, z);
            floorSum += aggregated[i];
        }

        uint256 remaining = WAD - floorSum;
        bool[5] memory selected;
        for (uint256 unit; unit < remaining; ++unit) {
            uint256 best = K;
            for (uint256 i; i < K; ++i) {
                if (!selected[i] && (best == K || remainders[i] > remainders[best])) {
                    best = i;
                }
            }
            aggregated[best] += 1;
            selected[best] = true;
        }
    }
}
