// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

library CommitReveal {
    error TimestampOverflow();

    function checkedTimestamp(uint256 timestamp) internal pure returns (uint64) {
        if (timestamp > type(uint64).max) revert TimestampOverflow();
        // The explicit range check above makes this cast safe.
        // forge-lint: disable-next-line(unsafe-typecast)
        return uint64(timestamp);
    }

    function checkedAdd(uint64 a, uint64 b) internal pure returns (uint64) {
        if (a > type(uint64).max - b) revert TimestampOverflow();
        return a + b;
    }

    // Canonical ABI hashing is part of the cross-implementation contract.
    // forge-lint: disable-next-item(asm-keccak256)
    function rosterHash(address[2] memory curators, uint256[2] memory weights) internal pure returns (bytes32) {
        return keccak256(abi.encode(curators, weights));
    }

    // Canonical ABI hashing binds the complete policy identity.
    // forge-lint: disable-next-item(asm-keccak256)
    function policyDigest(
        bytes32 poolId,
        uint64 epoch,
        bytes32 gridHash,
        bytes32 rosterHash_,
        uint256[5] memory aggregateQWad,
        bytes32 configHash
    ) internal pure returns (bytes32) {
        return keccak256(abi.encode(poolId, epoch, gridHash, rosterHash_, aggregateQWad, configHash));
    }
}
