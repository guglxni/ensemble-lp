# HOOK-6 integrated Vault/direct-exit demo independent design review

## Verdict: REQUEST_CHANGES

**Findings: 0 CRITICAL, 3 IMPORTANT, 3 MINOR.** The canonical accounting sequence is coherent with the current production contracts, and no impossible K0 arithmetic vector was found. The design is not yet acceptance-ready because its fresh replay is weaker than the approved core-demo authentication boundary, named runtime reconstruction is underspecified, and the independent K1/K5 oracle lacks mandatory raw core inputs.

This is a **design review only**. It does not authorize implementation, approve production security or user-funds availability, authenticate an oracle, establish an economic result, or approve testnet deployment, publication, or submission.

## Reviewed basis and integrity

Reviewed exactly:

```text
verification/HOOK-6-VAULT-DEMO-DESIGN.md
SHA-256 2a71cf8b2c2b4948cf85a156d25c98c6cc887a0c47a4fe746e8fb55deadbd803
```

Binding/context inputs read were `docs/DEMO.md`, `TESTING.md`, `SECURITY.md`, `docs/CONTRACTS.md` §7.1–7.2, `MATH.md` §6, `verification/HOOK-5B-SPEC-REVIEW-03.md`, `verification/HOOK-5B-REVIEW-MANIFEST-03.json`, `verification/HOOK-6-DEMO-REVIEW-04.md`, the accepted HOOK-5A boundary, current Vault/Router/Hook/types/libraries/tests, the dependency lock, and the pinned PoolManager/StateLibrary source.

The reviewed Vault, Router, Hook, DirectExit libraries/types, and CrossFlow source hashes matched manifest 03. The dependency lock selects v4-core `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`. Artifact `linkReferences` were also inspected read-only; no build or test execution was performed.

## IMPORTANT findings

### IMPORTANT-1 — Fresh replay does not authenticate the original raw evidence, and mutations are not required through replay

**Location:** design §9.2 (lines 365–369), §10.3 (lines 391–406), and §13.6–7 (lines 435–436).

The replay comparator is defined only over a normalized **semantic projection**: stages, inputs, decoded events, state transitions, equations, runtimes, library graph, and outcomes. It does not require comparison of:

- original and fresh transaction hashes and normalized receipts, including `blockHash` and ordered raw logs;
- every historical raw readback result;
- genesis and every replayed block's hash, parent, number, timestamp, and transaction list.

The mutation plan requires each case to make only `verify` fail. The `mutate` command is explicitly an offline-loader check, and no benign/mutated control is required through the real `replay` entrypoint. Offline verification of both files after replay does not close this gap: it rechecks internal consistency, not equality to a fresh chain.

This is weaker than approved `HOOK-6-DEMO-REVIEW-04.md` lines 18–22 and 52–60, which require raw receipt/readback/runtime/genesis/block authentication and fail-closed controls through both public entrypoints. A coordinated raw-plus-decoded mutation can be internally consistent by construction; semantic comparison alone does not specify which raw field authenticates it.

**Required design closure:** make verify and replay share the same complete input validator/preflight; require fresh replay to compare the original raw receipts, historical reads, runtimes, genesis, and every recorded block; and run every applicable mutation plus an unchanged benign control through both `verify` and `replay`, with rejection before or after owned-chain execution explicitly identified.

### IMPORTANT-2 — Named runtime identity is not reconstructible without immutable-reference evidence

**Location:** design §4.3 (lines 106–117), §8 (lines 334–344), §9.1 (lines 354–360), and §10.3 (lines 393–406).

The deployment schema binds artifact hashes, constructor arguments, creation input, links, and runtime code/hashes, but never captures or processes the artifact's deployed `immutableReferences`. Hook, Router, and Vault deployed bytecode contain immutable values. A runtime hash over captured bytes and a constructor-argument check do not by themselves define how to reconstruct the named runtime from its artifact while masking only declared immutable spans.

The mutation list likewise omits the approved core demo's coordinated identity controls: complete same-name runtime-payload swaps, library address/transaction-stage swaps, removed library evidence, and falsified creation identity through both verification and replay. Separate single-field mutations do not prove that a coherently relabeled payload is rejected.

**Required design closure:** derive the exact artifact/runtime/library name sets; capture artifact-declared immutable references; reconstruct every named linked runtime with explicit library addresses and only declared immutable masks; compare address, code, length, hash, and link counts; bind every library to exactly one named deployment transaction/receipt/`contractAddress`, exact creation input, and same-named runtime; and add coordinated metadata/name/immutable mutations with benign controls through both entrypoints. This must cover Vault and the new fixtures as well as the existing core contracts.

### IMPORTANT-3 — The independent K1/K5 payout oracle lacks mandatory raw PoolManager inputs

**Location:** stages `S15`/`S16` and `S25`/`S26`; design §6.3–6.4 (lines 212–233), §7.2 (lines 248–272), and §9.1–9.2.

The design requires independent recomputation of dynamic K1/K5 principal, attributable fees, payout, and residuals, but does not normatively require the pre-exit reads needed to do so for every ordered row:

- `StateLibrary.getSlot0` / raw `sqrtPriceX96` at the exit pre-state;
- `StateLibrary.getPositionInfo` liquidity and both `feeGrowthInside*LastX128` values;
- `StateLibrary.getFeeGrowthInside` for both tokens at that same pre-state;
- corresponding post-exit position reads and the exact block tags linking all of them.

Receipt fields such as `fullPrincipal*`, `attributableFee*`, and `collectionCallerDelta*` are outputs to be checked, not independent oracle inputs. The pinned PoolManager `ModifyLiquidity` log emits position identity and liquidity delta, not token-delta or fee amounts. Consequently, the listed evidence requirements allow a runner to compare production receipt fields to themselves rather than independently derive them.

**Required design closure:** add the complete same-pre-state raw read set for every K1/K5 leg to the stage and evidence invariants, independently recompute pinned `SqrtPriceMath` principal and fee-growth arithmetic, and cross-bind the results to the raw Router/Vault events, core takes, token deltas, and post-state. Require the same inputs and recomputation in offline verification and fresh replay.

## MINOR findings

### MINOR-1 — The source-derived library-edge table does not match the current graph

**Location:** design §4.2, lines 92–102.

The table incorrectly lists `EnsembleHook -> FiveRangeAllocationExecution` and omits `EnsembleRouter -> FiveRangeAllocationExecution` and `DirectExitLegacy -> FiveRangeAllocationExecution`.

Current source and inspected runtime `linkReferences` instead show:

- Hook: `ForecastValidation` (two runtime references);
- Router: `DirectExitEvidenceLib` (one), `DirectExitExecution` (three), `DirectExitLegacy` (four), and `FiveRangeAllocationExecution` (two);
- Vault: `DirectExitComparatorMath` (one) and `DirectExitEvidenceLib` (two);
- DirectExitLegacy: `FiveRangeAllocationExecution` (one).

Section 4.2 correctly says that artifacts, not historical totals, are authoritative, so this is not classified as a deployment blocker by itself. The semantic table must nevertheless be corrected so that “unexpected edge” checks do not reject the accepted graph or expect a nonexistent Hook edge.

### MINOR-2 — Real fee collection is described but not guarded by positive acceptance predicates

**Location:** stages `S15`, `S16`, `S25`, and `S26`; §6.3–6.4 and §7.2.

Two opposite-direction swaps and “fee growth” are named, but the verifier is not explicitly required to reject zero aggregate `collectedFee0` or `collectedFee1`, nor to assert the expected tick direction chain. A no-fee fixture could therefore satisfy the enumerated arithmetic equalities while being presented as real two-token fee-collection evidence.

Add canonical predicates for actual previous/current tick chaining and nonzero aggregate attributable/collected fees on both token legs for K1 and K5, while retaining the explicit non-crossed-tick scope.

### MINOR-3 — Owner-removal minimum-output inputs are unspecified

**Location:** stages `S18` and `S27`; §6.3 step 8 and §6.4 step 6.

The actual APIs require `hook.removeCenterPosition(minToken0Out,minToken1Out)` and `router.removeFiveRangeAllocation(epoch,PlannedPosition[5],minToken0Out,minToken1Out)`. The design specifies residual rows but never chooses the two min-out values. Zero is valid in the retained tests, but the canonical input vector must state it (or define independently simulated bounds) so calldata, replay inputs, and rollback/min-out evidence are deterministic rather than implicit.

## Checks that passed at design level

- **K0 arithmetic:** the inception, non-divisible deposit, exact partial, later independent-residue deposit, nonzero-burn/nonzero-remainder quarantine, non-exact retirement, and fresh-generation values match `DirectExitCrossFlow.t.sol`. The listed full-precision identities are arithmetically consistent.
- **Production call path:** the design uses public `Vault.deposit`/`Vault.exit`, then Router unlock/callback and linked DirectExit execution; it does not substitute direct library calls, a test Vault, storage injection, or Python settlement.
- **Phase and recovery sequence:** IDLE inception, ACTIVE K1/K5 partial exits, FINALIZED owner removal, reset to IDLE, and subsequent `NONE`/zero-hash K0 recovery match current Hook/Router/Vault guards. Using residual liquidity rows for removal is correct.
- **Comparator behavior:** no-update partial exits quarantine; K0 cash synchronization does not clear that quarantine; full exit retires unconditionally after technical settlement; fresh inception is permitted only after cleared zero-supply state.
- **Claims/obligations:** descriptor shape, support hashing/version reads, exact collection, separate obligation payment, consumed IDs, clearing, and later empty-support exits match current APIs.
- **Nonce/version handling:** both are read live and persist across Vault generations, as required by the production contracts.
- **Evidence breadth:** raw transactions/receipts/logs/readbacks/blocks, artifact hashes, derived topology counts, operation-vs-transaction gas separation, owned-process cleanup, and explicit offline-versus-online limitations are all represented.
- **Claim boundary:** owner marks, local fixtures, local gas, security, economics, testnet, deployment, publication, and submission are not overclaimed.

## Review boundary

No implementation or repair was performed. No existing file was edited; this report is the sole new repository artifact. No Git, network/RPC, Forge build/test, deployment, credential, publication, or submission action occurred. The findings above are source-derived design findings, not claimed runtime reproductions.
