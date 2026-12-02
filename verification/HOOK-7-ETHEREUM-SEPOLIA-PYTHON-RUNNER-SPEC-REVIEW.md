---
document: hook-7-ethereum-sepolia-python-runner-spec-review
recorded: 2026-12-02T16:45:46Z
model: Kimi K3.1 Pro only
verdict: FAIL
---

# HOOK-7 Ethereum Sepolia Python runner specification review

## Verdict

**FAIL — 2 CRITICAL, 5 IMPORTANT, 1 MINOR.**

The exact 16 Writer A paths and all 20 receipt hashes match, and the design-06/review-06/freeze bindings recompute correctly. The implementation nevertheless omits mandatory broadcast, receipt, verification, budget, journal, and freshness controls. Synthetic probes reproduced those gaps. In addition, retained artifact bytes changed during review; the final full-suite run is no longer green.

This review authorizes no execution, signing, broadcast, publication, or submission. No live network, wallet/Keychain, real signer, Forge/Anvil, or Git operation was used.

## Findings

### CRITICAL-01 — Broadcast can sign after chain/state drift and without authoritative fork/preflight evidence

**Requirements:** Design 06 §5 preserves the inherited strict RPC and receipt controls. Original design §4.2 requires a fresh read-only revalidation before signing; §7.2 requires broadcast to reject chain, canonical-runtime, nonce, vacancy/occupancy, return/log/state, and predecessor drift; §9.1 requires chain-change and simulation/broadcast mismatch negatives.

**Implementation:** `tools/testnet/ethereum_sepolia.py:381-390` gets a latest block and calls only `validate_simulation` before authorization and signing. The broadcast path does not call `client.chain_id()`, `_check_canonical`, `eth_call`, `estimate_gas`, the dry-run adapter, nonce/balance reads, or Hook/deployment vacancy checks. `_authorization` at lines 348-360 merely hashes whatever JSON objects are stored as `evidence/fork.json` and `evidence/preflight.json`; it does not validate their schemas, status, manifest/source/artifact roots, stage coverage, pinned blocks, or age. `fork_rehearsal` at lines 252-264 likewise accepts any dictionary from the injected backend.

**Reproduced:** A synthetic integration probe first simulated S01, then switched the fake RPC chain ID to `1`. Broadcast made **zero** chain-ID calls, accepted synthetic `{"status":"PASS"}` fork/preflight documents, invoked the synthetic signer once, and reached `READBACK_VERIFIED`.

```text
BROADCAST_WITH_WRONG_CHAIN_AND_UNEXPECTED_LOG READBACK_VERIFIED chainCalls 0 logs 1
SYNTHETIC_FORK_PREFLIGHT_ACCEPTED True
```

The signer must remain blocked until the runner revalidates the current chain and all declared preconditions and semantically validates fresh, manifest-bound final fork and preflight evidence.

### CRITICAL-02 — Unexpected receipt logs and opaque readback data still produce `READBACK_VERIFIED`

**Requirements:** Original design §7.2-§7.3 requires exact return data, canonical event emitter/topic/data/order, state assertions, and every postcondition at receipt and current blocks. Design 06 §5 preserves those rules.

**Implementation:** `ethereum_sepolia.py:412-419` constructs receipt expectations without `simulation["expectedLogs"]`. `rpc.py:355-358` compares canonical logs only when the caller supplies `expected["logs"]`, so the runner never applies that check. The readback result at `ethereum_sepolia.py:427-437` need only be a dictionary, pass timing checks for four special stages, and pass public-secrecy checks. For S01 and most other stages, `{"stateProof":"exact"}` is sufficient; expected return data, pre/post reads, token deltas, positions, and accounting are not compared by the runner.

**Reproduced:** The CRITICAL-01 probe supplied one unexpected log with topic `0xee…ee` and data `0xdead`, plus the opaque readback dictionary above. The stage reached `READBACK_VERIFIED` and retained the unexpected log.

Pass `expectedLogs` into receipt validation and implement authenticated, stage-specific receipt/current-block readback comparison before the verified transition. An adapter's self-declared proof is not itself verification.

### IMPORTANT-03 — `verify --require-finalized` can pass with zero receipts and does not verify deployed runtimes or lifecycle state

