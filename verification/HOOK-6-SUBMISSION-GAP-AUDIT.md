# HOOK-6 submission and UI gap audit

## Verdict

**A truthful local Hookathon package is not yet ready.** The accepted local product is substantially implemented and independently reviewed through HOOK-5B, and the owned-Anvil **core** demo is approved. The separate integrated Vault/deposit/direct-exit demo is **IMPLEMENTING**, not accepted evidence. Current root/submission/demo/status documents still predominantly describe the pre-implementation research pack.

No testnet/target-chain deployment, public repository, publication, organizer contact, UHI11 registration, Project ID, sponsor-track confirmation, or submission is established. No official UI, video, form-field, character-limit, deadline, or external deployment requirement is inferred here.

Audit discipline: this audit used the accepted receipts and current immutable application/protocol sources named below. It did not inspect or rely on mutable integrated-demo worker output. A read-only recomputation matched all **47/47** files in `verification/HOOK-5B-REVIEW-MANIFEST-03.json`; the manifest SHA-256 remains `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`. The root has no `.git` and no root `LICENSE*`/`COPYING*` file.

## 1. Status separation

### Finished within explicit local scopes

- **HOOK-0:** pinned Foundry/v4-core harness; not by itself an EnsembleLP hook (`verification/HOOK-0-TOOLCHAIN.md`).
- **HOOK-1:** five-bin validation, commitment hashing, deterministic two-curator aggregation; specification PASS and quality/security APPROVED.
- **HOOK-2:** commit/reveal lifecycle, cohort/policy, observation origin, finalized history; PASS/APPROVED.
- **HOOK-3:** real pinned-v4 AFTER_SWAP-only hook and direct router-owned center-position lifecycle; PASS/APPROVED.
- **HOOK-4A:** exact five-bin occupancy and close/finalization flushing; PASS/APPROVED.
- **HOOK-4B:** deterministic scoring and persistent influence; PASS/APPROVED. Scores are calibration nats, not LP return.
- **HOOK-4C1:** deterministic allocation mathematics; PASS/APPROVED, initially without router execution.
- **HOOK-4C2:** real five-range Router/Hook/PoolManager execution and evidence hashes; PASS/APPROVED.
- **HOOK-5A:** custom two-token shares and IDLE deposit/accounting scope; locally accepted. This is not ERC-4626 compliance.
- **HOOK-5B:** production Vault/Router direct partial/full exits, residual inventory, claims/obligations, comparator quarantine/recovery, canonical events, and success-only share burns; locally accepted on manifest 03 (`verification/HOOK-5B-ACCEPTANCE.md:3-7,23-30`).
- **Core local demo:** 33 receipts, 55 readbacks, 12 runtimes, 40 post-genesis blocks plus genesis; fresh-replay authentication APPROVED (`verification/HOOK-6-DEMO-REVIEW-04.md:3-7,15-22`). It does **not** execute Vault deposits/exits.
- **Synthetic interface:** a real local FastAPI/React forecast/calibration console exists and has specification/browser evidence. It remains synthetic and is not a chain UI (`frontend/README.md:1-3`; `frontend/src/App.tsx:75-107`; `backend/ensemblelp/api.py:69-121`).

### Implementing — do not cite as completed evidence

- The separate integrated Vault/deposit/direct-exit owned-Anvil demo. Its repaired design is accepted, but that verdict is explicitly **design only** (`verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-02.md:3-7,110-118`).
- The design's future paths and commands (`verification/HOOK-6-VAULT-DEMO-DESIGN.md:46-75`) are not proof that those files, transactions, receipts, replay comparisons, mutations, or acceptance results exist.
- Final HOOK-6 integrated review and coordinator acceptance must precede any integrated-demo claim in README, form copy, demo narration, UI, or package index.

### Missing or unresolved locally

- Truthful current README, protocol README, proposal/PRD status, submission draft, demo script, evidence register, and active review log.
- Final integrated-demo execution, mutation, fresh-replay, independent review, and acceptance evidence.
- A current evidence-led package manifest and a relocation/replay check from the actual staged package.
- A finally closed independent quality/security verdict for the latest synthetic-app repair snapshot. See §7.
- Authenticated production marks/oracle behavior; canonical scoring-module deployed runtime/address; target chain/token/PoolId/tick-layout selection; deployed linked libraries/runtime; target-chain gas/safety review; economic evaluation; production/user-funds approval (`verification/HOOK-5B-ACCEPTANCE.md:44-50`).
- Root product license, root Git repository, publishable source identity, public URL, and publication authorization.

### External or user-gated

