---
document: ensemble-lp-repository-integrations
version: 0.1.0
state: read-only repository metadata/source audit plus retained research checkouts; no product dependencies
---

# Repositories, exact revisions and reuse limits

**Read this before choosing `git clone` or copying a source file.** The canonical inspected-repository data is [`../research/reuse-toolchain/repos.json`](../research/reuse-toolchain/repos.json). The detailed source/license report is [`../research/reuse-toolchain/RESEARCH.md`](../research/reuse-toolchain/RESEARCH.md). It records 18 candidates. Separately, read-only reference checkouts of `v4-template`, `v4-core`, and `v4-periphery` are retained at selected HEADs under `research/uniswap-stack/notes/`, with the template's nested `uniswap-hooks` at old gitlink `e59fe72c110c3862eec9b332530dce49ca506bbb` (not the separate candidate pin `b5f10574f943911635754dd76ed6ce95858b7d93`). The first three's compared source/README/license/submodule blobs matched selected remote data, but sampling is not a whole-tree or full-license review. These remain research evidence only, not product `third_party` source or a dependency lock. The more recent supplementary `Uniswap/sdks` and `Uniswap/uniswap-ai` captures are retained under `research/integrator/`; their scope-specific findings and limits are recorded below.

All clone commands below are **future instructions**, not a claim that they have run or created anything. No EnsembleLP Git repository was initialized and no remote project, publish, deployment or form submission was authorized/performed.

## Static candidate pins versus product dependencies

This worker inventory records technical and license observations from exact candidate pins. It is source-reachability/evidence only: root/core/periphery licenses differ by file, periphery has an unresolved same-pin README/LICENSE conflict, nested gitlinks are separate pins, and no dependency has been added to EnsembleLP. Consult `verification/REPO-AUDIT.md` for the bounded parent pin readback and keep the product/root license **UNSELECTED**.

| Repository | Verified public URL | Full commit used in source audit | Intended role and permission boundary |
|---|---|---|---|
| **Uniswap/v4-template** — historical `UniswapFoundation/v4-template` redirect observed | https://github.com/Uniswap/v4-template | `1fbf95547791f0821a170b88c750cb2e04e6818b` | Retained reference checkout; not an adopted product template or license clearance. The selected old nested `forge-std`, OZ hooks and hookmate gitlinks remain distinct from independent candidate pins. See checkout/pin audit before any future dependency choice. |
| **Uniswap/v4-core** | https://github.com/Uniswap/v4-core | `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` | Retained exact candidate source; not an adopted dependency or legal clearance. Parent audit notes `PoolManager.sol`/`Position.sol` BUSL-1.1 and sampled interfaces/libraries MIT; source import, redistribution and transitive use need per-file review. No product import/build exists. |
| **OpenZeppelin/uniswap-hooks** | https://github.com/OpenZeppelin/uniswap-hooks | `b5f10574f943911635754dd76ed6ce95858b7d93` | Independent candidate pin only. The retained template checkout uses older gitlink `e59fe72c110c3862eec9b332530dce49ca506bbb`; local files there are not byte evidence for the candidate. Exact candidate source/license compatibility and rights require separate inspection; no code is adopted. |
| **Vectorized/solady** | https://github.com/Vectorized/solady | `258f67cc71e39cff307b726939ade17e9d8bcf5c` | Optional candidate only; no file imported. Root LICENSE and compiler/pragma compatibility must be checked for any exact selected helper and dependency closure; source reachability is not a use recommendation. |
| **foundry-rs/forge-std** | https://github.com/foundry-rs/forge-std | `15b2df92a05d4d2f76a06653872fefb287e0e01c` | Optional test-library candidate only; no product import or test use. Check exact file notices, license terms and API/compiler compatibility before inclusion.[263][264][265] |
| **smartcontractkit/chainlink-evm** | https://github.com/smartcontractkit/chainlink-evm | `cfc3cc2381a2c83ba0e3242ed740609a800f5fff` | Moving `develop` source sample only, not a selected product pin. The audit sampled `AggregatorV3Interface.sol` and license material; it did not select a contracts-v* release, feed/sequencer address, or dependency lock. Require an exact release and per-file/license/dependency review before any use.[298][300][301] |

### Needs review or has unresolved peripheral licensing

| Repository / checked SHA | Useful reference only | Decision limit |
|---|---|---|
| **Uniswap/v4-periphery** `c6e4754dab11bd38c6f08ac51c3c868569e93d64` https://github.com/Uniswap/v4-periphery | Retained read-only reference checkout and sampled source facts only. | This is not a core dependency and is not cleared for product reuse; direct router-owned core path remains selected. The pin's README says GPL-2.0.[37] Its root LICENSE contains MIT license text.[26] This conflict remains unresolved; verify per-file terms before reuse.[237] |
| **foundry-rs/foundry** `9b2e485999acad0a92df356f60e068848e7e62a7` https://github.com/foundry-rs/foundry | Forge, Cast, Anvil, Chisel source/metadata provenance; root MIT and Apache license texts. | Do not vendor the Rust source to use CLI tools. Environment reports Foundry `1.5.0-stable` with tool commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; this is environment state, not a tested EnsembleLP setup nor the selected source SHA's release. |
| **Uniswap/sdks** | https://github.com/Uniswap/sdks | `4a96e8c85e28e156634f1bccb206f49b4aa0bc61` | Root metadata `licenseInfo` was null. Separate retained `sdks/v4-sdk` package/LICENSE/package.json evidence shows MIT, v2.4.7, Node >=18; these are package-scoped, not a monorepo-wide finding. Optional helper/view only; no project package or code execution.[218] |
| **Uniswap/uniswap-ai** `989dbafd07009769826f8692fe09b2cb2f686a24` | https://github.com/Uniswap/uniswap-ai | `989dbafd07009769826f8692fe09b2cb2f686a24` | The checked repository metadata identifies the project. The separate root LICENSE and exact `liquidity-planner/SKILL.md` captures are compared in the pin audit. Optional untrusted procedural reference only; do not auto-execute shell/network directions, install tools, or allow transaction/capital authority. No EnsembleLP integration or rights to unrelated assets are implied.[321] |