**Requirements:** Original design §4.2 requires independent reconstruction of artifacts, creation inputs, linked runtimes, immutables, receipts, logs, readbacks, PoolId, positions, lifecycle, accounting, and finality. §7.3 and the acceptance matrix require every accepted receipt to be finalized.

**Implementation:** `ethereum_sepolia.py:451-480` skips every journal record without a transaction hash and returns PASS even when no stage has a receipt or reaches `FINALIZED`. `_check_canonical` reads only the five canonical dependencies. `artifacts.reconstruct_runtime` is never called by the runner; no deployed EnsembleLP runtime/immutable read is made. The readback adapter is optional, and verification does not revalidate the simulation record or bind its digest to the journal.

**Reproduced:** With all 39 stages still `PENDING`, the synthetic verifier returned:

```text
EMPTY_VERIFY_FINALIZED_PASS PASS 0 True
CODE_READ_COUNT 5 DEPLOYED_RUNTIME_READS 0
```

`--require-finalized` must fail unless the complete required stage/receipt set is present, readback-verified, and finalized. Verification must independently query and validate every required deployed runtime, immutable, event, position, and accounting postcondition.

### IMPORTANT-04 — Final gas/fee revalidation and exact remaining role/authorization budgets are absent

**Requirements:** Original design §7.1 requires rerunning `eth_call` and Forge dry-run with final gas/fee/nonce fields, summing worst-case costs for all remaining transactions, and requiring actual role balances plus the deployer reserve. The opening blockers require sufficient curator ETH for exact lifecycle transactions. §7.4 defines scoped authorization cost caps.

**Implementation:**

- `ethereum_sepolia.py:300-315` performs one `eth_call` before fee construction and invokes the dry-run adapter with the public transaction, which has no gas/fee fields. There is no final-field rerun.
- `evidence.py:279-303` checks gas shape and caps but does not recompute the priority/max-fee formulas or require `maxFee >= pinnedBaseFee + priority`.
- `ethereum_sepolia.py:213-227` calls `require_role_budget(..., remaining_worst_case_wei=0)` and treats any nonzero curator balance as funded. No remaining-cost sum is computed at simulation or broadcast.
- `evidence.py:337-342` checks only that authorization caps do not exceed manifest caps; actual simulation cost is never checked against the authorization caps.

**Reproduced:**

```text
SIMULATION_CALLS [('eth_call', ['data', 'from', 'nonce', 'to', 'value']), ('estimate', ['data', 'from', 'nonce', 'to', 'value']), ('dry_run', ['chainId', 'data', 'from', 'nonce', 'stageId', 'to', 'value'])]
FINAL_GAS_FEE_RERUN False
ZERO_FEE_SIMULATION_ACCEPTED True
ONE_WEI_CURATORS_LIFECYCLE_PREFLIGHT PASS CURATORS_FUNDED_AT_PINNED_BLOCK EXACT_REMAINING_SIMULATION_COST_REQUIRED_BEFORE_BROADCAST
ZERO_AUTHORIZATION_COST_CAPS_ACCEPTED True
```

The one-wei probe used `--through S26.commitA`; both curators had exactly one wei. This does not satisfy the exact lifecycle budget rule.

### IMPORTANT-05 — Journal loading accepts forged terminal state, and resume/missing-hash behavior violates the state machine

**Requirements:** Original design §8.1-§8.2 requires atomic hash-bound transitions, exact transaction identity when known, no duplicate signing, and a `BLOCKED` plus fresh-simulation path when no exact transaction/ambiguous artifact exists and the nonce remains unused. Missing hashes and unknown outcomes must fail with the prescribed outcome handling.

**Implementation:**

- `journal.py:296-313` checks current record shape and compares `previousRecordHash` only with the last stored history string. It never recomputes `_record_hash` over historical records, validates the transition sequence, or requires terminal records to contain simulation/transaction evidence.
- `journal.py:350-364` permits a `SUBMITTED` transition with `transaction_hash=None`.
- `ethereum_sepolia.py:370-376` maps every resume decision other than `RECONCILE_RECEIPT` to `OUTCOME_UNKNOWN`, including the helper's `BLOCKED_FRESH_SIMULATION` decision. `BLOCKED` is terminal in `journal.py:28`, and simulation accepts only `PENDING`, so the specified fresh-simulation path is not implemented.
- A missing signer hash therefore becomes `SUBMITTED` with a null hash and then an RPC input error rather than an immediate unknown-outcome record.

