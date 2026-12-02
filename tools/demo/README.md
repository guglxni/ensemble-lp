# EnsembleLP local Anvil demo

This harness executes the accepted protocol on a real, owned Anvil chain. It uses only Anvil's unlocked public test account addresses. It does not accept or use private keys, credentials, external RPC endpoints, testnets, or mainnet.

## Prerequisites

- Foundry `1.5.0-stable` (`forge`, `anvil`, and `cast`)
- The pinned Solc `0.8.26` already available offline
- Python 3.10+ standard library

Run from the repository/snapshot root:

```sh
python3 tools/demo/local_demo.py run
python3 tools/demo/local_demo.py verify
python3 tools/demo/local_demo.py replay
python3 tools/demo/test_local_demo.py -v
```

`run` chooses a free loopback port, starts and owns an Anvil process group, deploys the five external libraries first, links all references explicitly, mines and deploys the AFTER_SWAP-only hook, and broadcasts the complete lifecycle. It writes:

- `demo/local/evidence.json`: actual transactions, receipts, genesis and block hashes/parent links, events, linked runtime code, historical JSON-RPC calls, decoded state, source hashes, commands, and limitations.
- `demo/local/broadcast/`: the unmodified per-stage Forge `<function>-latest.json` files.
- `demo/local/logs/`: exact command stdout/stderr.
- `demo/local/artifacts/`: the exact 12 captured Forge artifacts used for creation/runtime reconstruction; `evidence.json` records and verifies each artifact's SHA-256.
- `demo/local/hook-initcode.txt`: the actual linked creation bytecode plus constructor arguments used for CREATE2 mining.

`verify` rejects missing, reverted, incomplete, internally inconsistent, or source-mismatched evidence without starting a chain. It deterministically recomputes every decoded stage annotation from its raw `eth_call` result, redecodes the complete allocation request/plan ABI, reconstructs position annotations and every collected event group from raw calls/receipts, cross-checks Router/Hook/PolicyRecord/event allocation hashes, and recomputes the WAD score and roster sums. It also checks genesis/block/receipt hash, parent, number, index, and transaction-membership bindings. The verifier authenticates the exact 12-artifact hash set, requires exactly one same-named runtime per artifact, reconstructs every runtime with explicit library addresses while masking only declared immutables, and compares all recorded addresses, code, sizes, hashes, link counts, and match flags. Each of the five library records is bound to its named stage transaction, receipt address, exact linked creation input, and same-named runtime. Router creation is independently reconstructed from its captured artifact and manager/owner constructor arguments, bound to exactly one core receipt and transaction input, and required to prove the artifact-declared matching nonzero creation and runtime link counts.

Offline `verify` is an internal-consistency and source-integrity check, not an authenticator for an arbitrary uncrossreferenced chain hash. Fresh `replay` is the authenticator for the raw chain data.

`replay` performs the same complete preflight using the `artifacts/` directory adjacent to the selected evidence file, starts a second owned Anvil with the captured genesis timestamp, submits every captured transaction through unlocked accounts, and fails on any transaction-hash, receipt (including `blockHash`), log, genesis, block hash/parent/number, historical readback, or runtime-code mismatch. It writes `demo/local/replay-report.json`. Startup failures, readiness timeouts, normal exits, and replay exceptions all terminate the owned process group and close its log.

The 17-test regression suite includes benign offline/fresh-replay checks, all five earlier repaired fail-open mutation classes through both verification and replay entrypoints, permanent controls for swapped DirectExit library deployment metadata, swapped complete named DirectExit runtime payloads, and falsified Router creation transaction/hash/constructor metadata, the existing wrong-permission/wrong-link/missing-raw-log/raw-readback controls, exit-library evidence completeness, and deterministic live-child startup-timeout/normal-cleanup checks. Replay fixtures copy the captured artifact bundle into scratch so verification and replay authenticate the same immutable inputs. Some replay controls intentionally start a real owned Anvil; no test uses an external endpoint.

The runner has no RPC URL option. Any later testnet reuse requires separate explicit gates and a different credential/broadcast workflow.

## Scope and limitations

Vault deposits and production exits are implemented and tested separately, but are **not simulated by this core-lifecycle demo**. Owner-supplied marks are demo inputs, not oracle evidence. The tokens are publicly mintable local MockERC20 fixtures; the PoolManager, hook, router, scoring, allocation, positions, swaps, occupancy, scoring finalization, removal, reset, and reopen are real pinned-protocol execution. Local execution is not testnet deployment, production security approval, economic performance, publication, or submission evidence.
