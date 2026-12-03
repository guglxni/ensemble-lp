# Retired frozen-manifest runner

This package is the old 39-stage frozen-manifest Sepolia runner. The live testnet path is [`tools/testnet_live`](../testnet_live/README.md), which drives [`protocol/script/TestnetDemo.s.sol`](../../protocol/script/TestnetDemo.s.sol).

CI runs `python3 -m unittest tools.testnet_live.test_lane`. It does not collect `tools/testnet`. Do not add this package to CI. The retained `demo/vault/artifacts/DirectExitComparatorMath.json` no longer matches the hash this freeze binds, and [design review 05](../../verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-REVIEW-05.md) is FAIL on a schema-version contradiction. The unit tests were left in place as historical source. `protocol/test/testnet/EthereumSepoliaDeployment.t.sol` already disables the one Forge entry that called the frozen deployer, because that deployer hits an unknown cheatcode under Foundry 1.5.0.

The modules, design notes, and `deployments/` evidence stay. The commands further down are the historical interface. They are not the procedure for a new testnet run, and this retirement does not authorize a broadcast.

[Issue #5](https://github.com/guglxni/ensemble-lp/issues/5) asks to remove this package or to regenerate the freeze and obtain a fresh PASS review. This note does neither, so the issue stays open.

# Ethereum Sepolia Python runner

This package implements the Design 06 Python runner boundary for the EnsembleLP
Ethereum Sepolia testnet path.  It is a fail-closed execution tool, not evidence
that a deployment, transaction, fork rehearsal, or public submission occurred.

## Safety boundary

- The proposed example is always non-executable.  Every command requires an
  `ACCEPTED_FOR_EXECUTION` manifest whose exact bytes and hashes match its
  review, source, artifact, signer, role, and lifecycle bindings.
- The only accepted RPC endpoint is the reviewed credential-free HTTPS URL.
  Overrides must match exactly.  URL validation rejects credentials, query or
  fragment components, non-global DNS results, and endpoint substitution.
- State reads use EIP-1898 block-hash identifiers.  A provider that cannot honor
  block-hash pinning fails closed; there is no fallback to `latest`.
- Public evidence rejects private fields and supplied canaries.  Reveal salts and
  raw reveal calldata are confined to an owned, single-link `0600` private file.
- Keystore validation reads public metadata only.  Passwords are transported over
  an inherited protected file descriptor, never argv, environment, or logs.
- A run directory is opened with descriptor-relative, no-follow operations and
  protected by an exclusive `flock`.  Journal transitions are atomic and exact.
- Broadcast requires a separate scoped authorization.  Publication and public
  submission remain forbidden.

No module in this package calls a wallet, Keychain, Forge, Anvil, or a live RPC
endpoint during the unit tests.  External transports and dry-run, fork, signer,
readback, and resume-reconciliation implementations are explicit adapters.

## Commands

Run from the repository root:

```bash
python3 -m tools.testnet.ethereum_sepolia preflight \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /path/to/run --through S25.openEpoch

python3 -m tools.testnet.ethereum_sepolia fork-rehearsal \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /path/to/fresh-fork-run

python3 -m tools.testnet.ethereum_sepolia simulate \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /path/to/run --stage S01.libraryForecast

python3 -m tools.testnet.ethereum_sepolia broadcast \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /path/to/run --stage S01.libraryForecast \
  --authorization /path/to/BROADCAST-AUTHORIZATION.json

python3 -m tools.testnet.ethereum_sepolia verify \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /path/to/run --require-finalized
```

The default constructor supplies the strict JSON-RPC transport only.  Fork
execution, isolated dry-run, encrypted-account signing, post-receipt readback,
and ambiguous-resume reconciliation must be supplied by the caller.  Missing
adapters block the corresponding operation rather than simulating success.

## Evidence and lifecycle controls

- `evidence.py` recomputes source and artifact set roots, simulation bindings,
  fee caps, authorization scope, and receipt-time predicates.
- The S32 observation is exactly 900 seconds.  Reveal, lock, close, and finalize
  predicates are checked against authenticated receipt/readback evidence.
- `plan.py` enforces the fixed 39-stage order, exact calldata, CREATE addresses,
  role nonces, and private reveal construction.
- `rpc.py` independently validates chain ID, blocks, runtime code, transactions,
  receipts, logs, CREATE addresses, and finalized-block inclusion.
- `journal.py` supports crash recovery without automatic re-signing or rebroadcast.
  A completed stage returns a locked no-op result.

Exit codes are `0` PASS, `1` unexpected fail-closed error, `2` blocked or invalid
input, `3` simulation mismatch, `4` receipt/readback failure, and `5` unknown
transaction outcome.  Known parser and validation errors are sanitized so rejected
credentials or secret material are not echoed.

## Offline verification

```bash
python3 -m unittest discover -s tools/testnet -p 'test_*.py' -v
python3 -m compileall -q tools/testnet
```

The tests use synthetic RPC responses, synthetic signer processes, temporary
run directories, and retained artifact bytes.  They do not authorize or prove a
live deployment.  See `verification/HOOK-7-ETHEREUM-SEPOLIA-PYTHON-RUNNER.md`
for the recorded test counts, hashes, and remaining gates.
