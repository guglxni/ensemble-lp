// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {ERC20} from "solmate/src/tokens/ERC20.sol";
import {IERC20Minimal} from "v4-core/src/interfaces/external/IERC20Minimal.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {DirectExitComparatorMath, ComparatorExitComputation} from "./libraries/DirectExitComparatorMath.sol";
import {DirectExitEvidenceLib} from "./libraries/DirectExitEvidence.sol";
import {PoolId} from "v4-core/src/types/PoolId.sol";
import {PoolKey} from "v4-core/src/types/PoolKey.sol";
import {EnsembleRouter} from "./EnsembleRouter.sol";
import {EnsembleHook} from "./EnsembleHook.sol";
import {Inventory} from "./libraries/Inventory.sol";
import {ReturnAccounting} from "./libraries/ReturnAccounting.sol";
import {EpochState, Phase} from "./types/EnsembleTypes.sol";
import {
    DIRECT_EXIT_SUPPORT_DOMAIN,
    DirectExitReceipt,
    DirectExitRequest,
    ExitClaimDescriptor,
    ExitObligationDescriptor
} from "./types/DirectExitTypes.sol";
import {
    CommonMark,
    ComparatorEvaluationStatus,
    ComparatorExitEvidence,
    ComparatorRetirementRecord,
    ComparatorSnapshot,
    DepositEvidence,
    DepositReceipt,
    InceptionRecord,
    InventorySnapshot,
    VaultExitReceipt,
    VaultExitRequest,
    VAULT_INCEPTION_DOMAIN
} from "./types/VaultTypes.sol";

interface IERC20Decimals {
    function decimals() external view returns (uint8);
}

