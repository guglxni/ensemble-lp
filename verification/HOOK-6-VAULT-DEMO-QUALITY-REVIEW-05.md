# HOOK-6 Vault Demo Quality/Security Review 05

## Verdict

**FAIL / NOT APPROVED — 0 CRITICAL, 0 IMPORTANT, 2 MINOR**

The retained mutation, Forge, helper, replay, and coordinator evidence authenticates correctly. New real public-replay probes also close the initial and secondary process-table failure paths without CLI, Anvil, session, group, or listener survivors. Filesystem, replay-path, reference, log-identity, PID-reuse, and unauthenticated-signal controls passed.

Two new independently reproduced defects block approval: nested Vault-tooling additions are omitted from the source binding, and a separately grouped descendant that inherits CLI pipes can replace the intended timeout with `PermissionError`. Neither probe demonstrated fund movement, external RPC, unauthenticated signaling, or a surviving process.

This decision is limited to the local HOOK-6 demonstration and its offline/fresh-owned-Anvil evidence. It is not production-security, economic, oracle-authenticity, target-chain-gas, Reactive, testnet/mainnet-deployment, publication, or submission approval.

## Reviewed basis and evidence ownership

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

| Input | Independently recomputed result |
|---|---|
| `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-07.json` | SHA-256 `f276dda1a55b5db14aa8b7aa3681dfc825ba33e5d586d79fccf05820130ddcb2`; **21/21** files matched initially and finally |
| Specification review 07 PASS | SHA-256 `ce5c3c52df594952d9cabe98281a4187e1e20b707fdc57519f4d6acb8ae5fd7e` |
| Repair05 receipt | SHA-256 `1696c78937d0084d74cb8ce90f2379d6e6ff7e6ef67e497f33021de7a81a2e15` |
| Coordinator repair05 rerun | SHA-256 `4f45c85b95b812ddc8032af5d1d4dcc6ab23e9d9d5f4b2117358233becfd61b1`; retained **89/89** Vault and **17/17** core tests, `OK` |
| Accepted HOOK-5B manifest | SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`; **47/47** matched initially and finally |
| Core-demo controls | **4/4** actual hashes matched initially and finally |
| Binding design / design review 03 | `6341c730f87c48e6ceb31817388305f8b0003a8eae3742cded6d8f1626a8f08c` / `f158491d9a03bf0082048fd59a4d9d149036190f28140213a2efd352d2c3ef51` |

Actual tools: Forge/Anvil **1.5.0-stable**, commit `1c57854462289b2e71ee7654cd6666217ed86ffd`; `/usr/local/bin/python3` **3.12.6**; `eth_abi` **5.2.0**.

The resumed independent scratch root is:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-05-resumed`

I did **not** rerun the 14,708-case mutation matrix, 288-test Forge suite, 77-helper suite, or full 89/17 Python suites. Those are retained evidence. New work consists of bounded adversarial probes and read-only parsing. The two real cleanup probes used the real public replay/Forge/Runner/OwnedAnvil path on a byte-identical scratch candidate; its runner, test module, and canonical evidence hashes matched the live controlled inputs.

The initial live-tree public probes were shadowed by `current artifact semantic mismatch ForecastValidation`. A normalized comparison found only an `ast` field added to the generated `protocol/out` artifact; executable bytecode, ABI, metadata, and raw metadata were equal. The controlled source hashes still matched. I therefore reran public probes against the isolated byte-identical candidate with its matching artifact set. Separately owned `protocol/script/DeployEthereumSepolia.s.sol` and `protocol/test/testnet/EthereumSepoliaDeployment.t.sol` also appeared after the accepted snapshot; they are not counted as accepted HOOK-6 Forge evidence. These concurrent generated/deployment-tree observations are not candidate findings.

The final retained-evidence audit is `retained-evidence-audit.json`, SHA-256 `18401fe744f6cf07f369255c2ba65d996787c0f03f53abef3112728da8416214`.

## New independent execution

### Real initial and secondary process-table failures: PASS

