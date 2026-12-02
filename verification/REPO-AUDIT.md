# Selected repository pin and licensing evidence audit

**Status:** evidence review only; not product approval.  
**As of:** 2026-11-19 (live public GitHub checks during this audit).  
**Scope:** read-only review of the 18 selected entries in `research/reuse-toolchain/repos.json`, plus retained Uniswap SDK, Uniswap AI, Strata, and Uniswap API captures. No product code, checkout, test/build, Git initialization, deployment, publishing, credential lookup/use, or form submission was performed.

## Result at a glance

- **18/18** selected rows had syntactically valid full 40-character lowercase hexadecimal pins. For every row, public GitHub metadata returned the intended canonical `owner/repo` and URL, the commit endpoint returned exactly the requested SHA, and the recursive tree was accessible and not truncated. All `source_paths` selected in the manifest were present at that tree revision; for the SDK/contracts row with no selected source path, this is not evidence of an adopted source.
- Current exact source checks were read-only. At least one representative source file at the precise commit was fetched and its SPDX header inspected for all source-bearing rows; for every manifest source path, the recursive tree confirmed the path exists. This audit did **not** fetch and perform a full content/license review of all 84 listed source paths.
- Four retained local Git checkouts were identified and compared by Git object SHA: `Uniswap/v4-template`, `Uniswap/v4-core`, `Uniswap/v4-periphery`, and the template’s nested `OpenZeppelin/uniswap-hooks` submodule. The first three checkouts have the exact pinned HEAD and all checked source/README/license/submodule metadata blobs match their remote contents (**7/7, 15/15, 9/9**). The retained OpenZeppelin nested submodule is at `e59fe72c110c3862eec9b332530dce49ca506bbb`, not the selected library SHA `b5f10574f943911635754dd76ed6ce95858b7d93`; **0/5** compared available files match and **3** selected paths are absent locally. This is a template submodule-vs-independent candidate mismatch, not evidence that the selected SHA is unreachable; the pinned public source is accessible.
- No positive source-reachability errors occurred. One supplementary documentation URL guess returned HTTP 404 in a diagnostic check; correct current documentation URLs were then discovered via search and fetched as Markdown with HTTP 200. No repeated failing 403/404 calls were made.
- The project folder itself has **no `.git` root** (`git status` returned `fatal: not a git repository`); therefore no aggregate implementation/shared-tree cleanliness or report commit status is asserted. Only this audit report is written here.

## Exact audit method and command record

GitHub CLI `gh 2.97.0` was available and authenticated before use. `gh auth status` showed an active account and token scopes; **no token value was read, copied, printed into this report, or used outside `gh`**. Public repository reads used `gh api`; no writes were issued.

The bounded repo-level verification issued **54 logical `gh api` calls**, exactly three per selected row:

1. `gh api repos/{owner}/{repo}` — canonical repository name/URL, default branch, archived state and repository license metadata.
2. `gh api repos/{owner}/{repo}/commits/{FULL_SHA}` — exact commit SHA/tree binding.
3. `gh api repos/{owner}/{repo}/git/trees/{FULL_SHA}?recursive=1` — tree completeness, selected path reachability, license filenames and gitlinks.

The recursive tree query was parsed by Python and every selected tree had `truncated:false`. To inspect actual bytes and headers, additional read calls used `gh api graphql -f query=...` for selected content at pinned revisions, `gh api repos/{owner}/{repo}/contents/{path}?ref={FULL_SHA}` for representative source paths, and `gh api repos/{owner}/{repo}/git/blobs/{BLOB_SHA}` for representative UNLICENSED evidence. No attempt was made to clone repositories or run any source.

Retained local checkouts were inspected with `git -C ... rev-parse HEAD`, `git -C ... status --short`, `git -C ... submodule status`, `git -C ... ls-tree`, and a Python Git-blob SHA-1 comparison using Git’s `blob <length>\0<bytes>` object format against the live GitHub blob IDs. No local source files were edited.

The final rerun of repo metadata/commit/tree checks recorded **54 successful logical API invocations, zero errors**, using this exact Python batch logic (for each manifest row):

```text
for row in json.load(open("research/reuse-toolchain/repos.json"))["repositories"]:
    gh api repos/{row.owner}/{row.repo}
    gh api repos/{row.owner}/{row.repo}/commits/{row.head_sha}
    gh api repos/{row.owner}/{row.repo}/git/trees/{row.head_sha}?recursive=1
```

The initial `gh` preflight printed masked credential status only; output was not copied into the evidence artifact. One local path-enumeration command with incorrectly escaped Python syntax failed before reading data; the subsequent corrected command succeeded. There was also one failed doc-URL probe (404) as described above. These diagnostic failures do not affect pin verification.

