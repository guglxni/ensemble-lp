# Live testnet deployment

> **Testnet only.** Demo tokens are disposable mintable mocks, price marks are owner-supplied demo inputs, and nothing here is production liquidity, an audit, or an economic-performance claim.

This page is **generated** by `python3 -m tools.testnet_live.report` from the retained run summaries under [`deployments/`](../deployments). Re-run `--verify` on the lane runner to re-check every receipt against the chain's finalized head.

## ethereum-sepolia

Chain ID `11155111` · canonical PoolManager [`0xE03A1074c86CFeDd5C142C4F04F1a1536e203543`](https://sepolia.etherscan.io/address/0xE03A1074c86CFeDd5C142C4F04F1a1536e203543)

### Contracts

| Contract | Address |
|---|---|
| `EnsembleHook` (AFTER_SWAP only, CREATE2) | [`0xD519E52279248fa5D1e64B9201535C295fBB8040`](https://sepolia.etherscan.io/address/0xD519E52279248fa5D1e64B9201535C295fBB8040) |
| `EnsembleRouter` | [`0x810fa240b2a644da1e5a8bc6C9C06136E94ef164`](https://sepolia.etherscan.io/address/0x810fa240b2a644da1e5a8bc6C9C06136E94ef164) |
| `EnsembleScoring` | [`0xe5B6E5f83525dB11Aa2DC6D63C2A01AD2D690EBB`](https://sepolia.etherscan.io/address/0xe5B6E5f83525dB11Aa2DC6D63C2A01AD2D690EBB) |
| Swap helper (unlock callback) | [`0xAa60d0Aa4D96A92EFFd691e5d6E462149d8AE603`](https://sepolia.etherscan.io/address/0xAa60d0Aa4D96A92EFFd691e5d6E462149d8AE603) |
| Demo token0 | [`0x3E3Cf50F76E3d387b3130a0901E8f1D834f13683`](https://sepolia.etherscan.io/address/0x3E3Cf50F76E3d387b3130a0901E8f1D834f13683) |
| Demo token1 | [`0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA`](https://sepolia.etherscan.io/address/0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA) |
| Library `DirectExitEvidenceLib` | [`0x9b5E9c365F74FeA300e759F617f8e9d785BdD591`](https://sepolia.etherscan.io/address/0x9b5E9c365F74FeA300e759F617f8e9d785BdD591) |
| Library `DirectExitExecution` | [`0xac340BEa60b4BA6c01C2d811aBaC6aBCf1Bd117b`](https://sepolia.etherscan.io/address/0xac340BEa60b4BA6c01C2d811aBaC6aBCf1Bd117b) |
| Library `DirectExitLegacy` | [`0x19401526D11aDC4eEf71cA1295584a3d79e11384`](https://sepolia.etherscan.io/address/0x19401526D11aDC4eEf71cA1295584a3d79e11384) |
| Library `FiveRangeAllocationExecution` | [`0xf3Afed16E7f0bF93A3F6d9b3D33Fc2757A805CCe`](https://sepolia.etherscan.io/address/0xf3Afed16E7f0bF93A3F6d9b3D33Fc2757A805CCe) |
| Library `ForecastValidation` | [`0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF`](https://sepolia.etherscan.io/address/0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF) |

Pool ID: `0x9461cd3386aa9d0d945ef3737095b4bb00d5530f899bdd98f2d50528578b69d6`

Hook salt `0x00000000000000000000000000000000000000000000000000000000000002f7` mined in 760 attempts (low 14 address bits = `0x40`, AFTER_SWAP only).

### Roles

| Role | Address |
|---|---|
| curatorA | [`0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC`](https://sepolia.etherscan.io/address/0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC) |
| curatorB | [`0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F`](https://sepolia.etherscan.io/address/0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F) |
| deployer | [`0x503906a0743D146cb0202b7De09e1218bd05285d`](https://sepolia.etherscan.io/address/0x503906a0743D146cb0202b7De09e1218bd05285d) |

### Outcome

- Final phase: **FINALIZED**
- Observed swaps: **2**
- Observation window: `1796236200` to `1796236620` (exclusive end)
- Active position-set hash: `0xecf678a0bb5b97f1495b81d588f63405d23fd584612559cf74e1ee8155993510`
- Allocation evidence hash: `0x4799c0926ab1c934748ca80d45506a31560b49ed9ccc4e548772e2b1c78a5650`

- Receipts verified: **30/30** at or below finalized head `12258651` (success status, unchanged block hash)

### Transactions

| Stage | Transaction | Block | Gas used | Finalized |
|---|---|---:|---:|:---:|
| Library ForecastValidation | [`0x72521290528fc5c7a403f136373389126eff7d5c8cb7887d8357f1bfdaf90b47`](https://sepolia.etherscan.io/tx/0x72521290528fc5c7a403f136373389126eff7d5c8cb7887d8357f1bfdaf90b47) | 12258108 | 2726857 | yes |
| Library FiveRangeAllocationExecution | [`0x6d47d141d0969a6747f143de8b007dc7438fef08a45d2552d63a13d3d76d470e`](https://sepolia.etherscan.io/tx/0x6d47d141d0969a6747f143de8b007dc7438fef08a45d2552d63a13d3d76d470e) | 12258109 | 22121784 | yes |
| Library DirectExitExecution | [`0xad59e2a9c587731076e3bcbce5c5a87cdd1076304bd063fe2d72563544710e5e`](https://sepolia.etherscan.io/tx/0xad59e2a9c587731076e3bcbce5c5a87cdd1076304bd063fe2d72563544710e5e) | 12258110 | 23802070 | yes |
| Library DirectExitLegacy | [`0x81e04455e18bb3341e09ac49fb008a8783391d35a395b1f43df00b22ec8e905e`](https://sepolia.etherscan.io/tx/0x81e04455e18bb3341e09ac49fb008a8783391d35a395b1f43df00b22ec8e905e) | 12258111 | 23501441 | yes |
| Library DirectExitEvidenceLib | [`0x6a70375e25585f00cf37cf0b9fb3ca498c1373d820bc152d506e75c80f72aef3`](https://sepolia.etherscan.io/tx/0x6a70375e25585f00cf37cf0b9fb3ca498c1373d820bc152d506e75c80f72aef3) | 12258112 | 14032242 | yes |
| Tokens, Router, Scoring | [`0xb6010e3f5c7757d76b2c9e4c915814012aca9468fd09094e4173896064ad236b`](https://sepolia.etherscan.io/tx/0xb6010e3f5c7757d76b2c9e4c915814012aca9468fd09094e4173896064ad236b) | 12258209 | 4617874 | yes |
| Tokens, Router, Scoring | [`0xe900d6aa039536509eb39646defccad6f23c3993970917771aea3baa18c7b74b`](https://sepolia.etherscan.io/tx/0xe900d6aa039536509eb39646defccad6f23c3993970917771aea3baa18c7b74b) | 12258210 | 4617850 | yes |
| Tokens, Router, Scoring | [`0xeeb715adfe2f94aea43c35de61d9d2842f18bb7a6f75c83e0b11d4636e809e29`](https://sepolia.etherscan.io/tx/0xeeb715adfe2f94aea43c35de61d9d2842f18bb7a6f75c83e0b11d4636e809e29) | 12258211 | 37468200 | yes |
| Tokens, Router, Scoring | [`0x7d37fc891a68eb9024e7695af239487d96ccea615c42088786f183eb52f1d0bf`](https://sepolia.etherscan.io/tx/0x7d37fc891a68eb9024e7695af239487d96ccea615c42088786f183eb52f1d0bf) | 12258212 | 5384556 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x68fb3cb74280b19e7a963418f33756962fcbc5e5c2d8d216b21b0c75393619eb`](https://sepolia.etherscan.io/tx/0x68fb3cb74280b19e7a963418f33756962fcbc5e5c2d8d216b21b0c75393619eb) | 12258214 | 38747761 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x9e5987544f4cea39a32977b63fe8f8b17564935f92609ad80ab378cc4cd4714b`](https://sepolia.etherscan.io/tx/0x9e5987544f4cea39a32977b63fe8f8b17564935f92609ad80ab378cc4cd4714b) | 12258215 | 131272 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x48c5a8ed60ee49ceff66666662a5fb3894c8250ed4bd5f641c25e29544b9c641`](https://sepolia.etherscan.io/tx/0x48c5a8ed60ee49ceff66666662a5fb3894c8250ed4bd5f641c25e29544b9c641) | 12258217 | 3703938 | yes |
| Initialise canonical v4 pool | [`0x7f81e3e29b9fe2a7ab962c3e09a2b256a355202d9aeec1b4e76dbac3681a0744`](https://sepolia.etherscan.io/tx/0x7f81e3e29b9fe2a7ab962c3e09a2b256a355202d9aeec1b4e76dbac3681a0744) | 12258218 | 145430 | yes |
| Open epoch 1 | [`0xa5e311c1dcb4d6fcc6bb9302d1389a29449139f6181a5bfe2e9d52ce082a989a`](https://sepolia.etherscan.io/tx/0xa5e311c1dcb4d6fcc6bb9302d1389a29449139f6181a5bfe2e9d52ce082a989a) | 12258220 | 1050765 | yes |
| Curator A commits | [`0x9a76135921105c588b6dc80de63492d48c06dd050fc69243b94d741bf7afd9a7`](https://sepolia.etherscan.io/tx/0x9a76135921105c588b6dc80de63492d48c06dd050fc69243b94d741bf7afd9a7) | 12258226 | 133581 | yes |
| Curator B commits | [`0x85a17d49df8011e60909e5b1001fd25dcf78317cef310d52c52f3537749dad3c`](https://sepolia.etherscan.io/tx/0x85a17d49df8011e60909e5b1001fd25dcf78317cef310d52c52f3537749dad3c) | 12258228 | 135724 | yes |
| Mint demo inventory | [`0xa81e98c30eec06c8ef988e37a24532fca92dfcd86c6e5b5785be8b3b0ccda6dd`](https://sepolia.etherscan.io/tx/0xa81e98c30eec06c8ef988e37a24532fca92dfcd86c6e5b5785be8b3b0ccda6dd) | 12258230 | 238194 | yes |
| Mint demo inventory | [`0x89ea4287ef1e04fe565e50f5ab60638abe7e4d8a62b405c80bc680896a465027`](https://sepolia.etherscan.io/tx/0x89ea4287ef1e04fe565e50f5ab60638abe7e4d8a62b405c80bc680896a465027) | 12258231 | 238194 | yes |
| Mint demo inventory | [`0x3c23e32f7bcb2f9a838db51313264a73ed1a0a868555ca91d06697aca91ca96b`](https://sepolia.etherscan.io/tx/0x3c23e32f7bcb2f9a838db51313264a73ed1a0a868555ca91d06697aca91ca96b) | 12258232 | 140274 | yes |
| Mint demo inventory | [`0x3b1472a4139e7c1d706ea3b7772b229c61c80a68148b6757c72c903ea3b7f687`](https://sepolia.etherscan.io/tx/0x3b1472a4139e7c1d706ea3b7772b229c61c80a68148b6757c72c903ea3b7f687) | 12258233 | 140274 | yes |
| Start reveal phase | [`0x6d536e979ea262235ef44498c2680ab227b80a4ee6a03685b2836f1c1a7ef9db`](https://sepolia.etherscan.io/tx/0x6d536e979ea262235ef44498c2680ab227b80a4ee6a03685b2836f1c1a7ef9db) | 12258254 | 30624 | yes |
| Curator A reveals | [`0xf805c7c1bf81c08e8fb07e587448d345d24add5cdaa219841c05e81e75bcff6c`](https://sepolia.etherscan.io/tx/0xf805c7c1bf81c08e8fb07e587448d345d24add5cdaa219841c05e81e75bcff6c) | 12258255 | 700171 | yes |
| Curator B reveals | [`0x09f02782932e6f007808548276f2c0bb1c0858d0ed0f1be9ad3aa1408537ae0c`](https://sepolia.etherscan.io/tx/0x09f02782932e6f007808548276f2c0bb1c0858d0ed0f1be9ad3aa1408537ae0c) | 12258259 | 702314 | yes |
| Lock valid cohort | [`0xc3d06096f5f66f2f3dfc31d07c9d62e7d32f6c3bd4097d06a8bcc22dab06a9bd`](https://sepolia.etherscan.io/tx/0xc3d06096f5f66f2f3dfc31d07c9d62e7d32f6c3bd4097d06a8bcc22dab06a9bd) | 12258289 | 1290126 | yes |
| Apply five-range allocation | [`0x302f13b3af7160153f809dea8fde5667ed9190ea508c43e9973fedee2f550dcb`](https://sepolia.etherscan.io/tx/0x302f13b3af7160153f809dea8fde5667ed9190ea508c43e9973fedee2f550dcb) | 12258315 | 3899380 | yes |
| Swap 1 (observed) | [`0x01d5bc71c6b9b33a50fd18f264ac066401cd0459bd239051f257985783158fd3`](https://sepolia.etherscan.io/tx/0x01d5bc71c6b9b33a50fd18f264ac066401cd0459bd239051f257985783158fd3) | 12258319 | 391794 | yes |
| Swap 2, opposite direction (observed) | [`0x5f31aa759c927f7915e11039fd4fe3b31ca4a0568b3131d5af50d4606e25d135`](https://sepolia.etherscan.io/tx/0x5f31aa759c927f7915e11039fd4fe3b31ca4a0568b3131d5af50d4606e25d135) | 12258322 | 293594 | yes |
| Flush occupancy at exclusive end | [`0x748718f2bdf71d57521f8a52219d1e17c41a58a2b2ca85cfee0e3953c0bd2751`](https://sepolia.etherscan.io/tx/0x748718f2bdf71d57521f8a52219d1e17c41a58a2b2ca85cfee0e3953c0bd2751) | 12258347 | 74087 | yes |
| Score epoch, update weights | [`0x869dcc7acd9a3fe56277cebac65f22571137adb621e01446a24ebd12dbdd9512`](https://sepolia.etherscan.io/tx/0x869dcc7acd9a3fe56277cebac65f22571137adb621e01446a24ebd12dbdd9512) | 12258351 | 1574480 | yes |
| Remove five positions | [`0x20931458b50dac47fb61f29a5b95e65322f11022cea32236cf2ea6ab81667dc8`](https://sepolia.etherscan.io/tx/0x20931458b50dac47fb61f29a5b95e65322f11022cea32236cf2ea6ab81667dc8) | 12258355 | 795052 | yes |

## unichain-sepolia

Chain ID `1301` · canonical PoolManager [`0x00B036B58a818B1BC34d502D3fE730Db729e62AC`](https://sepolia.uniscan.xyz/address/0x00B036B58a818B1BC34d502D3fE730Db729e62AC)

### Contracts

| Contract | Address |
|---|---|
| `EnsembleHook` (AFTER_SWAP only, CREATE2) | [`0xecAC20969ABf12542B1B5F28aF4931f3bE464040`](https://sepolia.uniscan.xyz/address/0xecAC20969ABf12542B1B5F28aF4931f3bE464040) |
| `EnsembleRouter` | [`0x4709CC6F4d439C03e40bAAa76dbFA2e999c7BceB`](https://sepolia.uniscan.xyz/address/0x4709CC6F4d439C03e40bAAa76dbFA2e999c7BceB) |
| `EnsembleScoring` | [`0x86B17Bf9eA1029dE5974f7e460dAcf5860100553`](https://sepolia.uniscan.xyz/address/0x86B17Bf9eA1029dE5974f7e460dAcf5860100553) |
| Swap helper (unlock callback) | [`0x2009707Ea99E6D41Cdeb1673A656D9d297B5184f`](https://sepolia.uniscan.xyz/address/0x2009707Ea99E6D41Cdeb1673A656D9d297B5184f) |
| Demo token0 | [`0x1f2680bA2A8DF0380058f55dBF3f9e20333C71D7`](https://sepolia.uniscan.xyz/address/0x1f2680bA2A8DF0380058f55dBF3f9e20333C71D7) |
| Demo token1 | [`0x797054D8eC2238E1C66cF34631832f4e483350C5`](https://sepolia.uniscan.xyz/address/0x797054D8eC2238E1C66cF34631832f4e483350C5) |
| Library `DirectExitEvidenceLib` | [`0x9b5E9c365F74FeA300e759F617f8e9d785BdD591`](https://sepolia.uniscan.xyz/address/0x9b5E9c365F74FeA300e759F617f8e9d785BdD591) |
| Library `DirectExitExecution` | [`0xac340BEa60b4BA6c01C2d811aBaC6aBCf1Bd117b`](https://sepolia.uniscan.xyz/address/0xac340BEa60b4BA6c01C2d811aBaC6aBCf1Bd117b) |
| Library `DirectExitLegacy` | [`0x19401526D11aDC4eEf71cA1295584a3d79e11384`](https://sepolia.uniscan.xyz/address/0x19401526D11aDC4eEf71cA1295584a3d79e11384) |
| Library `FiveRangeAllocationExecution` | [`0xf3Afed16E7f0bF93A3F6d9b3D33Fc2757A805CCe`](https://sepolia.uniscan.xyz/address/0xf3Afed16E7f0bF93A3F6d9b3D33Fc2757A805CCe) |
| Library `ForecastValidation` | [`0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF`](https://sepolia.uniscan.xyz/address/0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF) |

Pool ID: `0xc882f47cce10e11434f1530a0d7026a1c84b8162d46e6823a7b7ad442f0d43ae`

Hook salt `0x0000000000000000000000000000000000000000000000000000000000000801` mined in 2050 attempts (low 14 address bits = `0x40`, AFTER_SWAP only).

### Roles

| Role | Address |
|---|---|
| curatorA | [`0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC`](https://sepolia.uniscan.xyz/address/0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC) |
| curatorB | [`0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F`](https://sepolia.uniscan.xyz/address/0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F) |
| deployer | [`0x503906a0743D146cb0202b7De09e1218bd05285d`](https://sepolia.uniscan.xyz/address/0x503906a0743D146cb0202b7De09e1218bd05285d) |

### Outcome

- Final phase: **FINALIZED**
- Observed swaps: **2**
- Observation window: `1796239863` to `1796240283` (exclusive end)
- Active position-set hash: `0x67794be7f7336cc1173826b468c67fa6ee6235b70072c3d4d7d46905acf24e22`
- Allocation evidence hash: `0xc09cf7a7f7911988a59dff6cf6f202389bf7c2388a3dc0be3ca4aaa3bc387cdf`

- Receipts verified: **30/30** at or below finalized head `69388003` (success status, unchanged block hash)

### Transactions

| Stage | Transaction | Block | Gas used | Finalized |
|---|---|---:|---:|:---:|
| Library ForecastValidation | [`0x3c46384c79ae9bfa24796a924f1da092a880ed022fcbc742186318c305c70602`](https://sepolia.uniscan.xyz/tx/0x3c46384c79ae9bfa24796a924f1da092a880ed022fcbc742186318c305c70602) | 69386302 | 405381 | yes |
| Library FiveRangeAllocationExecution | [`0x63b84964dc1395866449a131c3ca2b56b77dbff487ebb017cdee35fef3776fe3`](https://sepolia.uniscan.xyz/tx/0x63b84964dc1395866449a131c3ca2b56b77dbff487ebb017cdee35fef3776fe3) | 69386307 | 3115766 | yes |
| Library DirectExitExecution | [`0xd997645042c23a057d12558267e4f7bda43521ade121da0dd76148c1c4b83d40`](https://sepolia.uniscan.xyz/tx/0xd997645042c23a057d12558267e4f7bda43521ade121da0dd76148c1c4b83d40) | 69386313 | 3351468 | yes |
| Library DirectExitLegacy | [`0xf33bb3abc0659dcf3cb9edd37bdb3c40507c48ee6a137bdc943a1d42ba8413ff`](https://sepolia.uniscan.xyz/tx/0xf33bb3abc0659dcf3cb9edd37bdb3c40507c48ee6a137bdc943a1d42ba8413ff) | 69386318 | 3310225 | yes |
| Library DirectExitEvidenceLib | [`0xf70b80c26bad01002650c4d2ce42d50d3d2f2f85ec3513e6916d44d5f506da3f`](https://sepolia.uniscan.xyz/tx/0xf70b80c26bad01002650c4d2ce42d50d3d2f2f85ec3513e6916d44d5f506da3f) | 69386323 | 1985762 | yes |
| Tokens, Router, Scoring | [`0x39da22127ce5b0625cb4e79a2e4be0d48eb3a8d0b27b4e83c67b1ef290df1f85`](https://sepolia.uniscan.xyz/tx/0x39da22127ce5b0625cb4e79a2e4be0d48eb3a8d0b27b4e83c67b1ef290df1f85) | 69386347 | 702374 | yes |
| Tokens, Router, Scoring | [`0xfecdf46db81554923fd9247c369b1107893e5fdcdceebbc739e724ef0474a025`](https://sepolia.uniscan.xyz/tx/0xfecdf46db81554923fd9247c369b1107893e5fdcdceebbc739e724ef0474a025) | 69386351 | 702350 | yes |
| Tokens, Router, Scoring | [`0x73bf10a6cc2b8e32b10f13b9f6c376da20495d75769a7c34cf0f260106517f3b`](https://sepolia.uniscan.xyz/tx/0x73bf10a6cc2b8e32b10f13b9f6c376da20495d75769a7c34cf0f260106517f3b) | 69386354 | 5262720 | yes |
| Tokens, Router, Scoring | [`0x22f83892ba192f5892e050bfd6ac1b6b2763f703f4d8ff2c9ab2fa119a70858b`](https://sepolia.uniscan.xyz/tx/0x22f83892ba192f5892e050bfd6ac1b6b2763f703f4d8ff2c9ab2fa119a70858b) | 69386357 | 776486 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x6294643b288e54992abefdcae8206de447fa4ba78d102940234f61ca422b245e`](https://sepolia.uniscan.xyz/tx/0x6294643b288e54992abefdcae8206de447fa4ba78d102940234f61ca422b245e) | 69386388 | 5538977 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x9abd6a97c8f1e3debc3be17085457b35859032233ee6129d37d9dda5f97a0dc7`](https://sepolia.uniscan.xyz/tx/0x9abd6a97c8f1e3debc3be17085457b35859032233ee6129d37d9dda5f97a0dc7) | 69386392 | 48852 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x38cafd5af9ece1571108b6943460e2f9d9e380ce157798fa8e08657536ec629e`](https://sepolia.uniscan.xyz/tx/0x38cafd5af9ece1571108b6943460e2f9d9e380ce157798fa8e08657536ec629e) | 69386395 | 543100 | yes |
| Initialise canonical v4 pool | [`0x7f69ee1648c06cd0cb441952e5be9a675f94e70da1e185c1b6d678f910de1be5`](https://sepolia.uniscan.xyz/tx/0x7f69ee1648c06cd0cb441952e5be9a675f94e70da1e185c1b6d678f910de1be5) | 69386418 | 63010 | yes |
| Open epoch 1 | [`0x90bbbf21e942604dc7f8e4bce220cf572e2745919ddc1ad3eecdff693b75e5c7`](https://sepolia.uniscan.xyz/tx/0x90bbbf21e942604dc7f8e4bce220cf572e2745919ddc1ad3eecdff693b75e5c7) | 69386446 | 265385 | yes |
| Curator A commits | [`0xc72be4ed02c5bdb5b0f01672f98efe2a176400633161f1731e2f53656814a3f2`](https://sepolia.uniscan.xyz/tx/0xc72be4ed02c5bdb5b0f01672f98efe2a176400633161f1731e2f53656814a3f2) | 69386481 | 51561 | yes |
| Curator B commits | [`0x48785855212ac759f01a68d28d5d46aa803977c08a985cb326dc1a2dced83002`](https://sepolia.uniscan.xyz/tx/0x48785855212ac759f01a68d28d5d46aa803977c08a985cb326dc1a2dced83002) | 69386509 | 53704 | yes |
| Mint demo inventory | [`0xd31ac835f126b0630f164e56b1ad2ccc94f9262841427f437aadfc97a19a69f1`](https://sepolia.uniscan.xyz/tx/0xd31ac835f126b0630f164e56b1ad2ccc94f9262841427f437aadfc97a19a69f1) | 69386532 | 68154 | yes |
| Mint demo inventory | [`0xd628ec6b67f7ab1498a8a10bfda9e5830542ca6a1775097549af996e1bcd1742`](https://sepolia.uniscan.xyz/tx/0xd628ec6b67f7ab1498a8a10bfda9e5830542ca6a1775097549af996e1bcd1742) | 69386535 | 68154 | yes |
| Mint demo inventory | [`0xa21b5754e9551fddf8ff654e2b98345bd4b8169b1e965cb3db0be3e8e01f6d8d`](https://sepolia.uniscan.xyz/tx/0xa21b5754e9551fddf8ff654e2b98345bd4b8169b1e965cb3db0be3e8e01f6d8d) | 69386539 | 51054 | yes |
| Mint demo inventory | [`0x76d82abf864fb145282cbe80e64059360bd54fc47420ec4dbf3110ddb8e2c27d`](https://sepolia.uniscan.xyz/tx/0x76d82abf864fb145282cbe80e64059360bd54fc47420ec4dbf3110ddb8e2c27d) | 69386543 | 51054 | yes |
| Start reveal phase | [`0x1e654d1e6af956639383830850102fe13c497209a6b95738875d0defb3118ac3`](https://sepolia.uniscan.xyz/tx/0x1e654d1e6af956639383830850102fe13c497209a6b95738875d0defb3118ac3) | 69386893 | 29424 | yes |
| Curator A reveals | [`0xcfbf5077c9f11c3ee84423271231e8fd656dd8a04e8eb8488b1675b5b84aaa86`](https://sepolia.uniscan.xyz/tx/0xcfbf5077c9f11c3ee84423271231e8fd656dd8a04e8eb8488b1675b5b84aaa86) | 69386920 | 178051 | yes |
| Curator B reveals | [`0x708837c81f25e0df417368126b776a4a470b9deb77a370a6889264fb0c575509`](https://sepolia.uniscan.xyz/tx/0x708837c81f25e0df417368126b776a4a470b9deb77a370a6889264fb0c575509) | 69386946 | 180194 | yes |
| Lock valid cohort | [`0x903f4e1e6fe68fd2190d6b7d51790f26bd5c1fb3e16202a2ede26b51eba7bc53`](https://sepolia.uniscan.xyz/tx/0x903f4e1e6fe68fd2190d6b7d51790f26bd5c1fb3e16202a2ede26b51eba7bc53) | 69387386 | 328406 | yes |
| Apply five-range allocation | [`0xf687a367b3cd1f03714afab7985bf50700389bd72f5fccf8746c28f8e2c07c7b`](https://sepolia.uniscan.xyz/tx/0xf687a367b3cd1f03714afab7985bf50700389bd72f5fccf8746c28f8e2c07c7b) | 69387435 | 1424236 | yes |
| Swap 1 (observed) | [`0xe47b2ba5fb5bdafdf726dca3b82d7461b827db025935411215c14635108c84fa`](https://sepolia.uniscan.xyz/tx/0xe47b2ba5fb5bdafdf726dca3b82d7461b827db025935411215c14635108c84fa) | 69387483 | 176742 | yes |
| Swap 2, opposite direction (observed) | [`0xccb13c65caae23bbc6ec7c172b676993253954e6632212966b419a94ba880166`](https://sepolia.uniscan.xyz/tx/0xccb13c65caae23bbc6ec7c172b676993253954e6632212966b419a94ba880166) | 69387529 | 159362 | yes |
| Flush occupancy at exclusive end | [`0xffcf6840264b43f960602ec5cb8df2c0095e471eb9158cb8c940d4d65918a109`](https://sepolia.uniscan.xyz/tx/0xffcf6840264b43f960602ec5cb8df2c0095e471eb9158cb8c940d4d65918a109) | 69387884 | 58487 | yes |
| Score epoch, update weights | [`0x1e4c634b0207c5c36cbe88dbb9b29315b1bf67b3d3567e8396501b98ee808653`](https://sepolia.uniscan.xyz/tx/0x1e4c634b0207c5c36cbe88dbb9b29315b1bf67b3d3567e8396501b98ee808653) | 69387927 | 474240 | yes |
| Remove five positions | [`0xb4f79f10092e45814e1d18c00fb8bc53e6073fef5f296290b8f70763648fb023`](https://sepolia.uniscan.xyz/tx/0xb4f79f10092e45814e1d18c00fb8bc53e6073fef5f296290b8f70763648fb023) | 69387972 | 485954 | yes |

## base-sepolia

Chain ID `84532` · canonical PoolManager [`0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408`](https://sepolia.basescan.org/address/0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408)

### Contracts

| Contract | Address |
|---|---|
| `EnsembleHook` (AFTER_SWAP only, CREATE2) | [`0x26E1868D9A037C642DC85e9f96874Bb9858d4040`](https://sepolia.basescan.org/address/0x26E1868D9A037C642DC85e9f96874Bb9858d4040) |
| `EnsembleRouter` | [`0x4709CC6F4d439C03e40bAAa76dbFA2e999c7BceB`](https://sepolia.basescan.org/address/0x4709CC6F4d439C03e40bAAa76dbFA2e999c7BceB) |
| `EnsembleScoring` | [`0x86B17Bf9eA1029dE5974f7e460dAcf5860100553`](https://sepolia.basescan.org/address/0x86B17Bf9eA1029dE5974f7e460dAcf5860100553) |
| Swap helper (unlock callback) | [`0x2009707Ea99E6D41Cdeb1673A656D9d297B5184f`](https://sepolia.basescan.org/address/0x2009707Ea99E6D41Cdeb1673A656D9d297B5184f) |
| Demo token0 | [`0x1f2680bA2A8DF0380058f55dBF3f9e20333C71D7`](https://sepolia.basescan.org/address/0x1f2680bA2A8DF0380058f55dBF3f9e20333C71D7) |
| Demo token1 | [`0x797054D8eC2238E1C66cF34631832f4e483350C5`](https://sepolia.basescan.org/address/0x797054D8eC2238E1C66cF34631832f4e483350C5) |
| Library `DirectExitEvidenceLib` | [`0x9b5E9c365F74FeA300e759F617f8e9d785BdD591`](https://sepolia.basescan.org/address/0x9b5E9c365F74FeA300e759F617f8e9d785BdD591) |
| Library `DirectExitExecution` | [`0xac340BEa60b4BA6c01C2d811aBaC6aBCf1Bd117b`](https://sepolia.basescan.org/address/0xac340BEa60b4BA6c01C2d811aBaC6aBCf1Bd117b) |
| Library `DirectExitLegacy` | [`0x19401526D11aDC4eEf71cA1295584a3d79e11384`](https://sepolia.basescan.org/address/0x19401526D11aDC4eEf71cA1295584a3d79e11384) |
| Library `FiveRangeAllocationExecution` | [`0xf3Afed16E7f0bF93A3F6d9b3D33Fc2757A805CCe`](https://sepolia.basescan.org/address/0xf3Afed16E7f0bF93A3F6d9b3D33Fc2757A805CCe) |
| Library `ForecastValidation` | [`0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF`](https://sepolia.basescan.org/address/0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF) |

Pool ID: `0xef203ddb2461b3340d832778232f9fe8652d331df43a5fdea2899e1ba8636507`

Hook salt `0x000000000000000000000000000000000000000000000000000000000000138d` mined in 5006 attempts (low 14 address bits = `0x40`, AFTER_SWAP only).

### Roles

| Role | Address |
|---|---|
| curatorA | [`0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC`](https://sepolia.basescan.org/address/0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC) |
| curatorB | [`0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F`](https://sepolia.basescan.org/address/0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F) |
| deployer | [`0x503906a0743D146cb0202b7De09e1218bd05285d`](https://sepolia.basescan.org/address/0x503906a0743D146cb0202b7De09e1218bd05285d) |

### Outcome

- Final phase: **FINALIZED**
- Observed swaps: **2**
- Observation window: `1796239812` to `1796240232` (exclusive end)
- Active position-set hash: `0x5a0d3f18e952376ea6a538278750e0f845b5f28fc24b3f7b2c8d897213020b3c`
- Allocation evidence hash: `0x92aa27f0b6ae49c9eaa5832a63cae65800b8422467e1078d9a0003c8ce296163`

- Receipts verified: **30/30** at or below finalized head `66593306` (success status, unchanged block hash)

### Transactions

| Stage | Transaction | Block | Gas used | Finalized |
|---|---|---:|---:|:---:|
| Library ForecastValidation | [`0xd547f54f538c5cb041f2c48929d2d8095e995c616d7769526557922f8ad92e50`](https://sepolia.basescan.org/tx/0xd547f54f538c5cb041f2c48929d2d8095e995c616d7769526557922f8ad92e50) | 66584184 | 405381 | yes |
| Library FiveRangeAllocationExecution | [`0x64024a605430fbdec0e68dd21bce2eec5e2bd27491dfd791eda56aab34ea69e2`](https://sepolia.basescan.org/tx/0x64024a605430fbdec0e68dd21bce2eec5e2bd27491dfd791eda56aab34ea69e2) | 66584203 | 3115766 | yes |
| Library DirectExitExecution | [`0xce17df46fb7d048cfd498960cae78915c151d9ec065d4c6a2ebe439c828b62bf`](https://sepolia.basescan.org/tx/0xce17df46fb7d048cfd498960cae78915c151d9ec065d4c6a2ebe439c828b62bf) | 66584228 | 3351468 | yes |
| Library DirectExitLegacy | [`0x96dfea7479076b2a8b8cac6a87c85e6f3e17f51f7820502698fbc745626fc64a`](https://sepolia.basescan.org/tx/0x96dfea7479076b2a8b8cac6a87c85e6f3e17f51f7820502698fbc745626fc64a) | 66584253 | 3310225 | yes |
| Library DirectExitEvidenceLib | [`0x211978cce41ab516fcf9fa5f2600f79031c02867f645c16769bdb1d02f1141b7`](https://sepolia.basescan.org/tx/0x211978cce41ab516fcf9fa5f2600f79031c02867f645c16769bdb1d02f1141b7) | 66584271 | 1985762 | yes |
| Tokens, Router, Scoring | [`0x471b19115ff66d39eb72f0c2b4edfb8a3ac042d887d9b4431ebbde5a92ab47b5`](https://sepolia.basescan.org/tx/0x471b19115ff66d39eb72f0c2b4edfb8a3ac042d887d9b4431ebbde5a92ab47b5) | 66584495 | 702374 | yes |
| Tokens, Router, Scoring | [`0x20ff5b466ab1cb649b8a0b62144edef1b37c32e44e5f0c185af26de8082e13c3`](https://sepolia.basescan.org/tx/0x20ff5b466ab1cb649b8a0b62144edef1b37c32e44e5f0c185af26de8082e13c3) | 66584503 | 702350 | yes |
| Tokens, Router, Scoring | [`0xef713142a31a71a105b4d99f16e14d085295a48e65fe5e14d0183b3346a7172e`](https://sepolia.basescan.org/tx/0xef713142a31a71a105b4d99f16e14d085295a48e65fe5e14d0183b3346a7172e) | 66584512 | 5262732 | yes |
| Tokens, Router, Scoring | [`0x2c912462d7b423feb1e3e02a179a0ac42d7393e1776cc22f44598ddf02f6da60`](https://sepolia.basescan.org/tx/0x2c912462d7b423feb1e3e02a179a0ac42d7393e1776cc22f44598ddf02f6da60) | 66584519 | 776486 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0xe525807dc47bd7f649ca0da1dce75ae811151de2660f1641aa3a21f9f1dce929`](https://sepolia.basescan.org/tx/0xe525807dc47bd7f649ca0da1dce75ae811151de2660f1641aa3a21f9f1dce929) | 66584637 | 5538989 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x61eefb68c6a8af7480ff036ed7faf29810b4fb887777f5a10d50287fe6de7f9a`](https://sepolia.basescan.org/tx/0x61eefb68c6a8af7480ff036ed7faf29810b4fb887777f5a10d50287fe6de7f9a) | 66584644 | 48852 | yes |
| Hook (CREATE2), Router wiring, swap helper | [`0x9eef751599fd9a0cbe50d61de012ad7e2b5d57f4d22ca81e80be698a59e48ad1`](https://sepolia.basescan.org/tx/0x9eef751599fd9a0cbe50d61de012ad7e2b5d57f4d22ca81e80be698a59e48ad1) | 66584651 | 543112 | yes |
| Initialise canonical v4 pool | [`0xda365d12a96b54c071bf95dbbc402ccfb591b9efef480697031c5d5147e2f3bb`](https://sepolia.basescan.org/tx/0xda365d12a96b54c071bf95dbbc402ccfb591b9efef480697031c5d5147e2f3bb) | 66584745 | 63010 | yes |
| Open epoch 1 | [`0x7578512b3d3f8cac5fb68cc2921e3f021ef62363a5e9c6f03b0e27467db47583`](https://sepolia.basescan.org/tx/0x7578512b3d3f8cac5fb68cc2921e3f021ef62363a5e9c6f03b0e27467db47583) | 66584859 | 265385 | yes |
| Curator A commits | [`0xd63c5568dabaacc3bedc2657c870fd35c4d00a4750e484c3706ea714e573c5fa`](https://sepolia.basescan.org/tx/0xd63c5568dabaacc3bedc2657c870fd35c4d00a4750e484c3706ea714e573c5fa) | 66584975 | 51561 | yes |
| Curator B commits | [`0xc027ce098f4ddfd605264eba079276fd0ee3abbb5dbc43504fd077865f4d277a`](https://sepolia.basescan.org/tx/0xc027ce098f4ddfd605264eba079276fd0ee3abbb5dbc43504fd077865f4d277a) | 66585089 | 53704 | yes |
| Mint demo inventory | [`0x8574d8128913ebe7ebfae320175551004dbe4e8adef9009bfd765ad9e09f1c53`](https://sepolia.basescan.org/tx/0x8574d8128913ebe7ebfae320175551004dbe4e8adef9009bfd765ad9e09f1c53) | 66585184 | 68154 | yes |
| Mint demo inventory | [`0xe134c2e2f69679b0102d3d5be8915bc30a81f05126d27f7e68deff22114eb3f4`](https://sepolia.basescan.org/tx/0xe134c2e2f69679b0102d3d5be8915bc30a81f05126d27f7e68deff22114eb3f4) | 66585192 | 68154 | yes |
| Mint demo inventory | [`0xe6331f585b9f915597dad6ea8fea1c2c5183806fe88363d72f1339211e45413c`](https://sepolia.basescan.org/tx/0xe6331f585b9f915597dad6ea8fea1c2c5183806fe88363d72f1339211e45413c) | 66585200 | 51054 | yes |
| Mint demo inventory | [`0x99ac9dacb23bf3e58fe6df62247794b2986f98605b430a1d1892f391761fd3d0`](https://sepolia.basescan.org/tx/0x99ac9dacb23bf3e58fe6df62247794b2986f98605b430a1d1892f391761fd3d0) | 66585207 | 51054 | yes |
| Start reveal phase | [`0x009471bae6db1ef3b205a8dccf1f6cfdf631934603505c078ce4df5d13259a19`](https://sepolia.basescan.org/tx/0x009471bae6db1ef3b205a8dccf1f6cfdf631934603505c078ce4df5d13259a19) | 66587060 | 29424 | yes |
| Curator A reveals | [`0x604f12ae78b5fb99c27f5e565225e736cac16223405f6ba7081184303cd5e36a`](https://sepolia.basescan.org/tx/0x604f12ae78b5fb99c27f5e565225e736cac16223405f6ba7081184303cd5e36a) | 66587165 | 178051 | yes |
| Curator B reveals | [`0xc83c600a60d6821702a127a8b12823b2aa1a09758d00ea25b678731ffa9a599d`](https://sepolia.basescan.org/tx/0xc83c600a60d6821702a127a8b12823b2aa1a09758d00ea25b678731ffa9a599d) | 66587272 | 180194 | yes |
| Lock valid cohort | [`0x5a7faf6416e804eaf19cd10b0fa613ff8ecdf8f680272f58170f7b673a57e05e`](https://sepolia.basescan.org/tx/0x5a7faf6416e804eaf19cd10b0fa613ff8ecdf8f680272f58170f7b673a57e05e) | 66589497 | 328406 | yes |
| Apply five-range allocation | [`0xabc2514043741f68b576f4072c4e62c5f2059ae4dd5593a0bc14e7404be9f9c1`](https://sepolia.basescan.org/tx/0xabc2514043741f68b576f4072c4e62c5f2059ae4dd5593a0bc14e7404be9f9c1) | 66589718 | 1424224 | yes |
| Swap 1 (observed) | [`0x3bc7bfd923c86b84fcc894ff3aed48acd0cf9eae9c3cd0a5ba2dd2067a84ed95`](https://sepolia.basescan.org/tx/0x3bc7bfd923c86b84fcc894ff3aed48acd0cf9eae9c3cd0a5ba2dd2067a84ed95) | 66589910 | 176742 | yes |
| Swap 2, opposite direction (observed) | [`0x0678ef19a1a492c5e5d8d59e7a5f882624b0313f09c5d4df2ff904c53d0e07bb`](https://sepolia.basescan.org/tx/0x0678ef19a1a492c5e5d8d59e7a5f882624b0313f09c5d4df2ff904c53d0e07bb) | 66590142 | 159362 | yes |
| Flush occupancy at exclusive end | [`0x29a159cb14bb01ce8c13a77a03e333f2ac1b2d7ba79fde27740aafde6020934c`](https://sepolia.basescan.org/tx/0x29a159cb14bb01ce8c13a77a03e333f2ac1b2d7ba79fde27740aafde6020934c) | 66591922 | 58487 | yes |
| Score epoch, update weights | [`0x82a29b6424928d6abad1574e4e3791e9979c5bf1ade51133a9d36d331d5953e6`](https://sepolia.basescan.org/tx/0x82a29b6424928d6abad1574e4e3791e9979c5bf1ade51133a9d36d331d5953e6) | 66592137 | 474240 | yes |
| Remove five positions | [`0x609968cc4e1ae422574978dac87fcc59222d7c2812ebd6a16c213050a35c5d4f`](https://sepolia.basescan.org/tx/0x609968cc4e1ae422574978dac87fcc59222d7c2812ebd6a16c213050a35c5d4f) | 66592325 | 485942 | yes |

## Reactive keeper, run 01 (frozen filter; defect found)

Issue [#6](https://github.com/guglxni/ensemble-lp/issues/6). The Reactive contract (RC) lives on Reactive Lasna (`5318007`); Lasna has no official Uniswap v4 `PoolManager`, so the adapter lives on the existing ethereum-sepolia lane (`11155111`), which was chosen because it is the lane with the funded deployer, is the reference lane of the frozen keeper spec, and has the lowest gas price. Generated from `deployments/reactive/summary.json` and `verify.json`.

**Result: DEPLOYED AND ARMED, BUT NO REACTIVE CALLBACK WAS EVER REQUESTED OR DELIVERED.** The RC recorded 0 callback requests; the epoch was finalized by a clearly labelled **manual fallback** (`fallback-*` rows below), not by the keeper. See the finding below.

### Keeper contracts

| Item | Value |
|---|---|
| RC `EnsembleEpochReactive` (Lasna) | [`0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF`](https://lasna.reactscan.net/address/0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF) |
| Adapter `EnsembleReactiveAdapter` (ethereum-sepolia) | [`0x0BBBBAd7d00F3bD81b62f95B0A25228F1b698f81`](https://sepolia.etherscan.io/address/0x0BBBBAd7d00F3bD81b62f95B0A25228F1b698f81) |
| Callback proxy (Reactive docs, code hash checked) | [`0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`](https://sepolia.etherscan.io/address/0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4) |
| Lasna system contract | [`0x8888888888888888888888888888888888888888`](https://lasna.reactscan.net/address/0x8888888888888888888888888888888888888888) |
| Cron100 emitter / topic0 | `0x0000000000000000000000000000000000fffFfF` / `0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70` |
| Target hook / pool | [`0xD519E52279248fa5D1e64B9201535C295fBB8040`](https://sepolia.etherscan.io/address/0xD519E52279248fa5D1e64B9201535C295fBB8040) / `0x9461cd3386aa9d0d945ef3737095b4bb00d5530f899bdd98f2d50528578b69d6` |
| Target epoch / config hash | `2` / `0x0ccadea0cd55f70584079d7820faf71ae594a7087db44949cd463f5fd516f881` |
| Callback | `keepEpoch(address,address,uint64,bytes32,bytes32)` = `0xeecbeb07`, gas limit `600000`, request cap `20` |

Immutables read back on chain after arming: RC `callback` = adapter (`0x0BBBBAd7d00F3bD81b62f95B0A25228F1b698f81`), RC `subscribed` = `true`, adapter `_CALLBACK_SENDER` = RC (`0x1a7cD2B94AE13D4646528E08332c561b54FbD0DF`), adapter `_SERVICE_PROVIDER` = callback proxy (`0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`), RC/adapter hook, pool, epoch and config hash identical. Runtime code SHA-256: RC `7c40eb23c456caf230c8711310e573512ddcab2e2970cfca3eb29d605fb2e0be`, adapter `413a1c8c8fe0bcc646937fa07a799ac8b94695af0fd9b83ee91bf37cdf21c7c7`.

### Funding

- Official Reactive faucet [`0x9b9BB25f1A81078C544C829c5EB7822d747Cf434`](https://sepolia.etherscan.io/address/0x9b9BB25f1A81078C544C829c5EB7822d747Cf434) `request(address)` with **0.050 ETH**: [`0x832c24a938f364bbc06dabea650fff2e7b71841045f575dc112288ed46761b37`](https://sepolia.etherscan.io/tx/0x832c24a938f364bbc06dabea650fff2e7b71841045f575dc112288ed46761b37)
- Lasna deployer balance before `0.000` lREACT; the runner's check passed at `5.000` lREACT (documented rate 1 ETH to 100 lREACT). See `deployments/reactive/funding-observation.json`: a further 0.25 lREACT arrived one block later and is not explained by the docs.
- RC reserves deposited at the system contract: 2.000 lREACT; adapter reserves at the callback proxy: 0.005 ETH.

### Cron ticks versus callbacks

RC callback requests recorded: **0**. Adapter `EpochKeepApplied`/`EpochKeepIgnored` events: **0**. RC `remainingRequests` at the end: `20` of `20`; `subscribed` after owner `pause()`: `false`.

### Finding: the frozen RC filter rejects every real Cron100 tick

Cron tx [`0xf2cf8f1ade436e3d4d5a9e29d6ef81553106d95adc22d7c51636f5fae4c8d713`](https://lasna.reactscan.net/tx/0xf2cf8f1ade436e3d4d5a9e29d6ef81553106d95adc22d7c51636f5fae4c8d713) (block 9804500) was delivered to the RC in Reactive tx [`0x7e8b1471878c3df0b417a9f8849656d71b41d2a08da67b5d3b27385c140cb05c`](https://lasna.reactscan.net/tx/0x7e8b1471878c3df0b417a9f8849656d71b41d2a08da67b5d3b27385c140cb05c) (status success, 65803 gas). The `LogRecord` passed to `react()` had `opCode = 2`, `topic1 = 0x959ad4` (the block number, indexed), `dataLength = 0`; the frozen `react()` requires `opCode == 1`, `topic1 == 0`, `data.length == 32`, so it returned without a callback on every tick. Raw evidence: `deployments/reactive/diagnosis/`, `verification/reactive-mcp/lasna-testnet/`, and [`verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md`](../verification/HOOK-10-REACTIVE-TESTNET-FINDING-01.md).

### Keeper transactions

| Stage | Chain | Transaction | Block | Gas used | Finalized |
|---|---|---|---:|---:|:---:|
| Faucet request (ETH to lREACT) | ethereum-sepolia | [`0x832c24a938f364bbc06dabea650fff2e7b71841045f575dc112288ed46761b37`](https://sepolia.etherscan.io/tx/0x832c24a938f364bbc06dabea650fff2e7b71841045f575dc112288ed46761b37) | 12259006 | 25428 | yes |
| Reset finalized epoch to IDLE | ethereum-sepolia | [`0xb35c196e2feb917e0df273182c5f00c3179daf2a8c80b054c02831b31d343cf9`](https://sepolia.etherscan.io/tx/0xb35c196e2feb917e0df273182c5f00c3179daf2a8c80b054c02831b31d343cf9) | 12259009 | 1504475 | yes |
| Open epoch 2 (new epoch) | ethereum-sepolia | [`0xa63d7b8b1996c8b2a6f96cab6c211439dff61b9585b0999dae96c3b9511eabfe`](https://sepolia.etherscan.io/tx/0xa63d7b8b1996c8b2a6f96cab6c211439dff61b9585b0999dae96c3b9511eabfe) | 12259012 | 242917 | yes |
| Curator A commits | ethereum-sepolia | [`0x552b5cc3de111d5da11eac112731b07ee15e7c9630058397cd12ce573b2cdf21`](https://sepolia.etherscan.io/tx/0x552b5cc3de111d5da11eac112731b07ee15e7c9630058397cd12ce573b2cdf21) | 12259015 | 133581 | yes |
| Curator B commits | ethereum-sepolia | [`0x6b8902a899a632be68622f740963f1c9f8afb84607b8b0db8648533fa12de92a`](https://sepolia.etherscan.io/tx/0x6b8902a899a632be68622f740963f1c9f8afb84607b8b0db8648533fa12de92a) | 12259018 | 135724 | yes |
| Start reveal phase | ethereum-sepolia | [`0x371bd7d619888d6f710531dce532241caea5011a8c79e3ac580233446e641b62`](https://sepolia.etherscan.io/tx/0x371bd7d619888d6f710531dce532241caea5011a8c79e3ac580233446e641b62) | 12259044 | 30624 | yes |
| Curator A reveals | ethereum-sepolia | [`0x6adeaa0699dd169082953ae8d4fe5897247703e95a0694d35262d90136feb5e6`](https://sepolia.etherscan.io/tx/0x6adeaa0699dd169082953ae8d4fe5897247703e95a0694d35262d90136feb5e6) | 12259046 | 700171 | yes |
| Curator B reveals | ethereum-sepolia | [`0xe29bc1cebcdd409a9201a5e213d31b6dba277064156af041d97494e072b56f83`](https://sepolia.etherscan.io/tx/0xe29bc1cebcdd409a9201a5e213d31b6dba277064156af041d97494e072b56f83) | 12259049 | 702314 | yes |
| Lock valid cohort | ethereum-sepolia | [`0x6ea1c0aabf895c30c0d8b65c907da784102db980fc8ed71e7a901044922f7e10`](https://sepolia.etherscan.io/tx/0x6ea1c0aabf895c30c0d8b65c907da784102db980fc8ed71e7a901044922f7e10) | 12259084 | 1293758 | yes |
| Apply five-range allocation | ethereum-sepolia | [`0xf80238b39d8aad0d4c1e8983f456701feb43c4ff2df0c2553a5116ba8eb06cfe`](https://sepolia.etherscan.io/tx/0xf80238b39d8aad0d4c1e8983f456701feb43c4ff2df0c2553a5116ba8eb06cfe) | 12259088 | 4351168 | yes |
| Deploy adapter | ethereum-sepolia | [`0x0c4b34d71c76bdf194b9c9a5605bde451d3915fda74b2b76cc438528869f5cf1`](https://sepolia.etherscan.io/tx/0x0c4b34d71c76bdf194b9c9a5605bde451d3915fda74b2b76cc438528869f5cf1) | 12259091 | 6722456 | yes |
| Adapter reserves (proxy depositTo) | ethereum-sepolia | [`0xf154ccca5f019555116fb9634f8efec2056cd30c3ee2d69d7b21f8972ebf886c`](https://sepolia.etherscan.io/tx/0xf154ccca5f019555116fb9634f8efec2056cd30c3ee2d69d7b21f8972ebf886c) | 12259094 | 140409 | yes |
| Swap 1 (observed) | ethereum-sepolia | [`0x3245da52e6afa981a6f5aa471d465bd2804a3c93403d46f155f82fe7a04342e5`](https://sepolia.etherscan.io/tx/0x3245da52e6afa981a6f5aa471d465bd2804a3c93403d46f155f82fe7a04342e5) | 12259100 | 293870 | yes |
| Swap 2, opposite direction (observed) | ethereum-sepolia | [`0x77dfd4a38500d327e25b8d9bd9105033ab8805941b830318a5ef9e4089fdcd09`](https://sepolia.etherscan.io/tx/0x77dfd4a38500d327e25b8d9bd9105033ab8805941b830318a5ef9e4089fdcd09) | 12259103 | 195674 | yes |
| **MANUAL FALLBACK** close | ethereum-sepolia | [`0x97b810ea4133ad96bfac2d8beb06b10c1986cd683c3ffb9c1e477fff34d35692`](https://sepolia.etherscan.io/tx/0x97b810ea4133ad96bfac2d8beb06b10c1986cd683c3ffb9c1e477fff34d35692) | 12259137 | 74087 | yes |
| **MANUAL FALLBACK** finalize | ethereum-sepolia | [`0xf496451c935b73ad42a2d5878af70c31f88bdb3a642c6a2a9c2bf49b4c0d7874`](https://sepolia.etherscan.io/tx/0xf496451c935b73ad42a2d5878af70c31f88bdb3a642c6a2a9c2bf49b4c0d7874) | 12259140 | 1574480 | yes |
| Remove five positions | ethereum-sepolia | [`0x2b2c96a82df6e1d71ea832b9aacd6779c1af0d25f0b306759358a05d864af2b7`](https://sepolia.etherscan.io/tx/0x2b2c96a82df6e1d71ea832b9aacd6779c1af0d25f0b306759358a05d864af2b7) | 12259146 | 843042 | yes |
| Deploy RC (Lasna) | Lasna | [`0x73cf91fc6993a782531f2e1fdf2ff85466a280702477b5c4dceae4c4688da042`](https://lasna.reactscan.net/tx/0x73cf91fc6993a782531f2e1fdf2ff85466a280702477b5c4dceae4c4688da042) | 9804133 | 926248 | yes |
| RC setCallback(adapter) | Lasna | [`0x81f8cf744b4eff2ad282a278eef6e865a5dc0c47b4e16d4e6e044c328a40dd18`](https://lasna.reactscan.net/tx/0x81f8cf744b4eff2ad282a278eef6e865a5dc0c47b4e16d4e6e044c328a40dd18) | 9804175 | 46551 | yes |
| RC reserves (depositTo) | Lasna | [`0x255d0f5ad6a3a7c70a9a71cfd4b351248f7a53a1b9f467f514a31b9b29484890`](https://lasna.reactscan.net/tx/0x255d0f5ad6a3a7c70a9a71cfd4b351248f7a53a1b9f467f514a31b9b29484890) | 9804184 | 51795 | yes |
| RC pause() (stop Cron100 billing) | Lasna | [`0x920c961ea7ff2789f022837909cc5bcc552ffbf1bc160a8b5b345c72a32275fa`](https://lasna.reactscan.net/tx/0x920c961ea7ff2789f022837909cc5bcc552ffbf1bc160a8b5b345c72a32275fa) | 9804788 | 35776 | yes |

Receipts verified: **21/21** at or below the chain's `finalized` head (success status, unchanged block hash); Lasna has instant finality.

### What this does and does not prove

- Proven by retained receipts: the RC and adapter deploy and cross-bind as specified; the RC holds an active RC-owned Cron100 subscription (Reactive MCP `list_subscriptions` = `OK_SUBSCRIBED`, `get_rc_health` = `HEALTHY` with zero debt, both read while armed and before the final owner `pause()`); real cron ticks reach `react()` on Lasna and are charged.
- NOT proven: that a Reactive callback closes or finalizes an epoch. No `requestCallbackV_1_0` was issued, so delivery through the callback proxy, the adapter's `onlyServiceProvider`/`onlyCallbackSender` path on a real proxy, replay protection under real delivery, and callback gas/debt behaviour remain untested on a live network. The adapter's rejection of a direct EOA call and of a wrong injected RC is shown only by `eth_call` simulation (`diagnosis/adapter-auth-eth-call.json`).
- Not claimed: validator decentralization, delivery guarantees or latency bounds beyond what this run observed, behavior under reorgs, mainnet readiness, or that the Lasna fee figures hold beyond the observed run.
- `tools.reactive` monitor components retained under `deployments/reactive/monitor/`: network OK, trace-origin UNAVAILABLE, subscriptions UNAVAILABLE, trace-reactive UNAVAILABLE, health UNAVAILABLE. Read-only tools.reactive runs against the deployed RC. Every component is UNAVAILABLE (or OK for network only): the monitor's MCP parsers did not accept the live MCP verdicts (REACTED_NO_CALLBACK, HEALTHY, OK_SUBSCRIBED). No decode-callback, destination or report run exists because no callback was ever requested. This is not acceptance evidence.


## Reactive keeper, run 02 (corrected filter; callback gas limit 600000)

Issue [#6](https://github.com/guglxni/ensemble-lp/issues/6). The Reactive contract (RC) lives on Reactive Lasna (`5318007`); Lasna has no official Uniswap v4 `PoolManager`, so the adapter lives on the existing ethereum-sepolia lane (`11155111`), which was chosen because it is the lane with the funded deployer, is the reference lane of the frozen keeper spec, and has the lowest gas price. Generated from `deployments/reactive/run-02/summary.json` and `verify.json`.

**Result: 1 Reactive callback(s) were delivered and applied (REQUEST_CLOSE), but the full close-and-finalize cycle was not completed by callbacks; a labelled manual fallback finished it.**

### Keeper contracts

| Item | Value |
|---|---|
| RC `EnsembleEpochReactive` (Lasna) | [`0x9b5E9c365F74FeA300e759F617f8e9d785BdD591`](https://lasna.reactscan.net/address/0x9b5E9c365F74FeA300e759F617f8e9d785BdD591) |
| Adapter `EnsembleReactiveAdapter` (ethereum-sepolia) | [`0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e`](https://sepolia.etherscan.io/address/0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e) |
| Callback proxy (Reactive docs, code hash checked) | [`0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`](https://sepolia.etherscan.io/address/0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4) |
| Lasna system contract | [`0x8888888888888888888888888888888888888888`](https://lasna.reactscan.net/address/0x8888888888888888888888888888888888888888) |
| Cron100 emitter / topic0 | `0x0000000000000000000000000000000000fffFfF` / `0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70` |
| Target hook / pool | [`0xD519E52279248fa5D1e64B9201535C295fBB8040`](https://sepolia.etherscan.io/address/0xD519E52279248fa5D1e64B9201535C295fBB8040) / `0x9461cd3386aa9d0d945ef3737095b4bb00d5530f899bdd98f2d50528578b69d6` |
| Target epoch / config hash | `3` / `0xd56adf5241c62ca94e56582caa5f9e34e17e3b5f2bd065c6d4c2bf8e39172dc8` |
| Callback | `keepEpoch(address,address,uint64,bytes32,bytes32)` = `0xeecbeb07`, gas limit `600000`, request cap `20` |

Immutables read back on chain after arming: RC `callback` = adapter (`0x9C282Ce8f2933B0ED10C8ee4a3dc00725FCB2e5e`), RC `subscribed` = `true`, adapter `_CALLBACK_SENDER` = RC (`0x9b5E9c365F74FeA300e759F617f8e9d785BdD591`), adapter `_SERVICE_PROVIDER` = callback proxy (`0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`), RC/adapter hook, pool, epoch and config hash identical. Runtime code SHA-256: RC `23cd500c2fc09a7de5f39e440d13417eef9e342f27403316e076f00e5d1ac2cf`, adapter `2a2d2129e1c7ba5005a013af19083d12285e6757764a75752a1b84e27d509825`.

### Funding

- No faucet request in this run: the Lasna deployer already held `3.144` lREACT (from the first run's faucet payment).
- RC reserves deposited at the system contract: 1.000 lREACT; adapter reserves at the callback proxy: 0.005 ETH.

### Cron ticks versus callbacks

RC callback requests recorded: **11**. Adapter `EpochKeepApplied`/`EpochKeepIgnored` events: **6**. RC `remainingRequests` at the end: `9` of `20`; `subscribed` after owner `pause()`: `false`.

| Kind | Request key | Reactive tx (RC event) | Cron tx | Destination tx | Block | Gas |
|---|---|---|---|---|---:|---:|
| NOT_DUE | `0xa2eaa01d1fcb75ec1e627b1617823bf231d43a61b4bca4e7eba321863e9e7669` | [`0x93b1c9c13063c757d98ca55f7c9554e3217a25ba47b807d25975e8989606977f`](https://lasna.reactscan.net/tx/0x93b1c9c13063c757d98ca55f7c9554e3217a25ba47b807d25975e8989606977f) | [`0x535a19839bfd4e3e264e5d00e5b5e8b05ad044272ad86adb1ea01ce36b82cea5`](https://lasna.reactscan.net/tx/0x535a19839bfd4e3e264e5d00e5b5e8b05ad044272ad86adb1ea01ce36b82cea5) | [`0x4f81ceefece4e3bd6b0874f2b7158e302cf05d2fc13a30489176bf89d76881ad`](https://sepolia.etherscan.io/tx/0x4f81ceefece4e3bd6b0874f2b7158e302cf05d2fc13a30489176bf89d76881ad) | 12261384 | 218627 |
| NOT_DUE | `0x09daf26e57ecb6664680c00d576223bffcecdbd51314463a93988820c652be1b` | [`0x0679c7bbc64de6321322567789a32614cd6ef216942fa7961bc4bcfcb209a7df`](https://lasna.reactscan.net/tx/0x0679c7bbc64de6321322567789a32614cd6ef216942fa7961bc4bcfcb209a7df) | [`0xfe2fc004aaffd020c8e0f511a3431fa064b877c1a87bec06d80f41d7cab3ecc2`](https://lasna.reactscan.net/tx/0xfe2fc004aaffd020c8e0f511a3431fa064b877c1a87bec06d80f41d7cab3ecc2) | [`0xbace71c7c6456f5560aa8b6ff66266d5650842b78d462c539b94f826c4fded8f`](https://sepolia.etherscan.io/tx/0xbace71c7c6456f5560aa8b6ff66266d5650842b78d462c539b94f826c4fded8f) | 12261393 | 115992 |
| NOT_DUE | `0xbbf38143648916b61a425b711eb4795c3b1df9a2bbff0a78d9b14674eae0f3c6` | [`0x8754f697fbaaebac2284a6ea51533b37e854aa9957805d73675d67db0b4d737c`](https://lasna.reactscan.net/tx/0x8754f697fbaaebac2284a6ea51533b37e854aa9957805d73675d67db0b4d737c) | [`0x9bb61c45ba92bdc3feedebe8d555ed83e8950fa234a4a5b0435a952dce911cff`](https://lasna.reactscan.net/tx/0x9bb61c45ba92bdc3feedebe8d555ed83e8950fa234a4a5b0435a952dce911cff) | [`0xabce15b3be16a3e156bdc4e54f93564ffb2a49095e8c458c08d875fd194ed896`](https://sepolia.etherscan.io/tx/0xabce15b3be16a3e156bdc4e54f93564ffb2a49095e8c458c08d875fd194ed896) | 12261402 | 115992 |
| NOT_DUE | `0x515dcb6af9f6a233222e60de007df2e586171f91ae0d90aecd44e935aef68f56` | [`0x59f8511705eb6dcaf16db7537cb2520adb3c1960518581bf9cfb6df2d76cd327`](https://lasna.reactscan.net/tx/0x59f8511705eb6dcaf16db7537cb2520adb3c1960518581bf9cfb6df2d76cd327) | [`0x56922f336ee954fa1bc10346bee4ac44fe45d218badcc739273d8aae434afa5b`](https://lasna.reactscan.net/tx/0x56922f336ee954fa1bc10346bee4ac44fe45d218badcc739273d8aae434afa5b) | [`0x6f4065cd6c38f0a389f49b477b5b0da1446be195777fa7671a50178b27b038ea`](https://sepolia.etherscan.io/tx/0x6f4065cd6c38f0a389f49b477b5b0da1446be195777fa7671a50178b27b038ea) | 12261411 | 115980 |
| NOT_DUE | `0x8b8b3a01d6f200622a914dcb0a6ee700aaf1532d8284be4caa2da86218b77d2c` | [`0xa609d73fddd970100bcf96e1f805b08710884199951574b5089daddfbc24b2d9`](https://lasna.reactscan.net/tx/0xa609d73fddd970100bcf96e1f805b08710884199951574b5089daddfbc24b2d9) | [`0x67ee9fc145b25cd09ef18b74a885031793f0c05408e322a9d7fdba234619e1a8`](https://lasna.reactscan.net/tx/0x67ee9fc145b25cd09ef18b74a885031793f0c05408e322a9d7fdba234619e1a8) | [`0xc08d8004a3387b85c9cf2b196c02c99a3caecd8c46c7352428eb70c8fbb50964`](https://sepolia.etherscan.io/tx/0xc08d8004a3387b85c9cf2b196c02c99a3caecd8c46c7352428eb70c8fbb50964) | 12261419 | 115968 |
| REQUEST_CLOSE | `0x2f220d6e3c8a3feac459b597d7c7e03c2d27197fa911ce074005dd2eb0c7af38` | [`0x99c5436271225aec7e0abc986791a769e40c9c08d4bb0c7d26f311f0770b868b`](https://lasna.reactscan.net/tx/0x99c5436271225aec7e0abc986791a769e40c9c08d4bb0c7d26f311f0770b868b) | [`0x94497df6bc92ca9e22e5fbfc6aaf5d22bd28238c0dc62a9c16d2329e1f39dde5`](https://lasna.reactscan.net/tx/0x94497df6bc92ca9e22e5fbfc6aaf5d22bd28238c0dc62a9c16d2329e1f39dde5) | [`0xb2fe57d851d231144c2de8a537615e3d5bee378641d83beaa3b2b872b615ea8f`](https://sepolia.etherscan.io/tx/0xb2fe57d851d231144c2de8a537615e3d5bee378641d83beaa3b2b872b615ea8f) | 12261426 | 282665 |

### Callbacks that reached the proxy but failed

The callback proxy emitted `CallbackFailure` for **5** `keepEpoch` deliveries to the adapter. Each reverted inside the destination call (the adapter rolls back, so no request key was consumed and no state changed).

| Request key | Failed delivery tx | Tx gas limit | Gas used | RC request tx |
|---|---|---:|---:|---|
| `0x3a146fc4a708ce6ee4c0b161b6243711ba15c9c75e2af44d5741b138ca8e301e` | [`0x019ce74fdc48327b120e9de1a8e3387eaa4c0a0c259b7a9320ff97260ba0a02f`](https://sepolia.etherscan.io/tx/0x019ce74fdc48327b120e9de1a8e3387eaa4c0a0c259b7a9320ff97260ba0a02f) | 600000 | 321222 | [`0x780907d426f17cc19a5eed63aaa1e65b96cf4a507f8487799286c0904ef95611`](https://lasna.reactscan.net/tx/0x780907d426f17cc19a5eed63aaa1e65b96cf4a507f8487799286c0904ef95611) |
| `0x8fd84f76ace218b89cfe494e0648fe7ef5e88de18358fd2648087929a8ef6db8` | [`0x4cdd83535c4dc03c163d4d763c473259744849ab7498d8c51227945d2af07b2e`](https://sepolia.etherscan.io/tx/0x4cdd83535c4dc03c163d4d763c473259744849ab7498d8c51227945d2af07b2e) | 600000 | 321222 | [`0x8f7626b2c780d709de272d5d60fabaeb486d5ac26af212da01b85762b2e57c22`](https://lasna.reactscan.net/tx/0x8f7626b2c780d709de272d5d60fabaeb486d5ac26af212da01b85762b2e57c22) |
| `0xf553cd03014909046dd2cb0767605255592eb1e9719719225a14f4f6454d4ad6` | [`0xee0a07ddeebfe17b2800d710e8b3b84c5461d86dc310e3b9c5ecbb37ba803868`](https://sepolia.etherscan.io/tx/0xee0a07ddeebfe17b2800d710e8b3b84c5461d86dc310e3b9c5ecbb37ba803868) | 600000 | 321222 | [`0x3e9106a25c2e41ca090dcc8e60ff7b9de8e41e01c47760b57a94c588b1a3937a`](https://lasna.reactscan.net/tx/0x3e9106a25c2e41ca090dcc8e60ff7b9de8e41e01c47760b57a94c588b1a3937a) |
| `0x172c1d894135027a598cedb2f943f7455d77013743a3428516fd4a081680cb5f` | [`0xbb144c2a6d8e0ce6d97c1c833bf76cce285c843b8ab66e4ad869ac8cf886448e`](https://sepolia.etherscan.io/tx/0xbb144c2a6d8e0ce6d97c1c833bf76cce285c843b8ab66e4ad869ac8cf886448e) | 600000 | 321222 | [`0x052de074e4b9dbbdecba6b5299acfc1cbbb27873e9933adae5d2aa49f1256c83`](https://lasna.reactscan.net/tx/0x052de074e4b9dbbdecba6b5299acfc1cbbb27873e9933adae5d2aa49f1256c83) |
| `0x9ab881cf71fc21f2fe777cab3b8ec3e43c480c1337fd36e15973a6d22c79a1fd` | [`0x95f4666b10b6b4eabfb216d4975faf385c441c2811365a6145e3c4e91e9118d2`](https://sepolia.etherscan.io/tx/0x95f4666b10b6b4eabfb216d4975faf385c441c2811365a6145e3c4e91e9118d2) | 600000 | 321222 | [`0x17d0d72a0f184836966d10c1130ac0079788bb9dc1a37ecc980c0050aae2ef12`](https://lasna.reactscan.net/tx/0x17d0d72a0f184836966d10c1130ac0079788bb9dc1a37ecc980c0050aae2ef12) |

Cause (`eth_call` simulation of the adapter as the proxy, hook in CLOSING past grace; `deployments/reactive/run-02/diagnosis-finalize-gas-simulation.json`): gas limit 375000: reverts, 600000: reverts, 1000000: reverts, 1500000: reverts, 2000000: ok, 3000000: ok; bisected minimum about **1750000**. This run's callback gas limit was `600000` (the proxy withholds about 200k of it plus intrinsic gas), which is consistent with `finalizeManual()` running out of gas (the simulation succeeds only above the bisected minimum). That limit was a frozen constant; changing it needed a separate owner decision (`verification/HOOK-10-REACTIVE-TESTNET-FINDING-02.md`).

### Keeper transactions

| Stage | Chain | Transaction | Block | Gas used | Finalized |
|---|---|---|---:|---:|:---:|
| Reset finalized epoch to IDLE | ethereum-sepolia | [`0x2e165989a9df5f1ef5e421218dece8c45c9f8ee12b53aa282aa56750a097e5c1`](https://sepolia.etherscan.io/tx/0x2e165989a9df5f1ef5e421218dece8c45c9f8ee12b53aa282aa56750a097e5c1) | 12261301 | 1504475 | yes |
| Open epoch 3 (new epoch) | ethereum-sepolia | [`0xe131db60220483890319d9e63a98b980eb4db70f289e44e2071312e6eb385999`](https://sepolia.etherscan.io/tx/0xe131db60220483890319d9e63a98b980eb4db70f289e44e2071312e6eb385999) | 12261303 | 242905 | yes |
| Curator A commits | ethereum-sepolia | [`0x287b9917f8583dcb65c251836f9a8c8ebdf0f1d5a283d35cf0b9be998ad07687`](https://sepolia.etherscan.io/tx/0x287b9917f8583dcb65c251836f9a8c8ebdf0f1d5a283d35cf0b9be998ad07687) | 12261306 | 133581 | yes |
| Curator B commits | ethereum-sepolia | [`0xc987c144c1bdb7b329f675b6314c50fa0bab2e52e955781a3b17ff2499e49995`](https://sepolia.etherscan.io/tx/0xc987c144c1bdb7b329f675b6314c50fa0bab2e52e955781a3b17ff2499e49995) | 12261309 | 135724 | yes |
| Start reveal phase | ethereum-sepolia | [`0xc4d510f087889a121c73a904b9f31778bab0ee74b3f1c6527ca1df19452cda9a`](https://sepolia.etherscan.io/tx/0xc4d510f087889a121c73a904b9f31778bab0ee74b3f1c6527ca1df19452cda9a) | 12261335 | 30624 | yes |
| Curator A reveals | ethereum-sepolia | [`0x0488e36016930bf833e2e2fa03eae8f0e16245108c0f747500485c9b07710e1e`](https://sepolia.etherscan.io/tx/0x0488e36016930bf833e2e2fa03eae8f0e16245108c0f747500485c9b07710e1e) | 12261338 | 700171 | yes |
| Curator B reveals | ethereum-sepolia | [`0xce9a1d141de31f061cea817fc01fd1d7ed9760b4dd121b94795f19d5a173cba2`](https://sepolia.etherscan.io/tx/0xce9a1d141de31f061cea817fc01fd1d7ed9760b4dd121b94795f19d5a173cba2) | 12261340 | 702314 | yes |
| Lock valid cohort | ethereum-sepolia | [`0xe8a8b34d95bf4553e227786ec043faa894247af3583fcb714cf1047d2e48c7b2`](https://sepolia.etherscan.io/tx/0xe8a8b34d95bf4553e227786ec043faa894247af3583fcb714cf1047d2e48c7b2) | 12261371 | 1293818 | yes |
| Apply five-range allocation | ethereum-sepolia | [`0xd6f3cb36d8c3db14741b21cbd330be5545469c97bd009217cbf75a48508f8a16`](https://sepolia.etherscan.io/tx/0xd6f3cb36d8c3db14741b21cbd330be5545469c97bd009217cbf75a48508f8a16) | 12261378 | 4351192 | yes |
| Deploy adapter | ethereum-sepolia | [`0x19bcc072ad52b5e879e43c383c4266e802a81ab5f4509564e1779bdc53350340`](https://sepolia.etherscan.io/tx/0x19bcc072ad52b5e879e43c383c4266e802a81ab5f4509564e1779bdc53350340) | 12261382 | 6722444 | yes |
| Adapter reserves (proxy depositTo) | ethereum-sepolia | [`0xc3003aa5a7acae58978e533073ca9a7adb31a762dee9a26dccca74d891b7c3d1`](https://sepolia.etherscan.io/tx/0xc3003aa5a7acae58978e533073ca9a7adb31a762dee9a26dccca74d891b7c3d1) | 12261386 | 141206 | yes |
| Swap 1 (observed) | ethereum-sepolia | [`0x910caf2db23677ee8a3b4fd21771f330159e55f9075860a361376873042a5362`](https://sepolia.etherscan.io/tx/0x910caf2db23677ee8a3b4fd21771f330159e55f9075860a361376873042a5362) | 12261393 | 293870 | yes |
| Swap 2, opposite direction (observed) | ethereum-sepolia | [`0x56c3e9b6f1bd55fc9b3f8a8335d5897df282dfd2c39d774b6b082c85bc38f3a0`](https://sepolia.etherscan.io/tx/0x56c3e9b6f1bd55fc9b3f8a8335d5897df282dfd2c39d774b6b082c85bc38f3a0) | 12261396 | 195674 | yes |
| **MANUAL FALLBACK** finalize | ethereum-sepolia | [`0x409a09b2aeca607a9cd56fcac9d3d1d4851f224cb58a796ab258623d50d32d76`](https://sepolia.etherscan.io/tx/0x409a09b2aeca607a9cd56fcac9d3d1d4851f224cb58a796ab258623d50d32d76) | 12261479 | 1574480 | yes |
| Remove five positions | ethereum-sepolia | [`0x6a2071654a6d5da3d7298b291981d8e47fddaa6263703c5ec8002cd38608924f`](https://sepolia.etherscan.io/tx/0x6a2071654a6d5da3d7298b291981d8e47fddaa6263703c5ec8002cd38608924f) | 12261484 | 843032 | yes |
| Deploy RC (Lasna) | Lasna | [`0x4c57d086f0e254f63d8bc47b86ae01a24e36c9cd6e9754e6140bf7e1badb14bb`](https://lasna.reactscan.net/tx/0x4c57d086f0e254f63d8bc47b86ae01a24e36c9cd6e9754e6140bf7e1badb14bb) | 9832848 | 913271 | yes |
| RC reserves (depositTo) | Lasna | [`0x47bd2528897e0b56c20c5d45ca0f293bbd9c52f808781ad28e8bd42bcaa7790c`](https://lasna.reactscan.net/tx/0x47bd2528897e0b56c20c5d45ca0f293bbd9c52f808781ad28e8bd42bcaa7790c) | 9832863 | 51783 | yes |
| RC setCallback(adapter) | Lasna | [`0xadae4b3c708ac18fd0c5b9b3f549809e91a97d42d824b86aa297194957ba1647`](https://lasna.reactscan.net/tx/0xadae4b3c708ac18fd0c5b9b3f549809e91a97d42d824b86aa297194957ba1647) | 9832898 | 46539 | yes |
| RC pause() (stop Cron100 billing) | Lasna | [`0xcdcc0a0e5130c26631c5c0111993f2460811a555d4ebf2b8ce34939264a300f1`](https://lasna.reactscan.net/tx/0xcdcc0a0e5130c26631c5c0111993f2460811a555d4ebf2b8ce34939264a300f1) | 9833955 | 35776 | yes |

Receipts verified: **25/25** at or below the chain's `finalized` head (success status, unchanged block hash); Lasna has instant finality.

### What this does and does not prove

- Proven by retained receipts and events: the corrected RC requested callbacks from real Cron100 ticks; the callback proxy delivered 5 `NOT_DUE` no-op(s) and 1 applied action(s) (REQUEST_CLOSE) to the adapter, authenticated by `onlyServiceProvider`/`onlyCallbackSender`; each is traced from its Lasna cron log through the RC event to the adapter event above.
- NOT achieved: 5 later `FINALIZE_MANUAL` deliveries failed at the proxy (see above); the epoch was finalized by a labelled manual fallback, so a Reactive callback did **not** finalize the epoch.
- Not claimed: validator decentralization, delivery guarantees or latency bounds beyond what this run observed, behavior under reorgs, mainnet readiness, or that the Lasna fee figures hold beyond the observed run.
- `tools.reactive` monitor components retained under `deployments/reactive/run-02/monitor/`: network OK, subscriptions FAIL, health FAIL, trace-origin UNAVAILABLE, trace-reactive UNAVAILABLE, decode-callback UNAVAILABLE, destination WARN, destination OK, reactive-monitor-report FAIL. Read-only tools.reactive runs against the run-02 RC after the run (the RC had been paused, so subscriptions and health FAIL by design). network OK and destination OK (receipt of the applied REQUEST_CLOSE callback, finalized). trace-origin, trace-reactive and decode-callback are UNAVAILABLE: they require a source-evidence envelope the live MCP does not provide, and the aggregate report is FAIL/offline-internal-consistency. This is NOT acceptance evidence for the monitor; the callback evidence is the on-chain events and receipts in summary.json and verify.json.


## Reproduce

```bash
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --fork     # rehearsal on an owned Anvil fork
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --live     # send real testnet transactions
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --verify   # receipts + finalized-head check
python3 -m tools.testnet_live.report                                  # regenerate this page
```

See [`tools/testnet_live/README.md`](../tools/testnet_live/README.md) for the safety model.

Vault deposit, partial exit, and full exit are staged separately in [`protocol/script/TestnetVault.s.sol`](../protocol/script/TestnetVault.s.sol). The lane runner does not call that script. Broadcast of the script was deliberately not run, because the deployer key is in use on other chains. The public-testnet vault issue stays open until those receipts are verified at or below a finalized head.

## Lessons recorded during the run

- **Fork rehearsal is necessary but not sufficient.** Ethereum Sepolia prices contract creation far above the local EVM's schedule: a 4 KB token deployment needs about 4.7M gas on the live node versus about 0.7M in Forge's local simulation. The runner therefore lets the node estimate gas per transaction.
- **One dependent transaction per script call.** Node-side estimation happens before earlier transactions in the same call are mined, so dependent steps (open epoch, then commit) are separate stages.
- **Windows must cover real block times and tool start-up.** The commit/reveal windows are 420 s / 480 s.
- **Public RPCs are load balanced.** Transient `block not found`, stale-nonce and stale-state reads before broadcast are retried after a short settle delay; anything after a transaction is sent is not, and post-transaction state reads poll until the node reflects the new phase.
- **Bridge deposits need node-estimated gas too.** A first Sepolia-to-L2 deposit with a hard-coded 300k gas limit reverted (it used all 283k); the ETH was returned and only wei were spent. The helper now estimates gas and requires a successful receipt.
- **One abandoned attempt is retained.** The first Ethereum Sepolia run opened an epoch, then the commit window expired while tooling errors were being fixed. It was archived under `deployments/ethereum-sepolia/live/attempts/` and a fresh lifecycle was run, reusing the five already-deployed (stateless) libraries.
