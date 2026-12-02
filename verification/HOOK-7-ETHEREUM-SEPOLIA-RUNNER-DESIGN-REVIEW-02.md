# HOOK-7 Ethereum Sepolia runner independent design review 02

## Verdict

**FAIL — 1 CRITICAL, 1 IMPORTANT, 1 MINOR.**

**Writers A and B may not start.** The router ABI and the exact transaction fixtures are substantially repaired, but the review workflow still has a pre-implementation/source-freeze cycle. The claimed exact 81-file source closure omits ten first-party production sources, and the retained 418-check PASS is not reproducible as written.

Reviewed inputs, all with exact SHA-256 matches:

- Design 02: `318a8a271a438b57dda34e9f918322894a01c2b0f5dd34baf3bec830c95a926d`
- Proposed example: `6fc68893a7a8d67917045cfa5f066aad80e7bd52def29058307d35c596fc0d04`
- Router resolution: `c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6`
- Router evidence manifest: `527e5951c305b84ac669fdcf8439fb89fcc1eaddb14d5d2f8de25b0bee995cd4`
- Prior FAIL review: `6e636b30069e5a3453f6af55b01f4c2e3f73c89cae39002f1d19af953703d3c7`

This was a read-only source/evidence review apart from this report. No design/source edit, Forge/Anvil, Git, wallet/Keychain, signing, broadcast, publication, or submission action occurred. No live RPC call was needed.

## Findings

### CRITICAL-01 — Writer dispatch and the source-complete proposed freeze still form a cycle

**Locations:** design 02 lines 15-17, 23-25, 32-50, 90, 160-162, and 2092-2096.

The new one-way hash direction removes the original final-manifest/review hash fixed point, but the state machine is still not constructible:

1. Line 15 prohibits writer dispatch until fresh design-review PASS.
2. The design-review binding in lines 32-50 requires a `PROPOSED_FREEZE` hash and the exact 81-file source root. That set includes all 21 not-yet-created Writer A/B files.
3. Line 17 requires a real `PROPOSED_FREEZE` to have zero placeholders and exact existing files.
4. Line 90 orders `PROPOSED_FREEZE -> DESIGN_REVIEW_PASS -> IMPLEMENTATION_REVIEW_PASS`; writer implementation necessarily occurs between design review and implementation review.

Therefore the design PASS needs writer files to exist, while the writers need that PASS before creating those files. The non-executable example cannot break the cycle: it is explicitly forbidden for execution and is not the real proposed manifest named by the review schema.

The worked fixture does not close this gap. Lines 92-104 supply exact bytes only for the toy proposed object. The four review objects, final manifest, and acceptance ledger are represented only by hashes, so their canonical bytes, required fields, status transitions, and claimed hashes cannot be independently reconstructed or validated. Only the proposed toy hash was independently reproducible (`113139d10732ccacf5917e303da6e339312880810fe78436ccd609fec6668c1d`).

**Required repair:** separate design authorization from the later source-complete implementation freeze. For example, use `DESIGN_FREEZE -> DESIGN_REVIEW_PASS -> WRITER_IMPLEMENTATION -> PROPOSED_FREEZE -> IMPLEMENTATION_REVIEW_PASS -> ACCEPTED_FOR_EXECUTION`. The initial design review must bind the design/router/accepted production baseline without requiring nonexistent writer files or a source-complete proposed hash. After writers quiesce, create the zero-placeholder proposed manifest and bind the four writer reviews to its exact source/artifact roots. Retain an actual end-to-end fixture containing the exact bytes and expected hash of every toy artifact, including both review phases, final manifest, and ledger, plus executable assertions for every transition and negative mutation.

### IMPORTANT-01 — The exact 81-file source closure is not the production source closure

**Locations:** design 02 lines 160-246; example `sources.files` lines 799-910.

The example contains exactly 81 unique paths and its self-consistent root hash is correct. All 59 non-placeholder file hashes match, and all 22 placeholders are absent. However, the required set omits these ten existing first-party production files:

- `protocol/src/EnsembleEpochController.sol`
- `protocol/src/EnsembleScoring.sol`
- `protocol/src/libraries/AllocationMath.sol`
- `protocol/src/libraries/CommitReveal.sol`
- `protocol/src/libraries/DirectPositionRegistry.sol`
- `protocol/src/libraries/FixedPointScoring.sol`
- `protocol/src/libraries/ForecastValidation.sol`
- `protocol/src/libraries/OccupancyMath.sol`
- `protocol/src/types/AllocationExecutionTypes.sol`
- `protocol/src/types/EnsembleTypes.sol`

Only 11 of the 21 current `protocol/src/**/*.sol` files are included. The omissions include the canonical scoring contract, epoch controller, commitment/domain logic, allocation types/math, and position hashing used by the very calldata this design freezes. Consequently, `exact-81-source-closure`, the source root, and reviews binding that root do not establish reviewability or rebuildability of the deployed artifact set.

**Required repair:** derive the closure from the pinned build/import graph rather than reusing the 47-file HOOK-5B slice as a complete production set. Include all first-party production/type/library inputs and the exact pinned external source closure needed for the artifacts, including the Solmate `MockERC20` implementation and its imports. Apply the same derivation to the future Writer B scripts. Rename/recount the required set, regenerate every source hash/root and affected review binding, and add negative controls for each omitted production source and each external import tier. Do not merely change the schema's count while retaining the incomplete list.

### MINOR-01 — The 418-check PASS names artifact files that do not exist at the declared paths

**Locations:** example `artifacts` lines 2-86; `verification/testnet-readiness/ethereum-sepolia/router-abi/design-fixture-validation.json` lines 228-275 and 422-435.

