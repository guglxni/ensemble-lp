// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {K, WAD, Q_MIN_WAD, FORECAST_DOMAIN} from "../../src/types/EnsembleTypes.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";

contract ForecastValidationTest is Test {
    uint256 internal constant CHAIN_ID = 31337;
    address internal constant HOOK = address(0x1001);
    bytes32 internal constant POOL_ID = bytes32(uint256(0x1111));
    uint256 internal constant EPOCH = 42;
    int24 internal constant OPENING_REFERENCE_TICK = -123456;
    bytes32 internal constant GRID_HASH = bytes32(uint256(0x2222));
    bytes32 internal constant ROSTER_HASH = bytes32(uint256(0x3333));
    address internal constant CURATOR = address(0x2002);
    bytes32 internal constant SALT = bytes32(uint256(0x4444));

    struct CommitmentInput {
        uint256 chainId;
        address hook;
        bytes32 poolId;
        uint256 epoch;
        int24 openingReferenceTick;
        bytes32 gridHash;
        bytes32 rosterHash;
        address curator;
        uint256[5] qWad;
        bytes32 salt;
    }

    function test_sharedForecastConstants() public pure {
        uint256[K] memory qWad;

        assertEq(qWad.length, 5);
        assertEq(WAD, 1e18);
        assertEq(Q_MIN_WAD, 1e12);
        assertEq(FORECAST_DOMAIN, keccak256("ENSEMBLELP_OCCUPANCY_V1"));
    }

    function test_validateAcceptsCanonicalForecast() public pure {
        ForecastValidation.validate(_aInitial());
    }

    function test_validateRejectsLanesBelowMinimum() public {
        uint256[5] memory qWad = _aInitial();
        qWad[2] = Q_MIN_WAD - 1;
        vm.expectRevert(
            abi.encodeWithSelector(ForecastValidation.ProbabilityBelowMinimum.selector, uint256(2), Q_MIN_WAD - 1)
        );
        ForecastValidation.validate(qWad);

        qWad = _aInitial();
        qWad[4] = 0;
        vm.expectRevert(
            abi.encodeWithSelector(ForecastValidation.ProbabilityBelowMinimum.selector, uint256(4), uint256(0))
        );
        ForecastValidation.validate(qWad);
    }

    function test_validateRejectsInvalidProbabilitySums() public {
        uint256[5] memory qWad = _aInitial();
        qWad[2] -= 1;
        vm.expectRevert(abi.encodeWithSelector(ForecastValidation.InvalidProbabilitySum.selector, WAD - 1));
        ForecastValidation.validate(qWad);

        qWad = _aInitial();
        qWad[2] += 1;
        vm.expectRevert(abi.encodeWithSelector(ForecastValidation.InvalidProbabilitySum.selector, WAD + 1));
        ForecastValidation.validate(qWad);
    }

    function test_commitmentBindsChainId() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.chainId = CHAIN_ID + 1;
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsHook() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.hook = address(0x1002);
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsPoolId() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.poolId = bytes32(uint256(POOL_ID) ^ 1);
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsEpoch() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.epoch = EPOCH + 1;
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsOpeningReferenceTick() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.openingReferenceTick = OPENING_REFERENCE_TICK + 1;
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsGridHash() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.gridHash = bytes32(uint256(GRID_HASH) ^ 1);
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsRosterHash() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.rosterHash = bytes32(uint256(ROSTER_HASH) ^ 1);
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsCurator() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.curator = address(0x2003);
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentBindsForecast() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 baseline = _commit(input);
        input.qWad[1] -= 1;
        input.qWad[2] += 1;
        assertNotEq(_commit(input), baseline);
    }

    function test_commitmentMatchesKnownAnswer() public pure {
        CommitmentInput memory input = _baseCommitmentInput();
        bytes32 expected = 0xa05a49c5e75b8f9d3976b1fff096488edd9813921d68fdf6e5bf8506efd541fc;
        assertEq(_commit(input), expected);

        input.salt = bytes32(uint256(SALT) ^ 1);
        assertNotEq(_commit(input), expected);
    }

    function test_aggregateCanonicalFixtures() public pure {
        uint256[5] memory before = ForecastValidation.aggregate(_aInitial(), _b(), WAD / 2, WAD / 2);
        uint256[5] memory expectedBefore = [
            uint256(100000000000000000), 150000000000000000, 300000000000000000, 225000000000000000, 225000000000000000
        ];
        _assertForecastEq(before, expectedBefore);

        uint256[5] memory afterForecast = ForecastValidation.aggregate(_aChanged(), _b(), WAD / 2, WAD / 2);
        uint256[5] memory expectedAfter = [
            uint256(100000000000000000), 125000000000000000, 350000000000000000, 200000000000000000, 225000000000000000
        ];
        _assertForecastEq(afterForecast, expectedAfter);
    }

    function test_aggregateRejectsInvalidForecasts() public {
        uint256[5] memory invalidA = _aInitial();
        invalidA[0] = 0;
        vm.expectRevert(
            abi.encodeWithSelector(ForecastValidation.ProbabilityBelowMinimum.selector, uint256(0), uint256(0))
        );
        ForecastValidation.aggregate(invalidA, _b(), WAD / 2, WAD / 2);

        uint256[5] memory invalidB = _b();
        invalidB[4] = Q_MIN_WAD - 1;
        vm.expectRevert(
            abi.encodeWithSelector(ForecastValidation.ProbabilityBelowMinimum.selector, uint256(4), Q_MIN_WAD - 1)
        );
        ForecastValidation.aggregate(_aInitial(), invalidB, WAD / 2, WAD / 2);
    }

    function test_aggregateRejectsInvalidWeightSums() public {
        vm.expectRevert(abi.encodeWithSelector(ForecastValidation.InvalidWeightSum.selector, uint256(0)));
        ForecastValidation.aggregate(_aInitial(), _b(), 0, 0);

        vm.expectRevert(abi.encodeWithSelector(ForecastValidation.InvalidWeightSum.selector, WAD - 1));
        ForecastValidation.aggregate(_aInitial(), _b(), WAD / 2, WAD / 2 - 1);

        vm.expectRevert(abi.encodeWithSelector(ForecastValidation.InvalidWeightSum.selector, WAD + 1));
        ForecastValidation.aggregate(_aInitial(), _b(), WAD / 2, WAD / 2 + 1);
    }

    function test_aggregateSupportsUnequalValidWeights() public pure {
        uint256[5] memory actual = ForecastValidation.aggregate(_aInitial(), _b(), WAD / 4, WAD - WAD / 4);
        uint256[5] memory expected = [
            uint256(100000000000000000), 125000000000000000, 250000000000000000, 237500000000000000, 287500000000000000
        ];
        _assertForecastEq(actual, expected);
    }

    function test_aggregateUsesDeterministicLargestRemainder() public pure {
        uint256 base = 200000000000000000;
        uint256[5] memory qA = [base + 1, base - 1, base, base, base];
        uint256[5] memory qB = [base, base, base, base, base];

        uint256[5] memory actual = ForecastValidation.aggregate(qA, qB, WAD / 2, WAD / 2);
        uint256[5] memory expected = [base + 1, base - 1, base, base, base];
        _assertForecastEq(actual, expected);

        uint256 sum;
        for (uint256 i; i < K; ++i) {
            assertGe(actual[i], Q_MIN_WAD);
            sum += actual[i];
        }
        assertEq(sum, WAD);
    }

    function _baseCommitmentInput() internal pure returns (CommitmentInput memory input) {
        input.chainId = CHAIN_ID;
        input.hook = HOOK;
        input.poolId = POOL_ID;
        input.epoch = EPOCH;
        input.openingReferenceTick = OPENING_REFERENCE_TICK;
        input.gridHash = GRID_HASH;
        input.rosterHash = ROSTER_HASH;
        input.curator = CURATOR;
        input.qWad = _aInitial();
        input.salt = SALT;
    }

    function _commit(CommitmentInput memory input) internal pure returns (bytes32) {
        return ForecastValidation.commitment(
            input.chainId,
            input.hook,
            input.poolId,
            input.epoch,
            input.openingReferenceTick,
            input.gridHash,
            input.rosterHash,
            input.curator,
            input.qWad,
            input.salt
        );
    }

    function _assertForecastEq(uint256[5] memory actual, uint256[5] memory expected) internal pure {
        for (uint256 i; i < K; ++i) {
            assertEq(actual[i], expected[i]);
        }
    }

    function _aChanged() internal pure returns (uint256[5] memory qWad) {
        qWad = [
            uint256(100000000000000000), 150000000000000000, 500000000000000000, 150000000000000000, 100000000000000000
        ];
    }

    function _b() internal pure returns (uint256[5] memory qWad) {
        qWad = [
            uint256(100000000000000000), 100000000000000000, 200000000000000000, 250000000000000000, 350000000000000000
        ];
    }

    function _aInitial() internal pure returns (uint256[5] memory qWad) {
        qWad = [
            uint256(100000000000000000), 200000000000000000, 400000000000000000, 200000000000000000, 100000000000000000
        ];
    }
}