- Whether an earlier Project Idea produced a Project ID; the literal ID and official update route are unknown.
- Late registration, continued eligibility, current deadlines, actual form fields/character limits, demo/video constraints, external-access requirements, judge weights, and any local/fork/testnet/live-deployment requirement.
- Current UHI11 sponsor/prize matrix and whether any sponsor integration is required. General sponsor pages and Request-for-Hooks fit do not establish these facts (`docs/ENTRY-GATE.md:17-37`).
- Repository visibility/name/license/contents, commit/signing/push/publication, testnet funding/deployment, credentials, organizer/sponsor contact, media creation/publication, and form submission.
- The historical user/form dates in `docs/ENTRY-GATE.md:19-21` are not independently revalidated current portal facts and must not be promoted to current rules.

## 2. Truthful local artifact map

| Package role | Include after stated gate | Evidence meaning / restriction |
|---|---|---|
| Reviewer entry | `README.md`, `PROPOSAL.md`, `PRD.md`, `docs/DEMO.md`, `docs/ENTRY-GATE.md`, `docs/SUBMISSION-FORM.md` | Rewrite current status first; the form remains local draft copy, not portal evidence. |
| Binding design | `ARCHITECTURE.md`, `MATH.md`, `docs/CONTRACTS.md`, `docs/ALLOCATION.md`, `SECURITY.md`, `TESTING.md`, `REQUIREMENTS.md`, `PLAN.md` | Preserve specification/history distinction; do not claim every proposed acceptance scenario ran. |
| Protocol source | `protocol/src/`, `protocol/test/`, `protocol/script/`, `protocol/foundry.toml`, `protocol/remappings.txt` | Real local source/tests; no deployment or production approval. |
| Protocol provenance | `protocol/README.md`, `protocol/dependencies.lock.json`, `protocol/NOTICE.md` | Update README; retain exact pins and per-file license boundaries. |
| Local dependency sources | Exact `protocol/lib/` content needed by the lock, without Git internals/caches | Required for offline local reproduction. External redistribution/publication still needs license review; local inclusion is not clearance. |
| Core demo implementation | `tools/demo/local_demo.py`, `tools/demo/test_local_demo.py`, `tools/demo/README.md` | Approved core-lifecycle harness only. |
| Core demo evidence | `demo/local/evidence.json`, `demo/local/replay-report.json`, `demo/local/artifacts/`, `demo/local/hook-initcode.txt`; retain referenced `broadcast/` and `logs/` when the selected evidence index references them | Captured local-Anvil evidence, not testnet. The artifact bundle is required by replay (`tools/demo/README.md:20-34`). |
| Synthetic interface preview | Authoritative `frontend/src/**/*.ts`, `frontend/src/**/*.tsx`, CSS, HTML, `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json`; `backend/ensemblelp/`, `backend/tests/`, both requirements files, backend/frontend READMEs | Label as local synthetic forecast/calibration UI. Exclude generated in-source JS/d.ts/tsbuildinfo and stale `.demo.json` from authoritative inputs (`frontend/README.md:5-13`). |
| Review evidence | Final spec/quality/manifest/acceptance receipts indexed in §7, plus `verification/HOOK-6-DEMO-REVIEW-04.md` and this audit | Preserve exact scope and hashes; historical slice counts are not current full-suite targets. |
| Integrated demo, later only | Actual accepted `tools/vault_demo/`, `protocol/script/LocalVaultDemo.s.sol`, any accepted demo test, `demo/vault-local/` evidence/artifacts/replay output, and its final independent acceptance receipt | Exclude while implementing. Add only after final acceptance and byte/hash verification. |
| Package QA | A newly generated HOOK-6 package manifest with relative path, size, SHA-256, inclusion/exclusion policy, and staged readback | Run checks from the staged package; do not reuse an older archive audit for changed bytes. |

Explicit exclusions: mutable worker output; `.git/` and nested Git internals; `node_modules/`, `.venv/`, `out/`, `cache/`, `dist/`, bytecode and transient caches; credentials, keystores, environment files, private salts and `.ensemblelp-private/`; unrelated research checkouts/raw captures unless separately justified; and **`verification/gitleaks.json`**. The raw scanner report is not verified redacted (`.gitignore:23-24`; `verification/SECRET-SCAN.json:455-457`). Metadata-only scanner summaries are not a clean-scan claim and need not be reviewer-facing.

## 3. Exact stale or contradictory current claims

The following are current-document corrections, not requests to rewrite preserved historical research baselines.