All 12 declared `protocol/out/...` artifact paths are absent. No retained `MockERC20.json` exists elsewhere in the project. Nevertheless, the validation report claims `artifact-file-*` PASS for all 12 and `checksPassed=418`.

The ten non-token hashes do match same-named files under `demo/vault/artifacts/`, and their ABI/zero-link template hashes independently match. The two token creation templates can also be recovered from the public deployment calldata and match their claimed template hashes. That alternate reconstruction does not make the declared artifact paths exist and is not stated as the validation rule. The validation JSON contains 418 unique check labels, but a label count is not evidence that all checks ran against the retained inputs. The opaque toy review/final/ledger hashes and private reveal hashes likewise lack retained executable inputs; real reveal salts must remain private, so synthetic canary vectors are needed for public validation.

**Required repair:** make every declared artifact path resolve to the exact bound regular file, or explicitly bind the actual retained artifact paths and their provenance in the example/evidence set. Retain the pinned token artifacts as well. Provide a runnable static validator and complete nonsecret fixtures, using synthetic reveal canaries rather than real salts. Regenerate the report with actual per-check outcomes and failures; until then, withdraw the 418/418 PASS claim rather than treating it as independent evidence.

## Prior-finding closure

| Prior finding | Result |
|---|---|
| CRITICAL-01 hash cycle | **Not closed.** The direct final/review hash cycle is removed, but CRITICAL-01 above leaves a construction cycle; the end-to-end fixture is incomplete. |
| IMPORTANT-01 router ABI | **Closed.** Exact deployed runtime/source pins, five-field tuple, selector/command/actions, recipient semantics, and fixtures independently verified. |
| IMPORTANT-02 all 39 calldata | **Closed for the static public fixture.** All 37 public byte strings were independently re-encoded from typed values/artifacts; the two reveal records have the required private-hash-only shape. |
| IMPORTANT-03 concurrent signing | **Closed as a design.** Descriptor-held nonblocking exclusive lock covers revalidation through initial receipt reconciliation, with real two-process/crash/no-op/FD-inheritance controls required. |
| IMPORTANT-04 exit min-out | **Closed.** S35/S39 use principal-plus-cash payout floors; S38 independently uses residual-position `taken` principal. |
| MINOR-01 parseable example | **Substantially repaired**, subject to MINOR-01 above. |
| MINOR-02 source closure | **Not closed; see IMPORTANT-01.** |
| MINOR-03 900-second cap | **Closed.** `fixedCloseCap >= activationDeadline + 900` and the exact receipt relation are explicit. |
| MINOR-04 reveal secrecy | **Closed as a design.** Public records contain hashes only; private recomparison and canary-absence controls are specified. |
| MINOR-05 RPC URL validation | **Closed as a design.** One strict allowlisted HTTPS validator covers manifest and override values and rejects secret-bearing variants without logging them. |

## Independent checks that passed

- The normative schema is valid Draft 2020-12; the example has recursively unique keys and validates with zero errors, including RFC3339 format checking.
- Exactly 39 unique sequential stages have the specified operations/senders and linear dependencies. Deployer nonces are exactly 1000 through 1034; curator nonces are commit 0 and reveal 1. There are exactly 37 public calldata records and two private reveal-hash records; every value is zero.
- All 37 public calldata SHA-256 and Keccak-256 values match. Every public deployment and function call was independently re-encoded to the exact retained bytes, including S25/S32/S35/S38/S39 and both Universal Router swaps.
- All 12 creation-input hashes, constructor encodings, CREATE addresses, and the CREATE2 Hook address match. Hook initcode hash, salt, mining attempt count, mask `0x3fff`, and AFTER_SWAP-only flags `0x40` match.
- PoolId, grid hash, roster hash, all five position salts, whole request/plan hashes, current/residual row hashes, and support hashes for versions 0/1/2 independently match.
- Both forecasts sum to WAD and produce the claimed equal-weight aggregate. The 900-second cap relation and S25 zero placeholder match.
- S35 residual liquidity, reduction principal, cash claim, payout floors, and post-state independently match. S38 residual rows, independently recomputed `taken0=7499999999999999999997`, `taken1=4981279241796942543900`, and 99% floors match. S39 cash-only request, payout floors, and zero-final-state values match.
- All 58 router evidence files match retained lengths/hashes. Sourcify creation/runtime are `exact_match`; Blockscout is fully verified; Sourcify, Blockscout, public RPC, and retained runtime bytes are identical at 19,540 bytes with the claimed SHA-256/Keccak-256.
- Both official source commits and the v4-core submodule pin match retained GitHub captures. All 44 compared verified sources recompute to the same content SHA-256 and official Git blob SHA-1; retained raw copies match where present.
- `execute(bytes,bytes[],uint256)` hashes to selector `0x3593564c`; command `0x10`, actions `0x060c0f`, the five-field tuple, empty hookData, and original-caller recipient semantics match the pinned source.
- Both positive router fixtures and all five negative fixtures independently re-encode to their exact bytes and hashes. The negatives cover six-field `minHopPriceX36`, wrong command, wrong action order, two-argument execute, and an extra TAKE_ALL recipient field.
- Writer A's 16 paths and Writer B's five paths remain disjoint. All 21 writer files are absent; no implementation exists.

## Required decision

Return the design for repair of **CRITICAL-01, IMPORTANT-01, and MINOR-01**. Re-review new design, example, source-closure, and validation-evidence hashes before writer dispatch. HOOK-6 final integrated acceptance and all later writer, rebuild, fork, preflight, simulation, authorization, receipt, and finality gates remain separate blockers.
