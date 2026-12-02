// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol";
import {IUnlockCallback} from "v4-core/src/interfaces/callback/IUnlockCallback.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {StateLibrary} from "v4-core/src/libraries/StateLibrary.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {DirectPositionRegistry} from "./libraries/DirectPositionRegistry.sol";
import {DirectExitExecution} from "./libraries/DirectExitExecution.sol";
import {DirectExitEvidenceLib} from "./libraries/DirectExitEvidence.sol";
import {DirectExitLegacy} from "./libraries/DirectExitLegacy.sol";
import {
    DIRECT_EXIT_DOMAIN,
    DIRECT_EXIT_SUPPORT_DOMAIN,
    DirectExitOperation,
    DirectExitReceipt,
    DirectExitRequest,
    ExitInventoryKind
} from "./types/DirectExitTypes.sol";
import {
    AllocationContext,
    AllocationPlan,
    AllocationRequest,
    DirectPositionOperation,
    DirectPositionReceipt,
    EpochState,
    PlannedPosition
} from "./types/EnsembleTypes.sol";
import {
    FIVE_RANGE_APPLY_DOMAIN,
    FIVE_RANGE_EVIDENCE_DOMAIN,
    FIVE_RANGE_REMOVE_DOMAIN,
    FiveRangeAllocationExecution,
    FiveRangeApplyOperation,
    FiveRangeApplyReceipt,
    FiveRangeRemoveOperation,
    FiveRangeRemovalReceipt,
    IEnsembleHookAllocationView
} from "./types/AllocationExecutionTypes.sol";

interface IEnsembleHookIdentity {
    function manager() external view returns (IPoolManager);
    function router() external view returns (address);
    function validateDirectPositionOperation(DirectPositionOperation memory operation) external view;
}

interface IEnsembleVaultIdentity {
    function router() external view returns (address);
    function hook() external view returns (address);
    function poolId() external view returns (bytes32);
    function token0() external view returns (address);
    function token1() external view returns (address);
}

interface IEnsembleHookExitCallback {
    function updateCenterPositionAfterExit(uint64 epoch, uint128 liquidityAfter) external;
}