`real_cleanup_quality_probe.py` waited for actual Anvil readiness, installed the public signal handlers through `main`, forced the mutation-driver timeout, and injected the two process-table faults independently.

| Fault | CLI PID/PGID/session | Anvil PID/PGID/session | Port | Result |
|---|---|---|---:|---|
| Initial descendant snapshot raises | **37739/37739/37739** | **37889/37889/37889** | 52269 | Exact `mutation CLI timed out; owned process group terminated`; CLI, Anvil, groups, sessions, and listener gone |
| First snapshot succeeds, second table call raises | **37894/37894/37894** | **38039/38039/38039** | 52276 | Exactly **2** process-table calls; same exact timeout; every recorded identity and listener gone |

Report: `real-cleanup-quality-probe.json`, SHA-256 `773f027388ccf7f492a00c6c50947901b620469c71e84235bd1c8c01391e2f46`.

### Multiple groups, PID reuse, bystander, and session controls

`process_group_quality_probe.py` used real separately grouped/sessioned children and an unrelated real bystander:

- Normal two-descendant control: CLI **37634**, children **37635/37635** and **37636/37636** (PID/PGID/session); exit 0 and all gone.
- Ordinary timeout: CLI **37640**, children **37641** and **37642**; all gone, but the error was replaced as described in MINOR-05-02.
- Secondary group re-inspection failure: CLI **37664**, children **37665/37666**, bystander **37663**. The failed first group remained alive for targeted test teardown, the second authenticated group received TERM and exited, and the bystander remained alive with no signal. The same MINOR-05-02 `PermissionError` occurred.
- The exact synthetic identity **41001** received one TERM. Changed PID, PGID, session, start time, or executable identity each received no signal. No unauthenticated fallback occurred.

Report SHA-256: `dd27737750502d1ce4b50834c70d6e0b79e989efbd3c8b7a966c12154e8ab6f5`.

### Filesystem symlink, race, replay-path, and root containment: PASS

`filesystem_quality_probe.py` and the public reference probe established:

- Baseline public verification returned exit 0 with `status=success` and `offlineOnly=true` in the isolated candidate.
- Evidence-path, artifact-parent, artifact-file, and log symlinks were rejected.
- Same-file, nested-output, and symlink-alias replay paths were rejected before input overwrite, report creation, or Anvil launch.
- An outside owned-root write target and a `..` containment escape were rejected; no outside file was created.
- A real parent-swap race during public artifact verification triggered and still returned 0 while the external JSON contained poison, proving the retained descriptor read the original artifact.
- Triggered parent-swap races during exclusive creation and atomic replacement left external sentinels and directory entries unchanged; the retained original directories received the intended mode-0600 file/replacement.
- A preexisting mode-0777 replay root containing a binary sentinel exited 1 with `fresh owned 0700 output root required; preexisting root rejected`. Only `sentinel` remained, with bytes and modes unchanged.

Filesystem report SHA-256: `97b9314a178e83acbcd4e362369098eb406abc98be29e7e0f21c314f637ff310`.

### Replay references and log identity: PASS

Both public `verify` and `replay` rejected every case with exit 1 and the exact expected oracle; every fresh root remained absent:

| Mutation | Exact oracle |
|---|---|
| `logs[0].transactionId="tx-999999"` | `log transaction reference mismatch log-0` |
| `logs[0].transactionId="tx-7"` | `log transaction/receipt relationship mismatch log-0` |
| `transactions[12].simulationReadbackId="read-999999"` | `simulation readback reference mismatch tx-12` |
| `transactions[12].simulationReadbackId="read-0"` | `simulation readback transaction/stage mismatch tx-12` |
| Duplicate `logs[0].id` | `log identity/order mismatch` |
| Nonsequential `logs[0].id="log-999999"` | `log identity/order mismatch` |

Public reference/root report SHA-256: `05d510ab8f02a6dff85de829bea238455944b05511069f405f181e3e046cb719`.

### Source additions and exact Reactive exclusion