**Reproduced:**

```text
FORGED_FINALIZED_ACCEPTED FINALIZED None
MISSING_HASH_SUBMITTED_ACCEPTED SUBMITTED None
SAFE_RESUME_DECISION BLOCKED_FRESH_SIMULATION
RUNNER_MAPPING any decision other than RECONCILE_RECEIPT -> OUTCOME_UNKNOWN (ethereum_sepolia.py:373-376)
```

The forged record had empty history, zero previous hash, null transaction hash, and null simulation hash; `Journal.load` accepted it and `completed_noop` returned `FINALIZED`.

### IMPORTANT-06 — Manifest expiry/reference freshness and the real freeze record are not enforced by the execution load path

**Requirements:** Original design §3.1 makes a manifest stale after expiry, reference-block freshness failure, or reviewed hash drift. Design 06 §§2 and 6 require the exact real design freeze and externally reviewed root binding.

**Implementation:** `manifest.py:458-507` performs schema and hash checks but no current-time expiry, reference-block freshness, or deadline-order check. `maxPreflightAgeSeconds` and `chain.referenceBlock` are not used by the runner. `verify_design_freeze` exists at lines 539-562 but is never called by `load_manifest`, `validate_manifest`, or any command. Consequently the exact design-review constant is checked for real manifests, but the actual freeze record can be absent without blocking the load path.

**Reproduced:**

```text
EXPIRED_MANIFEST_ACCEPTED True
MISSING_FREEZE_ACCEPTED True
```

The expiry probe changed only `validity.expiresAt` to `2020-01-01T00:00:00Z` and passed schema/cross-field validation. The freeze probe used a temporary root containing all files read by the example validator but no `design-freeze-06.json`; validation passed. Source inspection confirms that enabling file verification adds no freeze-record call.

### IMPORTANT-07 — Current retained artifact drift invalidates the frozen example and the final 70-test run

All 12 files under `demo/vault/artifacts/` changed exact-byte SHA-256 during the review while their ABI and creation/runtime template hashes remained unchanged. The retained records require exact file bytes, so this is a fail-closed acceptance blocker even if only metadata/source-map bytes changed.

Example:

```text
DirectExitComparatorMath expected b122703202a87842f23d07d37c18fa5cfbe23ac1992ceb1db9dbde9cc653a597
DirectExitComparatorMath actual   7ff5cbbb258bc391782b27d138b81e39e7f0b694a54b3c9614788c1985561a55
```

The initial full run passed 70/70 in 2.659 seconds. The final run after detecting drift executed 70 tests in 28.407 seconds and returned **FAILED (failures=1, errors=3)**. The affected tests are:

- `SourceArtifactEvidenceTests.test_current_artifact_snapshot_recomputes_all_five_fields_and_set_root` — ERROR;
- `DesignBindingTests.test_example_cannot_reach_execution_gate` — ERROR;
- `DesignBindingTests.test_example_schema_inventory_and_retained_artifacts_validate` — ERROR;
- `ArtifactTests.test_all_retained_artifact_hashes_and_zero_linked_templates` — FAIL.

Exact focused reproduction:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest \
  tools.testnet.test_ethereum_sepolia_manifest.DesignBindingTests.test_example_schema_inventory_and_retained_artifacts_validate \
  tools.testnet.test_ethereum_sepolia_plan.ArtifactTests.test_all_retained_artifact_hashes_and_zero_linked_templates -v
