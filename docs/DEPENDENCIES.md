---
document: ensemble-lp-dependencies
version: 0.1.0
scope: available tools versus unselected future product dependencies
---

# Toolchain and dependency contract

## 1. Tool availability observed on this Mac Mini

These commands were actually executed during the research pack's synthesis. Being installed is not proof that EnsembleLP has built or that an upstream repo is compatible:

| Tool | Actual observed output / path | Use for this pack |
|---|---|---|
| git | version 2.54.0, Apple Git-157, `/usr/bin/git` | No product checkout has been initialized here |
| gh | 2.97.0 (2026-07-31), `/opt/homebrew/bin/gh` | Actual read-only GitHub metadata and exact commit/source review |
| Python | 3.12.6, `/usr/local/bin/python3` | Reference-only Decimal fixture and documentation audit scripts; stdlib |
| node | v26.7.0, `/opt/homebrew/bin/node` | Available, **not** proof an SDK/runtime accepts this major version |
| npm | 11.19.0, `/opt/homebrew/bin/npm` | No product packages installed/selected |
| forge | 1.5.0-stable; tool commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; user `~/.foundry/bin/forge` | Available; no EnsembleLP Solidity/test execution |
| cast | same observed 1.5.0-stable/tool commit | Read-only/public RPC smoke belongs to the selected research pass only |
| anvil | same observed 1.5.0-stable/tool commit | Future local engine for actual v4 verification |

These are facts of this machine, not the MacBook or a future CI worker. Record exact effective executable/tool profile again at future implementation time; `foundry-rs/foundry` source HEAD is not equivalent to a tested release toolchain installation.

## 2. Proposed dependencies, not `npm install all`

| Layer | Proposed source / responsibility | Dependency boundary |
|---|---|---|
| Protocol | pinned Uniswap v4 core interface + exact Core library selections | Use immutable actual interfaces; every imported SPDX/license + dependencies resolved. Core mixed BUSL/MIT not blanket permission from other libraries. |
| Hook primitives | candidate OpenZeppelin `BaseHook` / selected settlement helpers | Exact coherent protocol revision; experimental upstream description not application audit; module caller/pool validation remains app work. |
| LP math | exact v4 math and selectively licensed Solady helpers if needed | Differential vectors, integer rounding/domain/gas limits; no APY from proper scoring formula. |
| Test runtime | already-available Foundry + selected forge-std dependency | Tests-real actual protocol no transfer of old test counts; CI created later. |
| App | proposed React/Vite + TypeScript + `viem` elementary data/transport/wallet adapters; ordinary semantic CSS | New app selection only after a requested coding build. No UI exists and no UI-themed branding endorsement is implied. |
| SDK | Uniswap `sdks/v4-sdk` at selected immutable revision and release | Needed for cross-check/SDK integration only, not accepted source version without per-package license review. |
| Optional server/API adapter | `fetch` or chosen backend HTTP client and secure local server key store; server-only provider API key | Proposed optional backend if actual authorized provider admission exists. No LP API REST call implemented/attempted with a project key. Never bundle key into frontend public app.[58] |
| RPC/index | user's authorized current provider, raw v4 reads/events primary; current official v4 subgraph optional secondary | Do not treat generic public pool read as product owned inventory. No verified Subgraph endpoint/subscriber integration here[54][57] |
| Valuation | officially selected current Chainlink feed interface; separate actual target-feed checks | Feed needs identity/pair/decimals/freshness; not occupancy truth and not fund permission. Optional if current target network unsupported |
| Automation | current Reactive Omni-shaped candidate or explicit manual/local deterministic fallback; choose one extension criterion | No previous-era RVM/hardcoded proxy path renamed as current. License/compiler/actual-chain must be resolved before integration[7][8] |
| Optional models | none mandated. Alice's edited input comes from actual curator/user action, not an LLM generated "alpha" | Any later agent/planner/model advisory can obtain no signature; q sources/commit/hash exactly who supplied them. x-agent-info is optional provider analytics not execution authority[45] |
| Future formal maths/economics | Python Decimal(s) plus selected independent high precision library, seeded/frozen deterministic fixture | Actual production numerical implementation fixed point and tolerance domain still required; generic paper abstract no parameter proof. |

