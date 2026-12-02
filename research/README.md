# Research index and evidence provenance

## Scope and structure

Seven specialized delegated research workstreams supplied the initial material; later coordinator synthesis inspected public Uniswap API sources, canonical ERC-4626 source, GitHub repository metadata and source pins, checked the selected competitor Strata, corrected calculations and prepared tested reference fixtures. Research doesn't make EnsembleLP implemented or accepted.

**Citations:** historical source descriptions link to child agents' ledgers but collide across streams. The synthesized master registry is [`citations.json`](citations.json), with root document inline `[n]` mapping generated/pinned and source provenance listed at each end once render runs. [`source-map.json`](source-map.json) maps child-ID → master ID. **When browsing child-local `RESEARCH.md`, its numeric citations refer to its own child Source block**, not these global numbers. Don't substitute child citation IDs into root docs without mapping them.

[`citations-pre-synthesis.json`](citations-pre-synthesis.json) preserves the pre-merge baseline register [`child-verification.json`](child-verification.json) records the checked artifacts. The current merged URL source count is to be recomputed by verification, not inferred from an old 319/320 summary.

## Research streams

| Stream / limitation | Primary report | Payload and exact source records |
|---|---|---|
| Uniswap stack and code semantics | [`uniswap-stack/RESEARCH.md`](uniswap-stack/RESEARCH.md) | Hooks/static fee/periphery/readouts/PositionManager/Customaccounting选择的acquisitionstate and reuse license distinctions, not product status |
| UHI sponsor / existing sponsor project technology | [`uhi-sponsors/RESEARCH.md`](uhi-sponsors/RESEARCH.md) | Sources/catalogue/knownalready-pastprojectandcurrentunconfirmedtrack distinctions.ChainlinkFunctions sunset reported from current docs need not used. No active UHI 11 checklist inferred |
| ETHGlobal Uniswap prize winners | [`ethglobal-winners/RESEARCH.md`](ethglobal-winners/RESEARCH.md) | [`SOURCES.json`](ethglobal-winners/SOURCES.json): inspected 17 official winner awards **across 11 event-years** in delimited sample with exact URLs / selected repos/SHAs/licenses. Neither exhaustive pub category census nor judges rationale[37][47] |
| Research/TradFi constructions | [`research-tradfi/RESEARCH.md`](research-tradfi/RESEARCH.md) | Manuscript/primary-text/source dates and quoted evidence; LP, LVR, eligibility, individual LP competitiveness, active/passive accounting, Backtest/Sharpe/estimation and proper-scoring/online-weight distinctions. The paper-to-design map for guiding this pack is [PAPERS.md](PAPERS.md). |
| Closest competitors/security model | [`competitor-security/RESEARCH.md`](competitor-security/RESEARCH.md) | Darwin, CuratorVault, Strata, Substrate etc sources, exact Git has hsh as available, synthetic wrong prediction / profit and correct prediction / loss toy cases, upfront threat verification. No predecessor security audit transfers. |
| Open-source reuse/tooling | [`reuse-toolchain/RESEARCH.md`](reuse-toolchain/RESEARCH.md) | [`repos.json`](reuse-toolchain/repos.json), exact pinned checked pins, rawgithubmetadata/source/license files, selected base +comparators.Moreselectedevaluationsin [`../docs/REPO-INTEGRATIONS.md`](../docs/REPO-INTEGRATIONS.md). Report's legacy final source ID 77 has two conflicting URLs in checked source ledger; preserve explicit conflict /resolving map, don't silently replace with guessed citation. |
| Current Uniswap developer/API inventory | [`developer-api/RESEARCH.md`](developer-api/RESEARCH.md) | Graph APIs / router / LP scheme and public RPC evidence; no authenticated API executed here. Early strict-count warnings including seven registered-but-unused candidate sources must not be suppressed to obtain a green scoregraph. Parent direct current API guide improves concrete prefixclarification else state unknowns. |
| Coordinator integration checks | [`integrator/`] | ERC4626 canonical snapshot at 10eca 3..., reconciliation/Darwin direct source read, generated synthetic math fixture, current public API page html/textcopies/hashcalc,reusemetadata and source tree captures AI SDK etc. No repo cloned or product initialized, code compilation. |

## Current public API artifacts

`integrator/official-api/` contains HTTP-captured public HTML for trading quickstart ,current LP integration guide and create position, with text extraction **without scripts/styles**. Current public guide observed:

- LP host `https://liquidity.api.uniswap.org`, no version string appended to base;
- `check_approval` separate from `create`;
- current `v4BatchPermitData` signature path, base/unit deadline and optional gas fee;
- actual 1301 represented as a separate field value in the current create_position reference HTML; querying with authorized key and returned calldata are future proof steps;
- V4 ownership/feecollectionProviderNFTOKEN-positionManager different from planned direct router positionowner/tick/salts. [58][45]

None of these is a product working transaction ,endpointassetconversioncurrentactor, graphical view for essential. No brag "more capability used" from document links. Current official SDK package observation exposes @uniswap/v4-sdk2.4.7 at exact public monorepo HEAD as component licensed MIT; not selected runtime package, not tested app. Uniswap AI optional planning file, not forecast or agent owner.

## Synthetic reference evidence

- [`integrator/math-fixture.json`](integrator/math-fixture.json): current valid synthetic inputs and Decimal numerical reference results.
- [`integrator/math-fixture-negative-sign-error.*`](integrator/FIXTURE-NOTE.md): retained invalid Hedge-sign wrong intermediate plus explicit none canonical explanation.
- [`integrator/eip-4626.md`](integrator/eip-4626.md): 281-byte **incomplete obsolete** fetch; do not cite as canonical ERC.
- [`integrator/erc-4626-canonical.md`](integrator/erc-4626-canonical.md), metadata/json/hash: direct canonical source revision, not implementation license/compliance proof[320].

## Non-results must remain visible

No product hook/Vault/UI code, deployment, transacting signer, verified actual pool, supplied provider api keys/signature, audited security, statistical alpha, LP outperformance, live callback, Project ID, acceptance or form submission should be understood.

A retrieved docs page provides docs facts, sourceAPI facts, not actual integration. A GitHub pin + license file provides available -source inspection not app compiler compatibility /security/cleanreuserights. A package HTML `x-api-key:YOUR_API_KEY` is a public placeholder, not proof anyone has registered account. README/prize project claims stay historical author report, not coordinator execution.

Exact status beyond this index sits in [`../docs/EVIDENCE.md`](../docs/EVIDENCE.md) and [`../verification/AUDIT.md`](../verification/AUDIT.md). Tests check only listed documentation/reference helpers—not CI/product/data network complete.

## Sources

[37] https://dev.reactive.network/origins-and-destinations
[45] https://developers.uniswap.org/docs/api-reference/create_position
[47] https://developers.uniswap.org/docs/api-reference/get_supported_chains
[58] https://developers.uniswap.org/docs/liquidity/liquidity-provisioning-api/integration-guide
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