Independent reconstruction produced **68** bound files: the accepted 47-file union, **21** non-Reactive `protocol/src` sources, Vault-demo fixtures/tooling, and explicit toolchain inputs. Canonical and fresh evidence exactly matched that set and all 68 live hashes. Every one of the 68 bound files failed closed after a scratch byte mutation.

Exactly these five current sources were excluded:

```text
protocol/src/reactive/EnsembleEpochReactive.sol
protocol/src/reactive/EnsembleReactiveAdapter.sol
protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol
protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol
protocol/src/reactive/types/ReactiveKeeperTypes.sol
```

Top-level tooling and nested non-Reactive Solidity additions were rejected with `exact current source hash set mismatch`. A nested Reactive addition was accepted as deliberate HOOK-10 scope separation. A nested Vault-tooling Python addition was also accepted, which is MINOR-05-01.

Source-scope report SHA-256: `04e8a8fbef89cb55899ef9bab186389fcb140e38287bcf9ac8c8b78dd84e0ba5`. Public source-addition report SHA-256: `cc4188c3a7fc071cd44a7c6a85ce5314bc2108170cef7d0e4d6de6b61623fe68`.

## Retained evidence and oracle preservation

Independent parsing, without rerunning the long suites/matrix, confirmed:

- Mutation generated = attempted = executed = passed = **14,708**; failed = skipped = **0**; unique nonempty names and contiguous indices `0..14707`.
- **190** categories; **14,704** pre-owned-chain rejections and **four** post-owned-chain comparisons.
- Every pre-chain row had nonzero verify/replay exits, its expected reason in both errors, no owned chain, and empty cleanup.
- All **12** library-removal cases reached their intended transaction/receipt oracle without identity/order shadowing.
- All **60** established oracle-preservation controls passed: five transaction cases and 55 coordinated simulation-readback cases.
- Every row's identity, category, paths, expectation, reasons, exits, phase, startup flag, cleanup, outcome, and artifact-bundle hash matched the retained pre-repair05 matrix.
- `externalRpcUsed=false`, `scratchCleanup=true`, and `demo/vault/mutations` is absent.
- Retained Forge evidence: **288/288 Success**, 288 unique identities in 38 suites, exact accepted identity order, zero failures/skips/reasons/counterexamples.
- Retained allowlisted helpers **77/77**, coordinator Vault **89/89**, and core **17/17** are `OK`.
- Canonical and fresh evidence each contain 37 stages, 75 transactions/receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments/runtimes, six libraries, nine library edges, 36 negative results, 26 operation-gas records, eight clock actions, and five commands.
- Original/canonical/fresh comparisons have zero unexpected raw and zero normalized differences; all four Forge logs match after duration-only normalization.

The local-only boundary remains intact in source and evidence: RPC URLs are constructed as `http://127.0.0.1:<port>`, child environments use an explicit minimal allowlist, and replay/mutation reports record `externalRpcUsed=false`. Offline verification establishes recorded relationships and internal consistency; fresh owned-chain replay authenticates only the new execution, not a historical listener. Owner marks and local claim/state fixtures remain unauthenticated local inputs.

## MINOR findings

### MINOR-05-01 — Nested Vault-tooling additions escape the exact source binding

**Location:** `tools/vault_demo/local_vault_demo.py:1316-1318`, consumed by `ValidationContext.validate_sources` at lines 2329-2337.

`Runner.source_hashes()` uses three top-level `Path.glob()` calls:

```python
paths.update((ROOT / "tools" / "vault_demo").glob("*.py"))
paths.update((ROOT / "tools" / "vault_demo").glob("*.md"))
paths.update((ROOT / "tools" / "vault_demo").glob("*.txt"))
```

A file such as `tools/vault_demo/quality05/nested_addition.py` is absent from both the expected and recorded sets, so exact-set comparison accepts it. This contradicts the documented Vault-tooling input boundary and specification review 07's unqualified tooling-addition claim.

**Exact reproduction:**

```text
env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-05-resumed/public_source_addition_probe.py
```