| Path and lines | Current claim/problem | Required truthful replacement |
|---|---|---|
| `README.md:3` | “Not an implemented product,” no contract/UI source, no build/integration | Local Solidity, FastAPI and React sources exist; pinned protocol builds/tests and local demos have run. Keep no deployment/Project ID/root Git/license statements. |
| `README.md:7-9,15` | No execution, receipt or measured result; vault flow merely untested intent | Distinguish synthetic fixture arithmetic, accepted real local core receipts, and locally tested Vault/exit behavior. Integrated Vault demo remains pending; optional API/Reactive paths remain unintegrated. |
| `README.md:37-52,47` | Component status says specifications only; no source, receipt, replay or product integration | Replace with a compact implementation/evidence matrix linking HOOK-1…5B and core-demo receipts; retain all local-only boundaries. |
| `README.md:60-61,67` | Exit/accounting “unbuilt,” no executable exit, no implementation/ledger | Direct exits are implemented and locally reviewed through HOOK-5B; no production availability guarantee, target-chain support, or integrated-demo claim until accepted. |
| `README.md:73-82` | Foundry/compiler still only a pre-build candidate; “unbuilt status” remains synchronized | Record the actual frozen toolchain and local builds. Keep no-root-Git and unselected-license facts. |
| `README.md:84-95` | Verification section offers only documentation tests | Add separate protocol, helper, core-demo, backend and frontend commands with working directories and evidence scope. |
| `protocol/README.md:5-18` | Says no EnsembleLP hook/router/vault exists and lists only toolchain commands | Describe current accepted protocol through HOOK-5B, core-demo scope, pending integrated demo, full offline gates, runtime-size evidence and open deployment gates. |
| `PROPOSAL.md:5,14,18` | Frontmatter/body say proposed, unbuilt, no contract/router/event trace | Mark as the original concept now implemented within named local scopes; link acceptance evidence and retain no contest/economic/deployment claim. |
| `PROPOSAL.md:38-45,41` | Hook mining/constructor/runtime compatibility are future unchecked tests | Core demo independently recomputed CREATE2, flags, constructor/runtime and PoolId (`verification/HOOK-6-DEMO-REVIEW-04.md:41-48`). Restrict this claim to local Anvil, not a target deployment. |
| `PROPOSAL.md:91-99` | Says no product code, build, witness command or demo exists | Replace with current local evidence and remaining gates. Keep optional sponsor/API statements unclaimed. |
| `PRD.md:5,52,64,88` | Says unimplemented; direct-core exit is proposed/unbuilt | State implemented/local-reviewed behavior and exact support bounds. Availability, arbitrary tokens/claims, target-chain gas and production use remain unapproved. |
| `PRD.md:128-132,145,149` | Calls executed accounting semantics merely proposed; MVP-08 unbuilt; none of the scenarios claimed to have run | Add a scenario-to-evidence matrix. Mark only behaviors actually covered by accepted receipts; leave Reactive, economic, production and unexecuted scenarios open. |
| `PLAN.md:3,13-30` | Presents all implementation as a future docs-only session | Label the document as the historical implementation plan and add current slice/status links. Do not erase useful future gates. |
| `PLAN.md:126,178-211` | Exit remains proposed; no implementation/helper behavior has run | Mark superseded by HOOK-5 preflight/5A/5B receipts, while retaining production and integrated-demo limits. |
| `PLAN.md:213-243` | UI plan says no UI code existed at doc-pack time | Keep that statement historical only and link the actual synthetic app plus its limited review state. Do not imply a chain UI. |
| `docs/SUBMISSION-FORM.md:17-29,50` | Description says proposed/future evaluation and future interface; implementation framed as future work | Rewrite as accurate current local mechanism and evidence. Mention real local core execution and locally reviewed Vault/exit only within scope; integrated demo only after acceptance. Owner marks are not oracle evidence; Chainlink/Reactive/APIs are not integrated. |
| `docs/DEMO.md:4,13` | Says nothing rendered/executed and no implementation exists | Replace storyboard-only status with an evidence-led local demo guide; distinguish synthetic editor, real core Anvil demo, and pending integrated demo. |
| `docs/DEMO.md:37,41,52,56,78-79,98` | Says no current transaction; exit planned/not implemented/unproven | Core allocation/observation/scoring transactions exist locally; direct exit is locally implemented/tested. Use actual receipts and accepted limits, and add integrated Vault/exit scenes only after acceptance. |
| `docs/ENTRY-GATE.md:39-50,46` | Handler table says contract/UI build not performed | Change only the build row to actual local status. Leave publication, deployment, contact, media and submission unauthorized/not performed. |
| `docs/ENTRY-GATE.md:56-60,58` | Says no product contracts compiled and no SDK/UI workflow test executed | Link current protocol and synthetic UI evidence; retain unknown event eligibility and sponsor requirements. |
| `docs/EVIDENCE.md:9-22,62-70` | Reality register says no product implementation, no product dependency, no build/integration | Replace observed-state rows with current accepted local product/evidence and exact open gates. Keep Git/license/Project ID/API/user-transaction negatives. |
| `docs/REPO-INTEGRATIONS.md:4,11,15,20,23,31,35,228` | Says no product dependencies/import/build/test use and compatibility not compiled | Add a current product-dependency note pointing to `protocol/dependencies.lock.json` and HOOK-0/5B evidence. Preserve research-only and per-file license distinctions. |
| `verification/REVIEW-LOG.md:3,23-25,31` | Active record says no frontend/product Solidity/build/onchain allocation and old U1/U2 states are current | Add a current HOOK-0…6 summary and mark older U1/U2 entries historical. Do not delete rejected-review history. |
| `verification/DELIVERY.md:9,32-41` | Old documentation handoff reads as current product status | Label archival or exclude from the reviewer entry path; link the new current acceptance index instead. |
| `README.md:95,104,146`; `PROPOSAL.md:99,183,288`; `docs/EVIDENCE.md:72,79` | Earlier visible ERC `[320]` URL remains malformed while final Sources entries are corrected; some prose incorrectly says the final generated block itself is still malformed | Regenerate/reconcile all visible occurrences and prose. Preserve the discrepancy record; do not silently alter historical baseline captures. |

