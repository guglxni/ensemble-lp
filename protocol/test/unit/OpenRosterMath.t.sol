// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {AllocationMath} from "../../src/libraries/AllocationMath.sol";
import {FixedPointScoring} from "../../src/libraries/FixedPointScoring.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";
import {EnsembleOpenScoring} from "../../src/open/EnsembleOpenScoring.sol";
import {OpenRosterMath} from "../../src/open/OpenRosterMath.sol";
import {EnsembleScoring} from "../../src/EnsembleScoring.sol";
import {Q_MIN_WAD, WAD} from "../../src/types/EnsembleTypes.sol";

contract OpenRosterMathTest is Test {
    EnsembleScoring internal v1;
    EnsembleOpenScoring internal open;

    function setUp() public {
        v1 = new EnsembleScoring();
        open = new EnsembleOpenScoring();
    }

    function test_twoPartyPoolMatchesV1() public pure {
        uint256[5] memory qA = _qA();
        uint256[5] memory qB = _qB();
        uint256[5] memory expect = ForecastValidation.aggregate(qA, qB, 0.25e18, 0.75e18);
        uint256[5][] memory qs = new uint256[5][](2);
        qs[0] = qA;
        qs[1] = qB;
        uint256[] memory weights = new uint256[](2);
        weights[0] = 0.25e18;
        weights[1] = 0.75e18;
        uint256[5] memory got = OpenRosterMath.linearPool(qs, weights);
        for (uint256 i; i < 5; ++i) {
            assertEq(got[i], expect[i]);
        }
    }

    function testFuzz_twoPartyPoolMatchesV1(uint256 weight, uint256 dust) public pure {
        weight = bound(weight, 1, WAD - 1);
        uint256[5] memory qA = _moved(_qA(), dust);
        uint256[5] memory qB = _qB();
        uint256[5] memory expect = ForecastValidation.aggregate(qA, qB, weight, WAD - weight);
        uint256[5][] memory qs = new uint256[5][](2);
        qs[0] = qA;
        qs[1] = qB;
        uint256[] memory weights = new uint256[](2);
        weights[0] = weight;
        weights[1] = WAD - weight;
        uint256[5] memory got = OpenRosterMath.linearPool(qs, weights);
        uint256 sum;
        for (uint256 i; i < 5; ++i) {
            assertEq(got[i], expect[i]);
            sum += got[i];
        }
        assertEq(sum, WAD);
    }

    function test_identicalForecastsAreReturnedUnchanged() public pure {
        uint256[5] memory q = _qA();
        uint256[] memory stored = new uint256[](3);
        uint256[5][] memory qs = new uint256[5][](3);
        qs[0] = q;
        qs[1] = q;
        qs[2] = q;
        uint256[] memory normalized = OpenRosterMath.normalizeToWad(OpenRosterMath.rawPriors(stored));
        assertEq(normalized[0], 333333333333333334);
        assertEq(normalized[1], 333333333333333333);
        assertEq(normalized[2], 333333333333333333);
        uint256[5] memory got = OpenRosterMath.linearPool(qs, normalized);
        for (uint256 i; i < 5; ++i) {
            assertEq(got[i], q[i]);
        }
    }

    function test_newcomerIsTreatedAsTheAverageReturner() public pure {
        uint256[] memory stored = new uint256[](2);
        stored[1] = 0.4e18;
        uint256[] memory raw = OpenRosterMath.rawPriors(stored);
        assertEq(raw[0], 0.4e18);
        assertEq(raw[1], 0.4e18);
        uint256[] memory normalized = OpenRosterMath.normalizeToWad(raw);
        assertEq(normalized[0] + normalized[1], WAD);
        assertEq(normalized[0], normalized[1]);
    }

    function testFuzz_hedgeMatchesV1(uint256 weight, int256 scoreA, int256 scoreB) public {
        weight = bound(weight, 1, WAD - 1);
        int256[2] memory scores = [scoreA, scoreB];
        uint256[2] memory priors = [weight, WAD - weight];
        (bool v1Ok, bytes memory v1Data) = address(this).call(abi.encodeCall(this.v1Weights, (scores, priors)));
        int256[] memory openScores = new int256[](2);
        openScores[0] = scoreA;
        openScores[1] = scoreB;
        uint256[] memory openPriors = new uint256[](2);
        openPriors[0] = weight;
        openPriors[1] = WAD - weight;
        (bool openOk, bytes memory openData) =
            address(this).call(abi.encodeCall(this.openWeights, (openScores, openPriors)));
        assertEq(v1Ok, openOk);
        if (v1Ok) {
            uint256[2] memory expect = abi.decode(v1Data, (uint256[2]));
            uint256[] memory got = abi.decode(openData, (uint256[]));
            assertEq(got[0], expect[0]);
            assertEq(got[1], expect[1]);
            assertEq(got[0] + got[1], priors[0] + priors[1]);
        }
    }

    function test_uniformScorePreservesAOneUnitPrior() public view {
        uint256[5] memory uniform = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
        uint256[2] memory priors = [uint256(1), WAD - 1];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];
        (,, uint256[2] memory expect) = v1.score(uniform, uniform, true, true, priors, elapsed);
        uint256[5][] memory qs = new uint256[5][](2);
        qs[0] = uniform;
        qs[1] = uniform;
        uint256[] memory priorList = new uint256[](2);
        priorList[0] = 1;
        priorList[1] = WAD - 1;
        (uint256[5] memory y, int256[] memory scores, uint256[] memory got) = open.score(qs, priorList, elapsed);
        assertEq(scores[0], 0);
        assertEq(scores[1], 0);
        assertEq(got[0], expect[0]);
        assertEq(got[1], expect[1]);
        assertEq(y[0] + y[1] + y[2] + y[3] + y[4], WAD);
    }

    function test_canonicalTwoPartyScoreMatchesV1() public view {
        uint256[5] memory qA = _qA();
        uint256[5] memory qB = _qB();
        uint256[2] memory priors = [uint256(WAD / 2), WAD / 2];
        uint64[5] memory elapsed = [uint64(5), 15, 40, 25, 15];
        (uint256[5] memory y, int256[2] memory scores, uint256[2] memory weights) =
            v1.score(qA, qB, true, true, priors, elapsed);
        uint256[5][] memory qs = new uint256[5][](2);
        qs[0] = qA;
        qs[1] = qB;
        uint256[] memory priorList = new uint256[](2);
        priorList[0] = WAD / 2;
        priorList[1] = WAD / 2;
        (uint256[5] memory y2, int256[] memory scores2, uint256[] memory weights2) = open.score(qs, priorList, elapsed);
        for (uint256 i; i < 5; ++i) {
            assertEq(y2[i], y[i]);
        }
        assertEq(scores2[0], scores[0]);
        assertEq(scores2[1], scores[1]);
        assertEq(weights2[0], weights[0]);
        assertEq(weights2[1], weights[1]);
        assertGt(weights2[0], weights2[1]);
    }

    function test_higherScoreGainsWeight() public pure {
        int256[] memory scores = new int256[](3);
        scores[2] = 1e18;
        uint256[] memory priors = new uint256[](3);
        priors[0] = WAD / 3;
        priors[1] = WAD / 3;
        priors[2] = WAD - priors[0] - priors[1];
        uint256[] memory next = OpenRosterMath.hedge(scores, priors);
        assertGt(next[2], next[0]);
        assertEq(next[0] + next[1] + next[2], WAD);
    }

    function test_liquidityMatchesV1Formula() public pure {
        uint128 probe = 5e18;
        uint256 q = 0.2e18;
        uint256 lambda = 1e18;
        uint128 got = OpenRosterMath.liquidityForBin(probe, q, lambda);
        assertEq(got, AllocationMath.liquidityForLambda(probe, q, lambda));
        assertEq(got, 1e18);
        uint128[5] memory probes = [uint128(5), 5, 5e18, 5, 5];
        uint256[5] memory qs = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
        uint128[5] memory liquidities = OpenRosterMath.planLiquidities(probes, qs, lambda);
        assertEq(liquidities[0], 1);
        assertEq(liquidities[2], 1e18);
    }

    function testFuzz_liquidityMatchesV1(uint128 probe, uint256 q, uint256 lambda) public {
        probe = uint128(bound(probe, 1, 1e24));
        q = bound(q, Q_MIN_WAD, WAD);
        (bool ok, bytes memory data) = address(this).call(abi.encodeCall(this.bounds, (probe, q)));
        if (!ok) return;
        (uint256 lo, uint256 hi) = abi.decode(data, (uint256, uint256));
        if (lo > hi) return;
        lambda = bound(lambda, lo, hi);
        assertEq(OpenRosterMath.liquidityForBin(probe, q, lambda), AllocationMath.liquidityForLambda(probe, q, lambda));
        assertGt(OpenRosterMath.liquidityForBin(probe, q, lambda), 0);
    }

    function test_zeroLiquidityPlanReverts() public {
        uint128[5] memory probes = [uint128(1), 1, 1, 1, 1];
        uint256[5] memory qs = [uint256(0.2e18), 0.2e18, 0.2e18, 0.2e18, 0.2e18];
        vm.expectRevert(OpenRosterMath.ZeroLiquidity.selector);
        this.plan(probes, qs, 1);
    }

    function v1Weights(int256[2] memory scores, uint256[2] memory priors) external pure returns (uint256[2] memory) {
        return FixedPointScoring.updatedWeights(scores, priors);
    }

    function openWeights(int256[] memory scores, uint256[] memory priors) external pure returns (uint256[] memory) {
        return OpenRosterMath.hedge(scores, priors);
    }

    function bounds(uint128 probe, uint256 q) external pure returns (uint256, uint256) {
        return AllocationMath.lambdaBoundsForRow(probe, q);
    }

    function plan(uint128[5] memory probes, uint256[5] memory qs, uint256 lambda)
        external
        pure
        returns (uint128[5] memory)
    {
        return OpenRosterMath.planLiquidities(probes, qs, lambda);
    }

    function _moved(uint256[5] memory q, uint256 seed) internal pure returns (uint256[5] memory) {
        uint256 move = bound(seed, 0, q[2] - Q_MIN_WAD);
        q[2] -= move;
        q[0] += move;
        return q;
    }

    function _qA() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.2e18, 0.4e18, 0.2e18, 0.1e18];
    }

    function _qB() internal pure returns (uint256[5] memory q) {
        q = [uint256(0.1e18), 0.1e18, 0.2e18, 0.25e18, 0.35e18];
    }
}
