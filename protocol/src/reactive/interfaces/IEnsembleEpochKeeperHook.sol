// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {EpochConfig, EpochState} from "../../types/EnsembleTypes.sol";

interface IEnsembleEpochKeeperHook {
    function poolId() external view returns (bytes32);
    function getConfigHash(uint64 epoch) external view returns (bytes32);
    function getState() external view returns (EpochState memory);
    function getConfig() external view returns (EpochConfig memory);
    function requestClose() external;
    function finalizeManual() external;
}
