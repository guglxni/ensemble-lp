# Judge epoch

Epoch 2 is open on Ethereum Sepolia, Base Sepolia, and Unichain Sepolia. Each hook is `AFTER_SWAP` only. A visitor connects a wallet, mints the mock tokens, commits one five-bin forecast, and later reveals it. Swaps that the hook counts happen only after the deployer places the five positions and the epoch is `ACTIVE`.

This is unaudited testnet software. There is no commit bond. The cohort cap is 32. The mock tokens are not valuable.

The contract caps a phase at 30 days. These windows fit under that cap. Commit and reveal land a few seconds after 16:00 and 20:00 UTC because the mined block was slightly later than the script's clock. Activation and the close cap are the absolute timestamps below.

| | Ethereum Sepolia | Base Sepolia | Unichain Sepolia |
| --- | --- | --- | --- |
| Chain id | 11155111 | 84532 | 1301 |
| RPC | `https://ethereum-sepolia-rpc.publicnode.com` | `https://sepolia.base.org` | `https://sepolia.unichain.org` |
| Hook | [`0x4619f77908B6377a993F5E90B5dEf07F9Af48040`](https://sepolia.etherscan.io/address/0x4619f77908B6377a993F5E90B5dEf07F9Af48040) | [`0xb4904CF42970487C3fD53f7faA7546E6f2ecc040`](https://sepolia.basescan.org/address/0xb4904CF42970487C3fD53f7faA7546E6f2ecc040) | [`0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040`](https://sepolia.uniscan.xyz/address/0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040) |
| Router (activator) | [`0x11ae3A96c3a43Ba5754cD43DE16735450596eF21`](https://sepolia.etherscan.io/address/0x11ae3A96c3a43Ba5754cD43DE16735450596eF21) | [`0x00C95D4164b9Df4e16eB6CA83247b8dDA5490c0f`](https://sepolia.basescan.org/address/0x00C95D4164b9Df4e16eB6CA83247b8dDA5490c0f) | [`0x00C95D4164b9Df4e16eB6CA83247b8dDA5490c0f`](https://sepolia.uniscan.xyz/address/0x00C95D4164b9Df4e16eB6CA83247b8dDA5490c0f) |
| Public swap router | [`0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233`](https://sepolia.etherscan.io/address/0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233) | [`0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7`](https://sepolia.basescan.org/address/0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7) | [`0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7`](https://sepolia.uniscan.xyz/address/0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7) |
| Pool id | `0xd9316b3b7001261752f85765d8e26b57978b4fb475740cee0ad4e3437f5b0919` | `0x25bd53b5116d92124328908bf47c898c76aa9187581f2696faa1ef2821f40843` | `0x1b0c71027e46625f012c9f8b75f3454728d6ce88cfacab64d034af225ad778fb` |
| Token0 / token1 | `0x04080CEd4ab2870EC4D08BF7cCd0aA33BAeCfd12` / `0xfA6de96B94c4232f1c22dc99B753B1DC2f9415A4` | `0x93b20A2ede62562e37197B7BAf492dA2AA5CAc0d` / `0xFB08F7f8Fb3105f15349bab2E3b67035424E4e49` | same addresses as Base, separate contracts |
| Callback proxy | [`0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`](https://sepolia.etherscan.io/address/0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4) | [`0x476F44b11F5C942c58f4c8E3d0300E5710743585`](https://sepolia.basescan.org/address/0x476F44b11F5C942c58f4c8E3d0300E5710743585) | [`0x775c9B990ADe401060B78D0e98684eEf8d2466C1`](https://sepolia.uniscan.xyz/address/0x775c9B990ADe401060B78D0e98684eEf8d2466C1) |
| Hook deploy tx | [`0x7438fff9…`](https://sepolia.etherscan.io/tx/0x7438fff9f5425ef166a8e2ef1fc9108bcd2c554d94daed578f1776f3f03d0d9d) | [`0x9340832e…`](https://sepolia.basescan.org/tx/0x9340832e26a89746976ce00ebd16d10a887138c218e7b8034122e6a8403219ef) | [`0x578b254f…`](https://sepolia.uniscan.xyz/tx/0x578b254fffd8a66760db70a0db9cfa519395b57d8bde4205ad614d8e85223af0) |
| Open judge tx | [`0x65424aed…`](https://sepolia.etherscan.io/tx/0x65424aed577a456a554e7f3a5107b7ef9e08db18020a77e619739315fb7032f9) | [`0xca7ba3ed…`](https://sepolia.basescan.org/tx/0xca7ba3edee6efea23d4edc2e182c2872de11c495079ceac80de0a147078d125f) | [`0x32d86409…`](https://sepolia.uniscan.xyz/tx/0x32d864091975ab94bf09d44fecb192a3b2221bc94562175a0345d9ad03574669) |
| Epoch | 2, phase `COMMIT` | 2, phase `COMMIT` | 2, phase `COMMIT` |
| Commit deadline | 2026-12-11 16:00:24 UTC | 2026-12-11 16:00:14 UTC | 2026-12-11 16:00:17 UTC |
| Reveal deadline | 2026-12-11 20:00:24 UTC | 2026-12-11 20:00:14 UTC | 2026-12-11 20:00:17 UTC |
| Activation deadline | 2026-12-11 22:00:00 UTC | 2026-12-11 22:00:00 UTC | 2026-12-11 22:00:00 UTC |
| Close cap | 2026-12-12 06:00:00 UTC | 2026-12-12 06:00:00 UTC | 2026-12-12 06:00:00 UTC |
| Config hash | `0xdbf51a5986f3b45dcf452bd6e4d58a3112c6fd7b7ce823c5573fd69739cc9c06` | `0x0ac57f4b31df2196f4f5d25da160fe55712852dc45d784f4df82a564d0cbadfe` | `0x5e6070581bf1015e32687a73b6c8cac765698a7585aef180c959db77d0d1a7c9` |

Observation lasts 10 hours once liquidity is placed, and it cannot run past the close cap. Finalize is permissionless 120 seconds after observation ends. The Reactive callback proxies were read back on 2026-12-04: 218 bytes, identical `sha256` `f5938b3271bd8a450c33e7f0a0930da35e0cb7a1b00183ebd81bf4a0438a13b3`. No Reactive keeper was deployed.

Pool fee is 3000 and tick spacing is 60. One config for all three lanes is `deployments/judge-demo.json`. Per-lane receipts, ABIs, and the full transaction list are `deployments/<lane>/open-roster/deployment.json`.

## 1. Read it on an explorer

Open the hook and call `getState()`. `phase` is `1` (`COMMIT`) and `epoch` is `2` while the commit window is open. `forecastCommitment` computes the hash for a wallet without sending a transaction.

## 2. Commit, reveal, and swap from a wallet

Use the hook, tokens, and router for the chain you are on. The sample below is Base Sepolia. Replace the RPC and addresses from the table for the other two chains.

Mint either mock token to your wallet. `mint` is public:

```bash
cast send 0x93b20A2ede62562e37197B7BAf492dA2AA5CAc0d "mint(address,uint256)" "$ME" 1000000000000000000000 \
  --rpc-url https://sepolia.base.org
```

Pick a secret `bytes32` salt and five WAD weights that sum to `1e18`, each at least `1e12`. This forecast is 10% / 20% / 40% / 20% / 10%:

```bash
cast call 0xb4904CF42970487C3fD53f7faA7546E6f2ecc040 \
  "forecastCommitment(uint64,int24,bytes32,bytes32,address,uint256[5],bytes32)(bytes32)" \
  2 -120 "$GRID" "$ROSTER" "$ME" "[100000000000000000,200000000000000000,400000000000000000,200000000000000000,100000000000000000]" "$SALT" \
  --rpc-url https://sepolia.base.org
```

`openingReferenceTick`, `gridHash`, and `rosterHash` come from `getState()`. Then `commit` that hash before the commit deadline. One commitment per address. The 33rd address reverts.

After the commit deadline, anyone may call `beginReveal()`. During the reveal window, `reveal` the same five numbers and the salt. After the reveal deadline, anyone may call `lockCohort()`.

Swaps revert until the epoch is `ACTIVE`. The deployer calls `activate` on the router before 22:00 UTC on 11 December 2026. After that, approve the public swap router and trade. The pool key is `(token0, token1, 3000, 60, hook)`:

```bash
cast send 0x93b20A2ede62562e37197B7BAf492dA2AA5CAc0d "approve(address,uint256)" \
  0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7 1000000000000000000 --rpc-url https://sepolia.base.org
cast send 0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7 \
  "swapExactInput((address,address,uint24,int24,address),bool,uint256,uint256,address,uint256)" \
  "(0x93b20A2ede62562e37197B7BAf492dA2AA5CAc0d,0xFB08F7f8Fb3105f15349bab2E3b67035424E4e49,3000,60,0xb4904CF42970487C3fD53f7faA7546E6f2ecc040)" \
  true 1000000000000000 0 "$ME" "$DEADLINE" --rpc-url https://sepolia.base.org
```

`requestClose` is permissionless at the observation end. `finalizeManual` is permissionless 120 seconds later.

## 3. Frontend

`frontend/src/config/judgeLanes.ts` exports the same three lanes, explorers, and windows. The synthetic demo UI does not send these transactions. A wallet uses the calls above, or a later UI can import that module.

## Limits

Testnet only. No audit. Cohort cap 32. No commit bond, so the first 32 committers can fill the epoch and refuse to reveal. v1 contracts under `protocol/src` were not modified. The hook does not pull tokens and does not enable `beforeSwapReturnDelta`.
