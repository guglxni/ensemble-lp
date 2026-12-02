// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {ReturnAccounting} from "../../src/libraries/ReturnAccounting.sol";
import {CommonMark, DepositEvidence} from "../../src/types/VaultTypes.sol";

contract ReturnAccountingHarness {
    function openingPerShare(uint256 openingQuote, uint256 actualShares, uint256 benchmarkShares)
        external
        pure
        returns (uint256, uint256)
    {
        return ReturnAccounting.openingPerShare(openingQuote, actualShares, benchmarkShares);
    }

    function quotePair(uint256 amount0, uint8 decimals0, uint256 amount1, uint8 decimals1, CommonMark memory mark)
        external
        pure
        returns (uint256)
    {
        return ReturnAccounting.quotePair(amount0, decimals0, amount1, decimals1, mark);
    }

    function inceptionDeposit(
        uint256 amount0,
        uint256 amount1,
        uint8 decimals0,
        uint8 decimals1,
        CommonMark memory mark
    ) external view returns (DepositEvidence memory) {
        return ReturnAccounting.inceptionDeposit(amount0, amount1, decimals0, decimals1, mark);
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
    ) external view returns (DepositEvidence memory) {
        return ReturnAccounting.laterDeposit(
            cash0,
            cash1,
            basket0,
            basket1,
            actualSupply,
            benchmarkSupply,
            deposit0,
            deposit1,
            decimals0,
            decimals1,
            mark
        );
    }

    function validateMark(CommonMark memory mark, uint8 expectedQuoteDecimals) external view {
        ReturnAccounting.validateMark(mark, expectedQuoteDecimals);
    }
}

