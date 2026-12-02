# HOOK-6 integrated Vault/direct-exit demo independent design re-review 02

## Verdict: PASS — repaired design accepted

**Findings: 0 CRITICAL, 0 IMPORTANT, 0 MINOR.** The repaired document closes all three IMPORTANT and three MINOR findings from review `e9519dc9…`, matches the accepted production APIs and pinned-core arithmetic, and now specifies implementation-ready stages, inputs, invariants, evidence, mutations, and acceptance gates.

This is a **design PASS only**. It is not integrated-demo execution or final demo acceptance, production/user-funds security approval, authenticated-oracle evidence, an economic result, target-chain gas approval, testnet/mainnet deployment, publication, or submission approval.

## Reviewed basis and integrity

| Input | SHA-256 | Result |
|---|---|---|
| `verification/HOOK-6-VAULT-DEMO-DESIGN.md` | `23bd9c3e6c16ee8c89dd102bb1c281985a2209a99410a27a998ffc96ba7bf902` | Exact requested repaired design |
| `verification/HOOK-6-VAULT-DEMO-DESIGN-REPAIR-01.md` | `85c9a33ec490bb22dae4a3733e92403b0b4b5df00223f16f2a4b2044879176a1` | Exact requested repair receipt |
| `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW.md` | `e9519dc9f1b31fff4f4df0fd588efa31ec3c90b90fc710ad5dd1dc4ab3e3c0d6` | Exact prior review |
| `verification/HOOK-5B-REVIEW-MANIFEST-03.json` | `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be` | Matches HOOK-5B acceptance |
| `verification/HOOK-6-DEMO-REVIEW-04.md` | `676f25ebde1143857a5d3084c65074d21dd13b3cbb3922522af4a9f02cf6122e` | Approved core-demo control read |

Independent read-only recomputation found **47/47 manifest-03 file hashes matched, 0 mismatches**. The dependency lock selects v4-core `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`; Foundry/Solc settings remain the accepted `1.5.0-stable`, `0.8.26`, Cancun, via-IR configuration.

Binding documentation, HOOK-5B acceptance/specification/quality reviews, current Vault/Router/Hook/types/libraries and retained integration tests, the approved core-demo review and validator controls, current artifacts, and the pinned `PoolManager`/`Pool`/`Position`/`StateLibrary`/`SqrtPriceMath` sources were read. No build or test suite was rerun for this documentation-only review.

## Prior-finding closure

### IMPORTANT-1 — Shared complete preflight and raw fresh replay: CLOSED

Design §§3, 8, 9.1–9.3, 10.3, 12, and 13 now form one coherent authentication boundary:

- `verify` and `replay` call the same complete `validate_preflight` on the same input bytes and captured artifact bundle. Replay cannot use a weaker loader or replay-only subset.
- Fresh replay requires exact cardinality, identity, order, and equality for every raw transaction hash and raw transaction/calldata/create input; every complete normalized receipt, explicitly including `blockHash`, transaction membership/index, gas/price fields, logs bloom, and complete ordered raw logs; every historical raw readback request/block binding/raw result or error; all named runtimes and library links; and the complete genesis plus every sequential block's hash, parent, number, timestamp, and ordered transaction list.
- Semantic comparison is additive and cannot replace raw comparison. Dynamic expectations are recomputed from the fresh chain rather than copied from old receipts.
- Every applicable mutation and the unchanged byte-for-byte benign control must pass through both real public entrypoints. Offline-detectable mutations reject before owned-chain creation; the explicitly chain-coherent control must fail post-chain authentication; cleanup is required in both phases.
- Final acceptance requires successful fresh replay and offline validation of both original and fresh evidence. This matches the approved core-demo authentication boundary rather than weakening it to decoded semantic equality.

### IMPORTANT-2 — Reconstructible deployment/runtime identity: CLOSED

Design §§4.2–4.3, 8, 9, and 10.3 now specify the complete identity graph:

- Exact **16-name** deployed-artifact/runtime set and exact **six-library** external-link set are enumerated, including Vault, `LocalVaultClaimSource`, and `LocalVaultStateReader`; `LocalVaultDemo` is correctly excluded as a script rather than a runtime.
- Every named deployment requires artifact/source/compiler hashes, exact linked creation input and ABI constructor arguments, transaction/sender/nonce/receipt/`contractAddress` binding, CREATE2 evidence where applicable, and artifact-derived creation/runtime links.
- Every named runtime is reconstructed from its captured artifact with explicit library addresses. Only the union of artifact-declared `deployedBytecode.immutableReferences` spans may be masked; spans are bounds/nonoverlap checked. Address, complete code, length, hash, link counts, immutable declarations/values, and deployment/final readbacks are compared. Replay additionally compares complete raw runtime bytes, so declared masks cannot authenticate an arbitrary inside-mask change.
- Each of the six libraries has exactly one explicitly named `S01` child stage, one deployment transaction/receipt, matching hash/address, exact linked creation input, and one same-named runtime. Legacy's FiveRange dependency and all consumer links are explicit; auto-deployed side-effect receipts fail.
- Coordinated same-name payload swaps, library address/stage/transaction swaps, removed library evidence, falsified creation identity, artifact/source/ABI changes, and immutable-reference/code/value mutations are mandatory through both entrypoints with benign controls. Vault and both new fixtures are expressly included.

Read-only inspection of the **14 currently existing** named artifacts reproduced the design's source-derived edges and multiplicities:

| Consumer | Library | Creation / runtime references |
|---|---|---:|
| EnsembleHook | ForecastValidation | 2 / 2 |
| EnsembleScoring | ForecastValidation | 2 / 2 |
| EnsembleRouter | DirectExitEvidenceLib | 1 / 1 |
| EnsembleRouter | DirectExitExecution | 3 / 3 |
| EnsembleRouter | DirectExitLegacy | 4 / 4 |
| EnsembleRouter | FiveRangeAllocationExecution | 2 / 2 |
| EnsembleVault | DirectExitComparatorMath | 1 / 1 |
| EnsembleVault | DirectExitEvidenceLib | 2 / 2 |
| DirectExitLegacy | FiveRangeAllocationExecution | 1 / 1 |

The other existing named artifacts have zero external links. The two new fixtures are future deliverables; the design correctly requires their captured artifacts to prove the expected zero-link property rather than inventing offsets or hashes now. Current declared immutable spans inspected for Hook, Router, Vault, PoolManager, tokens, linked libraries, and LocalSwapRouter were nonoverlapping.

### IMPORTANT-3 — Independent K1/K5 raw-core oracle: CLOSED

Design §6.5, reinforced by §§5, 6.3–6.4, 7.2, 8, 9, 10.3, and 13, now supplies the missing oracle inputs and cross-bindings:

- For every ordered K1/K5 leg, the same exact pre-state tag requires raw `getSlot0` (`sqrtPriceX96` and tick), Router-owned `getPositionInfo` (liquidity and both last-growth values), and two-token `getFeeGrowthInside`. Corresponding post-state reads use the transaction block tag and receipt/block hash binding. The exit/removal must be the sole transaction in that block, with no intervening mutation.
- Independent arbitrary-precision TickMath/SqrtPriceMath/FullMath and wrapping fee-growth recomputation is mandatory in both offline verification and fresh replay. Receipt, event, decoded annotation, and `eth_call` fields are outputs under test, never oracle inputs.
- The nested-floor amount0 formula matches pinned `SqrtPriceMath.getAmount0Delta(..., false)`; amount1 and branch rounding match the pinned routines. `floor(growthDelta*L/Q128)` matches `Position.update`, and the zero-liquidity checkpoint followed by burn correctly yields attributable-fee collection, reduction-only principal, zero further burn fees, and residual liquidity absent intervening growth.
- Per-leg and aggregate `fullPrincipal`, attributable/collection fees, reduction principal, fee payments, liquidity after, core takes, and payouts are independently derived, then cross-bound to raw Router/Vault events, ordered PoolManager `ModifyLiquidity` identity/delta logs, PoolManager-to-Router ERC20 takes, token balance deltas, post-state rows, and residual set hashes.
- Owner-removal lanes reuse the raw inputs and pinned arithmetic for every residual row while checking the actual single-burn production sequence and its takes/token deltas. Mutation controls poison oracle inputs and receipt outputs independently, including coordinated raw-plus-decoded changes.

### MINOR-1 — Correct library graph: CLOSED

The erroneous Hook→FiveRange edge is gone. Hook→ForecastValidation, Scoring→ForecastValidation, all four Router edges, both Vault edges, and Legacy→FiveRange are present and match current artifacts. Counts remain artifact-derived rather than historical constants.

### MINOR-2 — Real tick chain and positive two-token fees: CLOSED

