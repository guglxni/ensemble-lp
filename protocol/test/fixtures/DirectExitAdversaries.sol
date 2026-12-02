// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.26;

import {MockERC20} from "solmate/src/test/utils/mocks/MockERC20.sol";
import {Currency} from "v4-core/src/types/Currency.sol";
import {EnsembleVault} from "../../src/EnsembleVault.sol";
import {EnsembleRouter} from "../../src/EnsembleRouter.sol";
import {EnsembleHook} from "../../src/EnsembleHook.sol";
import {VaultExitRequest} from "../../src/types/VaultTypes.sol";
import {Vm} from "forge-std/Vm.sol";

contract DirectExitAdversarialToken is MockERC20 {
    enum Mode {
        EXACT,
        UNDERPAY_PAYOUT,
        UNDERPAY_OBLIGATION,
        DONATE_PAYOUT,
        DONATE_OBLIGATION,
        COUNTED
    }

    address internal immutable _router;
    address internal immutable _obligationRecipient;
    Mode public mode;
    uint256 public transferCounter;

    constructor(
        string memory name_,
        string memory symbol_,
        uint8 decimals_,
        address router_,
        address obligationRecipient_
    ) MockERC20(name_, symbol_, decimals_) {
        _router = router_;
        _obligationRecipient = obligationRecipient_;
    }

    function setMode(Mode mode_) external {
        mode = mode_;
    }

    function transfer(address to, uint256 amount) public override returns (bool) {
        uint256 sent = amount;
        if (msg.sender == _router && mode == Mode.UNDERPAY_PAYOUT && to != _obligationRecipient) sent = amount - 1;
        if (msg.sender == _router && mode == Mode.UNDERPAY_OBLIGATION && to == _obligationRecipient) sent = amount - 1;
        bool ok = super.transfer(to, sent);
        if (msg.sender == _router && mode == Mode.DONATE_PAYOUT && to != _obligationRecipient) _mint(_router, 1);
        if (msg.sender == _router && mode == Mode.DONATE_OBLIGATION && to == _obligationRecipient) _mint(_router, 1);
        ++transferCounter;
        return ok;
    }
}

contract DirectExitComparatorVault is EnsembleVault {
    constructor(EnsembleRouter router_, EnsembleHook hook_, uint8 quoteDecimals_)
        EnsembleVault(router_, hook_, quoteDecimals_)
    {}

    function setActualSharesForTest(address shareOwner, uint256 supply) external {
        totalSupply = supply;
        balanceOf[shareOwner] = supply;
    }

    function setComparatorForTest(
        uint256 passive0,
        uint256 passive1,
        uint256 syntheticSupply,
        uint256 actualDepositResidue,
        uint256 syntheticDepositResidue
    ) external {
        _inventory.passiveBasket0 = passive0;
        _inventory.passiveBasket1 = passive1;
        _inventory.benchmarkShares = syntheticSupply;
        _inventory.actualRemainderTotal = actualDepositResidue;
        _inventory.syntheticRemainderTotal = syntheticDepositResidue;
        _inventory.comparatorAvailable = true;
    }
}

contract DirectExitClaimSource {
    enum Mode {
        EXACT,
        SHORT,
        LYING,
        REVERT,
        DONATE_CROSS_TOKEN,
        REENTER_AND_PAY,
        OVERPAY,
        WRONG_TOKEN,
        RESIDUAL_LIQUIDITY
    }

    Vm internal constant _vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));

    MockERC20 internal immutable _token0;
    MockERC20 internal immutable _token1;
    address internal immutable _router;
    Mode public mode;
    uint256 public donationAmount;
    EnsembleVault public reentryVault;
    bytes public reentryCall;
    address internal _residualManager;
    bytes32 internal _residualPositionSlot;

    constructor(MockERC20 token0_, MockERC20 token1_, address router_) {
        _token0 = token0_;
        _token1 = token1_;
        _router = router_;
    }

    function setMode(Mode mode_, uint256 donationAmount_) external {
        mode = mode_;
        donationAmount = donationAmount_;
    }

    function configureReentry(EnsembleVault vault_, bytes calldata encodedCall) external {
        reentryVault = vault_;
        reentryCall = encodedCall;
    }

    function configureResidualLiquidity(address manager_, bytes32 positionSlot_) external {
        _residualManager = manager_;
        _residualPositionSlot = positionSlot_;
    }

    function collect(bytes32, Currency currency, uint256 expectedAmount) external returns (uint256 collected) {
        if (mode == Mode.REVERT) revert("claim reverted");
        if (mode == Mode.REENTER_AND_PAY) {
            (bool nestedSuccess,) = address(reentryVault).call(reentryCall);
            nestedSuccess;
        }
        MockERC20 named = Currency.unwrap(currency) == address(_token0) ? _token0 : _token1;
        if (mode == Mode.DONATE_CROSS_TOKEN) {
            MockERC20 other = Currency.unwrap(currency) == address(_token0) ? _token1 : _token0;
            other.mint(_router, donationAmount);
        }
        if (mode == Mode.WRONG_TOKEN) {
            MockERC20 other = Currency.unwrap(currency) == address(_token0) ? _token1 : _token0;
            other.mint(_router, expectedAmount);
            return expectedAmount;
        }
        uint256 paid =
            mode == Mode.SHORT ? expectedAmount - 1 : mode == Mode.OVERPAY ? expectedAmount + 1 : expectedAmount;
        named.mint(_router, paid);
        if (mode == Mode.RESIDUAL_LIQUIDITY) _vm.store(_residualManager, _residualPositionSlot, bytes32(uint256(1)));
        return mode == Mode.LYING ? expectedAmount + 1 : paid;
    }
}
