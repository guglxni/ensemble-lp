# HOOK-3 implementation recovery receipt

## Status

Recovered worker-interrupted implementation; coordinator-verified local integration candidate. This is not yet independently reviewed or accepted.

The delegated Kimi K3.1 Pro worker (`deleg_b4d19b32`) exited without a terminal result while working on `test_removalMinimumRollsBackAndAllowsExactRetry`. Its last visible trace included a mutation probe and a failing expectation followed by a source restoration patch. No implementation receipt was written. The coordinator therefore treated the tree as partial, preserved it, read the actual files, and reran the real integration suite rather than trusting the worker summary.

## Preserved snapshots

- Initial interrupted snapshot: `/var/folders/6f/k4k6lb_j2_x96s4h1bmhwzc80000gn/T/hook3-interrupted.nnW6ik` (created by the shell's actual TMPDIR; all present files and hashes verified).
- Correct scratch snapshot before formatting: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook3-verified-pre-review.pVOu5h` (seven owned files, SHA-256 verified).
- Worker transcript: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/delegation/live/deleg_b4d19b32/task-0.log`.

The transcript contains implementation/test iterations, but no final cycle-by-cycle receipt survived. This receipt does not invent missing RED/GREEN evidence.

## Actual artifacts

- `protocol/src/EnsembleHook.sol`: mined `AFTER_SWAP`-only `IHooks` implementation, fixed PoolKey/PoolId, actual slot0 epoch opening, deterministic center-position application/removal, and real swap observation event.
- `protocol/src/EnsembleRouter.sol`: one-time hook configuration, typed pending-operation digest, manager-only unlock callback, direct router-owned `modifyLiquidity`, ERC20 sync/transfer/settle and take, exact position and balance reconciliation, atomic allocation callback.
- `protocol/src/libraries/DirectPositionRegistry.sol`: aligned center geometry, deterministic position salt and position-set hash.
- `protocol/src/types/EnsembleTypes.sol`: additive direct-position types/domain.
- `protocol/src/EnsembleEpochController.sol`: minimal `virtual`/`_openEpoch` seam; existing controller behavior retained.
- `protocol/test/integration/V4HarnessBase.t.sol`: real PoolManager, real MockERC20 tokens, CREATE2 hook mining and original test swap router.
- `protocol/test/integration/DirectPositionLifecycle.t.sol`: 20 integration tests.

No native currency, ERC6909 claims, periphery dependency, arbitrary callback dispatch, five-range allocator, occupancy counter, score, vault, deployment or submission is claimed.

## Coordinator verification

From `protocol/` after mechanical `forge fmt` on the seven owned files:

- Focused integration suite before formatting: **20 passed, 0 failed, 0 skipped**.
- Full suite before formatting: exit 0.
- Full suite with identities after recovery: **73 passed, 0 failed, 0 skipped** = 20 integration + 32 lifecycle + 19 forecast + 2 toolchain.
- `forge fmt --check`: pass after formatting.
- `forge lint` on owned production sources: exit 0 with warnings/notes, not warning-free. Warnings include intentional signed tick floor division, checked-by-domain int24 conversion, and sign-gated int128-to-uint256 delta conversions; hashing/naming notes also remain. Quality review must assess them.
- `forge build --sizes --force`: pass; 79 files compiled.
- Runtime sizes: `EnsembleHook` **18,032 B** (6,544 B margin), `EnsembleRouter` **6,545 B**, controller **11,274 B**.
- Exact v4-core and forge-std HEADs and clean dependency status verified before review.

The integration tests execute the real pinned `PoolManager`, real ERC20 transfers/settlement, actual position ownership and real swap hook invocation. They remain local EVM tests, not a chain deployment, economic evidence, production security approval or Hookathon submission.
