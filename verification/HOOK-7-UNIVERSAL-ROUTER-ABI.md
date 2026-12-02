---
document: hook-7-universal-router-abi
date: 2026-12-02
status: resolved for fresh independent design review; no writer dispatch
model: Kimi K3.1 Pro only
---

# HOOK-7 Universal Router ABI resolution

## Verdict

**RESOLVED — exactly one encoding is authenticated for the deployed runtime.**
The Ethereum Sepolia address is `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b` on chain `11155111`, matching the official Uniswap deployment listing.[9]
Sourcify reports exact creation and runtime matches, and Blockscout reports a fully verified `UniversalRouter`; the retained public RPC runtime is byte-identical to both verified-source responses.[1][2]

This resolution is a design input, not implementation approval. Writer A and Writer B remain blocked until the repaired design and this resolution receive a fresh independent design-review PASS. No fallback tuple, command set, action set, selector, or recipient convention is permitted.

## Runtime and source identity

| Item | Frozen value |
|---|---|
| Chain | Ethereum Sepolia, `11155111` |
| Router | `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b` |
| Runtime length | `19540` bytes |
| Runtime SHA-256 | `eb3c56c399548364f753d0e8a363dcdbc626127e3000fdc589e93d31f1513786` |
| Runtime Keccak-256 | `0x14f7c9253a5406bafa90cb512f4a2db2a10513886603e7a9b4a2e72329e944f4` |
| Deployment transaction | `0x2a7f0a0a45a7f76c1d8f5befb07e8376eff87a8fccde2e6bba798a2fc5978f4f` |
| Deployment block | `7259601` |
| Sourcify match ID | `6204790`; creation/runtime `exact_match` |
| Compiler | `0.8.26+commit.8a97fa7a` |
| Compilation | Cancun, via-IR, optimizer enabled, `44444444` runs, IPFS metadata |
| Universal Router commit | `6a43ced9f7caa7d35cac4bd4fa7da7cf7fc07a1f` |
| v4-periphery commit | `39f762be4da8fdac49e1d1e067a44a98d3dfebbc` |
| v4-core submodule at that periphery pin | `b619b6718e31aa5b4fa0286520c455ceb950276d` |

The Universal Router pin contains the v4-periphery submodule at the stated periphery commit.[3]
The periphery tree contains the exact `IV4Router.sol` blob whose five-field struct is retained in the evidence comparison.[4]
The comparison covers all 21 verified `contracts/**` files and all 23 verified periphery-owned `src/**` files: every verified content byte string has the same Git blob SHA-1 as the official pinned tree.[3][4]
The deployment transaction, deployment block, compiler settings, and immutable transformations are retained from Sourcify's exact-match record.[1]
This is stronger than matching only a runtime hash or reading current `main`.

## Frozen entrypoint, command, and actions

The only permitted outer call is:

```text
execute(bytes commands, bytes[] inputs, uint256 deadline)
selector = 0x3593564c
commands = 0x10
inputs.length = 1
msg.value = 0
```

`0x10` is `V4_SWAP`.
The two-argument `execute(bytes,bytes[])` overload exists but is not accepted for S33/S34 because the stage requires an explicit deadline.[10]
The pinned `Dispatcher` masks command flags with `0x3f` and dispatches `V4_SWAP` to `_executeActions(inputs)`.[8]
The pinned `UniversalRouter` defines the two-argument public overload and the locked execution path.[10]

The single V4 input is:

```text
abi.encode(
  0x060c0f,                       // bytes actions
  [swapParams, settleParams, takeParams] // bytes[] params
)
```

The action values are authenticated by the pinned `Actions.sol`: `SWAP_EXACT_IN_SINGLE=0x06`, `SETTLE_ALL=0x0c`, and `TAKE_ALL=0x0f`.[7]
The same official library leaves `DONATE=0x0a` outside the permitted sequence.[7]
Their order is mandatory.
No `FLAG_ALLOW_REVERT`, additional action, additional command, or PositionManager call is allowed.

## Exact swap tuple: five fields, no `minHopPriceX36`

The deployed source's `IV4Router.ExactInputSingleParams` is exactly:[5]

```solidity
struct ExactInputSingleParams {
    PoolKey poolKey;
    bool zeroForOne;
    uint128 amountIn;
    uint128 amountOutMinimum;
    bytes hookData;
}
```

The canonical tuple type is therefore:

