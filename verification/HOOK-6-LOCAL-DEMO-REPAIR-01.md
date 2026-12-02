# HOOK-6 local demo repair 01

## Result and scope

Repaired the local demo evidence authenticator and Anvil entry-failure cleanup, with permanent regressions. No production Solidity or existing protocol test was edited. No Git, external network/RPC, credential, testnet, mainnet, publication, or submission action was used.

This is local-demo preparation evidence only. Vault, deposit, exit, testnet, production security approval, publication, and submission remain pending.

## Original bytes and regression-first RED

Before edits, 60 original files (runner, README, and the complete `demo/local/` tree) were copied byte-for-byte with a SHA-256 manifest to:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-local-demo-repair-original-1796059651`

Key original hashes:

| File | SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `524d7df3ba05fe76e0ef612ac8b901dcfd377646560f579c8fb41766866dd0fe` |
| `demo/local/evidence.json` | `751b065c9c813df6c9cded4b4779404fced8c931111612740ef596988b358a84` |

The new focused controls were run against the unmodified runner before implementation:

```sh
python3 tools/demo/test_local_demo.py -v \
  EvidenceRegressionTests.test_allocation_evidence_hash_equal_to_active_set_is_rejected \
  EvidenceRegressionTests.test_altered_decoded_epoch_score_and_final_roster_weight_are_rejected \
  EvidenceRegressionTests.test_altered_plan_and_post_apply_position_liquidity_are_rejected \
  EvidenceRegressionTests.test_missing_collected_removal_annotation_only_is_rejected \
  EvidenceRegressionTests.test_altered_genesis_and_block_hashes_are_rejected \
  AnvilCleanupRegressionTests.test_startup_timeout_terminates_owned_process_group_and_closes_log \
  > /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-local-demo-repair-original-1796059651/RED-exit.log 2>&1
```

Actual result: exit 1; 6 test methods ran with 7 failures. Both genesis and block hash subtests failed open, all four IMPORTANT-1 mutations failed open, and the startup-timeout test left its owned fake child live. The output is preserved in `RED-exit.log`.

## Repairs

- **IMPORTANT-1:** `validate_evidence` now recomputes all 55 decoded stage annotations from raw `eth_call` results and rejects missing, extra, duplicate, unknown, or mismatched annotations. It redecodes the complete request/plan ABI, reconstructs all 10 position annotations and all 9 collected event groups from raw calls/receipts, and cross-binds active-set/allocation hashes across Router, Hook, PolicyRecord, historical reads, and allocation events. Recomputed epoch outcomes and final roster weights must each sum to WAD and match the `EpochScored` event. `replay` invokes this same shared preflight.
- **IMPORTANT-2:** normalized receipts now include `blockHash`. Offline validation checks sequential block numbers, parent links, timestamps, unique transaction membership, transaction indexes, and transaction/receipt block hashes. Fresh replay compares the actual genesis hash/number/parent/timestamp and every actual block hash, parent, number, timestamp, and transaction list.
- **MINOR-1:** every exception during `Anvil.__enter__`, including readiness timeout, now invokes owned process-group termination and log closure before rethrowing. Normal context exit behavior is unchanged.
- Regenerated evidence records explicit genesis and block `parentHash` fields. No evidence JSON was hand-edited; regeneration used the actual runner and owned local Anvil.

Offline `verify` establishes internal consistency and source integrity only. It cannot authenticate an arbitrary uncrossreferenced chain hash; fresh replay is the authenticator for raw chain data.

## Final execution gates

Final combined command from `/Users/aaryanguglani/Projects/ensemble-lp`:

```sh
python3 tools/demo/local_demo.py run && \
python3 tools/demo/local_demo.py verify && \
python3 tools/demo/local_demo.py replay && \
python3 tools/demo/test_local_demo.py -v
```

Actual results:

- `run`: exit 0; chain 31337; 30 receipts; PoolId `0xe411c0a55cbff7a0094ce7058264e2c96c6a77042551a1d7f2141952f6b9925e`; Hook `0x96ae8f9bc52812720F01CB604fF8c6e888C3c040`.
- `verify`: exit 0; 30 receipts and 55 readbacks.
- `replay`: exit 0; 30/30 receipts, 55/55 historical readbacks, 9/9 runtime contracts, 37/37 post-genesis blocks, genesis verified, `externalRpcUsed=false`.
- Regression suite: exit 0; **13 tests passed** in 4.889 seconds, with no skips or errors.
- Evidence contains 55 stage annotations, 9 event groups / 14 collected events, 10 position annotations, 37 blocks plus genesis, 16 successful recorded commands, and 23 matching source hashes.

### Permanent control matrix

| Control | Offline verify | Replay entrypoint | Result |
|---|---|---|---|
| Allocation evidence hash changed to active-set hash | Reject | Reject in shared preflight | FAIL CLOSED |
| Altered decoded epoch score and final roster weight | Reject | Reject in shared preflight | FAIL CLOSED |
| Altered plan and post-apply position liquidity | Reject | Reject in shared preflight | FAIL CLOSED |
| Missing collected removal `ModifyLiquidity` annotation only | Reject | Reject in shared preflight | FAIL CLOSED |
| Altered genesis hash | Reject | Reject in shared preflight | FAIL CLOSED |
| Altered block hash | Reject | Reject in shared preflight | FAIL CLOSED |
| Wrong Hook permission flags | Reject | Not needed | FAIL CLOSED |
| Wrong actual Router runtime library link | Accept internal preflight | Actual fresh replay rejects with `runtime code replay mismatch` | FAIL CLOSED |
| Missing raw removal log and annotation | Accept internal preflight | Actual fresh replay rejects with `replayed receipt mismatch` | FAIL CLOSED |
| Altered raw final-roster readback | Reject | Reject in shared preflight | FAIL CLOSED |
| Benign regenerated evidence | Pass | Actual fresh replay passes | PASS |

The startup-timeout regression launches a real owned fake child in its own process group, forces deterministic readiness timeout, and verifies the process is reaped, the process group is gone, and the log is closed. The normal-exit control makes the same checks. After the final gates, `pgrep -fl anvil || true` produced no output; no Anvil process remained.

## Final hashes

| File | SHA-256 |
|---|---|
| `tools/demo/local_demo.py` | `805e6de457b2fde7cfe2d8d86ed0cecee36fb0eebdcce6b68540a79117137e0a` |
| `tools/demo/test_local_demo.py` | `1a4e6bebf0d4390a1b15d98b8636636d42a48cb34f2737f4040e7e65e8302e17` |
| `tools/demo/README.md` | `cd7e72f26a07927293d9f8da79d314cd9f647010c94f47eb6cde9ed7ba6dd358` |
| `demo/local/evidence.json` | `3054d8527ee5a96f1f4d621c0b6dc5374a592aeeeb5785fce2b387d5b7497f1d` |
| `demo/local/replay-report.json` | `36a90a689c716b6d88c6703a01870047b5e2b35b94039633c0bbc3570be19938` |
| `demo/local/hook-initcode.txt` | `d8cfc922771a78bf8d1643a776ba350f322fc65a56089fb22aa1562033ce2683` |

Final genesis hash: `0xb251c5fe6d47f62468e8e61eacef64d550dd211908a5f1054c74cce4c485e4fa`.
