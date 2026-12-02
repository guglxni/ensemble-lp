// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {V4HarnessBase} from "./V4HarnessBase.t.sol";
import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {Inventory} from "../../src/libraries/Inventory.sol";
import {ReturnAccounting} from "../../src/libraries/ReturnAccounting.sol";
import {Phase} from "../../src/types/EnsembleTypes.sol";
import {
    CommonMark,
    DepositEvidence,
    DepositReceipt,
    InceptionRecord,
    InventorySnapshot,
    VAULT_INCEPTION_DOMAIN
} from "../../src/types/VaultTypes.sol";

contract TwoAssetDepositTest is V4HarnessBase {
    EnsembleVault internal vault;

    function setUp() public override {
        super.setUp();
        _deployHook();
        vault = new EnsembleVault(router, hook, 6);
        token0.mint(ALICE, 100e18);
        token1.mint(ALICE, 100e18);
        token0.mint(BOB, 100e18);
        token1.mint(BOB, 100e18);
        vm.startPrank(ALICE);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
        vm.startPrank(BOB);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
    }

    function test_inceptionTransfersExactAtomsAndBindsActualAndBenchmarkSupply() public {
        uint256 amount0 = 3e18;
        uint256 amount1 = 4e18;
        CommonMark memory mark = _mark();
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);

        DepositEvidence memory preview = vault.previewDeposit(amount0, amount1, 7_000_000, mark);
        assertEq(preview.actualNav, 7_000_000);
        assertEq(preview.actualNavPerShare, 1);
        assertEq(preview.benchmarkNav, 7_000_000);
        assertEq(preview.benchmarkNavPerShare, 1);
        assertEq(preview.flowQuote, 7_000_000);
        assertEq(preview.actualMint, 7_000_000);
        assertEq(preview.syntheticMint, 7_000_000);
        assertEq(preview.actualRemainder, 0);
        assertEq(preview.syntheticRemainder, 0);
        assertEq(preview.generation, 1);
        assertEq(preview.sourceIdentity, mark.sourceIdentity);
        assertEq(preview.observedAt, mark.observedAt);
        assertEq(preview.maxAge, mark.maxAge);

        bytes32 expectedHash = keccak256(
            abi.encode(
                VAULT_INCEPTION_DOMAIN,
                block.chainid,
                address(vault),
                address(router),
                address(hook),
                hook.poolId(),
                address(token0),
                address(token1),
                amount0,
                amount1,
                mark,
                uint256(7_000_000),
                uint64(1)
            )
        );
        assertEq(preview.inceptionHash, expectedHash);

        vm.prank(ALICE);
        DepositReceipt memory receipt = vault.deposit(amount0, amount1, 7_000_000, mark);
        assertEq(receipt.amount0, amount0);
        assertEq(receipt.amount1, amount1);
        assertEq(receipt.actualMint, 7_000_000);
        assertEq(receipt.syntheticMint, 7_000_000);
        assertEq(receipt.actualSupplyAfter, 7_000_000);
        assertEq(receipt.benchmarkSupplyAfter, 7_000_000);
        assertEq(receipt.generation, 1);
        assertEq(receipt.inceptionHash, expectedHash);
        assertEq(vault.totalSupply(), 7_000_000);
        assertEq(vault.balanceOf(ALICE), 7_000_000);
        assertEq(token0.balanceOf(address(router)), amount0);
        assertEq(token1.balanceOf(address(router)), amount1);
        assertEq(token0.balanceOf(ALICE), alice0Before - amount0);
        assertEq(token1.balanceOf(ALICE), alice1Before - amount1);

        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.cash0, amount0);
        assertEq(inventory.cash1, amount1);
        assertEq(inventory.passiveBasket0, amount0);
        assertEq(inventory.passiveBasket1, amount1);
        assertEq(inventory.benchmarkShares, 7_000_000);
        assertEq(inventory.generation, 1);
        assertEq(inventory.inceptionHash, expectedHash);

        InceptionRecord memory inception = vault.getInceptionRecord();
        assertEq(inception.generation, 1);
        assertEq(inception.observedAt, mark.observedAt);
        assertEq(inception.inceptionHash, expectedHash);
        assertEq(inception.openingQuote, 7_000_000);
        assertEq(inception.openingShares, 7_000_000);
        assertEq(inception.openingActualNavPerShare, 1);
        assertEq(inception.openingBenchmarkNavPerShare, 1);
    }

    function test_laterIdleDepositUsesChangedMarksAndIndependentSingleSupplyTransitions() public {
        vm.prank(ALICE);
        vault.deposit(3e18, 4e18, 7_000_000, _mark());
        vm.warp(1001);
        CommonMark memory changed = _mark();
        changed.mark0 = 2e18;
        changed.mark1 = 2e18;
        changed.sourceIdentity = bytes32(uint256(0x5a12));

        uint256 deposit0 = 1e18;
        uint256 deposit1 = 2.5e18 + 5e11;
        DepositEvidence memory preview = vault.previewDeposit(deposit0, deposit1, 3_500_000, changed);
        assertEq(preview.actualNav, 14_000_000);
        assertEq(preview.actualNavPerShare, 2);
        assertEq(preview.benchmarkNav, 14_000_000);
        assertEq(preview.benchmarkNavPerShare, 2);
        assertEq(preview.flowQuote, 7_000_001);
        assertEq(preview.actualMint, 3_500_000);
        assertEq(preview.syntheticMint, 3_500_000);
        assertEq(preview.actualRemainder, 7_000_000);
        assertEq(preview.syntheticRemainder, 7_000_000);
        assertEq(preview.actualSupplyBefore, 7_000_000);
        assertEq(preview.benchmarkSupplyBefore, 7_000_000);
        assertEq(preview.generation, 1);
        assertEq(preview.sourceIdentity, changed.sourceIdentity);
        assertEq(preview.observedAt, 1001);

        uint256 bob0Before = token0.balanceOf(BOB);
        uint256 bob1Before = token1.balanceOf(BOB);
        vm.prank(BOB);
        DepositReceipt memory receipt = vault.deposit(deposit0, deposit1, 3_500_000, changed);
        assertEq(receipt.actualMint, 3_500_000);
        assertEq(receipt.syntheticMint, 3_500_000);
        assertEq(receipt.actualSupplyAfter, 10_500_000);
        assertEq(receipt.benchmarkSupplyAfter, 10_500_000);
        assertEq(vault.balanceOf(ALICE), 7_000_000);
        assertEq(vault.balanceOf(BOB), 3_500_000);
        assertEq(token0.balanceOf(address(router)), 4e18);
        assertEq(token1.balanceOf(address(router)), 6.5e18 + 5e11);
        assertEq(token0.balanceOf(BOB), bob0Before - deposit0);
        assertEq(token1.balanceOf(BOB), bob1Before - deposit1);

        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.cash0, 4e18);
        assertEq(inventory.cash1, 6.5e18 + 5e11);
        assertEq(inventory.passiveBasket0, 4e18);
        assertEq(inventory.passiveBasket1, 6.5e18 + 5e11);
        assertEq(inventory.benchmarkShares, 10_500_000);
        assertEq(inventory.actualRemainderTotal, 7_000_000);
        assertEq(inventory.syntheticRemainderTotal, 7_000_000);
    }

    function test_laterIdleDepositNonDivisibleNavMintsProportionallyWithoutDilution() public {
        EnsembleVault zeroDecimalVault = new EnsembleVault(router, hook, 0);
        vm.startPrank(ALICE);
        token0.approve(address(zeroDecimalVault), type(uint256).max);
        token1.approve(address(zeroDecimalVault), type(uint256).max);
        vm.stopPrank();
        vm.startPrank(BOB);
        token0.approve(address(zeroDecimalVault), type(uint256).max);
        token1.approve(address(zeroDecimalVault), type(uint256).max);
        vm.stopPrank();

        CommonMark memory opening;
        opening.mark0 = 1e18;
        opening.mark1 = 1e18;
        opening.sourceIdentity = bytes32(uint256(0x5a11));
        opening.observedAt = uint64(block.timestamp);
        opening.maxAge = 100;
        vm.prank(ALICE);
        zeroDecimalVault.deposit(50, 50, 100, opening);
        uint256 afterInception = vm.snapshotState();

        CommonMark memory divisibleMark = opening;
        divisibleMark.mark0 = 2e18;
        divisibleMark.mark1 = 2e18;
        DepositEvidence memory divisible = zeroDecimalVault.previewDeposit(50, 0, 50, divisibleMark);
        assertEq(divisible.actualNav, 200);
        assertEq(divisible.flowQuote, 100);
        assertEq(divisible.actualMint, 50);
        assertEq(divisible.syntheticMint, 50);
        assertEq(divisible.actualRemainder, 0);
        assertEq(divisible.syntheticRemainder, 0);
        vm.prank(BOB);
        DepositReceipt memory divisibleReceipt = zeroDecimalVault.deposit(50, 0, 50, divisibleMark);
        assertEq(divisibleReceipt.actualSupplyAfter, 150);
        assertEq(divisibleReceipt.benchmarkSupplyAfter, 150);
        assertEq(zeroDecimalVault.balanceOf(ALICE) * 300 / zeroDecimalVault.totalSupply(), 200);
        assertEq(zeroDecimalVault.balanceOf(BOB) * 300 / zeroDecimalVault.totalSupply(), 100);

        vm.revertToState(afterInception);
        CommonMark memory changed = opening;
        changed.mark0 = 1e18;
        changed.mark1 = 2e18;
        changed.sourceIdentity = bytes32(uint256(0x5a12));
        DepositEvidence memory preview = zeroDecimalVault.previewDeposit(0, 75, 100, changed);
        uint256 observedOpeningEntitlement = 100 * 300 / (100 + preview.actualMint);
        uint256 observedDepositorEntitlement = preview.actualMint * 300 / (100 + preview.actualMint);
        emit log_named_uint("observed actualMint", preview.actualMint);
        emit log_named_uint("observed syntheticMint", preview.syntheticMint);
        emit log_named_uint("observed opening entitlement", observedOpeningEntitlement);
        emit log_named_uint("observed depositor entitlement", observedDepositorEntitlement);
        assertEq(preview.actualNav, 150);
        assertEq(preview.benchmarkNav, 150);
        assertEq(preview.flowQuote, 150);
        assertEq(preview.actualNavPerShare, 1);
        assertEq(preview.benchmarkNavPerShare, 1);
        assertEq(preview.actualMint, 100);
        assertEq(preview.syntheticMint, 100);
        assertEq(preview.actualRemainder, 0);
        assertEq(preview.syntheticRemainder, 0);

        vm.prank(BOB);
        DepositReceipt memory receipt = zeroDecimalVault.deposit(0, 75, 100, changed);
        assertEq(receipt.actualMint, 100);
        assertEq(receipt.syntheticMint, 100);
        assertEq(receipt.actualSupplyAfter, 200);
        assertEq(receipt.benchmarkSupplyAfter, 200);
        assertEq(zeroDecimalVault.totalSupply(), 200);
        assertEq(zeroDecimalVault.balanceOf(ALICE), 100);
        assertEq(zeroDecimalVault.balanceOf(BOB), 100);
        assertEq(zeroDecimalVault.balanceOf(ALICE) * 300 / zeroDecimalVault.totalSupply(), 150);
        assertEq(zeroDecimalVault.balanceOf(BOB) * 300 / zeroDecimalVault.totalSupply(), 150);
        InventorySnapshot memory inventory = zeroDecimalVault.getInventory();
        assertEq(inventory.cash0, 50);
        assertEq(inventory.cash1, 125);
        assertEq(inventory.passiveBasket0, 50);
        assertEq(inventory.passiveBasket1, 125);
        assertEq(inventory.benchmarkShares, 200);
        assertEq(inventory.actualRemainderTotal, 0);
        assertEq(inventory.syntheticRemainderTotal, 0);
    }

    function test_minSharesRejectsPreviewAndDepositWithoutMovingAtoms() public {
        CommonMark memory mark = _mark();
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        vm.expectRevert(abi.encodeWithSelector(EnsembleVault.MinSharesNotMet.selector, 7_000_000, 7_000_001));
        vault.previewDeposit(3e18, 4e18, 7_000_001, mark);
        vm.prank(ALICE);
        vm.expectRevert(abi.encodeWithSelector(EnsembleVault.MinSharesNotMet.selector, 7_000_000, 7_000_001));
        vault.deposit(3e18, 4e18, 7_000_001, mark);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        assertEq(token0.balanceOf(ALICE), alice0Before);
        assertEq(token1.balanceOf(ALICE), alice1Before);
    }

    function test_nonIdleRealHookPhaseRejectsDeposit() public {
        _initializeAndOpen();
        assertEq(uint256(hook.currentPhase()), uint256(Phase.COMMIT));
        vm.expectRevert(abi.encodeWithSelector(EnsembleVault.WrongPhase.selector, Phase.IDLE, Phase.COMMIT));
        vault.previewDeposit(3e18, 4e18, 0, _mark());
        vm.prank(ALICE);
        vm.expectRevert(abi.encodeWithSelector(EnsembleVault.WrongPhase.selector, Phase.IDLE, Phase.COMMIT));
        vault.deposit(3e18, 4e18, 0, _mark());
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function test_rhoIsZeroHwmUnavailableAndNoERC4626SingleAssetAPI() public view {
        assertEq(vault.rho(), 0);
        (bool available, uint256 unavailableSentinel) = vault.highWaterMark();
        assertFalse(available);
        assertEq(unavailableSentinel, 0);
        (bool assetOk,) = address(vault).staticcall(abi.encodeWithSignature("asset()"));
        (bool totalAssetsOk,) = address(vault).staticcall(abi.encodeWithSignature("totalAssets()"));
        assertFalse(assetOk);
        assertFalse(totalAssetsOk);
    }

    function test_unrecordedRouterCashIsUnsupportedAndCannotBeApproximated() public {
        vm.prank(ALICE);
        vault.deposit(3e18, 4e18, 0, _mark());
        token0.mint(address(router), 1);
        vm.expectRevert(Inventory.UnsupportedInventory.selector);
        vault.previewDeposit(1e18, 1e18, 0, _mark());
        vm.prank(BOB);
        vm.expectRevert(Inventory.UnsupportedInventory.selector);
        vault.deposit(1e18, 1e18, 0, _mark());
        assertEq(vault.totalSupply(), 7_000_000);
        assertEq(vault.balanceOf(BOB), 0);
        assertEq(token0.balanceOf(address(router)), 3e18 + 1);
        assertEq(token1.balanceOf(address(router)), 4e18);
    }

    function test_markQuoteDecimalsMustMatchImmutableVaultBasis() public {
        CommonMark memory mark = _mark();
        mark.quoteDecimals = 5;
        vm.expectRevert(ReturnAccounting.QuoteDecimalsMismatch.selector);
        vault.previewDeposit(3e18, 4e18, 0, mark);
        vm.prank(ALICE);
        vm.expectRevert(ReturnAccounting.QuoteDecimalsMismatch.selector);
        vault.deposit(3e18, 4e18, 0, mark);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
    }

    function _mark() internal view returns (CommonMark memory mark) {
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = 6;
        mark.sourceIdentity = bytes32(uint256(0x5a11));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;
    }
}