## 3. Compiler/profile separation

The candidate v4 core source inspection chose Solidity **0.8.26**, Cancun and viaIR. **Inspect actual remappings/imports and selected OZ helper first**; core 0.8.26 plus template 0.8.30 are not claimed already compatible.

- **Protocol layer target:** `solc 0.8.26`, Cancun, with selected legacy/v4-core-compatible IR/optimizer profile, recorded in the eventual `foundry.toml`. Start from core's actual configuration and compile only a single named coherent EnsembleLP protocol profile before extending compiler domains.
- **Template:** current source investigated as 0.8.30. Don't change foreign source metadata or compiler as a shortcut; evaluate whether small recopied scaffold under its terms has needed nuance, then explicitly select a cohesive EnsembleLP protocol profile.
- **Reactive Omni:** actual inspected interface requires `^0.8.29`, so do not compile it through the 0.8.26 product profile. Use a separate adapter/ABI after license and protocol review, or omit it. Changing the critical hooks compiler for a network extension is not the route.
- **Solady:** root profile newer than protocol choice; selected library source may support the required base profile, but this must be compiled/tested without promise merely because other repos import it. Include bounded ln/exp/cast math and exact semantics as small vertical slices rather than a giant math import.
- **Frontend:** current v4 SDK package/library node engines from chosen immutable source; don't assume npm `'latest'`, current package's `^` range, frameworks or global Node v26.7.0 match each other. Record actual resolved peer and optional packages.

Examples below are planned future commands **before source exists**, to provide clear behavioral gate names:

```bash
# Only after checking actual docs, compiler cache/tool path and permitted workspace:
forge --version
forge config --json                    # require exact intended profile and compiler flags
forge build --sizes                    # product proof, only if actual source compiles
forge test --match-path test/unit/OccupancyMath.t.sol -vvv
```

A final zero process with only README or `foundry init` output is not code evidence. Non-product tooling tests under Python are deliberately independent.

## 4. Actual v4 SDK inspection source

The root `Uniswap/sdks` API returned no project-wide license metadata at latest observed HEAD `4a96e8c85e28e156634f1bccb206f49b4aa0bc61`; inspection tree identifies `sdks/v4-sdk` and a component `LICENSE` plus `package.json`. This is component evidence, not freedom to confuse primary repository licensure. See `research/integrator/sdks-relevant-tree.json`. Future compiler package adjustment requires actual version/dependency/source review under that component, including `sdks/v4-sdk/src/entities/position.ts` and V4 position planning/action types.[218]

Use this functionality cross-checked with canonical v4 state only where its exact `PoolKey`/network/version/currency/hook encoding matches:

- `priceTickConversions`/`tickMath`: bounds and converted price audit;
- `Position`: fixed-reference virtual liquidity and amount computations;
- `v4PositionPlanner` / call-data types when taking optional PositionManager path: exact permitted user/contract behavior and native/periphery obligations;
- API-generated dependent token amounts as *optional results*, never protocol proof if their owner/NFT semantics conflict with direct Ensembled LP ownership.

**Periphery-PositionManager and core-router owned positions are different objects**. SDK position structures' token0/token1 range/owner are not occupied by a bond on action access depth. Treat each position association actual smart-contract state. No SDK/GQL/ALMA/CrossLiquid names may be conflated with calibrated occupancy.

## 5. Optional Uniswap AI tooling after review, not as a product mandate