contract EnsembleVault is ERC20 {
    error ReentrantCall();
    error InceptionUnavailable();
    error InvalidVaultConfiguration();
    error WrongPhase(Phase expected, Phase actual);
    error ActivePositionUnsupported();
    error MinSharesNotMet(uint256 actualMint, uint256 minShares);
    error ERC20TransferFailed();
    error BalanceDeltaMismatch();
    error InvalidShares();
    error ShareBalanceInsufficient();
    error ShareAllowanceInsufficient();
    error ExitNonceMismatch();
    error ExitRequestMismatch();
    error InvalidRecipient();
    error InvalidExitSupport();
    error ClaimAlreadyConsumed();
    error ObligationAlreadyConsumed();
    error UnauthorizedOwner();

    event Inception(
        bytes32 indexed inceptionHash,
        uint64 indexed generation,
        bytes32 indexed sourceIdentity,
        uint64 observedAt,
        uint256 openingQuote,
        uint256 openingShares
    );

    event Deposit(
        address indexed depositor,
        uint64 indexed generation,
        bytes32 indexed inceptionHash,
        uint256 amount0,
        uint256 amount1,
        uint256 actualMint,
        uint256 syntheticMint,
        uint256 actualSupplyAfter,
        uint256 benchmarkSupplyAfter,
        uint256 actualRemainder,
        uint256 syntheticRemainder
    );

    EnsembleRouter public immutable router;
    EnsembleHook public immutable hook;
    bytes32 public immutable poolId;
    address public immutable token0;
    address public immutable token1;
    uint8 public immutable token0Decimals;
    uint8 public immutable token1Decimals;
    uint8 public immutable quoteDecimals;

    uint256 internal _locked;
    Inventory.State internal _inventory;
    InceptionRecord internal _inception;
    ExitClaimDescriptor[] internal _exitClaims;
    ExitObligationDescriptor[] internal _exitObligations;
    mapping(bytes32 id => bool consumed) public consumedClaimIds;
    mapping(bytes32 id => bool consumed) public consumedObligationIds;
    mapping(address shareOwner => uint64 nonce) public nextExitNonce;
    mapping(uint64 generation => InceptionRecord record) public inceptionRecords;
    mapping(uint64 generation => ComparatorRetirementRecord record) public comparatorRetirements;
    uint64 public exitSupportVersion;

    constructor(EnsembleRouter router_, EnsembleHook hook_, uint8 quoteDecimals_)
        ERC20("EnsembleLP Accounting Shares", "eLP", quoteDecimals_)
    {
        if (address(router_) == address(0) || address(hook_) == address(0) || quoteDecimals_ > 36) {
            revert InvalidVaultConfiguration();
        }
        if (
            router_.hook() != address(hook_) || hook_.router() != address(router_)
                || address(router_.manager()) != address(hook_.manager())
        ) revert InvalidVaultConfiguration();
        PoolKey memory key = hook_.poolKey();
        if (PoolId.unwrap(key.toId()) != hook_.poolId()) revert InvalidVaultConfiguration();
        address token0_ = Currency.unwrap(key.currency0);
        address token1_ = Currency.unwrap(key.currency1);
        uint8 decimals0_ = IERC20Decimals(token0_).decimals();
        uint8 decimals1_ = IERC20Decimals(token1_).decimals();
        if (token0_ == address(0) || token1_ == address(0) || decimals0_ > 36 || decimals1_ > 36) {
            revert InvalidVaultConfiguration();
        }

        router = router_;
        hook = hook_;
        poolId = hook_.poolId();
        token0 = token0_;
        token1 = token1_;
        token0Decimals = decimals0_;
        token1Decimals = decimals1_;
        quoteDecimals = quoteDecimals_;
        _locked = 1;
    }

    modifier nonReentrant() {
        if (_locked != 1) revert ReentrantCall();
        _locked = 2;
        _;
        _locked = 1;
    }

    function previewDeposit(uint256 amount0, uint256 amount1, uint256 minShares, CommonMark calldata mark)
        external
        view
        returns (DepositEvidence memory)
    {
        if (_locked != 1) revert ReentrantCall();
        return _previewDeposit(amount0, amount1, minShares, mark);
    }

    function _previewDeposit(uint256 amount0, uint256 amount1, uint256 minShares, CommonMark memory mark)
        internal
        view
        returns (DepositEvidence memory evidence)
    {
        EpochState memory epoch = hook.getState();
        if (epoch.phase != Phase.IDLE) revert WrongPhase(Phase.IDLE, epoch.phase);
        if (router.fiveRangeAllocationActive(epoch.epoch)) revert ActivePositionUnsupported();
        uint256 cash0 = IERC20Minimal(token0).balanceOf(address(router));
        uint256 cash1 = IERC20Minimal(token1).balanceOf(address(router));
        Inventory.requireCashOnly(_inventory, cash0, cash1);
        ReturnAccounting.validateMark(mark, quoteDecimals);

        if (totalSupply == 0) {
            if (
                cash0 != 0 || cash1 != 0 || _inventory.cash0 != 0 || _inventory.cash1 != 0
                    || _inventory.passiveBasket0 != 0 || _inventory.passiveBasket1 != 0
                    || _inventory.benchmarkShares != 0 || _inventory.actualRemainderTotal != 0
                    || _inventory.syntheticRemainderTotal != 0 || _inventory.inceptionHash != bytes32(0)
                    || _inventory.comparatorAvailable
            ) revert Inventory.NonemptyInventory();
            evidence = ReturnAccounting.inceptionDeposit(amount0, amount1, token0Decimals, token1Decimals, mark);
            evidence.generation = _inventory.generation + 1;
            evidence.inceptionHash = _inceptionHash(amount0, amount1, mark, evidence.actualMint, evidence.generation);
        } else {
            if (
                !_inventory.comparatorAvailable || _inventory.inceptionHash == bytes32(0)
                    || _inventory.benchmarkShares == 0
            ) revert Inventory.ComparatorUnavailable();
            evidence = ReturnAccounting.laterDeposit(
                cash0,
                cash1,
                _inventory.passiveBasket0,
                _inventory.passiveBasket1,
                totalSupply,
                _inventory.benchmarkShares,
                amount0,
                amount1,
                token0Decimals,
                token1Decimals,
                mark
            );
            evidence.generation = _inventory.generation;
            evidence.inceptionHash = _inventory.inceptionHash;
        }
        if (evidence.actualMint < minShares) revert MinSharesNotMet(evidence.actualMint, minShares);
    }

    function deposit(uint256 amount0, uint256 amount1, uint256 minShares, CommonMark calldata mark)
        external
        nonReentrant
        returns (DepositReceipt memory receipt)
    {
        DepositEvidence memory evidence = _previewDeposit(amount0, amount1, minShares, mark);
        _pullExact(amount0, amount1);
        if (evidence.actualSupplyBefore == 0) {
            Inventory.initialize(_inventory, amount0, amount1, evidence.actualMint, evidence.inceptionHash);
            _inception = InceptionRecord({
                generation: evidence.generation,
                observedAt: mark.observedAt,
                inceptionHash: evidence.inceptionHash,
                openingQuote: evidence.flowQuote,
                openingShares: evidence.actualMint,
                openingActualNavPerShare: evidence.actualNavPerShare,
                openingBenchmarkNavPerShare: evidence.benchmarkNavPerShare
            });
            inceptionRecords[evidence.generation] = _inception;
            emit Inception(
                evidence.inceptionHash,
                evidence.generation,
                mark.sourceIdentity,
                mark.observedAt,
                evidence.flowQuote,
                evidence.actualMint
            );
        } else {
            Inventory.recordLater(_inventory, amount0, amount1, evidence);
        }
        _mint(msg.sender, evidence.actualMint);

        receipt = DepositReceipt({
            amount0: amount0,
            amount1: amount1,
            actualMint: evidence.actualMint,
            syntheticMint: evidence.syntheticMint,
            actualSupplyAfter: totalSupply,
            benchmarkSupplyAfter: _inventory.benchmarkShares,
            generation: evidence.generation,
            inceptionHash: evidence.inceptionHash,
            evidence: evidence
        });
        emit Deposit(
            msg.sender,
            evidence.generation,
            evidence.inceptionHash,
            amount0,
            amount1,
            evidence.actualMint,
            evidence.syntheticMint,
            totalSupply,
            _inventory.benchmarkShares,
            evidence.actualRemainder,
            evidence.syntheticRemainder
        );
    }

    function configureExitSupport(
        ExitClaimDescriptor[] calldata claims,
        ExitObligationDescriptor[] calldata obligations
    ) external nonReentrant {
        if (msg.sender != hook.owner()) revert UnauthorizedOwner();
        if (claims.length > 2 || obligations.length > 2) revert InvalidExitSupport();
        uint8 claimTokens;
        uint8 obligationTokens;
        for (uint256 i; i < claims.length; ++i) {
            ExitClaimDescriptor calldata claim = claims[i];
            if (
                claim.id == bytes32(0) || claim.source == address(0) || claim.expectedAmount == 0
                    || claim.tokenIndex > 1 || (claimTokens & (claim.tokenIndex == 0 ? 1 : 2)) != 0
            ) revert InvalidExitSupport();
            if (consumedClaimIds[claim.id]) revert ClaimAlreadyConsumed();
            for (uint256 j; j < i; ++j) {
                if (claims[j].id == claim.id) revert InvalidExitSupport();
            }
            claimTokens |= claim.tokenIndex == 0 ? 1 : 2;
        }
        for (uint256 i; i < obligations.length; ++i) {
            ExitObligationDescriptor calldata obligation = obligations[i];
            if (
                obligation.id == bytes32(0) || obligation.recipient == address(0)
                    || obligation.recipient == address(router) || obligation.recipient == address(router.manager())
                    || obligation.amount == 0 || obligation.tokenIndex > 1
                    || (obligationTokens & (obligation.tokenIndex == 0 ? 1 : 2)) != 0
            ) revert InvalidExitSupport();
            if (consumedObligationIds[obligation.id]) revert ObligationAlreadyConsumed();
            for (uint256 j; j < i; ++j) {
                if (obligations[j].id == obligation.id) revert InvalidExitSupport();
            }
            obligationTokens |= obligation.tokenIndex == 0 ? 1 : 2;
        }
        delete _exitClaims;
        delete _exitObligations;
        for (uint256 i; i < claims.length; ++i) {
            _exitClaims.push(claims[i]);
        }
        for (uint256 i; i < obligations.length; ++i) {
            _exitObligations.push(obligations[i]);
        }
    }

    function exit(VaultExitRequest calldata request) external nonReentrant returns (VaultExitReceipt memory receipt) {
        uint256 supplyBefore = totalSupply;
        if (request.sharesBurned == 0 || request.sharesBurned > supplyBefore || supplyBefore == 0) {
            revert InvalidShares();
        }
        if (request.expectedTotalSupply != supplyBefore) revert ExitRequestMismatch();
        if (request.shareOwner == address(0) || balanceOf[request.shareOwner] < request.sharesBurned) {
            revert ShareBalanceInsufficient();
        }
        if (msg.sender != request.shareOwner && allowance[request.shareOwner][msg.sender] < request.sharesBurned) {
            revert ShareAllowanceInsufficient();
        }
        if (nextExitNonce[request.shareOwner] != request.expectedNonce) revert ExitNonceMismatch();
        EpochState memory epoch = hook.getState();
        if (request.epoch != epoch.epoch) revert ExitRequestMismatch();
        if (
            request.recipient == address(0) || request.recipient == address(this)
                || request.recipient == address(router) || request.recipient == address(router.manager())
        ) revert InvalidRecipient();
        if (request.expectedSupportHash != _supportHash(exitSupportVersion)) revert ExitRequestMismatch();
        bytes32 currentHash =
            router.validateDirectExitInventory(request.epoch, request.inventoryKind, request.positions);
        if (currentHash != request.expectedInventoryHash) revert ExitRequestMismatch();

        ComparatorSnapshot memory before = _comparatorSnapshot();
        DirectExitRequest memory directRequest = DirectExitRequest({
            epoch: request.epoch,
            inventoryKind: request.inventoryKind,
            positions: request.positions,
            sharesBurned: request.sharesBurned,
            totalSharesBefore: supplyBefore,
            nonce: request.expectedNonce,
            supportVersion: exitSupportVersion,
            shareOwner: request.shareOwner,
            initiator: msg.sender,
            recipient: request.recipient,
            minToken0Out: request.minToken0Out,
            minToken1Out: request.minToken1Out,
            expectedInventoryHash: request.expectedInventoryHash,
            expectedSupportHash: request.expectedSupportHash,
            claims: _exitClaims,
            obligations: _exitObligations
        });
        DirectExitReceipt memory technical = router.exit(directRequest);
        if (
            technical.operationDigest == bytes32(0) || technical.epoch != request.epoch
                || technical.inventoryKind != request.inventoryKind
                || technical.inventoryHashBefore != request.expectedInventoryHash
                || technical.supportHashBefore != request.expectedSupportHash
                || technical.sharesBurned != request.sharesBurned || technical.totalSharesBefore != supplyBefore
        ) revert ExitRequestMismatch();

        for (uint256 i; i < _exitClaims.length; ++i) {
            consumedClaimIds[_exitClaims[i].id] = true;
        }
        for (uint256 i; i < _exitObligations.length; ++i) {
            consumedObligationIds[_exitObligations[i].id] = true;
        }
        delete _exitClaims;
        delete _exitObligations;
        ++exitSupportVersion;
        _inventory.cash0 = technical.routerResidual0;
        _inventory.cash1 = technical.routerResidual1;
        nextExitNonce[request.shareOwner] = request.expectedNonce + 1;
        if (msg.sender != request.shareOwner) {
            allowance[request.shareOwner][msg.sender] -= request.sharesBurned;
        }
        _burn(request.shareOwner, request.sharesBurned);

        return DirectExitEvidenceLib.finalizeExit(
            _inventory,
            comparatorRetirements,
            technical,
            request.updateComparator,
            request.comparatorMark,
            request.shareOwner,
            request.recipient,
            exitSupportVersion,
            _supportHash(exitSupportVersion),
            before
        );
    }

    function applyComparatorExit(DirectExitReceipt calldata technical, CommonMark calldata mark)
        external
        returns (bool applied, ComparatorExitEvidence memory evidence)
    {
        if (msg.sender != address(this)) revert ExitRequestMismatch();
        Inventory.State memory before = _inventory;
        ComparatorExitComputation memory computation = DirectExitComparatorMath.evaluate(
            technical, mark, before, _inception.inceptionHash, token0Decimals, token1Decimals, quoteDecimals
        );
        applied = computation.applied;
        evidence = computation.evidence;
        if (applied) {
            _inventory.passiveBasket0 = computation.postBasket0;
            _inventory.passiveBasket1 = computation.postBasket1;
            _inventory.benchmarkShares = computation.postSupply;
        }
        DirectExitEvidenceLib.emitComparatorAttempt(technical, before, computation);
    }

    function exitSupportHash() external view returns (bytes32) {
        return _supportHash(exitSupportVersion);
    }

    function _supportHash(uint64 version) internal view returns (bytes32) {
        return keccak256(
            abi.encode(
                DIRECT_EXIT_SUPPORT_DOMAIN,
                block.chainid,
                address(this),
                address(router),
                poolId,
                version,
                _exitClaims,
                _exitObligations
            )
        );
    }

    function _comparatorSnapshot() internal view returns (ComparatorSnapshot memory snapshot) {
        snapshot.passiveBasket0 = _inventory.passiveBasket0;
        snapshot.passiveBasket1 = _inventory.passiveBasket1;
        snapshot.benchmarkShares = _inventory.benchmarkShares;
        snapshot.actualRemainderTotal = _inventory.actualRemainderTotal;
        snapshot.syntheticRemainderTotal = _inventory.syntheticRemainderTotal;
        snapshot.generation = _inventory.generation;
        snapshot.inceptionHash = _inventory.inceptionHash;
        snapshot.available = _inventory.comparatorAvailable;
    }

    function _pullExact(uint256 amount0, uint256 amount1) internal {
        address depositor = msg.sender;
        uint256 router0Before = IERC20Minimal(token0).balanceOf(address(router));
        uint256 router1Before = IERC20Minimal(token1).balanceOf(address(router));
        uint256 depositor0Before = IERC20Minimal(token0).balanceOf(depositor);
        uint256 depositor1Before = IERC20Minimal(token1).balanceOf(depositor);
        if (!IERC20Minimal(token0).transferFrom(depositor, address(router), amount0)) revert ERC20TransferFailed();
        if (!IERC20Minimal(token1).transferFrom(depositor, address(router), amount1)) revert ERC20TransferFailed();
        if (
            IERC20Minimal(token0).balanceOf(address(router)) != router0Before + amount0
                || IERC20Minimal(token1).balanceOf(address(router)) != router1Before + amount1
                || IERC20Minimal(token0).balanceOf(depositor) != depositor0Before - amount0
                || IERC20Minimal(token1).balanceOf(depositor) != depositor1Before - amount1
        ) revert BalanceDeltaMismatch();
    }

    function _inceptionHash(
        uint256 amount0,
        uint256 amount1,
        CommonMark memory mark,
        uint256 openingShares,
        uint64 generation
    ) internal view returns (bytes32) {
        // Canonical ABI hashing binds the complete opening valuation and protocol domain.
        // forge-lint: disable-next-line(asm-keccak256)
        return keccak256(
            abi.encode(
                VAULT_INCEPTION_DOMAIN,
                block.chainid,
                address(this),
                address(router),
                address(hook),
                poolId,
                token0,
                token1,
                amount0,
                amount1,
                mark,
                openingShares,
                generation
            )
        );
    }

    function getInventory() external view returns (InventorySnapshot memory snapshot) {
        snapshot.cash0 = _inventory.cash0;
        snapshot.cash1 = _inventory.cash1;
        snapshot.passiveBasket0 = _inventory.passiveBasket0;
        snapshot.passiveBasket1 = _inventory.passiveBasket1;
        snapshot.benchmarkShares = _inventory.benchmarkShares;
        snapshot.actualRemainderTotal = _inventory.actualRemainderTotal;
        snapshot.syntheticRemainderTotal = _inventory.syntheticRemainderTotal;
        snapshot.generation = _inventory.generation;
        snapshot.inceptionHash = _inventory.inceptionHash;
        snapshot.comparatorAvailable = _inventory.comparatorAvailable;
    }

    function getInceptionRecord() external view returns (InceptionRecord memory) {
        if (_inception.generation == 0) revert InceptionUnavailable();
        return _inception;
    }

    function getInceptionRecord(uint64 generation) external view returns (InceptionRecord memory record) {
        record = inceptionRecords[generation];
        if (record.generation == 0) revert InceptionUnavailable();
    }

    function rho() external pure returns (uint256) {
        return 0;
    }

    /// @notice HWM is unavailable in HOOK-5A; the numeric field is only a sentinel, not a zero HWM value.
    function highWaterMark() external pure returns (bool available, uint256 unavailableSentinel) {
        return (false, 0);
    }
}