S15/S25 and §6.5 require two actual opposite-direction swaps with exact Hook `previousTick/currentTick`, PoolManager `Swap.tick`, post-swap slot0, and Hook `lastTick` chaining. The first tick must decrease and the second increase, with one accepted pre-end observation per swap and no allocated-range boundary crossing. S16/S26 require independently recomputed aggregate attributable **and** collected fees to be strictly greater than zero for both tokens; zero-fee, frozen-tick, same-direction, or boundary-crossing fixtures fail. Non-crossed-tick scope remains explicit.

### MINOR-3 — Deterministic owner-removal minima: CLOSED

The canonical calldata/replay inputs are exactly `hook.removeCenterPosition(0,0)` and `router.removeFiveRangeAllocation(epoch,residualRows,0,0)`. Both zero arguments are explicit. Separate excessive-token0/token1-minimum lanes must revert atomically and permit the canonical zero-minimum retry. The design properly disclaims any production slippage-safety inference from these local zero minima.

## Production-path and scenario validation

The canonical sequence is coherent with the accepted source:

- Real `EnsembleVault.deposit`/`exit` calls enter Router's Vault-only exit, pending digest, PoolManager unlock/callback, Router self-call, and linked DirectExit execution. No direct library settlement, test Vault subclass, storage injection, `vm.etch`, or Python-invented payout is admitted.
- Center application occurs after cohort lock in REVEAL; active partial exits update residual center liquidity through Router; owner removal is FINALIZED-only; reset requires zero live center/five-range inventory. Five-range removal consumes all five current residual rows while preserving original application/evidence history.
- K0 `NONE` recovery requires empty rows/zero hash and no live inventory. Owner removal changes actual Router cash without changing Vault's cache; the later K0 exit synchronizes from actual balances. No-update cash synchronization does not clear comparator quarantine, and last-holder full exit pays supported residuals before fresh inception.
- Claim/obligation descriptors, support domain/hash/version, exact collection, separate obligation payment, consumed IDs, support clearing, nonce/version persistence, success-only share burn, and later empty-support exits match the production ABI and implementation.
- No-update K1/K5 partials produce unavailable/not-requested comparator evidence without approximate basket mutation. Full retirement remains unconditional after technical settlement and preserves rejected/non-exact historical evidence.

## K0 vector preservation and independent arithmetic

Section 6.2 retains the accepted `DirectExitCrossFlow.t.sol` sequence and exact values: inception `100/100`; non-divisible mint `90/90` with residues `100/100`; exact partial payout `40/63`, `E=104`, `F=103`, actual residue `1`, synthetic burn `95`, remainder `0`; later mint `32/33` with residues `88/21`; quarantine payout `1/1`, `E=3`, `F=2`, burn `1`, remainder `117`; and retirement payout `56/81`, `E=F=137`, burn `126`, remainder `22`.

Independent integer recomputation passed all 11 grouped checks, including:

```text
136*100 = 90*150 + 100
103*190 = 95*206
36*94   = 32*103 + 88
36*95   = 33*103 + 21
2*128   = 1*139 + 117
137*128 = 126*139 + 22
```

Actual/synthetic supplies, cash/passive baskets, deposit-only totals `188/121`, sticky deposit blockage, non-exact retirement, and fresh-generation clearing all match the retained production-vector test. Withdrawal residues remain distinct from deposit-remainder accumulators.

## Acceptance readiness and preserved claim boundaries

The design now provides concrete stage dependencies, live request construction, exact K0 inputs, deterministic K1/K5 burn fractions and swap pattern, raw block-tagged oracle reads, independent equations, event/token/core-log evidence, negative and mutation matrices, operation-versus-transaction gas separation, owned-process cleanup, and final run/verify/mutate/replay gates. Unexpected graph changes stop execution for fresh review rather than being silently absorbed.

Claims remain correctly bounded to same-decimal local ERC20 fixtures, non-crossed K1/K5 swaps, exact K0 comparator closure, no-update active-position comparator behavior, named local claims/obligations, and owner-removal recovery. Owner marks are labelled unauthenticated test inputs; local claim sources are fixtures; active exact K1/K5 comparator closure, crossed-tick/mixed-decimal/adversarial-token/operator/fuzz coverage, production security, oracle truth, economic performance, target-chain gas, deployment, publication, and submission remain outside this PASS.

## Review boundary

No design repair, implementation, existing-file edit, Git operation, network/RPC call, Anvil process, Forge build/test, deployment, credential use, publication, or submission occurred. Read-only hashing, arithmetic, source inspection, and artifact parsing were the only checks performed. This report is the sole new repository artifact.
