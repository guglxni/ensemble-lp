![EnsembleLP: Forecast the time. Inspect the liquidity.](assets/brand/ensemblelp-banner.png)

# EnsembleLP

**Hookathon project ID: `HK-UHI11-1317`** · UHI11 · Active Management and Curation

**Hosted site:** [https://ensemblelp-web.braveocean-fbf99499.centralindia.azurecontainerapps.io](https://ensemblelp-web.braveocean-fbf99499.centralindia.azurecontainerapps.io) is still the synthetic forecast studio from merged [pull request #18](https://github.com/guglxni/ensemble-lp/pull/18). It has no wallet and no chain. It scales to zero, so the first load after idle can take up to a minute. It is not the three-chain judge UI. See [Status on 2026-12-04](#status-on-2026-12-04) and [Azure hosting](docs/DEPLOY-AZURE.md).

[![CI](https://github.com/guglxni/ensemble-lp/actions/workflows/ci.yml/badge.svg)](https://github.com/guglxni/ensemble-lp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Solidity 0.8.26](https://img.shields.io/badge/solidity-0.8.26-363636)
![Uniswap v4 hook](https://img.shields.io/badge/uniswap-v4%20hook-ff007a)
![Ethereum Sepolia](https://img.shields.io/badge/testnet-Ethereum%20Sepolia-627eea)
![Base Sepolia](https://img.shields.io/badge/testnet-Base%20Sepolia-0052ff)
![Unichain Sepolia](https://img.shields.io/badge/testnet-Unichain%20Sepolia-fc0fa4)

EnsembleLP turns forecasts about where a Uniswap v4 pool's tick will spend time into an inspectable liquidity allocation. The mechanism is built from published research: proper scoring rules, forecast combination, Hedge-style exponential weights, Uniswap's concentrated-liquidity and hook designs, and the LP-economics literature that tells us what *not* to claim. Every borrowed idea is mapped to a formula, a contract and a test in [Research foundations](#research-foundations-the-papers-behind-ensemblelp). Curators commit to five probability bins before the observation window. The protocol aggregates valid reveals, fits at most five router-owned concentrated-liquidity positions, measures actual tick occupancy, and updates forecaster influence with a bounded scoring rule.

Forecast calibration and LP economics stay separate. A better score is not a claim of profit, and a chart is not evidence of a position.

## Status on 2026-12-04

**Hookathon project ID: `HK-UHI11-1317`.** This is testnet software. There is no mainnet deployment, no independent audit, and no economic-performance or return claim. The Unichain v1 callback finalize is not fully attested.

The judge epochs are deployed on all three lanes, in the STRATUM live-demo pattern: the same actions, real addresses, and explorer links on each chain. The actions are connect, commit, reveal, and swap. Epoch 2 is still in `COMMIT`. Swaps count only after `activate`.

| Lane | Chain ID | Judge actions |
|---|---|---|
| Ethereum Sepolia | `11155111` | connect, commit, reveal, swap |
| Base Sepolia | `84532` | connect, commit, reveal, swap |
| Unichain Sepolia | `1301` | connect, commit, reveal, swap |

That UI is [pull request #20](https://github.com/guglxni/ensemble-lp/pull/20). The hosted Azure app does not serve it. The judge-epoch addresses are below and on [pull request #22](https://github.com/guglxni/ensemble-lp/pull/22), which holds the deploy and is not merged. Redeploy of the hosted site happens only after the frontend pull request is merged, with `RG=rg-ensemblelp-demo LOCATION=centralindia ./infra/azure/deploy.sh`.

### Historical v1 hooks

The v1 hooks are finalized historical evidence with a fixed two-curator roster. Visitors cannot commit on them. Receipts for the recorded lifecycle are in [Live testnet deployment](#live-testnet-deployment).

| Lane | Chain ID | `EnsembleHook` |
|---|---|---|
| Ethereum Sepolia | `11155111` | [`0xD519E52279248fa5D1e64B9201535C295fBB8040`](https://sepolia.etherscan.io/address/0xD519E52279248fa5D1e64B9201535C295fBB8040) |
| Base Sepolia | `84532` | [`0x26E1868D9A037C642DC85e9f96874Bb9858d4040`](https://sepolia.basescan.org/address/0x26E1868D9A037C642DC85e9f96874Bb9858d4040) |
| Unichain Sepolia | `1301` | [`0xecAC20969ABf12542B1B5F28aF4931f3bE464040`](https://sepolia.uniscan.xyz/address/0xecAC20969ABf12542B1B5F28aF4931f3bE464040) |

Deployer [`0x503906a0743D146cb0202b7De09e1218bd05285d`](https://sepolia.etherscan.io/address/0x503906a0743D146cb0202b7De09e1218bd05285d). Curators [`0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC`](https://sepolia.etherscan.io/address/0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC) and [`0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F`](https://sepolia.etherscan.io/address/0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F). These are public testnet addresses.

### Open roster

Epoch 2 is deployed and still in `COMMIT` on all three lanes. Any wallet can commit. The cohort cap is 32 and there is no bond. Swaps count only after `activate`, once the epoch is `ACTIVE`. The deploy is [pull request #22](https://github.com/guglxni/ensemble-lp/pull/22), which is not merged. Addresses and deadlines are from `deployments/judge-demo.json` and `docs/JUDGE-EPOCH.md` on that branch. Those files agree with each other.

| Lane | Hook | Public swap router | Commit deadline | Reveal deadline |
|---|---|---|---|---|
| Ethereum Sepolia | [`0x4619f77908B6377a993F5E90B5dEf07F9Af48040`](https://sepolia.etherscan.io/address/0x4619f77908B6377a993F5E90B5dEf07F9Af48040) | [`0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233`](https://sepolia.etherscan.io/address/0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233) | 2026-12-11 16:00:24 UTC | 2026-12-11 20:00:24 UTC |
| Base Sepolia | [`0xb4904CF42970487C3fD53f7faA7546E6f2ecc040`](https://sepolia.basescan.org/address/0xb4904CF42970487C3fD53f7faA7546E6f2ecc040) | [`0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7`](https://sepolia.basescan.org/address/0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7) | 2026-12-11 16:00:14 UTC | 2026-12-11 20:00:14 UTC |
| Unichain Sepolia | [`0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040`](https://sepolia.uniscan.xyz/address/0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040) | [`0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7`](https://sepolia.uniscan.xyz/address/0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7) | 2026-12-11 16:00:17 UTC | 2026-12-11 20:00:17 UTC |

Each lane's `judgeEpoch.epoch` is `2` and `judgeEpoch.phase` is `COMMIT`. The activation deadline on each lane is 2026-12-11 22:00:00 UTC.

### Public swap router

| Lane | Public swap router |
|---|---|
| Ethereum Sepolia | [`0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233`](https://sepolia.etherscan.io/address/0x3b2AA16DB35cBC5F8168B4A00aEd0B65a9232233) |
| Base Sepolia | [`0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7`](https://sepolia.basescan.org/address/0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7), deploy transaction [`0xd1946c56f0c0e0d9e00fab0892210357f10c5786e29f706458e02ff95b2a927c`](https://sepolia.basescan.org/tx/0xd1946c56f0c0e0d9e00fab0892210357f10c5786e29f706458e02ff95b2a927c) |
| Unichain Sepolia | [`0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7`](https://sepolia.uniscan.xyz/address/0x127352C9d90b2747CE2D3E9bBbdb34d3F07c76F7) |

### Reactive Lasna keeper

[Pull request #8](https://github.com/guglxni/ensemble-lp/pull/8) is open and is not merged. It holds the keeper. The copy on `main` still has the earlier 600,000 callback gas limit and the earlier Cron100 filter.

The judge reactive contract `0x86B17Bf9eA1029dE5974f7e460dAcf5860100553` is deployed and paused. `subscribedAfterPause` is false. It is armed for the three epoch-2 judge hooks in the table above and was not left running. It had already been subscribed and held about 1.47 lREACT. Cron100 bills every tick for a week before the 2026-12-11 close window, and that reserve cannot cover the gap, so the pause keeps the reserve for a resume at the close window. The judge epochs were not shortened or finalized.

| Lane | Adapter | Epoch-2 hook |
|---|---|---|
| Ethereum Sepolia | [`0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c`](https://sepolia.etherscan.io/address/0x64369E7C77C64Ab8B90999B5147c4E0e6b9dF80c) | `0x4619f77908B6377a993F5E90B5dEf07F9Af48040` |
| Base Sepolia | [`0x94b45f08B554e6522b75F8B0388f312981FeD7E7`](https://sepolia.basescan.org/address/0x94b45f08B554e6522b75F8B0388f312981FeD7E7) | `0xb4904CF42970487C3fD53f7faA7546E6f2ecc040` |
| Unichain Sepolia | [`0x94b45f08B554e6522b75F8B0388f312981FeD7E7`](https://sepolia.uniscan.xyz/address/0x94b45f08B554e6522b75F8B0388f312981FeD7E7) | `0xb7EFb6462ac8B96b0d2673877B6542B25Cb9c040` |

A separate Unichain v1 proof epoch, on the historical hook [`0xecAC20969ABf12542B1B5F28aF4931f3bE464040`](https://sepolia.uniscan.xyz/address/0xecAC20969ABf12542B1B5F28aF4931f3bE464040), was callback-closed and callback-finalized. That proof used Lasna contract `0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA`, not the paused judge reactive contract. The destination receipts are [`0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90`](https://sepolia.uniscan.xyz/tx/0x1d3e33d948bff6242968d57b97a032cbc61d1cab575cfcbb56f7fec97d094c90) (`REQUEST_CLOSE`, phase moved to `CLOSING`) and [`0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7`](https://sepolia.uniscan.xyz/tx/0x3af35d0739733388898d8de441988e4968c1d5385a072b1936734db27464f6e7) (`FINALIZE_MANUAL`, phase moved to `FINALIZED`). `getCallbacks` had not posted those results, so [issue #6](https://github.com/guglxni/ensemble-lp/issues/6) stays open. This is not a fully attested finalize. A destination receipt status of success is not that attestation.

Published Reactive docs at [dev.reactive.network](https://dev.reactive.network) say one Lasna reactive contract can callback to several destinations. No Reactive MCP is connected; that sentence is from the published docs. Verified Omni callback proxies:

| Chain | Callback proxy |
|---|---|
| Ethereum Sepolia | [`0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`](https://sepolia.etherscan.io/address/0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4) |
| Base Sepolia | [`0x476F44b11F5C942c58f4c8E3d0300E5710743585`](https://sepolia.basescan.org/address/0x476F44b11F5C942c58f4c8E3d0300E5710743585) |
| Unichain Sepolia | [`0x775c9B990ADe401060B78D0e98684eEf8d2466C1`](https://sepolia.uniscan.xyz/address/0x775c9B990ADe401060B78D0e98684eEf8d2466C1) |

### Open pull requests

Checked with `gh pr list` on 2026-12-04. Still open, and not a release log:

- [#8](https://github.com/guglxni/ensemble-lp/pull/8) Reactive Lasna keeper, described above. Not merged.
- [#10](https://github.com/guglxni/ensemble-lp/pull/10) pydantic lock bump, 2.14.1 to 2.14.4 in `backend/requirements.txt` and `backend/requirements.lock.txt`.
- [#11](https://github.com/guglxni/ensemble-lp/pull/11) through [#17](https://github.com/guglxni/ensemble-lp/pull/17) are green Dependabot bumps and are not merged: httpx, pytest, uvicorn, fastapi, `actions/setup-node`, `actions/checkout`, and `actions/setup-python`.
- [#19](https://github.com/guglxni/ensemble-lp/pull/19) hygiene notes. Issues [#1](https://github.com/guglxni/ensemble-lp/issues/1), [#2](https://github.com/guglxni/ensemble-lp/issues/2), [#3](https://github.com/guglxni/ensemble-lp/issues/3), [#4](https://github.com/guglxni/ensemble-lp/issues/4), and [#5](https://github.com/guglxni/ensemble-lp/issues/5) remain open. v1 contract sources stay `UNLICENSED` because review hashes bind them. This repository does not change those SPDX headers. The repository license is MIT.
- [#20](https://github.com/guglxni/ensemble-lp/pull/20) connect, commit, reveal, and swap UI for all three testnets. The hosted site does not serve it.
- [#22](https://github.com/guglxni/ensemble-lp/pull/22) open-roster judge epochs. Not merged. The addresses in this status section come from that branch.

[#18](https://github.com/guglxni/ensemble-lp/pull/18) is merged. That is the synthetic studio the hosted site still runs.

### Limits

- Testnet only.
- No audit.
- The Unichain v1 callback finalize is not fully attested. [Issue #6](https://github.com/guglxni/ensemble-lp/issues/6) stays open.
- The Azure site is still the synthetic studio until the frontend pull request is merged and redeployed.

The local acceptance record is unchanged and is not an audit: the protocol is accepted through HOOK-5B, the core lifecycle demo is approved, and the integrated Vault/direct-exit review is still in progress. See [Current status](#current-status).

## Project facts

| | |
|---|---|
| **Hookathon project ID** | **`HK-UHI11-1317`** |
| Event and theme | UHI11 · Active Management and Curation |
| What it is | A Uniswap v4 hook project: precommitted five-bin occupancy forecasts, bounded scoring, deterministic five-range allocation, two-token Vault |
| Research basis | 24 cited sources, led by proper scoring rules, forecast combination, Hedge and Uniswap v3/v4: [Research foundations](#research-foundations-the-papers-behind-ensemblelp) |
| Networks | Ethereum Sepolia (`11155111`), Base Sepolia (`84532`) and Unichain Sepolia (`1301`). v1 hooks are finalized. Open-roster epoch 2 is in `COMMIT` ([status](#status-on-2026-12-04), [v1 record](docs/TESTNET.md)) |
| Hook surface | `afterSwap` only, no return delta, CREATE2-mined address |
| License | MIT ([LICENSE](LICENSE)) |

## Contents

- [Status on 2026-12-04](#status-on-2026-12-04)
- [Research foundations: the papers behind EnsembleLP](#research-foundations-the-papers-behind-ensemblelp)
  - [The papers at a glance](#the-papers-at-a-glance)
  - [Concept-to-code flow](#concept-to-code-flow)
  - [A. Forecasting core](#a-forecasting-core) · [B. Uniswap designs](#b-uniswap-protocol-designs) · [C. LP economics](#c-lp-economics-what-bounds-our-claims) · [D. Accounting and vaults](#d-accounting-and-vault-standards) · [E. Not adopted](#e-read-and-deliberately-not-adopted)
- [Decide, then learn](#decide-then-learn)
- [Current status](#current-status)
- [Architecture](#architecture)
- [Live testnet deployment](#live-testnet-deployment)
- [Evidence and replay](#evidence-and-replay)
- [Integration and sponsor research](#integration-and-sponsor-research)
- [Run locally](#run-locally)
- [Repository map](#repository-map)
- [Contributing, security and license](#contributing-security-and-license)

## Research foundations: the papers behind EnsembleLP

> **Adapted, not reproduced.** EnsembleLP borrows mechanisms from the literature below and cites each result for what it actually establishes. No paper's theorem, empirical result or performance claim is transferred. **Calibration is not profit:** a better forecast score is never presented as LP income.

The design follows a four-step discipline for every source: *what the paper establishes* → *the one concept we take* → *the exact formula or algorithm in the contracts* → *the tests that exercise it, with an explicit non-claim*. The full register, with exact authors and every retained source, is [docs/RESEARCH-FOUNDATIONS.md](docs/RESEARCH-FOUNDATIONS.md); every link below was fetched and checked, see [docs/RESEARCH-LINK-CHECK.md](docs/RESEARCH-LINK-CHECK.md).

### The papers at a glance

**A. Forecasting core (what the protocol computes on chain)**

| Paper | Authors | Year | Link | Concept in EnsembleLP |
|---|---|---:|---|---|
| *Strictly Proper Scoring Rules, Prediction, and Estimation* | Tilmann Gneiting, Adrian E. Raftery | 2007 | [DOI](https://doi.org/10.1198/016214506000001437) | Relative **log score** over five occupancy bins |
| *The Combination of Forecasts* | J. M. Bates, C. W. J. Granger | 1969 | [DOI](https://doi.org/10.1057/jors.1969.103) | **Linear opinion pool** of valid reveals |
| *Combining Forecasts: A Review and Annotated Bibliography* | Robert T. Clemen | 1989 | [DOI](https://doi.org/10.1016/0169-2070%2889%2990012-5) | Keep the pool simple, fixed and interpretable |
| *Decision-Focused Linear Pooling for Probabilistic Forecast Combination* | Akylas Stratigakos, Salvador Pineda, Juan Miguel Morales | 2025 | [DOI](https://doi.org/10.1016/j.ijforecast.2024.11.006) | Forecast quality and decision economics stay separate |
| *A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting* | Yoav Freund, Robert E. Schapire | 1997 | [DOI](https://doi.org/10.1006/jcss.1997.1504) | **Hedge / exponential weights** for curator influence |
| *The Weighted Majority Algorithm* | N. Littlestone, M. K. Warmuth | 1994 | [DOI](https://doi.org/10.1006/inco.1994.1009) | Classical multiplicative-weights context for Hedge |

**B. Uniswap protocol designs (what the protocol runs on)**

| Paper | Authors | Year | Link | Concept in EnsembleLP |
|---|---|---:|---|---|
| *Uniswap v3 Core* (whitepaper, not on arXiv) | Hayden Adams, Noah Zinsmeister, Moody Salem, River Keefer, Dan Robinson | 2021 | [PDF](https://app.uniswap.org/whitepaper-v3.pdf) | **Concentrated liquidity**: ticks, ranges, liquidity `L` |
| *Uniswap v4 Core* (whitepaper, not on arXiv) | Hayden Adams, Moody Salem, Noah Zinsmeister, Sara Reynolds, Austin Adams, Will Pote, Mark Toda, Alice Henshaw, Emily Williams, Dan Robinson | 2024 | [PDF](https://app.uniswap.org/whitepaper-v4.pdf) | **Singleton, hooks, flash accounting** for the `afterSwap` occupancy hook and direct positions |

**C. LP economics (what bounds our claims; none is computed on chain)**

| Paper | Authors | Year | arXiv | Concept in EnsembleLP |
|---|---|---:|---|---|
| *Automated Market Making and Loss-Versus-Rebalancing* | Jason Milionis, Ciamac C. Moallemi, Tim Roughgarden, Anthony Lee Zhang | 2022 | [2208.06046](https://arxiv.org/abs/2208.06046) | **LVR**: separate market exposure, fees and adverse selection |
| *Not All LPs Are Equal: The Active-Passive Gap in Automated Market Maker Liquidity Provision* | Agathe Sadeghi, Dingyue Liu, Ciamac Moallemi, Xin Wan, Brian Zhu | 2026 | [2609.37963](https://arxiv.org/abs/2609.37963) | **Markout** diagnostic and capital normalization |
| *FLAIR: A Metric for Liquidity Provider Competitiveness in Automated Market Makers* | Jason Milionis, Xin Wan, Austin Adams | 2023 | [2306.09421](https://arxiv.org/abs/2306.09421) | Competing-liquidity context for fee comparisons |
| *Strategic Liquidity Provision in Uniswap v3* | Zhou Fan, Francisco Marmolejo-Cossío, Daniel J. Moroz, Michael Neuder, Rithvik Rao, David C. Parkes | 2021 | [2106.12033](https://arxiv.org/abs/2106.12033) | Rebalancing cost and adverse selection bound the allocator |
| *A game-theoretic analysis of the market microstructure in decentralized exchanges with concentrated liquidity* | Mikhail Belokon, Rostislav Berezovskiy | 2026 | [2610.28863](https://arxiv.org/abs/2610.28863) | Range width vs rebalancing cost: why the grid is fixed, not optimized |
| *When do prophets profit in prediction markets?* | Anri Gu, Nicole Kagan, Alec Sun, Jibang Wu, Haifeng Xu | 2026 | [2607.06166](https://arxiv.org/abs/2607.06166) | Forecast accuracy is not profit |

**D. Accounting and vault standards (what bounds the Vault)**

| Source | Authors | Year | Link | Concept in EnsembleLP |
|---|---|---:|---|---|
| *GIPS Standards Handbook for Firms*, 3rd edition | GIPS Foundation | 2012 | [PDF](https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf) | **Flow-aware returns** split at external cash flows |
| *Guidelines on performance fees in UCITS and certain types of AIFs* (ESMA34-39-992) | European Securities and Markets Authority | 2020 | [PDF](https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf) | **High-water mark** vocabulary; active fee `rho = 0` |
| *ERC-4626: Tokenized Vaults* (pinned canonical text) | Ethereum ERC | n/a | [text at pin](https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md) | Boundary only: two-token shares are **not** ERC-4626 |

**E. Read, compared and deliberately not adopted** (details in [the last subsection](#e-read-and-deliberately-not-adopted)): Brier 1950, Raftery, Madigan and Hoeting 1997, Avellaneda and Stoikov 2008, Davis and Norman 1990, Markowitz 1952, Rockafellar and Uryasev 2000, and Choi, Sirbu and Zitkovic ([arXiv 1204.0305](https://arxiv.org/abs/1204.0305)).

### Concept-to-code flow

```mermaid
flowchart LR
    subgraph P[Papers]
        P1[Gneiting and Raftery<br/>proper scoring]
        P2[Bates and Granger<br/>Clemen, Stratigakos<br/>forecast combination]
        P3[Freund and Schapire<br/>Littlestone and Warmuth<br/>Hedge]
        P4[Uniswap v3 and v4<br/>whitepapers]
        P5[LVR, markouts, FLAIR<br/>Fan, Belokon, Gu]
        P6[GIPS, ESMA<br/>ERC-4626]
    end
    subgraph M[Math in MATH.md]
        M1["S = sum y_k ln(q_k / q0_k)"]
        M2["q_bar = sum (P_i / W) q_i"]
        M3["B = (1-tau) P exp(-eta loss) + tau P"]
        M4["y_k = elapsed_k / T<br/>L_i = LProbe x lambda x q_i"]
        M5[Claim boundaries<br/>calibration is not profit]
        M6["actualMint = floor(flow x supply / NAV)"]
    end
    subgraph C[Contracts and libraries]
        C1[FixedPointScoring<br/>EnsembleScoring]
        C2[ForecastValidation<br/>EpochController]
        C3[EnsembleHook afterSwap<br/>AllocationMath, Router]
        C4[ReturnAccounting<br/>Inventory, Vault]
    end
    subgraph E[Evidence]
        E1[Forge unit and lifecycle tests<br/>Decimal fixture]
        E2[Real v4 PoolManager<br/>local and Sepolia runs]
        E3[Replay and mutation controls]
        E4[Non-claims in SECURITY and docs]
    end
    P1 --> M1 --> C1 --> E1
    P2 --> M2 --> C2 --> E1
    P3 --> M3 --> C1
    P4 --> M4 --> C3 --> E2
    P5 --> M5 --> E4
    P6 --> M6 --> C4 --> E3
    C3 --> E3
    C4 --> E1
```

The mapping table with every formula, file and test is also kept in [docs/RESEARCH-FOUNDATIONS.md](docs/RESEARCH-FOUNDATIONS.md#idea-to-implementation-to-evidence).

### A. Forecasting core

#### Gneiting and Raftery (2007): strictly proper scoring rules

[*Strictly Proper Scoring Rules, Prediction, and Estimation*](https://doi.org/10.1198/016214506000001437), Journal of the American Statistical Association.

- **Establishes:** a scoring rule is *proper* when a forecaster maximizes the expected score by issuing their true distribution, and *strictly proper* when that maximum is unique. The logarithmic score is a standard strictly proper rule ([MATH.md §4.2](MATH.md#42-logarithmic-occupancy-score) gives the KL argument).
- **EnsembleLP takes:** the logarithmic score as the measure of curator calibration, with positive-probability inputs so the log stays finite. Occupancy time replaces a single realized category, which is an explicit adaptation.
- **Formula:**

  ```text
  S_c   = Σ_k y_k · ln(q_c,k / q0,k)        y = occupancy, q0 = declared reference (uniform in the fixture)
  q_c,k ≥ 1e-6 (Q_MIN_WAD),  Σ_k q_c,k = 1e18
  ```

- **Code:** [`FixedPointScoring.relativeLogScore` and `lnWad`](protocol/src/libraries/FixedPointScoring.sol) (range-reduced atanh series), [`EnsembleScoring.score`](protocol/src/EnsembleScoring.sol), input checks in [`ForecastValidation.validate`](protocol/src/libraries/ForecastValidation.sol). The synthetic API mirrors it in [`backend/ensemblelp/calibration.py`](backend/ensemblelp/calibration.py).
- **Tests and evidence:** [`EnsembleScoring.t.sol`](protocol/test/unit/EnsembleScoring.t.sol) (uniform forecast scores exactly zero; canonical scores match the Decimal reference within 256 WAD units; one-hot clipping extremes), [`ScoringLifecycle.t.sol`](protocol/test/integration/ScoringLifecycle.t.sol), [`tools/tests/test_math_fixture.py`](tools/tests/test_math_fixture.py), [`research/integrator/math-fixture.json`](research/integrator/math-fixture.json).
- **We do NOT claim:** that strict propriety makes the whole capital-allocation game truthful (curators can influence the pool, rebalance, or open new identities); that time-weighting is the paper's theorem; or that the on-chain `ln` is exact. It is a fixed-point approximation tested against the Decimal fixture.

#### Bates and Granger (1969): combining forecasts

[*The Combination of Forecasts*](https://doi.org/10.1057/jors.1969.103), Journal of the Operational Research Society.

- **Establishes:** combining several individual forecasts can improve accuracy over relying on one.
- **EnsembleLP takes:** an explicit weighted linear combination of the current valid reveals, with one stored influence weight per curator.
- **Formula:**

  ```text
  W_S  = Σ P[i]                          i in valid set S
  q̄_k  = Σ (P[i] / W_S) · q[i,k]         i in S
  ```

  Integer largest-remainder apportionment makes the aggregate sum to exactly one WAD, with ties broken by roster index.
- **Code:** [`ForecastValidation.aggregate`](protocol/src/libraries/ForecastValidation.sol); it is called from the epoch flow in [`EnsembleEpochController.sol`](protocol/src/EnsembleEpochController.sol). The implemented roster is **two curators**; with one valid reveal that forecast is the aggregate.
- **Tests and evidence:** [`ForecastValidation.t.sol`](protocol/test/unit/ForecastValidation.t.sol) (canonical fixtures, unequal weights, deterministic largest remainder), [`EpochLifecycle.t.sol`](protocol/test/unit/EpochLifecycle.t.sol), `test_regression_aggregation_is_weighted_not_a_sum` in [`test_math_fixture.py`](tools/tests/test_math_fixture.py). Canonical Alice/Bob pool: `[0.10, 0.15, 0.30, 0.225, 0.225]`.
- **We do NOT claim:** that pooling improves accuracy here, or that this pool is optimal. The paper motivates combining; held-out evaluation is a planned falsification step ([MATH.md §9](MATH.md#9-falsification-plan)).

#### Clemen (1989): a review of combination methods

[*Combining Forecasts: A Review and Annotated Bibliography*](https://doi.org/10.1016/0169-2070%2889%2990012-5), International Journal of Forecasting.

- **Establishes:** a broad survey; simple combination schemes often perform well relative to more complex ones, and combinations must be evaluated out of sample.
- **EnsembleLP takes:** the design choice to keep aggregation a fixed, inspectable linear pool rather than an adaptive combiner, and the requirement for pre-registered comparison.
- **Formula:** none beyond the linear pool above.
- **Code and tests:** same as the pool; the comparator policy is in [MATH.md §4.6 and §9](MATH.md#46-discrete-rounding), and `test_brier_is_not_masquerading_as_the_selected_log_score` keeps alternatives from becoming hidden switches.
- **We do NOT claim:** that simple combination wins in this market; the survey is context, not a result we reproduce.

#### Stratigakos, Pineda and Morales (2025): decision-focused pooling

[*Decision-Focused Linear Pooling for Probabilistic Forecast Combination*](https://doi.org/10.1016/j.ijforecast.2024.11.006), International Journal of Forecasting.

- **Establishes:** linear pooling of probabilistic forecasts can be set up with the downstream decision, not only forecast score, in mind.
- **EnsembleLP takes:** the reminder that forecast quality and decision economics are different objectives, so the Vault never uses a score to price shares or fees.
- **Formula:** none adopted; no decision-focused optimizer is implemented.
- **Code and tests:** separation is enforced by construction: [`EnsembleScoring`](protocol/src/EnsembleScoring.sol) never touches Vault state, and Vault accounting ([`ReturnAccounting.sol`](protocol/src/libraries/ReturnAccounting.sol)) never reads a score. See [MATH.md §9](MATH.md#9-falsification-plan).
- **We do NOT claim:** any result from the paper's experiments.

#### Freund and Schapire (1997): Hedge and exponential weights

[*A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting*](https://doi.org/10.1006/jcss.1997.1504), Journal of Computer and System Sciences.

- **Establishes:** the Hedge multiplicative-weights update for online allocation over experts, with losses in `[0, 1]` and a regret bound against a fixed best expert.
- **EnsembleLP takes:** the multiplicative update `P · exp(-eta · loss)` on a *bounded* scalar loss, so one bad epoch cannot erase a curator.
- **Formula:**

  ```text
  loss_c = clip(-S_c, -D, D)                              eta = 0.2,  tau = 0.01,  D = 2
  B_c    = (1 - tau) · P_c · exp(-eta · loss_c) + tau · P_c
  P'_c   = B_c · W_S / Σ_{j in S} B_j                     missing members keep their exact stored weight
  ```

  `exp` is a bounded Taylor series (exponent limited to ±0.4), and the cumulative-boundary rounding policy fails the epoch rather than let a positive roster weight round to zero.
- **Code:** [`FixedPointScoring.updatedWeights`, `_unnormalizedWeight`, `expWad`](protocol/src/libraries/FixedPointScoring.sol); called by [`EnsembleScoring.score`](protocol/src/EnsembleScoring.sol) only when both reveals are valid.
- **Tests and evidence:** [`EnsembleScoring.t.sol`](protocol/test/unit/EnsembleScoring.t.sol) (canonical weights within 512 WAD units of the Decimal reference, one-valid no change, rounding-vanish revert), [`ScoringLifecycle.t.sol`](protocol/test/integration/ScoringLifecycle.t.sol) (missing, consecutive missing and re-entry use exact stored weights), `test_regression_higher_score_gain_after_exponential_update` in [`test_math_fixture.py`](tools/tests/test_math_fixture.py), and the retained wrong-sign artifact [`math-fixture-negative-sign-error.md`](research/integrator/math-fixture-negative-sign-error.md).
- **Worked fixture (synthetic, not market data):** with `y = [0.05, 0.15, 0.40, 0.25, 0.15]` and equal priors, Alice scores `0.13863` and Bob `0.00110`, so the weights move `0.5 / 0.5 → 0.50681 / 0.49319`. See [MATH.md §4.3](MATH.md#43-a-common-synthetic-example).
- **We do NOT claim:** a **no-regret guarantee**. The paper's bound assumes fixed experts and losses in `[0, 1]`; EnsembleLP has clipping, a mixing term `tau`, dynamic AUM, missing reveals, a two-curator roster and fixed-point approximation. The update is a bounded influence rule, not a proved learner.

#### Littlestone and Warmuth (1994): weighted majority

[*The Weighted Majority Algorithm*](https://doi.org/10.1006/inco.1994.1009), Information and Computation.

- **Establishes:** the classical multiplicative-weights scheme that penalizes experts by mistakes, the lineage Hedge generalizes.
- **EnsembleLP takes:** context only. Influence is reduced multiplicatively for poor calibration, with no majority vote and no thresholding.
- **Formula, code and tests:** the Hedge-style update above.
- **We do NOT claim:** the mistake bound or any weighted-majority guarantee.

### B. Uniswap protocol designs

#### Uniswap v3 Core (2021): concentrated liquidity

[*Uniswap v3 Core*](https://app.uniswap.org/whitepaper-v3.pdf), Adams, Zinsmeister, Salem, Keefer, Robinson. Whitepaper PDF, not on arXiv.

- **Establishes:** liquidity `L` concentrated between ticks `[a, b)`, with token amounts determined by the price position relative to the range.
- **EnsembleLP takes:** five fixed ranges on a pre-commit tick grid, and the rule that token amounts, not probabilities, decide feasibility.
- **Formula:**

  ```text
  P_a ≤ P < P_b:   Δx = L(1/√P − 1/√P_b),   Δy = L(√P − √P_a)
  L_i(λ) = floor(LProbe_i · λWad · qWad_i / 1e36)        maximal integer λ in a proven finite domain
  ```

- **Code:** [`AllocationMath.sol`](protocol/src/libraries/AllocationMath.sol) (amounts come from the **pinned `v4-core` routines**, not hand-copied formulas), [`OccupancyMath.binForTick`](protocol/src/libraries/OccupancyMath.sol), [`DirectPositionRegistry.fiveBinCuts`](protocol/src/libraries/DirectPositionRegistry.sol). Algorithm in [docs/ALLOCATION.md](docs/ALLOCATION.md).
- **Tests and evidence:** [`AllocationMath.t.sol`](protocol/test/unit/AllocationMath.t.sol) (pinned orientation at exact boundaries, lambda formula vs a fraction oracle, maximality with exact inventory), [`OccupancyMath.t.sol`](protocol/test/unit/OccupancyMath.t.sol), [`FiveRangeAllocationLifecycle.t.sol`](protocol/test/integration/FiveRangeAllocationLifecycle.t.sol).
- **We do NOT claim:** that "maximal" means economically optimal, or any fee, impermanent-loss or LP-return result. Maximal refers only to the integer `lambda` in that domain.

#### Uniswap v4 Core (2024): singleton, hooks and flash accounting

[*Uniswap v4 Core*](https://app.uniswap.org/whitepaper-v4.pdf), Adams, Salem, Zinsmeister, Reynolds, Adams, Pote, Toda, Henshaw, Williams, Robinson. Whitepaper PDF, not on arXiv. Companion docs: [Hooks](https://developers.uniswap.org/docs/protocols/v4/concepts/hooks), [Flash Accounting](https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting).

- **Establishes:** a singleton `PoolManager`, hook callbacks at pool lifecycle points, and flash accounting where `unlock` callbacks settle net deltas.
- **EnsembleLP takes:** the hook as a minimal **occupancy meter** (`afterSwap` only, no return delta), and the router as a bounded `unlock` caller that opens, reduces, collects and exits direct core positions.
- **Formula:**

  ```text
  T   = observationEndsAt − observationStartedAt > 0
  y_k = elapsedSeconds_k / T,     Σ elapsedSeconds_k = T
  ```

  For each interval the hook credits elapsed seconds to the bin of the **previous** tick, then records the new tick; close flushes the last interval once to the exclusive end.
- **Code:** [`EnsembleHook.afterSwap` and `_flushObservation`](protocol/src/EnsembleHook.sol), [`EnsembleRouter.sol`](protocol/src/EnsembleRouter.sol), [`DirectPositionRegistry.sol`](protocol/src/libraries/DirectPositionRegistry.sol), occupancy apportionment in [`FixedPointScoring.apportionOccupancy`](protocol/src/libraries/FixedPointScoring.sol).
- **Tests and evidence:** [`OccupancyLifecycle.t.sol`](protocol/test/integration/OccupancyLifecycle.t.sol) (pre-swap interval attribution, same-timestamp swaps, no-swap close), [`DirectPositionLifecycle.t.sol`](protocol/test/integration/DirectPositionLifecycle.t.sol), `DirectExit*.t.sol`, [`Toolchain.t.sol`](protocol/test/Toolchain.t.sol), the approved core demo, and the [live three-chain lifecycle](docs/TESTNET.md).
- **We do NOT claim:** that the whitepaper's architecture implies EnsembleLP is secure. The pinned source and project tests are the implementation evidence, and there is no independent audit.

### C. LP economics: what bounds our claims

These papers are why the README keeps **forecast calibration and LP economics separate**. None is computed on chain; they define the measurement questions and the claims we refuse to make.

#### Milionis, Moallemi, Roughgarden and Zhang (2022): loss-versus-rebalancing

[*Automated Market Making and Loss-Versus-Rebalancing*](https://arxiv.org/abs/2208.06046), arXiv 2208.06046.

- **Establishes:** LP returns decompose into a beta-like market-exposure part and an alpha-like part, accrued fees minus losses to arbitrageurs (LVR).
- **EnsembleLP takes:** the discipline of separating market exposure, fees and adverse selection when judging an LP, so a forecast score is never read as LP alpha.
- **Formula:** none on chain. LVR is **not** used as a forecast score.
- **Code and evidence:** [MATH.md §7 to §9](MATH.md#7-adverse-selection-markouts) and [docs/EVALUATION.md](docs/EVALUATION.md); the Vault keeps actual NAV and a passive benchmark apart in [`ReturnAccounting.sol`](protocol/src/libraries/ReturnAccounting.sol).
- **We do NOT claim:** any LVR reduction or positive LP alpha.

#### Sadeghi, Liu, Moallemi, Wan and Zhu (2026): markouts and the active-passive gap

[*Not All LPs Are Equal: The Active-Passive Gap in Automated Market Maker Liquidity Provision*](https://arxiv.org/abs/2609.37963), arXiv 2609.37963.

- **Establishes:** an active-passive comparison of LPs built on markouts: a positive markout means the pool received more value than it delivered at later reference prices, a negative one is a short-horizon adverse-selection loss.
- **EnsembleLP takes:** the signed-delta markout as a *diagnostic*, and the rule that normalized per-liquidity measures are never mixed with per-share NAV or HODL value without restating capital.
- **Formula (diagnostic, MATH.md §7):**

  ```text
  m(h) = Σ_i ( received_i · mark_i,h − paid_i · mark_i,h ),    received_i = max(−d_i, 0),  paid_i = max(d_i, 0)
  ```

- **Code and evidence:** specified and tested only as documented synthetic arithmetic in [MATH.md §6.3 and §7](MATH.md#63-passive-lp-reference-measures); no markout is computed on chain and no empirical result is reproduced.
- **We do NOT claim:** that markouts are NAV or fee inputs, or that EnsembleLP is an "active LP" in the paper's sense.

#### Milionis, Wan and Adams (2023): FLAIR

[*FLAIR: A Metric for Liquidity Provider Competitiveness in Automated Market Makers*](https://arxiv.org/abs/2306.09421), arXiv 2306.09421.

- **Establishes:** FLAIR (fee liquidity-adjusted instantaneous returns) supplements LVR by measuring competitiveness against other liquidity.
- **EnsembleLP takes:** context that fee capture depends on competing liquidity, so a changed depth is not a causal counterfactual.
- **Formula, code and tests:** none; no FLAIR value is computed. The replay caveat is in [MATH.md §5.2](MATH.md#52-rebalancing-cost-and-causal-scope).
- **We do NOT claim:** any fee-capture or competitiveness result.

#### Fan, Marmolejo-Cossio, Moroz, Neuder, Rao and Parkes (2021): strategic liquidity provision

[*Strategic Liquidity Provision in Uniswap v3*](https://arxiv.org/abs/2106.12033), arXiv 2106.12033.

- **Establishes:** optimal range choice trades fee income against adverse selection and the cost of liquidity reallocation.
- **EnsembleLP takes:** the cost framing behind the optional move gate, `C(move) = settle + gas + swap + slippage + automation + adverse selection`, and the choice to **reject** an infeasible plan atomically instead of improvising.
- **Formula:** the cost sum in [MATH.md §5.2](MATH.md#52-rebalancing-cost-and-causal-scope) is a specification, not an optimizer.
- **Code and tests:** infeasible or unaffordable plans revert with no observation: [`AllocationMath.sol`](protocol/src/libraries/AllocationMath.sol) (`InfeasiblePlan`, `PlanNotMaximal`) and [`AllocationMath.t.sol`](protocol/test/unit/AllocationMath.t.sol).
- **We do NOT claim:** the paper's optimization results transfer to this mechanism.

#### Belokon and Berezovskiy (2026): microstructure with concentrated liquidity

[*A game-theoretic analysis of the market microstructure in decentralized exchanges with concentrated liquidity*](https://arxiv.org/abs/2610.28863), arXiv 2610.28863 (the local packet also calls it "Market Microstructure in Concentrated-Liquidity DEXs").

- **Establishes:** under exogenous order flow and a per-unit-capital rebalancing cost `g > 0`, range width and rebalancing frequency trade off.
- **EnsembleLP takes:** a caution. The five-bin grid is **fixed before commit** and its width is a parameter, not a derived optimum, because results under exogenous flow and a per-capital rebalancing cost do not carry over to exact tick fees and gas.
- **Formula, code and tests:** none from the paper; grid identity is enforced by [`OccupancyMath.t.sol`](protocol/test/unit/OccupancyMath.t.sol) and the grid hash bound into every commitment ([`ForecastValidation.t.sol`](protocol/test/unit/ForecastValidation.t.sol) `test_commitmentBindsGridHash`).
- **We do NOT claim:** an optimal width or hedge frequency.

#### Gu, Kagan, Sun, Wu and Xu (2026): when do prophets profit?

[*When do prophets profit in prediction markets?*](https://arxiv.org/abs/2607.06166), arXiv 2607.06166.

- **Establishes:** a forecast treated as ground truth (for example by a Kelly-style bettor) can lose when the forecast is off, so being a good predictor does not guarantee profit.
- **EnsembleLP takes:** the core boundary of this project. A relative log score measures calibration only; the Vault never prices shares, fees or influence from profit, and `rho = 0`.
- **Formula:** none.
- **Code and evidence:** score and accounting live in separate contracts ([`EnsembleScoring`](protocol/src/EnsembleScoring.sol) vs [`ReturnAccounting`](protocol/src/libraries/ReturnAccounting.sol)); the boundary is repeated in [SECURITY.md](SECURITY.md) and [docs/EVIDENCE.md](docs/EVIDENCE.md).
- **We do NOT claim:** any prediction-market strategy, or that curator accuracy produces LP profit.

### D. Accounting and vault standards

#### GIPS Handbook (3rd edition, 2012): flow-aware returns

[*GIPS Standards Handbook for Firms*](https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf), GIPS Foundation.

- **Establishes:** firms must value portfolios on the date of external cash flows and use a time-weighted rate of return, or an appropriate approximation, that adjusts for them.
- **EnsembleLP takes:** a TWR-inspired pattern. Actual vault shares and a synthetic passive-benchmark share supply each change **once** per deposit, from the common pre-flow NAV.
- **Formula:**

  ```text
  actualMint    = floor(flowQuoteAtomic · actualSupplyPre    / actualNavPre)
  syntheticMint = floor(flowQuoteAtomic · benchmarkSupplyPre / benchmarkNavPre)       one full-precision division each
  ```

- **Code:** [`ReturnAccounting.inceptionDeposit` and `laterDeposit`](protocol/src/libraries/ReturnAccounting.sol), [`Inventory.sol`](protocol/src/libraries/Inventory.sol), [`EnsembleVault.sol`](protocol/src/EnsembleVault.sol).
- **Tests and evidence:** [`ReturnAccounting.t.sol`](protocol/test/unit/ReturnAccounting.t.sol) (non-divisible NAV, single floor), [`Inventory.t.sol`](protocol/test/unit/Inventory.t.sol), [`TwoAssetDeposit.t.sol`](protocol/test/integration/TwoAssetDeposit.t.sol), the integrated Vault demo evidence.
- **We do NOT claim:** GIPS compliance or certification; the standard is a conceptual reference only.

#### ESMA performance-fee guidelines (2020): high-water mark

[*Guidelines on performance fees in UCITS and certain types of AIFs*](https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf), ESMA34-39-992.

- **Establishes:** the definition used here: the high-water mark (HWM) is the highest NAV per share or unit.
- **EnsembleLP takes:** vocabulary and a fail-closed rule. The active fee parameter is `rho = 0`; the comparator and HWM are *unavailable*, never zero, if any mark is missing, stale or incompatible.
- **Code and tests:** [`EnsembleVault.sol`](protocol/src/EnsembleVault.sol); `test_rhoIsZeroHwmUnavailableAndNoERC4626SingleAssetAPI` in [`TwoAssetDeposit.t.sol`](protocol/test/integration/TwoAssetDeposit.t.sol) and [`DirectExitComparator.t.sol`](protocol/test/integration/DirectExitComparator.t.sol).
- **We do NOT claim:** regulatory compliance in any jurisdiction. There is no fee mint, crystallization or HWM advancement path.

#### ERC-4626 (pinned text): the single-asset boundary

[*ERC-4626: Tokenized Vaults*](https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md), canonical text at the pinned commit.

- **Establishes:** a vault standard for a **single underlying** ERC-20.
- **EnsembleLP takes:** a boundary. The Vault uses an explicit two-token share and redemption model, so it deliberately exposes no single-asset ERC-4626 API.
- **Code and tests:** [`EnsembleVault.sol`](protocol/src/EnsembleVault.sol), [`TwoAssetDeposit.t.sol`](protocol/test/integration/TwoAssetDeposit.t.sol), direct-exit suites.
- **We do NOT claim:** ERC-4626 conformance or integrability with ERC-4626 tooling.

### E. Read and deliberately not adopted

Each of these was read and recorded so that the absence of the feature is a documented decision, not an omission. None is implemented.

| Source | Authors | Year | Link | Why it is not in the runtime |
|---|---|---:|---|---|
| *Verification of Forecasts Expressed in Terms of Probability* | Glenn W. Brier | 1950 | [DOI](https://doi.org/10.1175/1520-0493%281950%29078%3C0001:VOFEIT%3E2.0.CO%3B2) | Quadratic score is a study comparator, not a hidden switch ([test](tools/tests/test_math_fixture.py)) |
| *Bayesian Model Averaging for Linear Regression Models* | Adrian E. Raftery, David Madigan, Jennifer A. Hoeting | 1997 | [DOI](https://doi.org/10.1080/01621459.1997.10473615) | Model-uncertainty comparator; not the selected online rule |
| *High-frequency trading in a limit order book* | Marco Avellaneda, Sasha Stoikov | 2008 | [DOI](https://doi.org/10.1080/14697680701381228) | Needs reservation-price and arrival models that the allocator does not have |
| *Portfolio Selection with Transaction Costs* | M. H. A. Davis, A. R. Norman | 1990 | [DOI](https://doi.org/10.1287/moor.15.4.676) | No-trade-region theory; no continuous-control optimum is claimed |
| *Portfolio Selection* | Harry Markowitz | 1952 | [DOI](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x) | No covariance or mean estimates; an optimizer would be decorative |
| *Optimization of Conditional Value-at-Risk* | R. Tyrrell Rockafellar, Stanislav Uryasev | 2000 | [DOI](https://doi.org/10.21314/jor.2000.038) | Needs a defended scenario set; no CVaR safety claim |
| *Shadow prices and well-posedness in the problem of optimal investment and consumption with transaction costs* | Jin Hyuk Choi, Mihai Sirbu, Gordan Zitkovic | 2012 | [arXiv 1204.0305](https://arxiv.org/abs/1204.0305) | Extra transaction-cost theory; not a basis for the allocation equation |

### Reading the evidence honestly

| Label | Meaning here |
|---|---|
| Adapted | A paper's idea shaped a rule; the rule and its rounding are EnsembleLP's own and need their own review |
| Context | Informed measurement, limits or a rejected design; no code depends on it |
| Executed | Named local tests, replays or Sepolia transactions exercise the implementation |
| Not claimed | No novelty proof, no reproduced empirical result, no APY, no strategy-proofness, no no-regret guarantee, no audit |

Sources that informed rejected or deferred designs (Chainlink feeds, Reactive Omni, the Uniswap LP API) are listed in [docs/RESEARCH-FOUNDATIONS.md](docs/RESEARCH-FOUNDATIONS.md#deferred-and-rejected-integrations).

## Decide, then learn

1. **Decide.** Each curator supplies a positive five-bin distribution: `far-below`, `below`, `center`, `above`, `far-above`. A commitment binds the forecast to the chain, pool, epoch, grid, roster and curator before the outcome is known.
2. **Apply.** Valid reveals are combined with stored weights. A deterministic planner converts the aggregate target into exact tick ranges, liquidity and token amounts. Invalid or unaffordable plans do not start an observation.
3. **Learn.** During the active window, the minimal `afterSwap` hook assigns elapsed time to the previously occupied bin. At close, valid forecasts receive a relative logarithmic score and a bounded weight update.
4. **Inspect.** The Vault tracks two-token inventory and shares separately from benchmark values. Local runners retain receipts, readbacks, runtime code and artifacts for offline checks and a fresh owned-chain replay.

The frontend on `main`, and the hosted Azure app, are the **synthetic/local forecast studio**. That studio demonstrates editing and aggregation through a real local HTTP path. It is not connected to the protocol runner, a wallet, a chain or an economic data feed. The connect, commit, reveal, and swap UI for all three testnets is [pull request #20](https://github.com/guglxni/ensemble-lp/pull/20). That pull request is not merged, and the hosted site does not serve it. The deployed epoch 2 addresses are in [Status on 2026-12-04](#status-on-2026-12-04) and on [pull request #22](https://github.com/guglxni/ensemble-lp/pull/22).

## Current status

The judge-facing picture is [Status on 2026-12-04](#status-on-2026-12-04). The table below is the retained local acceptance record. It is not a mainnet launch, an audit, an open commit surface, or a proven Reactive finalize.

| Area | Current state | Evidence |
|---|---|---|
| Protocol | Local Hook, Router, Scoring, allocation, Vault and direct-exit implementation accepted through HOOK-5B | [Acceptance](verification/HOOK-5B-ACCEPTANCE.md) · [manifest](verification/HOOK-5B-REVIEW-MANIFEST-03.json) |
| Core lifecycle demo | Approved for the owned local-Anvil core path, including fresh replay and independent artifact recomputation | [Final authentication review](verification/HOOK-6-DEMO-REVIEW-04.md) |
| Integrated Vault demo | Real K0/K1/K5 run and fresh replay, plus 14,708 executed evidence mutations across 190 categories; **final integrated-demo review is in progress** | [Candidate manifest](verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-06.json) · [repair receipt](verification/HOOK-6-VAULT-DEMO-TOOLING-REPAIR-04.md) |
| Recorded test suites | 288 Forge tests, 77 helper tests, 17 core-demo regressions and 86 Vault-demo Python tests | [Suite inventory](verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-06.json) |
| Web interface | `main` and the hosted Azure app are the synthetic studio. The three-chain wallet UI is [pull request #20](https://github.com/guglxni/ensemble-lp/pull/20) and is not what the hosted site serves | [UI boundary](frontend/src/components/AppShell.tsx) · [status](#status-on-2026-12-04) |
| Public testnets | Historical v1 lifecycle on Ethereum Sepolia, Base Sepolia and Unichain Sepolia (30 transactions each, all succeeded). Those hooks are finalized; visitors cannot commit on them. Open-roster epoch 2 is in `COMMIT` | [Live deployments](docs/TESTNET.md) · [run summaries](deployments) · [status](#status-on-2026-12-04) |
| Reactive keeper | Judge RC `0x86B17Bf9eA1029dE5974f7e460dAcf5860100553` is deployed and paused. A separate Unichain v1 proof was callback-closed and callback-finalized, and that finalize is not fully attested. [Pull request #8](https://github.com/guglxni/ensemble-lp/pull/8) is not merged | [Status](#status-on-2026-12-04) |
| Root license | MIT. v1 Solidity sources stay `UNLICENSED` because review hashes bind them ([#19](https://github.com/guglxni/ensemble-lp/pull/19); SPDX headers unchanged) | [LICENSE](LICENSE) · [protocol/NOTICE.md](protocol/NOTICE.md) |

Test counts come from the retained execution records; run the commands under [Tests](#tests) for current numbers. The integrated candidate manifest is not a final acceptance receipt; independent specification and quality/security review remain in progress.

## Architecture

![EnsembleLP architecture](assets/diagrams/architecture.png)

The main contracts have narrow roles:

- `EnsembleHook` owns epoch state, commitments, reveals, the fixed pool/grid identity, occupancy and finalization.
- `EnsembleScoring` computes occupancy-normalized relative log scores and bounded weight updates for valid reveals.
- `EnsembleRouter` owns direct v4 core positions and executes bounded unlock, settlement, collection and exit operations.
- `EnsembleVault` handles two-token deposits, actual and synthetic share supplies, inventory evidence, and partial or full exits.
- Pinned Uniswap `PoolManager` provides the real pool, position and swap execution used by the local demos.

```mermaid
flowchart LR
    A[Curator q + salt] --> B[Commit]
    B --> C[Reveal and validate]
    C --> D{Valid cohort?}
    D -- No --> X[No applied forecast or score]
    D -- Yes --> E[Aggregate five bins]
    E --> F{Allocation feasible and on time?}
    F -- No --> Y[Atomic rejection; no observation]
    F -- Yes --> G[Router applies direct v4 positions]
    G --> H[ACTIVE: previous-tick occupancy]
    H --> I[Close and flush exclusive end]
    I --> J[Score valid reveals]
    J --> K[Persist bounded next-epoch weights]
    K -.-> E
```

### Forecast aggregation

For curator `c` and bin `k`, let `q[c,k]` be a positive WAD probability and let `P[c]` be its stored influence. For the valid set `S`, allocation uses:

```text
W_S = Σ P[i]                         for i in S
q̄_k = Σ (P[i] / W_S) · q[i,k]        for i in S
```

Integer apportionment makes the aggregate sum exactly one WAD, with deterministic index-order tie breaking. A missing or invalid reveal keeps its stored weight and has no score. With no valid reveal, there is no aggregate, applied forecast or scored epoch. With one valid reveal, that forecast supplies the current aggregate while missing members' stored weights remain unchanged.

### Occupancy

Observation starts only after successful allocation. For each interval, the hook attributes elapsed seconds to the bin containing the **previous** tick, then records the new tick. Close flushes the final interval once to the exclusive end:

```text
T   = observationEndsAt - observationStartedAt > 0
y_k = elapsedSeconds_k / T
Σ elapsedSeconds_k = T
```

Setup, commit, reveal and pre-application time never enter `y`. Missing or incomplete observation remains unavailable rather than becoming a zero vector.

### Scoring and influence

Against reference distribution `q0`, the time-weighted relative log score is:

```text
S_c = Σ_k y_k · ln(q_c,k / q0,k)
loss_c = clip(-S_c, -D, D)
B_c = (1 - tau) · P_c · exp(-eta · loss_c) + tau · P_c
```

Valid members are normalized within their pre-existing valid-set weight `W_S`; missing members retain their exact stored weights. Fixed-point approximations are tested against the Decimal fixture. The score is a calibration signal, not a no-regret, strategy-proofness or LP-return guarantee.

![Forecast lifecycle](assets/diagrams/forecast-lifecycle.png)

### Deterministic allocation

The five ranges share the grid fixed before commit. The planner uses the pinned v4 amount routines, current `sqrtPriceX96`, token decimals, measured balances and explicit reserves. It finds a positive per-range probe, then fits a maximal integer `lambdaWad` in a finite proven domain:

```text
L_i(lambda) = floor(LProbe_i · lambdaWad · qWad_i / 1e36)
```

The Router verifies the complete ordered plan, including source identity, reserves, amounts, salts, limits and residuals, before applying it atomically. “Maximal” refers only to integer lambda in that domain. It does not mean economically optimal.

![Five-range allocation](assets/diagrams/allocation.png)

### Vault and direct exit

Deposits use exact two-token atomic flows and valid pre-flow NAV/supply. Later shares are minted with one full-precision division:

```text
actualMint = floor(flowQuoteAtomic · actualSupplyPre / actualNavPre)
```

The synthetic passive benchmark has its own supply and basket. Neither benchmark units nor high-water-mark values are spendable inventory. The active performance-fee parameter is `rho = 0`.

For exit, the Vault and Router snapshot ordered positions, free cash, supported claims and named obligations. They reduce and collect direct v4 positions, keep principal separate from fees, reconcile every token leg, and burn shares only after successful settlement. A full exit must leave no omitted supported asset or unsettled obligation. Technical exit does not depend on a forecast, score, oracle or callback, but unsupported or mismatched inventory fails atomically.

![Vault deposit and direct exit](assets/diagrams/vault-exit.png)

## Live testnet deployment

These addresses are the **finalized v1 hooks**. Each has a fixed two-curator roster. Visitors cannot commit on them. They are historical evidence. The open judge roster is epoch 2, still in `COMMIT`, with addresses in [Status on 2026-12-04](#status-on-2026-12-04).

The recorded core lifecycle ran end to end on **three public testnets** against each chain's canonical Uniswap v4 `PoolManager`. Two curators committed and revealed five-bin forecasts, the planner applied five direct v4-core positions, two real swaps moved the pool while the hook recorded tick occupancy, and the epoch was scored, finalized and unwound. Every lane is an independent deployment; nothing is shared across chains.

Deployer [`0x503906a0743D146cb0202b7De09e1218bd05285d`](https://sepolia.etherscan.io/address/0x503906a0743D146cb0202b7De09e1218bd05285d). Curators [`0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC`](https://sepolia.etherscan.io/address/0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC) and [`0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F`](https://sepolia.etherscan.io/address/0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F).

| Lane | Chain ID | `EnsembleHook` | Transactions | Succeeded |
|---|---|---|---:|---:|
| Ethereum Sepolia | `11155111` | [`0xD519E52279248fa5D1e64B9201535C295fBB8040`](https://sepolia.etherscan.io/address/0xD519E52279248fa5D1e64B9201535C295fBB8040) | 30 | 30/30 |
| Base Sepolia | `84532` | [`0x26E1868D9A037C642DC85e9f96874Bb9858d4040`](https://sepolia.basescan.org/address/0x26E1868D9A037C642DC85e9f96874Bb9858d4040) | 30 | 30/30 |
| Unichain Sepolia | `1301` | [`0xecAC20969ABf12542B1B5F28aF4931f3bE464040`](https://sepolia.uniscan.xyz/address/0xecAC20969ABf12542B1B5F28aF4931f3bE464040) | 30 | 30/30 |

Ethereum Sepolia detail:

| Contract | Address |
|---|---|
| `EnsembleHook` (AFTER_SWAP only, CREATE2-mined) | [`0xD519E52279248fa5D1e64B9201535C295fBB8040`](https://sepolia.etherscan.io/address/0xD519E52279248fa5D1e64B9201535C295fBB8040) |
| `EnsembleRouter` | [`0x810fa240b2a644da1e5a8bc6C9C06136E94ef164`](https://sepolia.etherscan.io/address/0x810fa240b2a644da1e5a8bc6C9C06136E94ef164) |
| `EnsembleScoring` | [`0xe5B6E5f83525dB11Aa2DC6D63C2A01AD2D690EBB`](https://sepolia.etherscan.io/address/0xe5B6E5f83525dB11Aa2DC6D63C2A01AD2D690EBB) |
| Demo token0 / token1 | [`0x3E3Cf50F76E3d387b3130a0901E8f1D834f13683`](https://sepolia.etherscan.io/address/0x3E3Cf50F76E3d387b3130a0901E8f1D834f13683) / [`0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA`](https://sepolia.etherscan.io/address/0x6f1B7D37259D8dEbCC9690e966Ba9588cB494DAA) |

Pool ID `0x9461cd3386aa9d0d945ef3737095b4bb00d5530f899bdd98f2d50528578b69d6`. Addresses, pool IDs, every transaction, block and gas figure for all three lanes are on the generated [live deployment page](docs/TESTNET.md).

Honest boundaries: tokens are disposable mintable mocks, price marks are owner-supplied demo inputs, and the swap helper in these historical lanes is a minimal unlock-callback router. That helper is separate from the public swap routers in [Status on 2026-12-04](#status-on-2026-12-04). The Vault/direct-exit path is covered by the local evidence, not by this testnet run. A fork rehearsal is part of the process but is not sufficient on its own: Sepolia prices contract creation several times higher than Forge's local EVM, which the runner handles by using node-side gas estimation (details on the live page).

The commands below reproduce or inspect the recorded historical lanes. They are not an open commit path, and running them broadcasts real testnet transactions. Visitors cannot commit on the finalized v1 hooks.

```bash
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --fork     # rehearse on an owned Anvil fork
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --live     # real testnet transactions
python3 -m tools.testnet_live.lane --lane ethereum-sepolia --verify   # receipts + finalized-head check
```

## Evidence and replay

`demo/vault/` contains the integrated candidate run. `demo/vault-replay/` contains a separately generated fresh-chain run. The trees do not overlap.

Offline `verify` checks schema, hashes, decoded state, accounting and artifact consistency without starting a chain. Fresh `replay` starts a separate owned Anvil, submits the captured transactions, and compares raw receipts, blocks, runtime code and historical reads. That distinction matters: offline consistency alone does not authenticate arbitrary chain data.

![Evidence and replay](assets/diagrams/evidence-replay.png)

```mermaid
flowchart LR
    A[Owned local run] --> B[Evidence + exact artifacts]
    B --> C[Offline internal-consistency verify]
    B --> D[Fresh owned-Anvil replay]
    C --> E[Compare declared projection]
    D --> E
    E --> F[Replay report]
    F --> G[Evidence-derived mutation controls]
    G --> H[Independent review boundary]
```

The integrated candidate record includes 37 stages, 75 transactions and receipts, 791 readbacks, 16 deployed runtimes, 36 negative results and the executed evidence-mutation cases summarized in the status table (the manifest linked below is the earlier 13,608-case candidate; the status table cites the later 14,708-case manifest). These are local implementation facts, not target-chain gas, production security, oracle authenticity or economic results. See the [candidate manifest](verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-03.json) for exact hashes and scope.

## Integration and sponsor research

The [multi-chain and Reactive research](verification/HOOK-8-MULTICHAIN-REACTIVE-RESEARCH.md) verifies the official v4 deployment surface and Reactive's historical UHI8/UHI9 prize relationships. It recommends independent per-chain deployments, with Base Sepolia as the first additional Reactive-compatible testnet. Keeper and adapter sources are in `protocol/src/reactive/`. The deployed judge reactive contract, the pause, and the Unichain v1 proof receipts are recorded in [Status on 2026-12-04](#status-on-2026-12-04). [Pull request #8](https://github.com/guglxni/ensemble-lp/pull/8) is not merged. There is no bridge, shared Vault, or fund-moving cross-chain coordination. The Unichain v1 callback finalize is not fully attested.

The [current UHI11 sponsor and track review](verification/HOOK-9-CURRENT-UHI11-SPONSOR-RESEARCH.md) verifies the **Active Management and Curation / Curated Liquidity** theme and separates current facts from historical sponsor results. It finds no evidence-based reason to put a partner integration on the critical path. The resulting [multiagent instruction pack](docs/agents/ENSEMBLELP-SPONSOR-INTEGRATIONS.md) and [Reactive MCP runbook](docs/agents/REACTIVE-MCP.md) describe an optional read-only monitoring path and the gates for a callback keeper. No Reactive MCP is connected for the 2026-12-04 keeper status. That status uses the published docs at [dev.reactive.network](https://dev.reactive.network). The runbook holds no keys and sends no transactions.

## Run locally

### Prerequisites

- Foundry `1.5.0-stable`, including `forge`, `anvil` and `cast`
- Solc `0.8.26`, available to Foundry in offline mode
- Python 3.10+ for the runners; the recorded integrated evidence used Python `3.12.6`
- Node.js and npm for the synthetic UI; the recorded setup uses Node `26.7.0` and npm `11.19.0`
- `git` and authenticated `gh` only for the initial dependency bootstrap
- For the testnet runner: encrypted Foundry keystores and Keychain-held passwords (see [tools/testnet_live/README.md](tools/testnet_live/README.md))

### Pinned protocol dependencies

| Dependency | Revision |
|---|---|
| `Uniswap/v4-core` | `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` |
| `foundry-rs/forge-std` | `15b2df92a05d4d2f76a06653872fefb287e0e01c` |
| Foundry | `1.5.0-stable`, commit `1c57854462289b2e71ee7654cd6666217ed86ffd` |
| Solidity / EVM | `0.8.26` / Cancun, via-IR, 200 optimizer runs |

The nested v4-core revisions are recorded in [`protocol/dependencies.lock.json`](protocol/dependencies.lock.json). Dependency checkouts are intentionally excluded from root Git so they cannot become accidental gitlinks.

From the repository root:

```bash
cd protocol

V4_SHA=bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6
test ! -e lib/v4-core
test "$(gh api "repos/Uniswap/v4-core/commits/$V4_SHA" --jq .sha)" = "$V4_SHA"
gh repo clone Uniswap/v4-core lib/v4-core
git -C lib/v4-core checkout --detach "$V4_SHA"
git -C lib/v4-core submodule update --init --recursive
test "$(git -C lib/v4-core rev-parse HEAD)" = "$V4_SHA"
test -z "$(git -C lib/v4-core status --short)"

FORGE_STD_SHA=15b2df92a05d4d2f76a06653872fefb287e0e01c
test ! -e lib/forge-std
test "$(gh api "repos/foundry-rs/forge-std/commits/$FORGE_STD_SHA" --jq .sha)" = "$FORGE_STD_SHA"
gh repo clone foundry-rs/forge-std lib/forge-std
git -C lib/forge-std checkout --detach "$FORGE_STD_SHA"
git -C lib/forge-std submodule update --init --recursive
test "$(git -C lib/forge-std rev-parse HEAD)" = "$FORGE_STD_SHA"
test -z "$(git -C lib/forge-std status --short)"
```

### Synthetic forecast studio

From the repository root:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt
npm --prefix frontend ci
```

Start the API in one terminal:

```bash
backend/.venv/bin/uvicorn backend.ensemblelp.api:app --host 127.0.0.1 --port 8000
```

Start Vite in another:

```bash
npm --prefix frontend run dev
```

Open the loopback URL printed by Vite. The UI's `SYNTHETIC / LOCAL ONLY` label is part of the product contract.

### Tests

Run Python checks from the repository root:

```bash
python3 -m unittest discover -s tools/tests -v
python3 -m unittest tools.demo.test_local_demo -v
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
backend/.venv/bin/python -m pytest backend/tests -q
npm --prefix frontend run test -- --run
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

Run Foundry checks separately from `protocol/`:

```bash
cd protocol
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

### Core demo

From the repository root:

```bash
python3 tools/demo/local_demo.py run
python3 tools/demo/local_demo.py verify
python3 tools/demo/local_demo.py replay
```

The core demo does not execute Vault deposits or exits. Its `run` command regenerates `demo/local/`; archive that directory first if the exact reviewed bytes must be preserved.

### Integrated Vault/direct-exit demo

Verify the retained original and fresh evidence from the repository root:

```bash
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
```

To generate new evidence, use fresh, non-overlapping scratch roots because the runner rejects preexisting output targets:

```bash
WORK="$(mktemp -d "${TMPDIR:-/tmp}/ensemblelp-vault.XXXXXX")"
python3 tools/vault_demo/local_vault_demo.py run --evidence "$WORK/vault/evidence.json"
python3 tools/vault_demo/local_vault_demo.py verify --evidence "$WORK/vault/evidence.json"
python3 tools/vault_demo/local_vault_demo.py replay --evidence "$WORK/vault/evidence.json" --fresh-evidence "$WORK/vault-replay/evidence.json"
python3 tools/vault_demo/local_vault_demo.py verify --evidence "$WORK/vault-replay/evidence.json"
```

The retained canonical roots remain `demo/vault/` and `demo/vault-replay/`; do not overwrite them to force a rerun. The optional mutation gate is expensive and must use the real public verifier/replay entrypoints:

```bash
python3 tools/vault_demo/local_vault_demo.py mutate --evidence "$WORK/vault/evidence.json"
```

All demo runners use owned loopback Anvil processes and unlocked local test accounts. They do not accept private keys, external RPC URLs, testnets or mainnet. Owner-supplied marks are local test inputs. See [docs/REPRODUCE.md](docs/REPRODUCE.md) for artifact rules, offline requirements and review policy.

## Repository map

| Path | Contents |
|---|---|
| `protocol/src/` | Hook, epoch controller, Router, Scoring, Vault, types and libraries |
| `protocol/test/` | Unit, integration, fuzz and adversarial Forge tests |
| `protocol/script/` | Local demo stage scripts and the testnet stage script (`TestnetDemo.s.sol`) |
| `tools/demo/` | Core owned-Anvil runner, verifier and replay tests |
| `tools/vault_demo/` | Integrated K0/K1/K5 runner, fresh replay and mutation driver |
| `tools/testnet_live/` | Testnet lane runner, OP-Stack bridge helper and live-page generator |
| `deployments/` | Retained live-run summaries and receipts per chain |
| `demo/local/` | Approved core-demo evidence and captured artifacts |
| `demo/vault/` | Integrated candidate evidence, logs, artifacts and mutation report |
| `demo/vault-replay/` | Separate fresh-chain integrated evidence and replay report |
| `backend/` | Deterministic synthetic FastAPI forecast/calibration service |
| `frontend/` | React/TypeScript synthetic forecast studio on `main`. The three-chain wallet UI is [pull request #20](https://github.com/guglxni/ensemble-lp/pull/20) and is not the hosted site |
| `assets/brand/` | Original five-bin logo and wide banner, SVG and PNG |
| `assets/diagrams/` | Architecture, lifecycle, allocation, Vault/exit and replay figures |
| `docs/` | Contract, allocation, integration, research and reproduction documents; start at [docs/README.md](docs/README.md) |
| `verification/` | Hash-bound reviews, manifests and citation ledgers |
| `research/` | Source registers and retained research metadata; nested checkouts are excluded |

## Contributing, security and license

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing behavior. Protocol changes need focused failing tests, real pinned-v4 integration where applicable, retained negative controls, and independent specification review followed by quality/security review. A contributor's green run is not self-approval.

Do not commit credentials, `.env` files, keystores, signing material, raw secret-scan reports or unrelated nested dependency checkouts. Never place private keys or passphrases in source, issues, logs or chat. Commits use the contributor's existing signing configuration; do not bypass a locked key.

Licensed under the [MIT License](LICENSE). Dependencies retain their own notices; see [`protocol/NOTICE.md`](protocol/NOTICE.md) and [`protocol/dependencies.lock.json`](protocol/dependencies.lock.json). Solidity sources under `protocol/` still carry the `SPDX-License-Identifier: UNLICENSED` headers from the reviewed baseline. They stay unchanged because the review manifests bind exact source hashes. [Pull request #19](https://github.com/guglxni/ensemble-lp/pull/19) records that boundary. Issue [#2](https://github.com/guglxni/ensemble-lp/issues/2) remains open. This change does not edit SPDX headers.
