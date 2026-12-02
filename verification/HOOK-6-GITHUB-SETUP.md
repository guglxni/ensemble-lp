# HOOK-6 GitHub setup receipt

Date: 2026-12-02

Workspace: `/Users/aaryanguglani/Projects/ensemble-lp`

## Outcome

- Created and verified the **private** repository `guglxni/ensemble-lp` at `https://github.com/guglxni/ensemble-lp`.
- Initialized root Git on `main` and set `origin` to that repository.
- Curated the README, reproduction and research documentation, original brand assets, five technical diagrams, GitHub templates and ignore rules.
- **No commit or push occurred.** The existing SSH signing key could not be unlocked by the available signing path. Git reported `incorrect passphrase supplied to decrypt private key` and `failed to write commit object`. No passphrase was requested, no signing check was disabled, and no unsigned override was used.
- The remote remains empty. This is a metadata-only private repository until a signed commit can be made and pushed.

This receipt is not protocol, demo, security, economic or submission approval.

## GitHub readback

| Field | Verified value |
|---|---|
| Owner / repository | `guglxni/ensemble-lp` |
| Visibility | `PRIVATE`; `isPrivate = true` |
| Empty remote | `isEmpty = true`; `git ls-remote --symref origin HEAD` returned no refs |
| Description | `Forecast-weighted Uniswap v4 liquidity with commit/reveal scoring, deterministic allocation, vault exits, and replayable local evidence.` |
| Topics | `amm`, `defi`, `ethereum`, `forecasting`, `foundry`, `liquidity-management`, `onchain-analytics`, `solidity`, `uniswap-hooks`, `uniswap-v4` |
| Wiki | Disabled |
| Projects | Disabled by explicit API PATCH after readback showed the creation default was still enabled |
| Default branch | API reports `main`; GraphQL has no branch ref because the remote is empty |

No public visibility, organizer contact, submission, testnet/mainnet transaction or credential-bearing source change was made.

## Created or edited paths

### Root and documentation

- `README.md` — replaced with the curated product, architecture, mechanism, evidence and reproduction guide.
- `CONTRIBUTING.md` — replaced with behavior-first development, evidence, review, signing and license policy.
- `.gitignore` — narrowed for credentials, transient state, nested checkouts, raw research captures and replay-required evidence inclusion.
- `docs/RESEARCH-FOUNDATIONS.md` — new source register and implementation/evidence mapping.
- `docs/REPRODUCE.md` — new exact toolchain, dependency, test, offline verification and fresh replay guide.
- `verification/HOOK-6-GITHUB-SETUP.md` — this receipt.

### GitHub templates

- `.github/ISSUE_TEMPLATE/config.yml`
- `.github/ISSUE_TEMPLATE/bug_report.yml`
- `.github/ISSUE_TEMPLATE/feature_request.yml`
- `.github/PULL_REQUEST_TEMPLATE.md`

No CI workflow or unrun status badge was added.

### Brand assets

- `assets/brand/ensemblelp-logo.svg`
- `assets/brand/ensemblelp-logo.png`
- `assets/brand/ensemblelp-banner.svg`
- `assets/brand/ensemblelp-banner.png`
- `assets/brand/ensemblelp-social.svg`
- `assets/brand/ensemblelp-social.png`

### Diagrams

- `assets/diagrams/architecture.svg`
- `assets/diagrams/architecture.png`
- `assets/diagrams/forecast-lifecycle.svg`
- `assets/diagrams/forecast-lifecycle.png`
- `assets/diagrams/allocation.svg`
- `assets/diagrams/allocation.png`
- `assets/diagrams/vault-exit.svg`
- `assets/diagrams/vault-exit.png`
- `assets/diagrams/evidence-replay.svg`
- `assets/diagrams/evidence-replay.png`

No binding specification, protocol source/test, demo runner, demo evidence, existing review or review manifest was edited.

## Visual identity and QA

The assets use the existing frontend's dark green surfaces, lime primary accent, mint secondary accent, violet tertiary accent, Inter/system sans and monospace evidence labels. The five-bin mark is original and uses no external image, font, script or remote SVG reference.

Renderer: local macOS `sips-316`. Chrome headless rendering was unavailable in the sandbox; it was not used as evidence. PNGs were rendered directly from the local SVGs with `sips`.

Verified:

- eight XML-parseable SVGs with unique IDs, titles and descriptions;
- eight readable PNGs whose dimensions exactly match their SVGs;
- valid internal diagram link endpoints and no remote `href` or CSS import;
- browser DOM bounds checks for diagram text and link targets, with the detected architecture, Vault and replay overflows corrected;
- visual inspection of the logo, banner, social card and all five diagrams;
- a 64×64 logo render remained recognizable;
- final social preview is 1280×640 and showed no clipping, overlap or legibility issue.

Coordinator follow-up: the banner subtitle was split into two shorter lines after coordinator visual review found potential crowding near the chart. The SVG was re-rendered with the same `sips-316` path at 1600×640 and visually rechecked; the original SVG/PNG are preserved in excluded scratch under `ensemblelp-brand-coordinator-backup/`. Updated banner hashes are recorded below.