### Packaging contradiction that breaks fresh replay

`.gitignore:20` ignores every `artifacts/` directory, while `tools/demo/README.md:25,28,32` requires `demo/local/artifacts/` for authenticated verification/replay. `.gitignore:7` also ignores `broadcast/`. A future root Git publication would therefore omit required evidence unless it uses scoped exceptions or a separately verified archive. A local package must include these files regardless of Git ignore rules; a fresh staged replay must prove they survived.

## 4. Required document and demo-script updates

### README and protocol README

1. Lead with: **local reviewed implementation; core demo accepted; integrated Vault demo implementing/pending until the actual final receipt exists; no deployment or submission**.
2. Provide a four-lane evidence table: synthetic arithmetic/UI; local pinned-v4 execution; integrated Vault demo; external/testnet/production. Never merge their claim levels.
3. Link the current acceptance receipt, core-demo review, exact dependency lock/notice, demo commands, and open gates.
4. Report current accepted baseline results accurately: HOOK-5B 255 Forge / 77 helper / 17 core-demo regression tests; core demo 33 receipts / 55 readbacks / 12 runtimes / 40 blocks plus genesis. These are evidence counts, not performance metrics or immutable targets for later changed source.
5. Keep EIP-170 margins and gas as local fixture diagnostics only (`verification/HOOK-5B-QUALITY-REVIEW.md:108-177`). Do not convert them into target-chain guarantees.

### Submission-form local draft

- Preserve `Project Name = EnsembleLP`; do not invent a Project ID, URL, field, character limit, sponsor track, deadline, deployment address, transaction hash, or submission status.
- Describe the actual loop: commit/reveal occupancy forecasts, deterministic weighted aggregation, real router-owned static-fee v4 positions, AFTER_SWAP occupancy, bounded scoring/influence, separate two-token inventory/comparator accounting, and direct exits.
- State evidence level in one concise paragraph: independently reviewed local protocol through HOOK-5B and authenticated local core replay; integrated Vault demo only if/when its final acceptance is present.
- Explicitly separate owner-supplied local marks from authenticated oracle data, local MockERC20/claim fixtures from production assets, calibration from LP return, and local gas from target-chain gas.
- Remove future-tense product claims where execution exists, but do not turn optional Chainlink, Reactive, Uniswap API/SDK, conversion, dynamic-fee, or sponsor ideas into integrations.
- Retain `docs/ENTRY-GATE.md` as the external gate. Actual pasting/submission requires separate user review and authorization.

### Demo script/guide

Use evidence, not the old “future receipt” narration:

1. **Synthetic input explanation:** existing editor changes Alice only and computes center mass 30%→35%; label it a synthetic target, not a commitment, position, or economic result (`frontend/src/App.tsx:87-106`).
2. **Real core local chain:** show accepted commit/reveal, five-range allocation, actual position/readback identity, opposite-direction swaps, occupancy, scoring/finalization, removal/reset/reopen, and raw replay evidence.
3. **Vault lane after acceptance only:** show the actual accepted integrated deposit/partial-exit/quarantine/recovery/full-retirement sequence. Do not copy design stages into the narration as though they ran.
4. **Failure/recovery:** use actual retained negative/mutation evidence; distinguish expected local revert, comparator quarantine, unavailable oracle/economics, and missing optional callback. Do not fabricate a Chainlink or Reactive failure.
5. **Reproduction close:** show exact local commands, source/evidence hashes, dependency pins, cleanup, and remaining production/external gates.

