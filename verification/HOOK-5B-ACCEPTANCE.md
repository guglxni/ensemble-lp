# HOOK-5B local acceptance

## Status

**ACCEPTED within the reviewed local scope.** Production direct-core partial/full exits, residual inventory, claims/obligations, comparator quarantine/recovery, canonical evidence events, and success-only share burns have completed independent specification and quality/security review on the same frozen snapshot.

This is not production user-funds approval, an external audit, authenticated oracle evidence, target-chain/token-runtime approval, integrated Vault/exit demo evidence, deployment, economic approval, publication, or hackathon submission.

## Frozen review basis

- Manifest: `verification/HOOK-5B-REVIEW-MANIFEST-03.json`
  - SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`
  - 47 hashed files; all matched before and after final review.
- Specification PASS: `verification/HOOK-5B-SPEC-REVIEW-03.md`
  - SHA-256 `e037f4118e8054807b669c016e234164dd026625027c99214d28925d72c8cd8f`
  - 0 CRITICAL / 0 IMPORTANT / 0 MINOR specification gaps.
- Quality/security APPROVED: `verification/HOOK-5B-QUALITY-REVIEW.md`
  - SHA-256 `f62b0bd4f1a840e77092f65f328c623d1a443d4c94438ee01b8c40b6698443b3`
  - 0 CRITICAL / 0 IMPORTANT; minor maintenance and residual-risk notes retained in the report.
- Binding design: `verification/HOOK-5B-DESIGN.md`
  - SHA-256 `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4`.

## Executed evidence

- **255/255 Forge** tests: all 254 prior identities preserved plus the retained continuous cross-flow; no skips, removals, duplicates, or unexpected identities.
- **77/77 Python** helper/math tests and **17/17 demo** regressions.
- Core demo verification: **33 receipts / 55 readbacks**; final independent demo authentication review approved 33 replayed receipts, 55 readbacks, 12 runtimes, and 40 blocks plus genesis.
- Seven fresh quality/security adversarial probes passed, including reentrancy, callback identity, residual rows, donation/min-out rollback, comparator quarantine/reinception, event emitters, zero-flow control, and multi-holder conservation.
- Slither 0.11.3 analyzed 165 contracts with 100 detectors; manual triage found no CRITICAL/IMPORTANT issue. Existing compiler/lint warnings remain documented.
- Formatting, forced build, and separate normal/`--gas-report` runs with 33 operation labels passed.

## Runtime boundary

| Contract/library | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleHook | 24,318 | 258 |
| EnsembleRouter | 24,095 | 481 |
| EnsembleVault | 24,064 | 512 |
| DirectExitEvidenceLib | 8,940 | 15,636 |
| DirectExitExecution | 15,258 | 9,318 |
| DirectExitLegacy | 15,063 | 9,513 |
| DirectExitComparatorMath | 2,927 | 21,649 |

## Remaining gates

1. Implement and independently review the separate integrated Vault/deposit/direct-exit local demo; the approved core demo does not execute Vault exits.
2. Complete HOOK-6 integrated review, truthful submission artifacts, and any existing-UI wiring only where justified by the real protocol.
3. Authenticate production marks/oracle behavior and exact canonical scoring-module runtime/address.
4. Select and verify target chain, token runtimes, PoolId/tick layout, block-gas limit and safety reserve, linked library addresses, constructor arguments, and deployed runtime bytecode.
5. Only after local HOOK-6 acceptance may official testnet funding and testnet deployment proceed. No testnet transaction, deployment, wallet action, publication, or submission has occurred.
