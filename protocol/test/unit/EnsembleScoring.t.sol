// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {WAD} from "../../src/types/EnsembleTypes.sol";

contract EnsembleScoringTest is Test {
    uint256 internal constant SCORE_TOLERANCE_WAD_UNITS = 256;
    uint256 internal constant WEIGHT_TOLERANCE_WAD_UNITS = 512;

    EnsembleScoring internal scoring;

    function setUp() public {
        scoring = new EnsembleScoring();
    }

    function test_apportionmentBreaksResidualTiesByBinIndex() public view {
        uint256[5] memory q;
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(1), 1, 1, 0, 0];

        (uint256[5] memory y,,) = scoring.score(q, q, false, false, priors, elapsed);

        assertEq(y[0], 333333333333333334);
        assertEq(y[1], 333333333333333333);
        assertEq(y[2], 333333333333333333);
        assertEq(y[3], 0);
        assertEq(y[4], 0);
        assertEq(y[0] + y[1] + y[2] + y[3] + y[4], WAD);
    }

    function test_apportionsCanonicalElapsedExactlyWithZeroValid() public view {
        uint256[5] memory q;
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];

        (uint256[5] memory y, int256[2] memory scores, uint256[2] memory weights) =
            scoring.score(q, q, false, false, priors, elapsed);

        uint256[5] memory expected = [uint256(0.05e18), 0.15e18, 0.4e18, 0.25e18, 0.15e18];
        for (uint256 i; i < 5; ++i) {
            assertEq(y[i], expected[i]);
        }
        assertEq(y[0] + y[1] + y[2] + y[3] + y[4], WAD);
        assertEq(scores[0], 0);
        assertEq(scores[1], 0);
        assertEq(weights[0], priors[0]);
        assertEq(weights[1], priors[1]);
    }

    function test_publicEntrypointRejectsInvalidPriorWeights() public {
        uint256[5] memory q;
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];
        uint256[2] memory zeroWeight = [uint256(0), WAD];
        vm.expectRevert(bytes4(keccak256("InvalidRosterWeights()")));
        scoring.score(q, q, false, false, zeroWeight, elapsed);

        uint256[2] memory badSum = [uint256(WAD / 2), WAD / 2 - 1];
        vm.expectRevert(bytes4(keccak256("InvalidRosterWeights()")));
        scoring.score(q, q, false, false, badSum, elapsed);

        uint256[2] memory overflowing = [uint256(type(uint256).max), 1];
        vm.expectRevert(bytes4(keccak256("InvalidRosterWeights()")));
        scoring.score(q, q, false, false, overflowing, elapsed);
    }

    function test_publicEntrypointValidatesOnlyEnabledForecasts() public {
        uint256[5] memory empty;
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];
        uint256[5] memory badSum = _qA();
        badSum[4] -= 1;
        vm.expectRevert(abi.encodeWithSelector(bytes4(keccak256("InvalidProbabilitySum(uint256)")), WAD - 1));
        scoring.score(badSum, empty, true, false, priors, elapsed);

        uint256[5] memory belowMinimum = _qA();
        belowMinimum[0] = 0;
        belowMinimum[4] += 0.1e18;
        vm.expectRevert(abi.encodeWithSelector(bytes4(keccak256("ProbabilityBelowMinimum(uint256,uint256)")), 0, 0));
        scoring.score(belowMinimum, empty, true, false, priors, elapsed);

        (,, uint256[2] memory unchanged) = scoring.score(badSum, belowMinimum, false, false, priors, elapsed);
        assertEq(unchanged[0], priors[0]);
        assertEq(unchanged[1], priors[1]);
    }

    function test_zeroElapsedIsRejectedBeforeScoring() public {
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed;
        vm.expectRevert(bytes4(keccak256("EmptyObservation()")));
        scoring.score(_qA(), _qB(), true, true, priors, elapsed);
    }

    function test_uniformForecastScoresExactlyZeroAndPreservesNonuniformPriors() public view {
        uint256[5] memory uniform = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
        uint256[2] memory priors = [uint256(0.9e18), 0.1e18];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];

        (, int256[2] memory scores, uint256[2] memory weights) =
            scoring.score(uniform, uniform, true, true, priors, elapsed);

        assertEq(scores[0], 0);
        assertEq(scores[1], 0);
        assertEq(weights[0], priors[0]);
        assertEq(weights[1], priors[1]);
    }

    function test_oneValidHasNoScoreDrivenWeightChange() public view {
        uint256[5] memory empty;
        uint256[2] memory priors = [uint256(0.9e18), 0.1e18];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];

        (, int256[2] memory scores, uint256[2] memory weights) =
            scoring.score(_qA(), empty, true, false, priors, elapsed);

        assertGt(scores[0], 0);
        assertEq(scores[1], 0);
        assertEq(weights[0], priors[0]);
        assertEq(weights[1], priors[1]);
    }

    function test_roundingVanishRevertsButOneUnitEqualPriorSurvives() public {
        uint256[2] memory tinyPrior = [uint256(1), WAD - 1];
        uint64[5] memory centerElapsed = [uint64(0), 0, 100, 0, 0];
        vm.expectRevert(bytes4(keccak256("RoundedWeightVanished()")));
        scoring.score(_qLowCenter(), _qHighCenter(), true, true, tinyPrior, centerElapsed);

        uint256[5] memory uniform = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];
        (,, uint256[2] memory weights) = scoring.score(uniform, uniform, true, true, tinyPrior, elapsed);
        assertEq(weights[0], 1);
        assertEq(weights[1], WAD - 1);
    }

    function test_oneHotClippingExtremesMatchDecimalReference() public {
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(0), 0, 100, 0, 0];

        (, int256[2] memory scores, uint256[2] memory weights) =
            scoring.score(_qLowCenter(), _qHighCenter(), true, true, priors, elapsed);

        _assertWadClose(scores[0], -12206072645530173729, SCORE_TOLERANCE_WAD_UNITS);
        _assertWadClose(scores[1], 1609433912426100353, SCORE_TOLERANCE_WAD_UNITS);
        _assertWadClose(int256(weights[0]), 328666031193100003, WEIGHT_TOLERANCE_WAD_UNITS);
        _assertWadClose(int256(weights[1]), 671333968806899997, WEIGHT_TOLERANCE_WAD_UNITS);
        assertEq(weights[0] + weights[1], WAD);
        emit log_named_int("low-center score error (WAD units)", scores[0] - (-12206072645530173729));
        emit log_named_int("high-center score error (WAD units)", scores[1] - 1609433912426100353);
        emit log_named_int("low-center weight error (WAD units)", int256(weights[0]) - 328666031193100003);
        emit log_named_int("high-center weight error (WAD units)", int256(weights[1]) - 671333968806899997);
    }

    function test_canonicalScoresMatchDecimalReferenceWithin256WadUnits() public {
        uint256[5] memory empty;
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];

        (, int256[2] memory scoresA,) = scoring.score(_qA(), empty, true, false, priors, elapsed);
        (, int256[2] memory scoresB,) = scoring.score(empty, _qB(), false, true, priors, elapsed);

        _assertWadClose(scoresA[0], 138629436111989061, SCORE_TOLERANCE_WAD_UNITS);
        assertEq(scoresA[1], 0);
        assertEq(scoresB[0], 0);
        _assertWadClose(scoresB[1], 1098819906876779, SCORE_TOLERANCE_WAD_UNITS);
        emit log_named_int("curator A score error (WAD units)", scoresA[0] - 138629436111989061);
        emit log_named_int("curator B score error (WAD units)", scoresB[1] - 1098819906876779);
    }

    function test_canonicalWeightsMatchDecimalReferenceWithin512WadUnits() public {
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];

        (,, uint256[2] memory weights) = scoring.score(_qA(), _qB(), true, true, priors, elapsed);

        _assertWadClose(int256(weights[0]), 506808287356193235, WEIGHT_TOLERANCE_WAD_UNITS);
        _assertWadClose(int256(weights[1]), 493191712643806765, WEIGHT_TOLERANCE_WAD_UNITS);
        assertEq(weights[0] + weights[1], WAD);
        assertGt(weights[0], priors[0]);
        assertGt(weights[0], weights[1]);
        emit log_named_int("curator A weight error (WAD units)", int256(weights[0]) - 506808287356193235);
        emit log_named_int("curator B weight error (WAD units)", int256(weights[1]) - 493191712643806765);
    }

    function _qLowCenter() internal pure returns (uint256[5] memory q) {
        q = [uint256(1e12), 1e12, 1e12, 1e12, 999996000000000000];
    }

    function _qHighCenter() internal pure returns (uint256[5] memory q) {
        q = [uint256(1e12), 1e12, 999996000000000000, 1e12, 1e12];
    }

    function _qA() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }

    function _assertWadClose(int256 actual, int256 expected, uint256 tolerance) internal pure {
        // The selected branch is nonnegative by construction.
        // forge-lint: disable-next-line(unsafe-typecast)
        uint256 error = actual >= expected ? uint256(actual - expected) : uint256(expected - actual);
        assertLe(error, tolerance);
    }
}