```

Restore the reviewed retained bytes or issue a new reviewed design/example/freeze binding; do not silently accept regenerated exact bytes.

### MINOR-01 — Real argparse errors bypass sanitized CLI handling and can echo secret-like arguments

`ethereum_sepolia.py:511` calls `build_parser().parse_args(argv)` outside the `try`, and argparse writes to process `sys.stderr`, not the injected sanitized `stderr`. An unknown argument containing a synthetic password is printed verbatim and raises `SystemExit` instead of returning the runner's sanitized error result.

**Reproduced:**

```text
PARSER_SECRET_LEAK 2 True
```

The probe appended `--unexpected synthetic-password` to a preflight argv. Move parsing into the sanitized error boundary and override parser error handling so no raw rejected value is emitted.

## Verified inventory and design bindings

### Writer A exact path set

The receipt's 16 `tools/testnet/` entries exactly equal the 16 Writer A paths in design-06 `source-inventory.json`; there are no missing or additional entries. All 20 receipt-listed source/test/documentation/design hashes match current exact bytes.

| Path | SHA-256 |
|---|---|
| `tools/testnet/README.md` | `b9d033ad29b3a552f0fa33c4a536af13cb3c9d450a73364d78fb1c6b34583ded` |
| `tools/testnet/__init__.py` | `4e9c11e0362fa0fd3955816930282bcad6ad56497c1cb7343bd93b01cbfcff0d` |
| `tools/testnet/artifacts.py` | `c46ded625e9795645081873b03fe0b851e6b23b24f6d77a3778b0e34a30141d1` |
| `tools/testnet/ethereum_sepolia.py` | `3d38277e39628b250dae4821296c64b2bd2170d5ee30d057a4167cfec219a232` |
| `tools/testnet/evidence.py` | `79bb0feafcd25557d33062c44e9973278189a71d0e53c0453400ebadeb856f33` |
| `tools/testnet/journal.py` | `28e8772e655f00332c744c7bd41d8da9d4235b0058dd87b7f8812ffd6ec57fbb` |
| `tools/testnet/keystore.py` | `299a7d49eae044edfb80837341932bd6bd57f51d209e64414f404a983e507311` |
| `tools/testnet/manifest.py` | `ce23924624f4a82d7b66e49bff5a27288a26c57aca8ee0c9d90cc3a15f1e0e0e` |
| `tools/testnet/plan.py` | `d4455f7ed2dbafa705c4393a4054ae36930a4276c5a42d1b20b1dcb3f9817090` |
| `tools/testnet/rpc.py` | `82f494fe033f5b91b5875f05066fea54da1ce758a1c96006cfa411d4bdbbc72d` |
| `tools/testnet/test_ethereum_sepolia_evidence.py` | `c85f58f12ce0342603f021194f4865fe716c81d29c385da8815315b54cb36cc4` |
| `tools/testnet/test_ethereum_sepolia_journal.py` | `62fde579d63a3b02fc1dd037e2ebb6492cb79be7c107ad537457f4db1bac0a44` |
| `tools/testnet/test_ethereum_sepolia_keystore.py` | `208fce15e628ecc5c91fb35081bb7932d0603460e5e146fb65e10943d1a48951` |
| `tools/testnet/test_ethereum_sepolia_manifest.py` | `a7b9e4a875602afeadaca7ac9ba5baae90f07212ae10457884cb734208590ab9` |
| `tools/testnet/test_ethereum_sepolia_plan.py` | `0781461211989d078575e3a36fb2751a958740822e8aad099240475f8b144756` |
| `tools/testnet/test_ethereum_sepolia_rpc.py` | `6c10af1c292034127b4c9da36e800b80c890637ec3659feddb19bf5df69f74bc` |

### Design/review/freeze

Independent recomputation returned:

| Input | Result |
|---|---|
| Design 06 SHA-256 | `cec38d115897b5fb20c99e6d47be9e0955116a4af638fb54aaa0a03098dcb6e3` |
| Design review 06 SHA-256 | `899decb939e1973d968267d8bc7d61eb0a0d8391f1a9a00a5b48f6230817446c` |
| Example 06 SHA-256 | `9cb1a032ee20d9b76217b437c4ed00bd341e4ebd20ea347b69369e6536522568` |
| Freeze record SHA-256 | `9905a9b69fd6476411bb69ad6ac8ec6e1d45fb52fb6406d38d6b407f65d03972` |
| Freeze root | `2325dba672fca82d346430b2bb6a39a8cd78f9a4f3685dc57785f824d9ee6e78` |
| Existing-source root | `c5221bb91291ba1b20ab890c0c9dd998e594dd8e20e46d7d5bd6e91a850310b2` |
| Retained-artifact-set root | `2e549db3a01a6cd476435f437e56807ed5cd8b45f0e74668408a7a808d3f2658` |
| Router ABI resolution SHA-256 | `c4784a4bcc1621557f570ae92a49e925f7ab5a3d3ad2695f98405fd832a47db6` |

The freeze has 279 sorted, unique members; every member hash matched when checked, the canonical member-array root matched, and self/report membership was absent. `load_design_review(..., root)` passed all exact member bindings. Fresh freeze validation returned 9/9 PASS. The two retained static reports are byte-identical and record 707/707 PASS from the pre-implementation design state.

A fresh static design run during this review returned 702/707 with the five expected post-implementation drift checks (`all-21-production`, `all-existing-scripts`, `all-existing-tests`, `import-closure-128-exact`, and `pending-currently-absent`). This is not counted as a runner finding; that validator's retained PASS report describes the pre-writer design state.

## Controls that passed

Subject to the findings above, the following controls were present and exercised by the suite:

- strict Draft 2020-12 status branches, recursive duplicate-key rejection, exact source/artifact roots, ordered writer reviews, and one-way review bindings;
- exact 39-stage graph, 37 public calldata records plus two private reveal hashes, five-field Universal Router encoding, CREATE/CREATE2 predictions, artifact linking, and runtime reconstruction primitive;
- exact 900-second observation arithmetic and reveal/lock/close/finalize timing predicates;
- public/private reveal separation, owned single-link `0600` private input, public canary rejection, and domain-hash-only public reveal projections;
- synthetic protected-FD password transport, forbidden argv/environment rejection, lock-FD non-inheritance, and keystore public-address binding;
- descriptor/no-follow run writes, two-process exclusive lock race, atomic journal writes, and completed-stage no-op with zero signer/RPC calls;
- strict RPC response quantities/data, EIP-1898 read parameters, runtime hash primitive, transaction/receipt identity fields, log identity fields, and finalized-block relation;
- sanitized known application/validation errors. MINOR-01 is the separate raw argparse path.

## Commands and observed results

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/testnet -p 'test_*.py' -v
# Initial: Ran 70 tests in 2.659s — OK
# Final after retained-artifact drift: Ran 70 tests in 28.407s — FAILED (failures=1, errors=3)

PYTHONDONTWRITEBYTECODE=1 python3 \
  verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validate_design06.py \
  --verify-freeze
# PASS, 9/9

PYTHONDONTWRITEBYTECODE=1 python3 \
  verification/testnet-readiness/ethereum-sepolia/router-abi/design-06/validate_design06.py
# Current post-writer design fixture check: FAIL, 702/707; five post-implementation drift checks listed above
```

