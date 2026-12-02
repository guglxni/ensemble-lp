# HOOK-6 Vault demo tooling repair receipt 05

## Outcome and acceptance boundary

Resumed the interrupted repair05 state after MINOR-06-01 had been repaired. The descendant-cleanup implementation remains AST-identical to the interrupted version; no cleanup guard was weakened. The remaining source-set defect was that `Runner.source_hashes()` included every `protocol/src/**/*.sol`, so independently owned Reactive additions invalidated HOOK-6 evidence.

The binding now covers the accepted HOOK-5B/HOOK-6 production and tooling slice: all accepted-47 files, all 21 non-Reactive `protocol/src` sources, the Vault-demo fixtures, and Vault-demo tooling. It excludes exactly `protocol/src/reactive/**`, which is independently hash-frozen/reviewed under HOOK-10 and is not part of the canonical Vault demo. The accepted-47 loop and `ValidationContext.validate_sources()` are unchanged. HOOK-6 does **not** test or authenticate Reactive sources.

Status: **IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**. This is an implementation and execution receipt, not self-acceptance. Fresh independent specification review and then quality/security review remain required.

The pre-edit state was copied to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook6-tooling-repair-05-20261202T101537Z/resume-original`; initial audit SHA-256: `9f01c0e7dcd04820ebe3895ab60c56f428d13d41e3b98740a888f8b1efbdb8f3`. The accepted manifest remained SHA-256 `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`, with **47/47** production and **4/4** core-demo matches initially and finally. The four Vault core fixtures also remained byte-identical.

## RED, repair, and GREEN

The new isolated public-validator regression builds an allowlisted source tree and uses the real `Runner.source_hashes()` plus `ValidationContext.validate_sources()`:

- **RED:** an unrelated Reactive addition raised `exact current source hash set mismatch`. Log SHA-256: `de60d127516955dd8649aaad473620eae90fbb411d82c3e8db12e94a15f3d3a5`.
- **Repair:** filter only the exact `protocol/src/reactive/**` subtree from the recursive production-source addition; retain the accepted manifest union, every non-Reactive source, all tooling, and all explicit fixtures/toolchain inputs. README documents the boundary and non-claim.
- **GREEN:** Reactive addition and an existing Reactive content change do not alter validation; every one of the **68** bound files still fails when mutated, including all accepted-47, non-Reactive, core, and tooling inputs. New non-Reactive Solidity and new Vault-tooling Python files also fail. Log SHA-256: `1e22e6e213d144be3f9b31db9fa15e5133ec991aee3c80618fdca4a16d54bf5a`.
- The focused source-scope, prior source-schema, group-reinspection, and real post-readiness cleanup controls passed **4/4**. Log SHA-256: `732b2c405971a110a9bc1b5017c117ee1e69fea610ad4f753fd1793e77077226`.

During execution WriterA added two more Reactive files. The final binding contains **68** files and zero Reactive entries; all **five** current Reactive source files are excluded. Canonical and fresh offline verification still passed after those additions, providing a live scope-exclusion control without modifying WriterA's tree.

## Final commands and actual results

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a separate working directory is shown. Final acceptance commands exited 0:

```text
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 64
/usr/local/bin/python3 -m unittest tools.vault_demo.test_local_vault_demo -v
/usr/local/bin/python3 -m unittest discover -s tools/tests -v  # allowlisted helper fixture
/usr/local/bin/python3 -m unittest tools.demo.test_local_demo -v
```

The final Vault suite passed **89/89**, helper suite **77/77**, and core-demo suite **17/17**, all `OK` with zero skips. The adversarial/cleanup set passed **14/14**, including real ordinary timeout, initial inspection failure, secondary re-inspection failure, normal completion, synthetic child/grandchild cleanup, source scope, and oracle-preservation controls. Its log SHA-256 is `786ba713087895ae9609156eabf1de2a6f46a9a28ce6cca14650ae628c997618`. The separate current-code PID-reuse control signaled the exact identity once and the reused identity never; report SHA-256 `697d17397ba6595d6cad82352b14324f725c9eead6f60ffff7fe2e3225cd0248`.

Canonical and fresh evidence each contain **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, six libraries, nine library edges, 16 runtimes, 36 negative records, 26 operation-gas records, eight clock actions, and five commands**. Replay returned `status=success`, `semanticComparison=true`, `firstDifference=null`, `ownedChainStarted=true`, `externalRpcUsed=false`, and complete owned-process cleanup. Both final offline verifications returned `status=success`, `offlineOnly=true`.

A separately written stdlib recursive comparison, without importing candidate tooling, compared original/canonical, original/fresh, and canonical/fresh. Raw differences were **4,389 / 4,179 / 4,308**, limited to documented transport/request-ID/process/mode/wall-clock classes and the three owned tooling hash changes. Every pair had **zero unexpected raw differences** and **zero normalized differences**. All four Forge text/JSON logs matched after field-only duration normalization in every pair. Comparison report SHA-256: `fc3af66ceebaeb9c48b8bac476722bf27fd86a94bb9e80c71e42168ed09086a4`.

### Complete regenerated mutation matrix

- generated = attempted = executed = passed = **14,708**;
- skipped = **0**, unique nonempty names = **14,708**, contiguous indices `0..14707`;
- categories = **190**, whose counts sum to 14,708;
- **14,704 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- unchanged and wall-clock-only controls passed both entrypoints;
- all **12** library-removal oracle cases and **60** established oracle-preservation cases passed;
- every row's identity, category, paths, expectation, reason, exits, phase, startup flag, cleanup, and outcome matched the accepted prior matrix;
- `externalRpcUsed=false`, `scratchCleanup=true`, and `demo/vault/mutations` absent.

Independent mutation audit: **PASS**, SHA-256 `403e0395cf6f8e5256848cbcec914e23ec31451f9a91d98ca844c082a0a6bbe1`.

### Accepted non-Reactive Forge gate

The accepted Forge snapshot contains **21 production sources, 37 tests, and two scripts**; every byte matched the corresponding live non-Reactive input, with no unexpected live non-Reactive additions. Snapshot audit SHA-256: `ffae4734fd92731feb30d83933c4e335dd7445f5611ddd0117ab37c00d9a4590`. From that snapshot's `protocol/`:

```text
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

The JSON report contains **288 unique identities in 38 suites, 288 Success**, exact accepted identity set/order, zero failures/skips, and zero non-null reasons/counterexamples. Formatting passed. Forced sizes compiled **128 files** with Solc **0.8.26** and the existing warnings. Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes (margins **258/481/512**). This is explicitly not a Reactive test claim.

## Execution notes and out-of-scope observations

- The first mutation attempt and first forced size build hit the 420-second foreground tool limit. Neither left an owned process running. Both were restarted as tracked background jobs and completed with exit 0. The first 89-test run occurred before the mutation report existed and had only that missing-report error; the final rerun passed 89/89.
- The live repository-wide helper fixture additionally discovers `tools/reactive/README.md`, producing 16 expectation failures. The established allowlisted helper fixture's four inputs were hash-checked against live and passed **77/77**. No helper or Reactive file was edited.
- Live `forge fmt --check` reports diffs only in WriterA's `protocol/src/reactive/**` and `protocol/test/reactive/**`. Those files are outside this repair and were not edited. The accepted non-Reactive snapshot formatting gate passed.

Final cleanup found zero HOOK-6-owned runner, mutation, probe, Anvil, or accepted-snapshot Forge processes. Only `artifacts/` and `logs/` directories remain under `demo/vault`; mutation and temporary test directories are absent.

## Hash receipt

### Owned source and binding inputs

| File | SHA-256 |
|---|---|
| `tools/vault_demo/local_vault_demo.py` | `0e1cd70d861401c5ef661354f0d16d16399d8baae5a03c1658f3944bb0750696` |
| `tools/vault_demo/test_local_vault_demo.py` | `599c549b28c586ddef48545426c7e0d085d3210eb996d4c62da3bf5e625fc937` |
| `tools/vault_demo/README.txt` | `25c0782e298b3c496cda5360f03f8a78ef27bbed9ad53adcc5a768db11e53029` |
| `tools/vault_demo/abi_support.py` (unchanged) | `acba6b8dfdb5c0a68f533d7838bb7b9c2b7563198d2efd0028d6eeea1f36c9c6` |
| `protocol/script/VaultDemo.s.sol` (unchanged) | `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae` |
| `protocol/test/fixtures/VaultDemoNegativeAdversaries.sol` (unchanged) | `58e3e058a4ef91dbadaae6f9eafa2106d1851ccd5bca9f7e8b514b49e6f7a8ca` |
| `protocol/test/integration/VaultDemoGas.t.sol` (unchanged) | `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d` |
| `protocol/test/integration/VaultDemoNegative.t.sol` (unchanged) | `590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f` |
| `verification/HOOK-6-VAULT-DEMO-SPEC-REVIEW-06.md` (unchanged) | `61201d0ce5ff73e1965f0737d5bcc8634709b91ddfe42a21392b17bb8e6ece4a` |

### Canonical evidence and gate records

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `3602b190e6909c498e88b35572f1dbd9c45d5dc4d343f6f484925cf921c06dd5` |
| `demo/vault-replay/evidence.json` | `e74a941a4c04e61bc5e4e57cfc6d788432a9875fc2ff535acae5c6e3d9659ecd` |
| `demo/vault-replay/replay-report.json` | `1724af6b934cf445993f45192aede8ca8e0beaa26c4cf9201f3c316fe375d162` |
| `demo/vault/mutation-report.json` | `660f27da8e9fb24d200dc5f41fea66d26d058a5f1158cd55f6af0d9066fbddaf` |
| `demo/vault/vault-demo-tests.log` | `66cd3dacc12614cfb925246b10635550afb79098abfc03e0b3b43bc89d837287` |
| `demo/vault/python-helpers.log` | `9a4790902fda739eb157998a92c4af3a8686e970f3f05162d2c9398b29252419` |
| `demo/vault/core-demo-tests.log` | `1aa20aea4ed86d956a6728ac5c81526803b46feec7f0c269d9c958af06c963df` |
| `demo/vault/full-forge-final.json` | `0c6971737c3ba86904f10c6f0ea341b1fd632637c43a04064769e9ac36418c96` |
| `demo/vault/forge-sizes-final.log` | `968cbe1733ce2a23c49c8a5c4a5e0c3268b12c8dc6d40f8cc1c8ea5dd777ff03` |
| `demo/vault/production-hashes.json` | `997a8848d13165f6cdcbdb47901856ae38c60a1ab9f7d2e325a2ef897a00b426` |
| `demo/vault/core-demo-hashes.json` | `06dfeb32d0ba4fd01ae645fa19d4fdbdb2aa0c0d8c69b468ee077a32682e67ab` |
| `demo/vault/final-verification-summary.json` | `2152dc4f03e0f05c9cfb84387f1dffe48c9187661c23b95876e25a7fcca708f5` |
| Source-scope final audit (scratch) | `0c02f77124d2230308a857053865437756796debc6ac214000dac1e773b184be` |

## Residual risks and open gates

1. Fresh independent specification review and subsequent quality/security review are still required. This receipt does not approve its own repair.
2. Evidence is local owned-Anvil software evidence only. It is not production security, economic, oracle-authenticity, target-chain gas, testnet/mainnet, deployment, publication, submission, or Reactive acceptance evidence.
3. Offline verification proves recorded relationships and internal consistency. Fresh replay authenticates the new execution, not a historical listener.
4. Reactive source exclusion is deliberate scope separation, not a hash or test waiver for HOOK-10. Reactive remains independently owned, hash-frozen/reviewed, and outside this receipt's green claims.

No production or specification edit, Git operation, external RPC, real credential/wallet use, testnet/mainnet action, deployment, publication, or submission occurred. Canonical evidence and hashes were regenerated through the real runner; no evidence hash was manually patched.
