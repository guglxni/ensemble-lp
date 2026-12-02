# HOOK-6 integrated Vault/direct-exit demo design revision 02

## Status and integrity

**DESIGN REVISION COMPLETE; FRESH INDEPENDENT DESIGN REVIEW 03 REQUIRED BEFORE CANONICAL EVIDENCE REPAIR.** This receipt is not an independent review, implementation authorization, canonical-evidence repair, integrated-demo acceptance, production security approval, deployment approval, publication, or submission.

| Item | Path | SHA-256 |
|---|---|---|
| Prior accepted design | `verification/HOOK-6-VAULT-DEMO-DESIGN.md` before revision 02 | `23bd9c3e6c16ee8c89dd102bb1c281985a2209a99410a27a998ffc96ba7bf902` |
| Revised design | `verification/HOOK-6-VAULT-DEMO-DESIGN.md` after revision 02 | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` |
| Prior design PASS | `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW-02.md` | `5e53cca98b019258c31441728538e3500b5c26e294dd87af6dabcad168ad46ed` |
| Demonstrating implementation receipt | `verification/HOOK-6-VAULT-DEMO-IMPLEMENTATION.md` | `045d059a84d2c742143e2f63bacd7bcd7482ffc7dfa0e42703fed10c9a38ee9f` |
| Executed runner, read-only basis | `tools/vault_demo/local_vault_demo.py` | `06251e3e679c8b4a24fbba71987eddb62991844fdf1c14bb1c58873bb6794f73` |
| Original integrated evidence, read-only basis | `demo/vault/evidence.json` | `a955b357364e5d5cfa5fd4a6ceb8f9c9f6655c5cc066f17132b52999a587b5ae` |
| Fresh-replay evidence, read-only basis | `demo/vault/replay/evidence.json` | `bcbdbccb58c6e320280239903aac875ea022ff68bd60b082cfd9484bc05d7ee4` |

The old design hash matched the accepted review-02 basis exactly before editing. The revised hash above is the only post-revision design hash for review 03.

## Contradiction and exact resolution

The prior design required K1 center liquidity `1e18`, no allocated-position boundary crossing, and exact-input swaps of `zeroForOne=true` with `1e18` followed by `zeroForOne=false` with `2e18`; K5 inherited those same inputs. Those requirements were mutually incompatible: with the allocated center liquidity alone, the first K1 exact-input swap crosses the center boundary. The implementation receipt therefore correctly classified its smaller executed swaps as a design deviation rather than canonical evidence.

Revision 02 changes only the local fixture swap sizes to the deterministic non-crossing values actually executed. Exact-input calls retain negative signed `amountSpecified` values.

| Vector | Prior ordered exact inputs | Revised ordered exact inputs | Executed signed `amountSpecified` |
|---|---|---|---|
| K1 / S15 / §6.3 step 3 | `zeroForOne=true`, `1e18`; then `zeroForOne=false`, `2e18` | `zeroForOne=true`, `1e15`; then `zeroForOne=false`, `1e15` | `-1000000000000000`; then `-1000000000000000` |
| K5 / S25 / §6.4 step 4 | Same as prior K1 | `zeroForOne=true`, `1e20`; then `zeroForOne=false`, `1e20` | `-100000000000000000000`; then `-100000000000000000000` |

Read-only inspection of the runner and both original and fresh-replay evidence confirmed those exact directions and amounts. The recorded tick chains are K1 `-120 -> -140 -> -120` and K5 `-120 -> -125 -> -120`; both stages record `nonCrossed=true`. S16 and S26 retain independently recomputed positive collected fees on both tokens: K1 `2999999999999` per token and K5 `299999999999999999` per token. These observations explain the fixture alignment; they do not by themselves repair or accept canonical evidence. The selected amounts are local fixture choices, not protocol safety boundaries.

## Exact sections changed

1. **Header:** added the revision-02 evidence gate requiring fresh independent design review 03 before canonical evidence repair or reclassification; expressly preserved every gas, mutation, negative, replay, authentication, and acceptance gate.
2. **Section 5, `S15.e1.feesSupport`:** specified the ordered K1 exact inputs `1e15` then `1e15` with `zeroForOne=true` then `false`; retained non-crossing, tick/delta, positive two-token fee, and support evidence.
3. **Section 5, `S25.e2.fees`:** specified the ordered K5 exact inputs `1e20` then `1e20` with `zeroForOne=true` then `false`; retained non-crossing, opposite tick chain, and positive two-token fee evidence.
4. **Section 6.3 step 3:** replaced K1 `1e18` then `2e18` with `1e15` then `1e15`, retaining exact-input semantics and every raw tick-chain and non-crossing predicate.
5. **Section 6.4 step 4:** replaced inheritance of K1's inputs with explicit K5 `1e20` then `1e20`, retaining exact-input semantics, opposite tick movement, non-crossing, and explicit non-crossed-tick scope.
6. **Section 6.4, revision-02 rationale:** recorded the original incompatibility and limited the revision to local fixture swap sizes, with no protocol-semantic, geometry, independent-accounting, evidence, or acceptance change and no safety-boundary claim.

No other design section was intentionally changed. In particular, S14 and §6.3 step 2 still require K1 center liquidity `1e18`; K5 allocation geometry and ordered rows are unchanged; §6.5 independent raw-core accounting is unchanged; and all positive-fee, tick-chain, non-crossing, raw evidence, replay, mutation, negative, gas, authentication, cleanup, and acceptance requirements remain intact.

## Verification and remaining gate

- Reverse-applying only the six documented replacements reproduced the prior accepted design SHA-256 exactly, confirming the revision's limited scope.
- All **47/47** files in the accepted HOOK-5B manifest still match their recorded SHA-256 hashes.
- The revised values match the actual runner and both original and fresh integrated evidence exactly, including negative exact-input `amountSpecified` signs.
- K1 center liquidity `1e18`, K5 geometry, positive two-token fees, opposite tick directions, no allocated-boundary crossing, and independent raw-core accounting remain mandatory.
- No production source, accepted test, approved core-demo source/evidence, implementation, runner, script, test, integrated evidence, replay report, mutation report, or prior review was edited.
- No implementation or test execution, Git operation, network/RPC call, Anvil process, deployment, credential use, publication, or submission occurred. Only the design and this revision receipt were written.
- **Remaining gate:** a fresh independent design review 03 must explicitly review and accept design SHA-256 `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` before this revision may be used to repair canonical evidence. Existing evidence remains `canonical=false` and `acceptance=BLOCKED_DESIGN_DEVIATIONS`; the separate Forge `gasleft()` operation-gas gap, exhaustive mutation/negative matrix, fresh reviews, and final replay/offline-verification acceptance gates remain open.
