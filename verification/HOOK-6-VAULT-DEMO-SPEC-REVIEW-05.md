# HOOK-6 Vault Demo Specification Review 05

## Verdict

**PASS**

- CRITICAL: **0**
- IMPORTANT: **0**
- MINOR: **0**

Repair03 closes the three findings in quality review 03 without weakening the prior evidence or mutation oracles. No new specification, reproducibility, cleanup, or oracle-preservation finding was reproduced. This is a fresh execution-based review, not acceptance of the repair receipt or the historical spec04 PASS.

Approval is limited to the local HOOK-6 demonstration and its offline/fresh-owned-Anvil evidence. It is not production-security, economic, oracle-authenticity, target-chain-gas, testnet/mainnet-deployment, publication, or submission approval.

## Scope and binding inputs

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

| Input | Independently recomputed result |
|---|---|
| `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-05.json` | SHA-256 `69618133d31d32d0f9663605d989e78b9da0e3d0f00a30e16172887e1caec518`; **88/88** files matched initially and finally |
| Repair03 receipt | `5e652decf1c6590a509b39dc4ba073de018eb6d341044924f830b6fa11413796` |
| Quality review 03 FAIL | `40df8042d85e6fca9c7a1750c887693e49c521cf4211798e86f3bf8710bd9cf5` |
| Historical spec04 | `aa5484b244b9ba373f4139b64221d121ada0822686e4d933da5956891babb4d7`; treated as historical evidence only |
| Binding design | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` |
| Design review 03 PASS | `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51` |
| Accepted HOOK-5B manifest | `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** production files matched initially and finally |
| Core-demo controls | **4/4** actual hashes matched |

Actual tools: Forge/Anvil/Cast **1.5.0-stable**, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; `/usr/local/bin/python3` **3.12.6**; `eth_abi` **5.2.0**; Solc **0.8.26** from the forced offline build. All chain execution used owned loopback Anvil. No external RPC, wallet, credential, deployment, Git operation, publication, or submission was used.

## Independent build and test execution

Every Forge command ran separately from `protocol/`; Python commands ran separately from the repository root.

| Check | Actual independent result |
|---|---|
| `forge test --json --offline` | Exit 0; **288/288 Success**, 288 unique identities, 38 suites, zero non-null reasons/counterexamples; exact canonical identity set and order |
| `forge fmt --check` | Exit 0 |
| `forge build --force --sizes --offline` | Exit 0; **128 files**, Solc **0.8.26**; warnings remain reported |
| Vault-demo Python | **85/85**, `OK`, zero skips |
| Helper Python | **77/77**, `OK`, zero skips |
| Core-demo Python | **17/17**, `OK`, zero skips |

Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes, with margins **258/481/512** bytes.

Execution hashes:

- Forge JSON: `f295d6ec257d2aa539d05e2554e7d98e83704c50b71e31cfcb88c5bd0de6e656`.
- Forced-build/size log: `152e3bcbd52d54dba3b9addb474e81320e49709820ea04a4a730036474d26b70`.
- Vault/helper/core Python logs: `09c1111bcb80a429fc1766e9d7f146725e8030a4ae43f5524b31ea4de42e5c3f`, `a5b4b783f6dc93a6980c969d7cf02bccaea6d7a16435a9009d26a4b17ef7766a`, and `f68775ab449448005c1f4213248bb221fd426a7f9e296b6a6b9ea0718667b6b3`.

## Offline verification, fresh replay, and independent comparisons

The public `verify` entrypoint returned exit 0 for the original evidence, canonical replay evidence, and new independent fresh-replay evidence. Original and canonical verification also passed again after all probes.

Each evidence set contains **37 stages, 75 transactions, 75 receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments, 16 runtimes, six libraries, nine library edges, 36 negative results, 26 operation-gas records, eight clock actions, and five commands**.

The new replay returned:

- `status=success`, `semanticComparison=true`, `firstDifference=null`;
- `ownedChainStarted=true`, `externalRpcUsed=false`;
- `processGroupReaped=listenerGone=logClosed=true`, Anvil return code 0;
- fresh output root mode **0700** and evidence mode **0600**.

Hashes:

| Artifact | SHA-256 |
|---|---|
| Original evidence | `45c2e8c58f7dfb2eb67f1b4d030f1a4082c49d49a2b2c93ed18bc98e88a6ed99` |
| Canonical replay evidence | `8140ef72e9a609789bc9577bcd7c1b2d646703415255288bdc1d7f1b294ba744` |
| Independent fresh evidence | `34d3b8172ac2a5615efa81c0c6b67b09938d41bfb3299ab30219ed87d66145e1` |
| Independent fresh replay report | `f832979edff4f315247580788afc6d36d0798cf91b8bf39839fcf7055d85e6b6` |

A separately written recursive comparison, without importing the runner, found:

| Comparison | Normalized differences | Raw differences | Unexpected raw differences | Four normalized Forge logs |
|---|---:|---:|---:|---|
| Original vs canonical replay | **0** | 4,366 | **0** | all equal |
| Original vs independent fresh replay | **0** | 4,345 | **0** | all equal |

Every raw difference was confined to the documented transport/request-ID/process/mode/wall-clock classes. Comparison-report SHA-256: `8bce0a95ea6a1b68cbe040e4fe5d6411ac608b9f815931994031eaf32d74960e`.

## Complete fresh mutation matrix

The real public driver was run with `--jobs 64` against a clean copied input tree under owned scratch storage. It exited 0. The scratch input contained no preexisting mutation report or mutation working directory.