All targeted negatives used synthetic RPC/signer/readback adapters or temporary directories under the designated scratch root. No repository source was edited and no live operation occurred.

## Appendix A — exact targeted-negative reproduction

Run from `/Users/aaryanguglani/Projects/ensemble-lp`. These probes use only synthetic adapters and temporary directories. The broadcast probe below is the exact control-flow setup used for CRITICAL-01/02; its fake chain ID changes to `1` only after simulation.

### A.1 Wrong-chain broadcast, synthetic evidence, unexpected log, opaque readback

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tools.testnet import ethereum_sepolia as cli, evidence as e, manifest as m
from tools.testnet.test_ethereum_sepolia_evidence import (
    RunnerIntegrationTests, BroadcastAuthorizationTests, retained_artifacts, ROOT, EXAMPLE,
)
case = RunnerIntegrationTests(); case.setUp()
try:
    stage = case.document["stages"][0]
    tx_hash = "0x" + "44" * 32
    block_hash = "0x" + "ab" * 32
    transaction = {
        "hash": tx_hash, "from": stage["from"], "to": None,
        "nonce": "0x3e8", "value": "0x0",
        "input": stage["expectedCalldata"]["data"], "gas": "0x1d4c0",
        "blockHash": block_hash, "blockNumber": "0x64", "transactionIndex": "0x0",
    }
    unexpected_log = {
        "address": stage["from"], "topics": ["0x" + "ee" * 32], "data": "0xdead",
        "blockHash": block_hash, "blockNumber": "0x64", "transactionHash": tx_hash,
        "transactionIndex": "0x0", "logIndex": "0x0", "removed": False,
    }
    receipt = {
        "transactionHash": tx_hash, "transactionIndex": "0x0", "from": stage["from"],
        "to": None, "contractAddress": case.document["deployments"]["ForecastValidation"]["address"],
        "status": "0x1", "blockHash": block_hash, "blockNumber": "0x64",
        "gasUsed": "0x100", "logs": [unexpected_log],
    }
    class FakeRpc:
        def __init__(self): self.chain_calls = 0; self.wrong_chain = False
        def chain_id(self):
            self.chain_calls += 1
            return 1 if self.wrong_chain else 11155111
        def block(self, tag="latest"):
            return {"number": 100, "hash": block_hash, "timestamp": 1700000000,
                    "gasLimit": 200000000, "baseFeePerGas": 8}
        def code(self, address, pinned): return b"\x01"
        def eth_call(self, call, pinned): return b""
        def estimate_gas(self, call, pinned): return 100000
        def max_priority_fee(self): return 2
        def transaction(self, digest): return transaction
        def receipt(self, digest): return receipt
    fake = FakeRpc()
    runner = cli.SepoliaRunner(
        ROOT, EXAMPLE, case.run.path, loaded=case.loaded, artifacts=retained_artifacts(),
        rpc_factory=lambda _endpoint: fake, resolver=lambda _host: ["93.184.216.34"],
        dry_run=lambda **_kwargs: {"returnData": "0x", "logs": [], "preReadCalls": [], "postReadCalls": []},
        signer=lambda **_kwargs: {"transactionHash": tx_hash},
        readback=lambda **_kwargs: {"stateProof": "exact"},
    )
    runner.simulate(stage_id=stage["id"])
    e.write_public_json(case.run, "evidence/fork.json", {"schema": "synthetic.fork.v1", "status": "PASS"})
    e.write_public_json(case.run, "evidence/preflight.json", {"schema": "synthetic.preflight.v1", "status": "PASS"})
    auth = BroadcastAuthorizationTests().record()
    auth["runId"] = case.run.path.name
    auth["notBefore"] = "2026-12-02T01:00:00Z"
    auth["expiresAt"] = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat().replace("+00:00", "Z")
    auth["forkEvidenceSha256"] = m.sha256(m.canonical_json(case.run.read_json("evidence/fork.json")))
    auth["preflightEvidenceSha256"] = m.sha256(m.canonical_json(case.run.read_json("evidence/preflight.json")))
    path = Path(case.temp.name) / "authorization.json"
    path.write_bytes(m.canonical_json(auth)); os.chmod(path, 0o600)
    before = fake.chain_calls; fake.wrong_chain = True
    result = runner.broadcast(stage["id"], authorization_path=path)
    print("BROADCAST_WITH_WRONG_CHAIN_AND_UNEXPECTED_LOG", result["state"],
          "chainCalls", fake.chain_calls - before, "logs", len(result["evidence"]["receipt"]["logs"]))
    print("SYNTHETIC_FORK_PREFLIGHT_ACCEPTED", True)