contract VaultUnderpayingToken is MockERC20 {
    constructor() MockERC20("Synthetic Vault Underpaying", "sVUNDER", 18) {}

    function transferFrom(address from, address to, uint256 amount) public override returns (bool) {
        return super.transferFrom(from, to, amount - 1);
    }
}

contract UnderpayingTwoAssetDepositTest is V4HarnessBase {
    EnsembleVault internal vault;

    function setUp() public override {
        super.setUp();
        VaultUnderpayingToken underpaying = new VaultUnderpayingToken();
        MockERC20 ordinary = new MockERC20("Synthetic Vault Ordinary", "sVORD", 18);
        if (address(underpaying) < address(ordinary)) {
            token0 = underpaying;
            token1 = ordinary;
        } else {
            token0 = ordinary;
            token1 = underpaying;
        }
        currency0 = Currency.wrap(address(token0));
        currency1 = Currency.wrap(address(token1));
        _deployHook();
        vault = new EnsembleVault(router, hook, 6);
        token0.mint(ALICE, 100e18);
        token1.mint(ALICE, 100e18);
        vm.startPrank(ALICE);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
    }

    function test_underpayingTokenRevertsWholeTwoTokenDepositAtomically() public {
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        CommonMark memory mark;
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = 6;
        mark.sourceIdentity = bytes32(uint256(0x5a11));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;
        vm.prank(ALICE);
        vm.expectRevert(EnsembleVault.BalanceDeltaMismatch.selector);
        vault.deposit(3e18, 4e18, 0, mark);
        assertEq(vault.totalSupply(), 0);
        assertEq(vault.balanceOf(ALICE), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        assertEq(token0.balanceOf(ALICE), alice0Before);
        assertEq(token1.balanceOf(ALICE), alice1Before);
        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.cash0, 0);
        assertEq(inventory.cash1, 0);
        assertEq(inventory.benchmarkShares, 0);
        assertEq(inventory.generation, 0);
    }
}

