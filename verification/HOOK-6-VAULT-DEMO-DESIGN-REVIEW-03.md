# HOOK-6 integrated Vault/direct-exit demo independent design review 03

## Verdict: PASS — swap-vector revision accepted for subsequent demo repair

**Findings: 0 CRITICAL, 0 IMPORTANT, 0 MINOR.** Revision 02 resolves the K1 liquidity/non-crossing contradiction without weakening the previously accepted evidence, accounting, or acceptance requirements. The revised vectors are coherent deterministic local fixtures and match the executed original and fresh-replay inputs.

This PASS authorizes use of the revised K1/K5 vectors for subsequent demo repair. It is **not final execution acceptance** and does not reclassify either existing evidence file. Both remain `canonical=false` with `acceptance=BLOCKED_DESIGN_DEVIATIONS`; canonical evidence must be repaired or regenerated through the real runner and the remaining gates must still close.

## Reviewed basis and integrity

| Input | SHA-256 | Review result |
|---|---|---|
| `verification/HOOK-6-VAULT-DEMO-DESIGN.md` | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` | Exact requested revised design |
| `verification/HOOK-6-VAULT-DEMO-DESIGN-REVISION-02.md` | `cd7fe118de2ec51d09c78cd1de5f277fe3307925ce3e02448354bb9b200f8535` | Exact requested revision receipt |
| `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-02.md` | `5e53cca98b019258c31441728538e3500b5c26e294dd87af6dabcad168ad46ed` | Prior PASS at old design `23bd9c3e…` |
| `verification/HOOK-6-VAULT-DEMO-IMPLEMENTATION.md` | `045d059a84d2c742143e2f63bacd7bcd7482ffc7dfa0e42703fed10c9a38ee9f` | Deviation and remaining-gate context |
| `tools/vault_demo/local_vault_demo.py` | `06251e3e679c8b4a24fbba71987eddb62991844fdf1c14bb1c58873bb6794f73` | Read-only fixture-alignment basis |
| `demo/vault/evidence.json` | `a955b357364e5d5cfa5fd4a6ceb8f9c9f6655c5cc066f17132b52999a587b5ae` | Original non-canonical evidence |
| `demo/vault/replay/evidence.json` | `bcbdbccb58c6e320280239903aac875ea022ff68bd60b082cfd9484bc05d7ee4` | Fresh-replay non-canonical evidence |

The separate gas worker's `protocol/test/integration/VaultDemoGas.t.sol` was not inspected or edited. No mutable worker output is part of this review basis.

## Exact revision-scope check

All six declared edit sites are present exactly once in the revised design, and the obsolete ordered swap vectors are absent outside the historical rationale:

1. **Header:** the revision-02 evidence gate requires this fresh review 03 and expressly preserves every gas, mutation, negative, replay, authentication, and acceptance gate.
2. **Section 5, `S15.e1.feesSupport`:** K1 is now `zeroForOne=true` exact input `1e15`, then `zeroForOne=false` exact input `1e15`; raw tick/delta, non-crossing, positive two-token fee, and support evidence remain required.
3. **Section 5, `S25.e2.fees`:** K5 is now `zeroForOne=true` exact input `1e20`, then `zeroForOne=false` exact input `1e20`; opposite tick chaining, no allocated-range crossing, and positive two-token fees remain required.
4. **Section 6.3 step 3:** the detailed K1 vector matches S15 at `1e15` then `1e15`, retaining every raw Hook/PoolManager/slot0 tick-chain and non-crossing predicate.
5. **Section 6.4 step 4:** K5 no longer inherits K1's sizes; its explicit `1e20` then `1e20` vector matches S25 while retaining exact-input, opposite-direction, non-crossing, and non-crossed-tick scope.
6. **Section 6.4 revision rationale:** the old K1 `1e18` then `2e18` inputs are correctly identified as incompatible with center liquidity `1e18` plus no allocated-boundary crossing. The rationale limits the change to local fixture sizes and disclaims any protocol safety-boundary inference.

The stage table and detailed vectors agree pairwise. The design expresses the sizes as positive exact-input magnitudes; the revision receipt and raw calldata confirm that the corresponding v4 `amountSpecified` values are negative, as exact-input semantics require.

## Executed-vector alignment and feasibility evidence

Read-only static decoding of the raw `swapExactInput((address,address,uint24,int24,address),bool,int256)` calldata words, rather than reliance on decoded annotations alone, confirmed the following in **both** original and fresh evidence. Original/fresh raw calldata, raw transactions, and transaction hashes for all four swaps match exactly.

| Vector | Signed raw `amountSpecified` and direction | Recorded tick chain | Boundary result | Recorded independent-oracle aggregate attributable/collected fees |
|---|---|---|---|---|
| K1 / S15 | `true, -1000000000000000`; then `false, -1000000000000000` | `-120 -> -140 -> -120` | Opposite directions; no crossing of the allocated `[-240,0]` boundaries | token0 `2999999999999`; token1 `2999999999999`, each attributable and collected |
| K5 / S25 | `true, -100000000000000000000`; then `false, -100000000000000000000` | `-120 -> -125 -> -120` | Opposite directions; no crossing of any boundary in all five ordered rows | token0 `299999999999999999`; token1 `299999999999999999`, each attributable and collected |

A separate read-only boundary traversal checked every lower/upper row boundary against both tick transitions. K1 liquidity remains `1000000000000000000`; K5 retains five ordered rows with bounds `[-887220,-480]`, `[-480,-240]`, `[-240,0]`, `[0,240]`, and `[240,887220]` in both executions. The runner source selects `10**15` only for S15 and `10**20` for the K5 stage, negating both exact inputs.

These observations establish that the revised design adopts the actual deterministic non-crossing fixtures and that the recorded fixtures satisfy the design's direction, boundary, and positive-fee predicates. They do **not** make the existing evidence canonical or replace fresh repaired execution and acceptance.

## Preserved design invariants and open gates

- **K1 geometry and liquidity:** S14 and §6.3 step 2 still require `applyCenterPosition(1e18,max0,max1)` and a real PoolManager mint. The revision does not reduce center liquidity or alter its range.
- **K5 geometry:** S24 and §6.4 still require the live preview/apply plan, five real ordered positions, exact request/plan evidence, current residual rows, and active-set/evidence hashes. Only the local swap amounts change.
- **Opposite ticks and no allocated crossing:** §§6.3–6.5 still require `swap1.currentTick < swap1.previousTick`, `swap2.currentTick > swap2.previousTick`, exact swap1-to-swap2 chaining, and no crossing of any allocated lower/upper initialized-tick boundary. Boundary-crossing, frozen-tick, repeated-tick, and same-direction fixtures fail.
- **Positive both-token fees:** S16/S26 and §6.5 still require independently recomputed aggregate `attributableFee0`, `attributableFee1`, `collectedFee0`, and `collectedFee1` each to be strictly greater than zero. A zero-fee leg is not canonical evidence.
- **Independent raw-core accounting:** §6.5 is unchanged in substance: exact parent/post block tags; raw slot0, Router-owned position-info, and two-token fee-growth-inside reads for every leg; independent pinned TickMath/SqrtPriceMath/FullMath and wrapping-growth arithmetic; residual liquidity/last-growth checks; ordered zero-collection/burn logs; core takes; token deltas; event cross-binding; and residual set hashes. Receipts, events, decoded annotations, and `eth_call` remain outputs under test, never oracle inputs.
- **Gas:** §11 still requires `gasleft()` immediately around the actual external Vault operation, with semantic labels and normal output separated from `--gas-report`. Receipt gas and `eth_estimateGas` do not satisfy this gate. The separate Forge operation-gas gap remains open.
- **Negative lanes:** §§10.1–10.2 still require actual canonical reverts and separate fresh-chain negative lanes with exact calldata, revert identity, and atomic no-mutation evidence. Those lanes remain open.
- **Mutation matrix:** §10.3 still requires every applicable mutation through both real public `verify` and `replay` entrypoints, correct pre/post-owned-chain rejection, and an unchanged benign control. The existing representative 22-case run does not close the exhaustive matrix.
- **Replay:** §§9.1–9.3 still require shared complete preflight, separate fresh owned-chain execution, exact raw transaction/receipt/log/readback/runtime/genesis/every-block comparison, semantic comparison only as an additive check, cleanup, and offline verification of both original and fresh evidence.
- **Authentication:** §§4.2–4.3, 8, and 9 still require the exact 16-name runtime/artifact set, six named libraries, creation-input and constructor reconstruction, explicit links, declared-only immutable masks with authenticated values, complete runtime comparison, and raw block/receipt/readback binding.
- **Acceptance and cleanup:** §§12–13 still require owned-process cleanup, every canonical stage, focused production tests, exhaustive mutations/negatives, fresh replay, both offline verifications, and source binding. This design PASS closes none of those execution gates.

## Review boundary and next decision

Checks were limited to read-only hashing, document/source inspection, JSON parsing, static ABI-word decoding, and deterministic boundary/predicate comparisons. No implementation or test execution, existing-file edit, Git operation, network/RPC call, Anvil process, deployment, credential use, publication, or submission occurred. This report is the sole new repository artifact.

**Next authorized decision:** use the revised S15/S25 and §6.3–6.4 vectors for the subsequent demo repair. Do not merely flip the existing evidence's canonical flag. Repair/regenerate the evidence, close the independent Forge gas, exhaustive mutation/negative, fresh review, replay, and offline-verification gates, and only then seek final integrated-demo acceptance.
