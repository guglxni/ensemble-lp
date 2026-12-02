# HOOK-7 Ethereum Sepolia runner independent design review

## Verdict

**FAIL — 1 CRITICAL, 4 IMPORTANT, 5 MINOR.**

Implementation must not start on the reviewed design. The manifest/review binding is circular and cannot be satisfied as written. The deployed Universal Router ABI is still unresolved, the shared manifest does not determine all exact lifecycle calldata, concurrent broadcasts are not excluded, and the exit min-out oracle names the wrong receipt values for Vault exits.

Reviewed design: `verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN.md`

Design SHA-256: `d3dc36b3072d5421613253ae956956eae64ad498e122c0210296f6fcb19a451a` (matched the delegated value).

This was a read-only source/evidence review. No design, source, configuration, wallet, Keychain, RPC transaction, Forge/Anvil, Git, signing, broadcast, publication, or submission action occurred.

## Findings

### CRITICAL-01 — The accepted manifest and its reviews form an impossible hash cycle

**Locations:** design lines 202, 600-610, 635, 850, 917-920, and 934-940.

The manifest contains the paths and SHA-256 hashes of `runnerSpec`, `runnerQuality`, `soliditySpec`, and `solidityQuality`. Line 202 simultaneously requires `manifestSha256`, defined as the hash of the exact manifest bytes, to be stored in those reviews. Lines 635 and 934-940 require the reviews to bind and PASS the current manifest/source set.

There is no serial construction order that satisfies both directions:

1. Reviews cannot bind the final manifest hash before the final manifest exists.
2. Adding those review hashes to the manifest changes `manifestSha256`.
3. The previously written reviews then bind a stale manifest hash and fail the required current-hash check.

A cryptographic fixed point is not an implementable workflow. The same problem prevents the required proposed-to-accepted status transition from producing a coherent accepted artifact.

**Required repair:** split the artifacts and their binding directions. For example, reviews bind an immutable proposed manifest hash plus the exact source/artifact set; a later execution manifest may reference those review hashes, while the reviews explicitly do not claim to bind that later execution-manifest hash. Alternatively, remove review hashes from the manifest and use a separate coordinator acceptance/broadcast-authorization ledger that binds the final manifest and all review hashes. Define the proposed and accepted schemas, status transitions, and exact hash fields without self-reference, and add an end-to-end fixture that constructs and validates the complete sequence.

### IMPORTANT-01 — Universal Router encoding is not resolved before Writer A/B coding

**Locations:** design lines 103-120, 464-487, 631, 749, 904, and 915-921; retained `verification/testnet-readiness/ethereum-sepolia/uniswap-v4-swap-routing-md.txt` lines 218-242 and 289-325.

The design proposes a six-field `ExactInputSingleParams` tuple containing `minHopPriceX36`, but expressly says this is not authenticated against the deployed runtime. The retained readiness guide instead encodes the five-field tuple `(PoolKey,bool,uint128,uint128,bytes)` with no `minHopPriceX36`. Thus the retained evidence contains two materially different candidate encodings, and the runtime hash alone does not select one.

The implementation order lets both writers begin before this is resolved. Final fork/live simulation is a necessary later gate, but it is not an explicit deployed-runtime ABI resolution before coding. The schema also permits any nonempty `exactInputSingleType` and arbitrary syntactically valid source commits.

**Required repair:** add a pre-implementation hard gate. Before either writer starts, bind the exact deployed router runtime to reviewed Universal Router and v4-periphery source/ABI commits and freeze the exact `execute` selector, command byte/flags, action order, every action parameter type, the five- versus six-field swap tuple, `minHopPriceX36` presence/value if applicable, output-recipient semantics, and runtime hash. Retain positive and negative exact-calldata fixtures. If the deployed runtime cannot be authenticated to one encoding, stop rather than implementing a fallback or trying multiple encodings. Keep final fork and live read-only simulations as additional gates, not substitutes for this resolution.

### IMPORTANT-02 — The manifest cannot determine the exact calldata promised for all 39 stages

**Locations:** design lines 489-579, 627-633, 669-684, and 813-817; production `protocol/src/types/EnsembleTypes.sol` lines 158-209, `VaultTypes.sol` lines 73-88, and `DirectExitTypes.sol` lines 31-48.