contract MixedDecimalTwoAssetDepositTest is V4HarnessBase {
    EnsembleVault internal vault;

    function setUp() public override {
        super.setUp();
        MockERC20 six = new MockERC20("Synthetic Vault Six", "sVSIX", 6);
        MockERC20 eighteen = new MockERC20("Synthetic Vault Eighteen", "sVEIGHTEEN", 18);
        if (address(six) < address(eighteen)) {
            token0 = six;
            token1 = eighteen;
        } else {
            token0 = eighteen;
            token1 = six;
        }
        currency0 = Currency.wrap(address(token0));
        currency1 = Currency.wrap(address(token1));
        _deployHook();
        vault = new EnsembleVault(router, hook, 6);
        token0.mint(ALICE, 100 * 10 ** uint256(token0.decimals()));
        token1.mint(ALICE, 100 * 10 ** uint256(token1.decimals()));
        vm.startPrank(ALICE);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
    }

    function test_mixedSixEighteenDecimalsUseExactAtomicQuoteConversion() public {
        uint256 amount0 = 3 * 10 ** uint256(token0.decimals());
        uint256 amount1 = 4 * 10 ** uint256(token1.decimals());
        CommonMark memory mark;
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = 6;
        mark.sourceIdentity = bytes32(uint256(0x5a11));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;

        assertEq(vault.token0Decimals(), token0.decimals());
        assertEq(vault.token1Decimals(), token1.decimals());
        DepositEvidence memory preview = vault.previewDeposit(amount0, amount1, 7_000_000, mark);
        assertEq(preview.flowQuote, 7_000_000);
        assertEq(preview.actualMint, 7_000_000);
        assertEq(preview.syntheticMint, 7_000_000);
        vm.prank(ALICE);
        DepositReceipt memory receipt = vault.deposit(amount0, amount1, 7_000_000, mark);
        assertEq(receipt.actualSupplyAfter, 7_000_000);
        assertEq(receipt.benchmarkSupplyAfter, 7_000_000);
        assertEq(token0.balanceOf(address(router)), amount0);
        assertEq(token1.balanceOf(address(router)), amount1);
        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.cash0, amount0);
        assertEq(inventory.cash1, amount1);
        assertEq(inventory.passiveBasket0, amount0);
        assertEq(inventory.passiveBasket1, amount1);
    }
}