The existing approximate three-minute storyboard is optional, not an official limit (`docs/DEMO.md:27-44`). No recording or published demo is claimed.

## 5. UI decision: read-only evidence at most; defer transaction wiring

### What exists

The existing UI is deliberately and accurately synthetic. Its API types require `NOT_ATTEMPTED`, null transaction, `NOT_STARTED`, unavailable economics, and empty actual positions/liquidity (`frontend/src/types/api.ts:13-20`; `frontend/src/api/parsers.ts:151-169`). `ExecutionPanel` correctly says no v4 adapter is connected (`frontend/src/components/ExecutionPanel.tsx:3-19`). The backend has only synthetic preview/calibration endpoints (`backend/ensemblelp/api.py:69-148`). There is no wallet, signer, chain RPC adapter, or transaction backend.

### Minimum justified enhancement after integrated-demo acceptance

A **separate read-only protocol-evidence panel** is justified by the accepted core evidence and, later, accepted integrated evidence. It may show schema/source label, chain ID 31337, evidence/replay SHA-256, accepted review identity, actual stage/receipt/readback counts, selected transaction/position/occupancy/score/exit fields, and limitations. Generate a small reviewer-facing summary from accepted evidence with a checked exporter; do not hand-author chain outcomes or expose local absolute paths.

Suggested later paths only:

- `frontend/src/components/ProtocolEvidence.tsx` (new)
- `frontend/src/types/protocol-evidence.ts` (new)
- `frontend/src/api/protocolEvidence.ts` or a static generated-summary loader (new)
- `frontend/src/test/ProtocolEvidence.test.tsx` (new)
- `frontend/src/App.tsx`, `frontend/src/test/App.test.tsx`, `frontend/src/styles/app.css`, `frontend/README.md`
- `tools/submission/export_protocol_evidence.py` and its tests (new), plus generated `frontend/public/evidence/*.json`

Acceptance requirements: schema validation; evidence/replay hash binding; wrong-status/hash/source mutations fail; loading/error/unavailable states; synthetic and local-Anvil sections visually and semantically separate; no profit/APY/testnet labels; TypeScript tests/typecheck/build and real loopback browser QA pass.

### Explicitly defer

- Do not relabel the existing synthetic `ExecutionState` as successful execution.
- Do not add wallet connection, signing, commit/reveal broadcast, allocation/apply, swap, deposit, exit, approval, or claim buttons without a separately reviewed signer/RPC/transaction design and explicit user authorization.
- Do not add Chainlink, Reactive, Uniswap API/SDK, token conversion, dynamic fees, or sponsor panels merely for breadth.
- No official UI requirement is verified. If scope is tight, defer the panel entirely and ship the accepted CLI/replay evidence plus the clearly labelled synthetic interface preview.

## 6. Local reproducibility and pins

These are coordinator instructions for the later package, not commands run by this audit.

### Accepted core protocol and demo

```sh
# Protocol: run from protocol/, with pinned dependencies and Solc already present.
cd "$ROOT/protocol"
forge fmt --check
forge test -vvv --json --offline
forge build --force --sizes --offline

# Helpers and approved core demo: run from package root.
cd "$ROOT"
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v
PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/test_local_demo.py -v
PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/local_demo.py verify
PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/local_demo.py replay

# Documentation/fixture structure only.
PYTHONDONTWRITEBYTECODE=1 python3 tools/audit_docs.py --workspace
PYTHONDONTWRITEBYTECODE=1 python3 -m tools.math_fixture
```

`verify` is offline internal/source consistency; fresh `replay` is the raw-chain authenticator (`tools/demo/README.md:28-34`). Require nonzero parsed test discovery, exact accepted identity comparison, no failures/skips, and successful cleanup. After later source additions, derive expected identities/counts from the new accepted manifest rather than forcing historical totals.

### Synthetic backend and frontend