finally:
    case.tearDown()
PY
```

Expected observed output:

```text
BROADCAST_WITH_WRONG_CHAIN_AND_UNEXPECTED_LOG READBACK_VERIFIED chainCalls 0 logs 1
SYNTHETIC_FORK_PREFLIGHT_ACCEPTED True
```

### A.2 Empty finalized verification

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
from tools.testnet import ethereum_sepolia as cli, rpc as r
from tools.testnet.test_ethereum_sepolia_evidence import RunnerIntegrationTests, retained_artifacts, ROOT, EXAMPLE
case = RunnerIntegrationTests(); case.setUp()
try:
    calls = []
    class FakeRpc:
        def chain_id(self): return 11155111
        def block(self, tag="latest"):
            number = 101 if tag == "finalized" else 100
            return r.validate_block({"number": hex(number),
                "hash": "0x" + ("ef" if number == 101 else "ab") * 32,
                "timestamp": "0x64", "gasLimit": "0x100000", "baseFeePerGas": "0x8"})
        def code(self, address, block_hash): calls.append(address); return b"\x01"
    runner = cli.SepoliaRunner(ROOT, EXAMPLE, case.run.path, loaded=case.loaded,
        artifacts=retained_artifacts(), rpc_factory=lambda _endpoint: FakeRpc(),
        resolver=lambda _host: ["93.184.216.34"])
    report = runner.verify(require_finalized=True)
    print("EMPTY_VERIFY_FINALIZED_PASS", report["status"], report["verifiedReceipts"], report["finalized"])
    print("CODE_READ_COUNT", len(calls), "DEPLOYED_RUNTIME_READS",
          len(set(calls) & {x["address"] for x in case.document["deployments"].values()}))
finally:
    case.tearDown()
PY
```

