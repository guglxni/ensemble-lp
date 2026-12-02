![EnsembleLP: Forecast the time. Inspect the liquidity.](assets/brand/ensemblelp-banner.png)

# EnsembleLP

[![CI](https://github.com/guglxni/ensemble-lp/actions/workflows/ci.yml/badge.svg)](https://github.com/guglxni/ensemble-lp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Solidity 0.8.26](https://img.shields.io/badge/solidity-0.8.26-363636)
![Uniswap v4 hook](https://img.shields.io/badge/uniswap-v4%20hook-ff007a)
![Ethereum Sepolia](https://img.shields.io/badge/testnet-Ethereum%20Sepolia-627eea)

EnsembleLP turns forecasts about where a Uniswap v4 pool's tick will spend time into an inspectable liquidity allocation. Curators commit to five probability bins before the observation window. The protocol aggregates valid reveals, fits at most five router-owned concentrated-liquidity positions, measures actual tick occupancy, and updates forecaster influence with a bounded scoring rule.

Forecast calibration and LP economics stay separate. A better score is not a claim of profit, and a chart is not evidence of a position.

> **Status:** the protocol is implemented and accepted through HOOK-5B, the core lifecycle demo is approved, and the **complete lifecycle has been executed on Ethereum Sepolia** against Uniswap's canonical v4 `PoolManager` (see [Live testnet deployment](#live-testnet-deployment)). The integrated Vault/direct-exit demo has local run, replay and mutation evidence with final review still in progress. This is **testnet software**: there is no mainnet deployment, no independent audit, and no economic-performance claim.

## Contents

- [Decide, then learn](#decide-then-learn)
- [Current status](#current-status)
- [Live testnet deployment](#live-testnet-deployment)
- [Architecture](#architecture)
- [Evidence and replay](#evidence-and-replay)
- [Research foundations](#research-foundations)
- [Run locally](#run-locally)
- [Repository map](#repository-map)
- [Contributing, security and license](#contributing-security-and-license)

## Decide, then learn

1. **Decide.** Each curator supplies a positive five-bin distribution: `far-below`, `below`, `center`, `above`, `far-above`. A commitment binds the forecast to the chain, pool, epoch, grid, roster and curator before the outcome is known.
2. **Apply.** Valid reveals are combined with stored weights. A deterministic planner converts the aggregate target into exact tick ranges, liquidity and token amounts. Invalid or unaffordable plans do not start an observation.
3. **Learn.** During the active window, the minimal `afterSwap` hook assigns elapsed time to the previously occupied bin. At close, valid forecasts receive a relative logarithmic score and a bounded weight update.
4. **Inspect.** The Vault tracks two-token inventory and shares separately from benchmark values. Local runners retain receipts, readbacks, runtime code and artifacts for offline checks and a fresh owned-chain replay.

The browser in `frontend/` is a **synthetic/local forecast studio**. It demonstrates editing and aggregation through a real local HTTP path. It is not connected to the protocol runner, a wallet, a chain or an economic data feed.

## Current status

| Area | Current state | Evidence |
|---|---|---|
| Protocol | Local Hook, Router, Scoring, allocation, Vault and direct-exit implementation accepted through HOOK-5B | [Acceptance](verification/HOOK-5B-ACCEPTANCE.md) · [manifest](verification/HOOK-5B-REVIEW-MANIFEST-03.json) |
| Core lifecycle demo | Approved for the owned local-Anvil core path, including fresh replay and independent artifact recomputation | [Final authentication review](verification/HOOK-6-DEMO-REVIEW-04.md) |
| Integrated Vault demo | Real K0/K1/K5 run and fresh replay, plus 14,708 executed evidence mutations across 190 categories; **final integrated-demo review is in progress** | [Candidate manifest](verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-06.json) · [repair receipt](verification/HOOK-6-VAULT-DEMO-TOOLING-REPAIR-04.md) |
| Recorded test suites | 288 Forge tests, 77 helper tests, 17 core-demo regressions and 86 Vault-demo Python tests | [Suite inventory](verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-06.json) |
| Web interface | Synthetic arithmetic and interface behavior only; execution and economics remain explicitly unavailable | [UI boundary](frontend/src/components/AppShell.tsx) |
| Public testnets | **Full core lifecycle executed on chain on Ethereum Sepolia, Base Sepolia and Unichain Sepolia** (30 transactions each, all succeeded; the finalized-head tally is regenerated on the live page) | [Live deployments](docs/TESTNET.md) · [run summaries](deployments) |
| Root license | MIT | [LICENSE](LICENSE) · dependency notices in [protocol/NOTICE.md](protocol/NOTICE.md) |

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

The full core lifecycle runs end to end on **three public testnets** against each chain's canonical Uniswap v4 `PoolManager`. Two curators commit and reveal five-bin forecasts, the planner applies five direct v4-core positions, two real swaps move the pool while the hook records tick occupancy, and the epoch is scored, finalized and unwound. Every lane is an independent deployment; nothing is shared across chains.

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

Honest boundaries: tokens are disposable mintable mocks, price marks are owner-supplied demo inputs, and the swap helper is a minimal unlock-callback router. The Vault/direct-exit path is covered by the local evidence, not by this testnet run. A fork rehearsal is part of the process but is not sufficient on its own: Sepolia prices contract creation several times higher than Forge's local EVM, which the runner handles by using node-side gas estimation (details on the live page).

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

## Research foundations

The mechanism adapts established work rather than claiming to reproduce its results:

| Idea | EnsembleLP use | Primary mapping |
|---|---|---|
| Strictly proper scoring | Relative logarithmic score over five occupancy bins | `FixedPointScoring`, `EnsembleScoring`, Decimal fixtures |
| Forecast combination | Linear pool over the current valid cohort | `ForecastValidation`, lifecycle and apportionment tests |
| Hedge / exponential weights | Bounded score-derived influence with explicit mixing | `FixedPointScoring`, missingness and rounding controls |
| Concentrated liquidity | Exact tick geometry, token amounts and direct core positions | Pinned `v4-core`, `AllocationMath`, Router integration tests |
| Flow-aware accounting | Separate actual and passive supplies around external flows | `ReturnAccounting`, `Inventory`, Vault tests |
| LP/LVR literature | Measurement questions and falsification boundaries, not yield evidence | Research register and separate economic ledger |

[Research foundations](docs/RESEARCH-FOUNDATIONS.md) gives exact titles, authors, URLs and the `idea → formula/algorithm → contract/library → tests/evidence` mapping. It also lists sources that informed rejected or deferred designs.

The [multi-chain and Reactive research](verification/HOOK-8-MULTICHAIN-REACTIVE-RESEARCH.md) verifies the official v4 deployment surface and Reactive's historical UHI8/UHI9 prize relationships. It recommends independent per-chain deployments, with Base Sepolia as the first additional Reactive-compatible testnet. No Reactive adapter, bridge, shared Vault, or fund-moving cross-chain coordination is implemented.

The [current UHI11 sponsor and track review](verification/HOOK-9-CURRENT-UHI11-SPONSOR-RESEARCH.md) verifies the **Active Management and Curation / Curated Liquidity** theme and separates current facts from historical sponsor results. It finds no evidence-based reason to put a partner integration on the critical path. The resulting [multiagent instruction pack](docs/agents/ENSEMBLELP-SPONSOR-INTEGRATIONS.md) and [Reactive MCP runbook](docs/agents/REACTIVE-MCP.md) define the optional monitoring path and the stricter gates for any future callback keeper. Reactive MCP is configured for read-only research and code assistance; it holds no keys and sends no transactions.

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
| `frontend/` | React/TypeScript synthetic forecast studio |
| `assets/brand/` | Original five-bin logo and wide banner, SVG and PNG |
| `assets/diagrams/` | Architecture, lifecycle, allocation, Vault/exit and replay figures |
| `docs/` | Contract, allocation, integration, research and reproduction documents; start at [docs/README.md](docs/README.md) |
| `verification/` | Hash-bound reviews, manifests and citation ledgers |
| `research/` | Source registers and retained research metadata; nested checkouts are excluded |

## Contributing, security and license

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing behavior. Protocol changes need focused failing tests, real pinned-v4 integration where applicable, retained negative controls, and independent specification review followed by quality/security review. A contributor's green run is not self-approval.

Do not commit credentials, `.env` files, keystores, signing material, raw secret-scan reports or unrelated nested dependency checkouts. Never place private keys or passphrases in source, issues, logs or chat. Commits use the contributor's existing signing configuration; do not bypass a locked key.

Licensed under the [MIT License](LICENSE). Dependencies retain their own notices; see [`protocol/NOTICE.md`](protocol/NOTICE.md) and [`protocol/dependencies.lock.json`](protocol/dependencies.lock.json). Solidity sources under `protocol/` still carry the `SPDX-License-Identifier: UNLICENSED` headers from the reviewed baseline; they are left unchanged on purpose because the review manifests bind exact source hashes. The repository license applies, and the headers will be aligned in a reviewed follow-up.