contract VaultReinceptionHarness is EnsembleVault {
    constructor(EnsembleRouter router_, EnsembleHook hook_, uint8 quoteDecimals_)
        EnsembleVault(router_, hook_, quoteDecimals_)
    {}

    /// @dev Test-only simulation of a future fully settled exit. Production HOOK-5A has no exit entrypoint.
    function simulateClearedFullExitForTest(address holder) external {
        _burn(holder, totalSupply);
        _inventory.cash0 = 0;
        _inventory.cash1 = 0;
        _inventory.passiveBasket0 = 0;
        _inventory.passiveBasket1 = 0;
        _inventory.benchmarkShares = 0;
        _inventory.actualRemainderTotal = 0;
        _inventory.syntheticRemainderTotal = 0;
        _inventory.inceptionHash = bytes32(0);
        _inventory.comparatorAvailable = false;
    }

    /// @dev Test-only uncleared zero-supply state; re-inception must not admit the remaining inventory.
    function simulateUnclearedZeroSupplyForTest(address holder) external {
        _burn(holder, totalSupply);
    }
}

contract ReinceptionTwoAssetDepositTest is V4HarnessBase {
    VaultReinceptionHarness internal vault;

    function setUp() public override {
        super.setUp();
        _deployHook();
        vault = new VaultReinceptionHarness(router, hook, 6);
        token0.mint(ALICE, 100e18);
        token1.mint(ALICE, 100e18);
        vm.startPrank(ALICE);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
    }

    function test_clearedZeroSupplyStateReinceptsWithFreshGenerationAndHash() public {
        CommonMark memory mark = _mark();
        vm.prank(ALICE);
        DepositReceipt memory first = vault.deposit(3e18, 4e18, 0, mark);
        assertEq(first.generation, 1);

        token0.burn(address(router), 3e18);
        token1.burn(address(router), 4e18);
        vault.simulateClearedFullExitForTest(ALICE);
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);

        mark.sourceIdentity = bytes32(uint256(0x5a12));
        DepositEvidence memory preview = vault.previewDeposit(1e18, 2e18, 0, mark);
        assertEq(preview.generation, 2);
        assertEq(preview.actualMint, 3_000_000);
        assertTrue(preview.inceptionHash != first.inceptionHash);
        vm.prank(ALICE);
        DepositReceipt memory second = vault.deposit(1e18, 2e18, 0, mark);
        assertEq(second.generation, 2);
        assertEq(second.actualSupplyAfter, 3_000_000);
        assertEq(second.benchmarkSupplyAfter, 3_000_000);
        assertTrue(second.inceptionHash != first.inceptionHash);
        InceptionRecord memory inception = vault.getInceptionRecord();
        assertEq(inception.generation, 2);
        assertEq(inception.inceptionHash, second.inceptionHash);
        assertEq(inception.openingQuote, 3_000_000);
    }

    function test_zeroSupplyWithUnclearedInventoryRejectsPreviewAndDeposit() public {
        vm.prank(ALICE);
        vault.deposit(3e18, 4e18, 0, _mark());
        vault.simulateUnclearedZeroSupplyForTest(ALICE);
        assertEq(vault.totalSupply(), 0);
        vm.expectRevert(Inventory.NonemptyInventory.selector);
        vault.previewDeposit(1e18, 2e18, 0, _mark());
        vm.prank(ALICE);
        vm.expectRevert(Inventory.NonemptyInventory.selector);
        vault.deposit(1e18, 2e18, 0, _mark());
        assertEq(token0.balanceOf(address(router)), 3e18);
        assertEq(token1.balanceOf(address(router)), 4e18);
        assertEq(vault.totalSupply(), 0);
    }

    function _mark() internal view returns (CommonMark memory mark) {
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = 6;
        mark.sourceIdentity = bytes32(uint256(0x5a11));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;
    }
}