## Selected pins — exact remote results

Every row below had matching API canonical name/URL and exact commit SHA; every recursive tree was complete (`truncated:false`). “Selected paths” are from the manifest. Repository-level `licenseInfo`/`license` is GitHub metadata, not a substitute for per-file SPDX or terms.

| # | Pinned repository | Exact SHA (abbreviated) | Tree blobs | GitHub license metadata | Relevant finding |
|---:|---|---|---:|---|---|
| 1 | [Uniswap/v4-template](https://github.com/Uniswap/v4-template/commit/1fbf95547791f0821a170b88c750cb2e04e6818b) | `1fbf9554…e6818b` | 36 | MIT | Root `LICENSE` MIT; selected example and test carry SPDX MIT. Three gitlinks (forge-std, hookmate, OZ hooks) must be treated as independent pins. |
| 2 | [Uniswap/v4-core](https://github.com/Uniswap/v4-core/commit/bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6) | `bea7f6d1…9feee6` | 233 | null | Dual root license files; selected interfaces report SPDX MIT, `PoolManager.sol` is BUSL-1.1. Do not infer permissive reuse for implementation from MIT interfaces or API null. |
| 3 | [Uniswap/v4-periphery](https://github.com/Uniswap/v4-periphery/commit/c6e4754dab11bd38c6f08ac51c3c868569e93d64) | `c6e4754d…e93d64` | 298 | MIT | Root `LICENSE` is MIT; representative selected source SPDX MIT. Same-revision README explicitly says GPL 2.0. Treat README/LICENSE disagreement as material unresolved legal conflict; no wholesale reuse. |
| 4 | [OpenZeppelin/uniswap-hooks](https://github.com/OpenZeppelin/uniswap-hooks/commit/b5f10574f943911635754dd76ed6ce95858b7d93) | `b5f10574…58b7d93` | 182 | MIT | Root license and representative `BaseHook`/`CurrencySettler` SPDX MIT. README describes library as experimental/unaudited; API compatibility is not established by reachability. |
| 5 | [Vectorized/solady](https://github.com/Vectorized/solady/commit/258f67cc71e39cff307b726939ade17e9d8bcf5c) | `258f67cc…d8bcf5c` | 470 | MIT | `LICENSE.txt` and selected math source MIT. Inspect each imported source/lineage before copying. |
| 6 | [foundry-rs/forge-std](https://github.com/foundry-rs/forge-std/commit/15b2df92a05d4d2f76a06653872fefb287e0e01c) | `15b2df92…7e0e01c` | 80 | Apache-2.0 | Both `LICENSE-APACHE` and `LICENSE-MIT` present; selected `Test.sol`/`Vm.sol` state `MIT OR Apache-2.0`. |
| 7 | [foundry-rs/foundry](https://github.com/foundry-rs/foundry/commit/9b2e485999acad0a92df356f60e068848e7e62a7) | `9b2e4859…e7e62a7` | 2,597 | Apache-2.0 | Both root MIT and Apache license texts; README says either license at user's option. Repo HEAD is not itself a selected stable binary release. |
| 8 | [Reactive-Network/reactive-lib-omni](https://github.com/Reactive-Network/reactive-lib-omni/commit/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8) | `3ade0dcf…0c0cce8` | 18 | null | No license file in tree; representative interface has SPDX `UNLICENSED`. No permission inferred; source reuse blocked pending explicit rights. |
| 9 | [Reactive-Network/reactive-lib](https://github.com/Reactive-Network/reactive-lib/commit/f6990ce3526928d039fec78855b2004ff8d65c9f) | `f6990ce3…8d65c9f` | 21 | null | No license file; representative source SPDX `UNLICENSED`. Old API contrast only, rights unresolved. |
| 10 | [Reactive-Network/reactive-smart-contract-demos](https://github.com/Reactive-Network/reactive-smart-contract-demos/commit/6fd02ce56d110762b9cecbacbf4374aa5951d491) | `6fd02ce5…5951d491` | 99 | null | No repository license; representative demo source SPDX `UNLICENSED`. Reference only; README/examples do not convey a copying grant. |
| 11 | [smartcontractkit/chainlink-evm](https://github.com/smartcontractkit/chainlink-evm/commit/cfc3cc2381a2c83ba0e3242ed740609a800f5fff) | `cfc3cc23…00f5fff` | 2,380 | NOASSERTION | Root LICENSE has an MIT statement plus exceptions/portions; representative `AggregatorV3Interface.sol` is SPDX MIT. Audit exact interface/release and any copied implementation independently. |
| 12 | [brevis-network/brevis-sdk](https://github.com/brevis-network/brevis-sdk/commit/ab144820672d16962c0c4a7c6e074fa4e5ae68c2) | `ab144820…4e5ae68c2` | 128 | MIT | Root license file is MIT. Go SDK is optional attestation/prover infrastructure, not a core Solidity hook dependency. |
| 13 | [brevis-network/brevis-contracts](https://github.com/brevis-network/brevis-contracts/commit/62c7a0ece6b7d6723c87b4731f01976ca9ed39ec) | `62c7a0ec…c9ed39ec` | 637 | MIT | Root MIT file exists; manifest has no selected source path, so no source-path-level reuse recommendation was verified. |
| 14 | [guglxni/STRATUM](https://github.com/guglxni/STRATUM/commit/b1e98f489218f2048eeb5579091997a6ab46ba29) | `b1e98f48…6ab46ba29` | 367 | MIT | Root MIT and representative selected sources SPDX MIT. User-owned provenance/permission still distinct from technical pattern similarity; submodules separately pinned. |
| 15 | [OoJae/hindsight-hook](https://github.com/OoJae/hindsight-hook/commit/63efd09c79f903c50ceefcb935501915d9b8261b) | `63efd09c…d9b8261b` | 224 | MIT | Root MIT and selected source SPDX MIT. Competitor/reference-only; embedded submodule licenses and compatibility remain separate. |
| 16 | [Hijanhv/lambda-protocol](https://github.com/Hijanhv/lambda-protocol/commit/fabd4a7c60b7d814c3481b3ac80e0d4f34c5653f) | `fabd4a7c…34c5653f` | 138 | MIT | Root MIT and representative vault/reactive sources SPDX MIT. Competitor/reference only; no product adoption or claim verification. |
| 17 | [Manuel-dev01/darwin](https://github.com/Manuel-dev01/darwin/commit/59b2ba5b7fcebeab249c3359f5d4a08cc26cfe3e) | `59b2ba5b…26cfe3e` | 58 | MIT | Root MIT and selected vault module SPDX MIT. Near-neighbor/reference only; no copying recommendation. |
| 18 | [KaushalGoud/curator-vault](https://github.com/KaushalGoud/curator-vault/commit/860618b7ac3b236c6884ff0e5f91c218c1ec9f5c) | `860618b7…1ec9f5c` | 475 | null | No project root license; representative source SPDX MIT is insufficient to grant whole-repository permission. Embedded third-party Brevis SDK license exists but does not license the project’s own code. Reference-only. |

### Source provenance / API and pin compatibility

- The exact template commit is pinned to old submodule gitlinks: forge-std `8bbcf6e3f8f62f419e5429a0bd89331c85c37824`, hookmate `33408fbc15e083eb0bc4205fa37cb6ba0a926f44`, and OZ hooks `e59fe72c110c3862eec9b332530dce49ca506bbb`. These are not the candidate current selected versions by default. The template remappings pass through nested hook-library dependencies. Any proposed documentation must state a coherent dependency graph instead of implying that substituting a separate newer library SHA is automatically build-compatible.
- Other core gitlinks are independently pinned: core uses forge-std/OZ contracts/Solmate; periphery uses Permit2/core; OpenZeppelin hooks uses forge-std/OZ contracts/core/periphery. Verify those exact linked commits and each license if their code is adopted. A parent commit SHA is not a complete transitive dependency lock.
- Current-vs-legacy Reactive API behavior is version-sensitive. The current Omni representative interface at the pinned revision is SPDX `UNLICENSED`; its typed callback surface is not interchangeable with the older `reactive-lib`/demo pattern. Do not promote old callback examples to current integration instructions.
- Chainlink selected feed interfaces are present at the captured `develop` SHA with SPDX MIT, but the row itself warns that this moving development head is informational, not a release pin. The recorded release file does not establish which Solidity contracts release is intended. For deployment/build docs, select and verify a particular `contracts-v*` release plus its exact interface/license tree. Chain support, a target-chain feed address, and stale-answer policy remain unverified here.
- `foundry-rs/foundry` selected SHA is a source commit on `master`; it does not establish a reproducible Foundry stable binary release or tested compiler compatibility. The template says stable Foundry, but no Foundry run occurred.
- UHI10/UHI9/UHI11 competitor repositories in rows 15–18 remain comparison/reference evidence. Their text, tests, deployment or prize claims were not run or independently validated by this pin/license audit. Do not carry their claimed awards, test outcomes, deployment status, or design safety into EnsembleLP evidence.

## Local capture reconciliation

Four exact local source checkouts were compared against public tree/commit/blob data, reading their files only:

| Retained source | Local HEAD vs selected SHA | Checked representative source/README/license/gits | Result |
|---|---|---:|---|
| `research/uniswap-stack/notes/v4-template` | exact | 7 files | all unchanged / exact blob match |
| `research/uniswap-stack/notes/v4-core` | exact | 15 files | all unchanged / exact blob match |
| `research/uniswap-stack/notes/v4-periphery` | exact | 9 files | all unchanged / exact blob match |
| `research/uniswap-stack/notes/v4-template/lib/uniswap-hooks` | mismatch: local parent gitlink `e59fe72…` vs independently selected `b5f10574…` | 5 present files compared | all 5 differ; three selected manifest paths absent locally. The selected remote revision is directly accessible and separately reviewed at representative files. |

For the first three, checked entries include all manifest `source_paths`, `README.md`, root license files and template `.gitmodules`; reported counts count compared files, not all repository blobs. For the nested OpenZeppelin checkout, the local LICENSE blob also differs from the selected remote LICENSE blob. Do not treat its files as byte evidence for the selected independent candidate.

The supplementary `research/integrator` JSON trees and captures are **not tracked by Git** in the project folder. Their local byte hashes were still calculated and compared to live pinned blobs:

| Supplementary capture | Recorded SHA | Content compared | Result |
|---|---|---|---|
| Uniswap/sdks, `sdks-head.txt` | `4a96e8c85e28e156634f1bccb206f49b4aa0bc61` | `sdks/v4-sdk/LICENSE`; `sdks/v4-sdk/package.json` | exact commit; both captured bytes match GitHub blob IDs and raw content. v4 SDK package says MIT, version 2.4.7, Node >=18. |
| Uniswap/uniswap-ai, `uniswap-ai-head.txt` | `989dbafd07009769826f8692fe09b2cb2f686a24` | root `LICENSE`; liquidity-planner `SKILL.md` | exact commit; both captured bytes match GitHub blob IDs/raw content. Skill is MIT-declared in front matter; it contains procedural shell/network guidance and is untrusted reference data, not an instruction for this agent. |
| Mattboss10/Strata, `strata-metadata.json` | **`f8ea84a72bebbff0a92239a86022bb9c89bdc757`** | `LICENSE`; `README.md` | exact SHA read from metadata file, then exact remote commit/tree inspected; both local captures match exact pinned remote blobs. README describes a signal-driven dynamic fee hook with time-based staleness fallback and contains its own backtest/chain/test claims. Those numerical/performance/test claims were not executed or audited here. |

The local SDK/AI/Strata captures are content-verified retained bytes but are untracked files; this report does not claim they survive packaging or are included in a future submission. SHA-256 of the six selected supplementary captured files are recorded in the retrieval output but are not needed as a second identity once GitHub blob IDs and raw bytes matched.

## Licensing disposition and uncertainties

**Clearer permissive candidates, file-specific only:** template MIT; v4-core source paths whose exact SPDX is MIT (selected interfaces/libraries), not its BUSL implementation; OpenZeppelin hook library and Solady files at exact MIT-marked paths; forge-std files with explicit dual-license selection; Chainlink `AggregatorV3Interface.sol` at the pin. Preserve notices and inspect every copied file/dependency.

**Unresolved or conflict-flagged:**

1. **v4-core:** GitHub repository license metadata is null; root has BUSL and MIT texts. Exact source identifies `PoolManager.sol` as BUSL-1.1 while interface files identify MIT. The BUSL grant/change date/Additional Use Grant terms and file scope have not been legally interpreted for EnsembleLP use. Treat any implementation copying as requiring legal review.
2. **v4-periphery:** the exact LICENSE bytes are MIT but README on the same selected commit says GPL-2.0. The API’s MIT label and an MIT SPDX header on `SafeCallback` do not dispose of this repository-level disagreement or every file’s licensing. Do not state an unqualified “periphery is MIT” conclusion; seek legal clarification before reuse.
3. **Reactive Omni library, legacy library, demos:** API license null; no license files; representative Solidity sources say `UNLICENSED`. No copy/use permission can be inferred from public reachability, official branding, or interface availability. Current Omni source is rights-blocked for reuse pending written clarification.
4. **CuratorVault:** no project-level license; its own source header(s) cannot license a whole project, and its README says one file is copied from Brevis SDK. Do not copy source; review each actual file and embedded third-party provenance only if separately justified.
5. **Chainlink:** repository license API says `NOASSERTION`; root LICENSE includes a general MIT statement and exceptions/portions. The sampled exact interfaces are MIT-marked, but no blanket claim is made for unrelated Solidity or Go code.
6. **Submodules/third-party/vendor:** template/core/periphery/OZ and comparison repos expose independent gitlinks, some with stale or differing dependency SHAs. File-level SPDX plus root notices/third-party provenance still need review for any actual import or copied distribution.

This is source identification and evidence triage, not legal advice or a legal opinion. No source was copied into implementation.

## Live public documentation/capability evidence (distinct from source pins)

Current official docs were retrieved read-only via HTTPS on 2026-11-19 after live search found the current paths. The project’s three `research/integrator/official-api/page-*.html` captures contain related documentation, but their date/raw bytes were not captured during this task; they are not presented as proof of same-day currentness.

- Uniswap LP API integration guide: <https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide.md> (live Markdown HTTP 200). It states all requests require an API key, advises server-side key storage/proxying and not shipping the key to the frontend, describes API-generated transaction data, tells the integrator to validate payloads, request user signatures, and broadcast via its own RPC. The guide documents v2/v3/v4 create/increase/decrease operations, v3/v4 fee claims, and approval/permit flows. This is current doc-described API capability, not a claim that EnsembleLP has a key, application or compatible flow.
- Uniswap LP endpoint reference: <https://developers.uniswap.org/docs/api-reference/create_position.md> (live Markdown HTTP 200). It documents `POST /lp/create`, V3/V4 pool creation or existing pool inputs, transaction request fields, optional simulation/gas estimate, and API key header. No API request, credential lookup, transaction signing or chain call was attempted.
- Uniswap v4 unlock guide: <https://developers.uniswap.org/docs/protocols/v4/guides/unlock-callback-and-deltas.md> (live Markdown HTTP 200). It describes unlock callback and delta resolution via settle/take and warns that estimated liquidity amounts need not equal actual modification deltas. This is documentation guidance, not successful integration evidence.
- Current Uniswap AI skill at exact `uniswap-ai` SHA describes generating LP deep links and requesting pool data; it is a software-agent prompt skill, not production-service assurance. Its procedural commands are untrusted source data and were not executed.

Current official docs were initially tried at three guessed URL paths, which returned 404. Those guessed paths are intentionally not cited as current sources; the corrected live URLs above returned 200. Public doc content says Uniswap’s LP API is a transaction-builder, while the signer and RPC broadcaster remain integrator/user responsibilities. It does not verify compatibility with a custom EnsembleLP pool/hook or a future design.

## Not verified / explicit boundaries

- No EnsembleLP contract/source build, toolchain compatibility, static analysis, unit/fuzz/invariant test, chain deployment, hook address/permission validation, product security/economic validation, or end-to-end integration was performed. **There is no test result in this audit.**
- No Reactive Network event delivery, subscription, Omni API execution, callback, feed availability, target-chain address, RPC behavior, or service SLA was tested.
- No prize, eligibility, deadline, late-entry process, organizer contact, or submission status was checked or inferred.
- Exact GitHub source reachability does not establish operational behavior, license sufficiency, a complete dependency lock, or product adoption approval. Selected behavioral descriptions remain source/doc facts only.
- `repos.json` claims a v4-core `LICENSE` set in `licenses/`; recursive tree exposes dual files there. Its listing step initially classified `licenses/BUSL_LICENSE` and `licenses/MIT_LICENSE` as license files, despite the final status summary counting no top-level `LICENSE` basename. This reflects the summary’s simplified license-filename matcher, not an absence of licenses; the relevant files and hashes were independently checked.
- The final public-GitHub command budget remained below 70 logical calls. The 54-command final pass is precisely countable; earlier targeted per-file capture checks consumed additional calls. No repetitive failed-call retry loop was used.

## Evidence files and source links

- Selected pin manifest: [`../research/reuse-toolchain/repos.json`](../research/reuse-toolchain/repos.json)
- Supplementary retained captures: [`../research/integrator/`](../research/integrator/)
- Exact commit links are supplied row-by-row above. For full SHAs, click the linked commit URLs rather than relying on shortened display hashes.
- Official docs: current LP integration, LP create endpoint, and v4 unlock/delta guidance linked above.

**Disposition:** pin/source-reachability portion passes for all 18 selected SHA rows; key local template/core/periphery captures match, while the nested OZ gitlink differs from the separately selected current candidate. Licensing remains conditional for per-file permissive candidates, materially conflicted for v4-periphery, BUSL-scoped for parts of v4-core, and unresolved/blocked for Reactive sources and CuratorVault. This evidence review gives **no final product approval**.
