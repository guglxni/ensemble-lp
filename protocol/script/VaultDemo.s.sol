// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";

/// @notice Exactly collectible local claim fixture. It is not a production claim adapter.
contract LocalVaultClaimSource {
    error ClaimTransferFailed();

    function collect(bytes32, Currency currency, uint256 expectedAmount) external returns (uint256) {
        if (!IERC20Minimal(Currency.unwrap(currency)).transfer(msg.sender, expectedAmount)) {
            revert ClaimTransferFailed();
        }
        return expectedAmount;
    }
}

/// @notice Read-only exposure of the pinned StateLibrary calls used by the independent oracle.
contract LocalVaultStateReader {
    function getSlot0(IPoolManager manager, PoolId poolId)
        external
        view
        returns (uint160 sqrtPriceX96, int24 tick, uint24 protocolFee, uint24 lpFee)
    {
        return StateLibrary.getSlot0(manager, poolId);
    }

    function getPositionInfo(
        IPoolManager manager,
        PoolId poolId,
        address owner,
        int24 tickLower,
        int24 tickUpper,
        bytes32 salt
    ) external view returns (uint128 liquidity, uint256 feeGrowthInside0LastX128, uint256 feeGrowthInside1LastX128) {
        return StateLibrary.getPositionInfo(manager, poolId, owner, tickLower, tickUpper, salt);
    }

    function getFeeGrowthInside(IPoolManager manager, PoolId poolId, int24 tickLower, int24 tickUpper)
        external
        view
        returns (uint256 feeGrowthInside0X128, uint256 feeGrowthInside1X128)
    {
        return StateLibrary.getFeeGrowthInside(manager, poolId, tickLower, tickUpper);
    }
}

/// @notice Namespace for the script-only fixtures; deployment is driven by the owned Python runner.
contract VaultDemo is Script {
    function run() external pure {
        revert("use tools/vault_demo/local_vault_demo.py");
    }
}