contract VaultReentrantToken is MockERC20 {
    EnsembleVault internal vault;
    CommonMark internal mark;
    bool internal attack;

    constructor() MockERC20("Synthetic Vault Reentrant", "sVREENT", 18) {}

    function configure(EnsembleVault vault_, CommonMark memory mark_) external {
        vault = vault_;
        mark = mark_;
        attack = true;
    }

    function transferFrom(address from, address to, uint256 amount) public override returns (bool) {
        if (attack) {
            attack = false;
            vault.deposit(3e18, 4e18, 0, mark);
        }
        return super.transferFrom(from, to, amount);
    }
}

contract ReentrantTwoAssetDepositTest is V4HarnessBase {
    EnsembleVault internal vault;
    VaultReentrantToken internal reentrant;

    function setUp() public override {
        super.setUp();
        reentrant = new VaultReentrantToken();
        MockERC20 ordinary = new MockERC20("Synthetic Vault Reentry Ordinary", "sVREORD", 18);
        if (address(reentrant) < address(ordinary)) {
            token0 = reentrant;
            token1 = ordinary;
        } else {
            token0 = ordinary;
            token1 = reentrant;
        }
        currency0 = Currency.wrap(address(token0));
        currency1 = Currency.wrap(address(token1));
        _deployHook();
        vault = new EnsembleVault(router, hook, 6);
        token0.mint(ALICE, 100e18);
        token1.mint(ALICE, 100e18);
        vm.startPrank(ALICE);
        token0.approve(address(vault), type(uint256).max);
        token1.approve(address(vault), type(uint256).max);
        vm.stopPrank();
        CommonMark memory mark = _mark();
        reentrant.configure(vault, mark);
    }

    function test_reentrantTokenDepositFailsClosedWithoutStateMutation() public {
        uint256 alice0Before = token0.balanceOf(ALICE);
        uint256 alice1Before = token1.balanceOf(ALICE);
        vm.prank(ALICE);
        vm.expectRevert(EnsembleVault.ReentrantCall.selector);
        vault.deposit(3e18, 4e18, 0, _mark());
        assertEq(vault.totalSupply(), 0);
        assertEq(token0.balanceOf(address(router)), 0);
        assertEq(token1.balanceOf(address(router)), 0);
        assertEq(token0.balanceOf(ALICE), alice0Before);
        assertEq(token1.balanceOf(ALICE), alice1Before);
        InventorySnapshot memory inventory = vault.getInventory();
        assertEq(inventory.generation, 0);
        assertEq(inventory.benchmarkShares, 0);
    }

    function _mark() internal view returns (CommonMark memory mark) {
        mark.mark0 = 1e18;
        mark.mark1 = 1e18;
        mark.markDecimals = 18;
        mark.quoteDecimals = 6;
        mark.sourceIdentity = bytes32(uint256(0x5a11));
        mark.observedAt = uint64(block.timestamp);
        mark.maxAge = 100;
    }
}

