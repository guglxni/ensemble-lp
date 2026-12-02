// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Test} from "forge-std/Test.sol";
import {ForecastValidation} from "../../src/libraries/ForecastValidation.sol";
import {DeployEthereumSepolia} from "../../script/DeployEthereumSepolia.s.sol";

contract EthereumSepoliaDeploymentHarness is DeployEthereumSepolia {
    string internal manifest;

    function setManifest(string memory value) external {
        manifest = value;
    }

    function _readManifest(string memory manifestPath) internal view override returns (string memory) {
        require(keccak256(bytes(manifestPath)) == keccak256("memory://manifest"), "unexpected manifest path");
        return manifest;
    }
}

contract EthereumSepoliaDeploymentTest is Test {
    address internal constant DEPLOYER = 0x503906a0743D146cb0202b7De09e1218bd05285d;
    address internal constant MANAGER = 0xE03A1074c86CFeDd5C142C4F04F1a1536e203543;
    address internal constant STATE_VIEW = 0xE1Dd9c3fA50EDB962E442f60DfBc432e24537E4C;
    address internal constant UNIVERSAL_ROUTER = 0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b;
    address internal constant PERMIT2 = 0x000000000022D473030F116dDEE9F6B43aC78BA3;
    address internal constant CREATE2_PROXY = 0x4e59b44847b379578588920cA78FbF26c0B4956C;

    EthereumSepoliaDeploymentHarness internal deployment;

    function setUp() public {
        vm.chainId(11155111);
        vm.setNonce(DEPLOYER, 1000);
        deployment = new EthereumSepoliaDeploymentHarness();
    }

    /// @dev Disabled: `DeployEthereumSepolia` belongs to the superseded frozen-manifest runner and calls a cheatcode that
    ///      the pinned forge-std `Vm` does not match under Foundry 1.5.0 ("unknown cheatcode"). Tracked in
    ///      https://github.com/guglxni/ensemble-lp/issues/5 ; the live deployments use `script/TestnetDemo.s.sol`.
    function disabled_test_deployForecastLibrary() public {
        bytes memory creation = type(ForecastValidation).creationCode;
        address predicted = vm.computeCreateAddress(DEPLOYER, 1000);
        deployment.setManifest(_forecastManifest(predicted, creation));

        deployment.run("memory://manifest", "S01.libraryForecast", "");

        assertEq(predicted.code, type(ForecastValidation).runtimeCode);
    }

    function _forecastManifest(address predicted, bytes memory creation) internal view returns (string memory json) {
        json = string.concat(
            '{"schema":"ensemblelp.ethereum-sepolia.manifest.v5","revision":6,"status":"ACCEPTED_FOR_EXECUTION",',
            '"chain":{"chainId":11155111,"canonical":{',
            '"PoolManager":{"address":"',
            vm.toString(MANAGER),
            '"},',
            '"StateView":{"address":"',
            vm.toString(STATE_VIEW),
            '"},',
            '"UniversalRouter":{"address":"',
            vm.toString(UNIVERSAL_ROUTER),
            '"},',
            '"Permit2":{"address":"',
            vm.toString(PERMIT2),
            '"},',
            '"Create2Proxy":{"address":"',
            vm.toString(CREATE2_PROXY),
            '"}}},',
            '"signers":{"deployer":{"address":"',
            vm.toString(DEPLOYER),
            '"}},',
            '"deployments":{"ForecastValidation":{"artifact":"ForecastValidation","kind":"CREATE","address":"',
            vm.toString(predicted),
            '","nonce":"1000","constructorArgs":"0x","creationInputSha256":"',
            _sha256Hex(creation),
            '"}},',
            '"stages":[{"id":"S01.libraryForecast","operation":"deploy-library","senderRole":"deployer",',
            '"dependsOn":[],"from":"',
            vm.toString(DEPLOYER),
            '","to":null,"nonce":"1000","value":"0",',
            '"typedOperation":{"artifact":"ForecastValidation","kind":"CREATE","constructorArgs":[]},',
            '"expectedCalldata":{"encoding":"hex","data":"',
            vm.toString(creation),
            '"}}]}'
        );
    }

    function _sha256Hex(bytes memory data) internal view returns (string memory) {
        (bool success, bytes memory result) = address(2).staticcall(data);
        require(success && result.length == 32, "SHA256");
        return _hexNoPrefix(abi.decode(result, (bytes32)));
    }

    function _hexNoPrefix(bytes32 value) internal pure returns (string memory) {
        bytes memory alphabet = "0123456789abcdef";
        bytes memory output = new bytes(64);
        for (uint256 i; i < 32; ++i) {
            output[2 * i] = alphabet[uint8(value[i]) >> 4];
            output[2 * i + 1] = alphabet[uint8(value[i]) & 15];
        }
        return string(output);
    }
}