Fresh report: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-spec-review-05/mutation-input/mutation-report.json`

- Fresh report SHA-256: `bc8fe1180974ed4223ec5223e78f94c7037823746b7e7a22a766d1ea5ee9571d`.
- Independent every-row audit SHA-256: `fd0de592ee34627815da7bbf1f96868cb5cadb842707d317efef469e114c6da0`.

Independent parsing of every row established:

- generated = attempted = executed = passed = **14,708**;
- skipped = **0**, failed = **0**;
- unique nonempty names = **14,708**;
- categories = **190**, whose counts sum to 14,708;
- contiguous indices `0..14707`;
- **14,704 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- every pre-chain row had nonzero verify/replay exits, its expected reason in both errors, and no owned chain;
- unchanged and wall-clock-only controls passed both entrypoints;
- chain-coherent raw-plus-decoded and arbitrary-Forge-content controls passed verify, failed replay for the intended reason, and had complete cleanup;
- all row identities, categories, paths, expectations, reasons, exits, phases, startup flags, and pass outcomes matched the canonical report;
- `externalRpcUsed=false`, `scratchCleanup=true`, and the mutation scratch directory was absent.

The two new permanent cases rejected before chain startup through both entrypoints with their exact reasons:

1. `log-000-transaction-reference`: `log transaction reference mismatch log-0`.
2. `transaction-012-simulation-readback-reference`: `simulation readback reference mismatch tx-12`.

All **12** library transaction/receipt removal cases reached the intended `deployment transaction binding mismatch <library>` or `missing deployment receipt <library>` oracle in both entrypoints. None was shadowed by `identity/order mismatch`.

The retained **60-case** oracle-preservation regression passed: five established transaction oracles plus all **55** coordinated simulation-readback cases. The fresh matrix independently confirmed every expected reason in both public errors. Comparison against the repair02 backup showed exactly two added cases and two added categories; all **14,706** prior rows retained their categories, paths, expectations, reasons, exits, phases, and outcomes. No prior oracle was removed or relabelled.

## Adversarial repair reproduction

The focused repair suite independently passed **10/10**, `OK`, including the real timeout, normal completion, rejected-root, honest-phase, public-reference, synthetic descendant, and 60-case preservation controls. The complete 85-test suite separately passed the direct library-removal oracle regression. Focused-log SHA-256: `5558df098de1420399008206c0efcc93b92616dacf2e2c8eb64b686afe602562`.

### IMPORTANT-01: real separately grouped Anvil timeout cleanup

A separate real public-replay probe forced `_run_mutation_cli` to time out only after actual Anvil readiness. The wrapper recorded the OS identities before the timeout:

- CLI PID/PGID **7481/7481**;
- Anvil PID/PGID/session **7691/7691/7691**;
- loopback port **62834**;
- distinct CLI and Anvil groups confirmed.

The expected `mutation CLI timed out; owned process group terminated` error occurred. Independent post-timeout checks confirmed the actual PID, process group, session membership, and listener were all gone.

The normal real-replay control used CLI PID/PGID **7697/7697** and Anvil PID/PGID/session **7900/7900/7900**, port **62853**. Replay returned success with `ownedChainStarted=true`; actual PID, group, session, and listener were all gone afterward. Synthetic child/grandchild forced-timeout and normal no-survivor controls also passed.

Cleanup-probe report SHA-256: `8de44a0cac5b16e1dae20c61dc590c4caf43bad59574625857311474d10b54a5`.

### MINOR-01: rejected root writes and honest phases

A public replay probe used a preexisting mode-**0777** output root containing a binary sentinel. Replay exited 1 with `fresh owned 0700 output root required; preexisting root rejected`. The directory still contained only `sentinel`; its bytes and modes were unchanged, and no evidence, replay report, or Anvil log was created.

The retained fresh-root/pre-Anvil failure test reported `rejectionPhase=PRE_OWNED_CHAIN`, `ownedChainStarted=false`, and empty cleanup. The four actual post-chain matrix controls reported `POST_OWNED_CHAIN` with complete process-group/listener/log cleanup. Thus report existence is no longer treated as proof of chain startup.

### MINOR-02: dangling and wrong-existing references

Separate public-entrypoint probes produced all of the following through both `verify` and `replay`:

| Mutation | Verify | Replay | Exact oracle | Fresh root |
|---|---:|---:|---|---|
| `logs[0].transactionId="tx-999999"` | 1 | 1 | `log transaction reference mismatch log-0` | absent |
| `logs[0].transactionId="tx-7"` (wrong existing) | 1 | 1 | `log transaction/receipt relationship mismatch log-0` | absent |
| `transactions[12].simulationReadbackId="read-999999"` | 1 | 1 | `simulation readback reference mismatch tx-12` | absent |
| `transactions[12].simulationReadbackId="read-0"` (wrong existing) | 1 | 1 | `simulation readback transaction/stage mismatch tx-12` | absent |

All four were rejected during shared preflight before owned-chain startup. Public-probe report SHA-256: `5b54c73501f6043cdc8bbb2deb2e1531ec3b7cccfa2f5e87eeae7c05034dc947`.

## Independent semantic and source review

Read-only decoding/recomputation, independent of the validator's annotations, confirmed:

- raw selector `f2891293` and exact-input swap vectors:
  - S15: `zeroForOne=true, -1000000000000000`, then `zeroForOne=false, -1000000000000000`;
  - S25: `zeroForOne=true, -100000000000000000000`, then `zeroForOne=false, -100000000000000000000`;
- all **nine** consumer/library edges and their creation/runtime reference multiplicities directly from captured artifacts;
- all six binding K0 full-precision identities.

Semantic-check report SHA-256: `9676e469119d46e806b7107df38c0f3c274523c79dcd691e8de7a7af4e88eb24`.

The repair03 source diff adds the log/simulation relationship checks, invocation-owned output/phase tracking, signal-driven cleanup, and authenticated descendant-group cleanup. It does not remove production validation or relax a prior mutation expectation. Accepted production bytes and the four HOOK-6 Solidity controls remained hash-identical.

## Final state

- Final manifest recheck: **88/88 matched**.
- Final accepted-production recheck: **47/47 matched**.
- Final core-demo recheck: **4/4 matched**.
- Final-hash audit SHA-256: `a57a8d93eeb7ccd4eb39eac453495a640948c732c6484b4b675cdbb91691659b`.
- No Anvil, Forge, demo-runner, public-replay-driver, or mcporter process remained.
- Canonical and review mutation scratch directories were absent; `demo/vault` contained only `artifacts/` and `logs/` directories and no temporary test entries.
- No production, specification, tooling, evidence, or deployment file was modified to obtain this verdict. The sole new repository artifact is this review.

Local owner marks and claim/state fixtures remain unauthenticated local inputs. Offline verification establishes recorded relationships and internal consistency; fresh owned-chain replay authenticates the new execution, not a historical listener.
