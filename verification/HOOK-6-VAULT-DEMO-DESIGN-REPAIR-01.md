# HOOK-6 integrated Vault/direct-exit demo design repair 01

## Status and integrity

**DESIGN REPAIR COMPLETE; FRESH INDEPENDENT DESIGN RE-REVIEW REQUIRED BEFORE IMPLEMENTATION.** This receipt is not an independent review, implementation authorization, integrated-demo execution result, production security approval, deployment approval, publication, or submission.

| Item | Path | SHA-256 |
|---|---|---|
| Findings repaired | `verification/HOOK-6-VAULT-DEMO-DESIGN-REVIEW.md` | `e9519dc9f1b31fff4f4df0fd588efa31ec3c90b90fc710ad5dd1dc4ab3e3c0d6` |
| Original reviewed design | `verification/HOOK-6-VAULT-DEMO-DESIGN.md` | `2a71cf8b2c2b4948cf85a156d25c98c6cc887a0c47a4fe746e8fb55deadbd803` |
| Resulting repaired design | `verification/HOOK-6-VAULT-DEMO-DESIGN.md` | `23bd9c3e6c16ee8c89dd102bb1c281985a2209a99410a27a998ffc96ba7bf902` |

The supplied review hash matched exactly before editing. The design header and sections 13–14 now recognize `verification/HOOK-5B-ACCEPTANCE.md` as local-only HOOK-5B acceptance while requiring a fresh independent review of this repaired design before any implementation.

## Finding repair map

- **IMPORTANT-1 — shared complete validation and raw fresh replay:** sections 3, 8, 9.1–9.3, 10.3, 12, and 13 now require one `validate_preflight` for both public entrypoints; exact original/fresh raw transaction hashes and complete normalized receipts including `blockHash` and ordered raw logs; every historical raw readback; all named runtimes; genesis and every block's hash/parent/number/timestamp/transaction list; semantic comparison only as an additive check; every applicable mutation and an unchanged benign control through both entrypoints; and explicit `PRE_OWNED_CHAIN`/`POST_OWNED_CHAIN` rejection recording. A chain-coherent raw+decoded control cannot become accepted through offline internal consistency alone.
- **IMPORTANT-2 — reconstructible named deployment/runtime identity:** sections 3, 4.1–4.3, 5, 8, 9, 10.3, and 14 now fix exact 16-name deployed-artifact/runtime and six-name library sets, including Vault, `LocalVaultClaimSource`, and read-only `LocalVaultStateReader` alongside all core contracts. They require complete artifact-declared `immutableReferences`, explicit library linking, masks only over declared immutable spans, address/code/length/hash/link-count comparison, exact creation identity for every named deployment, and exactly one named stage/transaction/receipt/`contractAddress`/same-named runtime per library. Coordinated same-name payload swaps, library address/stage swaps, removed library evidence, falsified creation identity, and immutable mutations are mandatory through both entrypoints.
- **IMPORTANT-3 — independent K1/K5 raw-core oracle:** sections 5, 6.3–6.5, 7.2, 8, 9, 10.3, and 13 now require same-pre-state raw `getSlot0`, `getPositionInfo` liquidity plus both last-growth values, and two-token `getFeeGrowthInside` for every ordered leg; corresponding post-state reads at exact block tags; independent pinned TickMath/SqrtPriceMath/FullMath and wrapping fee-growth recomputation; and cross-binding to raw Router/Vault events, core takes, token deltas, and post-state in offline verification and fresh replay. Receipt, event, and preflight outputs are explicitly outputs under test, never oracle inputs.
- **MINOR-1 — library graph:** section 4.2 removes Hook→FiveRange and specifies Hook→ForecastValidation; Router→Evidence/Execution/Legacy/FiveRange; Vault→ComparatorMath/Evidence; Legacy→FiveRange, with artifact-derived reference multiplicities. It also retains the existing Scoring→ForecastValidation edge so the complete accepted graph is represented.
- **MINOR-2 — real tick/fee evidence:** sections 5, 6.3–6.5, 7.2, 10.3, and 13 require the actual two-swap previous/current tick chain, opposite tick directions, no allocated-position boundary crossing, and strictly positive aggregate attributable/collected fees on both token legs for K1 and K5. Non-crossed-tick scope remains explicit.
- **MINOR-3 — deterministic owner-removal minima:** sections 5, 6.3, 6.4, 7.5, and 10.3 specify exactly `hook.removeCenterPosition(0,0)` and `router.removeFiveRangeAllocation(epoch,residualRows,0,0)`, including explicit zero calldata/replay inputs and separate excessive-minimum rollback/retry controls.

## Exact sections changed

1. Header implementation gate.
2. Section 2 binding-source status.
3. Section 3 future package, captured artifact/replay outputs, and public-entrypoint semantics.
4. Sections 4.1–4.3 fixture identities, exact artifact/runtime/library sets, corrected graph, immutable capture/masking, named runtime reconstruction, and deployment/library binding.
5. Section 5 rows `S01`, `S02`, `S04`, `S15`, `S16`, `S18`, `S25`, `S26`, and `S27`.
6. Sections 6.3 and 6.4 K1/K5 inputs and owner removal; new section 6.5 raw-core oracle. **Section 6.2 and all K0 vectors/equations are unchanged.**
7. Sections 7.2 and 7.5 exit oracle and owner-removal invariants.
8. Section 8 evidence schema and raw record/replay-report semantics.
9. Section 9 replaced with shared validation, complete raw replay comparison, and rejection-phase rules.
10. Section 10.3 expanded mutation matrix and both-entrypoint requirements.
11. Section 12 replay cleanup bullet.
12. Section 13 test/acceptance sequence.
13. Section 14 blocking and artifact-resolution boundaries.

No other design section was intentionally changed.

## Read-only verification and remaining gate

- The normative JSON evidence skeleton parsed successfully; the declared runtime set contains 16 unique names and the library-stage map contains six unique libraries.
- All six retained K0 full-precision identities remain present, and the K0 table was not edited.
- All **47/47** files in the accepted HOOK-5B manifest still match their recorded SHA-256 hashes; production HOOK-5B bytes were not altered.
- No implementation, Forge build/test, Git, network/RPC, Anvil process, deployment, credential, publication, or submission action occurred. Only the repaired design and this new receipt were written.
- **Remaining gate:** a fresh independent design re-review must review the repaired design and explicitly accept it before implementation. Integrated demo execution and final independent acceptance remain unperformed.
