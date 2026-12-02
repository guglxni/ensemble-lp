# HOOK-6 Vault demo tooling repair receipt 03

## Outcome and acceptance boundary

Repaired all three findings in `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-03.md` (SHA-256 `40df8042d85e6fca9c7a1750c887693e49c521cf4211798e86f3bf8710bd9cf5`). The final fresh canonical run, separate fresh replay, both offline verifications, independent normalized comparison, complete regenerated mutation matrix, adversarial real-Anvil/root/reference probes, Python suites, full Forge suite, formatting, forced offline sizes, frozen production/core hashes, and cleanup gates passed.

Status: **IMPLEMENTED_PENDING_INDEPENDENT_REVIEW**. This is an implementation and execution receipt, not self-acceptance. Fresh independent specification review and then quality/security review remain required.

Manifest 04 was verified before work at SHA-256 `54139a18f8e95301e0e41993cbd19f4edf458335ee243260938fff1c867df895`. Before any edit, the owned tooling and evidence were copied to `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/vault-repair-03-original-20261202T013252989682Z`; all **71** copied files matched their sources by SHA-256. Backup manifest SHA-256: `cf024242d051b3ebc724d1212e8e719ca342055b0544348f28cdeea4dd991830`.

## Public RED controls and repairs

| Finding | Observed RED against unmodified tooling | Implemented repair and final control |
|---|---|---|
| IMPORTANT-01 separate-session Anvil survives timeout | The real public-replay post-readiness forced timeout left recorded Anvil PID/PGID **69579** alive. The test proved the Anvil and CLI groups were distinct. The recorded RED Anvil was explicitly terminated and verified gone. | The CLI now converts TERM/INT/HUP into the normal exception/finally cleanup path. Mutation timeout cleanup snapshots descendants across process groups/sessions, signals the CLI, and then reaps separately grouped descendants only when PID, PGID, session, start time, and executable identity still match the snapshot; it uses TERM/KILL, closes pipes, and waits for the CLI. Final real public-replay regression asserts the actual recorded Anvil PID, PGID, session, and loopback listener are gone. Real normal completion and synthetic child/grandchild no-survivor controls also pass. |
| MINOR-01 rejected-root write and false phase | Public replay into a preexisting 0777 root created `replay-report.json`; a separate freshly created-root/pre-Anvil failure was falsely reported `POST_OWNED_CHAIN`. | Replay retains the actual `Runner`, writes failure reports only after that invocation freshly created and validated the output root, and derives phase from actual Anvil process startup. Reports carry `ownedChainStarted`; the mutation driver consumes that field rather than inferring startup from report existence. The public rejected-root regression proves that only the unchanged sentinel remains, with no evidence, report, or Anvil log. |
| MINOR-02 dangling offline references | Public `verify` returned exit 0 for both `logs[0].transactionId="tx-999999"` and `transactions[12].simulationReadbackId="read-999999"`; both permanent matrix cases were absent. Wrong-existing-reference controls also passed. | Offline validation now requires every log transaction to exist and match its receipt, receipt owner, and raw transaction hash. Every non-null simulation readback must exist and match the transaction's stage, operation, calldata, target, and sender. Both requested dangling mutations are permanent both-entrypoint pre-chain matrix cases with exact expected reasons. |

Two intermediate matrix attempts caught oracle-ordering interactions before final acceptance evidence: the new checks initially masked established transaction reasons, and an overbroad simulation status relationship intercepted intentional coordinated readback mutations. The checks were reordered and narrowed to the required relationships. A retained regression now exercises five established transaction oracles plus all **55** coordinated simulation-readback cases (**60** cases total) through both public entrypoints; it passes. No validator was weakened to hide the final matrix.

## Final commands and actual results

Commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` unless a separate working directory is shown. Every final command exited 0.

```text
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault/evidence.json --fresh-evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-replay/evidence.json
/usr/local/bin/python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault/evidence.json --jobs 64
/usr/local/bin/python3 -m unittest tools.vault_demo.test_local_vault_demo -v
/usr/local/bin/python3 -m unittest discover -s tools/tests -v
/usr/local/bin/python3 -m unittest tools.demo.test_local_demo -v
```

The focused repair suite passed **9/9** before regeneration. The final adversarial run passed **10/10**, adding the 60-case oracle-preservation regression to the real timeout, normal completion, rejected-root, phase, and public-reference probes. Its log is `demo/vault/adversarial-repair-03.log`.

Original and fresh evidence each contain **37 stages, 75 transactions, 75 receipts, 165 ordered logs, 791 readbacks, 84 blocks, 16 deployments, six libraries, nine library edges, 16 runtimes, 36 negative records, 26 operation-gas records, eight clock actions, and five commands**. Replay returned `status=success`, `semanticComparison=true`, `firstDifference=null`, `ownedChainStarted=true`, `externalRpcUsed=false`, and all owned-process cleanup flags true.

A separately written stdlib recursive comparison, without importing the runner, found **zero normalized evidence differences**. There were 4,366 raw differences only in the documented transport/request-ID/process/mode/wall-clock classes. Independent field-only normalization of all four Forge text/JSON logs also found exact equality.

### Complete regenerated mutation matrix

- generated = attempted = executed = passed = **14,708**;
- skipped = **0**, failed = **0**, unique nonempty names = **14,708**;
- categories = **190**, whose counts sum to 14,708;
- contiguous indices `0..14707`;
- **14,704 pre-owned-chain rejections** and **four post-owned-chain comparisons**;
- both new dangling-reference cases rejected by verify and replay before owned-chain startup with their exact expected reasons;
- unchanged and wall-clock-only controls passed both entrypoints;
- all **12** library transaction/receipt removal fixtures reached their intended oracles, with none shadowed by `identity/order mismatch`;
- `externalRpcUsed=false`, `scratchCleanup=true`, and `demo/vault/mutations` absent.

Python results: **85/85 vault-demo tests**, **77/77 helper tests**, and **17/17 core-demo tests**, all `OK` with zero skips.

From `protocol/`:

```text
forge test --json --offline
forge fmt --check
forge build --force --sizes --offline
```

Full Forge JSON contains **288 unique identities in 38 suites, 288 Success**, exact pre-repair identity set/order, zero failures/skips, and zero non-null reasons/counterexamples. Formatting passed. Forced sizes compiled **128 files** with Solc **0.8.26** and the existing warnings. Runtime sizes are Hook **24,318**, Router **24,095**, and Vault **24,064** bytes (margins **258/481/512**). Both offline verifications passed again after the forced rebuild.

Frozen controls matched **47/47 production files** and **4/4 core-demo files**. Final inspection found zero Anvil, Forge, demo-runner, public-replay-driver, or mcporter processes. No temporary test directories remain under `demo/vault`; only `artifacts/` and `logs/` directories remain there.

## Hash receipt

### Owned source and binding inputs

| File | SHA-256 |
|---|---|
| `tools/vault_demo/local_vault_demo.py` | `95bc39d0bdf75eb90121e5687174a7570283f0977e98487153c06400c247e015` |
| `tools/vault_demo/test_local_vault_demo.py` | `c1b9390d54dcafe3590a23f3ab421c5a357ffe03ede72d2d1d12d8404557ef5c` |
| `tools/vault_demo/README.txt` | `220ca8b7f6146e3bf0387e7a3aa23ce38cfed9e9fb79e4f422f03bf3f24d3fb6` |
| `tools/vault_demo/abi_support.py` (unchanged) | `acba6b8dfdb5c0a68f533d7838bb7b9c2b7563198d2efd0028d6eeea1f36c9c6` |
| `protocol/script/VaultDemo.s.sol` (unchanged) | `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae` |
| `protocol/test/fixtures/VaultDemoNegativeAdversaries.sol` (unchanged) | `58e3e058a4ef91dbadaae6f9eafa2106d1851ccd5bca9f7e8b514b49e6f7a8ca` |
| `protocol/test/integration/VaultDemoGas.t.sol` (unchanged) | `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d` |
| `protocol/test/integration/VaultDemoNegative.t.sol` (unchanged) | `590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f` |

### Canonical evidence and gate records

| File | SHA-256 |
|---|---|
| `demo/vault/evidence.json` | `45c2e8c58f7dfb2eb67f1b4d030f1a4082c49d49a2b2c93ed18bc98e88a6ed99` |
| `demo/vault-replay/evidence.json` | `8140ef72e9a609789bc9577bcd7c1b2d646703415255288bdc1d7f1b294ba744` |
| `demo/vault-replay/replay-report.json` | `275d766cb6f891ffd2f47d28132d2d9f2d2680228bb840389c83c835ae5b4dfe` |
| `demo/vault/mutation-report.json` | `efebff4d6533dde71117ee2a2d9284fb0fd2318f5a25b547a1d538dde60a0d2d` |
| `demo/vault/mutation-driver.stdout` | `f19e228e290bfed605ca687d921c7149729e3bea04cc2ae6a73e8e66085ee14b` |
| `demo/vault/mutation-driver.stderr` | `3788563794754290e7537f8cd76db1f1ff6ad0b97b58df40122249352bdb8c6b` |
| `demo/vault/vault-demo-tests.log` | `12ac82b3838035db65739ea4645cd46b66c0b701682b2a9652c4742007286d3e` |
| `demo/vault/python-helpers.log` | `dd3b3de7dc902a0a838cf3d9b050c1b0200ef08fc367d1c1e73208aec3933faf` |
| `demo/vault/core-demo-tests.log` | `a1d9c64816eabd8aa67f3518ce9cd9f77375b1a9c5ba1847dbe3fe078bae30a0` |
| `demo/vault/adversarial-repair-03.log` | `0327135ef773cb779934574f2b5c1c2669e534cbed62f9743bd89d8183c81d0a` |
| `demo/vault/full-forge-final.json` | `6c0d3a068f1b82e7b39fd0857faefd9de17d6e1cb5f4a4ac4f42405ffde75590` |
| `demo/vault/fmt-final.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `demo/vault/forge-sizes-final.log` | `b22e0d926b9b65a84fd473592f6a474f11ac5fe23d50d6a37efa4dc314c05d8e` |
| `demo/vault/final-run.log` | `8035e2baf80eac0c25d4878d1daddbc4ee3d93371c8874c9a0fe187433b143c7` |
| `demo/vault/final-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/final-replay.log` | `d511e179b9a91f3e22f3cc71f8f2c38870a74cd8aaa118a96b79cac2995eb292` |
| `demo/vault/final-fresh-verify.log` | `a878e645a097d1d7dcdd3fdc9acefeacb25314f415e9a493a228178dc67597c8` |
| `demo/vault/production-hashes.json` | `0d0ea1293a63c05c55dba41d51da2eca6fb37151e64cb95c8370c4dd4e53f99a` |
| `demo/vault/core-demo-hashes.json` | `06dfeb32d0ba4fd01ae645fa19d4fdbdb2aa0c0d8c69b468ee077a32682e67ab` |
| `demo/vault/final-verification-summary.json` | `2fdd23ad684557369b71786c0c581d331d10f7d818fa853565e8f699bf14a1f0` |

## Residual risks and open gates

1. Fresh independent specification review and subsequent quality/security review are still required. This receipt does not approve its own repairs.
2. Evidence is local owned-Anvil software evidence only. It is not production security, economic, oracle-authenticity, target-chain gas, testnet/mainnet, deployment, publication, or submission evidence.
3. Offline verification proves recorded relationships and internal consistency. PID, port, readiness, and cleanup fields remain self-asserted historical residue; fresh replay authenticates the new execution, not a past listener.
4. Descendant cleanup uses OS process identity snapshots to avoid intentionally signaling an unrelated reused PID/PGID. The real public-replay regression proves the recorded separate Anvil session/group and listener are gone after a forced post-readiness timeout.

No production or specification edit, Git operation, external RPC, real credential/wallet use, testnet/mainnet action, deployment, publication, or submission occurred.