```text
((address,address,uint24,int24,address),bool,uint128,uint128,bytes)
```

`minHopPriceX36` is **absent**. It has no value in this encoding: the manifest field must be JSON `null`, and any six-field tuple or numeric `minHopPriceX36` is a hard mismatch. The six-field candidate in the superseded design is rejected and must never be attempted as a fallback.

The three action parameter encodings are:

```text
params[0] = abi.encode(
  ((currency0,currency1,3000,60,hooks), zeroForOne,
   amountIn, amountOutMinimum, 0x)
)
params[1] = abi.encode(inputCurrency, amountIn)          // SETTLE_ALL
params[2] = abi.encode(outputCurrency, amountOutMinimum) // TAKE_ALL
```

`inputCurrency = zeroForOne ? currency0 : currency1`; `outputCurrency` is the other currency. `hookData` is empty. The swap's amount-in and amount-out-minimum are `uint128`; the settle/take amounts are `uint256`.

## Recipient and payer semantics

`SETTLE_ALL(currency,maxAmount)` reads the full debt, requires it not to exceed `maxAmount`, and settles from `msgSender()`.
`TAKE_ALL(currency,minAmount)` reads the full credit, enforces the minimum, and calls `_take(currency,msgSender(),amount)`.[6]
The pinned swap routine also independently enforces `amountOutMinimum` before settlement and taking occur.[6]
`Dispatcher.msgSender()` resolves to the original lock initiator, namely the externally owned account that called `execute`.[8]
There is **no recipient argument** in `TAKE_ALL` and no opt-in recipient flag in this sequence.

For S33/S34, the deployer must be the outer `execute` caller and the manifest's recipient. The expected output token transfer must go to that same address. Encoding an extra recipient into `TAKE_ALL`, using `ADDRESS_THIS`, or expecting the Router/PoolManager to retain output is a fixture failure.

## Exact-calldata fixtures

`verification/testnet-readiness/ethereum-sepolia/router-abi/router-calldata-fixtures.json` contains complete calldata byte strings, lengths, SHA-256, and Keccak-256 for:

- `positive-zero-for-one-five-field`
- `positive-one-for-zero-five-field`
- `negative-six-field-minHopPriceX36`
- `negative-wrong-command`
- `negative-wrong-action-order`
- `negative-two-argument-execute`
- `negative-take-all-recipient-field`

Fixture file SHA-256: `407cb4aa449ecc32fd179397a84990bb3b77df0afe329df52c9c0bbdd64d8ca9`. The positive fixtures are the only accepted construction. Every negative fixture must fail before signing; none is a live transaction candidate.

## Evidence integrity and replay boundary

The evidence index is `verification/testnet-readiness/ethereum-sepolia/router-abi/evidence-manifest.json`, SHA-256 `527e5951c305b84ac669fdcf8439fb89fcc1eaddb14d5d2f8de25b0bee995cd4`. It inventories 58 retained public captures and derived comparisons with their byte lengths and SHA-256 hashes. Important primary captures are:

| Capture | SHA-256 |
|---|---|
| `sourcify-v2-contract.json` | `abeda3edf270ee6c233228893e69df58e0dbeb1c1cdabc42b59440f35cd1f3bd` |
| `blockscout-contract.json` | `12cca182f02994b4f5ec73a5de310dd238ef6deca3a87ddcc29fde3e572ddd0b` |
| `publicnode-eth-getCode-latest.json` | `7148d9a12bcdbe7e77c9eaed1ad83c48ad1f8bbfa3678b6cdcc5f1e25c8d416b` |
| `source-pin-comparison.json` | `df34ee190e9be148a01ce1ae777203f24cd72243fc34d95ab1abe52986d84d57` |

The runtime capture was read at public RPC block `0xbafaba`. Execution must re-read the official address and runtime at a fresh pinned block and require the same hashes. A changed address, runtime, verified source, pinned blob, ABI, selector, command, action, tuple, or recipient semantic is `BLOCKED`, not an opportunity to try another encoding.

Only bounded public HTTPS retrieval and read-only `eth_getCode`/`eth_getBlockByNumber` were used. No Forge/Anvil, Git command, wallet/Keychain, signing, broadcast, publication, explorer submission, or hackathon submission occurred. Fork and live read-only simulations remain later gates; they do not substitute for this source resolution.

## Sources

