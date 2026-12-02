# Research notes and audit boundaries

**Research:** ETHGlobal Uniswap prize winners relevant to EnsembleLP  
**Access date:** 2026-11-19  
**Workspace:** `/Users/aaryanguglani/Projects/ensemble-lp/research/ethglobal-winners/`

## Method

- Started at official ETHGlobal showcase pages. Included only rows whose individual official showcase page visibly labels a Uniswap/Uniswap Foundation prize under “Winner of”. Verified the event/year from ETHGlobal’s official event page. Kept the exact category wording and place when shown; used “place not shown” rather than inferring one.
- Used search only to discover candidates, then fetched first-party ETHGlobal pages directly and extracted page text and source-code links. ETHGlobal browser rendering was Cloudflare-blocked; ordinary public HTML delivered the official page body and links. No login or participant-only data was used.
- Used authenticated `gh api` reads of each linked repository’s default branch to identify the inspected latest commit, tree, selected implementation files, root/component license files and repository license metadata. Pin and file-specific URLs are listed in `SOURCES.json`; extracted metadata and selected source text snapshots are in the adjacent JSON audit files.
- Inspected actual source beyond README for six cases: OniBlock, TARE, Unify Finance, P.A.T, lpTOKEN.fun, and ALMA. Also spot-checked source/licensing for the wider sample. These are structural reads, not security reviews or executed builds.
- Treated project pages as submitter-authored evidence about their own project, not independent verification of deployments, performance, or judge reasoning. Treated GitHub default-branch pins as inspection snapshots only: the submission’s actual commit was not established.
- License classifications are conservative repository-level reuse screens. A project-level license does not grant rights over separately licensed dependencies or establish that every file is permissively licensed. Missing project license means no project-wide reuse permission was established.
- Candidate selection is representative, not exhaustive. Cross-year coverage spans 2023–2026, with 17 official ETHGlobal Uniswap prize winners. Uniforum is recorded as a strict relevance dead end (official prize, but hookless agent debate, not an LP forecast comparator); ALPS is excluded from the winner count because its showcase says “Created At Open Agents,” not an ETHGlobal event.

## Strict classification distinctions

- **Verified ETHGlobal Uniswap winner:** its official ETHGlobal project showcase explicitly displays a Uniswap/Uniswap Foundation award; event page confirms the event/year.
- **Project-source-only claim:** described as using Uniswap / has a source repo, but no official ETHGlobal Uniswap prize label was established. Not counted as a winner.
- **Other event or finalist only:** not counted. A non-ETHGlobal event award or ETHGlobal finalist label does not become a Uniswap prize.
- **Unknown:** lack of search evidence is not proof of nonexistence. Do not generalize this sample into an exhaustive statement about every historical ETHGlobal event.

## Material source observations

- **proto:** official prize is verified, but it is a v3/Aave market-making project, not v4. The inspected `Strategy.sol` marks the signature check as TODO/commented and runner registration sets the mapping directly. Do not port it as an authorization pattern.
- **UniV4Backtester:** official award is verified, but the inspected source snapshot’s main backtester Solidity file only defines event structs; the repo has a collector, not an evident complete engine matching the showcase. Do not claim the award validates a reproducible backtest implementation.
- **Curvy:** official award and root MIT license are verified, but the inspected `src/CurveTest.sol` says SPDX `UNLICENSED`; do not copy that file based solely on the root license.
- **Dynamic AMM Fees:** root repository license metadata is null; separate Uniswap and PancakeSwap subtree license files say MIT. The hook’s provider read shown in the inspected source does not check round timestamps and the fee law lacks an obvious cap; this is a code inspection note, not a full exploit assessment.
- **Unify Finance:** `contract/LICENSE` is MIT but the nested v4 periphery example subtree carries GPL. The reputation subscriber has transfer semantics; the separate rebalance hook is exploratory and its `rebalance()` is empty.
- **Watchtower:** BUSL-1.1 custom terms; not considered a permissive copy candidate. Linked-list/callback work is a design risk prompt, not a measured gas claim.
- **P.A.T:** MIT root license; implementation separates request/handler/strategy adapter paths, but the TEE and authorized swap handler remain material trust assumptions.
- **Private FHE Intents:** source contract SPDX says MIT, but there is no root project license; `hardhat/LICENSE` is a Zama BSD-3-Clause text. These do not establish blanket project reuse rights.
- **ALMA:** showcase describes a restricted delegated executor; at the inspected pin `backend/src/lib/call-validator.ts` explicitly says hackathon stub and allows all calls. This is a discrepancy between a page claim and one inspected repository path—not a claim about private/deployed code or judges.
- **OniBlock:** useful design analog for signed bounded predictions, receipts and later calibration, but its binary toxic-flow score and dynamic-fee response are not an occupancy forecaster or realized LP PnL test.
- **TARE:** useful evaluation analog for explicit non-measurability and replayable quote evidence, not a full portfolio NAV/PnL accounting system.
- **lpTOKEN.fun:** passive fungible-share vault comparator, not an active curator or forecast aggregation design. Its source says BSD-3-Clause.

## Retrieval/tool issues

- `web_extract` was unavailable because the configured search provider was search-only. Switched once to public HTML retrieval of official ETHGlobal pages and did not circle through repeated extract retries.
- Browser navigation to ETHGlobal hit Cloudflare’s security check; public HTML retrieval succeeded.
- Initial repo path check showed the exact project directory exists but is not itself a Git repository; project materials are under its `research` folder. No project files outside the requested `research/ethglobal-winners/` directory were changed intentionally.
- Citation helper strict verification initially flagged coverage and >3 citations per sentence. The report was revised to cite sentence-by-sentence and verified with the task-specific ledger: `RESEARCH.md` has 100% declared provenance coverage and no sentence over the helper’s 3-citation limit. The ledger’s verbatim evidence-quote mode was not used; verification confirms citation IDs/URLs and coverage, not that all quoted or paraphrased claims are factually true.

## Deliverables

- `RESEARCH.md` — sourced synthesis, 17-row winner table, deep source case studies, UHI contrast, strict exclusions and EnsembleLP recommendations.
- `SOURCES.json` — exact official event/showcase/source-file/license links, inspected commit SHAs and licensing/reuse assessments.
- `CITATION_LEDGER.json` — report’s citation ID → exact URL map (including exact pinned source-file/license URLs).
- `official_pages.json`, `more_pages.json`, `uniforum_page.json`, `event_and_uhi_pages.json` — retrieved public event/showcase page text and links.
- `github_audit.json`, `github_audit_more.json` — GitHub API metadata, pinned trees, relevant selected source files, license-file text and notes for the inspected repositories.

No code was cloned into the product, no project code was copied for implementation, no tests or funds were used, no participants were contacted, and nothing was posted.
