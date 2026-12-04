// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

struct OperatorSet {
    address avs;
    uint32 id;
}

interface IOperatorDirectory {
    function getMembers(OperatorSet calldata set) external view returns (address[] memory);
}

/// One fixed epoch task, with separately attributable proof and operator results.
/// The task is keccak256(abi.encode(version, sourceChainId, hook, poolId, epoch, configHash,
/// finalizedBlockHash, transactionHash, logIndex)). The verifier circuit must bind every public input.
contract BrevisEpochReceipt {
    address public immutable verifier;
    bytes32 public immutable circuit;
    bytes32 public immutable task;
    bytes32 public provenResult;

    error InvalidProof();
    event ReceiptVerified(bytes32 indexed task, bytes32 indexed result);

    constructor(address request, bytes32 circuitHash, bytes32 taskHash) {
        if (request.code.length == 0 || circuitHash == 0 || taskHash == 0) revert InvalidProof();
        verifier = request;
        circuit = circuitHash;
        task = taskHash;
    }

    function brevisCallback(bytes32 vkHash, bytes calldata output) external {
        if (msg.sender != verifier || vkHash != circuit || output.length != 64) revert InvalidProof();
        (bytes32 provenTask, bytes32 result) = abi.decode(output, (bytes32, bytes32));
        if (provenTask != task || result == 0) revert InvalidProof();
        if (result == provenResult) return;
        if (provenResult != 0) revert InvalidProof();
        provenResult = result;
        emit ReceiptVerified(task, result);
    }
}

/// Shadow replay ballot for an existing EigenLayer operator set, frozen at construction.
/// Operators submit their replay digest from their registered address. One vote per member.
contract EpochReplayBallot {
    bytes32 public immutable task;
    uint256 public immutable deadline;
    uint256 public immutable quorum;
    uint256 public immutable snapshotBlock;
    address public immutable directory;
    address public immutable avs;
    uint32 public immutable setId;
    mapping(address operator => bool) public eligible;
    mapping(address operator => bytes32 result) public vote;
    mapping(bytes32 result => uint256 count) public votes;
    bytes32 public agreedResult;

    error InvalidBallot();
    event ReplayAttested(bytes32 indexed task, address indexed operator, bytes32 indexed result);
    event QuorumReached(bytes32 indexed task, bytes32 indexed result);

    constructor(IOperatorDirectory manager, OperatorSet memory set, bytes32 taskHash, uint256 expires) {
        if (taskHash == 0 || expires <= block.timestamp || set.avs == address(0)) revert InvalidBallot();
        address[] memory members = manager.getMembers(set);
        if (members.length < 3 || members.length > 32) revert InvalidBallot();
        for (uint256 i; i < members.length; ++i) {
            address member = members[i];
            if (member == address(0) || eligible[member]) revert InvalidBallot();
            eligible[member] = true;
        }
        task = taskHash;
        snapshotBlock = block.number;
        directory = address(manager);
        avs = set.avs;
        setId = set.id;
        quorum = 2 * members.length / 3 + 1;
        deadline = expires;
    }

    function attest(bytes32 expectedTask, bytes32 result) external {
        if (expectedTask != task || !eligible[msg.sender] || block.timestamp >= deadline || result == 0) {
            revert InvalidBallot();
        }
        if (vote[msg.sender] == result) return;
        if (vote[msg.sender] != 0) revert InvalidBallot();
        vote[msg.sender] = result;
        emit ReplayAttested(task, msg.sender, result);
        if (++votes[result] == quorum) {
            agreedResult = result;
            emit QuorumReached(task, result);
        }
    }
}
