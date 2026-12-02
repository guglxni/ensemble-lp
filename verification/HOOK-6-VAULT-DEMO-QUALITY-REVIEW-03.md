# HOOK-6 Vault Demo Quality/Security Review 03

## Verdict

**FAIL / NOT APPROVED — 0 CRITICAL, 1 IMPORTANT, 2 MINOR**

The production snapshot, functional suites, canonical evidence, fresh replay, normalized comparisons, and generated 14,706-case mutation matrix are green. Fresh adversarial review nevertheless reproduced a real orphaned-Anvil timeout path, a failure-path write into a rejected output root, and two offline referential-integrity omissions that are absent from the mutation matrix.

This decision concerns only the local HOOK-6 demonstration and its evidence tooling. It gives no production-security, oracle-authenticity, economic-performance, target-chain-gas, testnet/mainnet-deployment, publication, or submission approval.

## Reviewed basis and real toolchain

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

| Input | Independently recomputed SHA-256 / result |
|---|---|
| `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-04.json` | `54139a18f8e95301e0e41993cbd19f4edf458335ee243260938fff1c867df895`; **84/84** files matched initially and finally |
| `verification/HOOK-6-VAULT-DEMO-SPEC-REVIEW-04.md` | `aa5484b244b9ba373f4139b64221d121ada0822686e4d933da5956891babb4d7` |
| `verification/HOOK-6-VAULT-DEMO-TOOLING-REPAIR-02.md` | `f5526d6eeb293c8fd7d1e504821b50469d568713e57f8a4439162ba4ca331b65` |
| `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md` | `56711f4f0498e8bb691152b83b5574fc751ce28ea2bc350c28bf2c3c05eab284` |
| Accepted HOOK-5B manifest | `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** actual files matched initially and finally |
| Four HOOK-6 core controls | **4/4** matched manifest 04 initially and finally |

Actual tools used: Forge/Anvil/Cast **1.5.0-stable**, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; `/usr/local/bin/python3` **3.12.6**; `eth_abi` **5.2.0**; Solc **0.8.26** from the forced offline build. All chain execution was owned loopback Anvil. No external RPC, wallet, credential, deployment, Git operation, publication, or submission was used.

## Independent execution evidence

| Gate | Actual result |
|---|---|
| `forge test --json --offline` from `protocol/` | Exit 0; **288/288 Success**, 288 unique identities, 38 suites, zero non-null reasons/counterexamples; exact canonical identity set and order |
| Vault-demo Python | **77/77**, `OK`, zero skips |
| Helper Python | **77/77**, `OK`, zero skips |
| Core-demo Python | **17/17**, `OK`, zero skips |
| `forge fmt --check` | Exit 0 |
| `forge build --force --sizes --offline` | Exit 0; 128 files, Solc 0.8.26 |
| Runtime sizes | Hook **24,318**, Router **24,095**, Vault **24,064** bytes; margins **258/481/512** bytes |
| Offline verification | Original, canonical replay, and new fresh replay all returned `status=success` before final hash checks; original and canonical also passed again after all probes |
| Fresh replay | `status=success`, `semanticComparison=true`, `firstDifference=null`, `externalRpcUsed=false`; return code 0 and process-group/listener/log cleanup all true |

Fresh Forge JSON SHA-256: `8e93dbb77f04b33bf58cc4d58dfe786c2ae17102ddd1a6075a421bb9234844f6`.

Forced-build/size log SHA-256: `3f26168cd5e20feec4e996df35166e54f94969aefd50b687559005e7f78dff73`.

### Evidence comparison

- Original evidence: `022e8cce1756b71ea8a94a45c41ec1ce44379509441d5a72bb05522fbaa0b56c`.
- Canonical replay evidence: `1147c081faac27f081e7f500ce7ae838471b5d365c4efc11b69daf5f65c353b0`.
- New fresh replay evidence: `5f1f37aa397c5b34b1635a1663ca7f8602585aa92a5200a23848832d4d153e8f`.
- New fresh replay report: `ac0093eb8f9e2c241582aea695c238e253ddbdef3b5a8c18510db19910201a0c`.

A separately implemented recursive comparison, without importing the runner, found **zero normalized evidence differences** for original versus canonical and original versus new fresh replay. Every raw difference was in the documented transport/request-ID/process/mode/wall-clock-hash classes; zero unexpected raw differences remained. Independent field-level normalization of all four Forge text/JSON logs also found exact equality for both comparisons.

Each evidence set contained 37 stages, 75 transactions/receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments/runtimes, six libraries, 36 negative results, and 26 operation-gas records. The new output root was 0700 and its evidence file 0600. Independent raw calldata decoding confirmed both opposite-direction swap pairs and selector `f2891293`; direct captured-artifact traversal independently recovered all nine consumer/library edges.

### Complete fresh mutation matrix

The public driver was run with `--jobs 64` against an isolated copied input tree and exited 0. Fresh report SHA-256: `40484d4b3f280b2cc1b8cbfdb55929a1c886783234b49846fe4be1fd6b26462b`.

Independent parsing of every row established:

- generated = attempted = executed = passed = **14,706**;
- skipped = **0**, categories = **188**, unique names = **14,706**;
- contiguous indices `0..14705`;
- **14,702** pre-owned-chain rejections and **four** post-owned-chain comparisons;
- every pre-chain row had nonzero verify/replay exits, its expected reason in both errors, and no owned chain;
- unchanged and wall-clock-only controls passed both entrypoints;
- chain-coherent raw-plus-decoded and arbitrary-Forge-content controls passed verify, failed replay for the intended reason, and had complete cleanup;
- all row identities, categories, paths, expectations, exits, and phases matched the canonical report;
- `externalRpcUsed=false`, `scratchCleanup=true`, and the mutation scratch directory was absent.

All **12** library transaction/receipt removal fixtures reached the intended `deployment transaction binding mismatch <library>` or `missing deployment receipt <library>` oracle in both entrypoints. None was shadowed by `identity/order mismatch`.

This is a complete pass of the **generated** matrix, not proof that its generator covers every retained identifier; MINOR-02 gives two reproduced omissions.

## IMPORTANT finding

### IMPORTANT-01 — Mutation timeout cleanup still leaves the real Anvil session and listener alive

**Locations:** `tools/vault_demo/local_vault_demo.py:1082-1085`, `4569-4602`; insufficient synthetic regression at `tools/vault_demo/test_local_vault_demo.py:1294-1325`.

The mutation CLI is started with `start_new_session=True`, and `_terminate_mutation_cli_group` kills only `os.killpg(process.pid, ...)`. Real `OwnedAnvil` startup also uses `start_new_session=True`, so Anvil is deliberately in a **different** process group from the CLI. Killing the CLI group therefore does not terminate Anvil. The retained child/grandchild test does not model this: its synthetic grandchild inherits the CLI group.

**Direct reproduction:** `_run_mutation_cli` was wrapped around a real `OwnedAnvil` with a deterministic post-readiness barrier. After the forced timeout, the CLI group had been terminated, but the recorded Anvil PID/PGID **42746** and loopback port **65423** remained alive and accepting connections. The groups were distinct (CLI PGID 42731, Anvil PGID 42746).

**End-to-end reproduction:** the same barrier was applied around the real public `replay` entrypoint and its actual Forge preparation, Runner, and OwnedAnvil path. The command used was:

```text
/usr/local/bin/python3 <owned-review-scratch>/public_replay_timeout_probe.py
```

The forced `_run_mutation_cli` timeout raised `mutation CLI timed out; owned process group terminated`. Nevertheless:

```json
{
  "anvilAliveAfterCliGroupCleanup": true,
  "listenerPresentAfterCliGroupCleanup": true,
  "distinctProcessGroups": true,
  "identity": {"pid": 65953, "processGroup": 65953, "port": 50210, "parentProcessGroup": 65753}
}
```

The reviewer then terminated only that specifically recorded owned Anvil group; final cleanup succeeded. Probe-result SHA-256: `fc65035475c131d9a770f0e9a038b8692558ff842bf1ce2c5a9814f70488451a`.

**Impact/preconditions:** a mutation CLI timeout or parent-driven worker termination after real Anvil startup can leave a descendant process and listener running against review scratch. This violates the binding no-orphan timeout/signal requirement and makes the reported whole-group cleanup false. The demonstrated impact is local-only; no external RPC, wallet, or production funds were involved.

**Required repair:** track and terminate every owned descendant session/process group, or install a reliable CLI signal/cleanup protocol that reaps its separately grouped Anvil before exit. Add a forced timeout after real public-replay Anvil startup and assert the actual recorded PID, process group, and listener are gone; a same-group synthetic grandchild is not sufficient.

## MINOR findings

### MINOR-01 — Replay writes into a rejected preexisting root and falsely labels the failure post-chain

**Locations:** fresh-root rejection at `local_vault_demo.py:1130-1135`; unconditional exception-report write and hard-coded phase at `3282-3288`.

`Runner` correctly rejects a preexisting output root, but `replay_evidence` catches that exception and writes `replay-report.json` into the same rejected root. It also records `rejectionPhase="POST_OWNED_CHAIN"` even though no chain was created.

**Public reproduction:**

1. Create an owned scratch target root with mode **0777** and an unrelated sentinel.
2. Run public `replay` with canonical `demo/vault/evidence.json` as input and `<that-root>/evidence.json` as fresh output.
3. The command exits 1 with `fresh owned 0700 output root required; preexisting root rejected`.
4. A new mode-0600 `replay-report.json` nevertheless exists in the 0777 root, with `status="failed"`, empty cleanup, and `rejectionPhase="POST_OWNED_CHAIN"`. No Anvil log/process was created; the sentinel remained unchanged.

Report SHA-256: `97949b9bbad7ce77afc02356cadbdecaf80ecac2223383b467dc9cf00bd03635`.

This violates the repaired fresh-root/before-write boundary and rejection-phase honesty. The demonstrated write is exclusive, caller-selected, local, and non-destructive, so severity is MINOR. Do not write a report into a root this invocation did not freshly create and validate; track actual Anvil startup rather than labelling every Runner failure post-chain. Add a public replay regression asserting no output is created in the rejected root.

### MINOR-02 — Offline validation accepts dangling log/transaction simulation links; the matrix omits both

**Locations:** annotation validation at `local_vault_demo.py:2282-2315`; transaction/log cross-binding at `2575-2630`; generated transaction fields at `3638-3640` and log cases at `3967-3976`.

The validator enforces sequential log IDs and receipt membership but never requires `log.transactionId` to exist or to equal the transaction owning its `receiptId`. It likewise retains optional transaction `simulationReadbackId` without checking that the referenced readback exists or belongs to that transaction/stage.

Two independent public probes were made from separate copies of the canonical tree:

| Mutation | Public `verify` | Public fresh `replay` |
|---|---|---|
| `logs[0].transactionId = "tx-999999"` while retaining `receiptId="receipt-6"` | **Exit 0**, `status=success` | Exit 1 at `logs[0].transactionId`, post-chain, complete cleanup |
| `transactions[12].simulationReadbackId = "read-999999"` (`tx-12`, `S03.hook`, `setHook`) | **Exit 0**, `status=success` | Exit 1 at `transactions[12].simulationReadbackId`, post-chain, complete cleanup |

Mutant evidence SHA-256 values were respectively `199cca5a169782da7e936a588dd14ae346e64c80b8e427395033b746787d1194` and `f7333620f5a3d6da8c2a183f1630ec4e44e1d9409922e9c19197832187679dbc`. Replay-result SHA-256: `f9f24289c68ac705cecd63f96aafe7d32122482c4ac283ed6a4de11099813f37`.

The canonical and fresh 14,706-row reports contain **zero** cases targeting `logs[*].transactionId` and **zero** targeting `simulationReadbackId`. Fresh replay is an effective compensating authentication control, so this is not a final replay bypass; it is a reproduced offline internal-consistency defect and a mutation-coverage omission. Validate both references and their receipt/stage relationships offline, and add both to the permanent both-entrypoint pre-chain rejection matrix.

## Closed repair areas and final state

The following retained controls passed source review, the 77-test suite, fresh replay, and the complete generated matrix: descriptor-relative parent-swap read/new-write/replacement containment; fresh successful 0700/0600 output modes; symlink/hardlink/preexisting-target rejection; field-only Forge duration normalization including whole-test and negative-JSON gas; command/readiness/transaction/readback port-PID-process-group binding; exact source/artifact/account/annotation schemas and sequential IDs; all 12 library-removal oracles; and normal whole-group cleanup. Those green results do not close the new failure paths above.

Final controlled hashes again matched **84/84**, **47/47**, and **4/4**. No production, specification, tooling, evidence, or deployment file was modified. No Anvil, Forge, demo-runner, mutation, or probe process remained after targeted cleanup. The sole new repository artifact is this report.

Approval remains limited even after repair to local owned-Anvil software evidence. Offline port/PID/readiness records remain self-asserted historical residue; fresh replay authenticates the new execution, not a past listener. Owner marks and local claim/state fixtures remain unauthenticated local inputs.