[1] https://sourcify.dev/server/v2/contract/11155111/0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b?fields=all — Sourcify exact-match verified UniversalRouter contract
    > "matchId":"6204790","creationMatch":"exact_match","runtimeMatch":"exact_match"
    > "struct ExactInputSingleParams {
PoolKey poolKey;
bool zeroForOne;
uint128 amountIn;
uint128 amountOutMinimum;
bytes hookData;
    }"
[2] https://eth-sepolia.blockscout.com/api/v2/smart-contracts/0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b — Blockscout fully verified UniversalRouter contract
    > "name":"UniversalRouter"
    > "is_verified":true
    > "is_fully_verified":true
    > "struct ExactInputSingleParams {
PoolKey poolKey;
bool zeroForOne;
uint128 amountIn;
uint128 amountOutMinimum;
bytes hookData;
    }"
[3] https://github.com/Uniswap/universal-router/tree/6a43ced9f7caa7d35cac4bd4fa7da7cf7fc07a1f — Universal Router official source pin
    > "lib/v4-periphery 39f762be4da8fdac49e1d1e067a44a98d3dfebbc commit"
[4] https://github.com/Uniswap/v4-periphery/tree/39f762be4da8fdac49e1d1e067a44a98d3dfebbc — v4-periphery official source pin
    > "src/interfaces/IV4Router.sol f42715aa03c8c8db4d900bca425ff67e0e029204 blob"
[5] https://raw.githubusercontent.com/Uniswap/v4-periphery/39f762be4da8fdac49e1d1e067a44a98d3dfebbc/src/interfaces/IV4Router.sol — Pinned IV4Router source
    > "struct ExactInputSingleParams {
PoolKey poolKey;
bool zeroForOne;
uint128 amountIn;
uint128 amountOutMinimum;
bytes hookData;
    }"
[6] https://raw.githubusercontent.com/Uniswap/v4-periphery/39f762be4da8fdac49e1d1e067a44a98d3dfebbc/src/V4Router.sol — Pinned V4Router source
    > "if (action == Actions.SETTLE_ALL) {
(Currency currency, uint256 maxAmount) = params.decodeCurrencyAndUint256();
uint256 amount = _getFullDebt(currency);
if (amount > maxAmount) revert V4TooMuchRequested(maxAmount, amount);
_settle(currency, msgSender(), amount);
return;
    } else if (action == Actions.TAKE_ALL) {
(Currency currency, uint256 minAmount) = params.decodeCurrencyAndUint256();
uint256 amount = _getFullCredit(currency);
if (amount < minAmount) revert V4TooLittleReceived(minAmount, amount);
_take(currency, msgSender(), amount);"
    > "if (amountOut < params.amountOutMinimum) revert V4TooLittleReceived(params.amountOutMinimum, amountOut);"
[7] https://raw.githubusercontent.com/Uniswap/v4-periphery/39f762be4da8fdac49e1d1e067a44a98d3dfebbc/src/libraries/Actions.sol — Pinned Actions source
    > "uint256 constant SWAP_EXACT_IN_SINGLE = 0x06;"
    > "uint256 constant DONATE = 0x0a;"
    > "uint256 constant SETTLE_ALL = 0x0c;"
    > "uint256 constant TAKE_ALL = 0x0f;"
[8] https://raw.githubusercontent.com/Uniswap/universal-router/6a43ced9f7caa7d35cac4bd4fa7da7cf7fc07a1f/contracts/base/Dispatcher.sol — Pinned Dispatcher source
    > "uint256 command = uint8(commandType & Commands.COMMAND_TYPE_MASK);"
    > "if (command == Commands.V4_SWAP) {
// pass the calldata provided to V4SwapRouter._executeActions (defined in BaseActionsRouter)
_executeActions(inputs);"
    > "function msgSender() public view override returns (address) {
return _getLocker();
    }"
[9] https://developers.uniswap.org/docs/protocols/v4/deployments.md — Official Uniswap v4 deployments
    > "| Universal Router | `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b` |"
[10] https://raw.githubusercontent.com/Uniswap/universal-router/6a43ced9f7caa7d35cac4bd4fa7da7cf7fc07a1f/contracts/UniversalRouter.sol — Pinned UniversalRouter entrypoint source
    > "function execute(bytes calldata commands, bytes[] calldata inputs, uint256 deadline)
external
payable
checkDeadline(deadline)"
    > "function execute(bytes calldata commands, bytes[] calldata inputs) public payable override isNotLocked {"
