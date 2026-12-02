// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {DirectExitExecution} from "../../src/libraries/DirectExitExecution.sol";
import {DirectExitOperation} from "../../src/types/DirectExitTypes.sol";
import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";

interface VaultDemoNegativeStateReader {
    function negativeStateHash() external view returns (bytes32);
}

contract VaultDemoDirectLibraryCaller {
    function execute(IPoolManager manager, address hook, DirectExitOperation memory operation, bytes32 digest)
        external
    {
        DirectExitExecution.execute(manager, hook, operation, digest);
    }
}

/// @notice Captures the actual nested revert while paying the outer claim exactly once.
contract VaultDemoReentrantClaimSource {
    MockERC20 internal immutable _token0;
    MockERC20 internal immutable _token1;
    address internal immutable _router;
    EnsembleVault public reentryVault;
    bytes public reentryCall;
    VaultDemoNegativeStateReader internal _stateReader;
    bool public nestedOk;
    bytes public nestedResult;
    bytes32 public nestedPreState;
    bytes32 public nestedPostState;

    constructor(MockERC20 token0_, MockERC20 token1_, address router_) {
        _token0 = token0_;
        _token1 = token1_;
        _router = router_;
    }

    function configureReentry(EnsembleVault vault_, bytes calldata encodedCall, address stateReader) external {
        reentryVault = vault_;
        reentryCall = encodedCall;
        _stateReader = VaultDemoNegativeStateReader(stateReader);
    }

    function collect(bytes32, Currency currency, uint256 expectedAmount) external returns (uint256) {
        nestedPreState = _stateReader.negativeStateHash();
        (nestedOk, nestedResult) = address(reentryVault).call(reentryCall);
        nestedPostState = _stateReader.negativeStateHash();
        MockERC20 named = Currency.unwrap(currency) == address(_token0) ? _token0 : _token1;
        named.mint(_router, expectedAmount);
        return expectedAmount;
    }
}