Cross-field rule 12 says the typed operation and stage ID select **all arguments from the manifest**. The schema does not contain an `AllocationRequest`, `AllocationPlan`, current/residual position rows, or complete `VaultExitRequest` values. In particular:

- S32 needs the complete request and whole plan, including five legs, probes, lambda, amounts, quote/token residuals, sqrt price, application tick, reserves, and source identity. `positionSalts` alone is insufficient.
- S35 needs current rows plus expected supply, nonce, inventory/support hashes, recipient, minima, and the zero comparator mark.
- S38 needs the residual rows produced by S35, not merely the original salts and two minima.
- S39 needs the post-partial/post-removal supply, nonce, support hash/version, and exact cash-only request binding.
- S25's ignored `int24` argument is not assigned an exact manifest value, so even that calldata is not byte-frozen by the text.

Prior receipts and pinned readbacks can safely supply some dynamic values, but the design does not define that derivation or its hash binding. Writer A and Writer B can therefore produce different yet nominally compliant transactions.

**Required repair:** either add complete typed request/plan/row fields and expected hashes to the manifest, or replace rule 12 with a precise derivation contract using only named manifest fields, authenticated prior receipts, and pinned readbacks. Freeze the S32 whole-plan hash and all request fields; derive S35 rows from the authenticated S32 plan, S38 rows from the authenticated S35 residual receipt, and S39 values from authenticated post-S35/S38 state. Specify the S25 placeholder argument. Bind every derived value into simulation and broadcast comparison. Add a parseable example manifest and exact expected calldata fixtures for every stage.

### IMPORTANT-03 — Atomic journal replacement does not prevent concurrent duplicate signing/broadcast

**Locations:** design lines 721-725, 788-790, and 854-876.

The only execution locks described are the HOOK-6 Forge/Anvil lock and serialization of Forge artifact writes. There is no per-run lock or compare-and-swap ownership protocol for `simulate`/`broadcast`. Atomic same-directory replacement and hashing the previous journal record do not exclude two processes that both read the same `SIMULATED` stage, both pass authorization, and both spawn Forge before either records a later state.

Restart handling is conservative after a crash, but it does not close this pre-signing race. The requirement is no duplicate broadcast, not merely reconciliation after one.

**Required repair:** require an exclusive descriptor-held per-run lock, or an equivalent crash-safe compare-and-swap lease with a unique owner token, across revalidation, the `SIMULATED -> SIGNING` transition, signer execution, submission, and initial receipt reconciliation. A second process must fail before any Keychain or signer invocation. Add a real two-process control proving exactly one signer invocation and exactly one transaction, plus crash/stale-lock and completed-stage no-op controls.

### IMPORTANT-04 — The exit min-out cross-field rule uses the wrong values for S35/S39

**Locations:** design lines 631-632; production `protocol/src/libraries/DirectExitExecution.sol` lines 271-301 and `DirectExitLegacy.sol` lines 207-210.

The design says partial-exit, residual-removal, and full-exit minima are checked against an independent “residual/coreTaken” calculation. The production Vault exit path instead enforces `request.minToken{0,1}Out` against `receipt.payout{0,1}`, where payout is reduction principal plus attributable fee pay plus cash/claim pay. `expectedResidual{0,1}` is the continuing Router inventory and is a different quantity. Legacy five-range removal enforces minima against `taken{0,1}`.

Using residual as the S35/S39 min-out oracle is therefore incorrect; the schema also permits zero minima, which would provide no meaningful payout floor. Residual rows and hashes still require independent equality checks, but they are not the payout min-out.

**Required repair:** define operation-specific oracles. For the canonical S35/S39 requests, independently recompute and freeze the exact expected `payout0/payout1` minima (or an explicitly reviewed nonzero conservative policy), and separately require exact residual rows, inventory hashes, cash, fees, principal, donations, and supply. For S38, bind minima to independently computed `taken0/taken1` (`coreTaken`) and require zero remaining liquidity. Do not use one residual/coreTaken phrase for all three operations.

### MINOR-01 — No example manifest exists to parse or cross-check

**Locations:** design §3 and the repository file set.

The normative Draft 2020-12 schema itself parses and passes `jsonschema.Draft202012Validator.check_schema`. However, the design contains no example manifest, and `verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json` does not exist. Consequently, no example can be checked for schema validity, cross-field consistency, predicted addresses, constructor encoding, stage dependencies, or exact calldata.

