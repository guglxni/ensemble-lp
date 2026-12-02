---
document: hook-10-reactive-monitor-repair-03
status: IMPLEMENTED_PENDING_INDEPENDENT_REVIEW
implementation_model: fw-kimi-k31-pro
reviewed_quality_report: verification/HOOK-10-MONITOR-QUALITY-REVIEW.md
live_inputs_used: false
live_monitor_acceptance: UNAVAILABLE_NO_TRUSTED_LIVE_COLLECTION_OR_DEPLOYMENT_AUTHENTICATION
focused_tests: 38
full_tests: 120
full_test_skips: 0
quality_probe_groups: 16
next_gate: fresh_specification_review_then_quality_security_review
---

# HOOK-10 Reactive monitor repair 03

## Status and boundary

Implemented all 5 IMPORTANT and 4 MINOR repair items from the independent quality/security review. This is an implementation receipt, not specification approval, quality/security approval, deployment evidence, or live monitor acceptance.

No live MCP/RPC call, deployment, wallet/Keychain access, signing, broadcast, Git operation, Forge/Anvil command, publication, or submission occurred. All execution used fixtures, local in-process doubles, local subprocess doubles, and scratch outputs. Repository writes were confined to `tools/reactive/**` and this new receipt.

The starting tree already contained partial I4/M2/M4 repairs and 102 passing tests. Those repairs were retained. A scratch-only vulnerable replay reverted those three partial repairs, and the unmodified 16-probe logic reproduced the review exactly: `probe-results.json` SHA-256 `79c19ae7aad076be2870261f6354ed8da9177c23737d2ee23f231ce013420f1c`. The RED log is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair03-all16-red.log`, SHA-256 `02e56a6790c86db5b92e62e4a8e1a6c5f0400a2b4aab0ecae8c4e1d2b1a32260`. The pre-change backup is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair03-tools-reactive-backup`.

## Finding closure

- **I1 closed:** offline aggregation never emits `live OK`. Synthetic inputs remain `synthetic`; any `live` input produces `offline-internal-consistency` plus `LIVE_PROVENANCE_UNAVAILABLE`. `policy.live_acceptance` remains unavailable. A permanent seven-component relabel-and-rehash regression returns exit 3/`UNAVAILABLE`.
- **I2 closed:** live transport and replay share strict MCP metadata/process/attempt validators and JSON-RPC 2.0 envelope/result/error validators. Exact synthetic state, response size, ID 1, process exit, error shape, retry state, and terminal success are checked. Rehashed wrong RPC IDs and nonzero MCP exits return exit 2.
- **I3 closed:** accepting aggregates require independently reviewed origin chain/contract/topic0 and destination callback proxy, in addition to recipient/request key. Replay uses those external expectations rather than deriving them solely from evidence. Missing policy is unavailable; removed or wrong policy fails. CLI and README expose all required inputs.
- **I4 closed:** `finalized > latest` and same-height latest/finalized hash conflicts are `UNAVAILABLE` with `finalized=null`; aggregate acceptance is blocked. Existing receipt/reorg controls remain green.
- **I5 closed:** raw-replayed origin `sourceTimestamp` and destination RPC block `timestamp` support an explicit `--max-callback-delay-seconds` policy. The exact Lasna `5318007` to Ethereum Sepolia `11155111` synthetic relation accepts with a 10-second delay. Missing timestamps/policy is unavailable, timestamp regression/excess is handled, and cross-chain block subtraction remains prohibited.
- **M1 closed:** ordered failed MCP/RPC attempts and terminal success are replayed with all evidence references. MCP busy and RPC 429/503 recovery aggregate successfully, including non-JSON HTTP error bodies.
- **M2 closed:** bounded `parse_int`, integer conversion handling, and recursion handling produce `CanonicalError`; actual CLI oversized-integer and deep-nesting cases exit 2 without traceback.
- **M3 closed:** component bundles use normalized absolute paths and descriptor-contained no-follow reads. Symlinked parents/ancestors/evidence directories/final files and non-regular files fail. Replacement-before-open fails; replacement-after-open cannot change authenticated descriptor bytes.
- **M4 closed:** first, second, and manifest replacement failure injections preserve the prior complete result/summary/manifest bundle and leave no temporary files.

Strict debt, signature, identity, URL, process cleanup, hash-swap, callback, and evidence controls remain green.

## Final execution evidence

Commands were run from `/Users/aaryanguglani/Projects/ensemble-lp` with Python `3.12.6` and bytecode/cache outputs redirected to scratch.

| Gate | Actual result | Log/result SHA-256 |
|---|---|---|
| Focused repair03 unittest | **38 run, 38 passed, 0 skipped**, exit 0 | `4a792824b81767ea5c9f15df8bc18d29eb6adabcc4bd3ea1d98edeaae4d5ad9e` |
| Full unittest discovery | **120 run, 120 passed, 0 skipped**, exit 0 | `70b210c43a9f9c3af2f8a54da3aef539b4fdde001592f00608ff8f5596743115` |
| `compileall -q tools/reactive` | exit 0 | cache redirected to `hook10-repair03-pycache` |
| Original 16-probe logic, vulnerable expectations inverted | **16/16 groups passed**, exit 0 | log `54b57764e6f0255841d90c8b270b6c030283323f4b65c390bf362714f47d86d7` |
| Inverted probe results | 16 groups, no live network | `2a37ac243898132efffc99ecbe3d87e1b35f84b89411e03f5ddbf55d30ad26c7` |