| Asset | SVG SHA-256 | PNG SHA-256 |
|---|---|---|
| Logo | `3d64439b4ce5ebef4f9fcb9e58dabbe481a0f500cf2e52bac4ab401c85e06067` | `983128b852f937052c6c15d22af20c89a79bab0fd3db85f997e2923fa2f6d375` |
| Banner | `ac95866652c8c2a575a7f848ed051b6881fc41c044fdf0e509b2757d43f57207` | `216905c01870fa5ebeeda0dcb72e1793e3929ae4b5b6d84c5126d600158e5162` |
| Social | `f8ecfa072d0be6b4b6efed13ec728d6b041e8de51bfd4369e6fce5d6409f74d2` | `898d0a3bbe9c88c05686c270cf10446c68c3a2e90bb8a74f2e24f6470a980aa9` |
| Architecture | `082a651869d589698243446c920017ed4563d8f5624dcd68ef04a1aa5e6b67bd` | `39a35c997352cb3c8c11222a136d87f22d698c91f0b6ad58ac450db83128b688` |
| Forecast lifecycle | `8bea0093d187ecd2c08d764314657f218da1cfaeb73a08adf8cfff6636fe3690` | `657b29227f4f2f966e0f51103793e6870240649996d7be985ca24c660381ffa9` |
| Allocation | `81c0edc75f39e2e65a58850c0685061df73350107760bf38258b848c636002ac` | `e960bd890c476270ea865118543609b4ece84c787e2b13bb6702286f1bd1deb3` |
| Vault / exit | `9ec046988605f92ceb871339489326d26ff228bc7c0410e3728c90a4ddbf2873` | `598308e0274d3f2b0ea555d30a9df75560f28d1c92b14263fb39df3989a7c449` |
| Evidence / replay | `29a370a20ae79dc879e2279b8317433f54c03bbc1b9df914e8e213cd65eaf830` | `1e2bb0687a66e588929e2236bb38a3c7f5e9900710c790310f6386b70e028314` |

## Research mapping

`docs/RESEARCH-FOUNDATIONS.md` contains 36 registered sources and a scoped citation ledger. Strict citation verification passed with all 36 cited IDs present and no missing or unused ledger entries.

The mapping covers:

- proper/log scoring and Brier context;
- linear forecast combination, forecast-combination review, decision-focused pooling and Bayesian model averaging;
- Hedge/exponential weights and weighted-majority context;
- Uniswap v3/v4 concentrated liquidity, hooks, flash accounting and exact pinned v4-core files;
- flow-aware accounting, HWM/fee boundaries and ERC-4626's non-applicable single-asset boundary;
- LP/LVR, strategic liquidity, transaction-cost, inventory and risk research;
- deferred AIDLC, Chainlink, Uniswap API and Reactive integrations.

Exact titles, authors and URLs come from the retained citation packet, arXiv metadata, Crossref metadata and the official Uniswap v3/v4 whitepapers. The document distinguishes implementation adaptation from reproduced research results and makes no novel-proof or economic-performance claim.

## Git inventory and secret scan

- Root branch: `main`; no commits yet.
- Curated index before this receipt: 710 files, all regular mode `100644`; zero gitlinks and zero symlinks.
- Required replay artifacts are included under `demo/local/artifacts/`, `demo/local/broadcast/`, `demo/vault/artifacts/` and `demo/vault-replay/artifacts/`.
- Nested `protocol/lib` and research reference checkouts are excluded.
- Raw credential-shaped research examples, API captures, competitor page dumps and raw capture directories were excluded from the curated index. Their working-tree files were not deleted or edited.
- `verification/gitleaks.json` and all new raw scanner reports remain outside the repository or ignored.

Final exact-staged-tree scan before this receipt:

| Field | Result |
|---|---|
| Scanner | Gitleaks `8.30.1`, `dir` mode, redacted console output |
| Target | Fresh `git checkout-index` export of the staged tree in excluded scratch |
| Findings | 76 generic-rule candidates |
| Resolved classification | 52 public local-chain addresses, 21 SHA-256 digests, 3 Solidity identifier expressions |
| Unresolved sensitive content | 0 |
| Candidate values printed | None |
| Raw report | Excluded scratch under `ensemblelp-secret-scan/`; not committed |

A reachable-history scan was not applicable because no commit exists. It remains required before any future push.

An unrelated active writer updated `research/multichain-reactive/ledger.json` after it was staged and continued adding untracked metadata files under `research/multichain-reactive/meta/` during final readback. Those changes were not created, overwritten or reverted by this task. They remain a working-tree cleanliness item for the eventual committer.

## Verification performed

- README, research, reproduction, contributing and PR-template relative links: all targets exist.
- Markdown code fences: balanced.
- Research citations: strict ledger verification passed.
- New/edited curated files: `git diff --cached --check` passed. A whole-initial-tree whitespace check also reported preexisting whitespace in retained logs and research captures; those files were not rewritten to make the check cosmetic.
- SVG/PNG structure, dimensions, hashes and visual QA: passed as recorded above.
- GitHub URL, privacy, description, topics, wiki/projects and empty remote: read back through `gh` and Git.

No Forge, Anvil, integrated demo replay or mutation command was run by this task. The separate reviewer owns those gates.

## Remaining gates

1. Unlock the existing signing key outside this task, then create a normal signed commit. Do not bypass signing.
2. Re-inventory the final staged tree, resolve the unrelated active-writer changes, rerun exact-tree and reachable-history secret scans, and only then push private `main`.
3. Read back the remote HEAD, tree, commit signature and repository metadata after pushing.
4. Complete the independently owned **final integrated-demo review in progress**. Do not relabel the candidate manifest as accepted.
5. Keep the root license unselected until the user chooses one.
6. Obtain separate explicit authorization for public visibility, external publication, organizer contact, submission or any testnet/mainnet action.