**Required repair:** provide a clearly labelled non-executable proposed example with real schema-shaped values, plus expected typed encodings and negative mutations. Validate it with both Writer A and Writer B parsers. An accepted execution example must follow the repaired non-circular review workflow.

### MINOR-02 — `sources.files` does not enforce the complete reviewed source set

**Locations:** design lines 384-390 and 635.

`sources.files` has only `minProperties: 1`. There is no exact required source set or transitive closure rule. A manifest can omit a production contract, type, library, script, or the imported ABI adapter and still satisfy the schema. Artifact hashes help bind compiled output but do not make the omitted source reviewable or rebuildable.

**Required repair:** derive and require the exact current production/source closure, the five Writer B files, `tools/vault_demo/abi_support.py`, toolchain/dependency files, and all review-controlled inputs. Reject both omissions and unknown additions. Bind this same set in the repaired review/acceptance artifacts.

### MINOR-03 — The proposed 900-second observation is not guaranteed

**Locations:** design lines 89-90, 498-509, 630, and 817; production `protocol/src/EnsembleEpochController.sol` lines 252-260.

Production sets `observationEndsAt = min(applyTimestamp + observationDuration, fixedCloseCap)`. The design requires only `activationDeadline <= fixedCloseCap` and “enough time” without a numeric rule. A valid apply near the activation deadline can therefore receive less than the proposed 900 seconds and still satisfy the stated timestamp relations.

**Required repair:** for this exact scenario, require checked `fixedCloseCap >= activationDeadline + observationDuration` and assert `observationEndsAt - observationStartedAt == 900` on the actual S32 receipt. If a capped shorter observation is intended instead, change the scenario and expected scoring inputs explicitly rather than calling it a 900-second run.

### MINOR-04 — Reveal simulation secrecy and exact-calldata recording need one explicit representation

**Locations:** design lines 723, 748-750, 782-784, and 813-817.

The simulation section requires an exact transaction and calldata comparison, while the secret section says simulations omit the salt and private reveal calldata. A generic implementation of the simulation record can either leak the reveal salt or lack the exact value needed for comparison.

**Required repair:** specify that reveal simulations store only a domain-bound calldata hash and nonsecret metadata, never raw reveal calldata. Recompute the candidate from the descriptor-held private file at broadcast and compare hashes without printing the salt. Keep all Forge dry-run/broadcast artifacts containing reveal calldata exclusively in the private working copy, and test canary absence from every public record and child-process stream.

### MINOR-05 — The manifest RPC URL is not subject to the stated non-secret URL rule

**Locations:** design lines 320 and 688.

The CLI override must be non-secret HTTPS, but `chain.rpcUrl` is checked only for an `https://` prefix. A manifest URL containing userinfo, an API-key query, or another credential can pass and later be placed in Forge argv or evidence.

**Required repair:** apply one strict non-secret HTTPS URL validator to both manifest and override values; reject userinfo, credentials, tokens in query/fragment, loopback for live use, and noncanonical chains/hosts according to the reviewed policy. Never log a rejected URL's secret-bearing value.

## Stage/interface reconciliation

The 39 stage IDs are unique and sequential, and the required linear dependency rule is internally consistent. The following are the actual production interfaces the repaired design must freeze. Struct names below refer to the pinned production ABI; they are not license to leave their fields unspecified.

