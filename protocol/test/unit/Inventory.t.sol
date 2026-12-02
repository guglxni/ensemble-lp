// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {Inventory} from "../../src/libraries/Inventory.sol";
import {DepositEvidence} from "../../src/types/VaultTypes.sol";

contract InventoryHarness {
    Inventory.State internal state;

    function initialize(uint256 amount0, uint256 amount1, uint256 shares, bytes32 inceptionHash) external {
        Inventory.initialize(state, amount0, amount1, shares, inceptionHash);
    }

    function requireCashOnly(uint256 actualCash0, uint256 actualCash1) external view {
        Inventory.requireCashOnly(state, actualCash0, actualCash1);
    }

    function recordLater(uint256 amount0, uint256 amount1, DepositEvidence memory evidence) external {
        Inventory.recordLater(state, amount0, amount1, evidence);
    }

    function snapshot()
        external
        view
        returns (
            uint256 cash0,
            uint256 cash1,
            uint256 basket0,
            uint256 basket1,
            uint256 benchmarkShares,
            uint256 actualRemainderTotal,
            uint256 syntheticRemainderTotal,
            uint64 generation,
            bytes32 inceptionHash
        )
    {
        return (
            state.cash0,
            state.cash1,
            state.passiveBasket0,
            state.passiveBasket1,
            state.benchmarkShares,
            state.actualRemainderTotal,
            state.syntheticRemainderTotal,
            state.generation,
            state.inceptionHash
        );
    }

    function clearTokenAndBenchmarkState() external {
        state.cash0 = 0;
        state.cash1 = 0;
        state.passiveBasket0 = 0;
        state.passiveBasket1 = 0;
        state.benchmarkShares = 0;
        state.actualRemainderTotal = 0;
        state.syntheticRemainderTotal = 0;
        state.inceptionHash = bytes32(0);
        state.comparatorAvailable = false;
    }
}

contract InventoryTest is Test {
    bytes32 internal constant INCEPTION_HASH = bytes32(uint256(0xabcd));
    InventoryHarness internal harness;

    function setUp() public {
        harness = new InventoryHarness();
    }

    function test_inceptionRecordsExactTwoTokenBasketAndBenchmarkSupply() public {
        harness.initialize(3_000_000, 4_000_000, 7_000_000, INCEPTION_HASH);
        (
            uint256 cash0,
            uint256 cash1,
            uint256 basket0,
            uint256 basket1,
            uint256 benchmarkShares,
            uint256 actualRemainderTotal,
            uint256 syntheticRemainderTotal,
            uint64 generation,
            bytes32 inceptionHash
        ) = harness.snapshot();
        assertEq(cash0, 3_000_000);
        assertEq(cash1, 4_000_000);
        assertEq(basket0, 3_000_000);
        assertEq(basket1, 4_000_000);
        assertEq(benchmarkShares, 7_000_000);
        assertEq(actualRemainderTotal, 0);
        assertEq(syntheticRemainderTotal, 0);
        assertEq(generation, 1);
        assertEq(inceptionHash, INCEPTION_HASH);
    }

    function test_laterFlowUpdatesActualBasketAndSyntheticSupplyExactlyOnce() public {
        harness.initialize(3_000_000, 4_000_000, 7_000_000, INCEPTION_HASH);
        DepositEvidence memory evidence;
        evidence.benchmarkSupplyBefore = 7_000_000;
        evidence.syntheticMint = 500_000;
        evidence.actualRemainder = 3;
        evidence.syntheticRemainder = 7;
        harness.recordLater(10, 20, evidence);

        (uint256 cash0, uint256 cash1, uint256 basket0, uint256 basket1, uint256 benchmarkShares,,,,) =
            harness.snapshot();
        assertEq(cash0, 3_000_010);
        assertEq(cash1, 4_000_020);
        assertEq(basket0, 3_000_010);
        assertEq(basket1, 4_000_020);
        assertEq(benchmarkShares, 7_500_000);
        (,,,,, uint256 actualRemainderTotal, uint256 syntheticRemainderTotal,,) = harness.snapshot();
        assertEq(actualRemainderTotal, 3);
        assertEq(syntheticRemainderTotal, 7);
    }

    function test_cashOnlyInventoryRejectsUnrecordedRouterBalanceDelta() public {
        harness.initialize(3_000_000, 4_000_000, 7_000_000, INCEPTION_HASH);
        harness.requireCashOnly(3_000_000, 4_000_000);
        vm.expectRevert(Inventory.UnsupportedInventory.selector);
        harness.requireCashOnly(3_000_001, 4_000_000);
    }

    function test_reinceptionRequiresClearedInventoryAndCreatesFreshGeneration() public {
        harness.initialize(3_000_000, 4_000_000, 7_000_000, INCEPTION_HASH);
        vm.expectRevert(Inventory.NonemptyInventory.selector);
        harness.initialize(1, 1, 2, bytes32(uint256(0x9999)));

        harness.clearTokenAndBenchmarkState();
        harness.initialize(1, 1, 2, bytes32(uint256(0x9999)));
        (uint256 cash0, uint256 cash1, uint256 basket0, uint256 basket1, uint256 benchmarkShares,,,,) =
            harness.snapshot();
        assertEq(cash0, 1);
        assertEq(cash1, 1);
        assertEq(basket0, 1);
        assertEq(basket1, 1);
        assertEq(benchmarkShares, 2);
        (,,,,,,, uint64 generation, bytes32 inceptionHash) = harness.snapshot();
        assertEq(generation, 2);
        assertEq(inceptionHash, bytes32(uint256(0x9999)));
    }
}