Expected observed output: `EMPTY_VERIFY_FINALIZED_PASS PASS 0 True`, followed by `CODE_READ_COUNT 5 DEPLOYED_RUNTIME_READS 0`.

### A.3 One-wei lifecycle preflight

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
from tools.testnet.test_ethereum_sepolia_evidence import PreflightIntegrationTests
case = PreflightIntegrationTests(); case.setUp()
try:
    doc = case.document
    balances = {
        doc["signers"]["deployer"]["address"]: 10**18,
        doc["signers"]["curatorA"]["address"]: 1,
        doc["signers"]["curatorB"]["address"]: 1,
    }
    runner, _ = case.runner(balances=balances)
    report = runner.preflight(through="S26.commitA")
    print("ONE_WEI_CURATORS_LIFECYCLE_PREFLIGHT", report["status"], report["lifecycleStatus"], report["budget"])
finally:
    case.tearDown()
PY
```

Expected observed output: `ONE_WEI_CURATORS_LIFECYCLE_PREFLIGHT PASS CURATORS_FUNDED_AT_PINNED_BLOCK EXACT_REMAINING_SIMULATION_COST_REQUIRED_BEFORE_BROADCAST`.

### A.4 Zero fees/caps, expired manifest, missing freeze, forged journal, missing hash, and parser leak

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import copy, io, os, tempfile
from contextlib import redirect_stderr
from pathlib import Path
from tools.testnet import manifest as m, journal as j, ethereum_sepolia as cli, evidence as e
from tools.testnet.test_ethereum_sepolia_evidence import (
    accepted_document, simulation_record, BroadcastAuthorizationTests, NOW,
)
ROOT = Path.cwd()
doc = m.load_json(ROOT / "verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json")
expired = copy.deepcopy(doc); expired["validity"]["expiresAt"] = "2020-01-01T00:00:00Z"
m.validate_manifest(expired, ROOT, allow_example=True, verify_files=False)
print("EXPIRED_MANIFEST_ACCEPTED", True)
with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as td:
    root = Path(td)
    for rel in [m.SCHEMA_PATH, m.INVENTORY_PATH, m.ACCEPTED_PRODUCTION_PATH, m.ROUTER_ABI_PATH]:
        target = root / rel; target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / rel).read_bytes()); os.chmod(target, 0o600)
    m.validate_manifest(doc, root, allow_example=True, verify_files=False)
    print("MISSING_FREEZE_ACCEPTED", not (root / (m.DESIGN_BASE + "/design-freeze-06.json")).exists())
record = simulation_record()
record["gas"].update({"priorityFeePerGas": 0, "maxPriorityFeePerGas": 0,
                      "maxFeePerGas": 0, "worstCaseCostWei": 0})
e.validate_simulation(record, accepted_document(), manifest_sha256="11" * 32,
                      stage_id="S01.libraryForecast", now=NOW, current_block=100)
print("ZERO_FEE_SIMULATION_ACCEPTED", True)
auth_case = BroadcastAuthorizationTests(); auth = auth_case.record()
auth["maxDeployerCostWei"] = "0"; auth["maxCuratorCostWei"] = "0"
auth_case.validate(auth)
print("ZERO_AUTHORIZATION_COST_CAPS_ACCEPTED", True)
with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as td:
    run = j.RunDirectory.create(Path(td) / "run")
    try:
        journal = j.Journal.create(run, run_id="run", manifest_sha256="11" * 32,
                                   stage_ids=["S01.a", "S02.b"])
        journal.document["stages"]["S01.a"]["state"] = "FINALIZED"; journal._write()
        loaded = j.Journal.load(run, manifest_sha256="11" * 32)
        print("FORGED_FINALIZED_ACCEPTED", loaded.completed_noop("S01.a")["state"],
              loaded.record("S01.a")["transactionHash"])
    finally:
        run.close()
with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as td:
    run = j.RunDirectory.create(Path(td) / "run")
    try:
        journal = j.Journal.create(run, run_id="run", manifest_sha256="11" * 32, stage_ids=["S01.a"])
        journal.transition("S01.a", "SIMULATED", simulation_sha256="22" * 32)
        journal.transition("S01.a", "SIGNING", simulation_sha256="22" * 32)
        journal.transition("S01.a", "SUBMITTED", simulation_sha256="22" * 32, transaction_hash=None)
        print("MISSING_HASH_SUBMITTED_ACCEPTED", journal.record("S01.a")["state"],
              journal.record("S01.a")["transactionHash"])
    finally:
        run.close()
err = io.StringIO()
try:
    with redirect_stderr(err):
        cli.main(["preflight", "--manifest", "x", "--run-dir", "/tmp/x",
                  "--unexpected", "synthetic-password"], stderr=io.StringIO())
except SystemExit as exc:
    code = exc.code
print("PARSER_SECRET_LEAK", code, "synthetic-password" in err.getvalue())
PY
```