| Stages | Required constructor/function |
|---|---|
| S01-S06 | CREATE of the six named libraries, no constructor arguments; S04 explicitly linked to S02 |
| S07-S08 | `MockERC20(string,string,uint8)` |
| S09 | `EnsembleRouter(address,address)` |
| S10 | `EnsembleScoring()` with explicit `ForecastValidation` links |
| S11 | CREATE2 factory calldata `salt || linkedCreationCode || abi.encode(EnsembleHook(address,address,address,address,address,uint24,int24,address,address[],uint256[]))` |
| S12 | `EnsembleRouter.setHook(address)` |
| S13 | `EnsembleVault(address,address,uint8)` |
| S14 | `EnsembleRouter.setVault(address)` |
| S15 | `EnsembleHook.initializePool(uint160)` |
| S16-S17 | `MockERC20.mint(address,uint256)` |
| S18-S21 | `ERC20.approve(address,uint256)` |
| S22-S23 | `IAllowanceTransfer.approve(address token,address spender,uint160 amount,uint48 expiration)` |
| S24 | `EnsembleVault.deposit(uint256,uint256,uint256,CommonMark)` |
| S25 | `EnsembleHook.openEpoch(EpochConfig,int24,bytes32)` |
| S26-S27 | `EnsembleHook.commit(bytes32)` |
| S28 | `EnsembleHook.beginReveal()` |
| S29-S30 | `EnsembleHook.reveal(uint256[5],bytes32)` |
| S31 | `EnsembleHook.lockCohort()` |
| S32 | `EnsembleRouter.applyFiveRangeAllocation(AllocationRequest,AllocationPlan)` |
| S33-S34 | **Blocked by IMPORTANT-01**; no deployed-runtime tuple may be inferred from current-main source |
| S35 | `EnsembleVault.exit(VaultExitRequest)` with `FIVE_RANGE` and all five current rows |
| S36 | `EnsembleHook.requestClose()` at/after observation end |
| S37 | `EnsembleHook.finalizeManual()` after the 120-second grace |
| S38 | `EnsembleRouter.removeFiveRangeAllocation(uint64,PlannedPosition[5],uint256,uint256)` with S35 residual rows |
| S39 | `EnsembleVault.exit(VaultExitRequest)` with `NONE`, empty positions, and all remaining shares |

The constructor order, Router/Hook/Vault wiring order, direct-core ownership model, numeric token sorting, CREATE nonce prediction, CREATE2 prediction, Hook mask `0x3fff`, AFTER_SWAP-only value `0x40`, and S35 -> close/finalize -> S38 residual removal -> S39 cash-only exit topology match the production interfaces. The findings above prevent treating that topology as an executable manifest.

## Checks that passed

- Design SHA-256 matched exactly.
- The schema parsed as JSON and passed Draft 2020-12 schema validation; the authorization example also parsed as JSON.
- The stage table contains exactly 39 unique stages, S01 through S39.
- Writer A has 16 exclusive paths and Writer B has 5; their intersection is empty. The prohibition on concurrent Forge artifact writes and coordinator serialization after lock release is adequate for the stated `protocol/out`, `cache`, and `broadcast` race.
- Six-library order and retained nine consumer/library edges match the readiness topology; Router 10, Scoring 2, Hook 2, Vault 3, and DirectExitLegacy 1 link expectations match retained artifacts.
- Forecast A and B each sum to WAD; the equal-weight aggregate is exactly `[0.10,0.15,0.30,0.225,0.225]` WAD and sums to WAD.
- The pinned TickMath algorithm returns `78754240422856966435523493930` (`0xfe77fb17f2034a884ca7802a`) for tick `-120`, matching the design.
- `keccak256("ethereum-sepolia-owner-marks-v1")` matches the proposed source identity.
- The mint/deposit amounts leave ample deployer balances for the two 100-token swaps; exact finite approval topology is compatible with one swap in each direction.
- Protected-FD password transport, prohibition of password arguments/environment/logs, private salt storage boundaries, simulation-before-broadcast, conservative unknown-outcome resume, finalized-block/hash evidence, curator funding gate, and chain/router/owner redirection refusals are appropriate design directions. They do not close the findings above.

## Evidence and execution boundary

Reviewed the design, Ethereum Sepolia readiness report and retained routing/RPC/topology captures, binding protocol documents, current production Solidity/types/libraries, retained production ABI artifacts, `VaultDemo.s.sol`, and the actual local Vault lifecycle implementation. All 47 files in `verification/HOOK-5B-REVIEW-MANIFEST-03.json` matched their recorded hashes, confirming the inspected production basis.

No live RPC was needed or used. No implementation exists to execute, and this review deliberately did not run Forge/Anvil. The HOOK-6 final integrated acceptance remains a separate open execution gate; this FAIL is an independent design gate, not a replacement for HOOK-6 acceptance or later implementation reviews.

## Required decision

Return the design for repair of **CRITICAL-01, IMPORTANT-01 through IMPORTANT-04, and MINOR-01 through MINOR-05**. Re-review a new design SHA before assigning Writer A or Writer B. In particular, do not implement any Universal Router encoder until the deployed-runtime ABI resolution is explicit and reviewed.
