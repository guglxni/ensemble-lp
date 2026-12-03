// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

uint256 constant LASNA_CHAIN_ID = 5318007;
address constant SYSTEM = 0x8888888888888888888888888888888888888888;
address constant CRON_EMITTER = 0x0000000000000000000000000000000000fffFfF;
uint256 constant CRON100_TOPIC_0 = 0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70;
uint256 constant REACTIVE_IGNORE = 0xa65f96fc951c35ead38878e0f0b7a3c744a6f5ccc1476b313353ce31712313ad;
uint64 constant CALLBACK_GAS_LIMIT = 2_500_000;
string constant KEEP_EPOCH_SIGNATURE = "keepEpoch(address,address,uint64,bytes32,bytes32)";
bytes4 constant KEEP_EPOCH_SELECTOR = 0xeecbeb07;
bytes32 constant REACTIVE_KEEPER_DOMAIN = keccak256("ENSEMBLELP_REACTIVE_EPOCH_KEEPER_V1");

interface IPayableMinimal {
    function debt(address account) external view returns (uint256);
    function reserves(address account) external view returns (uint256);
}

interface ISystemContractMinimal is IPayableMinimal {
    struct CallbackConfiguration_V_1_0 {
        uint256 chainId;
        address recipient;
        uint64 gasLimit;
        bytes payload;
    }

    function subscribe(
        uint256 chainId,
        address contractAddress,
        uint256 topic0,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3
    ) external;

    function unsubscribe(
        uint256 chainId,
        address contractAddress,
        uint256 topic0,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3
    ) external;

    function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config) external;
}

struct OmniLogRecord {
    uint256 chainId;
    address contractAddress;
    uint256 topic0;
    uint256 topic1;
    uint256 topic2;
    uint256 topic3;
    bytes data;
    uint256 blockNumber;
    uint256 opCode;
    uint256 blockHash;
    uint256 txHash;
    uint256 logIndex;
}
