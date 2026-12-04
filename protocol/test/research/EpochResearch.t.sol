// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {
    EpochReplayBallot,
    BrevisEpochReceipt,
    OperatorSet,
    IOperatorDirectory
} from "../../src/research/EpochEvidence.sol";
import {ConfidentialForecast, ICohortTaskManager} from "../../src/research/ConfidentialForecast.sol";

/// Deterministic plaintext arithmetic for the host contract test only.
contract LocalTasks is ICohortTaskManager {
    mapping(uint256 handle => uint256) public value;
    mapping(uint256 handle => bool) public disclosed;
    uint256 serial;
    address public sender;

    function batchVerifyInputs(Input[] calldata input, address account, bytes calldata signature)
        external
        returns (uint256[] memory handles)
    {
        require(keccak256(signature) == keccak256("fixture"));
        sender = account;
        handles = new uint256[](input.length);
        for (uint256 i; i < input.length; ++i) {
            require(input[i].ctHash <= 255);
            handles[i] = ++serial;
            value[serial] = input[i].ctHash;
        }
    }

    function createTask(uint8 resultType, uint8 op, uint256[] memory input, uint256[] memory args)
        external
        returns (uint256 handle)
    {
        require(resultType == 3);
        handle = ++serial;
        if (op == 26) value[handle] = args[0];
        else if (op == 2) value[handle] = value[input[0]];
        else if (op == 8) value[handle] = value[input[0]] + value[input[1]];
        else if (op == 24) value[handle] = value[input[0]] == value[input[1]] ? 1 : 0;
        else if (op == 4) value[handle] = value[input[0]] == 1 ? value[input[1]] : value[input[2]];
        else revert();
    }
    function allow(uint256, address) external pure {}

    function allowGlobal(uint256 handle) external {
        disclosed[handle] = true;
    }
}

contract EpochResearchTest is Test, IOperatorDirectory {
    bytes32 constant TASK = keccak256("test epoch");
    bytes32 constant RESULT = keccak256("test result");

    function getMembers(OperatorSet memory) public pure returns (address[] memory members) {
        members = new address[](3);
        for (uint160 i; i < 3; ++i) {
            members[i] = address(i + 10);
        }
    }

    function testFrozenOperatorSetVotesOnceAndRequiresQuorum() public {
        EpochReplayBallot ballot =
            new EpochReplayBallot(this, OperatorSet(address(this), 1), TASK, block.timestamp + 120);
        vm.expectRevert();
        ballot.attest(TASK, RESULT);
        vm.startPrank(address(10));
        ballot.attest(TASK, RESULT);
        ballot.attest(TASK, RESULT);
        vm.expectRevert();
        ballot.attest(TASK, TASK);
        vm.stopPrank();
        assertEq(ballot.votes(RESULT), 1);
        vm.prank(address(11));
        ballot.attest(TASK, RESULT);
        assertEq(ballot.agreedResult(), 0);
        vm.prank(address(12));
        ballot.attest(TASK, RESULT);
        assertEq(ballot.agreedResult(), RESULT);
        vm.warp(block.timestamp + 120);
        vm.expectRevert();
        ballot.attest(TASK, RESULT);
    }

    function testProofCallbackBindsSenderCircuitTaskAndResult() public {
        bytes32 circuit = keccak256("fixture circuit");
        BrevisEpochReceipt receipt = new BrevisEpochReceipt(address(this), circuit, TASK);
        bytes memory output = abi.encode(TASK, RESULT);
        vm.expectRevert();
        vm.prank(address(123));
        receipt.brevisCallback(circuit, output);
        vm.expectRevert();
        receipt.brevisCallback(TASK, output);
        vm.expectRevert();
        receipt.brevisCallback(circuit, abi.encode(RESULT, TASK));
        receipt.brevisCallback(circuit, output);
        receipt.brevisCallback(circuit, output);
        assertEq(receipt.provenResult(), RESULT);
        vm.expectRevert();
        receipt.brevisCallback(circuit, abi.encode(TASK, TASK));
    }

    function testSingleAggregateAndUniformFallback() public {
        LocalTasks tm = new LocalTasks();
        OperatorSet memory set;
        address[] memory roster = getMembers(set);
        ConfidentialForecast cohort = new ConfidentialForecast(tm, TASK, uint64(block.timestamp + 100), roster);
        ICohortTaskManager.Input[] memory bins = new ICohortTaskManager.Input[](5);
        for (uint256 j; j < 5; ++j) {
            bins[j] = ICohortTaskManager.Input(0, 0, 2);
        }
        bins[0].ctHash = 95;
        for (uint256 i; i < 3; ++i) {
            vm.prank(roster[i]);
            cohort.submit(TASK, bins, "fixture");
            assertEq(tm.sender(), roster[i]);
            assertFalse(tm.disclosed(cohort.totals(0)));
            vm.expectRevert();
            vm.prank(roster[i]);
            cohort.submit(TASK, bins, "fixture");
            // Subsequent submissions are invalid and must each contribute the uniform vector.
            bins[0].ctHash = 255;
        }
        vm.expectRevert();
        cohort.publish();
        vm.warp(block.timestamp + 100);
        cohort.publish();
        assertEq(tm.value(cohort.totals(0)), 136);
        uint256 total;
        for (uint256 i; i < 5; ++i) {
            assertTrue(tm.disclosed(cohort.totals(i)));
            total += tm.value(cohort.totals(i));
        }
        assertEq(total, 300);
        vm.expectRevert();
        cohort.publish();
    }
}