contract EnsembleRouter is IUnlockCallback {
    error UnauthorizedHook();
    error UnauthorizedManager();
    error ZeroManager();
    error ZeroOwner();
    error ZeroHook();
    error HookAlreadySet();
    error HookMismatch();
    error HookNotConfigured();
    error UnauthorizedOwner();
    error PendingOperationExists();
    error PendingOperationMismatch();
    error PositionLiquidityMismatch();
    error TokenLimitExceeded();
    error ERC20TransferFailed();
    error SettlementMismatch();
    error InsufficientTokenBalance();
    error BalanceMismatch();
    error InvalidAllocationPhase();
    error CohortNotLocked();
    error ObservationAlreadyInitialized();
    error AllocationPolicyMismatch();
    error AllocationBalanceMismatch();
    error NonzeroReservesUnsupported();
    error PoolIdMismatch();
    error ApplicationTickMismatch();
    error AllocationDeltaOverflow();
    error AllocationEvidenceMismatch();
    error FiveRangeAllocationNotActive();
    error AllocationSetMismatch();
    error ZeroVault();
    error VaultAlreadySet();
    error VaultMismatch();
    error VaultNotConfigured();
    error UnauthorizedVault();
    error UnauthorizedSelfCall();
    error DirectExitResidualMismatch();

    event FiveRangeAllocationEvidence(
        bytes32 indexed domain,
        bytes32 indexed poolId,
        uint64 indexed epoch,
        bytes32 activePositionSetHash,
        bytes32 allocationEvidenceHash
    );

    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    IPoolManager public immutable manager;
    // forge-lint: disable-next-line(screaming-snake-case-immutable)
    address public immutable owner;
    address public hook;
    address public vault;
    bytes32 internal _pendingOperationDigest;
    mapping(uint64 epoch => bool active) public fiveRangeAllocationActive;
    mapping(uint64 epoch => bytes32 setHash) public fiveRangePositionSetHash;
    mapping(uint64 epoch => bytes32 currentHash) public fiveRangeCurrentPositionSetHash;
    mapping(uint64 epoch => bytes32 evidenceHash) public fiveRangeAllocationEvidenceHash;

    constructor(IPoolManager manager_, address owner_) {
        if (address(manager_) == address(0)) revert ZeroManager();
        if (owner_ == address(0)) revert ZeroOwner();
        manager = manager_;
        owner = owner_;
    }

    function setHook(address hook_) external {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (hook_ == address(0)) revert ZeroHook();
        if (hook != address(0)) revert HookAlreadySet();
        if (IEnsembleHookIdentity(hook_).manager() != manager || IEnsembleHookIdentity(hook_).router() != address(this))
        {
            revert HookMismatch();
        }
        hook = hook_;
    }

    function setVault(address vault_) external {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (vault_ == address(0)) revert ZeroVault();
        if (vault != address(0)) revert VaultAlreadySet();
        if (hook == address(0)) revert HookNotConfigured();
        IEnsembleVaultIdentity candidate = IEnsembleVaultIdentity(vault_);
        PoolKey memory key = IEnsembleHookAllocationView(hook).poolKey();
        if (
            candidate.router() != address(this) || candidate.hook() != hook
                || candidate.poolId() != IEnsembleHookAllocationView(hook).poolId()
                || candidate.token0() != Currency.unwrap(key.currency0)
                || candidate.token1() != Currency.unwrap(key.currency1)
        ) revert VaultMismatch();
        vault = vault_;
    }

    function validateDirectExitInventory(uint64 epoch, ExitInventoryKind kind, PlannedPosition[] calldata positions)
        external
        view
        returns (bytes32 currentHash)
    {
        return DirectExitExecution.validateInventory(manager, address(this), hook, epoch, kind, positions);
    }

    function exit(DirectExitRequest calldata request) external returns (DirectExitReceipt memory receipt) {
        if (vault == address(0)) revert VaultNotConfigured();
        if (msg.sender != vault) revert UnauthorizedVault();
        if (hook == address(0)) revert HookNotConfigured();
        if (_pendingOperationDigest != bytes32(0)) revert PendingOperationExists();
        bytes32 currentHash = DirectExitExecution.validateInventory(
            manager, address(this), hook, request.epoch, request.inventoryKind, request.positions
        );
        if (currentHash != request.expectedInventoryHash) revert DirectExitExecution.InventoryMismatch();
        PoolKey memory key = IEnsembleHookAllocationView(hook).poolKey();
        bytes32 poolId_ = IEnsembleHookAllocationView(hook).poolId();
        bytes32 supportHash = keccak256(
            abi.encode(
                DIRECT_EXIT_SUPPORT_DOMAIN,
                block.chainid,
                vault,
                address(this),
                poolId_,
                request.supportVersion,
                request.claims,
                request.obligations
            )
        );
        if (supportHash != request.expectedSupportHash) revert DirectExitExecution.InvalidExitSupport();
        DirectExitOperation memory operation = DirectExitOperation({
            domain: DIRECT_EXIT_DOMAIN,
            router: address(this),
            vault: vault,
            key: key,
            poolId: poolId_,
            request: request,
            preExitFreeCash0: IERC20Minimal(Currency.unwrap(key.currency0)).balanceOf(address(this)),
            preExitFreeCash1: IERC20Minimal(Currency.unwrap(key.currency1)).balanceOf(address(this))
        });
        bytes32 digest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        _pendingOperationDigest = digest;
        bytes memory result = manager.unlock(abi.encode(DIRECT_EXIT_DOMAIN, operation));
        return abi.decode(result, (DirectExitReceipt));
    }

    function executeDirectExit(DirectExitOperation calldata operation)
        external
        returns (DirectExitReceipt memory receipt)
    {
        if (msg.sender != address(this)) revert UnauthorizedSelfCall();
        bytes32 digest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        if (_pendingOperationDigest != digest || operation.domain != DIRECT_EXIT_DOMAIN) {
            revert PendingOperationMismatch();
        }
        receipt = DirectExitExecution.execute(manager, hook, operation, digest);
        uint64 epoch = operation.request.epoch;
        bool fullExit = operation.request.sharesBurned == operation.request.totalSharesBefore;
        if (operation.request.inventoryKind == ExitInventoryKind.NONE) {
            if (receipt.legs.length != 0 || receipt.inventoryHashAfter != bytes32(0)) {
                revert DirectExitResidualMismatch();
            }
        } else if (operation.request.inventoryKind == ExitInventoryKind.CENTER) {
            if (receipt.legs.length != 1) revert DirectExitResidualMismatch();
            PlannedPosition memory residual = receipt.legs[0].position;
            residual.liquidity = receipt.legs[0].liquidityAfter;
            (uint128 actual,,) = StateLibrary.getPositionInfo(
                manager, PoolId.wrap(operation.poolId), address(this), residual.lower, residual.upper, residual.salt
            );
            if (actual != residual.liquidity || (fullExit && actual != 0)) revert DirectExitResidualMismatch();
            IEnsembleHookExitCallback(hook).updateCenterPositionAfterExit(epoch, actual);
        } else if (operation.request.inventoryKind == ExitInventoryKind.FIVE_RANGE) {
            if (receipt.legs.length != 5) revert DirectExitResidualMismatch();
            PlannedPosition[] memory residualRows = new PlannedPosition[](5);
            for (uint256 i; i < 5; ++i) {
                residualRows[i] = receipt.legs[i].position;
                residualRows[i].liquidity = receipt.legs[i].liquidityAfter;
                (uint128 actual,,) = StateLibrary.getPositionInfo(
                    manager,
                    PoolId.wrap(operation.poolId),
                    address(this),
                    residualRows[i].lower,
                    residualRows[i].upper,
                    residualRows[i].salt
                );
                if (actual != residualRows[i].liquidity || (fullExit && actual != 0)) {
                    revert DirectExitResidualMismatch();
                }
            }
            if (fullExit) {
                fiveRangeAllocationActive[epoch] = false;
                fiveRangeCurrentPositionSetHash[epoch] = bytes32(0);
            } else {
                bytes32 residualHash = DirectPositionRegistry.positionSetHash(
                    block.chainid, operation.poolId, address(this), residualRows
                );
                if (receipt.inventoryHashAfter != residualHash) revert DirectExitResidualMismatch();
                fiveRangeCurrentPositionSetHash[epoch] = residualHash;
            }
        } else {
            revert DirectExitResidualMismatch();
        }
        DirectExitEvidenceLib.emitRouterExit(operation, receipt);
    }

    function _unlockDirectExit(bytes calldata data) internal returns (bytes memory) {
        DirectExitOperation memory operation;
        (, operation) = abi.decode(data, (bytes32, DirectExitOperation));
        bytes32 digest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        if (operation.domain != DIRECT_EXIT_DOMAIN || _pendingOperationDigest != digest) {
            revert PendingOperationMismatch();
        }
        DirectExitReceipt memory receipt = this.executeDirectExit(operation);
        delete _pendingOperationDigest;
        return abi.encode(receipt);
    }

    function previewFiveRangeAllocation(AllocationRequest calldata request)
        external
        view
        returns (AllocationContext memory context, AllocationPlan memory plan)
    {
        return FiveRangeAllocationExecution.preview(manager, hook, request);
    }

    function applyFiveRangeAllocation(AllocationRequest calldata request, AllocationPlan calldata plan)
        external
        returns (FiveRangeApplyReceipt memory)
    {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_pendingOperationDigest != bytes32(0)) revert PendingOperationExists();
        (AllocationContext memory context,,, bytes32 evidenceHash) =
            FiveRangeAllocationExecution.proveApply(manager, hook, request, plan);
        FiveRangeApplyOperation memory operation = FiveRangeApplyOperation({
            domain: FIVE_RANGE_APPLY_DOMAIN, request: request, context: context, plan: plan, evidenceHash: evidenceHash
        });
        // forge-lint: disable-next-line(asm-keccak256)
        _pendingOperationDigest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        bytes memory result = manager.unlock(abi.encode(operation));
        return abi.decode(result, (FiveRangeApplyReceipt));
    }

    function _unlockFiveRangeApply(bytes calldata data) internal returns (bytes memory) {
        FiveRangeApplyOperation memory operation = abi.decode(data, (FiveRangeApplyOperation));
        bytes32 expectedDigest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        if (operation.domain != FIVE_RANGE_APPLY_DOMAIN || _pendingOperationDigest != expectedDigest) {
            revert PendingOperationMismatch();
        }
        FiveRangeApplyReceipt memory receipt = DirectExitLegacy.executeFiveRangeApply(manager, hook, operation);
        uint64 epoch = receipt.context.epoch;
        fiveRangeAllocationActive[epoch] = true;
        fiveRangePositionSetHash[epoch] = receipt.activeSetHash;
        fiveRangeCurrentPositionSetHash[epoch] = receipt.activeSetHash;
        fiveRangeAllocationEvidenceHash[epoch] = receipt.evidenceHash;
        emit FiveRangeAllocationEvidence(
            FIVE_RANGE_EVIDENCE_DOMAIN, receipt.context.poolId, epoch, receipt.activeSetHash, receipt.evidenceHash
        );
        delete _pendingOperationDigest;
        return abi.encode(receipt);
    }

    function removeFiveRangeAllocation(
        uint64 epoch,
        PlannedPosition[5] calldata positions,
        uint256 minToken0Out,
        uint256 minToken1Out
    ) external returns (FiveRangeRemovalReceipt memory) {
        if (msg.sender != owner) revert UnauthorizedOwner();
        if (_pendingOperationDigest != bytes32(0)) revert PendingOperationExists();
        if (hook == address(0)) revert HookNotConfigured();
        PlannedPosition[] memory rows = new PlannedPosition[](5);
        for (uint256 i; i < 5; ++i) {
            rows[i] = positions[i];
        }
        bytes32 activeSetHash = DirectPositionRegistry.positionSetHash(
            block.chainid, IEnsembleHookAllocationView(hook).poolId(), address(this), rows
        );
        FiveRangeRemoveOperation memory operation = FiveRangeRemoveOperation({
            domain: FIVE_RANGE_REMOVE_DOMAIN,
            epoch: epoch,
            positions: positions,
            minToken0Out: minToken0Out,
            minToken1Out: minToken1Out,
            activePositionSetHash: activeSetHash
        });
        _validateFiveRangeRemoval(operation);
        // forge-lint: disable-next-line(asm-keccak256)
        _pendingOperationDigest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        bytes memory result = manager.unlock(abi.encode(operation));
        return abi.decode(result, (FiveRangeRemovalReceipt));
    }

    function _validateFiveRangeRemoval(FiveRangeRemoveOperation memory operation)
        internal
        view
        returns (PoolKey memory key, EpochState memory state)
    {
        if (hook == address(0)) revert HookNotConfigured();
        return DirectExitLegacy.validateFiveRangeRemoval(manager, hook, operation);
    }

    function _unlockFiveRangeRemove(bytes calldata data) internal returns (bytes memory) {
        FiveRangeRemoveOperation memory operation = abi.decode(data, (FiveRangeRemoveOperation));
        bytes32 expectedDigest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        if (operation.domain != FIVE_RANGE_REMOVE_DOMAIN || _pendingOperationDigest != expectedDigest) {
            revert PendingOperationMismatch();
        }
        FiveRangeRemovalReceipt memory receipt = DirectExitLegacy.executeFiveRangeRemoval(manager, hook, operation);
        fiveRangeAllocationActive[operation.epoch] = false;
        fiveRangeCurrentPositionSetHash[operation.epoch] = bytes32(0);
        delete _pendingOperationDigest;
        return abi.encode(receipt);
    }

    function applyCenterPosition(DirectPositionOperation calldata operation) external returns (bytes memory) {
        return _execute(operation);
    }

    function removeCenterPosition(DirectPositionOperation calldata operation) external returns (bytes memory) {
        return _execute(operation);
    }

    function increaseCenterPosition(DirectPositionOperation calldata operation) external returns (bytes memory) {
        return _execute(operation);
    }

    function reduceCenterPosition(DirectPositionOperation calldata operation) external returns (bytes memory) {
        return _execute(operation);
    }

    function _execute(DirectPositionOperation calldata operation) internal returns (bytes memory) {
        if (hook == address(0)) revert HookNotConfigured();
        if (msg.sender != hook) revert UnauthorizedHook();
        IEnsembleHookIdentity(hook).validateDirectPositionOperation(operation);
        if (_pendingOperationDigest != bytes32(0)) revert PendingOperationExists();
        // forge-lint: disable-next-line(asm-keccak256)
        bytes32 digest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        _pendingOperationDigest = digest;
        return manager.unlock(abi.encode(operation));
    }

    function unlockCallback(bytes calldata data) external returns (bytes memory) {
        if (msg.sender != address(manager)) revert UnauthorizedManager();
        if (_pendingOperationDigest == bytes32(0)) revert PendingOperationMismatch();
        if (data.length < 32) revert PendingOperationMismatch();
        bytes32 operationDomain = abi.decode(data, (bytes32));
        if (operationDomain == DIRECT_EXIT_DOMAIN) return _unlockDirectExit(data);
        if (operationDomain == FIVE_RANGE_APPLY_DOMAIN) return _unlockFiveRangeApply(data);
        if (operationDomain == FIVE_RANGE_REMOVE_DOMAIN) return _unlockFiveRangeRemove(data);
        DirectPositionOperation memory operation = abi.decode(data, (DirectPositionOperation));
        bytes32 expectedDigest = keccak256(abi.encode(block.chainid, address(this), hook, manager, operation));
        if (_pendingOperationDigest != expectedDigest) revert PendingOperationMismatch();
        DirectPositionReceipt memory receipt = DirectExitLegacy.executeCenter(manager, hook, operation);
        delete _pendingOperationDigest;
        return abi.encode(receipt);
    }

    function _resolveDelta(Currency currency, int256 delta, uint256 limit, bool isInput, address recipient)
        internal
        returns (uint256 settled, uint256 taken)
    {
        if (delta == 0) {
            if (!isInput && limit > 0) revert TokenLimitExceeded();
            return (0, 0);
        }
        address token = Currency.unwrap(currency);
        uint256 managerBefore = IERC20Minimal(token).balanceOf(address(manager));
        if (delta < 0) {
            // The negative branch excludes zero and the sign is known, so the magnitude fits uint256.
            // forge-lint: disable-next-line(unsafe-typecast)
            settled = uint256(int256(-delta));
            if (isInput && settled > limit) revert TokenLimitExceeded();
            uint256 routerBefore = IERC20Minimal(token).balanceOf(address(this));
            if (routerBefore < settled) revert InsufficientTokenBalance();
            manager.sync(currency);
            if (!IERC20Minimal(token).transfer(address(manager), settled)) revert ERC20TransferFailed();
            if (manager.settle() != settled) revert SettlementMismatch();
            if (IERC20Minimal(token).balanceOf(address(manager)) != managerBefore + settled) revert BalanceMismatch();
            if (IERC20Minimal(token).balanceOf(address(this)) != routerBefore - settled) revert BalanceMismatch();
        } else {
            // The positive branch proves this conversion cannot change sign or truncate.
            // forge-lint: disable-next-line(unsafe-typecast)
            taken = uint256(int256(delta));
            if (!isInput && taken < limit) revert TokenLimitExceeded();
            uint256 recipientBefore = IERC20Minimal(token).balanceOf(recipient);
            manager.take(currency, recipient, taken);
            if (IERC20Minimal(token).balanceOf(address(manager)) != managerBefore - taken) revert BalanceMismatch();
            if (IERC20Minimal(token).balanceOf(recipient) != recipientBefore + taken) revert BalanceMismatch();
        }
    }
}