The inverted harness is `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-quality-security-probes-inverted.py`, SHA-256 `0bbc2c007e1175e30de024775ef3b0b2888eb16484d8f4b0d712ec3de35f9a3c`. It preserves all probe groups and controls, changes vulnerable expectations to the repaired contract, supplies the new mandatory reviewed policy, labels local doubles synthetic, and supplies the explicit cross-chain seconds policy. The original harness SHA-256 remains `3830c6955b8ce6c6d1e4bbe20ebd68f03d5af91da4fe04e14b925a1bd72f1d10`.

## Deterministic synthetic reports

Each seven-component report and human summary was generated twice and compared byte-for-byte. No live network was used.

| Case | Verdict/mode | Delay evidence | Report SHA-256 | Summary SHA-256 |
|---|---|---|---|---|
| Same chain `1301 -> 1301` | `OK` / `synthetic` | `delay_blocks=10`, `delay_seconds=null` | `f57b8f3906e49bf522a7f826be40d6dc410ec24e8ca0ae385598dc80887b2181` | `0d6cc1aa84de937ecd066a600d38407ad9ffed2593c1ae6751e7114c7348f1df` |
| Lasna `5318007 -> 11155111` Ethereum Sepolia | `OK` / `synthetic` | `delay_blocks=null`, `delay_seconds=10` | `bfd38ba722ac31e0bea2134aa79281519e2c79a35a069426687075e9478ac0a3` | `6d19a8f5db570c4aaba28be132fe915cc43fb424ef5fe88370e6f0cce020aee3` |

Combined deterministic result: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook10-repair03-deterministic/deterministic-results.json`, SHA-256 `7343080e3fad16e6b51c59c08a808a1590dbd82bc099a41799bc1d68ee66d5fc`.

## Source and test hashes

| File | SHA-256 |
|---|---|
| `tools/reactive/__init__.py` | `802472035bbdcf2a29d8c2bbc4ee3aa368aaf3bac4986bd7cab9bd36a28b9b08` |
| `tools/reactive/__main__.py` | `935a1c1166b0c1ea35a82256345000bf2c73ded718d77773bc27a71ecce28f7d` |
| `tools/reactive/canonical.py` | `21eef5583a2849492b2cb4ab2ece17e7409ca5e957b7f47834db24a983d25a0e` |
| `tools/reactive/cli.py` | `233702a3dd5f25cd450908de03abff1c87eddd9ca699c49e00175d471324b913` |
| `tools/reactive/evidence.py` | `1a7b88448bcb481d93fb837c2f809954b4b653d87994e358d7cbe2b731f9a6e0` |
| `tools/reactive/monitor.py` | `6237c42013531680aa2f9ef2970063a3f8ca95e2ecd846d36bc558ecb1d1ffee` |
| `tools/reactive/report.py` | `98cd848ba6ea61f295dcfe0955f09de665e03d9ea88cb7cd25be65c3bb7597cb` |
| `tools/reactive/transport.py` | `986f54eb13503a29e72e3c3b69f63dc4a94bd1f444cd77e7fcb4bc1d5e70ca17` |
| `tools/reactive/README.md` | `602d08076782422d8b382aaf9df22f3f7c9ce1f43f713f1c3dd49df8bafdf6cd` |
| `tools/reactive/tests/test_canonical_evidence.py` | `b8095467961b7f56627fe64c5babb15bab873fce2c2f32182273a5231a53eea6` |
| `tools/reactive/tests/test_cli_report.py` | `8bb1ea76306c2aa2958d11a82931fe6cf3616931ba35e619e84503b44319c0fe` |
| `tools/reactive/tests/test_monitor.py` | `7775fa216ce7199bc5df324ccf033cd856b49d1ffac8642bcff5936b5541f31a` |
| `tools/reactive/tests/test_monitor_repair.py` | `0f714b01eb8a74f494699a5bffafad9004d4dbbfb4c4e80b22fb10d6309eabdc` |
| `tools/reactive/tests/test_monitor_repair03.py` | `1f1388f1ad8c5b0f674f48eee36c06990a94d2348bbfaba1cf49ec8699a8fa6c` |
| `tools/reactive/tests/test_regressions.py` | `6f14aa737bab1291cee4f9a78927669753b729c7021e4c512925753f6c853480` |
| `tools/reactive/tests/test_transport.py` | `d6311cd83e2a1f86f6cc5a297aef01609bd64effabd7a44923f1403c9e4ea236` |

## Remaining gate

**IMPLEMENTED_PENDING_INDEPENDENT_REVIEW.** A fresh Reactive Solidity/specification review must run first, followed by fresh independent quality/security review. Synthetic `OK` establishes only the repaired harness oracle. Live acceptance remains unavailable until separately trusted live collection and expected-deployment authentication exists and actual RC/subscription/callback/receipt evidence is accepted.
