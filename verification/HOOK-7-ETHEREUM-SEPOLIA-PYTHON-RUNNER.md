# HOOK-7 Ethereum Sepolia Python runner verification

Recorded: 2026-12-02T16:32:38Z
Workspace: `/Users/aaryanguglani/Projects/ensemble-lp`
Interpreter: Python 3.12.6
Design basis: Design 06, review `PASS0`, and the design-06 inventory/freeze binding.

## Result

**Offline Python implementation and synthetic integration: PASS.**
**Live Sepolia execution readiness: BLOCKED / NOT PROVEN.**

The required package entry point, evidence and keystore modules, CLI integration,
and tests are present.  No live network request, Forge/Anvil execution, Git
operation, wallet or Keychain access, real signing, broadcast, publication, or
submission was performed.

## Executed verification

```text
python3 -m unittest discover -s tools/testnet -p 'test_*.py' -v
Ran 70 tests in 2.579s
OK
exit 0

python3 -m compileall -q tools/testnet
exit 0
```

Test counts by module:

| Module | Tests |
| --- | ---: |
| `test_ethereum_sepolia_manifest.py` | 15 |
| `test_ethereum_sepolia_plan.py` | 17 |
| `test_ethereum_sepolia_rpc.py` | 8 |
| `test_ethereum_sepolia_journal.py` | 6 |
| `test_ethereum_sepolia_evidence.py` | 18 |
| `test_ethereum_sepolia_keystore.py` | 6 |
| **Total** | **70** |

The two-process lock-race regression was additionally repeated 10 consecutive
times after the exclusive-create/no-follow fix; all 10 repetitions passed.

## Verified behavior

- Proposed/example manifests are rejected before run creation or RPC access.
- Exact manifest, design-review, source-inventory, artifact, role, signer, and
  deployment bindings are recomputed rather than trusted as declarations.
- Public evidence rejects private fields and reveal canaries without writing.
- Private reveals use an owned, single-link, no-follow `0600` file and public
  projections contain domain hashes rather than salts or raw reveal calldata.
- Keystore metadata validation does not decrypt or return password bytes.
  Synthetic child-process tests verify protected-FD password transport, forbidden
  argv/environment rejection, canary handling, and non-inheritance of lock FDs.
- RPC reads use block-hash pinning.  Chain, block, runtime, transaction, receipt,
  log, CREATE-address, and finalized-block validation fail closed.
- Simulation records bind exact transaction, source/artifact roots, pinned block,
  gas/fees, return data, logs, and expiry.  Dry-run and direct-call mismatches stop
  the stage.
- The S32 receipt relation requires exactly 900 seconds; reveal, lock, close, and
  finalize time predicates are recomputed from receipt/readback evidence.
- Preflight checks role nonces, deployer reserve, curator funding for lifecycle
  prefixes, canonical runtime, and Hook vacancy.  Deployment-only preflight can
  report unfunded curators without claiming lifecycle readiness.
- Synthetic authorized broadcast signs once, validates receipt/readback, and a
  completed retry is a locked no-op.  Verification revalidates receipt, readback,
  and finality before `FINALIZED`.
- CLI validation errors are sanitized; rejected credentialed RPC input and synthetic
  password canaries are not echoed.

## SHA-256 inventory

### Runner source

| File | SHA-256 |
| --- | --- |
| `tools/testnet/__init__.py` | `4e9c11e0362fa0fd3955816930282bcad6ad56497c1cb7343bd93b01cbfcff0d` |
| `tools/testnet/artifacts.py` | `c46ded625e9795645081873b03fe0b851e6b23b24f6d77a3778b0e34a30141d1` |
| `tools/testnet/ethereum_sepolia.py` | `3d38277e39628b250dae4821296c64b2bd2170d5ee30d057a4167cfec219a232` |
| `tools/testnet/evidence.py` | `79bb0feafcd25557d33062c44e9973278189a71d0e53c0453400ebadeb856f33` |
| `tools/testnet/journal.py` | `28e8772e655f00332c744c7bd41d8da9d4235b0058dd87b7f8812ffd6ec57fbb` |
| `tools/testnet/keystore.py` | `299a7d49eae044edfb80837341932bd6bd57f51d209e64414f404a983e507311` |
| `tools/testnet/manifest.py` | `ce23924624f4a82d7b66e49bff5a27288a26c57aca8ee0c9d90cc3a15f1e0e0e` |
| `tools/testnet/plan.py` | `d4455f7ed2dbafa705c4393a4054ae36930a4276c5a42d1b20b1dcb3f9817090` |
| `tools/testnet/rpc.py` | `82f494fe033f5b91b5875f05066fea54da1ce758a1c96006cfa411d4bdbbc72d` |

### Tests and documentation

| File | SHA-256 |
| --- | --- |
| `tools/testnet/test_ethereum_sepolia_evidence.py` | `c85f58f12ce0342603f021194f4865fe716c81d29c385da8815315b54cb36cc4` |
| `tools/testnet/test_ethereum_sepolia_journal.py` | `62fde579d63a3b02fc1dd037e2ebb6492cb79be7c107ad537457f4db1bac0a44` |
| `tools/testnet/test_ethereum_sepolia_keystore.py` | `208fce15e628ecc5c91fb35081bb7932d0603460e5e146fb65e10943d1a48951` |
| `tools/testnet/test_ethereum_sepolia_manifest.py` | `a7b9e4a875602afeadaca7ac9ba5baae90f07212ae10457884cb734208590ab9` |
| `tools/testnet/test_ethereum_sepolia_plan.py` | `0781461211989d078575e3a36fb2751a958740822e8aad099240475f8b144756` |
| `tools/testnet/test_ethereum_sepolia_rpc.py` | `6c10af1c292034127b4c9da36e800b80c890637ec3659feddb19bf5df69f74bc` |
| `tools/testnet/README.md` | `b9d033ad29b3a552f0fa33c4a536af13cb3c9d450a73364d78fb1c6b34583ded` |

### Design binding inputs

| File | SHA-256 |
| --- | --- |
| `verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-06.md` | `cec38d115897b5fb20c99e6d47be9e0955116a4af638fb54aaa0a03098dcb6e3` |
| `verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-REVIEW-06.md` | `899decb939e1973d968267d8bc7d61eb0a0d8391f1a9a00a5b48f6230817446c` |
| `verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/design-freeze-06.json` | `9905a9b69fd6476411bb69ad6ac8ec6e1d45fb52fb6406d38d6b407f65d03972` |
| `verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json` | `9cb1a032ee20d9b76217b437c4ed00bd341e4ebd20ea347b69369e6536522568` |

## Remaining gates

1. Produce and independently review an exact `ACCEPTED_FOR_EXECUTION` manifest;
   the retained proposed example is deliberately non-executable.
2. Complete the requested fresh specification and quality reviews after this
   implementation.  This report is not a substitute for those reviews.
3. Supply and review the real isolated Forge/Anvil dry-run and fork adapters;
   only synthetic adapters were exercised here.
4. Supply and review the encrypted-account signer, post-receipt readback prover,
   and ambiguous-resume reconciler.  No real wallet or Keychain operation ran.
5. With explicit authorization, perform live RPC preflight, exact remaining-cost
   funding checks, fork rehearsal, staged simulation, and receipt/finality proof.
   No live chain state or transaction outcome is claimed.
6. Obtain a separate scoped broadcast authorization before any real signing or
   broadcast.  Publication and public submission remain separate forbidden gates.
7. HOOK-6, Reactive monitor, and Solidity work remain owned by their respective
   agents and are not completed or validated by this Python-runner report.