contract ReturnAccountingTest is Test {
    ReturnAccountingHarness internal harness;

    function setUp() public {
        vm.warp(1000);
        harness = new ReturnAccountingHarness();
    }

    function test_openingPerShareMatchesPlannedQuoteVector() public view {
        (uint256 actualNavPerShare, uint256 benchmarkNavPerShare) = harness.openingPerShare(100_000_000, 100, 100);
        assertEq(actualNavPerShare, 1_000_000);
        assertEq(benchmarkNavPerShare, 1_000_000);
    }

    function test_openingPerShareRejectsUnequalBenchmarkSupply() public {
        vm.expectRevert(ReturnAccounting.InceptionSupplyMismatch.selector);
        harness.openingPerShare(100_000_000, 100, 200);
    }

    function test_twoTokenOpeningQuoteMatchesPlannedVector() public view {
        CommonMark memory mark = _mark();
        mark.mark0 = 2;
        mark.mark1 = 5;
        mark.markDecimals = 0;
        mark.quoteDecimals = 0;
        uint256 openingQuote = harness.quotePair(1_000_000, 0, 1_000_000, 0, mark);
        assertEq(openingQuote, 7_000_000);
        (uint256 actualNavPerShare, uint256 benchmarkNavPerShare) = harness.openingPerShare(openingQuote, 7, 7);
        assertEq(actualNavPerShare, 1_000_000);
        assertEq(benchmarkNavPerShare, 1_000_000);
    }

    function test_inceptionDepositMintsOpeningQuoteWithEqualUnitNav() public view {
        CommonMark memory mark = _mark();
        mark.mark0 = 2;
        mark.mark1 = 5;
        mark.markDecimals = 0;
        mark.quoteDecimals = 0;
        DepositEvidence memory evidence = harness.inceptionDeposit(3_000_000, 4_000_000, 0, 0, mark);
        assertEq(evidence.actualNav, 26_000_000);
        assertEq(evidence.benchmarkNav, 26_000_000);
        assertEq(evidence.flowQuote, 26_000_000);
        assertEq(evidence.actualMint, 26_000_000);
        assertEq(evidence.syntheticMint, 26_000_000);
        assertEq(evidence.actualNavPerShare, 1);
        assertEq(evidence.benchmarkNavPerShare, 1);
        assertEq(evidence.actualSupplyBefore, 0);
        assertEq(evidence.benchmarkSupplyBefore, 0);
        assertEq(evidence.actualRemainder, 0);
        assertEq(evidence.syntheticRemainder, 0);
        assertEq(evidence.sourceIdentity, mark.sourceIdentity);
        assertEq(evidence.observedAt, mark.observedAt);
        assertEq(evidence.maxAge, mark.maxAge);
    }

    function test_laterDepositUsesIndependentPreFlowNavAndRecordsFloorRemainders() public view {
        CommonMark memory mark = _mark();
        mark.markDecimals = 0;
        mark.quoteDecimals = 0;
        DepositEvidence memory evidence = harness.laterDeposit(100, 100, 100, 200, 100, 100, 10, 21, 0, 0, mark);
        assertEq(evidence.actualNav, 200);
        assertEq(evidence.actualNavPerShare, 2);
        assertEq(evidence.benchmarkNav, 300);
        assertEq(evidence.benchmarkNavPerShare, 3);
        assertEq(evidence.flowQuote, 31);
        assertEq(evidence.actualMint, 15);
        assertEq(evidence.syntheticMint, 10);
        assertEq(evidence.actualRemainder, 100);
        assertEq(evidence.syntheticRemainder, 100);
        assertEq(evidence.actualSupplyBefore, 100);
        assertEq(evidence.benchmarkSupplyBefore, 100);
    }

    function test_laterDepositUsesSingleFullPrecisionFloorForNonDivisibleNav() public view {
        CommonMark memory mark = _mark();
        mark.mark1 = 2;
        mark.markDecimals = 0;
        mark.quoteDecimals = 0;

        DepositEvidence memory evidence = harness.laterDeposit(50, 50, 60, 50, 100, 100, 0, 75, 0, 0, mark);
        assertEq(evidence.actualNav, 150);
        assertEq(evidence.benchmarkNav, 160);
        assertEq(evidence.flowQuote, 150);
        assertEq(evidence.actualNavPerShare, 1);
        assertEq(evidence.benchmarkNavPerShare, 1);
        assertEq(evidence.actualMint, 100);
        assertEq(evidence.syntheticMint, 93);
        assertEq(evidence.actualRemainder, 0);
        assertEq(evidence.syntheticRemainder, 120);
        assertEq(100 * (evidence.actualNav + evidence.flowQuote) / (100 + evidence.actualMint), 150);
        assertEq(evidence.actualMint * (evidence.actualNav + evidence.flowQuote) / (100 + evidence.actualMint), 150);

        mark.mark1 = 1;
        DepositEvidence memory divisible = harness.laterDeposit(100, 100, 100, 100, 100, 100, 50, 50, 0, 0, mark);
        assertEq(divisible.actualNav, 200);
        assertEq(divisible.benchmarkNav, 200);
        assertEq(divisible.flowQuote, 100);
        assertEq(divisible.actualMint, 50);
        assertEq(divisible.syntheticMint, 50);
        assertEq(divisible.actualRemainder, 0);
        assertEq(divisible.syntheticRemainder, 0);
    }

    function test_markValidationRejectsNonpositiveStaleFutureAndIncompatibleEvidence() public {
        CommonMark memory mark = _mark();
        harness.validateMark(mark, 6);

        mark.mark0 = 0;
        vm.expectRevert(ReturnAccounting.InvalidMark.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.mark1 = 0;
        vm.expectRevert(ReturnAccounting.InvalidMark.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.markDecimals = 37;
        vm.expectRevert(ReturnAccounting.UnsupportedDecimals.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.quoteDecimals = 37;
        vm.expectRevert(ReturnAccounting.UnsupportedDecimals.selector);
        harness.validateMark(mark, 37);
        mark = _mark();
        mark.sourceIdentity = bytes32(0);
        vm.expectRevert(ReturnAccounting.InvalidSourceIdentity.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.observedAt = 0;
        vm.expectRevert(ReturnAccounting.InvalidMarkTime.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.maxAge = 0;
        vm.expectRevert(ReturnAccounting.InvalidMarkTime.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.observedAt = 1001;
        vm.expectRevert(ReturnAccounting.FutureMark.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.observedAt = 899;
        vm.expectRevert(ReturnAccounting.StaleMark.selector);
        harness.validateMark(mark, 6);
        mark = _mark();
        mark.quoteDecimals = 5;
        vm.expectRevert(ReturnAccounting.QuoteDecimalsMismatch.selector);
        harness.validateMark(mark, 6);

        mark = _mark();
        mark.observedAt = 899;
        vm.expectRevert(ReturnAccounting.StaleMark.selector);
        harness.inceptionDeposit(1, 1, 0, 0, mark);
    }

    function test_accountingRejectsZeroInceptionFlowNavAndMint() public {
        CommonMark memory mark = _mark();
        mark.markDecimals = 0;
        mark.quoteDecimals = 0;
        vm.expectRevert(ReturnAccounting.InvalidInception.selector);
        harness.inceptionDeposit(0, 1, 0, 0, mark);
        vm.expectRevert(ReturnAccounting.InvalidInception.selector);
        harness.inceptionDeposit(1, 0, 0, 0, mark);
        vm.expectRevert(ReturnAccounting.InvalidInception.selector);
        harness.inceptionDeposit(1, 1, 36, 36, mark);
        vm.expectRevert(ReturnAccounting.InvalidInception.selector);
        harness.openingPerShare(1, 0, 0);

        vm.expectRevert(ReturnAccounting.ZeroSupply.selector);
        harness.laterDeposit(100, 100, 100, 100, 0, 100, 1, 1, 0, 0, mark);
        vm.expectRevert(ReturnAccounting.ZeroNav.selector);
        harness.laterDeposit(0, 0, 100, 100, 100, 100, 1, 1, 36, 36, mark);
        vm.expectRevert(ReturnAccounting.ZeroFlow.selector);
        harness.laterDeposit(100, 100, 100, 100, 100, 100, 0, 0, 0, 0, mark);
        vm.expectRevert(ReturnAccounting.ZeroMint.selector);
        harness.laterDeposit(100, 100, 100, 100, 100, 100, 1, 0, 0, 0, mark);
    }

    function _mark() internal view returns (CommonMark memory mark) {
        mark.mark0 = 1;
        mark.mark1 = 1;
        mark.quoteDecimals = 6;
        mark.sourceIdentity = bytes32(uint256(0x1234));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;
    }
}