Observed in the isolated byte-identical candidate:

```json
{
  "nestedToolingAddition": {"exit": 0, "stderr": ""},
  "topLevelToolingAddition": {"exit": 1, "stderr": "ERROR: exact current source hash set mismatch"},
  "nestedNonReactiveAddition": {"exit": 1, "stderr": "ERROR: exact current source hash set mismatch"},
  "nestedReactiveAddition": {"exit": 0, "stderr": ""},
  "restoredControl": {"exit": 0, "stderr": ""}
}
```

The accepted nested tooling response also contained `status=success` and `offlineOnly=true`. The scratch-only source probe additionally confirmed that all 68 already-bound files still reject mutation.

**Impact and severity:** unreviewed nested Python/Markdown/text tooling can be added without invalidating the evidence binding. No current runtime import of such a nested file or fund/security impact was demonstrated, so this is **MINOR**, not a claimed code-execution path.

**Required repair:** recursively enumerate the intended tooling extensions (for example, `rglob`), add public nested-tooling rejection coverage, retain the exact Reactive exclusion, and regenerate/re-review the affected evidence and manifest bytes.

### MINOR-05-02 — Descendant-held CLI pipes replace the original timeout with PermissionError

**Location:** `tools/vault_demo/local_vault_demo.py:4721-4725`, reached from `_run_mutation_cli` at lines 4752-4754.

After TERM, the CLI can exit while a separately sessioned descendant still holds its inherited stdout/stderr pipes. `process.communicate(timeout=5)` then waits for pipe EOF rather than only CLI exit and raises `TimeoutExpired`. The subsequent `os.killpg(process.pid, SIGKILL)` targets the now-defunct CLI group and on this macOS runtime raises `PermissionError`, which is not caught. The outer `finally` still performs authenticated descendant cleanup, but the intended timeout is replaced.

**Exact minimal reproduction:**

```text
env -u PYTHONPATH PYTHONDONTWRITEBYTECODE=1 /usr/local/bin/python3 \
  /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-quality-review-05-resumed/pipe_timeout_quality_probe.py
```

The real CLI **37694/37694/37694** started one real separate-session child **37695/37695/37695** with inherited pipes. Observed:

```json
{
  "caughtType": "PermissionError",
  "caughtError": "[Errno 1] Operation not permitted",
  "expectedTimeout": "mutation CLI timed out; owned process group terminated",
  "originalTimeoutPreserved": false,
  "cleanupAfterException": {"childGone": true, "cliGone": true}
}
```

Report SHA-256: `1944195ec02afdd68d2d26e3868e451749859e0cf19a52283a7d0451218fc3b7`. The two-descendant ordinary-timeout and secondary-group controls independently reproduced the same error replacement; all owned processes were gone and the bystander was not signaled.

**Impact and severity:** the public error/oracle becomes misleading and violates the original-exception preservation contract. The probes showed complete cleanup, no unauthenticated signal, and no survivor. The real public replay/Anvil initial and secondary process-table paths passed, so this is **MINOR** rather than a demonstrated orphan or external-security issue.

**Required repair:** during timeout cleanup, wait on the CLI process itself (`process.wait`) rather than waiting for descendant-held pipe EOF, then close/reap streams in `finally`; retain authenticated descendant cleanup and exact original-error propagation. Add a real separate-session, inherited-pipe regression. Do not merely swallow `PermissionError` without proving the CLI was reaped.

## Final state and boundaries

- Final controlled hashes: **21/21 manifest07**, **47/47 accepted production**, **4/4 core-demo**, and **68/68 bound sources** matched.
- No live candidate, production, Reactive, monitor, deployment, specification, canonical evidence, or Git state was modified. The sole new repository artifact is this review.
- New probes and copied candidate state are confined to the resumed scratch root. No external RPC, credential/wallet use, signing, testnet/mainnet deployment, broadcast, publication, or submission occurred.
- Approval remains blocked by **MINOR-05-01** and **MINOR-05-02**. Deployment and submission gates remain separate.