```sh
cd "$ROOT"
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.lock.txt
backend/.venv/bin/python -m pip check
PYTHONDONTWRITEBYTECODE=1 backend/.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider

npm --prefix frontend ci
npm --prefix frontend run test -- --run
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

For the optional loopback UI, use the pinned Uvicorn/Vite scripts on `127.0.0.1`, exercise the actual TS module graph, then stop only owned processes and verify listeners are gone. Do not expose the unauthenticated local backend publicly.

### Toolchain/dependency record

| Component | Exact current record |
|---|---|
| Foundry | `1.5.0-stable`, tool commit `1c57854462289b2e71ee7654cd6666217ed86ffd` (`protocol/dependencies.lock.json:4-11`). |
| Solidity profile | Solc `0.8.26`, Cancun, via-IR, optimizer 200, FFI false; fuzz seed/runs and invariant profile in `protocol/foundry.toml:1-23`. |
| v4-core | `Uniswap/v4-core@bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6` (`protocol/dependencies.lock.json:13-26`). |
| Top-level forge-std | `foundry-rs/forge-std@15b2df92a05d4d2f76a06653872fefb287e0e01c` (`protocol/dependencies.lock.json:27-38`). |
| Nested v4-core pins | Nested forge-std `1de6eecf821de7fe2c908cc48d3ab3dced20717f`; OpenZeppelin `dbb6104ce834628e473d2173bbc9d47f81a9eec3`; erc4626-tests `8b1d7c2ac248c33c3506b1bff8321758943c5e11`; OZ nested forge-std `eb980e1d4f0e8173ec27da77297ae411840c8ccb`; ds-test `cd98eff28324bfac652e63a239a60632a761790b`; Solmate `4b47a19038b798b4a33d9749d25e570443520647` (`protocol/dependencies.lock.json:40-47`). |
| Python | HOOK-5B quality evidence used Python `3.12.6` (`verification/HOOK-5B-QUALITY-REVIEW.md:108-121`); demo README says only Python 3.10+ (`tools/demo/README.md:5-10`). Select and record one verified package Python version; do not claim a root pin currently exists. |
| Backend packages | Complete 24-version graph in `backend/requirements.lock.txt`; direct pins include FastAPI `0.133.1`, Pydantic `2.14.1`, Uvicorn `0.54.0`, httpx `0.28.1`, httpx2 `2.16.2`, pytest `9.0.3`. Versions are pinned, artifact hashes are not. |
| Node/npm evidence | Synthetic specification review observed Node `26.7.0`, npm `11.19.0` (`verification/KIMI-SPEC-REVIEW-03.md:88-90`). No `engines`, `packageManager`, `.nvmrc`, or other root Node version pin is currently declared; add/verify one for the package. |
| Frontend packages | Exact direct pins in `frontend/package.json:12-26`; lockfileVersion 3 with resolved integrity entries in `frontend/package-lock.json`. Key pins: React/ReactDOM `19.3.1`, TypeScript `7.0.2`, Vite `8.4.0`, Vitest `5.1.2`. |
| Optional review tools | Slither `0.11.3` for HOOK-5B static review; Ruff `0.15.0` in synthetic/helper evidence. These are scoped review tools, not runtime dependencies or production certification. |

The integrated-demo commands in the accepted design (`verification/HOOK-6-VAULT-DEMO-DESIGN.md:58-68`) must remain labelled **planned** until the actual accepted `tools/vault_demo/README.md` and final evidence exist.

## 7. Review and evidence index

Counts below are slice-time results, not additive totals. Later verdicts incorporate earlier behavior on changed bytes; do not present each historical count as a separate current full-suite run.

| Slice / artifact | Specification / acceptance | Quality/security / authentication | Manifest and executed scope |
|---|---|---|---|
| HOOK-0 | `verification/HOOK-0-TOOLCHAIN.md` | Toolchain evidence only | Foundry/Solc/v4 pins; 2 toolchain tests at that boundary. |
| HOOK-1 | `verification/HOOK-1-SPEC-REVIEW.md` — PASS | `verification/HOOK-1-QUALITY-REVIEW.md` — APPROVED | `verification/HOOK-1-REVIEW-MANIFEST.json`; 21 tests at slice. |
| HOOK-2 | `verification/HOOK-2-SPEC-REVIEW-02.md` — PASS | `verification/HOOK-2-QUALITY-REVIEW.md` — APPROVED with minor diagnostic note | `verification/HOOK-2-REVIEW-MANIFEST.json`; 53 tests at slice. |
| HOOK-3 | `verification/HOOK-3-SPEC-REVIEW-03.md` — PASS | `verification/HOOK-3-QUALITY-REVIEW.md` — APPROVED with minor notes | `verification/HOOK-3-REVIEW-MANIFEST.json`; 79 tests at slice. |
| HOOK-4A | `verification/HOOK-4A-SPEC-REVIEW.md` — PASS | `verification/HOOK-4A-QUALITY-REVIEW.md` — APPROVED | `verification/HOOK-4A-REVIEW-MANIFEST.json`; 93 tests at slice. |
| HOOK-4B | `verification/HOOK-4B-SPEC-REVIEW-02.md` — PASS | `verification/HOOK-4B-QUALITY-REVIEW-02.md` — APPROVED with residual deployment/size notes | `verification/HOOK-4B-REVIEW-MANIFEST.json`; 118 tests at slice. |
| HOOK-4C1 | `verification/HOOK-4C1-SPEC-REVIEW-02.md` — PASS | `verification/HOOK-4C1-QUALITY-REVIEW.md` — APPROVED with integration constraints | `verification/HOOK-4C1-REVIEW-MANIFEST.json`; 142 tests at slice. |
| HOOK-4C2 | `verification/HOOK-4C2-SPEC-REVIEW-02.md` — PASS | `verification/HOOK-4C2-QUALITY-REVIEW.md` — APPROVED with five minor residual constraints | `verification/HOOK-4C2-REVIEW-MANIFEST.json`; 154 tests at slice. |
| HOOK-5 preflight | `verification/HOOK-5-PREFLIGHT-SPEC-REVIEW.md` | `verification/HOOK-5-PREFLIGHT-QUALITY-REVIEW.md` | `verification/HOOK-5-PREFLIGHT-MANIFEST.json`; direct-core exit preflight, not production Vault exit. |
| HOOK-5A | `verification/HOOK-5A-ACCEPTANCE.md`; `verification/HOOK-5A-SPEC-REVIEW-02.md` | `verification/HOOK-5A-QUALITY-REVIEW-02.md` | `verification/HOOK-5A-REVIEW-MANIFEST-02.json`; 190 Forge / 77 helper / 13 then-current demo tests. |
| HOOK-5B current accepted product | `verification/HOOK-5B-ACCEPTANCE.md`; `verification/HOOK-5B-SPEC-REVIEW-03.md` | `verification/HOOK-5B-QUALITY-REVIEW.md` — APPROVED local scope | `verification/HOOK-5B-REVIEW-MANIFEST-03.json`; 255 Forge / 77 helper / 17 demo tests; 47/47 current hashes matched in this audit. |
| Core demo | `tools/demo/README.md`; `demo/local/evidence.json`; `demo/local/replay-report.json` | `verification/HOOK-6-DEMO-REVIEW-04.md` — APPROVED core-only | 33 receipts / 55 readbacks / 12 runtimes / 40 blocks plus genesis; evidence SHA-256 `0b548bb18e3d1bf2beefa75c4ace5319a5028b778b51b69677aef4c546baccbb`. |
| Integrated Vault demo | `verification/HOOK-6-VAULT-DEMO-DESIGN.md` | `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-02.md` — design PASS only | Implementing; no execution or final acceptance claim. |
| Synthetic app | `verification/KIMI-SPEC-REVIEW-03.md` — PASS for exact then-current synthetic snapshot | `verification/KIMI-BROWSER-QA-FINAL.md` and `verification/KIMI-BROWSER-QA-SPEC-03.md` — local browser evidence | `verification/KIMI-REPAIRED-MANIFEST.json` records coordinator 75 backend / 77 helper / 35 frontend checks, not independent final quality approval. |

### Synthetic-app review qualification

`verification/KIMI-QUALITY-REVIEW-03.md:1-17` is **REQUEST_CHANGES**, not approval. Later repair documents explicitly say fresh review is required (`verification/KIMI-REPAIR-QUALITY-AUDIT.md:1-13`; `verification/KIMI-REPAIR-QUALITY-MINOR.md:1-4,101-103`; `verification/KIMI-REPAIR-AUDIT-PATH.md:76-80`). The specification PASS measured manifest SHA-256 `fa5cded5cd07b053d34facc27a0fdc3bb8692824baa967330f1264f50026ea17` (`verification/KIMI-SPEC-REVIEW-03.md:92-101`); this audit recomputed the current `verification/KIMI-REPAIRED-MANIFEST.json` as `9de9ea0bb76adfb69976fa766e109409a5d5f0f7cae13b95b3927d1542ce86ea`. Therefore the current coordinator-updated manifest must not be described as the same independently reviewed snapshot. Obtain fresh scoped specification/quality closure if the synthetic app is presented as an accepted submission deliverable rather than an interface preview.

## 8. License, Git, publication, and event blockers

1. **Root license:** unselected and absent (`protocol/NOTICE.md:1-7`). The user must select it; do not infer MIT from dependencies or metadata.
2. **Dependency rights:** v4-core has mixed per-file terms, including BUSL-1.1 PoolManager; forge-std is MIT OR Apache-2.0; nested dependencies retain their own notices (`protocol/dependencies.lock.json:13-47`; `protocol/NOTICE.md:3-9`). Local test use is not blanket production/redistribution clearance.
3. **Excluded optional sources:** v4-periphery, Reactive, Chainlink, APIs/SDKs and credentials are not in the accepted protocol dependency set (`protocol/dependencies.lock.json:49-56`). Do not reintroduce them through submission copy.
4. **Root Git/public identity:** no root Git repository exists. There is no commit, branch, remote, tag, CI result, public repository URL, or release to cite. Any initialization/commit/sign/push/publication requires separate explicit user approval and exact content/license review.
5. **Evidence completeness:** resolve the `.gitignore` artifact/broadcast exclusion or ship a separately verified archive; then run replay from the actual delivered package.
6. **Secret handling:** exclude `verification/gitleaks.json` by exact path in every staging/archive process. Do not treat scanner candidates as confirmed secrets or the old scan as a current clean bill.
7. **Event eligibility:** Project ID, late entry, current rules, sponsor requirements, form constraints and deployment expectations remain external/user-gated. Local code cannot cure them.

## 9. Prioritized coordinator edit list after integrated-demo acceptance

### P0 — Bind the actual accepted evidence

1. Read the final integrated-demo acceptance receipt, its manifest, actual generated evidence/artifacts/replay reports, and final independent reviews. Verify all hashes and accepted HOOK-5B/core-demo files again.
2. Add only the accepted integrated-demo paths to the package. Do not use the design document or partial worker output as a substitute.
3. Create a generated HOOK-6 package manifest and evidence index with exact relative paths, sizes, hashes, exclusions, and review scope.

**Acceptance:** canonical run, offline verification, mutation suite, fresh replay, offline verification of original/fresh evidence, independent review, cleanup, and coordinator rerun all pass on the same frozen bytes; all counts are parsed from actual outputs; no production/source hash drift is hidden.

### P1 — Make every reviewer-facing status truthful

Edit, in order:

1. `README.md`
2. `protocol/README.md`
3. `docs/SUBMISSION-FORM.md`
4. `docs/DEMO.md`
5. `docs/ENTRY-GATE.md`
6. `PROPOSAL.md`
7. `PRD.md`
8. `docs/EVIDENCE.md`
9. `verification/REVIEW-LOG.md`
10. `PLAN.md`
11. `docs/REPO-INTEGRATIONS.md`
12. `verification/DELIVERY.md` only to label/archive its historical scope, or exclude it from the reviewer path
13. `backend/README.md`, `frontend/README.md`, and `tools/demo/README.md` only where current commands/status or evidence links need clarification; preserve accurate synthetic/core-only labels

**Acceptance:** every claim in §3 is removed, corrected, or explicitly historical; current status distinguishes finished/implementing/missing/external; no unverified deployment, submission, eligibility, sponsor, oracle, economic, performance, video, or public-URL claim remains; all evidence links resolve to the actual final bytes.

### P1 — Make the local package reproducible

Edit/check:

- `.gitignore` only if choosing Git-tracked evidence, with narrowly scoped exceptions for required demo evidence; otherwise use an explicit archive inclusion policy.
- `frontend/package.json` and a chosen Node version-pin file, after verifying the selected runtime.
- `tools/demo/README.md`, `backend/README.md`, and root README for the selected Python/runtime record and exact commands.
- New generated package manifest/staging receipt; never hand-write test outcomes.

**Acceptance:** from the actual staged package, with no access to mutable worker output, run the §6 commands; core fresh replay succeeds with the delivered artifact bundle; tests are nonzero and parsed; frontend uses only authoritative TS/TSX; all owned processes stop; document audit has zero findings; manifest matches every delivered byte.

### P2 — Optional read-only UI evidence panel

Use only the paths in §5 if a reviewer-facing UI panel is chosen. Otherwise record **deferred** and retain the current synthetic UI unchanged.

**Acceptance:** if implemented, generated evidence is hash-bound and mutation-tested; no synthetic response becomes chain evidence; no wallet/transaction control appears; frontend/backend suites, typecheck/build, and real loopback browser QA pass; fresh scoped reviews accept the changed UI/exporter.

### External/user gate — no agent execution under this audit

- User selects root license and approves exact publication contents/repository visibility/name.
- User/organizer supplies literal Project ID or legitimate registration route, current official requirements, sponsor constraints, form fields/limits/deadlines, and any deployment/demo obligations.
- Separate explicit approvals govern Git/publication, testnet, credentials, media, organizer contact, and submission.

**Final Hookathon acceptance criterion:** the local package may be called **complete and locally verified** only when P0/P1 and any chosen P2 work pass on one frozen package. It may be called **published**, **deployed**, **eligible**, **sponsor-qualified**, or **submitted** only with separate corresponding external evidence and authorization.