Expected observed output is exactly the seven `True`/state lines recorded in IMPORTANT-04 through MINOR-01, including `FORGED_FINALIZED_ACCEPTED FINALIZED None`, `MISSING_HASH_SUBMITTED_ACCEPTED SUBMITTED None`, and `PARSER_SECRET_LEAK 2 True`.

### A.5 Final gas/fee rerun trace

```bash
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
from tools.testnet import ethereum_sepolia as cli
from tools.testnet.test_ethereum_sepolia_evidence import RunnerIntegrationTests, retained_artifacts, ROOT, EXAMPLE
case = RunnerIntegrationTests(); case.setUp()
try:
    calls = []
    class FakeRpc:
        def chain_id(self): return 11155111
        def block(self, tag="latest"):
            return {"number": 100, "hash": "0x" + "ab" * 32, "timestamp": 1700000000,
                    "gasLimit": 200000000, "baseFeePerGas": 8}
        def code(self, address, pinned): return b"\x01"
        def eth_call(self, call, pinned): calls.append(("eth_call", sorted(call))); return b""
        def estimate_gas(self, call, pinned): calls.append(("estimate", sorted(call))); return 100000
        def max_priority_fee(self): return 2
    def dry_run(**kwargs):
        calls.append(("dry_run", sorted(kwargs["transaction"])))
        return {"returnData": "0x", "logs": [], "preReadCalls": [], "postReadCalls": []}
    runner = cli.SepoliaRunner(ROOT, EXAMPLE, case.run.path, loaded=case.loaded,
        artifacts=retained_artifacts(), rpc_factory=lambda _endpoint: FakeRpc(),
        resolver=lambda _host: ["93.184.216.34"], dry_run=dry_run)
    runner.simulate(stage_id="S01.libraryForecast")
    print("SIMULATION_CALLS", calls)
    print("FINAL_GAS_FEE_RERUN", any("gasLimit" in keys for _name, keys in calls))
finally:
    case.tearDown()
PY
```

Expected observed output contains one pre-fee `eth_call`, one estimate, one dry-run, no gas/fee keys, and `FINAL_GAS_FEE_RERUN False`.

## Required disposition

Do not proceed to runner quality review or create an execution binding for these bytes. Repair each finding with regression-first tests, restore or formally rebind the retained artifacts, rerun the complete suite to 70/70 with zero skips, and repeat fresh specification review on the new exact hashes. The existing external adapter, real manifest, HOOK-6, fork, live simulation, authorization, receipt/finality, and coordinator acceptance gates remain separate and unpassed.
