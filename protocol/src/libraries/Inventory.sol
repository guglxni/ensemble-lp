// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {DepositEvidence} from "../types/VaultTypes.sol";

library Inventory {
    struct State {
        uint256 cash0;
        uint256 cash1;
        uint256 passiveBasket0;
        uint256 passiveBasket1;
        uint256 benchmarkShares;
        uint256 actualRemainderTotal;
        uint256 syntheticRemainderTotal;
        uint64 generation;
        bytes32 inceptionHash;
        bool comparatorAvailable;
    }

    error NonemptyInventory();
    error UnsupportedInventory();
    error ComparatorUnavailable();

    function requireCashOnly(State storage state, uint256 actualCash0, uint256 actualCash1) internal view {
        if (state.cash0 != actualCash0 || state.cash1 != actualCash1) revert UnsupportedInventory();
    }

    function initialize(State storage state, uint256 amount0, uint256 amount1, uint256 shares, bytes32 inceptionHash)
        internal
    {
        if (
            state.cash0 != 0 || state.cash1 != 0 || state.passiveBasket0 != 0 || state.passiveBasket1 != 0
                || state.benchmarkShares != 0 || state.actualRemainderTotal != 0 || state.syntheticRemainderTotal != 0
                || state.inceptionHash != bytes32(0) || state.comparatorAvailable
        ) revert NonemptyInventory();
        state.cash0 = amount0;
        state.cash1 = amount1;
        state.passiveBasket0 = amount0;
        state.passiveBasket1 = amount1;
        state.benchmarkShares = shares;
        state.actualRemainderTotal = 0;
        state.syntheticRemainderTotal = 0;
        state.generation += 1;
        state.inceptionHash = inceptionHash;
        state.comparatorAvailable = true;
    }

    function recordLater(State storage state, uint256 amount0, uint256 amount1, DepositEvidence memory evidence)
        internal
    {
        if (!state.comparatorAvailable || state.inceptionHash == bytes32(0)) revert ComparatorUnavailable();
        state.cash0 += amount0;
        state.cash1 += amount1;
        state.passiveBasket0 += amount0;
        state.passiveBasket1 += amount1;
        state.benchmarkShares += evidence.syntheticMint;
        state.actualRemainderTotal += evidence.actualRemainder;
        state.syntheticRemainderTotal += evidence.syntheticRemainder;
    }
}