This local file is a human guide, not a dependency lock. The available Foundry executable is environment-only, no source checkout builds were run, and no deployment/network endpoint is selected here. The repository/root product license remains **UNSELECTED**. See the audit for sampled pin/license findings and what remains open.

## 2. Explicitly marked reference-only pattern candidates

The following rows are narrow comparators, **not license clearance**, integration proof, or endorsement. The table's license/claim facts use pinned repo, license, and relevant-path evidence where retained; a checkout by itself does not establish permissions. Anything not tied to supporting source is labelled as a bounded description or needs coordinator review.

| Exact repository and pin | Lesson to consider or code to review with own license/dependency audit | Why it is not proposed as an EnsembleLP import |
|---|---|---|
| [Steemhunt/lptoken-contracts @ `0ef829fe0c1097b810241aede0b18fc5c5c4a4b7`](https://github.com/Steemhunt/lptoken-contracts/tree/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7) | Pinned `LpTokenVault.sol` shows a direct PoolManager/two-currency-share pattern; the separate LICENSE and tree references ground which files/revision were inspected. | Its observed passive/single-position boundary rejects foreign-numeraire comparisons in its own design. It is not a calibration, active range allocation or two-token ERC-4626 proof. Reference only; evaluate any source reuse independently.[209][210][211] |
| [JeanBaptisteDurand/ETH_Online_2026 @ `59ee6b21c11b5f027152dbfe3ae2d747886c6ae4`](https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4) | The exact pinned TARE `measure.py` contains pool/block pinning, named-hook counterfactual and explicit “not measurable” handling; the separate LICENSE identifies only its inspected root license evidence. | Useful evaluation reference only: quote change is not LP PnL and a mocked hook removal may be invalid under custom accounting. No code or result transfers.[169][170][171] |
| [RegisGraptin/ETHGlobalSingapore @ `bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0`](https://github.com/RegisGraptin/ETHGlobalSingapore/tree/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0) | Pinned `ReputationSubscriber.sol` is the subscriber-path reference. The cited license files distinguish `contract/` scope from vendored periphery examples.[205][206][207] | Subscriber notifications and holding tenure are not forecast truth.[208] | The pinned tree identifies the inspected revision. Direct router-owned core positions do not create PositionManager subscriber notifications; no code/reputation claim transfers. |
| [ALA-eth-global/ala-protocol @ `a6b30e0e621ee339bc4895343f44cea978403d67`](https://github.com/ALA-eth-global/ala-protocol/tree/a6b30e0e621ee339bc4895343f44cea978403d67) | The exact pinned hook source and separate root LICENSE are the evidence for this dynamic-fee/model-crowd comparison. | It weakens a generic “crowd intelligence plus v4 hook” novelty claim; it is not a time-occupancy distribution loop. Evidence does not establish reuse rights beyond inspected files or transfer project results.[158][159][160] |
| [oniblok/oniblock @ `b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72`](https://github.com/oniblok/oniblock/tree/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72) | The exact pinned `OniblockHook.sol` shows offchain inference/signaled bounded cells and decision receipt concepts; the separate LICENSE is cited for file/revision attribution. | Binary toxic-flow fees are not categorical time-occupancy scoring. Treat as reference only; do not infer performance/test results here or reuse code without separate rights and dependency review.[291][292][293] |
| [jordan-public/watchtower-1timehooks4sale @ `d98d6ce48a0e59a25f80a54db708c3319e248973`](https://github.com/jordan-public/watchtower-1timehooks4sale/tree/d98d6ce48a0e59a25f80a54db708c3319e248973) | Pinned `Watchtower.sol` is the one-time crossing/action reference; the cited LICENSE is separate evidence for its terms. | Its traversal pattern is comparison only and does not solve historical callback causality. No code transfer or external test/result claim.[277][278][279] |
| [Suryansh-23/p.a.t @ `6e6126aeed7178f98c2ffb9b3179eae4c93e0281`](https://github.com/Suryansh-23/p.a.t/tree/6e6126aeed7178f98c2ffb9b3179eae4c93e0281) | Pinned `PropHook.sol` is a comparator for strategy/request/decision/settlement boundaries; its root LICENSE is a separate, scoped evidence point. | Its price-route model differs from categorical time-occupancy; q generation does not imply arbitrary price-callback authority. Reference only, no code/test transfer.[214][215][216] |
| [jeffishjeff/LVR-Minimizing-Hook @ `00d2677d458bfdd96d30d9352b804ecb529dcf4f`](https://github.com/jeffishjeff/LVR-Minimizing-Hook/tree/00d2677d458bfdd96d30d9352b804ecb529dcf4f) | The exact pinned hook file is a direct LP/inventory/share architecture comparator; its LICENSE record carries `GPL-2.0-or-later`. | Reference only: different intervention model and GPL-scoped source; no copy/reuse permission or LVR claim transfers.[274][275][276] |

The newly adopted paths are traced to exact master citation identities; each row describes a comparator only, and neither a single file nor a root license is blanket reuse clearance.

- Steemhunt repo/license/vault: `[211][209][210]`.
- TARE license/measurement/tree: `[169][170][171]`.
- Unify Finance scoped licenses/subscriber evidence: `[205][206][207]`.
- Its pinned tree reference is `[208]`.
- ALA license/hook/tree: `[158][159][160]`.
- OniBlock license/hook/tree: `[291][292][293]`.
- Watchtower license/source/tree: `[277][278][279]`.
- P.A.T license/source/tree: `[214][215][216]`.
- LVR hook/license/source/tree: `[274][275][276]`.

## 3. Prior-art comparators: exact scope, inspect without shortcutting the design

The entries below are historical comparison claims from bounded research reads, not a complete implementation review, test replication or permission determination. Exact pins and source maps ground paths where available; they do not license whole repositories. Any uncertain claim should be treated as a question for further evidence, not as product fact.


1. **Darwin:** The exact selected pin's README and vault module are retained as comparison evidence.[176][177]

Its tree identifies the comparison revision.[180] The reported curator sleeves/range allocation, Chainlink/HODL/HWM and Reactive are relevant prior-art claims. EnsembleLP's specific hypothesis is pre-outcome time-bin distributions informing one shared position shape; no Darwin behavior, source license, test or outcome transfers by this comparison.
2. **Strata:** the retained `Mattboss10/Strata` metadata identifies checked default head `f8ea84a72bebbff0a92239a86022bb9c89bdc757`; the local README/LICENSE captures matched that pinned head.[322][323]

The pinned README describes a `beforeSwap`-only hook driven by a reputation-weighted commit/reveal oracle.[322] The observed root LICENSE contains MIT license text.[323]

Master source [184] remains an unpinned repository URL and cannot substantiate pinned README/LICENSE attribution. It is retained as historical reference only; tests, backtest and performance claims were not run or validated.[184]

3. **CuratorVault:** The repo-path and README/source references use different inspected revisions; do not merge them into one clean snapshot claim. The current `860618b7ac3b236c6884ff0e5f91c218c1ec9f5c` tree is the pin whose missing root license was recorded. Compare the retained readme/source evidence as reference only; no reuse or runtime claim.[172][173][175]
4. **Substrate mandate hook:** hosted project description only; no matching source revision was verified in the bounded review. Do not state implementation details or reuse rights as facts.
5. **guglxni/STRATUM** `b1e98f489218f2048eeb5579091997a6ab46ba29`: the exact README, accounting module and tree are cited as the inspected evidence.[269][270][273] This is a user-owned prior project, not UHI10 Strata; do not infer code adaptation permission, project reuse approval or a previous award from this comparison.
6. **Hindsight Hook / Lambda Protocol:** exact selected Hindsight source/tree are cited separately.[188][190]

Lambda Reactive source/tree are cited separately.[166][168] Their callback interfaces and behavioral claims remain reference evidence only; compatibility, test status and shared accounting need fresh verification.
7. **AtriumAcademy/UHI-Hook-Data:** organizer discovery snapshot only; no redistribution rights or current prize status inferred. Do not treat directory data as an EnsembleLP validation claim.

## 4. Reactive, alternatives, and other deferred technology paths

This section preserves the bounded worker option inventory. None of its candidates has been adopted or integrated by EnsembleLP; any listed future extension requires a concrete utility case, exact compatibility checks and rights review. The selected core remains the router-owned, open/standard static-fee base above.

| Candidate and checked full SHA | What was studied | Decision |
|---|---|---|
| **Reactive-Network/reactive-lib-omni** `3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8`; https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8 | Current Omni candidate interfaces and typed callback/config shape at the exact selected pin, compared with distinct legacy source. | **Reference only until written legal authorization and a concrete utility case.** The pinned repository has no LICENSE and the sampled source is `UNLICENSED`. No package reuse; any original-format protocol reimplementation remains gated, and callback/API/vault behavior is untested. Manual/permissionless close remains a proposal, not an executed fallback.[196][197][198] |
| **Reactive-Network/reactive-lib** `f6990ce3526928d039fec78855b2004ff8d65c9f`; https://github.com/Reactive-Network/reactive-lib/tree/f6990ce3526928d039fec78855b2004ff8d65c9f | Legacy abstraction and contrasting subscription/callback signatures at the explicit pin. | Archival source provenance only. Repository has no license file and sampled Solidity source is `UNLICENSED`; no copy/use permission. Old API behavior does not establish current Omni compatibility.[201] |
| **Reactive-Network/reactive-smart-contract-demos** `6fd02ce56d110762b9cecbacbf4374aa5951d491`; https://github.com/Reactive-Network/reactive-smart-contract-demos/tree/6fd02ce56d110762b9cecbacbf4374aa5951d491 | CRON/RSC request-receipt distinction from the pinned demo. | Reference only. No repo license file; sampled demo source `UNLICENSED`. Legacy `service.subscribe`, `vmOnly`, and `Callback` usage does not establish current Omni API compatibility or allow code reuse.[202][203][204] |
| **brevis-network/brevis-sdk** `ab144820672d16962c0c4a7c6e074fa4e5ae68c2` and **brevis-contracts** `62c7a0ece6b7d6723c87b4731f01976ca9ed39ec` | Pinned Go SDK and contract repository are listed as possible historical-data/proof components. | Optional comparison only; no target-chain/service/gateway/schema proof or prover invocation was performed. Proving an event does not prove forecast skill or LP return. No product adoption or test result.[258][259][260] |

| **smartcontractkit/chainlink-brownie-contracts** `f82d1ac09fc5d3190600d308be99a4a509854686` | Legacy package | Archived/rejected for new Foundry use. Follow current release guidance, never old UHI import path. |
| **Other prior winners / ETHGlobal samples** | Full source/protocol/license comparison in `research/ethglobal-winners/RESEARCH.md` and `SOURCES.json`. | Public showcase is not permission, especially proto, UniV4Backtester, ALMA, Antidote and FHE/private-order examples with missing/conflicting project terms. Don't reuse code by implication. |

## 5. `gh`-first clone procedure (future instructions; CLI shape read-only checked)

The local `gh repo clone --help` shape was checked read-only: `gh` passes flags to `git clone` after `--` and has no SHA flag. Nothing below was executed for the product. Use exact repository casing and a literal 40-character SHA; before a clone validate format, canonical API `full_name`/`html_url` and exact commit response, require a fresh `test ! -e "$TARGET"`, clone with `--filter=blob:none --no-checkout`, detach, read back local `HEAD` and the API SHA, and inspect `git submodule status --recursive` plus file-level licenses. Keep targets isolated. Never embed credentials, mutate existing targets, silently upgrade pins or infer compatibility/license clearance from reachability.

### A. Full inspection clone: v4-template

Future commands only; exact manifest pin:

```bash
set -euo pipefail
REPO='Uniswap/v4-template'
SHA='1fbf95547791f0821a170b88c750cb2e04e6818b'
[[ "$SHA" =~ ^[0-9a-f]{40}$ ]]
TARGET="$CLONE_BASE/v4-template"
test ! -e "$TARGET"
META="$(gh api "repos/$REPO")"
test "$(printf '%s' "$META" | jq -r .full_name)" = "$REPO"
test "$(printf '%s' "$META" | jq -r .html_url)" = "https://github.com/$REPO"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"
gh repo clone "$REPO" "$TARGET" -- --filter=blob:none --no-checkout
git -C "$TARGET" checkout --detach "$SHA"
test "$(git -C "$TARGET" rev-parse HEAD)" = "$SHA"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"
git -C "$TARGET" submodule status --recursive
```

Then inspect each recursive gitlink and needed license/source file. This is an instruction, not adoption approval.

### B. Sparse inspection clone: v4-core

```bash
set -euo pipefail
REPO='Uniswap/v4-core'
SHA='bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6'
TARGET="$CLONE_BASE/v4-core"
[[ "$SHA" =~ ^[0-9a-f]{40}$ ]]
test ! -e "$TARGET"
META="$(gh api "repos/$REPO")"
test "$(printf '%s' "$META" | jq -r .full_name)" = "$REPO"
test "$(printf '%s' "$META" | jq -r .html_url)" = "https://github.com/$REPO"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"

gh repo clone "$REPO" "$TARGET" -- --filter=blob:none --no-checkout
git -C "$TARGET" sparse-checkout init --cone
git -C "$TARGET" sparse-checkout set src/interfaces src/types src/libraries licenses
git -C "$TARGET" checkout --detach "$SHA"
test "$(git -C "$TARGET" rev-parse HEAD)" = "$SHA"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"
git -C "$TARGET" submodule status --recursive
```

Cone mode supplies structural directories/files relevant to Git's sparse behavior; the selected list deliberately is not a claim that imported graph is closed. Read `src/interfaces/IHooks.sol`, `src/interfaces/IPoolManager.sol`, `src/interfaces/callback/IUnlockCallback.sol`, `src/types/PoolKey.sol`, `src/libraries/Hooks.sol`, `PoolManager.sol`, and position/state helpers before writing the App's callback or creating a Core interface wrapper. Confirm the actual paths exist with `git -C "$TARGET" ls-tree -r --name-only "$SHA"` rather than assuming current docs' path. Inspect inherited/imported files recursively; sparse source alone is not a compilable/linkable dependency proof.

### C. Other exact-first-party clone examples

This is a future source-audit recipe only. Any invocation needs a deliberately selected, currently verified source/pin and a clean isolated target:

Do not run the recipe against pre-existing targets. Even an exact remote commit is not product adoption: inspect each project's source license, compatible dependencies and actual build integration independently. This is not a recommendation to install Foundry's Rust workspace when CLI binaries suffice.

### D. Optional source inspection commands

Do **not** run these automatically. They require a justified research request and per-file rights audit first; they copy no code into the application:

```bash
set -euo pipefail
# Read-only metadata/tree lookup for the captured SDK revision.
REPO='Uniswap/sdks'
SHA='4a96e8c85e28e156634f1bccb206f49b4aa0bc61'
[[ "$SHA" =~ ^[0-9a-f]{40}$ ]]
test "$(gh api "repos/$REPO" --jq .full_name)" = "$REPO"
test "$(gh api "repos/$REPO" --jq .html_url)" = "https://github.com/$REPO"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"
gh api "repos/$REPO/git/trees/$SHA?recursive=1" \
  --jq '.tree[] | select(.path | test("LICENSE|package.json|v4-sdk")) | {path,type,sha}'
```

Do not clone automatically. Any separately authorized clone must use the fail-closed procedure in §5C with this exact owner/repo, SHA, a fresh target sentinel, API verification, detached checkout/HEAD readback and recursive gitlink/license inspection.

For `uniswap-ai`, retained read-only material includes the exact root LICENSE and `liquidity-planner/SKILL.md` checked at `989dbafd07009769826f8692fe09b2cb2f686a24` (see `verification/REPO-AUDIT.md`). This is an untrusted procedural reference, not permission to auto-run its shell/network instructions or authorize/sign/select capital. If a separate authorized clone is ever needed, use §5's fail-closed clone method with this exact repository pin and a fresh target; do not install global coding-agent tools by implication.[321]

**Reproducible inclusion gate:** choose and read a concrete tag and resolve its exact full SHA before adoption. The inspected `develop` SHA below is a moving source sample only; do not substitute it into product lockfiles. Then use §5's fail-closed clone method and inspect exact package/license/transitives.

### E. Read-only competitor/archive inspection via `gh api` instead of blind cloning

This is preferred for an authorized comparator inquiry and avoids cloning a competitor checkout. The following read-only recipe uses the exact inspected Darwin SHA; these are future commands, not commands run for this specification:

```bash
set -euo pipefail
REPO='Manuel-dev01/darwin'
SHA='59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e'
[[ "$SHA" =~ ^[0-9a-f]{40}$ ]]
META="$(gh api "repos/$REPO")"
test "$(printf '%s' "$META" | jq -r .full_name)" = "$REPO"
test "$(printf '%s' "$META" | jq -r .html_url)" = "https://github.com/$REPO"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"
gh api "repos/$REPO/readme?ref=$SHA" --jq .content | base64 --decode
gh api "repos/$REPO/git/trees/$SHA?recursive=1" \
  --jq '.tree[] | select(.path | test("LICENSE|COPYING|foundry.toml|src/|test/")) | {path,type,sha}'
```

That pattern applies to Strata and CuratorVault at their explicit pins above. At most, say source/metadata inspected. **Do not type their git clone or forge-compile as a product integration task.** Reading is independent from adoption. If a selected API route wants a public feature from an insufficiently licensed project, reimplement the *behavioral idea* based on cited first-party protocol docs and your own tests, not a disguised code whitewash, and obtain appropriate legal review.

### F. Schema-valid standalone ERC-4626 reference (not a vault implementation)

The active canonical text is the `ethereum/ERCs` repo:

```bash
set -euo pipefail
REPO='ethereum/ERCs'
SHA='10eca3cea34986aeeac0af98ad061ab8928dc15d'
[[ "$SHA" =~ ^[0-9a-f]{40}$ ]]
META="$(gh api "repos/$REPO")"
test "$(printf '%s' "$META" | jq -r .full_name)" = "$REPO"
test "$(printf '%s' "$META" | jq -r .html_url)" = "https://github.com/$REPO"
test "$(gh api "repos/$REPO/commits/$SHA" --jq .sha)" = "$SHA"
gh api "repos/$REPO/contents/ERCS/erc-4626.md?ref=$SHA" --jq .content | base64 --decode
```

The obsolete `ethereum/EIPs` fetch artifact `eip-4626.md` is not authoritative. The standard's single-asset requirement means the two-token LP claim is not standard-compliant just because it is share-tokenized. Consider a separately specified single-underlying conversion wrapper only if an actual need and full conversion/liveness implications justify it; a direct two-token redemption remains distinct. The authoritative source identity and 40-character pin are in `ercs-metadata.json`; this is not implementation evidence.[320]

## 6. Moving source references to real dependencies

Once implementation is separately authorized and source selection is explicit:

1. The coordinator owns `foundry.toml`, `remappings.txt`, `package.json`, lockfile, CI/container policy and `docs/DEPENDENCIES.md`; no independent worker updates those independently.
2. Validate each SHA's exact literal format and compare `gh api repos/{owner}/{repo}` canonical `full_name`/`html_url` plus `gh api repos/{owner}/{repo}/commits/{FULL_SHA}` exactly before any clone; then compare local `HEAD` after detach. Store parent and nested dependency revisions and actual compiler/EVM/runtime choices. Never copy malformed opaque IDs or silently substitute a nearby SHA.
3. `git ls-tree -r --name-only <sha>` enumerates the selected source; read all imported files/README/tests/LICENSE. Follow imports to transitive packages and identify exact licenses/assets/media/model terms separately. Inspect `git submodule status --recursive` and every gitlink; do not blindly upgrade nested revisions.
4. Reconstruct the dependency file as the isolated named lock rather than `git clone` directly to `lib/`/`node_modules` or masquerading a public checkout as owned source. Include the manifest and package name semantics exactly; verify selected package/v4-core interface facts against the actual pinned dependency source.
5. Before a build, select and pin one coherent Solidity compiler/EVM profile and dependency graph, then verify `forge --version`, `node --version`, and actual compiler inputs in a clean checkout. Solidity profile `0.8.26` is only a candidate gate from reviewed core; template metadata was `0.8.30`; compatibility has not been compiled. Installed Foundry `1.5.0` is environment only, not proof that source commit `9b2e485999acad0a92df356f60e068848e7e62a7` is that tested release. Keep optional, incompatible compiler ranges out of the core profile unless a separately justified adapter is selected.
6. Chainlink's inspected `develop` interface is not a product pin; choose and verify an actual `contracts-v*` release plus interface/license and exact feed before adoption.
7. Add a `NOTICE`/SBOM for accepted dependencies with source URL, commit/tag/package name and actual license notices. If license conflict or unlicensed repository makes reuse unclear, leave it reference only; repository reachability does not clear reuse or root-project license (currently **UNSELECTED**).
8. Implement and test the minimal router/hook against coherent source versions, exact PoolManager/PoolKey/TickMath/flags/owner+bounds+salt and raw deltas. No mock or documentation smoke is v4 integration verification.
9. Only then enable narrowly justified Reactive, Chainlink or API gateway extensions separately. A backend holds Uniswap API keys server-side; optional route/signature tests must preserve explicit wallet/user approval. No API credential is included in this pack.
10. Prefer original narrow protocol/math logic from the specification. Review third-party behavioral ideas without copying code by implication. Selection improves engineering hygiene, not mechanistic superiority or winning chance.

## 7. Git identity, cloning and publication are separate tasks

Cloning public references does not initialize EnsembleLP as Git, create a public repository, approve a license, sign product code or grant access to any API. Any future initial repo/commit/PR remains separate. Follow [../CONTRIBUTING.md](../CONTRIBUTING.md), preserve user's commit signing and never unlock, print or bypass a wallet/commit key. For archive delivery, include manifest/hash checks and excluded paths; do not zip `.git`, actual environment files, private keystores or previous source caches as an implicit event submission. See [../verification/AUDIT.md](../verification/AUDIT.md), [EVIDENCE.md](EVIDENCE.md) and [ENTRY-GATE.md](ENTRY-GATE.md).



[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[45] https://developers.uniswap.org/docs/api-reference/create_position
[104] https://docs.chain.link/data-feeds/api-reference
    > ": Timestamp of when the round was updated"
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
[169] https://github.com/JeanBaptisteDurand/ETH_Online_2026/blob/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4/LICENSE
[170] https://github.com/JeanBaptisteDurand/ETH_Online_2026/blob/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4/engine/tare/measure.py
[171] https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4
[172] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/README.md
[173] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/src/CuratorVault.sol
[174] https://github.com/KaushalGoud/curator-vault/tree/68e9f787759afc8ca38762c9886f1d7aa9fe810f
[175] https://github.com/KaushalGoud/curator-vault/tree/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c
[176] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/README.md
[177] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/src/modules/VaultModule.sol
[178] https://github.com/Manuel-dev01/darwin/blob/main/LICENSE
[179] https://github.com/Manuel-dev01/darwin/blob/main/README.md
[180] https://github.com/Manuel-dev01/darwin/tree/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e

[183] https://github.com/MarcusWentz/eth-sf-2024/tree/805f522d556776f43c0237094042560272b42d53
[184] https://github.com/Mattboss10/Strata
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle"
[185] https://github.com/MkuuWaUjinga/proto/blob/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1/contracts/src/Strategy.sol
[186] https://github.com/MkuuWaUjinga/proto/tree/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1
[187] https://github.com/Nilay27/AlphaEngineHook
[188] https://github.com/OoJae/hindsight-hook/blob/63efd09c79f903c50ceefcb935501915d9b8261b/src/HindsightHook.sol
[190] https://github.com/OoJae/hindsight-hook/tree/63efd09c79f903c50ceefcb935501915d9b8261b
[191] https://github.com/OpenZeppelin/uniswap-hooks
[192] https://github.com/OpenZeppelin/uniswap-hooks/blob/b5f10574f943911635754dd76ed6ce95858b7d93/src/base/BaseHook.sol
[193] https://github.com/OpenZeppelin/uniswap-hooks/blob/e59fe72c110c3862eec9b332530dce49ca506bbb/LICENSE
[194] https://github.com/OpenZeppelin/uniswap-hooks/tree/b5f10574f943911635754dd76ed6ce95858b7d93
[195] https://github.com/Reactive-Network/reactive-lib-omni
[196] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractCallback.sol
[197] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractReactive.sol
[198] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/ISubscriptionService.sol
[199] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/ISystemContract.sol
[200] https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8
[201] https://github.com/Reactive-Network/reactive-lib/tree/f6990ce3526928d039fec78855b2004ff8d65c9f
[202] https://github.com/Reactive-Network/reactive-smart-contract-demos
[203] https://github.com/Reactive-Network/reactive-smart-contract-demos/blob/6fd02ce56d110762b9cecbacbf4374aa5951d491/src/demos/cron/README.md
[204] https://github.com/Reactive-Network/reactive-smart-contract-demos/tree/6fd02ce56d110762b9cecbacbf4374aa5951d491
[205] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/LICENSE
[206] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/src/ReputationSubscriber.sol
[207] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/v4-periphery-example-contracts/LICENSE
[208] https://github.com/RegisGraptin/ETHGlobalSingapore/tree/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0
[209] https://github.com/Steemhunt/lptoken-contracts/blob/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7/LICENSE
[210] https://github.com/Steemhunt/lptoken-contracts/blob/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7/src/LpTokenVault.sol
[211] https://github.com/Steemhunt/lptoken-contracts/tree/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7
[212] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/README.md
[225] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/licenses/MIT_LICENSE
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[226] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/PoolManager.sol
    > "result = IUnlockCallback(msg.sender).unlockCallback(data);"
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[231] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
[232] https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol
    > "if (NonzeroDeltaCount.read() != 0) CurrencyNotSettled.selector.revertWith();"
[236] https://github.com/Uniswap/v4-periphery
[237] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/LICENSE
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[238] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/README.md
[258] https://github.com/brevis-network/brevis-contracts/tree/62c7a0ece6b7d6723c87b4731f01976ca9ed39ec
[259] https://github.com/brevis-network/brevis-sdk
[264] https://github.com/foundry-rs/forge-std/blob/15b2df92a05d4d2f76a06653872fefb287e0e01c/src/Test.sol
[265] https://github.com/foundry-rs/forge-std/tree/15b2df92a05d4d2f76a06653872fefb287e0e01c
[268] https://github.com/foundry-rs/foundry/tree/9b2e485999acad0a92df356f60e068848e7e62a7
[269] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/README.md
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aec0af98ad061ab8928dc15d/ERCS/erc-4626.md
    > "Tokenized Vaults with a single underlying EIP-20 token."
[321] https://github.com/Uniswap/uniswap-ai — Uniswap AI developer tools

## Sources

[7] https://github.com/Manuel-dev01/darwin
[8] https://github.com/KaushalGoud/curator-vault
[26] https://eips.ethereum.org/EIPS/eip-4626
[37] https://dev.reactive.network/origins-and-destinations
[45] https://developers.uniswap.org/docs/api-reference/create_position
[104] https://docs.chain.link/data-feeds/api-reference
    > ": Timestamp of when the round was updated"
[106] https://docs.chain.link/data-feeds/price-feeds/addresses
[158] https://github.com/ALA-eth-global/ala-protocol/blob/a6b30e0e621ee339bc4895343f44cea978403d67/LICENSE
[159] https://github.com/ALA-eth-global/ala-protocol/blob/a6b30e0e621ee339bc4895343f44cea978403d67/src/ALADynamicFeeHook.sol
[160] https://github.com/ALA-eth-global/ala-protocol/tree/a6b30e0e621ee339bc4895343f44cea978403d67
[166] https://github.com/Hijanhv/lambda-protocol/blob/fabd4a7c60b7d814c3481b3ac80e0d4f34c5653f/contracts/src/LambdaReactive.sol
[168] https://github.com/Hijanhv/lambda-protocol/tree/fabd4a7c60b7d814c3481b3ac80e0d4f34c5653f
[169] https://github.com/JeanBaptisteDurand/ETH_Online_2026/blob/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4/LICENSE
[170] https://github.com/JeanBaptisteDurand/ETH_Online_2026/blob/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4/engine/tare/measure.py
[171] https://github.com/JeanBaptisteDurand/ETH_Online_2026/tree/59ee6b21c11b5f027152dbfe3ae2d747886c6ae4
[172] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/README.md
[173] https://github.com/KaushalGoud/curator-vault/blob/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c/src/CuratorVault.sol
[174] https://github.com/KaushalGoud/curator-vault/tree/68e9f787759afc8ca38762c9886f1d7aa9fe810f
    > "The Brevis circuit proves rebalance activity from the hook, not that the curator beat the HODL benchmark; outperformance is measured by the vault benchmark and fee authorization path."
[175] https://github.com/KaushalGoud/curator-vault/tree/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c
[176] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/README.md
[177] https://github.com/Manuel-dev01/darwin/blob/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e/src/modules/VaultModule.sol
[178] https://github.com/Manuel-dev01/darwin/blob/main/LICENSE
[179] https://github.com/Manuel-dev01/darwin/blob/main/README.md
[180] https://github.com/Manuel-dev01/darwin/tree/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e
    > "/// @notice A curator strategy proposes ranges; the hook enforces every guardrail and places the liquidity."
[183] https://github.com/MarcusWentz/eth-sf-2024/tree/805f522d556776f43c0237094042560272b42d53
[184] https://github.com/Mattboss10/Strata
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle"
[185] https://github.com/MkuuWaUjinga/proto/blob/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1/contracts/src/Strategy.sol
[186] https://github.com/MkuuWaUjinga/proto/tree/b56bf89dd10e6ccbb08fad8dc257c9e9963b96e1
[187] https://github.com/Nilay27/AlphaEngineHook
[188] https://github.com/OoJae/hindsight-hook/blob/63efd09c79f903c50ceefcb935501915d9b8261b/src/HindsightHook.sol
[190] https://github.com/OoJae/hindsight-hook/tree/63efd09c79f903c50ceefcb935501915d9b8261b
[191] https://github.com/OpenZeppelin/uniswap-hooks
[192] https://github.com/OpenZeppelin/uniswap-hooks/blob/b5f10574f943911635754dd76ed6ce95858b7d93/src/base/BaseHook.sol
[193] https://github.com/OpenZeppelin/uniswap-hooks/blob/e59fe72c110c3862eec9b332530dce49ca506bbb/LICENSE
    > "Copyright (c) 2016-2025 Zeppelin Group Ltd"
[194] https://github.com/OpenZeppelin/uniswap-hooks/tree/b5f10574f943911635754dd76ed6ce95858b7d93
[195] https://github.com/Reactive-Network/reactive-lib-omni
[196] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractCallback.sol
[197] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractReactive.sol
[198] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/ISubscriptionService.sol
[199] https://github.com/Reactive-Network/reactive-lib-omni/blob/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/ISystemContract.sol
[200] https://github.com/Reactive-Network/reactive-lib-omni/tree/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8
[201] https://github.com/Reactive-Network/reactive-lib/tree/f6990ce3526928d039fec78855b2004ff8d65c9f
[202] https://github.com/Reactive-Network/reactive-smart-contract-demos
[203] https://github.com/Reactive-Network/reactive-smart-contract-demos/blob/6fd02ce56d110762b9cecbacbf4374aa5951d491/src/demos/cron/README.md
[204] https://github.com/Reactive-Network/reactive-smart-contract-demos/tree/6fd02ce56d110762b9cecbacbf4374aa5951d491
[205] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/LICENSE
[206] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/src/ReputationSubscriber.sol
[207] https://github.com/RegisGraptin/ETHGlobalSingapore/blob/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0/contract/v4-periphery-example-contracts/LICENSE
[208] https://github.com/RegisGraptin/ETHGlobalSingapore/tree/bbdaee9d54596b00d6f9e16051b52cfffaeaa9b0
[209] https://github.com/Steemhunt/lptoken-contracts/blob/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7/LICENSE
[210] https://github.com/Steemhunt/lptoken-contracts/blob/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7/src/LpTokenVault.sol
[211] https://github.com/Steemhunt/lptoken-contracts/tree/0ef829fe0c1097b810241aede0b18fc5c5c4a4b7
[212] https://github.com/Suryansh-23/liquidity-oracle
[214] https://github.com/Suryansh-23/p.a.t/blob/6e6126aeed7178f98c2ffb9b3179eae4c93e0281/LICENSE
[215] https://github.com/Suryansh-23/p.a.t/blob/6e6126aeed7178f98c2ffb9b3179eae4c93e0281/contracts/src/PropHook.sol
[216] https://github.com/Suryansh-23/p.a.t/tree/6e6126aeed7178f98c2ffb9b3179eae4c93e0281
[218] https://github.com/Uniswap/sdks — Uniswap SDK monorepo
[225] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/licenses/MIT_LICENSE
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[226] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/PoolManager.sol
    > "result = IUnlockCallback(msg.sender).unlockCallback(data);"
[230] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/Position.sol
    > "// SPDX-License-Identifier: BUSL-1.1"
    > "Credits accumulated fees to a user's position"
[231] https://github.com/Uniswap/v4-core/blob/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6/src/libraries/StateLibrary.sol
    > "function getSlot0(IPoolManager manager, PoolId poolId)"
[232] https://github.com/Uniswap/v4-core/blob/main/src/PoolManager.sol
    > "if (NonzeroDeltaCount.read() != 0) CurrencyNotSettled.selector.revertWith();"
[236] https://github.com/Uniswap/v4-periphery
[237] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/LICENSE
    > "Permission is hereby granted, free of charge, to any person obtaining a copy of this software"
[238] https://github.com/Uniswap/v4-periphery/blob/c6e4754dab11bd38c6f08ac51c3c868569e93d64/README.md
[258] https://github.com/brevis-network/brevis-contracts/tree/62c7a0ece6b7d6723c87b4731f01976ca9ed39ec
[259] https://github.com/brevis-network/brevis-sdk
[260] https://github.com/brevis-network/brevis-sdk/blob/ab144820672d16962c0c4a7c6e074fa4e5ae68c2/README.md
[263] https://github.com/foundry-rs/forge-std/blob/15b2df92a05d4d2f76a06653872fefb287e0e01c/LICENSE-APACHE
[264] https://github.com/foundry-rs/forge-std/blob/15b2df92a05d4d2f76a06653872fefb287e0e01c/src/Test.sol
[265] https://github.com/foundry-rs/forge-std/tree/15b2df92a05d4d2f76a06653872fefb287e0e01c
[268] https://github.com/foundry-rs/foundry/tree/9b2e485999acad0a92df356f60e068848e7e62a7
[269] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/README.md
[270] https://github.com/guglxni/STRATUM/blob/b1e98f489218f2048eeb5579091997a6ab46ba29/src/libraries/EpochAccounting.sol
[273] https://github.com/guglxni/STRATUM/tree/b1e98f489218f2048eeb5579091997a6ab46ba29
[274] https://github.com/jeffishjeff/LVR-Minimizing-Hook/blob/00d2677d458bfdd96d30d9352b804ecb529dcf4f/LICENSE
[275] https://github.com/jeffishjeff/LVR-Minimizing-Hook/blob/00d2677d458bfdd96d30d9352b804ecb529dcf4f/src/LvrMinimizingHook.sol
[276] https://github.com/jeffishjeff/LVR-Minimizing-Hook/tree/00d2677d458bfdd96d30d9352b804ecb529dcf4f
[277] https://github.com/jordan-public/watchtower-1timehooks4sale/blob/d98d6ce48a0e59a25f80a54db708c3319e248973/LICENSE
[278] https://github.com/jordan-public/watchtower-1timehooks4sale/blob/d98d6ce48a0e59a25f80a54db708c3319e248973/src/Watchtower.sol
[279] https://github.com/jordan-public/watchtower-1timehooks4sale/tree/d98d6ce48a0e59a25f80a54db708c3319e248973
[291] https://github.com/oniblok/oniblock/blob/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72/LICENSE
[292] https://github.com/oniblok/oniblock/blob/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72/contracts/src/OniblockHook.sol
[293] https://github.com/oniblok/oniblock/tree/b468b037e14d7b4dc0dc09a1a02d871b3bb0fa72
[298] https://github.com/smartcontractkit/chainlink-evm/blob/cfc3cc2381a2c83ba0e3242ed740609a800f5fff/LICENSE
[300] https://github.com/smartcontractkit/chainlink-evm/blob/cfc3cc2381a2c83ba0e3242ed740609a800f5fff/contracts/src/v0.8/shared/interfaces/AggregatorV3Interface.sol
[301] https://github.com/smartcontractkit/chainlink-evm/tree/cfc3cc2381a2c83ba0e3242ed740609a800f5fff
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
[321] https://github.com/Uniswap/uniswap-ai — Uniswap AI developer tools
[322] https://github.com/Mattboss10/Strata/blob/f8ea84a72bebbff0a92239a86022bb9c89bdc757/README.md — Mattboss10/Strata README at pinned revision f8ea84a72bebbff0a92239a86022bb9c89bdc757
    > "A signal-driven dynamic fee hook for Uniswap v4 that adjusts swap fees in response to a reputation-weighted, commit-reveal oracle — an attempt at mitigating loss-versus-rebalancing (LVR) without hardcoding a single static fee."
    > "- **`SignalOracle.sol`** — a round-based commit-reveal oracle. Participants stake ETH and commit to a hidden value, reveal it, and the contract aggregates revealed values into a reputation-weighted signal. A settler later posts the realized outcome; accurate reporters are rewarded from a slashed-stake pool, inaccurate and non-revealing reporters are slashed."
    > "- **`LvrFeeHook.sol`** — a `beforeSwap`-only Uniswap v4 hook that reads the oracle's current signal and computes `fee = clamp(BASE_FEE + signal, MIN_FEE, MAX_FEE)`, applied via `OVERRIDE_FEE_FLAG`. If the signal is older than `MAX_SIGNAL_AGE`, the hook falls back to `BASE_FEE` rather than acting on stale data."
[323] https://github.com/Mattboss10/Strata/blob/f8ea84a72bebbff0a92239a86022bb9c89bdc757/LICENSE — Mattboss10/Strata LICENSE at pinned revision f8ea84a72bebbff0a92239a86022bb9c89bdc757
    > "Permission is hereby granted, free of charge, to any person obtaining a copy"
