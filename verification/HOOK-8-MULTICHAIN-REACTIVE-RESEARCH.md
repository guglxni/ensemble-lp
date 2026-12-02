# HOOK-8 Multi-chain and Reactive research synthesis

**Decision: keep the deadline core single-chain; add read-only monitoring only as an optional later layer; defer or reject fund-moving cross-chain allocation, Vault sharing, and bridging.** Reactive is a credible candidate for a later epoch-keeper experiment on a supported Lasna lane, not a prerequisite for the core and not a source of oracle truth, execution admission, or economic validation.

This report uses the retained captures accessed on 2026-12-02 and the read-only RPC observations from 2026-12-01. “Current” means current in those captures, not a fresh live guarantee. Official protocol/network documentation, project or vendor claims, read-only RPC observations, and arXiv manuscripts are labelled separately. No new retrieval, browser activity, implementation, transaction, deployment, Git operation, sponsor contact, or submission was performed.

## 1. Uniswap v4 deployment surface

### 1.1 Official address listing

The official Uniswap deployment page says that the latest v4-core, v4-periphery, and Universal Router deployments are listed by network and explicitly warns integrators not to assume identical addresses across chains.[1] The following matrix transcribes the captured official page. `P2` means Permit2 `0x000000000022D473030F116dDEE9F6B43aC78BA3`, which is listed for every row. “Current UR” means the page’s unversioned `Universal Router` row, not a versioned legacy row.[1]

| Network | Chain ID | PoolManager | StateView | Current UR | Permit2 |
|---|---:|---|---|---|---|
| Ethereum | 1 | `0x000000000004444c5dc75cB358380D2e3dE08A90` | `0x7ffe42c4a5deea5b0fec41c94c136cf115597227` | `0x66a9893cc07d91d95644aedd05d03f95e1dba8af` | P2 |
| Unichain | 130 | `0x1f98400000000000000000000000000000000004` | `0x86e8631a016f9068c3f085faf484ee3f5fdee8f2` | `0xef740bf23acae26f6492b10de645d6b98dc8eaf3` | P2 |
| Optimism | 10 | `0x9a13f98cb987694c9f086b1f5eb990eea8264ec3` | `0xc18a3169788f4f75a170290584eca6395c75ecdb` | `0x851116d9223fabed8e56c0e6b8ad0c31d98b3507` | P2 |
| Base | 8453 | `0x498581ff718922c3f8e6a244956af099b2652b2b` | `0xa3c0c9b65bad0b08107aa264b0f3db444b867a71` | `0x6ff5693b99212da76ad316178a184ab56d299b43` | P2 |
| Arbitrum One | 42161 | `0x360e68faccca8ca495c1b759fd9eee466db9fb32` | `0x76fd297e2d437cd7f76d50f01afe6160f86e9990` | `0xa51afafe0263b40edaef0df8781ea9aa03e381a3` | P2 |
| Polygon | 137 | `0x67366782805870060151383f4bbff9dab53e5cd6` | `0x5ea1bd7974c8a611cbab0bdcafcb1d9cc9b3ba5a` | `0x1095692a6237d83c6a72f3f5efedb9a670c49223` | P2 |
| Zora | 7777777 | `0x0575338e4c17006ae181b47900a84404247ca30f` | `0x385785af07d63b50d0a0ea57c4ff89d06adf7328` | `0x3315ef7ca28db74abadc6c44570efdf06b04b020` | P2 |
| Worldchain | 480 | `0xb1860d529182ac3bc1f51fa2abd56662b7d13f33` | `0x51d394718bc09297262e368c1a481217fdeb71eb` | `0x8ac7bee993bb44dab564ea4bc9ea67bf9eb5e743` | P2 |
| X Layer | 196 | `0x360e68faccca8ca495c1b759fd9eee466db9fb32` | `0x76fd297e2d437cd7f76d50f01afe6160f86e9990` | `0xda00ae15d3a71466517129255255db7c0c0956d3` | P2 |
| Ink | 57073 | `0x360e68faccca8ca495c1b759fd9eee466db9fb32` | `0x76fd297e2d437cd7f76d50f01afe6160f86e9990` | `0x112908dac86e20e7241b0927479ea3bf935d1fa0` | P2 |
| Soneium | 1868 | `0x360e68faccca8ca495c1b759fd9eee466db9fb32` | `0x76fd297e2d437cd7f76d50f01afe6160f86e9990` | `0x4cded7edf52c8aa5259a54ec6a3ce7c6d2a455df` | P2 |
| Avalanche | 43114 | `0x06380c0e0912312b5150364b9dc4542ba0dbbc85` | `0xc3c9e198c735a4b97e3e683f391ccbdd60b69286` | `0x94b75331ae8d42c1b61065089b7d48fe14aa73b7` | P2 |
| BNB Smart Chain | 56 | `0x28e2ea090877bf75740558f6bfb36a5ffee9e9df` | `0xd13dd3d6e93f276fafc9db9e6bb47c1180aee0c4` | `0x1906c1d672b88cd1b9ac7593301ca990f94eae07` | P2 |
| Celo | 42220 | `0x288dc841A52FCA2707c6947B3A777c5E56cd87BC` | `0xbc21f8720babf4b20d195ee5c6e99c52b76f2bfb` | `0xcb695bc5d3aa22cad1e6df07801b061a05a0233a` | P2 |
| Monad | 143 | `0x188d586ddcf52439676ca21a244753fa19f9ea8e` | `0x77395f3b2e73ae90843717371294fa97cc419d64` | `0x0d97dc33264bfc1c226207428a79b26757fb9dc3` | P2 |
| MegaETH | 4326 | `0xacb7e78fa05d562e0a5d3089ec896d57d057d38e` | `0x726f84e1dfb8d375a365e0808282f40d52d3e4e8` | `0x47837eb80db5908eabba9105626d9b348bea7b02` | P2 |
| Tempo | 4217 | `0x33620f62c5b9b2086dd6b62f4a297a9f30347029` | `0x21b954fba3f5ddebe77ef2d47a3100c066908b2a` | `0xa2dc7d0266f0cc50b3eeaf36c9bfcecff1beea91` | P2 |
| Robinhood Chain | 4663 | `0x8366a39cc670b4001a1121b8f6a443a643e40951` | `0xf3334192d15450cdd385c8b70e03f9a6bd9e673b` | `0x8876789976decbfcbbbe364623c63652db8c0904` | P2 |
| Arc | 5042 | `0x8366a39CC670B4001A1121B8F6A443A643e40951` | `0xF3334192D15450CdD385c8B70e03f9A6bD9E673b` | `0x4fcA4a51Ab4F23A7447b3284fBd7D73289A89Fb1` | P2 |
| HyperEVM | 999 | `0x12D4Fd9C5DeDd00ab8a0bCe2CF0167bbf94b6B1F` | `0x1656326235cb9E34Cb58CaDe53AE30789AB32A1A` | `0x9aFe3C497e19501DB228F28CdBdD29bC98F65DBa` | P2 |
| Elysium | 99901 | `0xE2e105d3F7209A9DA11f83cCf3E7398a753823F1` | `0x27eD73aE0652fdCf71d6793412A7525f32bE9dfE` | **No unversioned row** | P2 |
| **Testnets** | | | | | |
| Unichain Sepolia | 1301 | `0x00b036b58a818b1bc34d502d3fe730db729e62ac` | `0xc199f1072a74d4e905aba1a84d9a45e2546b6222` | `0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d` | P2 |
| Sepolia | 11155111 | `0xE03A1074c86CFeDd5C142C4F04F1a1536e203543` | `0xe1dd9c3fa50edb962e442f60dfbc432e24537e4c` | `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b` | P2 |
| Base Sepolia | 84532 | `0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408` | `0x571291b572ed32ce6751a2cb2486ebee8defb9b4` | `0x492e6456d9528771018deb9e87ef7750ef184104` | P2 |
| Arbitrum Sepolia | 421614 | `0xFB3e0C6F74eB1a21CC1Da29aeC80D2Dfe6C9a317` | `0x9d467fa9062b6e9b1a46e26007ad82db116c67cb` | `0xefd1d4bd4cf1e86da286bb4cb1b8bced9c10ba47` | P2 |
| interop-alpha-0 | 420120000 | `0x9131B9084E6017Be19c6a0ef23f73dbB1Bf41f96` | `0xF3c2E547e8da2052E2fC997ee94d54FbE59a6375` | `0x4a5C956e6626c552c9e830beFDDf8F5e02bBf60a` | P2 |
| interop-alpha-1 | 420120001 | `0x9131B9084E6017Be19c6a0ef23f73dbB1Bf41f96` | `0xF3c2E547e8da2052E2fC997ee94d54FbE59a6375` | `0x4a5C956e6626c552c9e830beFDDf8F5e02bBf60a` | P2 |

Elysium instead lists Universal Router 2.2.0 at `0x1B341FDD55d56F8E08409A2C25DDFad93Eb03C1a` and 2.1.2 at `0xA13f7611115752DEB2B13813BDDE16A5073e4b45`; neither should be silently relabelled as an unversioned row.[1] The deployment page also lists versioned routers for other networks, but they are outside this current-UR column and must not be substituted without an explicit version decision.[1]

The listing alone does not establish runtime presence, vacancy, finality, EVM feature support, token availability, faucet eligibility, or deployment success. Except for the chains discussed below, those properties are **not verified in this packet**.

### 1.2 Separate read-only RPC observations

The retained `research/multichain-reactive/rpc-readonly.json` records actual JSON-RPC requests and responses. These are point-in-time observations, not official address attestations or deployment receipts. Unichain Sepolia observations are sourced to its RPC endpoint, Base Sepolia to its endpoint, and Arbitrum Sepolia to its endpoint.[45][46][47]

| Network | Observed chain ID | Latest block observed | Block hash | `gasLimit` | `baseFeePerGas` |
|---|---:|---:|---|---:|---:|
| Unichain Sepolia | 1301 | 69,304,753 | `0x61e319e82a4dd743fb036ba47c121d288af2996604fb24ff893955aca0c5e18c` | 60,000,000 | 500,000 wei |
| Base Sepolia | 84,532 | 66,176,620 | `0x02f5a317ce2c9d552fad07c689299491a1dde669a4957f5305a1c66a2f1e60f7` | 120,000,000 | 5,000,000 wei |
| Arbitrum Sepolia | 421,614 | 334,267,788 | `0x8a3c5d6603d4389dea531c42c6fc4ed4c324cbba779b41afd63fbf6a981197b0` | 1,125,899,906,842,624 | 20,048,000 wei |

The Arbitrum RPC `gasLimit` field is not interchangeable with the documentation’s 32,000,000 block-gas limit; the discrepancy is retained rather than “resolved” by assumption.[26][47] Use the documented protocol limit for planning and investigate the RPC representation before any execution.

The following addresses came from the official Uniswap listing first and then returned nonempty `eth_getCode(..., "latest")` results. Hashes are SHA-256 of the raw runtime bytes recorded in the local capture, not explorer source-verification claims.[1][45]

| Network | Contract | Address | Runtime bytes | Runtime SHA-256 |
|---|---|---|---:|---|
| Unichain Sepolia | PoolManager | `0x00b036b58a818b1bc34d502d3fe730db729e62ac` | 24,009 | `dc7b333a7ca911e1db87cf24c9bfde8dbe35170e39a6b8a22cf17e1a14210938` |
| Unichain Sepolia | StateView | `0xc199f1072a74d4e905aba1a84d9a45e2546b6222` | 3,531 | `3ccbfdb47f30a2ebf20df296d92a3a0c563302fa48c754f8808a98828a9d246c` |
| Unichain Sepolia | Current UR | `0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d` | 19,540 | `8b501aac0c52893b7caff8df78fee30a22f45be46ef0854f76b581f731d2efac` |
| Unichain Sepolia | Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `0ad19652947bd83000f18d722a9c8ca34fbb0ee38aaff79aca13f1c5c297eeda` |
| Unichain Sepolia | CREATE2 proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |
| Base Sepolia | PoolManager | `0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408` | 24,009 | `d118017b1994bd7c21468eeb21f1fe639565cd7be3374b0d34019a04cd401182` |
| Base Sepolia | StateView | `0x571291b572ed32ce6751a2cb2486ebee8defb9b4` | 3,531 | `2126f1ea40fab33acc8acab49fdf39130907d841d868f402c30656f0d29835c5` |
| Base Sepolia | Current UR | `0x492e6456d9528771018deb9e87ef7750ef184104` | 19,540 | `03d63600ddf9f4b24e7befd48dc5cd7226d8786e6852a9b90663abe91b74ebae` |
| Base Sepolia | Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `2da86724b82ad70df1c34c36ba7e3fadc221f426ee68959ecdedfc56289366ce` |
| Base Sepolia | CREATE2 proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |
| Arbitrum Sepolia | PoolManager | `0xFB3e0C6F74eB1a21CC1Da29aeC80D2Dfe6C9a317` | 24,009 | `5d64e56194f825e05a3739309d2106b3ce15685ebf95e9702d98e7ba72697f9b` |
| Arbitrum Sepolia | StateView | `0x9d467fa9062b6e9b1a46e26007ad82db116c67cb` | 3,531 | `768de8e7b6cbeb041755e08d03524e25e8701e4ec24c93ca7366ac451a49d54f` |
| Arbitrum Sepolia | Current UR | `0xefd1d4bd4cf1e86da286bb4cb1b8bced9c10ba47` | 19,540 | `c6f2d752a11f6fb7a67db46c785623cdf6c71cf7434532358d437442c48257fc` |
| Arbitrum Sepolia | Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 9,152 | `5ee92416833c4e6aae2207fa25ed5c506f18bb1f4abd04f22d2dfa299fbfdde0` |
| Arbitrum Sepolia | CREATE2 proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | 69 | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |

No equivalent RPC code readback is present for Ethereum Sepolia, either interop-alpha network, or the mainnet rows. Nonempty code also does not prove that a particular Hook address is vacant or that a pool is uninitialized.

### 1.3 CREATE2 and independent per-chain deployment

Uniswap’s hook guide requires permission bits in the Hook address, mining a suitable salt, and deploying through CREATE2 with the same creation code and constructor arguments; it names the usual Foundry CREATE2 deployer at `0x4e59b44847b379578588920cA78FbF26c0B4956C`.[22] The v4 getting-started guide also identifies Cancun transient storage and Solidity 0.8.24 or later as prerequisites, consistent with this project’s pinned 0.8.26/Cancun configuration.[29]

Each chain needs an independent deployment and evidence bundle:

- Bind a new Router to that chain’s canonical PoolManager and reviewed owner; bind a new Hook to that Router, canonical Scoring, local tokens, fee, tick spacing, owner, curators, and weights (`protocol/src/EnsembleHook.sol:106-139`; `protocol/src/EnsembleRouter.sol:120-125`).
- Mine a fresh Hook salt from the exact linked creation code and constructor arguments, then verify the AFTER_SWAP-only permission bits, predicted address vacancy, deployed address, and runtime. The local salt, Hook address, and PoolId are not portable because the PoolId commits to the fixed PoolKey containing the Hook address (`protocol/src/EnsembleHook.sol:36-43,106-139`).
- Deploy or select fresh chain-local tokens, sort their addresses, choose chain-local roles, and record token decimals and code. A same-named token on another chain is not the same asset or evidence.
- Recompute every PoolId, position salt, configuration hash, policy digest, allocation hash, support hash, receipt, event, and runtime readback on that chain. Existing code already includes `block.chainid` in these domains, but that prevents replay only within the intended verification path; it does not authenticate a foreign event (`protocol/src/EnsembleEpochController.sol:127-139`; `protocol/src/EnsembleRouter.sol:186-198`; `protocol/src/EnsembleVault.sol:409-421`).
- There is **no implicit shared Vault, shared Router inventory, shared PoolManager, or bridge**. Each Vault is immutably bound to one Router, Hook, PoolId, token pair, and decimals (`protocol/src/EnsembleVault.sol:85-106`). Moving value between those deployments would be a new fund-moving protocol, not a configuration option.

### 1.4 Additional-testnet shortlist

The primary remains Unichain Sepolia. The justified additional shortlist is:

| Priority | Network | Why it is shortlisted | EVM, finality, gas, and funding evidence | Explicit unknowns / gate |
|---:|---|---|---|---|
| 1 | **Base Sepolia, 84532** | Official v4 deployment, Reactive origin/destination support, actual canonical-code and CREATE2 readback, official RPC and faucets.[1][3][23] | Base documents Cancun Ecotone features, including transient storage; Base Sepolia documentation lists 120,000,000 block gas, 200 ms blocks, and a 16,777,216 per-transaction maximum.[25][33] Base describes roughly 200 ms L2 inclusion, roughly two-minute L1 batch inclusion, and roughly 20-minute L1 batch finality; these are distinct confirmation levels.[32] The funding page lists CDP, thirdweb, Alchemy, QuickNode, Chainstack, and ethfaucet routes.[24] | No deployment, faucet claim, pool vacancy, or finality policy has been executed. Choose the confirmation level required before any Reactive reaction; do not treat soft inclusion as L1 finality. |
| 2 | **Ethereum Sepolia, 11155111** | Official v4 deployment and Reactive origin/destination support; ethereum.org calls Sepolia the recommended default application-development testnet.[1][3][28] | Ethereum.org lists multiple Sepolia faucets and describes its permissioned validator set; the Arbitrum notice records Sepolia’s Fusaka activation, so Cancun-era v4 prerequisites are not the blocker.[27][28] | No RPC chain/code/gas readback is retained for Sepolia. Exact public RPC choice, current gas limit, finality policy, faucet eligibility, token plan, and CREATE2 runtime remain unverified. |
| 3 | **Arbitrum Sepolia, 421614 — independent-chain control only** | Official v4 deployment plus actual canonical-code and CREATE2 readback; useful to test independent multi-chain deployment rather than Reactive.[1][47] | Arbitrum documents Nitro rollup support, Cancun opcodes through ArbOS 20, a 32,000,000 documented block-gas limit, a 0.02 gwei floor, faucets, and a roughly four-minute Sepolia dispute window.[26][31] Its RPC guidance distinguishes sequencer soft confirmation from parent-chain finality.[26] | Reactive’s captured testnet table does **not** list Arbitrum Sepolia as an origin or destination.[3] Do not propose a Reactive lane unless official support is later verified. The RPC/documentation gas-field discrepancy also needs resolution. |

Unichain Sepolia itself has official ETH/RPC details, EVM-equivalence documentation, one-second blocks, a 60,000,000 documented gas limit, a 5,000,000 target, and Superchain, Circle, QuickNode, and thirdweb faucet routes.[19][20][21]
OP Stack’s active Ecotone entry documents the relevant Cancun EIPs, but Unichain-specific finality and reorg policy are **not established** by the retained pages.[30]
Faucet listings do not prove claim success or eligibility.

The two interop-alpha networks are excluded from the shortlist: the packet contains only their official v4 address rows, with no Reactive support, RPC readback, finality, gas, faucet, or operational-readiness evidence.[1][3]

## 2. Reactive Network architecture and limits

### 2.1 Current Omni model, not a dual ReactVM deployment

Reactive’s current getting-started documentation describes an EVM automation layer using CometBFT, roughly one-second blocks, and instant finality on **Reactive Network itself**.[6] The Omni migration removes the RVM/ReactVM-style dual environment: a reactive contract is now one ordinary Solidity contract on Reactive, receives reactive transactions from the system contract, and subscribes through it; the documentation says there is no RVM-side component and no dual state.[6][36]

A reactive contract inherits `AbstractReactive`, subscribes to origin logs through `SYSTEM`, and implements `react(LogRecord)` with `onlySystem`.[2]
The captured source fixes `SYSTEM` at `0x8888888888888888888888888888888888888888`, and `onlySystem` delegates to the service-provider check.[9]
The repository landing page identifies the `reactive-lib-omni` source tree, while the actual authorization conclusions here come from the raw Solidity files rather than the landing page.[8][9][10]
Those raw URLs use `master`, not an immutable commit; an implementation must pin and re-read the exact revision before relying on them.

Subscriptions carry origin chain ID, contract, and four topic criteria. Matching is equality-only, at least one criterion must be specific, one subscription cannot express OR, subscriptions live in the node rather than contract storage, and duplicate subscriptions are allowed but wasteful.[2] The normalized log includes chain, contract, topics, data, block number/hash, transaction hash, log index, and opcode; consumers must check the opcode before decoding non-indexed data.[2]

Cron subscriptions can drive scheduled work, including periods from every block to every 10,000 blocks in the documented table. Every tick bills the contract even if it does nothing, overlapping cron subscriptions produce separate billed transactions, and reverting as a filter still burns billed gas.[2]

### 2.2 Origin/destination support and network status

The captured official origin/destination table lists mainnet support for Arbitrum, Avalanche, Base, BSC, Ethereum, HyperEVM, Reactive, Robinhood, and Unichain. Testnet support is narrower: Base Sepolia, Ethereum Sepolia, Reactive Lasna, and Unichain Sepolia.[3]
Mainnet origins cannot be mixed with testnet destinations, and testnet origins cannot be mixed with mainnet destinations.[3]