Current create-position documentation surfaced `uniswap/uniswap-ai` `liquidity-planner`. GitHub metadata observed public repo, MIT metadata, active `main`, pin `989dbafd07009769826f8692fe09b2cb2f686a24`; its tree shows root LICENSE, `packages/plugins/uniswap-driver/skills/liquidity-planner/SKILL.md` and evaluation cases under `evals/suites/liquidity-planner`. This allows genuine further inspection, not repo execution or ability to forecast calibrated time occupancy. No `npx` or model network request was run.[321][45]

The optional future plan could read its **LP action planning / deep-link** interface, not outsource judgement. Review stdout, tools reads, external model calls/model provider credentials, automatic edits, own/global config behavior and rule approach. Don't let a planner write approvals, secretly submit a transaction, produce an `owner_signature` or assert a proof of profit. If not actually used for an operator's user-authorized planning convenience, exclude it from the demo and list only as an **optional Uniswap developer candidate**.

## 6. Environment variables (names only, no supplied values)

| Name | Possible future meaning | State here |
|---|---|---|
| `UNICHAIN_SEPOLIA_RPC_URL` | Private or user-authorised RPC endpoint | Not configured/included by this pack |
| `UNISWAP_API_KEY` | Optional provider key only in a user controlled server | Not obtained/used by pack; document presence using set/unset only, not its value |
| `ENSEMBLE_POOL_MANAGER` / `ENSEMBLE_STATE_VIEW` | Actual selected deployment addresses | No verification/selection performed here |
| `ENSEMBLE_HOOK`, `ENSEMBLE_VAULT`, `ENSEMBLE_ROUTER` | Future actual product contract addresses | Not deployed, never fabricate to satisfy fixture |
| `ENSEMBLE_MARK_ADDRESS` | official current feed (pair/unit clearly named) | Exact feed availability unresolved |
| `ENSEMBLE_SEQUENCER_UPTIME_FEED` | Separately official current feed availability/address | Not established for the candidate target |
| `ENSEMBLE_OWNER_WALLET_ALIAS` | local user wallet keystore alias (**not key material**) | User must create, unlock and authorize interactively |
| `TARGET_CHAIN_ID` | checked actual Chain | research candidate 1301; no exact live app pool |

No source code or commit/secret standard should leak uniswap provider keys. `/approve`, old `check_approval` semantics, x-agent-header, or manual key unlock never become AI access to user funds. No environment-variable loader or shell profile is modified by this pack. Actual uniswap RPC public smoke from delegated research is not a private RPC key or application integration.

## 7. Natural host usage and security

For local unowned UHI mock tokens choose explicit synthetic addresses through fixtures. Real token decimals/supply/customs fees/rebases/ownership/mint authority must be checked for any later mainnet pair—not inferred from symbol.

For future unscalable mainnet funding, require user-facing recovery/pause/least-privilege policy and independent review. Automatic demo callbacks/no service funding, stale provider, lost signer or missing RPC all report distinct state; unsafe flag or `_unsafePassword` never fills a document placeholder. `cast wallet import --interactive ACCOUNT_NAME` only on the user's own terminal local-signing step; this tool's observed help marked output/password path dangerous by design: no `--unsafe-password` recommendation. Don't collect private key in chat.. No `git commit --no-gpg-sign` or in-place disabled signing config.

More details in [SECURITY.md](../SECURITY.md), [API-INTEGRATIONS.md](API-INTEGRATIONS.md), and [REPO-INTEGRATIONS.md](REPO-INTEGRATIONS.md). A real local/fork product test should hash all code/config/manifests and reported data each time after edits.

## Sources

[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[45] https://developers.uniswap.org/docs/api-reference/create_position
[54] https://developers.uniswap.org/docs/ecosystem/subgraphs/concepts/v4/entities
[57] https://developers.uniswap.org/docs/ecosystem/subgraphs/overview
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[218] https://github.com/Uniswap/sdks — Uniswap SDK monorepo
[321] https://github.com/Uniswap/uniswap-ai — Uniswap AI developer tools
