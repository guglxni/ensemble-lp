// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {Script} from "forge-std/Script.sol";
import {ForecastValidation} from "../src/libraries/ForecastValidation.sol";

contract DeployEthereumSepolia is Script {
    error WrongChain(uint256 actual);
    error InvalidManifest(string field);
    error UnknownStage(string stageId);
    error DeploymentMismatch(string field);

    function run(string calldata manifestPath, string calldata stageId, string calldata privateSaltPath) external {
        require(bytes(privateSaltPath).length == 0, "private salt path is not used by this stage");
        string memory json = _readManifest(manifestPath);
        _validateCommon(json);
        require(keccak256(bytes(stageId)) == keccak256("S01.libraryForecast"), UnknownStage(stageId));
        _validateStage(json, stageId);

        vm.startBroadcast(_address(json, ".signers.deployer.address"));
        address deployed = _create(type(ForecastValidation).creationCode);
        vm.stopBroadcast();

        bytes memory creation = type(ForecastValidation).creationCode;
        address predicted = vm.computeCreateAddress(_address(json, ".signers.deployer.address"), 1000);
        require(deployed == predicted, DeploymentMismatch("address"));
        require(
            predicted == _address(json, ".deployments.ForecastValidation.address"),
            DeploymentMismatch("manifest address")
        );
        require(
            keccak256(creation) == keccak256(vm.parseJsonBytes(json, ".stages[0].expectedCalldata.data")),
            DeploymentMismatch("calldata")
        );
        require(
            keccak256(bytes(_sha256Hex(creation)))
                == keccak256(bytes(_string(json, ".deployments.ForecastValidation.creationInputSha256"))),
            DeploymentMismatch("creation hash")
        );
    }

    function _validateCommon(string memory json) internal view {
        require(block.chainid == 11155111, WrongChain(block.chainid));
        require(
            keccak256(bytes(_string(json, ".schema"))) == keccak256("ensemblelp.ethereum-sepolia.manifest.v5"),
            InvalidManifest("schema")
        );
        require(vm.parseJsonUint(json, ".revision") == 6, InvalidManifest("revision"));
        require(
            keccak256(bytes(_string(json, ".status"))) == keccak256("ACCEPTED_FOR_EXECUTION"), InvalidManifest("status")
        );
        require(vm.parseJsonUint(json, ".chain.chainId") == 11155111, InvalidManifest("chainId"));
        require(
            _address(json, ".chain.canonical.PoolManager.address") == 0xE03A1074c86CFeDd5C142C4F04F1a1536e203543,
            InvalidManifest("PoolManager")
        );
        require(
            _address(json, ".chain.canonical.StateView.address") == 0xE1Dd9c3fA50EDB962E442f60DfBc432e24537E4C,
            InvalidManifest("StateView")
        );
        require(
            _address(json, ".chain.canonical.UniversalRouter.address") == 0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b,
            InvalidManifest("UniversalRouter")
        );
        require(
            _address(json, ".chain.canonical.Permit2.address") == 0x000000000022D473030F116dDEE9F6B43aC78BA3,
            InvalidManifest("Permit2")
        );
        require(
            _address(json, ".chain.canonical.Create2Proxy.address") == 0x4e59b44847b379578588920cA78FbF26c0B4956C,
            InvalidManifest("Create2Proxy")
        );
    }

    function _validateStage(string memory json, string memory stageId) internal pure {
        require(vm.parseJsonArrayLength(json, ".stages") == 1, InvalidManifest("stage count"));
        require(keccak256(bytes(_string(json, ".stages[0].id"))) == keccak256(bytes(stageId)), UnknownStage(stageId));
        require(
            keccak256(bytes(_string(json, ".stages[0].operation"))) == keccak256("deploy-library"),
            InvalidManifest("operation")
        );
        require(
            keccak256(bytes(_string(json, ".stages[0].senderRole"))) == keccak256("deployer"),
            InvalidManifest("senderRole")
        );
        require(
            _address(json, ".stages[0].from") == _address(json, ".signers.deployer.address"), InvalidManifest("from")
        );
        require(vm.parseJsonUint(json, ".stages[0].nonce") == 1000, InvalidManifest("nonce"));
        require(vm.parseJsonUint(json, ".stages[0].value") == 0, InvalidManifest("value"));
        require(
            keccak256(bytes(_string(json, ".stages[0].typedOperation.artifact"))) == keccak256("ForecastValidation"),
            InvalidManifest("artifact")
        );
        require(
            keccak256(bytes(_string(json, ".stages[0].typedOperation.kind"))) == keccak256("CREATE"),
            InvalidManifest("kind")
        );
    }

    function _readManifest(string memory manifestPath) internal view virtual returns (string memory) {
        return vm.readFile(manifestPath);
    }

    function _address(string memory json, string memory path) internal pure returns (address) {
        return vm.parseJsonAddress(json, path);
    }

    function _string(string memory json, string memory path) internal pure returns (string memory) {
        return vm.parseJsonString(json, path);
    }

    function _create(bytes memory creation) internal returns (address deployed) {
        assembly {
            deployed := create(0, add(creation, 32), mload(creation))
        }
        require(deployed != address(0), DeploymentMismatch("CREATE failed"));
    }

    function _sha256Hex(bytes memory data) internal view returns (string memory) {
        (bool success, bytes memory result) = address(2).staticcall(data);
        require(success && result.length == 32, DeploymentMismatch("SHA256"));
        bytes memory alphabet = "0123456789abcdef";
        bytes memory output = new bytes(64);
        bytes32 value = abi.decode(result, (bytes32));
        for (uint256 i; i < 32; ++i) {
            output[2 * i] = alphabet[uint8(value[i]) >> 4];
            output[2 * i + 1] = alphabet[uint8(value[i]) & 15];
        }
        return string(output);
    }
}
