// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

import {ResearchRevenue} from "../src/research/ResearchRevenue.sol";
import {Script} from "forge-std/Script.sol";
import {
    BrevisEpochReceipt,
    EpochReplayBallot,
    IOperatorDirectory,
    OperatorSet
} from "../src/research/EpochEvidence.sol";
import {ConfidentialForecast, ICohortTaskManager} from "../src/research/ConfidentialForecast.sol";
import {TestnetTreasury, IERC20} from "../src/research/TestnetTreasury.sol";

/// Deploy one experiment at a time. All inputs below are public deployment metadata.
contract DeployResearch is Script {
    function _checkChain() private view {
        require(block.chainid == vm.envUint("RESEARCH_CHAIN_ID"), "wrong configured chain");
        require(
            block.chainid == 11155111 || block.chainid == 84532 || block.chainid == 1301 || block.chainid == 421614
                || block.chainid == 763373,
            "unsupported testnet"
        );
    }

    function _provider(string memory role) private view returns (address target) {
        target = vm.envAddress(role);
        require(
            target.code.length > 0 && target.codehash == vm.envBytes32(string.concat(role, "_CODEHASH")),
            "provider runtime mismatch"
        );
    }

    function deployProof() external returns (BrevisEpochReceipt instance) {
        _checkChain();
        address request = _provider("BREVIS_REQUEST");
        bytes32 vk = vm.envBytes32("CIRCUIT_VK");
        bytes32 task = vm.envBytes32("EPOCH_TASK");
        vm.startBroadcast();
        instance = new BrevisEpochReceipt(request, vk, task);
        vm.stopBroadcast();
    }

    function deployBallot() external returns (EpochReplayBallot instance) {
        _checkChain();
        IOperatorDirectory directory = IOperatorDirectory(_provider("ALLOCATION_MANAGER"));
        uint256 setId = vm.envUint("OPERATOR_SET_ID");
        require(setId <= type(uint32).max, "invalid set ID");
        OperatorSet memory set = OperatorSet(vm.envAddress("AVS_ADDRESS"), uint32(setId));
        bytes32 task = vm.envBytes32("EPOCH_TASK");
        uint256 deadline = vm.envUint("VOTING_DEADLINE");
        vm.startBroadcast();
        instance = new EpochReplayBallot(directory, set, task, deadline);
        vm.stopBroadcast();
    }

    function deployCohort() external returns (ConfidentialForecast instance) {
        _checkChain();
        ICohortTaskManager tm = ICohortTaskManager(_provider("COFHE_TASK_MANAGER"));
        bytes32 identity = vm.envBytes32("EPOCH_IDENTITY");
        address[] memory roster = vm.envAddress("CURATOR_ADDRESSES", ",");
        uint256 deadline = vm.envUint("SUBMISSION_DEADLINE");
        require(deadline <= type(uint64).max, "invalid deadline");
        vm.startBroadcast();
        instance = new ConfidentialForecast(tm, identity, uint64(deadline), roster);
        vm.stopBroadcast();
    }

    function deployRevenue() external returns (ResearchRevenue instance) {
        _checkChain();
        address payable budget = payable(vm.envAddress("RESEARCH_BUDGET"));
        IERC20 token = IERC20(_provider("REVENUE_TOKEN"));
        vm.startBroadcast();
        instance = new ResearchRevenue(budget, token);
        vm.stopBroadcast();
    }

    function deployTreasury() external returns (TestnetTreasury instance) {
        _checkChain();
        address operator = vm.envAddress("TREASURY_OPERATOR");
        address receiver = vm.envAddress("DESTINATION_RECEIVER");
        address output = vm.envAddress("DESTINATION_USDC");
        IERC20 token = IERC20(_provider("SOURCE_USDC"));
        address circle = _provider("TOKEN_MESSENGER_V2");
        address spoke = _provider("SPOKE_POOL");
        require(
            block.chainid == 84532 && address(token) == 0x036CbD53842c5426634e7929541eC2318f3dCF7e
                && output == 0x75faf114eafb1BDbe2F0316DF893fd58CE46AA4d
                && circle == 0x8FE6B999Dc680CcFDD5Bf7EB0974218be2542DAA
                && spoke == 0x82B564983aE7274c86695917BBf8C99ECb6F0F8F,
            "wrong testnet USDC route"
        );
        vm.startBroadcast();
        instance = new TestnetTreasury(operator, receiver, token, output, circle, spoke);
        vm.stopBroadcast();
    }
}
