// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

/// ABI subset for the CoFHE batch-input TaskManager generation (security zone 0).
interface ICohortTaskManager {
    struct Input {
        uint256 ctHash;
        uint8 securityZone;
        uint8 utype;
    }

    function batchVerifyInputs(Input[] calldata inputs, address sender, bytes calldata signature)
        external
        returns (uint256[] memory);
    function createTask(uint8 resultType, uint8 operation, uint256[] memory inputs, uint256[] memory arguments)
        external
        returns (uint256);
    function allow(uint256 handle, address account) external;
    function allowGlobal(uint256 handle) external;
}

/// Single-release shadow cohort. Each curator privately assigns 95 points across five bins.
/// Add one reserved point per bin for a positive percentage vector. Invalid sums select uniform.
contract ConfidentialForecast {
    uint8 private constant U8 = 2;
    uint8 private constant U16 = 3;
    uint8 private constant CAST = 2;
    uint8 private constant SELECT = 4;
    uint8 private constant ADD = 8;
    uint8 private constant EQ = 24;
    uint8 private constant CONSTANT = 26;

    ICohortTaskManager public immutable manager;
    bytes32 public immutable epochIdentity;
    uint64 public immutable submitUntil;
    uint8 public immutable cohortSize;
    mapping(address curator => bool) public eligible;
    mapping(address curator => bool) public submitted;
    uint256[5] public totals;
    uint8 public submissions;
    bool public released;

    event AggregateReleased(bytes32 indexed epochIdentity, uint256[5] totals, uint8 cohortSize);
    error InvalidCohort();
    error InvalidSubmission();

    constructor(ICohortTaskManager tm, bytes32 identity, uint64 deadline, address[] memory cohort) {
        if (
            address(tm).code.length == 0 || identity == 0 || deadline <= block.timestamp || cohort.length < 3
                || cohort.length > 32
        ) revert InvalidCohort();
        manager = tm;
        epochIdentity = identity;
        submitUntil = deadline;
        cohortSize = uint8(cohort.length);
        for (uint256 i; i < cohort.length; ++i) {
            if (cohort[i] == address(0) || eligible[cohort[i]]) revert InvalidCohort();
            eligible[cohort[i]] = true;
        }
    }

    function submit(bytes32 identity, ICohortTaskManager.Input[] calldata bins, bytes calldata proof) external {
        if (
            identity != epochIdentity || !eligible[msg.sender] || submitted[msg.sender]
                || block.timestamp >= submitUntil || bins.length != 5
        ) revert InvalidSubmission();
        for (uint256 i; i < 5; ++i) {
            if (bins[i].utype != U8 || bins[i].securityZone != 0) revert InvalidSubmission();
        }
        submitted[msg.sender] = true;
        uint256[] memory handles = manager.batchVerifyInputs(bins, msg.sender, proof);
        if (handles.length != 5) revert InvalidSubmission();
        uint256 sum = _constant(0);
        for (uint256 i; i < 5; ++i) {
            uint256[] memory castArgs = new uint256[](1);
            castArgs[0] = U16;
            uint256[] memory input = new uint256[](1);
            input[0] = handles[i];
            handles[i] = manager.createTask(U16, CAST, input, castArgs);
            sum = _binary(ADD, sum, handles[i]);
        }
        uint256 valid = _binary(EQ, sum, _constant(95));
        uint256 uniform = _constant(20);
        uint256 unit = _constant(1);
        for (uint256 i; i < 5; ++i) {
            uint256[] memory selectArgs = new uint256[](3);
            selectArgs[0] = valid;
            selectArgs[1] = _binary(ADD, handles[i], unit);
            selectArgs[2] = uniform;
            uint256 points = manager.createTask(U16, SELECT, selectArgs, new uint256[](0));
            uint256 total = submissions == 0 ? points : _binary(ADD, totals[i], points);
            manager.allow(total, address(this));
            totals[i] = total;
        }
        ++submissions;
    }

    function publish() external {
        if (released || submissions != cohortSize || block.timestamp < submitUntil) revert InvalidCohort();
        released = true;
        for (uint256 i; i < 5; ++i) {
            manager.allowGlobal(totals[i]);
        }
        emit AggregateReleased(epochIdentity, totals, cohortSize);
    }

    function _constant(uint256 value) private returns (uint256) {
        uint256[] memory args = new uint256[](3);
        args[0] = value;
        args[1] = U16;
        return manager.createTask(U16, CONSTANT, new uint256[](0), args);
    }

    function _binary(uint8 op, uint256 left, uint256 right) private returns (uint256) {
        uint256[] memory inputs = new uint256[](2);
        inputs[0] = left;
        inputs[1] = right;
        return manager.createTask(U16, op, inputs, new uint256[](0));
    }
}