| Supported network | Chain ID | Official callback proxy in the capture |
|---|---:|---|
| Arbitrum | 42161 | `0xaee8d2deBaB5bE353bfec167C58a549923892e11` |
| Avalanche | 43114 | `0x8bdfC7e564B90b31c49Cf1079d4c44400F4e14B4` |
| Base | 8453 | `0xCc780DdE33f56f55dE778D42c930959374a4a068` |
| BSC | 56 | `0xfc41eE9d3A836b41399BEcce83b06B3e5650f3BB` |
| Ethereum | 1 | `0xFCE1F192F489c988392aBC16E91e359d540d94Fe` |
| HyperEVM | 999 | `0x754120EC7a6eF81E4c5c835AA603C63Da64693E6` |
| Reactive Mainnet | 1597 | `0x8888888888888888888888888888888888888888` |
| Robinhood | 4663 | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` |
| Unichain | 130 | `0x754120EC7a6eF81E4c5c835AA603C63Da64693E6` |
| Base Sepolia | 84532 | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` |
| Ethereum Sepolia | 11155111 | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` |
| Reactive Lasna | 5318007 | `0x8888888888888888888888888888888888888888` |
| Unichain Sepolia | 1301 | `0x775c9B990ADe401060B78D0e98684eEf8d2466C1` |

These are official documentation listings, not callback-proxy runtime readbacks; only the Reactive system-contract runtime was read back in this packet.[3][48][49]

Reactive Mainnet is chain ID 1597 with REACT gas and Lasna is chain ID 5318007 with lREACT gas; both document the same system-contract address.[7] Lasna funding is documented through Sepolia ETH or Base Sepolia ETH faucet contracts with a stated 1 ETH to 100 lREACT exchange rate and a five-ETH transaction cap; no claim was attempted.[7]

Read-only RPC independently observed chain IDs 1597 and 5318007, latest blocks 11,082,432 and 9,721,720 respectively, and identical 239-byte system-contract runtime at `0x8888888888888888888888888888888888888888`.[48][49]
The observed runtime SHA-256 on both was `c345f97abac5c88b4dc0ee59ba61763839236e8eb049fca93c0aabe04e6c71ab`; the observed block gas limits were 200,000,000 on mainnet and 1,000,000,000 on Lasna, with a 100,000,000,000 wei base fee in both captured blocks.[48][49]
These observations do not prove validator decentralization, callback delivery, or application correctness.

### 2.3 Callback request, sender authentication, and payment

`ISystemContract` defines callback configuration with destination chain ID, recipient, gas limit, and payload, plus generic and typed V1 request methods.[11] Reactive replaces the first 160 payload bits with the requesting reactive contract’s address, so the destination function must declare an address as its first parameter and use a zero placeholder when encoding the request.[2]

Destination authentication needs both checks:

1. `onlyServiceProvider` requires `msg.sender` to be the chain’s callback proxy; without it, a direct caller can forge the injected address.
2. `onlyCallbackSender(reactive_)` requires that injected address to equal the authorized reactive contract; without it, any reactive contract can drive the callback through the legitimate proxy.[4]

The captured `AbstractCallback.sol` stores `_CALLBACK_SENDER` as an immutable set at construction and reverts with `CallbackNotAuthorized` when the injected address differs.[10] The callback proxy and sender are therefore separate authorization boundaries. A wrong immutable sender requires redeployment, and the documented deployment order is reactive contract, callback contract, then recipient setter on the reactive side.[4]

Payment is also split across both sides.
The reactive contract pays reactive execution in REACT/lREACT, while the destination recipient pays callback execution in the destination chain’s native currency, not REACT.[4][5]
Reserves are consumed before debt, any positive debt stops reactive delivery or callback delivery, and deposits clear debt before creating reserves.[5]
A direct transfer alone neither creates reserves nor settles debt; `depositTo()` is the documented reliable route when no usable debt-settlement wrapper exists.[5]

The documented reactive-transaction gas cap is 900,000; callback requests below 100,000 gas are ignored, and proxy accounting/payment gas is withheld before the target call.[5]
Failed reactive executions and failed callbacks are still charged; callback gas shortfalls surface as `InsufficientGas` or `CallbackFailure`, not as a revert that the requesting reactive contract can catch.[4][5]
Callback records are indexed by the requesting reactive transaction, and an empty record array means no callback has yet been recorded, not proven failure.[5]

**Retries:** the captured documentation establishes failure events, billing, debt suspension, and inspection, but no automatic retry count, backoff, retry guarantee, or exactly-once delivery guarantee. Treat retries as **not verified** and design idempotent, replay-protected recovery rather than assuming the network retries.

### 2.4 Finality, reorgs, audits, and trust assumptions

Reactive documents instant finality and no reorgs on Reactive after CometBFT, and the migration post repeats that claim as a project announcement.[6][36] That does not finalize the origin chain, prove an origin event’s semantic truth, guarantee destination inclusion, or turn a Pyth/owner/mark input into an oracle-free fact. The origin’s own confirmation/finality policy and the destination’s admission remain separate gates.

The older roadmap is useful as vendor-stated risk context, not as current proof: it acknowledged reorg/finality concerns, a closed codebase, and single-company decentralization concerns, then described planned open-source, validator, governance, and CometBFT changes.[34] Current validator composition, operational decentralization, full-stack audit coverage, and incident history are **not verified** by this packet.

Reactive’s blog reports a QuillAudits review of named PRQ-to-REACT bridge contracts on a specific prerelease branch, with high/medium findings addressed or acknowledged.[35] That is a vendor report about the token-migration bridge, **not** an audit of EnsembleLP, the current Reactive system contract, every callback proxy, or a proposed cross-chain allocation design.

The resulting trust boundary includes Reactive validators/consensus, origin log ingestion and subscription state, Reactive Signer, destination callback proxies, destination gas/execution, correct immutable configuration, and funding on both sides.[3][4][5] None of these is an oracle-truth guarantee.

## 3. EnsembleLP integration options

### 3.1 Actual authorization and state map

The local source, not a hypothetical API, gives the following boundary map.

| Component | Owner-only or privileged writes | Public/time-gated or other caller writes | Chain-local state that matters |
|---|---|---|---|
| Hook + inherited epoch controller | `initializePool`, `openEpoch`, `applyCenterPosition`, `increaseCenterPosition`, `reduceCenterPosition`, `removeCenterPosition`, and `resetEpoch` check the immutable owner (`protocol/src/EnsembleHook.sol:175-189,293-340,343-391,447-470`; `protocol/src/EnsembleEpochController.sol:106-174`). | `beginReveal`, `lockCohort`, `expireAllocation`, `requestClose`, and `finalizeManual` are callable without owner but enforce phase/time/observation rules; `commit`/`reveal` are curator-only; Router-only callbacks mark allocation applied/failed; PoolManager alone calls `afterSwap` (`protocol/src/EnsembleEpochController.sol:189-343`; `protocol/src/EnsembleHook.sol:477-499`). | Immutable owner, PoolId, Router, Manager, Scoring, fixed PoolKey; epoch config/state, roster/weights, forecasts, policy digests, occupancy, center position, and scores (`protocol/src/EnsembleEpochController.sol:68-83`; `protocol/src/EnsembleHook.sol:98-104`). |
| Router | Owner-only one-time `setHook`/`setVault`, `applyFiveRangeAllocation`, and `removeFiveRangeAllocation` (`protocol/src/EnsembleRouter.sol:127-152,281-346`). | Center operations are Hook-only, direct exit is Vault-only, and `unlockCallback` is PoolManager-only with a pending operation digest (`protocol/src/EnsembleRouter.sol:162-270,370-410`). | Immutable Manager/owner; mutable one-time Hook/Vault; five-range active flag, initial/current position-set hashes, allocation evidence hash, and pending digest (`protocol/src/EnsembleRouter.sol:109-118`). |
| Vault | `configureExitSupport` checks `hook.owner()` (`protocol/src/EnsembleVault.sol:259-301`). | `deposit` is public but requires a supplied common mark and exact token pulls; `exit` requires the share owner or allowance, expected nonce, current epoch, inventory/support hashes, and limits; comparator application is self-only (`protocol/src/EnsembleVault.sol:201-257,303-403`). | Immutable Router/Hook/PoolId/token pair/decimals; inventory, generations, claims/obligations, exit nonces, and comparator records (`protocol/src/EnsembleVault.sol:85-103`). |

The current contracts have no Reactive callback entry point, foreign-chain event verifier, permissioned executor role, cross-chain Vault, or bridge adapter. Existing chain-ID domains and policy/operation hashes are useful inputs to a future adapter, but they do not themselves establish that an external event happened or is final.

### 3.2 Option A: read-only monitoring

**No Ensemble contract changes are required.** An offchain reader can subscribe to RPC logs and call public getters on each independent deployment, retain block hash/number and transaction/log identity, compare PoolId/config/policy/allocation/support hashes, and alert on missing transitions, debt-like operational failures, or unexpected role/code changes. A Reactive contract that only observes and records on Reactive also avoids Ensemble writes, but still adds a new Reactive contract, subscription configuration, and REACT/lREACT funding.[2][5]

Monitoring should follow the research lesson of decoding both sides and evaluating explicit relations rather than treating a single callback as proof of a balanced or correct workflow.[41][42] It can improve evidence and incident response, but alerts are not prevention unless a separately authorized stop/pause path exists; the current core does not expose a general Reactive pause control.

### 3.3 Option B: Reactive epoch keeper

**Limited keeper, no core change:** a new destination adapter can authenticate the callback proxy and reactive sender, then call the already public time-gated `beginReveal`, `lockCohort`, `expireAllocation`, `requestClose`, or `finalizeManual`. The adapter is needed because Reactive overwrites the first callback argument with the sender address, while these existing functions do not expose that callback ABI.[2][4] The adapter must preserve the Hook’s phase/time checks and treat a callback as a request, not proof that the epoch should transition.

**Owner operations need a new permissioned executor and fresh ownership design:** `openEpoch`, allocation/removal, center-position operations, reset, Router wiring, and Vault exit-support configuration cannot be called by an arbitrary callback. Because Hook/Router ownership is immutable and Router Hook/Vault wiring is one-time, an already deployed owner cannot simply “add” a Reactive executor. A fresh deployment could deliberately set a reviewed adapter as owner, or the core would need a separately reviewed executor role; neither exists today.

A supported unbuilt design would have the adapter bind and verify:

- destination chain ID, origin chain ID, origin contract, event signature/topics, source transaction hash/log index, source block hash/number, and an explicit source-finality policy;
- Hook/PoolId, epoch/generation, configuration hash, roster hash, policy digest, grid hash, allocation/position-set hash where applicable, and the complete intended operation digest;
- authorized Reactive sender and callback proxy, a consumed operation ID/nonce for replay protection, monotonic epoch rules, and duplicate/out-of-order handling;
- a timelock for privileged policy changes, owner recovery that cannot bypass live-position safeguards, explicit pause/stop behavior, funding/debt monitoring, and a manual recovery runbook.

This is an architecture requirement, not an implemented or reviewed artifact. Reactive can automate a call but cannot manufacture valid curator reveals, allocation plans, token limits, owner marks, or destination inclusion. The conditional-transaction paper specifically distinguishes external submission systems from the sequencer that decides admission and priority.[43]

### 3.4 Option C: cross-chain allocation, shared Vault, or bridge

**Defer/reject for the deadline.** A callback that causes an owner adapter to apply or remove liquidity is already fund-moving authority, even if no token bridge is used. A shared cross-chain Vault or asset bridge additionally needs new accounting, message verification, finality, replay, residual, recovery, and emergency design. Current Vault/Router/Hook immutables bind one local topology and do not provide those features.

XIR’s manuscript is relevant as a design checklist—stable message identity, ordered authenticated delivery history, per-hop policy, finality assumptions, and at-most-once consumption—but its prototype integrates Hyperlane and LayerZero, not Reactive or EnsembleLP.[44] The bridge-accounting manuscript likewise supports independent end-to-end invariants and a report-then-execute buffer, while expressly noting that exchange/AMM-like protocols need additional logic.[42] Neither paper validates this option.

### 3.5 Test matrix and stop conditions for any later keeper/adapter

| Area | Required tests before acceptance | Immediate stop conditions |
|---|---|---|
| Chain/deployment | Fresh chain ID and runtime readback; canonical Manager/StateView/Router/Permit2 selection; CREATE2 code; fresh Hook mining; AFTER_SWAP-only bits; PoolId/token/role/linked-bytecode reconstruction. | Any address/code/role/token/PoolId drift, occupied Hook address, unsupported EVM feature, or unofficial router substitution. |
| Subscription/origin | Exact chain/contract/topics/opcode; wrong-contract and wrong-topic negatives; duplicate, stale, out-of-order, missing, and reorged-origin cases; documented finality threshold. | Unsupported lane, mixed mainnet/testnet, nonfinal source, ambiguous subscription state, or missing block/log identity. |
| Callback authorization | Legitimate proxy plus legitimate reactive sender; direct-call forgery; wrong proxy; wrong reactive sender; immutable sender mismatch; recipient-without-code case. | Either authentication check missing, unexpected caller, or inability to fund/settle the recipient. |
| Epoch/policy | Every phase/time boundary; valid and invalid cohort; expired allocation; incomplete observation; live-position reset block; wrong epoch/config/grid/roster/policy/allocation/operation digest. | Any unauthorized transition, replay, stale policy, incomplete observation accepted as complete, or reset with live inventory. |
| Gas/payment/failure | Reactive 900,000 cap; callback minimum and overhead; debt/reserve/top-up; failed `react`; failed callback; empty versus recorded callback; manual idempotent recovery.[5] | Repeated charged failure, positive debt, insufficient gas, unknown delivery state, or any assumed automatic retry. |
| Value safety | Exact balances/limits before and after; atomic rollback; duplicate callback; partial exit/residual; unsolicited transfer; recovery without bypassing position checks. | Any unexpected token movement, residual mismatch, unbounded retry, or recovery path that overrides accounting. |

## 4. UHI8/UHI9 sponsor and usage history

### 4.1 Exact event context

Atrium’s official sponsor page describes UHI as an Atrium program funded by Uniswap Foundation and lists UHI8 as **Asset-Class Specific Liquidity**, with its Hookathon on 2026-03-02 through 2026-03-19 and Demo Day on 2026-03-27. It lists UHI9 as **Impermanent Loss and Yield Systems**, with its Hookathon on 2026-05-25 through 2026-06-11 and Demo Day on 2026-06-19.[14] Atrium’s 2025 review uses the overlapping labels “Specialized Markets” for UHI8 and “The Yield-Protected AMM” for UHI9 and gives the same broad themes.[15]

### 4.2 Official Atrium prize evidence

- **UHI8:** Atrium’s 2026-03-27 post explicitly says “winning the @0xReactive prize” and lists SwapPilot and VFA Hook under UHI8, plus UniBrain, PerpHinge, and “Autonomous Liquidity Optimization Hoook” under Alumni; the last spelling is retained from the post.[18] The associated descriptions attribute Reactive-based conditional execution, callbacks, strategy updates, liquidation, or rebalancing to those projects, but those descriptions remain project/event claims rather than independent security reviews.[18]
- **UHI9:** Atrium’s 2026-06-19 post explicitly names Lambda, Unistrata, Maestro, and Veritas as winners of the `@0xReactive` prize.[17]
- **Other sponsors:** Atrium’s UHI8 newsletter explicitly links separate winner pages for Uniswap Prizes, Reactive Network Prizes, and Unichain Prizes.[16] This establishes those UHI8 prize categories; it does not establish prize amounts, a current EnsembleLP sponsor, or eligibility for any current event. The general UHI funding relationship with Uniswap Foundation is separately stated by Atrium.[14][15]

### 4.3 Vendor usage evidence is not the same as prize evidence

Reactive’s own UHI9 blog says six projects demonstrated an onchain callback: EvenFlow, Unistrata, TrancheShield, lambda, Maestro, and Veritas.[12] Only Unistrata, Lambda, Maestro, and Veritas overlap Atrium’s official Reactive-prize winner post. EvenFlow and TrancheShield are therefore **protocol-usage/vendor-blog evidence, not verified Reactive prize winners** in this packet.[12][17]

Reactive’s Lambda article provides an important limitation: the live testnet callback went to a stand-in receiver on Unichain Sepolia, while the real Hyperliquid perpetual leg was fork-tested rather than live.[13] It would be inaccurate to cite Lambda as proof of a live production cross-chain hedge or as evidence that EnsembleLP can safely move funds cross-chain.

**Bounded conclusion:** Reactive had an official Atrium-recognized prize relationship at both UHI8 and UHI9, with the exact winners above. Current sponsorship, prize amounts, present deadlines, and any EnsembleLP eligibility are **not verified**. Historical sponsor relevance favors a well-scoped Reactive keeper demo only if a current rulebook independently rewards it; it does not justify adding fund-moving cross-chain scope.

## 5. Research-paper mapping

All four are treated as arXiv manuscripts/preprints. ArXiv availability and an arXiv-issued DOI do not establish peer review or journal acceptance.

| Work | Actual authors and status | Specific, bounded lesson for EnsembleLP |
|---|---|---|
| **XChainWatcher** | The v3 PDF is titled **“XChainWatcher: Identifying Anomalies in Cross-Chain Bridges”** by André Augusto, Rafael Belchior, Jonas Pfannschmidt, André Vasconcelos, and Miguel Correia, dated 2025-09-08. The arXiv abstract page instead carries the title “Monitoring and Identifying Attacks in Cross-Chain Bridges”; this version/title drift is disclosed rather than hidden.[37][41] No peer-review status is established by the captured abstract page.[37] | Decode events and transactions from multiple chains, construct explicit logical relations, and evaluate detection rules. Include source finality and update rules when event semantics change; the authors do not claim a universal model.[41] This supports read-only monitoring, not Reactive’s correctness. |
| **Count of Monte Crypto** | The v3 PDF is **“Count of Monte Crypto: Accounting-based Defenses for Cross-Chain Token Bridges”** by Enze Liu, Elisa Luo, Jian Chen Yan, Katherine Izhikevich, Stewart Grant, Deian Stefan, Geoffrey M Voelker, and Stefan Savage, dated 2026-04-19. The abstract page says “Currently under submission” and uses the shorter “Cross-Chain Bridges” title.[38][42] | Track end-to-end value inflow/outflow invariants and consider a report-then-execute buffer. The paper’s own discussion says token-bridge logic does not directly cover built-in exchanges/swaps without additional work, so it is not a ready-made EnsembleLP invariant.[42] |
| **Opening the Strategic Pandora Box: Conditional Transaction Mechanisms** | Yonatan Sompolinsky, Ori Newman, Xintong Wang, and David Parkes; v1 dated 2026-09-10, categorized as computer science and game theory, with no peer-review acceptance shown in the capture.[39][43] | Conditional execution has separate read-evaluation and write-allocation problems. The paper explicitly names Reactive among external predicate/dispatch systems and says such systems do not determine sequencer admission or priority; its broader dynamic process is left for later work.[43] A Reactive keeper therefore needs liveness monitoring and manual recovery. |
| **XIR: A Framework for Interoperability across Cross-Chain Protocols Based on a Verifiable Intermediate Representation** | Yushen Li, Linpeng Jia, Jiaying Feng, Ziliang Liao, and Yi Sun; v5 dated 2026-10-22. The abstract page says “Submitted to Blockchain: Research and Applications,” and the PDF calls itself a preprint submitted to that journal; acceptance is not shown.[40][44] | Bind application identity, destination, path, policy, ordered authenticated delivery evidence, finality assumptions, and replay identity. Its guarantees are conditional on stated protocol/component/configuration/cryptographic assumptions, and its evaluated prototype is Hyperlane/LayerZero rather than Reactive.[44] |

These papers motivate monitoring, careful conditional-execution requirements, and explicit interoperability evidence. They do **not** validate Reactive, EnsembleLP, a shared Vault, a bridge, or any economic claim.

## 6. Deadline recommendation and next gate

| Option | User value | Fit with current core | New trust | Contract changes | Validation burden | Sponsor relevance |
|---|---|---|---|---|---|---|
| **Core single-chain now** | Demonstrates the actual forecast, allocation, occupancy, position, and Vault lifecycle. | Direct. | No Reactive/bridge addition. | None beyond the accepted core/testnet work. | Existing core and target-chain gates remain mandatory. | UHI is Uniswap-focused, but no current prize claim is made.[14] |
| **Optional read-only monitoring later** | Better observability, replayable evidence, and incident alerts across independent deployments. | High as a non-blocking addition. | RPC/indexer availability for display; no write authority. | None for offchain monitoring. | Moderate: multi-chain decoding, finality labels, invariant/rule tests. | Research-aligned; no specific sponsor advantage verified. |
| **Reactive epoch keeper later** | Removes some manual time-gated calls and demonstrates event/cron-driven automation. | Conditional on a supported lane and a minimal adapter. | Reactive validators, origin ingestion, Signer, proxy, funding, and destination execution.[3][4] | New Reactive contract plus destination adapter; owner operations additionally require fresh owner/executor design. | High: authorization, replay, finality, debt, gas, failure, recovery, and epoch matrix. | Reactive prizes are officially attested at UHI8/UHI9, but current relevance/eligibility is unverified.[17][18] |
| **Fund-moving cross-chain allocation/Vault/bridge** | Speculative reach across liquidity venues. | Poor for the current deadline and incompatible with the existing single-chain trust boundary without new design. | All Reactive risks plus executor/bridge/accounting/oracle and recovery risk. | New permissioned fund-moving adapter and potentially new core/Vault/bridge architecture. | Very high; separate specification, security review, target-chain proofs, and economic/accounting validation. | Historical cross-chain projects are not evidence of safety or a current requirement.[12][13] |

### Strongest skeptical case

The core already exposes public, time-gated lifecycle transitions, while its consequential operations require owner authority and structured inputs that Reactive cannot validate on the user’s behalf. A Reactive adapter therefore adds fees, debt/liveness failure modes, new immutable identities, and validator/signer/proxy trust without guaranteeing destination admission or semantic truth. A conventional reviewed keeper may be sufficient for the core demo, and historical Reactive prizes do not change that engineering trade-off. Cross-chain fund movement compounds the risk while the current Vault and Router are deliberately chain-local.

### Recommendation and gate

1. **Finish and prove the single-chain core first.** Use Unichain Sepolia as primary; Base Sepolia is the best additional Reactive-compatible testnet, Ethereum Sepolia is second, and Arbitrum Sepolia is an independent-deployment control rather than a Reactive lane.
2. **Permit read-only monitoring only after it cannot block core acceptance.** Keep it free of write authority and label source finality and unavailable evidence explicitly.
3. **Consider a Reactive keeper only through a fresh gate:** confirm the exact current event/sponsor need, select a supported Lasna lane, freeze a minimal adapter/owner design, complete independent specification then quality/security review, and prove authentication, replay, finality, debt, gas, failure, and recovery on testnet without production funds.
4. **Defer/reject cross-chain allocation, shared Vaults, and bridges.** Reopen only as a separately specified and reviewed protocol milestone with the full value-safety matrix, not as deadline scope.

No implementation, deployment, sponsor outcome, or completion-time guarantee is implied.

## Sources

[1] https://developers.uniswap.org/docs/protocols/v4/deployments — Uniswap v4 Deployments
    > "Uniswap v4 Deployments
Find current Uniswap v4 core, periphery, and Universal Router deployment addresses by network.
All Uniswap v4 deployment addresses are also available on the unified Deployments page and its deployments.json feed.
The Uniswap Protocol is made up of multiple contracts on many networks.
The latest version of @uniswap/v4-core, @uniswap/v4-periphery, and @uniswap/universal-router are deployed at the addresses listed below. Integrators should no longer assume that they are deployed to the same addresses across chains and be extremely careful to confirm mappings below."
    > "Mainnet Deployments

Ethereum: 1
TABLE:
Contract | Address
PoolManager | 0x000000000004444c5dc75cB358380D2e3dE08A90
PositionDescriptor | 0xd1428ba554f4c8450b763a0b2040a4935c63f06c
PositionManager | 0xbd216513d74c8cf14cf4747e6aaa6420ff64ee9e
Quoter | 0x99bd42B2B22e531f283b7F8a86dFf631EB16A9D1
StateView | 0x7ffe42c4a5deea5b0fec41c94c136cf115597227
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x66a9893cc07d91d95644aedd05d03f95e1dba8af
Universal Router 2.1.1 | 0x4c82d1fbfe28c977cbb58d8c7ff8fcf9f70a2cca
Universal Router 2.1.2 | 0x23617e59A5925b2A4Bf75d73ff6711cD0b29De85
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Unichain: 130
TABLE:
Contract | Address
PoolManager | 0x1f98400000000000000000000000000000000004
PositionDescriptor | 0x9fb28449a191cd8c03a1b7abfb0f5996ecf7f722
PositionManager | 0x4529a01c7a0410167c5740c487a8de60232617bf
Quoter | 0xF885781cB68A0BE66AA2AC7eDa5Fe72Bde7dA907
StateView | 0x86e8631a016f9068c3f085faf484ee3f5fdee8f2
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0xef740bf23acae26f6492b10de645d6b98dc8eaf3
Universal Router 2.1.1 | 0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7
Universal Router 2.1.2 | 0xD1b797D92d87B688193A2B976eFc8D577D204343
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Optimism: 10
TABLE:
Contract | Address
PoolManager | 0x9a13f98cb987694c9f086b1f5eb990eea8264ec3
PositionDescriptor | 0xedd81496169c46df161b8513a52ffecaaaa66743
PositionManager | 0x3c3ea4b57a46241e54610e5f022e5c45859a1017
Quoter | 0xd673F731EDFe5AaF1bDa7FD43D13Bbb5150B87Ca
StateView | 0xc18a3169788f4f75a170290584eca6395c75ecdb
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x851116d9223fabed8e56c0e6b8ad0c31d98b3507
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0xC09255D86DB563cBc11C2fCf4a0C512e160111B4
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Base: 8453
TABLE:
Contract | Address
PoolManager | 0x498581ff718922c3f8e6a244956af099b2652b2b
PositionDescriptor | 0x25d093633990dc94bedeed76c8f3cdaa75f3e7d5
PositionManager | 0x7c5f5a4bbd8fd63184577525326123b519429bdc
Quoter | 0xE1A6C5803e3c44368b171BD680c7D32dfc92CA47
StateView | 0xa3c0c9b65bad0b08107aa264b0f3db444b867a71
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x6ff5693b99212da76ad316178a184ab56d299b43
Universal Router 2.1.1 | 0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7
Universal Router 2.1.2 | 0xd6145b2D3F379919E8CdEda7B97e37c4b2Ca9c40
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Arbitrum One: 42161
TABLE:
Contract | Address
PoolManager | 0x360e68faccca8ca495c1b759fd9eee466db9fb32
PositionDescriptor | 0xe2023f3fa515cf070e07fd9d51c1d236e07843f4
PositionManager | 0xd88f38f930b7952f2db2432cb002e7abbf3dd869
Quoter | 0x8928074CA1b241D8Ec02815881c1Af11E8bC5219
StateView | 0x76fd297e2d437cd7f76d50f01afe6160f86e9990
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0xa51afafe0263b40edaef0df8781ea9aa03e381a3
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0x2d01411773c8C24805306E89A41F7855C3c4Fe65
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Polygon: 137
TABLE:
Contract | Address
PoolManager | 0x67366782805870060151383f4bbff9dab53e5cd6
PositionDescriptor | 0x0892771f0c1b78ad6013d6e5536007e1c16e6794
PositionManager | 0x1ec2ebf4f37e7363fdfe3551602425af0b3ceef9
Quoter | 0x31AB0Dea31FC0ad5A54F03cD59C896eCD067447B
StateView | 0x5ea1bd7974c8a611cbab0bdcafcb1d9cc9b3ba5a
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x1095692a6237d83c6a72f3f5efedb9a670c49223
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0xDc264714F68d84CF29BC605589405E78bDBE7C9f
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Zora: 7777777
TABLE:
Contract | Address
PoolManager | 0x0575338e4c17006ae181b47900a84404247ca30f
PositionDescriptor | 0x7d64630bbb4993b5578dbd65e400961c9e68d55a
PositionManager | 0xf66c7b99e2040f0d9b326b3b7c152e9663543d63
Quoter | 0x2a7AaD35a2EbD95c1dC5AE323E866a737Bf79523
StateView | 0x385785af07d63b50d0a0ea57c4ff89d06adf7328
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x3315ef7ca28db74abadc6c44570efdf06b04b020
Universal Router 2.1.1 | 0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7
Universal Router 2.1.2 | 0xF025e0Fe9E331A0eF05c2ad3C4E9C64b625cda6f
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Worldchain: 480
TABLE:
Contract | Address
PoolManager | 0xb1860d529182ac3bc1f51fa2abd56662b7d13f33
PositionDescriptor | 0x7da419153bd420b689f312363756d76836aeace4
PositionManager | 0xc585e0f504613b5fbf874f21af14c65260fb41fa
Quoter | 0xAD02601f1bE313C952AD198c0Cbc3F87f9eE8E63
StateView | 0x51d394718bc09297262e368c1a481217fdeb71eb
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x8ac7bee993bb44dab564ea4bc9ea67bf9eb5e743
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0xF025e0Fe9E331A0eF05c2ad3C4E9C64b625cda6f
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

X Layer: 196
TABLE:
Contract | Address
PoolManager | 0x360e68faccca8ca495c1b759fd9eee466db9fb32
PositionDescriptor | 0x9e9fbbef0e1bd752e83de5acff3d0c936a9e5a4b
PositionManager | 0xcf1eafc6928dc385a342e7c6491d371d2871458b
Quoter | 0x8928074ca1b241d8ec02815881c1af11e8bc5219
StateView | 0x76fd297e2d437cd7f76d50f01afe6160f86e9990
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0xda00ae15d3a71466517129255255db7c0c0956d3
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0x1cd182C94fcF42277B80DBB9060F88024809E61E
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Ink: 57073
TABLE:
Contract | Address
PoolManager | 0x360e68faccca8ca495c1b759fd9eee466db9fb32
PositionDescriptor | 0x42e3ccd9b7f67b5b2ee0c12074b84ccf2a8e7f36
PositionManager | 0x1b35d13a2e2528f192637f14b05f0dc0e7deb566
Quoter | 0x8928074CA1b241D8Ec02815881c1Af11E8bC5219
StateView | 0x76fd297e2d437cd7f76d50f01afe6160f86e9990
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x112908dac86e20e7241b0927479ea3bf935d1fa0
Universal Router 2.1.2 | 0x661E93cca42AfacB172121EF892830cA3b70F08d
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Soneium: 1868
TABLE:
Contract | Address
PoolManager | 0x360e68faccca8ca495c1b759fd9eee466db9fb32
PositionDescriptor | 0x42e3ccd9b7f67b5b2ee0c12074b84ccf2a8e7f36
PositionManager | 0x1b35d13a2e2528f192637f14b05f0dc0e7deb566
Quoter | 0x8928074CA1b241D8Ec02815881c1Af11E8bC5219
StateView | 0x76fd297e2d437cd7f76d50f01afe6160f86e9990
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x4cded7edf52c8aa5259a54ec6a3ce7c6d2a455df
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0x661E93cca42AfacB172121EF892830cA3b70F08d
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Avalanche: 43114
TABLE:
Contract | Address
PoolManager | 0x06380c0e0912312b5150364b9dc4542ba0dbbc85
PositionDescriptor | 0x2b1aed9445b05ac1a3b203eccc1e25dd9351f0a9
PositionManager | 0xb74b1f14d2754acfcbbe1a221023a5cf50ab8acd
Quoter | 0xf27e532878B622d6b916F524E8711880107D4eF0
StateView | 0xc3c9e198c735a4b97e3e683f391ccbdd60b69286
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x94b75331ae8d42c1b61065089b7d48fe14aa73b7
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0x661E93cca42AfacB172121EF892830cA3b70F08d
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

BNB Smart Chain: 56
TABLE:
Contract | Address
PoolManager | 0x28e2ea090877bf75740558f6bfb36a5ffee9e9df
PositionDescriptor | 0xf0432f360703ec3d33931a8356a75a77d8d380e1
PositionManager | 0x7a4a5c919ae2541aed11041a1aeee68f1287f95b
Quoter | 0x95C086d7fE28AdD842ee220fef225a777474d781
StateView | 0xd13dd3d6e93f276fafc9db9e6bb47c1180aee0c4
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x1906c1d672b88cd1b9ac7593301ca990f94eae07
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0xDc264714F68d84CF29BC605589405E78bDBE7C9f
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Celo: 42220
TABLE:
Contract | Address
PoolManager | 0x288dc841A52FCA2707c6947B3A777c5E56cd87BC
PositionDescriptor | 0x5727E22b25fEEe05E8dFa83C752B86F19D102D8A
PositionManager | 0xf7965f3981e4d5bc383bfbcb61501763e9068ca9
Quoter | 0x28566da1093609182dff2cb2a91cfd72e61d66cd
StateView | 0xbc21f8720babf4b20d195ee5c6e99c52b76f2bfb
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0xcb695bc5d3aa22cad1e6df07801b061a05a0233a
Universal Router 2.1.1 | 0x8b844f885672f333bc0042cb669255f93a4c1e6b
Universal Router 2.1.2 | 0xe2023F3FA515cF070e07fD9d51c1d236e07843f4
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Monad: 143
TABLE:
Contract | Address
PoolManager | 0x188d586ddcf52439676ca21a244753fa19f9ea8e
PositionDescriptor | 0x5770d2914355a6d0a39a70aeea9bcce55df4201b
PositionManager | 0x5b7ec4a94ff9bedb700fb82ab09d5846972f4016
Quoter | 0xa222dd357a9076d1091ed6aa2e16c9742dd26891
StateView | 0x77395f3b2e73ae90843717371294fa97cc419d64
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x0d97dc33264bfc1c226207428a79b26757fb9dc3
Universal Router 2.1.1 | 0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7
Universal Router 2.1.2 | 0xa6CE4F10d83dBdDAc17E68e1837ca9cE6a1b596e
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

MegaETH: 4326
TABLE:
Contract | Address
PoolManager | 0xacb7e78fa05d562e0a5d3089ec896d57d057d38e
PositionDescriptor | 0xa9fdbb9d3dce2e1cfb91c4af1b8cf4ed62c0041a
PositionManager | 0x9ae0921e981aaa7308f176f8d4f9129b9247c89d
Quoter | 0x94bdc671f0c35f44a1daa53143fd1f868d1623b9
StateView | 0x726f84e1dfb8d375a365e0808282f40d52d3e4e8
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x47837eb80db5908eabba9105626d9b348bea7b02
Universal Router 2.1.2 | 0xAedd1CF4C14e833140A61E9C0d2b73a64795c823
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Tempo: 4217
TABLE:
Contract | Address
PoolManager | 0x33620f62c5b9b2086dd6b62f4a297a9f30347029
PositionDescriptor | 0xc73ed2cba8c347593d1d9120aa0be8ff88c6ff77
PositionManager | 0x3fc79444f8eacc1894775493ff3fa41f1e35ce11
Quoter | 0x20e6487c371a2086f841ef453f85378223df4f4e
StateView | 0x21b954fba3f5ddebe77ef2d47a3100c066908b2a
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0xa2dc7d0266f0cc50b3eeaf36c9bfcecff1beea91
Universal Router 2.1.2 | 0x182a927119D56008d921126764bF884221b10f59
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Robinhood Chain: 4663
TABLE:
Contract | Address
PoolManager | 0x8366a39cc670b4001a1121b8f6a443a643e40951
PositionDescriptor | 0x9639443158e8c5efa35bd45287bf2effd3d8dc06
PositionManager | 0x58daec3116aae6d93017baaea7749052e8a04fa7
Quoter | 0x8dc178efb8111bb0973dd9d722ebeff267c98f94
StateView | 0xf3334192d15450cdd385c8b70e03f9a6bd9e673b
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x8876789976decbfcbbbe364623c63652db8c0904
Universal Router 2.1.2 | 0x204FAca1764B154221e35c0d20aBb3c525710498
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Arc: 5042
TABLE:
Contract | Address
PoolManager | 0x8366a39CC670B4001A1121B8F6A443A643e40951
PositionDescriptor | 0x516b8a945700D6bBfDeDaa6dcFc4586bA60B8707
PositionManager | 0x6049c9a0e26405C0985f9E3685C87d0aE917f82B
Quoter | 0x8Dc178eFB8111BB0973Dd9d722ebeFF267c98F94
StateView | 0xF3334192D15450CdD385c8B70e03f9A6bD9E673b
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x4fcA4a51Ab4F23A7447b3284fBd7D73289A89Fb1
Universal Router 2.1.2 | 0x8702463e73f74d0b6765aBceb314Ef07aCb92650
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

HyperEVM: 999
TABLE:
Contract | Address
PoolManager | 0x12D4Fd9C5DeDd00ab8a0bCe2CF0167bbf94b6B1F
PositionDescriptor | 0xfF0b85caDaC458D5aAcc22755e5107bfE31ED402
PositionManager | 0x0d7Ab5B3db668128Aff6F70C4eBC71D7d4DA9bf9
Quoter | 0x108Bfe38532C98f8Cd8D7Ab49c9dDAa3675a1c5e
StateView | 0x1656326235cb9E34Cb58CaDe53AE30789AB32A1A
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router | 0x9aFe3C497e19501DB228F28CdBdD29bC98F65DBa
Universal Router 2.1.2 | 0xeD270A1Bcdc63cf1356D695e7f40961d4819d6bF
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Elysium: 99901
TABLE:
Contract | Address
PoolManager | 0xE2e105d3F7209A9DA11f83cCf3E7398a753823F1
PositionDescriptor | 0x9f92C5297EB3b39E6804b5e03899bC66B6b77348
PositionManager | 0x1d1C51b9d07fD27d36412A2b66CC23D19Eb3E518
Quoter | 0x379F556c5a748BD7Cc9baF0F7A344094Ac1814f5
StateView | 0x27eD73aE0652fdCf71d6793412A7525f32bE9dfE
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Universal Router 2.2.0 | 0x1B341FDD55d56F8E08409A2C25DDFad93Eb03C1a
Universal Router 2.1.2 | 0xA13f7611115752DEB2B13813BDDE16A5073e4b45
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE"
    > "Testnet Deployments

Unichain Sepolia: 1301
TABLE:
Contract | Address
PoolManager | 0x00b036b58a818b1bc34d502d3fe730db729e62ac
Universal Router | 0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d
Universal Router 2.1.2 | 0xDf38F24fE153761634Be942F9d859f3DBA857E95
PositionManager | 0xf969aee60879c54baaed9f3ed26147db216fd664
StateView | 0xc199f1072a74d4e905aba1a84d9a45e2546b6222
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Quoter | 0x572B9cDBcd8c2b8F3Fe849B9d250F35284455d7f
PoolSwapTest | 0x9140a78c1a137c7ff1c151ec8231272af78a99a4
PoolModifyLiquidityTest | 0x5fa728c0a5cfd51bee4b060773f50554c0c8a7ab
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Sepolia: 11155111
TABLE:
Contract | Address
PoolManager | 0xE03A1074c86CFeDd5C142C4F04F1a1536e203543
Universal Router | 0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b
Universal Router 2.1.1 | 0x7dfd4f31be6814d2906bde155c3e1b146eac1468
Universal Router 2.1.2 | 0x7E4f6c5e954Da5c61B3423D81E2277431Ac043f3
PositionManager | 0x429ba70129df741B2Ca2a85BC3A2a3328e5c09b4
StateView | 0xe1dd9c3fa50edb962e442f60dfbc432e24537e4c
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Quoter | 0x68aFa8b853cAa7a2D40B0F6AEE5C4DbC147C8244
PoolSwapTest | 0x9b6b46e2c869aa39918db7f52f5557fe577b6eee
PoolModifyLiquidityTest | 0x0c478023803a644c94c4ce1c1e7b9a087e411b0a
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Base Sepolia: 84532
TABLE:
Contract | Address
PoolManager | 0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408
Universal Router | 0x492e6456d9528771018deb9e87ef7750ef184104
Universal Router 2.1.2 | 0x8702463e73f74d0b6765aBceb314Ef07aCb92650
PositionManager | 0x4b2c77d209d3405f41a037ec6c77f7f5b8e2ca80
StateView | 0x571291b572ed32ce6751a2cb2486ebee8defb9b4
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Quoter | 0x5e6B8B8AFA7e5CEF6C09dd2A67aBA9FB12C75623
PoolSwapTest | 0x8b5bcc363dde2614281ad875bad385e0a785d3b9
PoolModifyLiquidityTest | 0x37429cd17cb1454c34e7f50b09725202fd533039
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

Arbitrum Sepolia: 421614
TABLE:
Contract | Address
PoolManager | 0xFB3e0C6F74eB1a21CC1Da29aeC80D2Dfe6C9a317
Universal Router | 0xefd1d4bd4cf1e86da286bb4cb1b8bced9c10ba47
PositionManager | 0xAc631556d3d4019C95769033B5E719dD77124BAc
StateView | 0x9d467fa9062b6e9b1a46e26007ad82db116c67cb
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Quoter | 0x421A00F1d80D41a8904Ba6079A92A848696f331E
PoolSwapTest | 0xf3a39c86dbd13c45365e57fb90fe413371f65af8
PoolModifyLiquidityTest | 0x9a8ca723f5dccb7926d00b71dec55c2fea1f50f7
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

interop-alpha-0: 420120000
TABLE:
Contract | Address
PoolManager | 0x9131B9084E6017Be19c6a0ef23f73dbB1Bf41f96
Universal Router | 0x4a5C956e6626c552c9e830beFDDf8F5e02bBf60a
PositionManager | 0x4498FE0b1DF6B476453440664A16E269B7587D0F
StateView | 0xF3c2E547e8da2052E2fC997ee94d54FbE59a6375
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Quoter | 0x7C594D9B533ac43D3595dd4117549111Ec48F8B2
PositionDescriptor | 0x0ebb8526647744204cda2edb3f6bded2ec56403f
TransparentUpgradeableProxy | 0x73162af50bf62750ff1b28c926e092b55022324d
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE

interop-alpha-1: 420120001
TABLE:
Contract | Address
PoolManager | 0x9131B9084E6017Be19c6a0ef23f73dbB1Bf41f96
Universal Router | 0x4a5C956e6626c552c9e830beFDDf8F5e02bBf60a
PositionManager | 0x4498FE0b1DF6B476453440664A16E269B7587D0F
StateView | 0xF3c2E547e8da2052E2fC997ee94d54FbE59a6375
ReservesLens | 0x0000001b173C3bbF3984D417d8614E3eed34865B
Quoter | 0x7C594D9B533ac43D3595dd4117549111Ec48F8B2
PositionDescriptor | 0x0ebb8526647744204cda2edb3f6bded2ec56403f
TransparentUpgradeableProxy | 0x73162af50bf62750ff1b28c926e092b55022324d
Permit2 | 0x000000000022D473030F116dDEE9F6B43aC78BA3
END TABLE"
[2] https://dev.reactive.network/reactive-contracts — Reactive Contracts | Reactive Network
    > "Verify On Deployment
Overview
A reactive contract is an ordinary Solidity contract with one extra ability: it can subscribe to events on any chain Reactive Network monitors. When a matching log appears, the system contract calls react(), where the contract can update its state, request a callback on another chain, or change its own subscriptions. Contracts on the receiving end of a callback are covered in Callback Contracts.
Inheritance
AbstractReactive is the base you inherit, and IReactive is needed for the /// @inheritdoc IReactive tag, though not for LogRecord, which inheritance already provides. ISystemContract is needed only when you name the callback configuration struct, but a contract that observes events without ever acting on them is the exception, so expect to request callbacks and import it from the start.
// SPDX-License-Identifier: UNLICENSED pragma solidity ^0.8.29; import { ISystemContract } from "@reactive/src/interfaces/ISystemContract.sol"; import { IReactive } from "@reactive/src/interfaces/IReactive.sol"; import { AbstractReactive } from "@reactive/src/base/AbstractReactive.sol"; contract MyReactive is AbstractReactive { uint256 private immutable _originChainId; address private immutable _originContract; uint256 private immutable _topic0; // `payable` so the contract can be funded at deployment. constructor(uint256 originChainId_, address originContract_, uint256 topic0_) payable { _originChainId = originChainId_; _originContract = originContract_; _topic0 = topic0_; SYSTEM.subscribe( originChainId_, originContract_, topic0_, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE ); } /// @inheritdoc IReactive function react(LogRecord memory log_) external onlySystem { // Your logic here. } }
That compiles, deploys, and starts receiving events. Three requirements are doing the work:
Inherit AbstractReactive . It supplies SYSTEM, REACTIVE_IGNORE, and onlySystem, and brings AbstractPayer with it.
Inherit AbstractReactive . It supplies SYSTEM, REACTIVE_IGNORE, and onlySystem, and brings AbstractPayer with it.
Implement react() with onlySystem. IReactive leaves it abstract, so the contract won’t compile without it. The modifier checks msg.sender against the service provider, which for a reactive contract is SYSTEM at 0x8888888888888888888888888888888888888888, and reverts with NotAuthorized for anyone else. Without it, a caller can hand your contract a fabricated log record.
Implement react() with onlySystem. IReactive leaves it abstract, so the contract won’t compile without it. The modifier checks msg.sender against the service provider, which for a reactive contract is SYSTEM at 0x8888888888888888888888888888888888888888, and reverts with NotAuthorized for anyone else. Without it, a caller can hand your contract a fabricated log record.
Keep the contract funded. Reactive transactions cost gas and the contract pays for them. A payable constructor lets you fund at deployment, which is the simplest route, but it isn’t required: receive() is inherited as payable, so a contract can be topped up afterwards, and depositTo() credits it without its cooperation. What matters is that funds are there before the first event arrives. Economy covers reserves, charges, and debt."
    > "Subscriptions
A subscription tells Reactive which logs should reach your contract. Each one is a set of criteria passed to SYSTEM.subscribe(), and both methods take the same six arguments:
function subscribe( uint256 chainId_, address contract_, uint256 topic0_, uint256 topic1_, uint256 topic2_, uint256 topic3_ ) external; function unsubscribe( uint256 chainId_, address contract_, uint256 topic0_, uint256 topic1_, uint256 topic2_, uint256 topic3_ ) external;
Each criterion narrows or widens independently. topic0 is normally the event signature hash, with topics 1-3 holding indexed parameters, and any position can be left open:
TABLE:
Criterion | Wildcard | Matches
chainId_ | 0 | Any chain
contract_ | address(0) | Any contract on the specified chain
topic0_ to topic3_ | REACTIVE_IGNORE | Any value in that position
END TABLE
Combining them gives you the usual shapes:
TABLE:
Subscription | chainId_ | contract_ | topic0_
Every event from one contract | specific | specific | REACTIVE_IGNORE
One event type across a chain | specific | address(0) | specific
One event from one contract | specific | specific | specific
END TABLE
Criteria Limit
At least one criterion has to be specific. Subscribing to every event on every contract on every chain isn’t allowed.
Limits Worth Knowing
Equality only. Criteria match exact values. There are no ranges, comparisons, or bitwise filters.
One criteria set per subscription. There’s no way to express OR within a single subscription. Call subscribe() once per combination you want, which is also how a contract watches several contracts or several event types at once.
Duplicates are allowed but pointless. Two identical subscriptions behave as one, and you pay gas for both calls.
Subscriptions live in the node, not in contract storage. You can’t read your own back on-chain, so track them yourself if your logic depends on knowing them.
Changing Subscriptions At Runtime
Subscribing isn’t limited to the constructor. A contract can widen, narrow, or drop what it watches at any point, including from inside react(). Wrapping both calls in internal helpers keeps the six criteria in one place, which matters because unsubscribe() removes a subscription matching all six arguments exactly. Any drift between the two calls leaves the subscription in place and fails silently."
    > "Reacting To Events
Every subscription a contract holds arrives at the same react(), carrying our normalized form of an EVM log:
struct LogRecord { uint256 chainId; address contractAddress; uint256 topic0; uint256 topic1; uint256 topic2; uint256 topic3; bytes data; uint256 blockNumber; uint256 opCode; uint256 blockHash; uint256 txHash; uint256 logIndex; }
Three fields need explaining. data holds the ABI-encoded non-indexed parameters, and nothing else. opCode is how many topics the original log had, so a LOG3 arrives with opCode of 3. And blockHash and txHash are uint256 rather than bytes32, so cast them if you’re comparing against values from elsewhere.
There are always four topic fields, and positions the original log didn’t use are zero. Since data’s layout depends on which parameters were indexed, check opCode before decoding. With more than one subscription, route on topic0 first:
/// @inheritdoc IReactive function react(LogRecord memory log_) external onlySystem { if (log_.topic0 == _topic0 && log_.opCode == 3) { uint256 amount = abi.decode(log_.data, ( uint256 )); // Handle the event. } else if (log_.topic0 == CRON100_TOPIC_0) { // Run scheduled work. } }
An ERC-20 Transfer(address indexed from, address indexed to, uint256 value) is the familiar case: three topics, both addresses already in the record, and only the amount left in data. The same event with unindexed parameters would arrive as a LOG1 with all three values packed into data, which is why the count is worth checking. Where several non-indexed parameters are in play, decode them as a tuple in declaration order.
Logs that don’t match should fall through and cost nothing extra. Reverting as a filter is a mistake: the system contract catches it, emits ReactiveContractReverted, and still bills you for the gas burned.
Logs that don’t match should fall through and cost nothing extra. Reverting as a filter is a mistake: the system contract catches it, emits ReactiveContractReverted, and still bills you for the gas burned.
A zero in a topic position doesn’t prove the log had fewer topics, since a topic can legitimately be zero. An ERC-20 mint emits Transfer with from as address(0). opCode is the reliable count.
A zero in a topic position doesn’t prove the log had fewer topics, since a topic can legitimately be zero. An ERC-20 mint emits Transfer with from as address(0). opCode is the reliable count.
react() can do anything an ordinary function can, including subscribing, unsubscribing, and requesting callbacks. It’s a normal transaction on Reactive Network, not a restricted callback context.
react() can do anything an ordinary function can, including subscribing, unsubscribing, and requesting callbacks. It’s a normal transaction on Reactive Network, not a restricted callback context.
Where react() sits in the wider flow, from the debt check that precedes it to the charge that follows, is laid out in Economy.
Where react() sits in the wider flow, from the debt check that precedes it to the charge that follows, is laid out in Economy.
Requesting Callbacks
Reacting to an event only changes state on Reactive Network. To act on another chain, ask the system contract to post a callback. This is what ISystemContract is imported for, since naming the configuration struct writes that identifier into your own file.
enum CallbackVersion { V_1_0 } function requestCallback(CallbackVersion version_, bytes memory config_) external; function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config_) external; struct CallbackConfiguration_V_1_0 { uint256 chainId; // destination network address recipient; // target contract on the destination chain uint64 gasLimit; // execution gas limit bytes payload; // ABI-encoded function call }
Reach for requestCallbackV_1_0(), which takes the struct directly with no manual encoding or version flag. requestCallback() is the generic entry point for choosing a version at runtime, taking configuration ABI-encoded to match it, and reverting with InvalidCallbackVersion on anything it doesn’t recognize. Both share one code path, since the typed wrapper encodes your struct and calls the generic method with CallbackVersion.V_1_0. That’s the only version today; future callback types each get their own, with a matching typed wrapper.
Reserve the first argument of your payload
Reactive Network replaces the first 160 bits of the payload with the address of the reactive contract that requested the callback, so the destination can authenticate the sender. Your payload has to declare an address there and pass address(0) as a placeholder, whatever you name it in Solidity. Forgetting it is the most common way to break a callback.
uint64 private constant CALLBACK_GAS_LIMIT = 1000000; function _requestCallback(uint256 chainId_, address recipient_, uint256 value_) internal { bytes memory payload = abi.encodeWithSignature( "myCallback(address,uint256)", address(0), value_ ); SYSTEM.requestCallbackV_1_0(ISystemContract.CallbackConfiguration_V_1_0({ chainId: chainId_, recipient: recipient_, gasLimit: CALLBACK_GAS_LIMIT, payload: payload })); }
Requesting a callback doesn’t require an incoming event. It’s an ordinary call on SYSTEM, so a plain external method can do it too, though most requests come from inside react().
Requesting a callback doesn’t require an incoming event. It’s an ordinary call on SYSTEM, so a plain external method can do it too, though most requests come from inside react().
Callbacks are billed to the recipient on the destination chain, in that chain’s native currency, not to the reactive contract that requested them. A recipient in debt receives nothing, and a failed callback still costs it. See Callback Contracts.
Callbacks are billed to the recipient on the destination chain, in that chain’s native currency, not to the reactive contract that requested them. A recipient in debt receives nothing, and a failed callback still costs it. See Callback Contracts.
Set gasLimit to cover the destination call. The proxy reserves overhead for charging on top of it, and a limit that’s too tight surfaces as a CallbackFailure event rather than a revert you can catch.
Set gasLimit to cover the destination call. The proxy reserves overhead for charging on top of it, and a limit that’s too tight surfaces as a CallbackFailure event rather than a revert you can catch.
The recipient’s address has to be known before you can call it, while the recipient usually needs your contract’s address to authenticate the callback. Deploy the reactive contract first, then the recipient with that address, then set the recipient on the reactive contract through an owner-only setter.
The recipient’s address has to be known before you can call it, while the recipient usually needs your contract’s address to authenticate the callback. Deploy the reactive contract first, then the recipient with that address, then set the recipient on the reactive contract through an owner-only setter.
Emitting a Callback event still works for contracts that already rely on it, but it’s deprecated.
Emitting a Callback event still works for contracts that already rely on it, but it’s deprecated.
Either method causes the system contract to emit CallbackRequest, which the network picks up to submit the destination transaction. Its three indexed fields are the destination chain, the requesting reactive contract, and the recipient, which makes it cheap for explorers and off-chain infrastructure to filter:
event CallbackRequest( uint256 indexed chainId, address indexed sender, address indexed recipient, CallbackVersion version, bytes configuration );"
[3] https://dev.reactive.network/origins-and-destinations — Origins & Destinations | Reactive Network
    > "Reactive contracts can listen to event logs on one chain and trigger actions on another. To describe that flow, we use two roles:
Origin: the chain where events happen and event logs are read from (the event source).
Destination: the chain where Reactive Network delivers a callback transaction (the chain where state changes occur).
Origins and destinations don’t have to be the same. A single reactive contract can subscribe to events from multiple origin chains, and it can send callbacks to one or more destination chains. Your Solidity logic can also choose the destination conditionally.
Callback Proxy Address
Callbacks are delivered by Reactive Signer, which posts transactions to destination chains. These transactions pass through a callback proxy contract, which makes them verifiable and safe for destination-side contracts.
A destination contract can validate a callback by checking that msg.sender is the relevant callback proxy and the original sender from Reactive Network is Reactive Signer.
Mainnet Chains
Origin/Destination
Origin is the chain where events originate (and are read from). Destination is the chain where callbacks are delivered in response to those events. Mainnets and testnets must not be mixed: if the origin is a mainnet, the destination must also be a mainnet.
TABLE:
Chain | Origin / Destination | Chain ID | Callback Proxy | RPC
Arbitrum | ✅ | 42161 | 0xaee8d2deBaB5bE353bfec167C58a549923892e11 | Chainlist
Avalanche | ✅ | 43114 | 0x8bdfC7e564B90b31c49Cf1079d4c44400F4e14B4 | Chainlist
Base | ✅ | 8453 | 0xCc780DdE33f56f55dE778D42c930959374a4a068 | Chainlist
BSC | ✅ | 56 | 0xfc41eE9d3A836b41399BEcce83b06B3e5650f3BB | Chainlist
Ethereum | ✅ | 1 | 0xFCE1F192F489c988392aBC16E91e359d540d94Fe | Chainlist
HyperEVM | ✅ | 999 | 0x754120EC7a6eF81E4c5c835AA603C63Da64693E6 | Chainlist
Reactive | ✅ | 1597 | 0x8888888888888888888888888888888888888888 | https://mainnet-rpc.rnk.dev/
Robinhood | ✅ | 4663 | 0x476F44b11F5C942c58f4c8E3d0300E5710743585 | Chainlist
Unichain | ✅ | 130 | 0x754120EC7a6eF81E4c5c835AA603C63Da64693E6 | Chainlist
END TABLE
Testnet Chains
Origin/Destination
Origin is the chain where events originate (and are read from). Destination is the chain where callbacks are delivered in response to those events. Mainnets and testnets must not be mixed: if the origin is a testnet, the destination must also be a testnet.
TABLE:
Chain | Origin / Destination | Chain ID | Callback Proxy | RPC
Base Sepolia | ✅ | 84532 | 0x476F44b11F5C942c58f4c8E3d0300E5710743585 | Chainlist
Ethereum Sepolia | ✅ | 11155111 | 0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4 | Chainlist
Reactive Lasna | ✅ | 5318007 | 0x8888888888888888888888888888888888888888 | https://lasna-rpc.rnk.dev/
Unichain Sepolia | ✅ | 1301 | 0x775c9B990ADe401060B78D0e98684eEf8d2466C1 | Chainlist"
[4] https://dev.reactive.network/callback-contracts — Callback Contracts | Reactive Network
    > "A callback contract lives on a destination chain and receives calls triggered by a reactive contract. When a reactive contract requests a callback, Reactive Network submits a transaction on the destination chain through a callback proxy, and that proxy calls your contract. From your contract’s side, nothing exotic happens: it’s an ordinary function call from an ordinary address. There’s no react(), no subscription, and no LogRecord. What a callback contract needs is a way to prove the call is authentic, and funds to pay for it.
Inheritance
AbstractCallback is the base, and IPayable is needed only as the type of the constructor’s proxy argument.
// SPDX-License-Identifier: UNLICENSED pragma solidity ^0.8.29; import { IPayable } from "@reactive/src/interfaces/IPayable.sol"; import { AbstractCallback } from "@reactive/src/base/AbstractCallback.sol"; contract MyCallback is AbstractCallback { event Handled(address indexed reactive_, uint256 value_); // `payable` so the contract can be funded at deployment. constructor(IPayable callbackProxy_, address callbackSender_) payable AbstractCallback(callbackProxy_, callbackSender_) { } function myCallback(address reactive_, uint256 value_) external onlyServiceProvider onlyCallbackSender(reactive_) { emit Handled(reactive_, value_); } }
Three requirements are doing the work:
Inherit AbstractCallback with two constructor arguments. callbackProxy_ is the callback proxy on the chosen chain, which becomes the contract’s service provider for payment. callbackSender_ is the reactive contract you’re authorizing. Both are stored immutably, so neither can be changed after deployment.
Inherit AbstractCallback with two constructor arguments. callbackProxy_ is the callback proxy on the chosen chain, which becomes the contract’s service provider for payment. callbackSender_ is the reactive contract you’re authorizing. Both are stored immutably, so neither can be changed after deployment.
Declare the first parameter as an address and guard the method twice. The proxy overwrites the first 160 bits of the payload with the address of the reactive contract that requested the callback, so the first argument is always that address regardless of what you name it.
Declare the first parameter as an address and guard the method twice. The proxy overwrites the first 160 bits of the payload with the address of the reactive contract that requested the callback, so the first argument is always that address regardless of what you name it.
Keep the contract funded. The proxy charges the recipient for callback execution, in this chain’s native token. A payable constructor lets you fund at deployment, but it isn’t required: receive() is inherited as payable, and depositTo() on the proxy credits the contract without its cooperation.
Keep the contract funded. The proxy charges the recipient for callback execution, in this chain’s native token. A payable constructor lets you fund at deployment, but it isn’t required: receive() is inherited as payable, and depositTo() on the proxy credits the contract without its cooperation.
A contract can’t be both reactive and callback. AbstractPayer holds a single immutable _SERVICE_PROVIDER, and AbstractReactive hardcodes it to SYSTEM while AbstractCallback sets it to the proxy, so inheriting both gives the same base constructor arguments twice and won’t compile. A reactive contract that wants to call itself has to check msg.sender and the injected address by hand."
    > "Authorizing Callbacks
The two modifiers answer two different questions, and one is not a substitute for the other.
onlyServiceProvider asks whether the caller is the callback proxy. Without it, anyone can call myCallback() directly and pass whatever address they like as the first argument, defeating the second check entirely.
onlyServiceProvider asks whether the caller is the callback proxy. Without it, anyone can call myCallback() directly and pass whatever address they like as the first argument, defeating the second check entirely.
onlyCallbackSender(reactive_) asks whether the injected address is the reactive contract you authorized. Without it, any reactive contract on the network can drive your callback through the legitimate proxy.
onlyCallbackSender(reactive_) asks whether the injected address is the reactive contract you authorized. Without it, any reactive contract on the network can drive your callback through the legitimate proxy.
Together they establish that the call came through the network and originated from the contract you trust. Use both, always.
The first argument’s name is yours; only its type and position matter. Pass it straight to onlyCallbackSender and use it as the sender’s identity if you need it.
The first argument’s name is yours; only its type and position matter. Pass it straight to onlyCallbackSender and use it as the sender’s identity if you need it.
Inheriting AbstractCallback isn’t strictly required. Any contract with a matching function signature will receive the call, but then it has no authentication and no way to pay, so it will accept forged calls and accrue debt it can’t settle.
Inheriting AbstractCallback isn’t strictly required. Any contract with a matching function signature will receive the call, but then it has no authentication and no way to pay, so it will accept forged calls and accrue debt it can’t settle.
The proxy checks that the target address has code before calling, reverting with NotAContract otherwise. A callback aimed at an address holding no contract never reaches the call stage, and isn’t charged.
The proxy checks that the target address has code before calling, reverting with NotAContract otherwise. A callback aimed at an address holding no contract never reaches the call stage, and isn’t charged.
Paying For Callbacks
Callbacks are billed to the recipient, not to the reactive contract that requested them. The request happens on Reactive Network, but the charge lands here, in this chain’s native token: ETH on Ethereum, BNB on BNB Chain, and so on, never REACT.
A contract in debt receives nothing. The proxy reverts with InDebt before it attempts delivery, so callbacks stop arriving until the debt clears. Charges draw on reserves first, and AbstractPayer settles any shortfall automatically through pay(), so this only bites a contract that has run out of both. Economy covers funding routes, the fee formula, and the cast commands for reading balances, reserves, and debt.
Two things about callback billing that have no equivalent on the reactive side:
A failed callback still costs you. The proxy charges after the call regardless of the outcome, so a reverting callback method burns gas, emits CallbackFailure, and bills you for the attempt.
A failed callback still costs you. The proxy charges after the call regardless of the outcome, so a reverting callback method burns gas, emits CallbackFailure, and bills you for the attempt.
Not all the requested gas reaches you. The proxy withholds gas for its own accounting and for settling payment if you owe anything, and forwards only the remainder. A gasLimit too low to cover that overhead fails with InsufficientGas before your method runs; one that clears the overhead but not your method’s needs lets your method revert and surfaces as CallbackFailure. Both are set on the reactive side, so a recipient that keeps failing may need the requester to raise the limit rather than more funding.
Not all the requested gas reaches you. The proxy withholds gas for its own accounting and for settling payment if you owe anything, and forwards only the remainder. A gasLimit too low to cover that overhead fails with InsufficientGas before your method runs; one that clears the overhead but not your method’s needs lets your method revert and surfaces as CallbackFailure. Both are set on the reactive side, so a recipient that keeps failing may need the requester to raise the limit rather than more funding.
_coverDebt() is internal, so expose it yourself if an outside call should be able to settle:
_coverDebt() is internal, so expose it yourself if an outside call should be able to settle:
/// @notice Settles outstanding debt from this contract's own balance. function coverDebt() external { _coverDebt(); }
Deployment Order
Your callback contract needs the reactive contract’s address at construction, and the reactive contract needs yours before it can name a recipient. Since _CALLBACK_SENDER is immutable, the cycle has to break on the reactive side:
Deploy the reactive contract.
Deploy the callback contract, passing the callback proxy address and the reactive contract’s address.
Set the recipient on the reactive contract through an owner-only setter.
Fund both. The reactive contract pays for reactive transactions in REACT; the callback contract pays for callbacks in the destination chain’s native currency.
Getting callbackSender_ wrong is unrecoverable. There’s no setter, so a mismatched address means redeploying."
[5] https://dev.reactive.network/economy — Economy & System Interactions | Reactive Network
    > "Payment works the same way on both sides of the network. On Reactive, the system contract charges reactive contracts for executing react(). On a destination chain, the callback proxy charges callback contracts for delivering callbacks. Both inherit the same accounting logic, so the concepts and method names below apply to either side. Contracts must stay funded on both sides to remain active.
Balances
Three separate numbers govern whether a contract can execute:
TABLE:
Value | Held by | Meaning
Balance | The contract itself | Funds the contract can spend
Reserves | System contract or callback proxy | Pre-paid credit for fees
Debt | System contract or callback proxy | Fees owed but not yet paid
END TABLE
Charges consume reserves before debt accrues, and deposits clear debt before adding reserves, so a contract never holds both at once. Its balance is separate from both: a direct transfer raises the balance without creating reserves or settling debt.
Any Debt Blocks Execution
Execution stops whenever debt is greater than zero, not merely when a contract is underfunded. The system contract won’t call react() and the callback proxy won’t deliver a callback while any amount remains outstanding.
System Contract Interactions
Every reactive transaction runs through the system contract’s trigger() method, and the ordering of its six steps explains most of the behaviour described on this page.
The debt check comes first, before any gas is spent, which is why an indebted contract goes quiet rather than failing loudly. And the charge comes after execution, calculated from gas actually consumed, which is why a reverting react() is still billed: the system contract catches the revert, logs it, and proceeds to step 5 regardless.
The kickback in step 6 goes to tx.origin, the validator that posted the transaction. Fees don’t accumulate in the system contract; they pay whoever did the work of delivering the notification.
Fee Model
Reactive transactions and callbacks share one pricing formula. The fee is charged in the same transaction as the execution it pays for, and goes to that transaction’s originator: the validator that posted the reactive transaction or delivered the callback.
Where:
pbasep_{base}pbase​ — the greater of tx.gasprice and block.basefee
CCC — pricing coefficient, read from _gasPriceCoeffPer1000 and divided by 1000
gusedg_{used}gused​ — gas consumed during execution
KKK — fixed gas surcharge, read from _extraGas
On Reactive, the system contract initializes the coefficient to 1000, the surcharge to 100,000 gas, and the payment gas budget to 50,000. The owner can change all three, so query them rather than rely on the defaults:
cast call $SYSTEM_CONTRACT_ADDR "_gasPriceCoeffPer1000()" --rpc-url $REACTIVE_RPC | cast to-dec
cast call $SYSTEM_CONTRACT_ADDR "_extraGas()" --rpc-url $REACTIVE_RPC | cast to-dec
cast call $SYSTEM_CONTRACT_ADDR "_maxChargeGas()" --rpc-url $REACTIVE_RPC | cast to-dec
Each callback proxy is configured at deployment and has no defaults, so values vary by destination chain and must be read from the proxy itself:
cast call $CALLBACK_PROXY_ADDR "_gasPriceCoeffPer1000()" --rpc-url $DESTINATION_RPC | cast to-dec
cast call $CALLBACK_PROXY_ADDR "_extraGas()" --rpc-url $DESTINATION_RPC | cast to-dec
cast call $CALLBACK_PROXY_ADDR "_maxChargeGas()" --rpc-url $DESTINATION_RPC | cast to-dec
_maxChargeGas doesn’t enter the fee itself; it caps the gas available for settling payment, covered under Gas Limits.
Failed Execution Is Still Charged
A reverting react() is caught, logged as a ReactiveContractReverted event, and charged in full. A failing callback is logged as a CallbackFailure event and charged in full. Neither is refunded, so a contract that reverts on every notification will still exhaust its funds. The sole exception is a callback addressed to an account holding no code, which is rejected before any charge applies.
Gas Limits
Reactive Transaction Gas Cap
The maximum gas limit for reactive transactions is 900,000 units.
Callback Gas Limit
Reactive Network enforces a minimum callback gas limit of 100,000 gas. Callback requests below this threshold are ignored, as this minimum ensures sufficient gas for internal audits and computations required to process the callback.
Not All Requested Gas Reaches the Target
Before invoking a callback recipient, the callback proxy sets aside gas for its own accounting once the call returns (_extraGas) and for settling payment if the contract owes anything (_maxChargeGas). Only the remainder is forwarded, so size gas limits with both deductions in mind. Delivery fails with InsufficientGas if too little is left to cover them."
    > "Funds can go to one of two places. depositTo() credits reserves held by the system contract, which are spent automatically before any debt accrues. A transfer to the contract raises the contract’s own balance, which the contract hands over when charged. Reserves can only ever be spent on fees, while a balance stays under the contract’s control.
Deposit to Reserves via the System Contract
depositTo() credits any contract from the caller’s own funds. It settles outstanding debt first, then adds the remainder to reserves. The caller pays the transaction fee.
cast send --rpc-url $REACTIVE_RPC --private-key $REACTIVE_PRIVATE_KEY $SYSTEM_CONTRACT_ADDR "depositTo(address)" $REACTIVE_CONTRACT_ADDR --value 1ether
This requires no cooperation from the target contract, so it is also the way to revive a third-party contract that has stalled in debt.
Always Specify the Target Contract
Sending REACT directly to the system contract credits the sender’s own address, not any contract. An externally owned account funding a contract this way credits an address that will never execute anything. Always pass the target through depositTo().
Direct Transfers & coverDebt()
Transfer REACT to the contract at any time:
cast send $REACTIVE_CONTRACT_ADDR --rpc-url $REACTIVE_RPC --private-key $REACTIVE_PRIVATE_KEY --value 1ether
Funding at deployment works too, but only if the reactive contract declares a payable constructor. The base contracts don’t, so --value on deployment reverts otherwise.
A balance sitting in the contract settles nothing on its own. The contract has to hand it to the system contract, and there are two ways that happens.
When a fee is charged and reserves are empty, the system contract calls pay() on the contract, asking for its entire outstanding debt. AbstractPayer implements this, and reactive contracts inherit it through AbstractReactive . The standard implementation verifies the caller, checks the balance, and transfers the amount owed. Settlement happens inside the same transaction as the charge, so the contract never goes inactive.
Gas Budget for pay()
The call to pay() is capped at _maxChargeGas. If a custom implementation exceeds that budget or the contract lacks funds, the call fails, a PaymentFailure event is emitted, and the debt remains outstanding. Keep custom payment logic minimal.
Otherwise, settlement has to be triggered by hand. AbstractPayer implements the logic as an internal _coverDebt() and leaves the decision to expose it to the contract author. To make it publicly callable, add the function to the reactive contract and make it external:
/// @notice Settles outstanding debt from this contract's own balance. function coverDebt() external { _coverDebt(); }
Add onlyOwner or any other access control if the operation should be restricted. A public version is useful for contracts serving third parties, since anyone can then fund the contract and restart it. Omitting the wrapper entirely is a valid choice.
Where the wrapper exists, settle like so:
cast send --rpc-url $REACTIVE_RPC --private-key $REACTIVE_PRIVATE_KEY $REACTIVE_CONTRACT_ADDR "coverDebt()"
Funds Sent to an Indebted Contract Can Be Stranded
A direct transfer neither settles debt nor creates reserves. If the contract exposes no way to pay the system contract from its balance, those funds can’t be applied to the debt by anyone, and the contract stays inactive. Use depositTo() when unsure whether a contract exposes coverDebt().
Reactive Contract Status
Reactive contract status is available on Reactscan .
active — contract executes normally
inactive — outstanding debt must be settled
Status follows debt automatically. When a contract’s debt rises from zero, a BlacklistContract event is emitted and the network stops serving it. When a deposit or payment returns the debt to zero, a WhitelistContract event is emitted and service resumes. A contract that settles through pay() in the same transaction as the charge is never blacklisted at all.
Funding Callback Contracts
The same two routes apply against the callback proxy, and AbstractCallback inherits AbstractPayer , so pay() and _coverDebt() behave exactly as described above. A callback contract in debt stops receiving callbacks until it’s cleared.
Callback Payment
Callback contracts are funded in the destination chain’s native token, ETH on Ethereum, BNB on BNB Chain, and so on, not in REACT.
Deposit through the callback proxy:
cast send --rpc-url $DESTINATION_RPC --private-key $DESTINATION_PRIVATE_KEY $CALLBACK_PROXY_ADDR "depositTo(address)" $CALLBACK_CONTRACT_ADDR --value 0.1ether
Or fund the contract directly and settle, if it exposes a coverDebt() wrapper:
cast send $CALLBACK_CONTRACT_ADDR --rpc-url $DESTINATION_RPC --private-key $DESTINATION_PRIVATE_KEY --value 0.1ether
cast send --rpc-url $DESTINATION_RPC --private-key $DESTINATION_PRIVATE_KEY $CALLBACK_CONTRACT_ADDR "coverDebt()"
Querying Balances
The same three reads apply on both sides of the network: use the system contract over REACTIVE_RPC for reactive contracts, and the callback proxy over DESTINATION_RPC for callback contracts.
Balance
Retrieve the balance of a reactive contract on Reactive:
cast balance $REACTIVE_CONTRACT_ADDR --rpc-url $REACTIVE_RPC
Retrieve the balance of a callback contract on a destination chain:
cast balance $CALLBACK_CONTRACT_ADDR --rpc-url $DESTINATION_RPC
Debt
Query the debt recorded by the system contract on Reactive:
cast call $SYSTEM_CONTRACT_ADDR "debt(address)" $REACTIVE_CONTRACT_ADDR --rpc-url $REACTIVE_RPC | cast to-dec
Query the debt recorded by the callback proxy on a destination chain:
cast call $CALLBACK_PROXY_ADDR "debt(address)" $CALLBACK_CONTRACT_ADDR --rpc-url $DESTINATION_RPC | cast to-dec
Aliases
debts(address) returns the same value and is kept for compatibility with earlier tooling. New integrations should use debt(address), which is part of the IPayable interface.
Reserves
Retrieve reserves held by the system contract on Reactive:
cast call $SYSTEM_CONTRACT_ADDR "reserves(address)" $REACTIVE_CONTRACT_ADDR --rpc-url $REACTIVE_RPC | cast to-dec
Retrieve reserves held by the callback proxy on a destination chain:
cast call $CALLBACK_PROXY_ADDR "reserves(address)" $CALLBACK_CONTRACT_ADDR --rpc-url $DESTINATION_RPC | cast to-dec
Service Provider
Unlike the reads above, this one is called on the payer itself and confirms which contract it owes fees to.
On Reactive:
cast call $REACTIVE_CONTRACT_ADDR "_SERVICE_PROVIDER()" --rpc-url $REACTIVE_RPC
On a destination chain:
cast call $CALLBACK_CONTRACT_ADDR "_SERVICE_PROVIDER()" --rpc-url $DESTINATION_RPC
This returns the system contract for reactive contracts and the callback proxy for callback contracts.
Inspecting Callbacks
The system contract records every callback posted to a destination chain, indexed by the hash of the reactive transaction that requested it. Because a single reactive transaction can request several callbacks, the call returns an array:
cast call $SYSTEM_CONTRACT_ADDR "getCallbacks(uint256)((uint256,address,uint256,uint256,uint256,bytes)[])" $REACTIVE_TX_HASH --rpc-url $REACTIVE_RPC
Each record carries the block number, the requesting reactive contract, the callback’s index within the transaction, the destination chain ID, the destination transaction hash, and any error data returned by the destination contract. err is empty when the callback succeeded.
Validators write these records after delivery, so an empty array means no callback has been recorded yet rather than that one failed."
[6] https://dev.reactive.network — Getting Started | Reactive Network
    > "Overview
Reactive Network is an EVM automation layer built around reactive contracts, event-driven smart contracts for cross-chain, on-chain automation. It runs on CometBFT consensus, providing instant finality and roughly 1-second block times while maintaining full EVM compatibility.
Reactive contracts subscribe to event logs across EVM chains and execute Solidity logic automatically when matching events occur. Instead of relying on users or off-chain bots to trigger transactions, they decide autonomously when to send cross-chain callback transactions, providing on-chain if-this-then-that automation for smart contracts.
This makes it possible to build workflows such as automated stop-loss and take-profit orders, liquidation protection, portfolio rebalancing, and yield optimization across chains.
Reactive Legacy vs. Reactive Omni
What changes when moving a reactive contract from legacy Reactive Network to Omni. Contracts already deployed on legacy continue to work exactly as they did, with no changes required. The code changes below apply only when writing new reactive contracts.
Code Changes
Drop the vm modifier. Reactive Network no longer runs RVMs, so every transaction executes in a single network and contracts no longer carry dual state. A reactive contract is now an ordinary smart contract that receives reactive transactions from the system contract and subscribes through it. There is no RVM-side component to initialize and no callbacks routed from RVM back to the network.
constructor(/* ... */) payable { callback = _callback; - if (!vm) { - service.subscribe(originChainId, _contract, _topic_0, - REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE); - } + SYSTEM.subscribe(block.chainid, address(this), PING_TOPIC_0, + REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE); }
Reactive transactions now arrive from the system contract, which lets your contract confirm it’s been called by the authorized entity rather than a random caller.
-function react(LogRecord calldata log) external vmOnly { +function react(LogRecord memory log_) external onlySystem {
Callbacks now go through the system contract instead of being emitted as events.
-bytes memory payload = abi.encodeWithSignature("callback(address)", address(0)); -emit Callback(destinationChainId, callback, GAS_LIMIT, payload); +bytes memory payload = abi.encodeWithSignature("pong(address,address)", address(0), msg.sender); +SYSTEM.requestCallbackV_1_0(ISystemContract.CallbackConfiguration_V_1_0({ + chainId: SEPOLIA_CHAIN_ID, + recipient: _counterparty, + gasLimit: 1000000, + payload: payload +}));
The system contract exposes the new callback interface:
+enum CallbackVersion { V_1_0 } +struct CallbackConfiguration_V_1_0 { uint256 chainId; address recipient; uint64 gasLimit; bytes payload; } +function requestCallback(CallbackVersion version_, bytes memory config_) external; +function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config_) external;
The system contract moved to a new address:
-ISystemContract internal constant SERVICE_ADDR = ISystemContract(payable(0x0000000000000000000000000000000000fffFfF)); +ISystemContract internal constant SYSTEM = ISystemContract(payable(0x8888888888888888888888888888888888888888));
Tooling
The custom RPC methods for emulating RVM execution and inspecting traces are gone, and you no longer need them. Reactive Network behaves like any other EVM chain:
Foundry cast and comparable tools work out of the box.
Reactscan shows the same transaction and block views as a standard EVM explorer, with no separate RVM views to reconcile. Blockscout works as well.
Precompiles and Opcodes
All RC-specific precompiles have been removed. From an opcode perspective Reactive Network is a standard EVM chain. The only remaining precompiles are internal to the system contracts, and you will not encounter them in normal development.
Consensus and Finality
The consensus layer moved from Geth+Prism to CometBFT. This is not a new chain: all balances, deployed contracts, and storage carry over. For developers:
Instant block finality. No reorgs on Reactive Network.
Block times around 1s, down from roughly 7s."
[7] https://dev.reactive.network/reactive-mainnet — Reactive Mainnet / Lasna Testnet | Reactive Network
    > "Reactive Mainnet is the production network for reactive contracts. Lasna Testnet provides a testing environment for development and experimentation before mainnet deployment.
System Contract
Reactive Mainnet and Lasna Testnet share the same system contract address: 0x8888888888888888888888888888888888888888
Reactive Mainnet
Network parameters:
Network Name: Reactive Mainnet
RPC URL: https://mainnet-rpc.rnk.dev/
Chain ID: 1597
Currency Symbol: REACT
Block Explorer: https://reactscan.net/
Lasna Testnet
Network parameters:
Network Name: Reactive Lasna
RPC URL: https://lasna-rpc.rnk.dev/
Chain ID: 5318007
Currency Symbol: lREACT
Block Explorer: https://lasna.reactscan.net/
Get Testnet REACT
Reactive Faucet
To obtain testnet lREACT, send Sepolia ETH to one of the faucet contracts:
Ethereum Sepolia: 0x9b9BB25f1A81078C544C829c5EB7822d747Cf434
Base Sepolia: 0x2afaFD298b23b62760711756088F75B7409f5967
Exchange rate: 1 ETH → 100 lREACT.
Transfers can be made using MetaMask or any Ethereum-compatible wallet.
Don’t send more than 5 ETH per transaction.
Maximum sent: 5 ETH
Maximum received: 500 lREACT
Amounts above 5 ETH are lost and will not generate additional lREACT.
Terminal Request
You can request lREACT by calling request(address) on a faucet contract:
cast send 0x9b9BB25f1A81078C544C829c5EB7822d747Cf434 --rpc-url $ETHEREUM_SEPOLIA_RPC --private-key $ETHEREUM_SEPOLIA_PRIVATE_KEY "request(address)" $WALLET_ADDR --value 0.1ether
cast send 0x2afaFD298b23b62760711756088F75B7409f5967 --rpc-url $BASE_SEPOLIA_RPC --private-key $BASE_SEPOLIA_PRIVATE_KEY "request(address)" $WALLET_ADDR --value 0.1ether"
[8] https://github.com/Reactive-Network/reactive-lib-omni — GitHub - Reactive-Network/reactive-lib-omni · GitHub
    > "Reactive-Network
reactive-lib-omni
Repository navigation
Code
Issues
Pull requests
Actions
Projects
Security and quality
Insights
NotificationsYou must be signed in to change notification settings
Fork0 (0)
Star0 (0)You must be signed in to star a repository
About
Resources
Stars
Watchers
Forks
Latest commit
History
Folders and files
TABLE:
Name | Name | Last commit message | Last commit date
lib | lib |  | 
src | src |  | 
.gitignore | .gitignore |  | 
.gitmodules | .gitmodules |  | 
README.md | README.md |  | 
foundry.lock | foundry.lock |  | 
foundry.toml | foundry.toml |  | 
View all files"
[9] https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/master/src/base/AbstractReactive.sol — https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/master/src/base/AbstractReactive.sol
    > "abstract contract AbstractReactive is AbstractPayer, IReactive {
    /// @notice Address of the system contract in the reactive network.
    ISystemContract internal constant SYSTEM = ISystemContract(payable(0x8888888888888888888888888888888888888888));

    /// @notice Predefined wildcard topic value for event subscriptions.
    uint256 internal constant REACTIVE_IGNORE = 0xa65f96fc951c35ead38878e0f0b7a3c744a6f5ccc1476b313353ce31712313ad;

    constructor() AbstractPayer(SYSTEM) {
    }

    /// @notice A modifier for guarding methods that should only be called by the system contract (e.g., `react()`).
    modifier onlySystem() {
        _onlyServiceProvider();
        _;
    }"
[10] https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/master/src/base/AbstractCallback.sol — https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/master/src/base/AbstractCallback.sol
    > "abstract contract AbstractCallback is AbstractPayer {
    /// @notice Indicates that the callback sender is not authorized to perform the requested action.
    /// @param sender_ Address of the callback sender.
    /// @param expectedSender_ Expected callback sender.
    error CallbackNotAuthorized(address sender_, address expectedSender_);

    /// @notice Address of the reactive contract allowed to send callbacks.
    address public immutable _CALLBACK_SENDER;

    /// @param callbackProxy_ Address of the authorized callback proxy.
    /// @param callbackSender_ Address of the reactive contract allowed to send callbacks to this contract.
    constructor(IPayable callbackProxy_, address callbackSender_) AbstractPayer(callbackProxy_) {
        _CALLBACK_SENDER = callbackSender_;
    }

    /// @notice A modifier for guarding callback functions.
    /// @param callbackSender_ Address of the callback sender received from the callback proxy in the callback payload.
    modifier onlyCallbackSender(address callbackSender_) {
        _onlyCallbackSender(callbackSender_);
        _;
    }

    /// @notice The implementation of the `onlyCallbackSender` modifier.
    /// @param callbackSender_ Address of the callback sender received from the callback proxy in the callback payload.
    function _onlyCallbackSender(address callbackSender_) internal view {
        if (callbackSender_ != _CALLBACK_SENDER) {
            revert CallbackNotAuthorized(callbackSender_, _CALLBACK_SENDER);
        }
    }"
[11] https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/master/src/interfaces/ISystemContract.sol — https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/master/src/interfaces/ISystemContract.sol
    > "interface ISystemContract is IPayable, ISubscriptionService {
    /// @title List of supported callback configuration versions.
    enum CallbackVersion { V_1_0 }

    /// @title Callback configuration struct for legacy-style callbacks.
    struct CallbackConfiguration_V_1_0 { // forge-lint: disable-line(pascal-case-struct)
        uint256 chainId;
        address recipient;
        uint64 gasLimit;
        bytes payload;
    }

    /// @notice Requests the posting of a callback to some destination network.
    /// @param version_ Version of the callback configuration used.
    /// @param config_  ABI-encoded callback configration in a format corresponding to the version specified.
    function requestCallback(CallbackVersion version_, bytes memory config_) external;

    /// @notice Requests the posting of a legacy style callback to some destination network.
    /// @param config_  Callback configration in V_1_0 format.
    function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config_) external; // forge-lint: disable-line(mixed-case-function)"
[12] https://blog.reactive.network/reactive-contracts-uniswap-hooks-the-first-wave-from-the-uhi9-hookathon — Reactive Contracts & Uniswap Hooks: The First Wave from the UHI9 Hookathon
    > "Reactive Contracts & Uniswap Hooks: The First Wave from the UHI9 Hookathon
Reactive Network
Plenty of teams came through the UHI9 hookathon, and a good share of them used Reactive Network. The judges did something more useful than count claims: they checked whether each project's reactive contract actually fired a callback on-chain. Six passed that test. This is a look at those six: what they made, and why a hook alone could not get them there.
First, the short version. A Uniswap hook is code that runs at specific moments during a swap. It is quite functional, but it has one hard limit: it only wakes up when someone trades. No swap, no hook. Fine for anything that happens during a trade, and a problem for everything that needs to happen when the pool is quiet.
A reactive contract is the other half of the story. It watches for events, including events on other chains, and when it sees one it cares about, it acts on its own by firing a callback. No human, no off-chain bot, no scheduled job on a server. When a builder says their reactive contract "emitted callbacks", they mean the watch-and-act loop actually ran. That loop is the thread through all six projects below.
EvenFlow: The Problem With Waiting for a Swap
EvenFlow is the cleanest illustration of why any of this matters. When trading turns against liquidity providers (the people who supply the pool's capital, usually shortened to LPs), EvenFlow collects a small surcharge and holds it aside in a reserve. Once the market calms down, that reserve is meant to drip back to the LPs who stayed in range.
Here is the catch the team spotted: the payback needs something to trigger it, and the natural trigger would be a swap. But the whole point is that things have gone quiet. If nobody trades, nothing fires, and the reserve just sits there stranded. Their fix was a reactive cron, a time-based reactive contract that releases the funds cross-chain whether or not anyone shows up to trade. It is a small idea with a big implication, and EvenFlow states it more plainly than anyone else in the cohort: a hook can’t rescue capital during a quiet spell, because it is exactly when a hook is asleep.
Unistrata: Settling the Books With No One at the Desk
Unistrata treats a liquidity pool the way finance treats a bond structure. There is a senior tranche with protected principal and a coupon priced off volatility, sitting on top of a junior tranche that takes the first loss in exchange for more upside. First in line to get paid, versus first to absorb the hit.
At the end of each epoch (a fixed settlement period), someone has to work through that waterfall and decide who gets what. Unistrata does it with a reactive contract and nothing else. No keeper, no bot, and, notably, no external price oracle. The volatility figure that prices the coupon is read straight from the pool's own price movements, the path its ticks actually took. The settlement then fires cross-chain on its own. It is the same lesson as EvenFlow wearing a different suit: the moment that matters is a moment of stillness, and stillness is where reactive contracts do their best work.
TrancheShield: A Risk Dial That Turns Itself
TrancheShield takes the watching loop and points it at the pool's own health. A reactive contract prices the pool's risk continuously and adjusts three levers cross-chain as conditions shift: the swap fee, the level of impermanent-loss coverage (protection against the pool losing value compared to simply holding the two tokens), and whether new deposits are allowed in at all.
What is curious here is the framing. The reactive contract does not live inside the pool; it sits outside it and holds the authority to reconfigure it. When volatility spikes, or reserves start to look thin, or everyone heads for the exit at once, the dial turns without anyone touching it. It is less a trigger and more a control plane, quietly keeping the settings honest while the pool goes about its business.
lambda: Hedging on a Market Your Hook Has Never Visited
lambda tackles a problem LPs know well. Provide liquidity, watch the price move, and you can end up worse off than if you had simply held the two tokens. The field has a name for that drift: loss-versus-rebalancing, or LVR. The usual answer is to hedge on a derivatives market, and the usual trouble is that the market you would hedge on lives somewhere your pool does not.
lambda's positions sit on Unichain, and each one is automatically hedged on Hyperliquid, a separate perpetuals venue (a market for no-expiry futures). A reactive contract is the bridge that lets a hook on one chain act on a market on another, with no off-chain bot in between. The result is an LP position that stays close to delta-neutral (gains on one side roughly cancelling losses on the other) instead of bleeding value on every price swing. This is Reactive doing the one thing a hook fundamentally can’t: reaching past the edge of its own chain.
Maestro: Letting a Contract Run the Pool
Most of these projects use a reactive contract to assist a pool. Maestro hands it the keys.
Here the reactive contract is the pool manager. It subscribes to a live Pyth ETH/USD feed (an on-chain source of the current price) on one chain and fires callbacks to Unichain to keep the pool's liquidity concentrated around the real market price. The right to be that manager is sold through a continuous, self-assessed auction (a Harberger auction, if you want the term), and the rent flows back to LP shareholders block by block. The manager is not a person, and it is not a bot idling on a server. It is a contract that watches a price and acts. Maestro's team makes a fair claim to a first here: a concentrated-liquidity, auction-managed AMM whose manager is fully autonomous and lives across chains.
Veritas: What the Chain has Already Seen
Veritas is the most quietly interesting of the six, because its real subject is trust. A reactive contract on Lasna testnet watches for attestation events (on-chain records vouching that some content is authentic) over on Unichain Sepolia. When a near-duplicate of previously attested content appears on-chain, the contract fires a callback that raises that asset's "dilution score", which in turn feeds into how much fee protection LPs receive on the next swap.
The team's reasoning is the sharpest line to come out of the whole hookathon, and it is worth sitting with. An off-chain oracle has to sign its data, and anything that can be signed can, in principle, be bribed. A dilution floor built from what the chain has already witnessed can’t be pushed below the record, because you can’t ‘un-happen’ an on-chain event. So instead of trusting a signer, Veritas trusts the ledger's memory, and the reactive contract is what turns that memory into a live signal the pool can use.
Common Thread
Line them up and a pattern appears. EvenFlow releases capital during a quiet spell. Unistrata settles when the epoch closes. TrancheShield adjusts when conditions move. lambda hedges on a venue elsewhere. Maestro re-centers when the price drifts. Veritas reacts to what another chain has recorded. Almost every one of them acts at a moment when nothing else is prompting anything to happen, and reaches across chains to do it. That is not a coincidence of theme. It is the shape of the space where a hook runs out of road and a reactive contract keeps going.
Quite a few teams at UHI9 chose Reactive for exactly this kind of job, and these six carried the idea all the way to a callback that fired on-chain. Their repositories are open if you would like to see how they did it. And since this is only the first wave, there are others still working their way toward the same finish line."
[13] https://blog.reactive.network/lambda-keeping-a-hedge-in-sync-across-chains — Lambda: Keeping A Hedge In Sync Across Chains
    > "Lambda: Keeping A Hedge In Sync Across Chains
Reactive Network
Lambda was the fourth of the six projects in our look at the UHI9 hookathon, and it puts a reactive contract to the use Reactive Network is most literally built for: turning an event on one chain into a transaction on another, with no server in between. The full project, contracts and tests included, is open here.
Lambda is a Uniswap v4 hook that tries to cancel the price risk a liquidity provider (an LP, someone who deposits two assets into a pool so others can trade between them) carries. It does that by holding a matching short position on a perpetual futures exchange, and it keeps that short the right size automatically, even though the pool and the exchange live on different chains.
The loss that is also an income stream
An LP slowly loses value to arbitrage. When the price moves, the pool sells the asset that is rising and buys the one that is falling, and traders on the other side pocket the difference. Researchers named and measured this (they call it loss-versus-rebalancing, the precise cousin of "impermanent loss"), and for a volatile pair it is not small.
The idea Lambda is built on is that this loss has a mirror. A short position on a perpetuals exchange collects a recurring fee, called funding, and over time that funding is roughly the same size as the loss the pool suffers, with the opposite sign. Both are paid by the same thing: people wanting exposure to a moving price. So Lambda holds the pool position and a matching short at once. The loss and the income meet in the middle, and the combined position barely cares which way the price goes. That last property has a name: delta-neutral.
The short is deliberately partial, sized at about 0.65 of the position's exposure rather than a full 1.0, because a full hedge is far more likely to get liquidated on a sharp move. Hedging most of the risk gives up little protection for a lot more safety.
The fix lives on another chain
A Uniswap hook only runs when someone trades. Between trades it is blind, and it can’t start anything on its own. Lambda's hook does what it can while a swap is passing through: it recomputes the position's exact exposure (its delta) and, if that has drifted too far from the last hedged level, emits a single event asking for the hedge to be resized.
// Every swap, recompute the live delta; if it has drifted past the band tau, // emit one HedgeRequested carrying a strictly increasing per-pool nonce. if (DeltaMath.shouldRehedge(ps.hedgedDelta, live, ps.tau)) { ps.hedgedDelta = live; uint64 nonce = ++ps.hedgeNonce; emit HedgeRequested(id, nonce, DeltaMath.hedgeSize(live, ps.hedgeRatioWad), live, sqrtPriceX96, block.timestamp); }
But the thing that has to happen next, adjusting a real short, happens on a different chain and a different venue. The usual way to bridge that gap is an off-chain bot: a server watching for the event and signing the hedge transaction. That server is a trusted operator, a point of failure, and something that has to stay online. Lambda removes it. A reactive contract does the bridging instead, entirely on-chain.
What the reactive contract does
The whole loop fits on two chains. On Unichain, the hook follows each swap, tracks the position's exact delta, and when that drifts too far it emits a single `HedgeRequested` event. Over on Reactive's Lasna testnet, `LambdaReactive` is subscribed to that event: it checks if the event is new, then routes a callback back across chains. On testnet that callback lands on a stand-in receiver on Unichain, which re-checks the sender and the nonce and records the hedge at 0.65 of the position's delta. On mainnet, the same callback would drive a real perp instead, which is the honest gap the diagram's "testnet receiver" label is pointing at.
The reactive contract subscribes to the hook's event on the origin chain, and optionally to the network's periodic CRON tick for funding checkpoints:
// Watch the hook's HedgeRequested event over on the origin chain... service.subscribe(originChainId, hook, HEDGE_TOPIC0, ...); // ...and, optionally, the network's periodic CRON tick. if (cronTopic != 0) service.subscribe(block.chainid, address(service), cronTopic, ...);
When the event arrives, `react()` runs. Its job is small and careful: check the event is genuinely newer than the last one it acted on, then ask Reactive to deliver a call to the hedger on the other chain.
function react(LogRecord calldata log) external vmOnly { bytes32 poolId = bytes32(log.topic_1); uint64 nonce = uint64(log.topic_2); if (nonce <= lastNonce[poolId]) { emit HedgeDropped(poolId, nonce, lastNonce[poolId]); return; } lastNonce[poolId] = nonce; // drop replays and out-of-order events // Ask Reactive Network to deliver a call to the hedger on the destination chain. emit Callback(destinationChainId, hedger, callbackGasLimit, abi.encodeWithSignature("applyHedge(address,bytes32,uint64,uint256,uint160)", address(0), poolId, nonce, targetSize, sqrtPriceX96)); }
Emitting that `Callback` is the whole cross-chain step. Reactive Network's relayer picks it up and turns it into a real transaction on the destination chain, filling in the leading zero-address placeholder with the caller's identity as it goes. The reactive contract itself moves no money and trusts nothing in the event beyond what it can verify: it forwards, and it keeps a per-pool nonce so a repeated or stale signal goes nowhere.
Where the callback lands, and who is allowed to send it
The call arrives at a small contract on the destination chain, and that contract is strict about who it listens to. It accepts the call only from Reactive's official callback proxy, and it re-checks the nonce itself rather than trusting the payload it was handed.
function applyHedge(address, bytes32 poolId, uint64 nonce, uint256 targetSize, uint160 sqrtPriceX96) external authorizedSenderOnly // only the official Reactive callback proxy { if (nonce <= lastNonce[poolId]) revert StaleNonce(); // re-check; never trust the payload lastNonce[poolId] = nonce; // ...size and place the short... }
On mainnet that contract is the real hedger on HyperEVM, and the last step is a genuine order placed on Hyperliquid's perpetuals exchange through its on-chain `CoreWriter` system contract. The short is opened or resized to match `0.65 x delta`.
There is an honest wrinkle worth stating plainly. Reactive's testnet does not route callbacks to HyperEVM's testnet, so the live testnet demo can’t place a real perp there. Instead the callback is routed back to Unichain Sepolia, where a stand-in receiver applies the exact same two checks (authorized sender, then nonce) and records the hedge it was asked to make, without sending an order. The perp leg itself is written and tested against real HyperEVM state on a fork, but it is not running live. What is proven live is the part this article is about: the cross-chain automation, firing with no bot."
[14] https://atrium.academy/sponsors — Uniswap Hook Incubator
    > "About the program
About the program
About the program
Atrium Academy received a grant from Uniswap Foundation to build Uniswap Hook Incubator. The program was designed with spirit of a hackathon, curation of an accelerator, and structure of a cohort-based course.
About the program
About the program
About the program
With nearly 500 graduates & 420+ hooks shipped, UHI has become the primary onboarding pathway for v4 builders. Experienced solidity developers learn together in a 6-week immersive bootcamp followed by a 3-week Hookathon that has led to $235,000 in developer prizes and several breakout projects as highlighted below."
    > "2026 hookathon themes
2026 hookathon themes
2026 hookathon themes
Upcoming UHI
UHI8: Asset-Class Specific Liquidity
This theme pushes hook innovation toward bespoke liquidity systems tailored to specific assets, trade sizes, and chains. It matters because it lets Uniswap move from generic pools to specialized markets where liquidity, risk controls, and routing logic are tuned for a given asset class. Over time, those purpose-built markets can become a defensible moat for Uniswap in each vertical.
Top level Full perk Deadline
Sunday December 7, 2025
Cohort Start
Thursday January 15, 2026
Hookathon
Monday March 2, 2026
DEMO DAY
Friday March 27, 2026
Examples of potential hooks built
01
Hook templates optimized for RWAs, stablecoins, or long-tail tokens
02
Chain-localized routing hooks, for example on Base, Optimism, or Arbitrum
03
Hooks for large-cap pairs that handle block-based execution or segmented order flow
04
Stablecoin liquidity managers with dynamic fee and rebalancing logic
05
NFT-like fractionalization of LP positions for retail access
UHI9: Impermanent Loss and Yield Systems
UHI9: Impermanent Loss and Yield Systems
UHI10: Sustainable Liquidity and MEV Protection"
    > "When are the upcoming UHI Hookathons?
For 2026, the Hookathons follow this cadence:
UHI8
Asset-Class Specific Liquidity
ORIENTATIONThursday January 15, 2026
HOOKATHONMonday March 2 to Thursday March 19, 2026
DEMO DAYFriday March 27, 2026
UHI9
Impermanent Loss and Yield Systems
ORIENTATIONThursday April 9, 2026
HOOKATHONMonday May 25 to Thursday
June 11, 2026
DEMO DAYFriday June 19, 2026
UHI10
Sustainable Liquidity and MEV Protection
ORIENTATIONThursday July 2, 2026
HOOKATHONMonday August 17 to Thursday September 3, 2026
DEMO DAYFriday September 11, 2026
UHI11
Active Management and Curation
ORIENTATIONThursday October 1, 2026
HOOKATHONMonday November 16 to Thursday December 3, 2026
DEMO DAYFriday December 11, 2026
When are the upcoming UHI Hookathons?
For 2026, the Hookathons follow this cadence:
UHI8
Asset-Class Specific Liquidity
ORIENTATIONThursday January 15, 2026
HOOKATHONMonday March 2 to Thursday March 19, 2026
DEMO DAYFriday March 27, 2026
UHI9
Impermanent Loss and Yield Systems
ORIENTATIONThursday April 9, 2026
HOOKATHONMonday May 25 to Thursday June 11, 2026
DEMO DAYFriday June 19, 2026
UHI10
Sustainable Liquidity and MEV Protection
ORIENTATIONThursday July 2, 2026
HOOKATHONMonday August 17 to Thursday September 3, 2026
DEMO DAYFriday September 11, 2026
UHI11
Active Management and Curation
ORIENTATIONThursday October 1, 2026
HOOKATHONMonday November 16 to Thursday December 3, 2026
DEMO DAYFriday December 11, 2026"
[15] https://blog.atrium.academy/uniswap-hook-incubator-2025-wrapped — Uniswap Hook Incubator: 2025 Wrapped
    > "Request for Hooks: What to Build in 2026
Building on 2025's momentum, the 2026 Uniswap Hook Incubator Hookathons will focus on four strategic themes designed to drive innovation in areas where Atrium Academy and Uniswap Foundation see the greatest potential for ecosystem growth.
While the core curriculum and cohort lectures for the Uniswap Hook Incubator will remain consistent for all cohorts, each of the four 2026 Hookathons will offer focused Guest Workshops and Office Hours that help drive innovation on the theme, as well as specific prize pools focused on the best idea meeting the theme criteria.Want to plan ahead for the year, here’s a preview of the themes so you can start cooking on ideas:
UHI8 (January- March 2026): Specialized Markets
Focus: Asset-Class Specific Liquidity
The first Hookathon of 2026 challenges builders to create bespoke liquidity systems tailored to specific assets, trade sizes, and chains. Generic AMMs served DeFi well in its early days, but the future belongs to specialized markets optimized for their unique use cases.
Hooks that you could build:
Hook templates optimized for RWAs, stablecoins, or long-tail tokens with custom pricing curves and risk parameters
Hook templates optimized for RWAs, stablecoins, or long-tail tokens with custom pricing curves and risk parameters
Chain-localized routing hooks that optimize execution for Base, Optimism, Arbitrum, or emerging L2s
Chain-localized routing hooks that optimize execution for Base, Optimism, Arbitrum, or emerging L2s
Large-cap pair hooks with block-based execution or segmented order flow to handle institutional-size trades
Large-cap pair hooks with block-based execution or segmented order flow to handle institutional-size trades
Stablecoin liquidity managers with dynamic fee adjustment and automated rebalancing based on peg stability
Stablecoin liquidity managers with dynamic fee adjustment and automated rebalancing based on peg stability
Fractionalized LP position systems that make concentrated liquidity accessible to retail through NFT-like shares
Fractionalized LP position systems that make concentrated liquidity accessible to retail through NFT-like shares
Apply by January 4th to join UHI8 and participate in this Hookathon
UHI9 (April- June 2026): The Yield-Protected AMM
Focus: Impermanent Loss & Yield Systems
This next Hookathon tackles DeFi's longest-standing LP challenge: impermanent loss. With hooks, we can finally build AMMs that protect liquidity providers while unlocking sustainable onchain yield.
Hooks that you could build:
Impermanent loss insurance hooks that offset losses through dynamic rebalancing, premium accrual, or integrated derivatives
Impermanent loss insurance hooks that offset losses through dynamic rebalancing, premium accrual, or integrated derivatives
YieldBasis-style fixed-income systems built entirely on hooks, creating predictable returns for LPs through structured products
YieldBasis-style fixed-income systems built entirely on hooks, creating predictable returns for LPs through structured products
Delta-neutral hooks that automatically hedge LP exposure using per-block micro-rebalancing, options protocols, or external hedging
Delta-neutral hooks that automatically hedge LP exposure using per-block micro-rebalancing, options protocols, or external hedging
Fee-smoothing mechanisms that reinvest or distribute yield over time, creating sustainable revenue streams
Fee-smoothing mechanisms that reinvest or distribute yield over time, creating sustainable revenue streams
Cross-pool hedging routers that match opposing liquidity positions across correlated pairs to neutralize directional risk
Cross-pool hedging routers that match opposing liquidity positions across correlated pairs to neutralize directional risk
Apply by March 22nd to join UHI9 and participate in this Hookathon"
    > "About the Uniswap Hook Incubator
The Uniswap Hook Incubator is a nine-week, cohort-based program run by Atrium Academy and funded by the Uniswap Foundation. It provides experienced Solidity developers with hands-on training in v4 hook development, culminating in a capstone Hookathon where teams compete for prizes. With nearly 500 graduates and 420+ hooks shipped, UHI has become the primary onboarding path for v4 builders. Tuition is fully covered by the Uniswap Foundation."
[16] https://blog.atrium.academy/alumni-newsletter-edition-5 — Alumni Newsletter: Edition #5
    > "Alumni Newsletter: Edition #5
UHI8 Hookathon Winners, Uniswap API Event, CreateOS, and Sharing Your Story
gm gm 😎
UHI8's Hookathon just set a new record — 134 project submissions. A new founder perk landed, Uniswap is hosting an API event exclusively for UHI builders, and we want to hear what you've been shipping.
🏆 UHI8 Hookathon: Our Biggest Yet
134 project submissions is a new record for the Hookathon.
Builders across the Uniswap v4 ecosystem showed up with serious projects, many focused on hooks that increase Asset Class Specific Liquidity. Check out the recording of the demo day event here.
Congratulations to all our prizewinners and to the full UHI8 cohort on graduating! Check out the winning projects:
👉 UHI8 Hookathon Winners for Uniswap Prizes
👉 UHI8 Hookathon Winners for Reactive Network Prizes
👉 UHI8 Hookathon Winners for Unichain Prizes
Whether you took home a prize or not, 134 teams putting hooks into the world is no small thing. Congrats to everyone who made it happen and we hope you’re inspired to keep building."
[17] https://x.com/AtriumAcademy/status/2068004606781862237 — Atrium Academy on X: "UHI9 hookathon results are in!

Congratulations to these devs for winning the @0xReactive prize 👏

• Lambda @hijanhv
• Unistrata: @dadadave80
• Maestro: @Rudra9439
• Veritas: @scientivan" / X
    > "Atrium Academy on X: "UHI9 hookathon results are in! Congratulations to these devs for winning the @0xReactive prize 👏 • Lambda @hijanhv • Unistrata: @dadadave80 • Maestro: @Rudra9439 • Veritas: @scientivan""
[18] https://x.com/AtriumAcademy/status/2037567254955802878 — Atrium Academy on X: "UHI8 hookathon results are in!

Congratulations to these devs for winning the @0xReactive prize 👏

UHI8:
• SwapPilot: @akanimoh__
• VFA Hook

Alumni:
• Unibrain @cryptanu
• PerpHinge: @Big14teru
• Autonomous Liquidity Optimization Hoook: @cnaj_xyz" / X
    > "Atrium Academy on X: "UHI8 hookathon results are in! Congratulations to these devs for winning the @0xReactive prize 👏 UHI8: • SwapPilot: @akanimoh__ • VFA Hook Alumni: • Unibrain @cryptanu • PerpHinge: @Big14teru • Autonomous Liquidity Optimization Hoook: @cnaj_xyz""
[19] https://developers.uniswap.org/docs/unichain/technical-information/network-information — Network Information | Uniswap Developers
    > "Unichain Sepolia Testnet
TABLE:
Chain Name | Unichain Sepolia
Chain ID | 1301
Public RPC URL | https://sepolia.unichain.org (Not for production use)
Currency Symbol | ETH
Block Explorer | https://sepolia.uniscan.xyz/
Sequencer Location | us-east-2 (Ohio)
END TABLE"
[20] https://developers.uniswap.org/docs/unichain/technical-information/evm-equivalence — EVM Equivalence | Uniswap Developers
    > "EVM Equivalence
Understand EVM equivalence on Unichain and how Ethereum tooling works with minimal changes.
Differences Between Unichain and Ethereum Mainnet
As an OP Stack chain, Unichain is EVM-equivalent with minimal changes to standard Ethereum behavior. Read more about OP Stack and Ethereum mainnet differences in the OP Stack docs.
Gas & EIP-1559 Configuration
TABLE:
Parameter | Unichain | OP Mainnet | Ethereum value
Block time in seconds | 1 | 2 | 12
Block gas limit | 60,000,000 | 40,000,000 | 60,000,000
Block gas target | 5,000,000 | 20,000,000 | 30,000,000
EIP-1559 elasticity multiplier | 12 | 2 | 2
EIP-1559 denominator | 250 | 250 | 8
END TABLE
These values can change through network upgrades and chain configuration updates. To read the current values, query the latest block with eth_getBlockByNumber: the block gas limit is in gasLimit, and on OP Stack chains the EIP-1559 denominator and elasticity are encoded in extraData."
[21] https://developers.uniswap.org/docs/unichain/tools/faucets — Faucets | Uniswap Developers
    > "Faucets
Claim testnet ETH and tokens from faucets to fund wallets on Unichain Sepolia.
Superchain
The Superchain Faucet provides testnet ETH for Unichain Sepolia. Check the faucet for the current claim amount and frequency.
Supported networks
Unichain Sepolia Testnet
Circle
Circle offers an easy-to-use Unichain testnet faucet. You can use it to claim Unichain Sepolia testnet USDC for free (one drip per network every hour).
Supported networks
Unichain Sepolia Testnet
QuickNode
QuickNode Faucet offers an easy-to-use multi-chain faucet that supports Unichain testnet. You can use it to claim Unichain Sepolia testnet ETH for free (one drip per network every 12 hours).
Supported networks
Unichain Sepolia Testnet
Thirdweb
thirdweb offers an easy-to-use Unichain testnet faucet. You can use it to claim Unichain Sepolia testnet ETH for free (one drip per network every 24 hours).
Supported networks
Unichain Sepolia Testnet"
[22] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment — Hook Deployment | Uniswap Developers
    > "Hook Miner
Because of encoded addresses, hook developers must mine an address to a their particular pattern.
For local testing, deployCodeTo cheatcode in Foundry can be used to deploy hook contract to any address.
But when deploying hooks to an actual network, address mining is required to find the proper deployment address There is a helper library HookMiner.sol that can be used to mine for correct addresses.
Let's see it in action for a Foundry script. We will make use of the example Points Hook from Building Your First Hook.
First we set up the contract for Foundry script and import the relevant dependencies:
// SPDX-License-Identifier: MIT pragma solidity ^0.8.24; import "forge-std/Script.sol"; import {Hooks} from "v4-core/src/libraries/Hooks.sol"; import {IPoolManager} from "v4-core/src/interfaces/IPoolManager.sol"; import {HookMiner} from "v4-periphery/src/utils/HookMiner.sol"; import {Constants} from "./base/Constants.sol"; import {PointsHook} from "../src/PointsHook.sol"; /// @notice Mines the address and deploys the PointsHook.sol Hook contract contract PointsHookScript is Script, Constants { function setUp() public {} function run() public {
Specify the flags needed to be encoded in the address:
uint160 flags = uint160( Hooks.AFTER_ADD_LIQUIDITY_FLAG | Hooks.AFTER_SWAP_FLAG );
Mine the address by finding a salt that produces a hook address with the desired flags, use the Foundry deterministic deployer when deploying via Foundry script. For most chains, CREATE2_DEPLOYER contract address is 0x4e59b44847b379578588920ca78fbf26c0b4956c.
bytes memory constructorArgs = abi.encode(POOLMANAGER); (address hookAddress, bytes32 salt) = HookMiner.find(CREATE2_DEPLOYER, flags, type(PointsHook).creationCode, constructorArgs);
CREATE2_DEPLOYER
CREATE2_DEPLOYER is the address that will deploy the hook. In forge test, this will be the test contract address(this) or the pranking address.
In forge script, this should be 0x4e59b44847b379578588920cA78FbF26c0B4956C (CREATE2 Deployer Proxy)
Refer to this for more details on deploying contracts with CREATE2: Deploying Contracts with CREATE2
Deploy the hook using CREATE2 with the salt, and compare the deployed address with the address mined:
vm.broadcast(); PointsHook pointsHook = new PointsHook{salt: salt}(IPoolManager(POOLMANAGER)); require(address(pointsHook) == hookAddress, "PointsHookScript: hook address mismatch");"
[23] https://docs.base.org/get-started/connect-to-base — Connect to Base - Base Documentation
    > "Network details for Base Mainnet and Base Sepolia: RPC endpoints, chain IDs, and block explorers.
Network Details
TABLE:
 | Base Mainnet | Base Sepolia (testnet)
RPC endpoint | https://mainnet.base.org | https://sepolia.base.org
Transaction submission | https://mainnet-sequencer.base.org | https://sepolia-sequencer.base.org
Chain ID | 8453 | 84532
Currency | ETH | ETH
Block explorer | basescan.org | sepolia.basescan.org
END TABLE"
[24] https://docs.base.org/get-started/get-funds — Get Funds - Base Documentation
    > "Get Funds
Fund an address on Base: withdraw from a Coinbase account, bridge from another chain, or use a testnet faucet.
Mainnet
From a Coinbase account: withdraw ETH or USDC and select Base as the network. Often the fastest path, no bridge required.
From another chain: see Bridge to Base for routes from Ethereum, Solana, and Bitcoin.
Testnet (Base Sepolia)
Coinbase Developer Platform faucet: up to 0.1 ETH per 24 hours, plus USDC, EURC, and cbBTC. Also available programmatically through the CDP SDK.
thirdweb faucet
Alchemy faucet: requires a free Alchemy account.
QuickNode faucet
Chainstack faucet: requires a Chainstack API key.
ethfaucet.com"
[25] https://docs.base.org/base-chain/specs/upgrades/ecotone/overview — Ecotone - Base Documentation
    > "Ecotone
Overview of the Ecotone hardfork, integrating Ethereum Dencun changes including EIP-4844 blob transactions and EIP-4788 beacon block roots.
Activation Timestamps
TABLE:
Network | Activation timestamp
mainnet | 1710374401 (2024-03-14 00:00:01 UTC)
sepolia | 1708534800 (2024-02-21 17:00:00 UTC)
END TABLE
Execution Layer
Cancun (Execution Layer): EIP-1153: Transient storage opcodes EIP-4844: Shard Blob Transactions Blob transactions are disabled EIP-4788: Beacon block root in the EVM The L1 beacon block root is embedded into L2 The Beacon roots contract deployment is automated EIP-5656: MCOPY - Memory copying instruction EIP-6780: SELFDESTRUCT only in same transaction EIP-7516: BLOBBASEFEE opcode BLOBBASEFEE always pushes 1 onto the stack
Deneb (Consensus Layer): not applicable to L2 EIP-7044: Perpetually Valid Signed Voluntary Exits EIP-7045: Increase Max Attestation Inclusion Slot EIP-7514: Add Max Epoch Churn Limit
Consensus Layer
Blobs Data Availability: support blobs DA the L1 Data-retrieval stage.
Rollup fee update: support blobs DA in L1 Data Fee computation
Auto-upgrading and extension of the L1 Attributes Predeployed Contract (also known as L1Block predeploy)"
[26] https://docs.arbitrum.io/chain-info — Arbitrum chain information
    > "Arbitrum chain information
Public RPC endpoints, chain parameters, faucets, and contract addresses for Arbitrum One, Arbitrum Nova, and Arbitrum Sepolia.
Arbitrum public RPC endpointsCopy Anchor Link
Use these public RPC endpoints to connect to Arbitrum One, Arbitrum Nova, and Arbitrum Sepolia.
Unlike the RPC URLs, the sequencer endpoints support only eth_sendRawTransaction and eth_sendRawTransactionConditional calls.
The Arbitrum public RPC endpoints do not support WebSocket.
The Arbitrum public RPC endpoints do not support IPv6.
TABLE:
Name | RPC URL | Chain ID | Block explorer | Underlying chain | Tech stack | Sequencer feed URL | Sequencer endpoint
Arbitrum One | https://arb1.arbitrum.io/rpc | 42161 | Arbiscan, Blockscout | Ethereum | Nitro (Rollup) | wss://arb1-feed.arbitrum.io/feed | https://arb1-sequencer.arbitrum.io/rpc
Arbitrum Nova | https://nova.arbitrum.io/rpc | 42170 | Blockscout | Ethereum | Nitro (AnyTrust) | wss://nova-feed.arbitrum.io/feed | https://nova-sequencer.arbitrum.io/rpc
Arbitrum Sepolia (Testnet) | https://sepolia-rollup.arbitrum.io/rpc | 421614 | Arbiscan, Blockscout | Sepolia | Nitro (Rollup) | wss://sepolia-rollup.arbitrum.io/feed | https://sepolia-rollup-sequencer.arbitrum.io/rpc
END TABLE"
    > "Monitoring and alertingCopy Anchor Link
A successful eth_sendRawTransaction response means that the sequencer has already put your transaction in an L2 block. The call returns only after the sequencer creates the block, not when it adds the transaction to the queue. Treat this response as the sequencer's soft confirmation: the sequencer has ordered and executed your transaction.
The response does not mean that the transaction is posted in a batch to the parent chain, or final there. If your app needs parent-chain finality, track it separately. For monitoring, alert on submission calls that return errors or take longer than your latency limit. Do not assume a pending-but-unconfirmed state.
Chain parametersCopy Anchor Link
TABLE:
Parameter | Description | Arbitrum One | Arbitrum Nova | Arbitrum Sepolia
Dispute window | Period in which a validator can challenge an assertion before the assertion is confirmed | 45818 blocks (about 6.4 days) | 45818 blocks (about 6.4 days) | 20 blocks (about 4.0 minutes)
Minimum bond amount | Funds that a proposer must bond to propose an assertion on the parent chain | 3600 WETH | 1 WETH | 36 Sepolia WETH
Force-include period | Time after which a delayed message can enter the inbox without the sequencer | 7200 blocks / 24 hours | 7200 blocks / 24 hours | 7200 blocks / 24 hours
Gas target | Gas per second above which the congestion mechanism starts | See child chain gas fees | See child chain gas fees | See child chain gas fees
Gas price floor | Minimum gas price | 0.02 gwei | 0.02 gwei | 0.02 gwei
Block gas limit | Maximum total gas that the transactions in one block can use | 32,000,000 | 32,000,000 | 32,000,000
END TABLE
Current gas targetsCopy Anchor Link
Arbitrum OneCopy Anchor Link
TABLE:
Adjustment window | Gas target (Mgas/s)
9 s | 60
52 s | 41
329 s (~5 min) | 29
2,105 s (~35 min) | 20
13,485 s (~3.7 h) | 14
86,400 s (1 day) | 10
END TABLE
Arbitrum NovaCopy Anchor Link
Arbitrum Nova uses a single gas target of 7,000,000 gas/s (7 Mgas/s) and no adjustment windows.
Arbitrum SepoliaCopy Anchor Link
TABLE:
Adjustment window | Gas target (Mgas/s)
9 s | 60
52 s | 41
329 s (~5 min) | 29
2,105 s (~35 min) | 20
13,485 s (~3.7 h) | 14
86,400 s (1 day) | 10
END TABLE
For more about the gas target, see Gas and fees deep dive.
To configure the gas target for your Arbitrum chain, see Dynamic pricing for Arbitrum chains. To calculate the values, see How to calculate the values for your chain.
Faucet listCopy Anchor Link
TABLE:
Name | Network | Tokens
PK910 PoW Faucet | Sepolia | Ethereum Sepolia
Faucet aggregator | Sepolia | Ethereum Sepolia, Arb Sepolia
Alchemy's faucets | Sepolia | Ethereum Sepolia, Arb Sepolia
ethfaucet.com | Sepolia | Arb Sepolia
END TABLE"
[27] https://docs.arbitrum.io/notices/fusaka-upgrade-notice.md — https://docs.arbitrum.io/notices/fusaka-upgrade-notice.md
    > "## What's included in Fusaka [#whats-included-in-fusaka]

The Fusaka upgrade introduces several breaking changes. Review [EIP-7607](https://eips.ethereum.org/EIPS/eip-7607) for detailed information about the EIPs included in the Fusaka hard fork.

## Important dates [#important-dates]

The following dates are relevant for Arbitrum chain operators.

| Date                          | Network upgrade                                                             | Affected audience                                                                                 |
| ----------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `Nov 20th 2025, 17:00:00 UTC` | Arbitrum Sepolia upgrade to ArbOS 50                                        | Node operators for Arbitrum Sepolia                                                               |
| `Dec 1st 2025, 17:00:00 UTC`  | Arbitrum Sepolia upgrade to [ArbOS 51](/run-a-node/arbos-releases/arbos51)  | Node operators for Arbitrum Sepolia                                                               |
| `Jan 8th, 2026, 17:00:00 UTC` | Arbitrum One/Nova upgrade to [ArbOS 51](/run-a-node/arbos-releases/arbos51) | Node operators for Arbitrum One/Nova                                                              |
| `Oct 14th 2025, 07:36:00 UTC` | Ethereum Sepolia Fusaka hard fork                                           | Node operators for Arbitrum chains settling on Ethereum Sepolia (Arbitrum L2s, Arbitrum Sepolia)  |
| `Dec 3rd 2025, 21:49:11 UTC`  | Ethereum Mainnet Fusaka hard fork                                           | Node operators for Arbitrum chains settling on Ethereum Mainnet (Arbitrum L2s, Arbitrum One/Nova) |"
[28] https://ethereum.org/developers/docs/networks — Networks | ethereum.org
    > "Networks
Ethereum networks are groups of connected computers that communicate using the Ethereum protocol. There is only one Ethereum Mainnet, but independent networks conforming to the same protocol rules can be created for testing and development purposes. There are many independent "networks" that conform to the protocol without interacting with each other. You can even start one locally on your own computer for testing your smart contracts and web3 apps.
Your Ethereum account will work across the different networks, but your account balance and transaction history won't carry over from the main Ethereum network. For testing purposes, it's useful to know which networks are available and how to get testnet ETH to play around with. In general, for security considerations, it's not recommended to reuse mainnet accounts on testnets or vice versa.
Prerequisites
You should understand the basics of Ethereum before reading up on the different networks, as the test networks will give you a cheap, safe version of Ethereum to play around with.
Public networks
Public networks are accessible to anyone in the world with an internet connection. Anyone can read or create transactions on a public blockchain and validate the transactions being executed. The consensus among peers decides on the inclusion of transactions and the state of the network.
Ethereum Mainnet
Mainnet is the primary public Ethereum production blockchain, where actual-value transactions occur on the distributed ledger.
When people and exchanges discuss ETH prices, they're talking about Mainnet ETH.
Ethereum Testnets
In addition to Mainnet, there are public testnets. These are networks used by protocol developers or smart contract developers to test both protocol upgrades as well as potential smart contracts in a production-like environment before deployment to Mainnet. Think of this as an analog to production versus staging servers.
You should test any contract code you write on a testnet before deploying to Mainnet. Among dapps that integrate with existing smart contracts, most projects have copies deployed to testnets.
Most testnets started by using a permissioned proof-of-authority consensus mechanism. This means a small number of nodes are chosen to validate transactions and create new blocks – staking their identity in the process. Alternatively, some testnets feature an open proof-of-stake consensus mechanism where everyone can test running a validator, just like Ethereum Mainnet.
ETH on testnets is supposed to have no real value; however, there have been markets created for certain types of testnet ETH that have become scarce or hard to obtain. Since you need ETH to actually interact with Ethereum (even on testnets), most people get testnet ETH for free from faucets. Most faucets are webapps where you can input an address which you request ETH to be sent to.
Which Testnet should I use?
The two public testnets that client developers are currently maintaining are Sepolia and Hoodi. Sepolia is a network for contract and application developers to test their applications. The Hoodi network lets protocol developers test network upgrades, and lets stakers test running validators.
Sepolia
Sepolia is the recommended default testnet for application development. The Sepolia network uses a permissioned validator set controlled by client & testing teams.
Website (opens in a new tab)
GitHub (opens in a new tab)
Otterscan (opens in a new tab)
Etherscan (opens in a new tab)
Blockscout (opens in a new tab)
Alchemy Sepolia Faucet (opens in a new tab)
Chain Platform Sepolia Faucet (opens in a new tab)
Chainstack Sepolia Faucet (opens in a new tab)
ethfaucet.com Sepolia Faucet (opens in a new tab)
Google Cloud Web3 Sepolia Faucet (opens in a new tab)
Grabteeth (opens in a new tab)
Infura Sepolia Faucet (opens in a new tab)
OpenFaucet.org Sepolia Faucet (opens in a new tab)
PoW Faucet (opens in a new tab)
QuickNode Sepolia Faucet (opens in a new tab)
Hoodi"
    > "Layer 2 testnets
Layer 2 (L2) is a collective term to describe a specific set of Ethereum scaling solutions. A layer 2 is a separate blockchain that extends Ethereum and inherits the security guarantees of Ethereum. Layer 2 testnets are usually tightly coupled to public Ethereum testnets.
Arbitrum Sepolia
A testnet for Arbitrum (opens in a new tab).
Etherscan (opens in a new tab)
Blockscout (opens in a new tab)
Alchemy Arbitrum Sepolia Faucet (opens in a new tab)
Chainlink Arbitrum Sepolia faucet (opens in a new tab)
ethfaucet.com Arbitrum Sepolia Faucet (opens in a new tab)
OpenFaucet.org Arbitrum Sepolia Faucet (opens in a new tab)
QuickNode Arbitrum Sepolia Faucet (opens in a new tab)"
[29] https://developers.uniswap.org/docs/protocols/v4/guides/hooks/getting-started — Hooks Overview | Uniswap Developers
    > "Finally, since v4 uses transient storage which is only available after Ethereum's cancun hard fork and on Solidity versions >= 0.8.24 - some config must be set in foundry.toml config file.
To do that, add the following lines to foundry.toml:
# foundry.toml solc_version = "0.8.26" evm_version = "cancun" ffi = true
Awesome! Now it's all set to start building the hook! Let’s run a quick test to confirm everything is set up properly."
[30] https://docs.optimism.io/op-stack/protocol/hardforks/ecotone — Optimism Documentation
    > "Ecotone
Hardfork registry entry for the Ecotone network upgrade, which adopted EIP-4844 blobs for data availability.
TABLE:
 | 
Status | Active
Governing spec | specs.optimism.io
Governance approval | proposal
Mainnet activation (superchain default) | Thu, 14 Mar 2024 00:00:01 UTC (1710374401)
Sepolia activation (superchain default) | Wed, 21 Feb 2024 17:00:00 UTC (1708534800)
END TABLE
What changed
Cancun EIPs on L2: EIP-1153 (transient storage), EIP-4844 (with blob transactions disabled on L2), EIP-4788 (L1 beacon block root embedded into L2), EIP-5656 (MCOPY), EIP-6780 (SELFDESTRUCT only in same transaction), and EIP-7516 (BLOBBASEFEE, always pushing 1 on L2).
Consensus layer: blob data availability in the L1 data-retrieval stage and in L1 data fee computation.
Auto-upgrade and extension of the L1Block (L1 attributes) predeploy."
[31] https://docs.arbitrum.io/run-a-node/arbos-releases/arbos20 — ArbOS 20 Atlas
    > "High-level description of ArbOS 20 changesCopy Anchor Link
ArbOS 20 is an upgrade to enable Arbitrum's support for the parent chain Ethereum's Dencun upgrade scheduled for March 2024. As a result, all of the ArbOS specific changes revolve around implementing the majority of the Cancun EIPs on Arbitrum:
Enable Arbitrum chains to batch and post transaction data in the form of Blobs to the parent chain Ethereum, to support EIP-4844. This includes updates to the Sequencer Inbox contract to support posting transactions in the form of blobs, updating Nitro's fraud prover to support proving additional hashes (KZG and SHA256 preimages), and updates to the core Nitro node software to handle parsing data from EIP-4844 blobs.
Addition of the TSTORE and TLOAD EVM opcodes introduced in EIP-1153 offering a cheaper option than storage for data that’s discarded at the end of a transaction.
Addition of the MCOPY EVM opcode introduced in EIP-5656 for cheaper memory copying.
Changes to the SELFDESTRUCT EVM opcode to reflect the behavior on the parent chain Ethereum, as outlined in EIP-6780.
Addition of a batch poster manager role that will have the ability to grant and revoke batch-posting affordances. This role is assigned to the operator of the sequencer to allow the batch poster manager perform key rotations for the batch posters. The DAO will continue to have the ability to revoke the seqauencer role, meaning there is no change to the current system's trust model since the DAO ca update the batch poster manager at any time (along with any batch posters).
Increasing the max block height that a batch can be posted, relative to the current block, to 64 bringing this in line with Ethereum's finality guarantees. The current value of 12 was set prior to the Ethereum merge and could mean that a small parent chain reorg can cause an otherwise valid batch to revert.
Fix Sequencer Inbox bug: when posting a batch, the Sequencer provides the "newMessageCount” value as a parameter; if the Sequencer is malicious, it can provide the max uint256 value which in turn would make subsequent calls to forceInclusion revert with an overflow error. Atlas’s upgrade to the Sequencer inbox includes a change) in which forceInclusion does not modify the message count, fixing this bug. This bug had been disclosed to Arbitrum RaaS providers and to the Arbitrum DAO Security Council.
Special notes on ArbOS 20: Atlas support for EIP-4844Copy Anchor Link
Upgrading to the Atlas ArbOS release will require access to the parent chain's Ethereum beacon chain endpoints to retrieve blob data. For nodes of a chain that come online 18 days after Atlas gets activated on their chain will need access to historical data to sync up to the latest state. If you are not operating your own Ethereum consensus client, please visit this page to view a list of beacon chain RPC providers where you can access blob data.
Applications on Arbitrum will not have to be modified or take any explicit action to get the benefits of using EIP-4844 (i.e., the whole chain opts-in with ArbOS 20 “Atlas”).
ArbOS 20 “Atlas” adds support for Arbitrum chains to send data in a blob storage format to data availability layers, like the parent chain Ethereum, that support the blob transaction type. This includes Arbitrum One and Arbitrum Nova. ArbOS 20 “Atlas” does not add support for Arbitrum chains to receive data in a blob storage format. This means that an L3 Arbitrum chain on top of an Arbitrum L2 will use calldata when posting L3 transaction data to the underlying L2. The child chain (L2) Arbitrum chain will then be able to post data to a parent chain data availability layer like Ethereum using blobs.
There currently aren’t estimates on what the end-user gas savings of using blob data will be. This topic is something being actively worked on and monitored. Without Mainnet data, the estimates for blob gas prices will not be accurate enough to reliably predict the cost reductions that users will experience—and even with Mainnet data, the savings will vary by use case (i.e., no current way to predict the price impacts from all blob gas market participants yet). In general, however, the use of blobs will reduce the cost of using Arbitrum L2s. To learn more about what EIP-4844 will mean for the child chain users, please checkout this blog post on Medium by Offchain Lab's Co-foudner and Chief Scientist Ed Felten."
[32] https://docs.base.org/specifications/transactions/transaction-finality — Transaction Finality - Base Documentation
    > "Transaction Finality
Detailed information about transaction finality on Base.
Finality for Base L2 Transactions
L2 Block Inclusion: ~200ms
Near 0% Probability of a Reorg.
In the history of Base Mainnet, less than 0.00000002% of transactions have ever reorged. The data can be seen here
L1 Batch Inclusion: ~2m
Effectively 0% Probability of a Reorg.
There has never been a reorg of L2 blocks that were batched to Ethereum L1.
A reorg of Ethereum L1 does not require a reorg of the Base L2 chain. The sequencer and validator nodes maintain a configurable lag from the tip of Ethereum, so typical L1 reorgs have no effect. In the event of larger Ethereum reorgs, Base can resubmit batch data on L1 without changing the sequenced L2 blocks.
L1 Batch Finality: ~20m
Effectively 0% Probability of a Reorg.
L2 blocks that have reached L1 batch finality are protected from reorgs the same way Ethereum finalized blocks are. They are in practice impossible to reverse."
[33] https://docs.base.org/specifications/transactions/throughput-and-limits — Throughput and Limits - Base Documentation
    > "Throughput and Limits
Gas limits and throughput-related network parameters on Base.
Current Limits
TABLE:
Limit | Value
Per-transaction gas maximum | 16,777,216 gas (2^24)
Deposit transaction limit | Maximum gas includable in an L1 block (20,000,000 gas)
END TABLE
Block Gas Limit
TABLE:
Network | Gas limit per block | Gas per second at the limit
Base Mainnet | 40,000,000 gas | 200,000,000 gas
Base Sepolia | 120,000,000 gas | 600,000,000 gas
END TABLE
curl -s https://mainnet.base.org \ -X POST -H "Content-Type: application/json" \ -d '{"jsonrpc":"2.0","method":"eth_getBlockByNumber","params":["latest",false],"id":1}' \ | jq -r '.result.gasLimit' | xargs printf "%d\n"
Block Production
TABLE:
Metric | Value
Block time | 200ms
Blocks per second | 5
END TABLE"
[34] https://blog.reactive.network/reactive-network-roadmap — Reactive Network Roadmap: The Automation Layer for the Onchain Economy
    > "Part 2: Where we Must Progress
The specific frictions clustered into three underlying problems. Each points at a structural limitation, and each is what the roadmap below is designed to fix.
The consensus layer doesn't fit the use case. Reactive's core job is sending callbacks to external chains based on events on other chains. That job demands two things above all else: finality (once a triggering transaction is confirmed, it stays confirmed) and speed. Our current Ethereum-style proof-of-stake setup delivers neither as strongly as the market requires. If our network reorganises, a callback we've already sent can end up caused by a transaction that no longer exists on the origin chain. Block times sit at roughly 7 seconds, with more added by relay latency. For cross-chain infrastructure, both of these are the wrong trade-offs.
A closed codebase has hit its ceiling. The most consistent strategic question from builders was some variant of "Can we see the code?" Critical infrastructure on top of a black box is a hard sell on blockchain, especially when the black box is the piece automating your (or your users’) transactions. The closed codebase is also why the developer experience gaps have persisted: local testing, debugging, deployment tooling, faucet flows, gas model docs. Each is fixable. The friction has been fixing them at scale when you're the only team who can touch the code. As one respondent put it: "The technology is ahead of the documentation."
A single-company network can't credibly claim decentralisation. Node operators told us repeatedly they'd run Reactive validators, but not for a network operated by one company. The same logic applies to governance: token holders need a path to real authority, not advisory input into decisions one team ultimately makes. Without that path, long-term credibility has a ceiling.
These problems reinforce each other. Which is why the fixes below have to come together.
Part 3: What we're going to do about it
Opening the Code
Every repository required to run, validate, or build on Reactive Network will be publicly available under a permissive open-source licence (Apache 2.0 or MIT). Full stack, no staged rollout, no "core stays private" caveats. You can't have independent validator teams without readable code. You can't have community governance over a protocol no one can inspect. And you can't fix the documentation cliffs and silent failure modes without letting the developers hitting them see the actual code.
The repositories will live under a GitHub organisation (reactive-network/) with contribution guidelines, tagged issues for newcomers, and funded bounties. We'll also establish a formal path from casual contributor to Core Contributor: people and teams with merge rights and eligibility for ongoing protocol funding.
Moving to CometBFT
This is a tech-stack upgrade, not a new chain. $REACT continues as the gas token with no action required for holders. Reactive remains fully EVM-compatible: same Solidity contracts, same tooling, same developer experience. What changes is the consensus layer underneath.
CometBFT, the consensus engine behind most Cosmos-ecosystem blockchains, gives us three things which make it the most suitable for our mission:
Instant finality. Once a block is confirmed, it's confirmed. No reorganisations, no rollbacks.
Faster blocks. From ~7 seconds today to approximately 1 second. Reducing blocktime by ~85%.
Architectural flexibility. Cleaner integration points to embed Reactive's event-listening logic closer to consensus.
Crucially, this isn't a new chain starting from zero. It's a continuation of the existing network with all its state (every account balance, every deployed contract, every piece of storage) carried over intact. No new token. No swap. No claim process. The transition will be announced well in advance, rehearsed on testnet with real production data, independently audited, with a verification period and rollback plan. We're designing the shift so that no callbacks are lost and all pending outcomes reach their destination chains throughout the swap."
    > "Validators and Safeguards
The new chain launches with 7–15 genesis validators. The Foundation operates one or two, explicitly not a majority; the rest are established ecosystem operators selected for reliability, geographic distribution, and willingness to participate in governance. The set expands over three to six months as the network demonstrates stability.
Early governance can be fragile, so a few time-limited guardrails are in place: Foundation veto authority on governance proposals for the first 18 months (each veto publicly justified), critical parameters locked for the first year, and Foundation-only upgrade proposals for the first 12 months. All sunset automatically. Large treasury disbursements require community approval from day one.
The Roadmap and Phased Timeline
Months 1–2: Preparation. Codebase audit. Foundation setup begins. Transition tooling underway.
Months 2–4: Public repositories go live.
Months 3–5: Foundation operational. Treasury funded. Grants committee active.
Months 5–7: Full transition rehearsals on testnet. External audit.
Months 6–8: CometBFT testnet live with genesis validators.
Months 7–9: Grants programme relaunch, weighted toward protocol development.
Months 9–12: Mainnet cutover.
Months 11–14: Dual-track governance activated on-chain.
Months 14–18: Delegation layer introduced.
Months 18–24: Foundation veto sunsets. Full community governance operational.
Conclusion
The thread running through all of this is a shift from trust Reactive to trust the protocol. Open code anyone can inspect. A consensus mechanism that provides the guarantees cross-chain infrastructure demands. Governance structures that give the community real authority, phased in at a pace that prioritises getting it right over getting it fast.
The sequencing is firm; the dates are estimates. The community should hold us to the outcomes, not the timeline."
[35] https://blog.reactive.network/quillaudits-completes-security-review-of-the-reactive-bridge — QuillAudits Completes Security Review of the Reactive Bridge
    > "QuillAudits Completes Security Review of the Reactive Bridge
To ensure a secure PRQ → REACT migration, Reactive Network partnered with QuillAudits for a full audit of its bridge contracts. All high and medium-severity issues were addressed before mainnet launch, reinforcing our commitment to safe, reliable cross-chain infrastructure.
Reactive Network
As the Reactive Network continues its transition from PRQ to REACT, one thing remains at the center of everything we do—security.
With thousands of users bridging tokens across Ethereum and BNB Smart Chain into the Reactive Network, it’s crucial to make sure every component of that process is safe, predictable, and resilient. To ensure this, we engaged QuillAudits, one of the industry’s most trusted smart contract audit firms, to review our bridge infrastructure in depth.
We’re happy to share that the Reactive Bridge contracts have been successfully audited, and key issues identified during the process have been addressed and resolved prior to mainnet launch.
What Was Audited?
The audit focused on the core components that power the PRQ → REACT token migration and broader cross-chain functionality:
ReactiveBridge.sol
Bridge.sol
AbstractBridgehead.sol
BridgeLib.sol
AbstractFeeCalculator.sol
AbstractDispenser.sol
These contracts collectively handle cross-chain communication, fee processing, event validation, and message delivery across chains. In simple terms, they make the bridge work securely behind the scenes.
The code reviewed was from the public GitHub repository under the dec24-prerelease branch, and the audit was performed on both Ethereum and BSC deployments.
What Did QuillAudits Find?
The audit team identified a total of 5 issues across different severity levels:
2 High Severity (Resolved)
2 Medium Severity (1 Resolved, 1 Acknowledged with design clarification)
1 Low Severity (Acknowledged)
Some of the critical fixes included:
Correcting event subscriptions to ensure failed transactions don’t go unnoticed.
Preventing a potential Denial of Service caused by incorrect message status transitions.
Adding bounds to fee configurations, ensuring users aren’t exposed to extreme transaction costs.
The full audit report is available for transparency here.
Why This Matters for PRQ → REACT Migration
Token bridges are notoriously vulnerable if not implemented properly—misconfigured contracts can lead to frozen assets or even permanent loss of funds.
By conducting this audit before enabling user access to the Reactive Bridge, we’ve taken a major step in safeguarding your assets. Whether you're swapping tokens through the Token Portal or preparing to stake REACT, you can do so with greater confidence.
What’s Next?
Security isn’t a checkbox—it’s a continuous process. While this audit addressed vulnerabilities at launch, we remain committed to:
Ongoing monitoring of bridge operations
Community bug bounties in future phases
Future third-party audits for new components
As the Reactive Network ecosystem evolves, audits like this are part of how we build trust and stability—from token migration to smart contract execution and beyond."
[36] https://blog.reactive.network/reactive-mainnet-migration-complete — Reactive Mainnet: Migration Complete
    > "Reactive Mainnet: Migration Complete
Reactive Network
Migration is complete. Reactive Mainnet is now running on the Omni fork.
What's Different
Mainnet gets the same upgrade Lasna got on October 7th. The biggest change is that the RVM is gone. Reactive contracts now deploy once, to a single environment, as standard Solidity targeting version 0.8.29, and dual deployment is a thing of the past. Standard tooling works out of the box too: Hardhat, Foundry, and Remix all work without workarounds, and most of the custom RPC methods have been dropped.
Subscriptions keep the same signature, and a new system contract now handles them. Old-style callbacks still work, and new contracts can call a system contract method instead of emitting a raw event. Existing deployments keep working as before, since we support legacy functionality. Callback delivery, destination revert handling, and the gas model are unchanged too.
Blocks now arrive roughly every second instead of about every 7, and finality is instant: once a block is validated, it's permanent. Mainnet also opens Reactive Delegation, which replaces staking seasons.
Season 10 Rewards
Reactive Staking Season 10, the last season, closed with the migration. Rewards are not distributed automatically, so claim yours:
Open the Reactive Token Portal and connect your REACT wallet.
Select the // WITHDRAW tab.
Pick Season 10 and the two-week pool.
Hit Withdraw All and confirm in your wallet.
About Reactive Network
Reactive Network is an EVM automation layer built around reactive contracts, event-driven smart contracts for cross-chain execution. It runs on CometBFT consensus, providing deterministic finality with roughly one-second block times while maintaining full EVM compatibility. Reactive contracts subscribe to event logs across EVM chains and execute Solidity logic automatically when matching events occur, issuing cross-chain callback transactions when their conditions are met."
[37] https://arxiv.org/abs/2609.20010 — [2609.20010] XIR: A Framework for Interoperability across Cross-Chain Protocols Based on a Verifiable Intermediate Representation
    > "Computer Science > Cryptography and Security
Title:XChainWatcher: Monitoring and Identifying Attacks in Cross-Chain Bridges
TABLE:
Comments: | 14 pages, 8 figures
Subjects: | Cryptography and Security (cs.CR); Distributed, Parallel, and Cluster Computing (cs.DC)
Cite as: | arXiv:2410.02029 [cs.CR]
 | (or arXiv:2410.02029v3 [cs.CR] for this version)
 | https://doi.org/10.48550/arXiv.2410.02029 Focus to learn more arXiv-issued DOI via DataCite"
[38] https://arxiv.org/abs/2609.12197 — [2609.12197] Opening the Strategic Pandora Box: Conditional Transaction Mechanisms
    > "Computer Science > Cryptography and Security
Title:Count of Monte Crypto: Accounting-based Defenses for Cross-Chain Bridges
TABLE:
Comments: | Currently under submission
Subjects: | Cryptography and Security (cs.CR)
Cite as: | arXiv:2410.01107 [cs.CR]
 | (or arXiv:2410.01107v3 [cs.CR] for this version)
 | https://doi.org/10.48550/arXiv.2410.01107 Focus to learn more arXiv-issued DOI via DataCite"
[39] https://arxiv.org/abs/2410.02029 — [2410.02029] XChainWatcher: Monitoring and Identifying Attacks in Cross-Chain Bridges
    > "Computer Science > Computer Science and Game Theory
Title:Opening the Strategic Pandora Box: Conditional Transaction Mechanisms
TABLE:
Subjects: | Computer Science and Game Theory (cs.GT)
Cite as: | arXiv:2609.12197 [cs.GT]
 | (or arXiv:2609.12197v1 [cs.GT] for this version)
 | https://doi.org/10.48550/arXiv.2609.12197 Focus to learn more arXiv-issued DOI via DataCite"
[40] https://arxiv.org/abs/2410.01107 — [2410.01107] Count of Monte Crypto: Accounting-based Defenses for Cross-Chain Bridges
    > "Computer Science > Cryptography and Security
Title:XIR: A Framework for Interoperability across Cross-Chain Protocols Based on a Verifiable Intermediate Representation
TABLE:
Comments: | Submitted to Blockchain: Research and Applications
Subjects: | Cryptography and Security (cs.CR); Distributed, Parallel, and Cluster Computing (cs.DC)
Cite as: | arXiv:2609.20010 [cs.CR]
 | (or arXiv:2609.20010v5 [cs.CR] for this version)
 | https://doi.org/10.48550/arXiv.2609.20010 Focus to learn more arXiv-issued DOI via DataCite"
[41] https://arxiv.org/pdf/2609.20010 — arXiv PDF 2609.20010
    > "XChainWatcher: Identifying Anomalies in Cross-Chain Bridges
                                                       André Augusto                                   Rafael Belchior                                                                                                                                                        Jonas Pfannschmidt
                                            INESC-ID & IST, University of Lisbon                  INESC-ID & Blockdaemon                                                                                                                                                                                 Blockdaemon
                                                     Lisbon, Portugal                                 Dublin, Ireland                                                                                                                                                                                    Dublin, Ireland

                                                                            André Vasconcelos                                                     Miguel Correia
                                                                   INESC-ID & IST, University of Lisbon           INESC-ID & IST, University of Lisbon
                                                                            Lisbon, Portugal                               Lisbon, Portugal

                                        Abstract                                                                                    10000                                                                    Attack Transaction                                                            Attack Discovered




                                                                                                                   Function Calls
                                                                                                                                     1000
                                        Cross-chain bridges are a type of middleware for blockchain in-                              100




arXiv:2410.02029v3 [cs.CR] 8 Sep 2025
                                        teroperability that supports the transfer of assets and data across                           10                      withdrawals
                                        blockchains. However, several of these bridges have vulnerabilities                            1
                                                                                                                                                              deposits

                                        that have caused 3.2 billion dollars in losses since May 2021. Some
                                                                                                                                            2022−03−13   2022−03−14   2022−03−15   2022−03−16   2022−03−17   2022−03−18   2022−03−19   2022−03−20   2022−03−21   2022−03−22   2022−03−23   2022−03−24   2022−03−25   2022−03−26   2022−03−27   2022−03−28   2022−03−29   2022−03−30   2022−03−31   2022−04−01   2022−04−02   2022−04−03   2022−04−04   2022−04−05   2022−04−06   2022−04−07   2022−04−08   2022−04−09
                                        studies have revealed the existence of these vulnerabilities, but there
                                        is little quantitative research available and there are no safeguard
                                                                                                                                                                                                                                                                                                                 Date
                                        mechanisms to protect bridges from such attacks. Furthermore, no
                                        studies are available on the practices of cross-chain bridges that can
                                                                                                                   Figure 1: Number of function calls to withdraw and deposit
                                        cause financial losses. We propose XChainWatcher (Cross-Chain
                                                                                                                   funds into/from the Ronin blockchain through the Ronin
                                        Watcher), a modular and extensible logic-driven anomaly detector
                                                                                                                   bridge. The attack was only discovered six days later, causing
                                        for cross-chain bridges. It operates in three main phases: (1) decod-
                                                                                                                   deposit calls to drop to zero. Each data point represents the
                                        ing events and transactions from multiple blockchains, (2) building
                                                                                                                   total function calls in periods of 6 hours.
                                        logic relations from the extracted data, and (3) evaluating these
                                        relations against a set of detection rules. Using XChainWatcher, we
                                        analyze data from two previously attacked bridges: the Ronin and
                                        Nomad bridges. XChainWatcher was able to successfully identify             scalability while inheriting its security (e.g., [10, 30, 42, 49]). In con-"
    > "same address (0x098b...2f96) on March 23, 2022, 13:29 (0xc28f...d0b7)                can issue transactions to intermediary protocols (such as bridge
and 13:31 (0xed2c...9b08), transferring a total of $565.64M. These                   aggregators [66]) that make internal transaction calls to bridge
two transactions are those identified in the industry as pertaining                  contracts. When contract events are not emitted (e.g., due to a bug
to the Ronin bridge hack. When comparing the results, no false                       in a contract or even a malicious upgrade in a multi-transaction
negatives were found.                                                                attack), our tool detects this behavior as abnormal because a state
                                                                                     change will be missing in the cross-chain flow (cf. Section 2.2).
    Finding 8. XChainWatcher successfully identified malicious transactions in the      Future Work. Future work is threefold: (1) extend analysis
    Nomad and Ronin bridges. The Nomad analysis overcame previous analyses by        periods to identify further anomalies, such as salami slicing at-
    uncovering 9 additional attacker EOAs not reported by security firms and 136
    more transactions than the largest existing public dataset of the Nomad hack.    tacks [17], (2) support additional bridges, (3) using the clean and
                                                                                     labeled dataset to train anomaly detection models to perform large
                                                                                     scale analyses of cross-chain data.
6     Discussion and Future Work
We present the discussion and limitations of our work.
   Rule modeling. Modeling cross-chain rules requires explor-                        7    Related Work
ing the semantics of a bridge protocol, its data model, and associ-                  Despite the extensive research corpus on interoperability [15, 16,
ated token contracts. While bridges can be categorized into several                  70], there is little related work available on monitoring and pro-
classes of models – in this paper, we analyzed bridges that connect                  tecting interoperability solutions. The concept of a cross-chain
Ethereum to sidechains. Specific rule modeling may change slightly                   model was introduced in Hephaestus [14], a theoretical cross-chain
depending on the particular instantiation. This paper does not aim                   model generator, highlighting the importance of defining cross-
to propose a universal cross-chain model applicable to all proto-                    chain rules to identify misbehavior. XScope [71] uses three static
cols. Instead, we empirically demonstrate that logic-driven analysis                 rules to detect three types of attacks (signature-based detection)
is effective for the detection of unknown anomalies on bridges.                      on cross-chain bridges, specifically targeting smaller chains with
Our work establishes the first baseline for future security analy-                   limited datasets. XScope’s detection capabilities are limited to three
ses on cross-chain bridges. Rules are created based on the current                   specific anomalies, and it focuses exclusively on token deposits (not
behavior of the protocol. If event signatures are changed, XChain-                   covering the withdrawal process). Unfortunately, XScope is not
Watcher needs to be updated accordingly by the bridge operator to                    open-source, limiting a deeper empirical comparison. In the indus-
capture the new events. This seems acceptable as XChainWatcher is                    try, Hyperlane [36], Range [53], and Layer Zero’s Precrime [39] pro-
supposed to run alongside the bridge and controlled by the operator.                 vide analysis tools for bridges. However, these are proprietary and
   Timeframes and Selected Bridges. We focus on short time-                          lack technical documentation, systematic evaluation, and datasets,
frames with confirmed attacks, modeling expected behavior rather                     making it challenging to compare directly with our work. Finally,
than relying on signature-based detection. Since there are no prior                  while post-attack analyses typically trace the flow of funds using
anomaly datasets for cross-chain bridges, manually analyzing large                   tools such as Chainalysis [20], our tool enables the retrieval of the
volumes of anomalies would be impractical. Thus, we target (1)                       same (and more) data by applying cross-chain rules."
[42] https://arxiv.org/pdf/2609.12197 — arXiv PDF 2609.12197
    > "Count of Monte Crypto: Accounting-based Defenses
                                                       for Cross-Chain Token Bridges
                                                    Enze Liu, Elisa Luo, Jian Chen Yan, Katherine Izhikevich, Stewart Grant,
                                                                Deian Stefan, Geoffrey M Voelker, Stefan Savage
                                                                                 UC San Diego
                                         Abstract                                                           not possible to express natively on a single chain.1 Such
                                         Between 2021 and 2023, crypto assets valued at over $US2.6         bridges are an extremely popular component of what is com-




arXiv:2410.01107v3 [cs.CR] 19 Apr 2026
                                         billion were stolen via attacks on “token bridges” — decen-        monly referred to as “decentralized finance” (DeFi), and they
                                         tralized services designed to enable the transfer of a token       routinely manage transaction volumes with value equivalent
                                         between blockchains. While the individual exploits in each         to $US8–10 billion per month [11].
                                         attack vary, a single design flaw underlies them all: the lack        However, token bridges are just code. They can have bugs
                                         of end-to-end value accounting in cross-chain transactions.        in their implementations, in the other services they depend
                                         In this paper, we empirically analyze over 20 million trans-       upon, or in the mechanisms used to guard the integrity of
                                         actions used by key token bridges during this period. We           their cryptographic secrets. As a result, attackers can, and do,
                                         show that a simple invariant that balances cross-chain in-         exploit such vulnerabilities to extract significant value from
                                         flows and outflows is compatible with legitimate use, yet          such systems. For example, between 2021 and 2023, crypto
                                         precisely identifies every known attack (and several likely        assets valued at over $US2.6 billion were stolen in an array
                                         attacks) in this data. Further, we show that this approach         of attacks on token bridges.
                                         is not only sufficient for post-hoc audits, but can be imple-         The scale of these hacks has motivated a range of research
                                         mented in-line in existing bridge designs to provide generic       focused on automating the detection of such vulnerabili-
                                         protection against a broad array of bridge vulnerabilities.        ties and attacks, through the analysis of low-level imple-"
    > "(e.g., Avalanche) are extending their chains with built-in                fense mechanism that can be implemented in-line in existing
bridges (across different chains). We consider our work or-               bridge designs to prevent similar attacks in the future, which
thogonal to these efforts as we focus on unbalanced bridge                differentiates our work from any existing academic work.
transactions, independent of the particular security violation               Finally, a range of tools exist for monitoring cross-chain
that allowed such an outcome to take place.                               bridge transactions for anomalies. These include Hexagate [15],
   Another line of work has reviewed real-world attacks on                Hypernative [18], PeckShield [31], Certik [5] and ChainAegis [6]
cross chain bridges [21, 29, 49, 51] — ranging from just a few            (among others), all of which claim various levels of auto-
events to an analysis of over 30 attacks. Our work has directly           mated alerting for suspicious transactions. However, without
benefited from the insight and documentation these authors                clear information on how these systems operate, or empirical
provide, but our respective focus is distinct. While these                results on their efficacy, it is hard to relate our work to theirs.
efforts have concentrated on identifying the vulnerabilities
and mechanisms of attack, our work is agnostic to these
details and focuses on the financial side-effects those actions.          9      Discussion and Future Work
   Yet a third research direction seeks to automatically dis-             This paper is a “first cut” at identifying, validating and imple-"
[43] https://arxiv.org/pdf/2410.02029 — arXiv PDF 2410.02029
    > "Opening the Strategic Pandora Box: Conditional Transaction
                                                                       Mechanisms
                                                                          Yonatan Sompolinsky1           Ori Newman2
                                                                              Xintong Wang3          David Parkes1
                                          1
                                              Computer Science, Harvard John A. Paulson School of Engineering and Applied Sciences, Harvard University




arXiv:2609.12197v1 [cs.GT] 10 Sep 2026
                                                           2
                                                               Blavatnik School of Computer Science and AI, Tel Aviv University
                                                                    3
                                                                      Department of Computer Science, Rutgers University


                                         Abstract
                                         Conditional transaction engines (CTEs) execute conditional instructions for offline users. This paper
                                         formalizes the mechanism-design problem within each engine invocation. A conditional transaction
                                         mechanism (CTM) decides which pending conditions to evaluate first because each evaluation
                                         delays the eventual write. We model this problem as Strategic Pandora, a discounted variant of the
                                         Pandora’s box model with independent Bernoulli boxes. Agents report privately assessed success
                                         probabilities and, in the full model, values for the write action. We propose the reported-Weitzman
                                         mechanism (RW) and the reported-values second-price mechanism (RWSP). To compare revenue
                                         without a common prior, we introduce dynamic No-Betting Revenue. Under the stated competition
                                         and equilibrium conditions, every qualifying pure equilibrium of RW or RWSP earns a constant
                                         fraction of its corresponding dynamic NBR benchmark."
    > "liquidators altogether.1

1.1    Existing approaches
Delegated execution is not new. Brokers in TradFi and keepers and solvers in DeFi monitor specified
conditions and submit trades or transactions when those conditions hold (Gelato Network 2023;
Chainlink 2023; Anoma 2024). More generally, subscription and listener interfaces, event-driven
programming systems, IFTTT-style automation, and platforms such as Reactive Network evaluate
predicates and dispatch actions (Kaleem et al. 2021; Zhao et al. 2022; Reactive Network 2024).
However, these services operate outside the sequencing engine that commits the final state transition.
They can attempt submission, but they do not determine admission or priority. The mechanism-
design problem therefore remains: how should the sequencing engine allocate condition reads and
the next transaction slot among pending rules?
    Event-based smart contract systems were proposed in the past, albeit absent a mechanism-
design-informed architecture. These systems largely treat triggered transactions as non-mandatory
inputs for the sequencer, and do not treat evaluation inside their systems. This renders those
systems an incremental improvement over existing smart contract systems. In contrast, a CTE can
define deterministic mandatory prioritization that operates in-consensus, regardless of the operator’s
cooperation. Its CTM treats reads and writes in the same mechanism.

1.2    The one-shot allocation problem
Evaluating a rule’s condition and altering the shared state constitute two distinct resource-allocation
problems. The former is a ’read’, and as such it is commutative: it consumes computation, but does
not inherently preclude evaluation of other rules, and the ordering has no consequence. Executing a
satisfied rule, in contrast, alters the shared state and does not generally commute with other writes.
The mechanism allocates at most one rule to the next transaction slot.
    Evaluating too many conditions still imposes a prohibitive externality on the system, since each
read delays further the eventual write. We model the process through a discount factor applied to
the value of the write.
    Coupling thus the reads and writes allows for more efficient mechanisms that avoid spending
read cycles if the corresponding write is outbid by bidders on other queries. For instance, conditional
instructions of the Aave liquidator discussed above will not be read and evaluated if the liquidator
is not guaranteed to receive priority on the write, as it is still outbid by counterparts.
    The resulting problem maps into a discounted variant of the Pandora’s box problem with
independent Bernoulli boxes, where each pending rule is represented by a box with unknown
parameters. Crucially, the system is dynamic: rules’ success probabilities may change with the state
and environment, and agents may continuously revise their bids accordingly. Our paper focuses on"
[44] https://arxiv.org/pdf/2410.01107 — arXiv PDF 2410.01107
    > "XIR: A Framework for Interoperability across Cross-Chain Protocols
                                         Based on a Verifiable Intermediate Representation
                                                            a,b                    a,∗                          a,c                       a,c                     a,b,c,d,e
                                         Yushen Li                , Linpeng Jia          , Jiaying Feng               , Ziliang Liao            and Yi Sun
                                         a Institute of Computing Technology, Chinese Academy of Sciences, Beijing, 100190, China
                                         b Hangzhou Institute for Advanced Study, University of Chinese Academy of Sciences, Hangzhou, 310024, China
                                         c School of Computer Science and Technology, University of Chinese Academy of Sciences, Beijing, 100049, China
                                         d Beijing Advanced Innovation Center for Future Blockchain and Privacy Computing, Beihang University, Beijing, 100191, China
                                         e Shandong Key Laboratory of Blockchain Finance, Shandong University of Finance and Economics, Jinan, 250014, China



                                         ARTICLE INFO                                    ABSTRACT
                                         Keywords:                                       Cross-chain protocols enable applications to exchange messages across blockchains.




arXiv:2609.20010v5 [cs.CR] 22 Oct 2026
                                         Blockchain                                      Under point-to-point configurations, communication depends on a direct connection
                                         Cross-chain                                     between the source and destination blockchains, limiting blockchain reachability and
                                         Interoperability                                requiring additional configurations to connect more blockchains. To quantify this
                                         Reachability                                    problem, this paper analyzes approximately 25 million mainnet cross-chain transaction
                                                                                         events collected from six protocols (Axelar, CCIP, Hyperlane, LayerZero, Relay, and
                                                                                         Wormhole) between January and October 20251 . The resulting graph covers 286 active
                                                                                         blockchains and 11,935 directly connected ordered blockchain pairs. These connections
                                                                                         provide a direct reachability of 14.64%, while full direct connectivity would require
                                                                                         81,510 point-to-point configurations. We present XIR, a framework for interoperability
                                                                                         across cross-chain protocols based on a verifiable intermediate representation. This
                                                                                         representation binds an application message to an ordered record of authenticated
                                                                                         cross-chain protocol deliveries, preserving message identity and verification history
                                                                                         across protocol boundaries. XIR Gateways and XIR Adapters use this representation to
                                                                                         compose existing connections into same-protocol and cross-protocol multi-hop paths.
                                                                                         We implement an XIR prototype integrating Hyperlane and LayerZero and evaluate
                                                                                         it in local and public-testnet environments2 . Theoretical analysis and evaluation show
                                                                                         that, with correctly configured cross-chain protocol connections, XIR avoids 67,018
                                                                                         additional point-to-point configurations, equivalent to 84.88% of the total required by
                                                                                         a point-to-point configuration baseline serving the same reachable pairs, and increases
                                                                                         reachability from 14.64% to 96.86% of all ordered blockchain pairs."
    > "each protocol verifies its own delivery, and the desti-                                       nication network may delay, duplicate, reorder, or alter
nation verifies the ordered record before invoking the                                        unauthenticated inputs; replay a completed request;
application.                                                                                  splice evidence from another execution; or present an
                                                                                              expired profile. The destination accepts a message only
3.2. Records, Identifiers, and Path                                                           when its application record is authorized and every
     Execution                                                                                protocol delivery satisfies the selected policy.
   XIR carries the following verifiable intermediate                                              The analysis uses four assumptions. A1, protocol-
representation (V-IR):                                                                        delivery soundness: an authenticated protocol call-
                                                                                              back binds its endpoint, remote XIR Adapter, mes-
         X = ⟨R, ctx, cert, [C1 , . . . , Ch ]⟩,                                  (7)         sage, and evidence identifier to source blocks that
                                                                                              the protocol’s configured finality rule treats as final.
The application record R identifies the operation, and
                                                                                              This condition applies to every hop, including deliv-
ctx carries its security requirement and policy commit-
                                                                                              eries that start on an intermediate blockchain. A2,
ment. The certificate cert authorizes the source record.
                                                                                              XIR-component soundness: XIR Gateways, XIR
Each receipt Ci identifies an authenticated delivery
                                                                                              Adapters, and the root signer execute the specified
over protocol connection i. The source also derives a
                                                                                              checks. The root signer certifies only source events in
root identifier rid and a message identifier mid: the
                                                                                              blocks that the source blockchain’s configured finality
former binds the authorized record, and the latter
                                                                                              rule treats as final; certified source roots are not
identifies its destination execution. Section 4 defines
                                                                                              rolled back. At the destination, the consumed entry
these encodings.
                                      p1         ph                                           and the application effect are committed in the same
    A path is a directed sequence v0 −→ v1 · · · −→ vh in
                                                                                              transaction and removed together on rollback; the
the XIR Registry view. Each edge contributes one hop.
                                                                                              proof concerns the final destination state after rollback.
A protocol switch occurs when pi ̸= pi+1 . The handoff
                                                                                              A3, configuration authenticity: the XIR Registry
at the intermediate XIR Gateway does not add a hop.
                                                                                              contains the intended roots, profiles, XIR Adapters,
Verified evidence from connection i produces Ci and
                                                                                              endpoint configurations, validity windows, and ap-
extends a commitment to the path history. The XIR
                                                                                              proved incoming XIR Adapters. A4, cryptographic
Gateway then uses an XIR Adapter to continue through
the same protocol or switch to another protocol.

Yushen Li et al.: Preprint submitted to Blockchain: Research and Applications                                                                                          Page 7 of 23

Y. Li, L. Jia, J. Feng, Z. Liao and Y. Sun                                              Blockchain: Research and Applications

binding: canonical encodings are injective, domain-             Algorithm 1 XIR path composition and delivery
separated hashes resist collisions, and root signatures         Input: source blockchain vsrc , destination blockchain vdst ,
resist forgery.                                                         destination application adst , payload m, policy π
                                                                Output: execution result on successful completion
    Under A1–A4, destination acceptance provides four            1: (R, ctx, rid, mid) ← CreateRecord(vsrc , vdst , adst , m, π)
properties. G1, source authorization: the accepted               2: cert ← CertifyFinalizedRoot(rid)
record and context match the certified source root.              3: (P, Φ) ← ResolvePath(vsrc , vdst , ctx)
G2, ordered evidence integrity: the receipt se-                  4: assert P ̸= ∅
                                                                 5: h ← |P.edges|"
[45] https://sepolia.unichain.org — Read-only RPC capture: Unichain Sepolia (2026-12-01)
    > ""method": "eth_chainId",
          "params": []
        },
        "at": "2026-12-01T20:32:59.673687+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "result": "0x515","
    > ""method": "eth_blockNumber",
          "params": []
        },
        "at": "2026-12-01T20:33:00.929593+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "result": "0x42181b0","
    > ""method": "eth_getBlockByNumber",
          "params": [
            "latest",
            false
          ]
        },
        "at": "2026-12-01T20:33:02.105017+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "result": {
            "baseFeePerGas": "0x7a120",
            "blobGasUsed": "0x128e0",
            "difficulty": "0x0",
            "excessBlobGas": "0x0",
            "extraData": "0x01000000320000000c000000000007a120",
            "gasLimit": "0x3938700",
            "gasUsed": "0x3627c",
            "hash": "0x61e319e82a4dd743fb036ba47c121d288af2996604fb24ff893955aca0c5e18c","
    > ""method": "eth_getCode",
          "params": [
            "0x00b036b58a818b1bc34d502d3fe730db729e62ac",
            "latest"
          ]"
    > ""runtime_bytes": 24009,
        "runtime_sha256": "dc7b333a7ca911e1db87cf24c9bfde8dbe35170e39a6b8a22cf17e1a14210938""
    > ""method": "eth_getCode",
          "params": [
            "0xc199f1072a74d4e905aba1a84d9a45e2546b6222",
            "latest"
          ]"
    > ""runtime_bytes": 3531,
        "runtime_sha256": "3ccbfdb47f30a2ebf20df296d92a3a0c563302fa48c754f8808a98828a9d246c""
    > ""method": "eth_getCode",
          "params": [
            "0xf70536b3bcc1bd1a972dc186a2cf84cc6da6be5d",
            "latest"
          ]"
    > ""runtime_bytes": 19540,
        "runtime_sha256": "8b501aac0c52893b7caff8df78fee30a22f45be46ef0854f76b581f731d2efac""
    > ""method": "eth_getCode",
          "params": [
            "0x000000000022D473030F116dDEE9F6B43aC78BA3",
            "latest"
          ]"
    > ""runtime_bytes": 9152,
        "runtime_sha256": "0ad19652947bd83000f18d722a9c8ca34fbb0ee38aaff79aca13f1c5c297eeda""
    > ""method": "eth_getCode",
          "params": [
            "0x4e59b44847b379578588920cA78FbF26c0B4956C",
            "latest"
          ]"
    > ""runtime_bytes": 69,
        "runtime_sha256": "e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9""
[46] https://sepolia.base.org — Read-only RPC capture: Base Sepolia (2026-12-01)
    > ""method": "eth_chainId",
          "params": []
        },
        "at": "2026-12-01T20:33:11.193046+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 1,
          "result": "0x14a34""
    > ""method": "eth_blockNumber",
          "params": []
        },
        "at": "2026-12-01T20:33:11.892223+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 2,
          "result": "0x3f1c669""
    > ""method": "eth_getBlockByNumber",
          "params": [
            "latest",
            false
          ]
        },
        "at": "2026-12-01T20:33:12.582481+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 3,
          "result": {
            "baseFeePerGas": "0x4c4b40",
            "blobGasUsed": "0x78dd4",
            "difficulty": "0x0",
            "excessBlobGas": "0x0",
            "extraData": "0x01000003e80000000f00000000004c4b40",
            "gasLimit": "0x7270e00",
            "gasUsed": "0x144220",
            "hash": "0x02f5a317ce2c9d552fad07c689299491a1dde669a4957f5305a1c66a2f1e60f7","
    > ""method": "eth_getCode",
          "params": [
            "0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408",
            "latest"
          ]"
    > ""runtime_bytes": 24009,
        "runtime_sha256": "d118017b1994bd7c21468eeb21f1fe639565cd7be3374b0d34019a04cd401182""
    > ""method": "eth_getCode",
          "params": [
            "0x571291b572ed32ce6751a2cb2486ebee8defb9b4",
            "latest"
          ]"
    > ""runtime_bytes": 3531,
        "runtime_sha256": "2126f1ea40fab33acc8acab49fdf39130907d841d868f402c30656f0d29835c5""
    > ""method": "eth_getCode",
          "params": [
            "0x492e6456d9528771018deb9e87ef7750ef184104",
            "latest"
          ]"
    > ""runtime_bytes": 19540,
        "runtime_sha256": "03d63600ddf9f4b24e7befd48dc5cd7226d8786e6852a9b90663abe91b74ebae""
    > ""method": "eth_getCode",
          "params": [
            "0x000000000022D473030F116dDEE9F6B43aC78BA3",
            "latest"
          ]"
    > ""runtime_bytes": 9152,
        "runtime_sha256": "2da86724b82ad70df1c34c36ba7e3fadc221f426ee68959ecdedfc56289366ce""
    > ""method": "eth_getCode",
          "params": [
            "0x4e59b44847b379578588920cA78FbF26c0B4956C",
            "latest"
          ]"
    > ""runtime_bytes": 69,
        "runtime_sha256": "e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9""
[47] https://sepolia-rollup.arbitrum.io/rpc — Read-only RPC capture: Arbitrum Sepolia (2026-12-01)
    > ""method": "eth_chainId",
          "params": []
        },
        "at": "2026-12-01T20:33:16.677308+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 1,
          "result": "0x66eee""
    > ""method": "eth_blockNumber",
          "params": []
        },
        "at": "2026-12-01T20:33:18.312956+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 2,
          "result": "0x13ec858a""
    > ""method": "eth_getBlockByNumber",
          "params": [
            "latest",
            false
          ]
        },
        "at": "2026-12-01T20:33:19.084779+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 3,
          "result": {
            "baseFeePerGas": "0x131e880",
            "difficulty": "0x1",
            "extraData": "0xcf3e36c1695efe45379ae9f6d6f8b5167107f2d807a3290ff5d588bcea30480f",
            "gasLimit": "0x4000000000000",
            "gasUsed": "0x83b62",
            "hash": "0x8a3c5d6603d4389dea531c42c6fc4ed4c324cbba779b41afd63fbf6a981197b0","
    > ""method": "eth_getCode",
          "params": [
            "0xFB3e0C6F74eB1a21CC1Da29aeC80D2Dfe6C9a317",
            "latest"
          ]"
    > ""runtime_bytes": 24009,
        "runtime_sha256": "5d64e56194f825e05a3739309d2106b3ce15685ebf95e9702d98e7ba72697f9b""
    > ""method": "eth_getCode",
          "params": [
            "0x9d467fa9062b6e9b1a46e26007ad82db116c67cb",
            "latest"
          ]"
    > ""runtime_bytes": 3531,
        "runtime_sha256": "768de8e7b6cbeb041755e08d03524e25e8701e4ec24c93ca7366ac451a49d54f""
    > ""method": "eth_getCode",
          "params": [
            "0xefd1d4bd4cf1e86da286bb4cb1b8bced9c10ba47",
            "latest"
          ]"
    > ""runtime_bytes": 19540,
        "runtime_sha256": "c6f2d752a11f6fb7a67db46c785623cdf6c71cf7434532358d437442c48257fc""
    > ""method": "eth_getCode",
          "params": [
            "0x000000000022D473030F116dDEE9F6B43aC78BA3",
            "latest"
          ]"
    > ""runtime_bytes": 9152,
        "runtime_sha256": "5ee92416833c4e6aae2207fa25ed5c506f18bb1f4abd04f22d2dfa299fbfdde0""
    > ""method": "eth_getCode",
          "params": [
            "0x4e59b44847b379578588920cA78FbF26c0B4956C",
            "latest"
          ]"
    > ""runtime_bytes": 69,
        "runtime_sha256": "e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9""
[48] https://lasna-rpc.rnk.dev — Read-only RPC capture: Reactive Lasna (2026-12-01)
    > ""method": "eth_chainId",
          "params": []
        },
        "at": "2026-12-01T20:33:24.072516+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 1,
          "result": "0x512577""
    > ""method": "eth_blockNumber",
          "params": []
        },
        "at": "2026-12-01T20:33:25.889191+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 2,
          "result": "0x945777""
    > ""method": "eth_getBlockByNumber",
          "params": [
            "latest",
            false
          ]
        },
        "at": "2026-12-01T20:33:26.802187+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 3,
          "result": {
            "baseFeePerGas": "0x174876e800",
            "difficulty": "0x0",
            "extraData": "0x6ea62e9b669999af011e56f3014fdf20965cfefd5ff0f8e52a73363ea93c5cda",
            "gasLimit": "0x3b9aca00",
            "gasUsed": "0x5e06",
            "hash": "0x6ea62e9b669999af011e56f3014fdf20965cfefd5ff0f8e52a73363ea93c5cda","
    > ""method": "eth_getCode",
          "params": [
            "0x8888888888888888888888888888888888888888",
            "latest"
          ]"
    > ""runtime_bytes": 239,
        "runtime_sha256": "c345f97abac5c88b4dc0ee59ba61763839236e8eb049fca93c0aabe04e6c71ab""
[49] https://mainnet-rpc.rnk.dev — Read-only RPC capture: Reactive Mainnet (2026-12-01)
    > ""method": "eth_chainId",
          "params": []
        },
        "at": "2026-12-01T20:33:28.768280+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 1,
          "result": "0x63d""
    > ""method": "eth_blockNumber",
          "params": []
        },
        "at": "2026-12-01T20:33:31.822431+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 2,
          "result": "0xa91abe""
    > ""method": "eth_getBlockByNumber",
          "params": [
            "latest",
            false
          ]
        },
        "at": "2026-12-01T20:33:32.785020+00:00",
        "http_status": 200,
        "response": {
          "jsonrpc": "2.0",
          "id": 3,
          "result": {
            "baseFeePerGas": "0x174876e800",
            "difficulty": "0x0",
            "extraData": "0xc17d0ad79caa4b4561fc3724a73c8b6b5187d79fe7978026aa5b311b32f05bd6",
            "gasLimit": "0xbebc200",
            "gasUsed": "0x58bb",
            "hash": "0xc17d0ad79caa4b4561fc3724a73c8b6b5187d79fe7978026aa5b311b32f05bd6","
    > ""method": "eth_getCode",
          "params": [
            "0x8888888888888888888888888888888888888888",
            "latest"
          ]"
    > ""runtime_bytes": 239,
        "runtime_sha256": "c345f97abac5c88b4dc0ee59ba61763839236e8eb049fca93c0aabe04e6c71ab""
