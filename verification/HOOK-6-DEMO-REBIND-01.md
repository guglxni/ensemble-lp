# HOOK-6 demo rebind 01 for HOOK-5B

## Scope

Rebound the owned local-Anvil core-lifecycle demo to the HOOK-5B protocol bytes and explicit exit-library link graph. This is local demo evidence only; the demo still does not simulate Vault deposits or exits.

## Behavioral failures and repairs

1. The pre-rebind runner stopped with `core expected 5 receipts, got 7` because Forge auto-deployed `DirectExitExecution` and `DirectExitLegacy` during the core stage.
2. The runner was changed to deploy both libraries in their own named stages and pass all deployed addresses explicitly. `DirectExitLegacy` then exposed its own dependency on `FiveRangeAllocationExecution`; subsequent library deployments now receive every already-deployed library address.
3. Hard-coded three-link Router assertions were replaced with counts derived from the actual creation/runtime artifacts. Offline validation now requires the complete four-library set, their runtime evidence, and matching Router creation/runtime link counts.
4. Added `test_direct_exit_library_evidence_cannot_be_removed`. With only the library-completeness guard deliberately disabled, the focused test failed because `DemoError` was not raised. Restoring the exact runner bytes made the focused test and offline verification pass. Runner SHA-256 was verified after restoration as `b93d158b43d974640d8e3a8cb24cb09498c7fcf29e02782e8f1e3d1d72135701`.

No evidence JSON was hand-edited. Final evidence was regenerated through actual owned Anvil execution after the runner and documentation changes.

## Final verified execution

- **32/32 receipts** replayed successfully.
- **55/55 historical readbacks** matched.
- **39 blocks plus genesis** authenticated, including receipt/block hash and parent linkage.
- **11/11 runtime contracts** matched, including `DirectExitExecution` and `DirectExitLegacy`.
- **14/14 demo regressions** passed, including exit-library evidence removal, prior tamper classes, wrong runtime links, and Anvil cleanup.
- Offline verification passed with current source hashes.
- No external RPC, credentials, testnet, mainnet, publication, or submission action occurred.

## Final identities

- Hook: `0x2C689e43a9Ec380f873E483D9d67b053894C8040`
- PoolId: `0x32c8a3230ae0fe68265ff0a6043c630d4aa08e0ba8fd74b282e1dbbf3aabf826`
- Evidence SHA-256: `7749938c8fdaae6e9dbe1678bebbb6a63ca91f1855a8648ae8aaaf7fd29cda92`
- Replay report SHA-256: `57b3804bc50331690284b9abf9b435c8b3d661a2d80aa7838bd706991f924097`
- Runner SHA-256: `b93d158b43d974640d8e3a8cb24cb09498c7fcf29e02782e8f1e3d1d72135701`
- Regression test SHA-256: `6dd56612f051f4bf51b0663d8c344e2f120c0c30d7d691dd79025f966b45ba3a`

The demo remains a core hook/allocation lifecycle demonstration. Vault/exit integration evidence, production security acceptance, testnet deployment, and submission remain separate gates.
