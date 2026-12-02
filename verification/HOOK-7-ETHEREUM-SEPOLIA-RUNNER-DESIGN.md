---
document: hook-7-ethereum-sepolia-runner-design
date: 2026-12-02
status: proposed freeze for coordinator review; design only; no execution
model: Kimi K3.1 Pro only
---

# HOOK-7 Ethereum Sepolia runner and disjoint implementation design

## 0. Decision, evidence boundary, and current blockers

Ethereum Sepolia is the **first execution target** because the proposed deployer had **2.5 ETH** at the readiness capture. Unichain Sepolia and Base Sepolia remain later, independent chain-local lanes. They are not event mandates, and no address, salt, PoolId, token, Vault, inventory, receipt, or evidence is shared with them.

This is an implementation design, not a deployment report. No Forge/Anvil execution, Git operation, wallet unlock, Keychain access, signing, broadcast, external transaction, explorer submission, publication, or hackathon submission is authorized or performed by this document.

Current hard blockers are preserved:

1. `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md` is **FAIL / NOT APPROVED**. No final integrated HOOK-6 acceptance artifact was present when this design was written. Every live-target command must fail closed until a final integrated acceptance binds the exact accepted production bytes.
2. The deployer balance is a historical observation at block `12,252,941`, not a future funding guarantee. Curator A and Curator B each had **0 ETH** at that block. Deployment-only preflight may report this as a later lifecycle blocker; any command whose requested stage includes a curator commit or reveal must refuse until both curators have sufficient actual ETH for their exact transactions and reserve.
3. No new EnsembleLP contract, token, Hook, Vault, pool, position, or lifecycle receipt exists by virtue of this design. Every predicted address below is a future planning value, never a deployed fact.
4. No Reactive callback keeper, callback adapter, sponsor integration, SDK, LP API, oracle, bridge, or PositionManager is in the critical path. Manual close/finalize is the only close path.

### 0.1 Proposed role freeze, not deployed fact

| Role | Proposed address or value | Boundary |
|---|---|---|
| Deployer | `0x503906a0743D146cb0202b7De09e1218bd05285d` | Existing encrypted Foundry account `ensemblelp-testnet-deployer`; funding observed, future balance must be rechecked. |
| Immutable Router/Hook owner | Same as deployer | Explicit proposed default for coordinator review. Funding alone did not select this role. |
| Curator A | `0x3d13824c1397C10cCC3aebb397eFDeB1AD47d3fC` | First roster entry; existing account `ensemblelp-testnet-curator-a`; currently unfunded in the readiness capture. |
| Curator B | `0xD20a1fb04096931c92d063BDa2FeCB03c92CEf1F` | Second roster entry; existing account `ensemblelp-testnet-curator-b`; currently unfunded in the readiness capture. |
| Initial weights | `[500000000000000000, 500000000000000000]` | Equal WAD weights in the same A then B order. |
| Swapper, depositor, share owner, exit recipient | Deployer | Minimizes signers and does not grant any new protocol authority. |
| Pool | Fee `3000`, tick spacing `60`, opening tick `-120` | `sqrtPriceX96 = 78754240422856966435523493930` (`0xfe77fb17f2034a884ca7802a`). |

Changing any role, order, weight, address, nonce, linked byte, constructor argument, or pool input requires a new manifest revision and fresh reviews. A Hook input change also requires a fresh mine.

## 1. Binding topology and proposed target scenario

### 1.1 Canonical Ethereum Sepolia dependencies

The manifest must contain exactly chain ID `11155111` and the following proposed canonical freeze. The SHA-256 values are hashes of raw runtime bytes observed in `HOOK-7-ETHEREUM-SEPOLIA-READINESS.md`; they are not explorer/source-authenticity claims. Execution re-reads the official listing and runtime code at a fresh block and refuses any drift.

| Contract | Address | Observed runtime SHA-256 |
|---|---|---|
| PoolManager | `0xE03A1074c86CFeDd5C142C4F04F1a1536e203543` | `3696cbfe46ea47cba6b21efda7ef3e5340cb45327923bfc029ef63c6652197b5` |
| StateView | `0xe1dd9c3fa50edb962e442f60dfbc432e24537e4c` | `305e8bff2295466d069738f5d9932ece9788e3fe456e82e2aa585cf29d62f5db` |
| Current unversioned Universal Router | `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b` | `eb3c56c399548364f753d0e8a363dcdbc626127e3000fdc589e93d31f1513786` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | `6d20e2ac68e651c195d261e36a41022a5f1572f653e57d8cd2ee6af4f4971c82` |
| CREATE2 Deployer Proxy | `0x4e59b44847b379578588920cA78FbF26c0B4956C` | `e0af82ad2e5188285db8ba0b2ae054d13f0fd4fe325c48c7f2dace48454404b9` |

Do not substitute Universal Router 2.1.1 or 2.1.2. Do not deploy a local PoolManager. Do not deploy or use PositionManager for EnsembleLP positions. Do not deploy `LocalSwapRouter`, `LocalVaultStateReader`, or `LocalVaultClaimSource`. Use StateView for offchain reads and the already linked StateLibrary path onchain.

### 1.2 Explicit libraries and linkage

Deploy one named transaction per library in this exact order:

1. `ForecastValidation`
2. `FiveRangeAllocationExecution`
3. `DirectExitExecution`
4. `DirectExitLegacy` linked to the already deployed `FiveRangeAllocationExecution`
5. `DirectExitEvidenceLib`
6. `DirectExitComparatorMath`

The current artifact graph has nine consumer/library edges: Router 10 links, Scoring 2, Hook 2, Vault 3, plus the DirectExitLegacy dependency. These counts are expectations to recompute from the frozen artifacts, not permanent constants. Every later Forge invocation receives explicit `--libraries` mappings. An extra or auto-deployed library transaction fails the stage.

### 1.3 New contracts and fixed pool

1. Deploy two existing Solmate `MockERC20` fixtures, with no new token implementation:
   - TokenA: name `Sepolia Ensemble Alpha`, symbol `seALPHA`, decimals `18`.
   - TokenB: name `Sepolia Ensemble Beta`, symbol `seBETA`, decimals `18`.
   - Both are publicly mintable, disposable, testnet-only assets with no production/value-bearing claim.
   - Sort their predicted or actual addresses numerically into `currency0 < currency1`; never assume TokenA is currency0.
2. Deploy `EnsembleRouter(manager_, owner_)` with canonical PoolManager and the proposed owner.
3. Deploy canonical `EnsembleScoring()` with explicit ForecastValidation links. No mock or ABI-compatible replacement is permitted.
4. Construct the exact linked Hook initcode for `EnsembleHook(manager, router, scoring, currency0, currency1, 3000, 60, owner, [curatorA, curatorB], [500000000000000000, 500000000000000000])`, mine a fresh salt against the CREATE2 proxy, and deploy only when `uint160(predicted) & 0x3fff == 0x40`. Every other permission and return-delta bit must be zero. Initial execution requires empty code at the prediction.
5. Call `Router.setHook(hook)` from the owner and read back all identities.
6. Deploy `EnsembleVault(router_, hook_, 18)`, then call `Router.setVault(vault)` from the owner.
7. While IDLE, call `Hook.initializePool(78754240422856966435523493930)`. Require the exact PoolKey, recomputed PoolId, initialized slot0, and opening tick `-120`.

Before any broadcast, the runner predicts every ordinary CREATE address from `(deployer, frozen nonce)` using the canonical RLP/Keccak rule. It then predicts the CREATE2 Hook from `(proxy, salt, keccak256(linkedInitcode))`. This makes TokenA/B, Router, Scoring, Hook, Vault, PoolId, and the complete deployment calldata reviewable before signing. A nonce used by an unknown transaction invalidates the plan rather than shifting addresses silently.

### 1.4 Proposed lifecycle freeze: one K5 epoch

The target scenario identifier is `k5-two-curator-partial-full-v1`. It is target-chain acceptance evidence, not a claim to reproduce every local K0/K1/K5 scenario. HOOK-6 local acceptance remains a separate prerequisite.

- Mint `1000000000000000000000000` atoms of each disposable token to the deployer.
- Use exact, finite approvals: each token to Vault for the deposit amount; each token to Permit2 for one swap amount; each Permit2 token/spender allowance to the current Universal Router for the same amount and a frozen expiration. No `type(uint256).max` approval.
- Deposit `10000000000000000000000` atoms of each token into Vault using the manifest's exact nonzero `depositMinShares` frozen from the proposal rehearsal. The deployer receives the actual and synthetic opening shares proved by the accepted accounting path; live actual mint must equal the exact stage simulation.
- Open epoch 1 with `tickSpacing=60`, `centralHalfWidth=120`, `passiveAnchorWad=0`, and `tickSecondsPackingSafety=1`.
- Proposed durations are commit `600` seconds, reveal `600` seconds, observation `900` seconds, and callback grace `120` seconds. The coordinator freezes exact `activationDeadline` and `fixedCloseCap` timestamps against a fresh reference block. The actual opening must satisfy `commitDeadline < revealDeadline < activationDeadline <= fixedCloseCap`, with enough time for the final apply transaction.
- Curator A reveals `[100000000000000000, 200000000000000000, 400000000000000000, 200000000000000000, 100000000000000000]`.
- Curator B reveals `[100000000000000000, 100000000000000000, 200000000000000000, 250000000000000000, 350000000000000000]`.
- Both vectors sum to WAD. The equal-weight aggregate is `[100000000000000000, 150000000000000000, 300000000000000000, 225000000000000000, 225000000000000000]`.
- Apply the canonical five-range allocation from actual Router balances, zero reserves, the locked policy, and an explicitly unauthenticated owner mark. The proposed mark source identity is `0xa4b0f687fc6711aff2671b4e24491a15058bcc47d2a75ac4f31c6ecbea9b03d8` (`keccak256("ethereum-sepolia-owner-marks-v1")`). Marks are test inputs, never oracle evidence.
- Execute one exact-input `token0 -> token1` swap and one exact-input `token1 -> token0` swap through the current Universal Router, each with input `100000000000000000000` atoms, frozen minimum outputs and deadlines, and empty hookData.
- Partially exit with `burn = floor(totalSupply / 4)`, all five current position rows, the manifest's frozen minimum token outputs checked against an independent exact residual calculation, `updateComparator=false`, and zero comparator mark. Require positive attributable fees on both token legs, exact residual rows, and no observation reset.
- At or after `observationEndsAt`, call `requestClose`; after the grace period, call `finalizeManual`. Require complete half-open occupancy, canonical Scoring, both valid curator score records, and the domain-bound EpochScored transition.
- Remove the **residual** five rows through `removeFiveRangeAllocation`, not the original pre-partial rows, using the manifest's frozen removal minimums checked against exact residual coreTaken. Require zero remaining Router-owned liquidity.
- Fully exit all remaining shares with `inventoryKind=NONE`, empty positions and claims/obligations, the manifest's frozen cash minimums checked against the exact residual, and `updateComparator=false`. Require zero share supply and no omitted supported asset or residual.

No live negative transaction is broadcast. Reverts, wrong-role calls, min-out failures, malformed plans, and other adversarial cases belong only in unit tests and the owned fork.

### 1.5 Universal Router encoding freeze

The runner and script must share one explicitly reviewed encoding. The proposed current-source encoding is:

- `execute(bytes,bytes[],uint256)`;
- one command byte `V4_SWAP = 0x10`;
- action bytes `SWAP_EXACT_IN_SINGLE = 0x06`, `SETTLE_ALL = 0x0c`, `TAKE_ALL = 0x0f`, concatenated as `0x060c0f`;
- one V4 input containing `abi.encode(actions, params)`;
- `SETTLE_ALL` parameters `(inputCurrency, amountIn)` and `TAKE_ALL` parameters `(outputCurrency, amountOutMinimum)`;
- empty hookData and zero native value.

Current upstream `IV4Router.ExactInputSingleParams` also contains `uint256 minHopPriceX36` between `amountOutMinimum` and `hookData`. The coordinator must bind the exact ABI tuple and both Universal Router and v4-periphery source commits for the **deployed router runtime**, including whether that field is present and its reviewed value. The proposed current-source tuple is:

```text
((address,address,uint24,int24,address),bool,uint128,uint128,uint256,bytes)
```

with `minHopPriceX36 = 0`. This is a proposed encoding freeze, not proof that upstream source authenticates the deployed runtime. Final fork simulation and live read-only simulation are mandatory; a selector, tuple, action, or runtime mismatch blocks execution and requires a reviewed manifest revision. No SDK or hosted transaction builder is used.

## 2. Disjoint ownership and execution locks

All implementation and review agents use **Kimi K3.1 Pro only**. The coordinator must pin and read back delegation metadata. A wrong-model result is non-evidence.

### 2.1 Coordinator-owned shared contract and acceptance

Only the coordinator writes:

- `verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json`
- `verification/HOOK-7-ETHEREUM-SEPOLIA-BROADCAST-AUTHORIZATION.json`
- `verification/HOOK-7-ETHEREUM-SEPOLIA-ACCEPTANCE.md`
- final sanitized public evidence under `demo/ethereum-sepolia/<run-id>/`

The coordinator owns the stage list, manifest revision, exact role freeze, source/artifact hashes, review binding, broadcast authorization, integration rerun, and final acceptance. Writers never edit the manifest to make their implementation pass.

### 2.2 Writer A: Python runner and unit tests

Writer A exclusively creates:

```text
tools/testnet/__init__.py
tools/testnet/README.md
tools/testnet/ethereum_sepolia.py
tools/testnet/manifest.py
tools/testnet/artifacts.py
tools/testnet/rpc.py
tools/testnet/plan.py
tools/testnet/keystore.py
tools/testnet/journal.py
tools/testnet/evidence.py
tools/testnet/test_ethereum_sepolia_manifest.py
tools/testnet/test_ethereum_sepolia_plan.py
tools/testnet/test_ethereum_sepolia_rpc.py
tools/testnet/test_ethereum_sepolia_keystore.py
tools/testnet/test_ethereum_sepolia_journal.py
tools/testnet/test_ethereum_sepolia_evidence.py
```

A may read but not edit `tools/vault_demo/abi_support.py`; reuse that small ABI adapter by import and bind its hash. Do not import the local-only `local_vault_demo.py` as an execution backend. A may independently reimplement linking, CREATE prediction, and runtime reconstruction in `artifacts.py` with differential fixtures. No dependency/config file edit is permitted.

A owns no Solidity file and does not run Forge/Anvil while the HOOK-6 specification reviewer holds that execution lock. Python unit tests must use synthetic RPC/subprocess doubles and synthetic secret canaries only; no real wallet, Keychain, external RPC, Forge, or Anvil is needed.

### 2.3 Writer B: new Solidity scripts and isolated tests

Writer B exclusively creates:

```text
protocol/script/DeployEthereumSepolia.s.sol
protocol/script/VerifyEthereumSepolia.s.sol
protocol/test/testnet/EthereumSepoliaDeployment.t.sol
protocol/test/testnet/EthereumSepoliaForkLifecycle.t.sol
protocol/test/testnet/EthereumSepoliaNegative.t.sol
```

B may read existing production sources, pinned dependencies, artifacts, and the manifest. B must not edit `protocol/src/**`, existing scripts/tests, `foundry.toml`, remappings, dependency locks, `VaultDemo.s.sol`, or any local demo file. No new production contract, mock scoring module, PoolManager, PositionManager, callback adapter, or arbitrary `(target, data, value)` dispatcher is permitted.

The HOOK-6 specification reviewer retains the Forge/Anvil execution lock until the coordinator explicitly releases it. Thereafter Forge builds, fork rehearsals, evidence generation, and mutation runs are serialized by the coordinator. Disjoint source paths do not permit concurrent writes to `protocol/out`, `cache`, or `broadcast`.

### 2.4 Independent review outputs

Fresh read-only reviewers write only:

```text
verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-SPEC-REVIEW.md
verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-QUALITY-REVIEW.md
verification/HOOK-7-ETHEREUM-SEPOLIA-SOLIDITY-SPEC-REVIEW.md
verification/HOOK-7-ETHEREUM-SEPOLIA-SOLIDITY-QUALITY-REVIEW.md
```

Specification review precedes quality/security review for each writer. Implementer self-review is not acceptance. Any repair changes hashes and requires affected reviews and evidence to be regenerated.

## 3. Shared manifest and schema

### 3.1 File identity and canonical values

The sole shared input is `verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json`, schema `ensemblelp.ethereum-sepolia.manifest.v1`.

- JSON is UTF-8 with recursively unique keys. Unknown keys, floats, booleans used as integers, malformed addresses, odd-length hex, duplicate stage/artifact/deployment names, and noncanonical ABI values are errors.
- Addresses must be 20-byte hex and match the exact proposed role/canonical strings byte-for-byte. Mixed-case addresses must pass EIP-55 validation; an all-lowercase canonical value is accepted only when it exactly equals the readiness freeze. EVM encoding uses parsed address bytes, but the runner never repairs malformed input by lowercasing or checksumming it into acceptance.
- Token amounts, fees, gas, weights, and other large integers use decimal strings. Chain IDs, block numbers, timestamps, and small enum-like integers use JSON integers.
- `manifestSha256` always means SHA-256 of the exact manifest file bytes. It is stored in journals, simulations, reviews, and authorization, not inside the manifest itself.
- `status=PROPOSED_FREEZE` permits only non-authoritative proposal diagnostics after HOOK-6 acceptance. `status=ACCEPTED_FOR_EXECUTION` is required for a passing live preflight, final fork rehearsal, simulation, or broadcast.
- A manifest is stale when its file hash differs from the reviewed/authorized hash, `expiresAt` has passed, the reference block is outside the allowed freshness window, any source/artifact/review hash differs, or any stage dependency no longer matches chain state.
- The runner hardcodes chain `11155111`, canonical addresses, proposed role addresses/order/weights, schema, and stage operation allowlist as defense in depth. A manifest cannot redirect execution to mainnet, another chain, another router, or another owner.

### 3.2 Normative JSON Schema

The following schema defines the exact shared shape. Cross-field and chain-state rules in §3.3 are equally normative.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "schema", "manifestId", "revision", "status", "createdAt", "validity",
    "chain", "signers", "roles", "toolchain", "sources", "artifacts",
    "libraries", "tokens", "pool", "hook", "deployments", "universalRouter",
    "lifecycle", "policies", "stages", "reviews", "broadcastAuthorizationPath",
    "limitations"
  ],
  "$defs": {
    "address": {"type": "string", "pattern": "^0x[0-9a-fA-F]{40}$"},
    "bytes32": {"type": "string", "pattern": "^0x[0-9a-fA-F]{64}$"},
    "sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
    "hex": {"type": "string", "pattern": "^0x(?:[0-9a-fA-F]{2})*$"},
    "uint": {"type": "string", "pattern": "^(0|[1-9][0-9]*)$"},
    "path": {"type": "string", "pattern": "^(?!/)(?!.*(?:^|/)\\.\\.(?:/|$)).+$"},
    "rfc3339": {"type": "string", "format": "date-time"},
    "review": {
      "type": "object", "additionalProperties": false,
      "required": ["path", "sha256"],
      "properties": {"path": {"$ref": "#/$defs/path"}, "sha256": {"$ref": "#/$defs/sha256"}}
    },
    "canonicalContract": {
      "type": "object", "additionalProperties": false,
      "required": ["address", "runtimeSha256", "runtimeKeccak256"],
      "properties": {
        "address": {"$ref": "#/$defs/address"},
        "runtimeSha256": {"$ref": "#/$defs/sha256"},
        "runtimeKeccak256": {"$ref": "#/$defs/bytes32"}
      }
    },
    "signer": {
      "type": "object", "additionalProperties": false,
      "required": ["address", "foundryAccount", "keystore", "keychainService", "keychainAccount", "startNonce"],
      "properties": {
        "address": {"$ref": "#/$defs/address"},
        "foundryAccount": {"type": "string", "minLength": 1},
        "keystore": {"type": "string", "minLength": 1},
        "keychainService": {"type": "string", "minLength": 1},
        "keychainAccount": {"type": "string", "minLength": 1},
        "startNonce": {"$ref": "#/$defs/uint"}
      }
    },
    "artifact": {
      "type": "object", "additionalProperties": false,
      "required": ["path", "sha256", "abiSha256", "creationTemplateSha256", "runtimeTemplateSha256"],
      "properties": {
        "path": {"$ref": "#/$defs/path"},
        "sha256": {"$ref": "#/$defs/sha256"},
        "abiSha256": {"$ref": "#/$defs/sha256"},
        "creationTemplateSha256": {"$ref": "#/$defs/sha256"},
        "runtimeTemplateSha256": {"$ref": "#/$defs/sha256"}
      }
    },
    "deployment": {
      "type": "object", "additionalProperties": false,
      "required": ["artifact", "kind", "address", "nonce", "constructorArgs", "creationInputSha256"],
      "properties": {
        "artifact": {"type": "string", "minLength": 1},
        "kind": {"enum": ["CREATE", "CREATE2_FACTORY"]},
        "address": {"$ref": "#/$defs/address"},
        "nonce": {"$ref": "#/$defs/uint"},
        "constructorArgs": {"$ref": "#/$defs/hex"},
        "creationInputSha256": {"$ref": "#/$defs/sha256"}
      }
    },
    "stage": {
      "type": "object", "additionalProperties": false,
      "required": ["id", "operation", "senderRole", "dependsOn"],
      "properties": {
        "id": {"type": "string", "pattern": "^S[0-9]{2}\\.[a-zA-Z0-9.-]+$"},
        "operation": {"enum": [
          "deploy-library", "deploy-token", "deploy-router", "deploy-scoring",
          "deploy-hook", "set-hook", "deploy-vault", "set-vault", "initialize-pool",
          "mint", "approve-vault", "approve-permit2", "permit2-approve-router",
          "deposit", "open-epoch", "commit", "begin-reveal", "reveal", "lock-cohort",
          "apply-five-range", "swap", "partial-exit", "request-close", "finalize",
          "remove-five-range", "full-exit"
        ]},
        "senderRole": {"enum": ["deployer", "curatorA", "curatorB"]},
        "dependsOn": {"type": "array", "items": {"type": "string"}, "uniqueItems": true}
      }
    }
  },
  "properties": {
    "schema": {"const": "ensemblelp.ethereum-sepolia.manifest.v1"},
    "manifestId": {"type": "string", "minLength": 1},
    "revision": {"type": "integer", "minimum": 1},
    "status": {"enum": ["PROPOSED_FREEZE", "ACCEPTED_FOR_EXECUTION"]},
    "createdAt": {"$ref": "#/$defs/rfc3339"},
    "validity": {
      "type": "object", "additionalProperties": false,
      "required": ["expiresAt", "maxPreflightAgeSeconds", "maxSimulationAgeSeconds", "maxSimulationBlocks"],
      "properties": {
        "expiresAt": {"$ref": "#/$defs/rfc3339"},
        "maxPreflightAgeSeconds": {"type": "integer", "minimum": 1},
        "maxSimulationAgeSeconds": {"type": "integer", "minimum": 1},
        "maxSimulationBlocks": {"type": "integer", "minimum": 0}
      }
    },
    "chain": {
      "type": "object", "additionalProperties": false,
      "required": ["name", "chainId", "rpcUrl", "officialDeploymentsUrl", "officialHookDeploymentUrl", "officialCreate2Url", "referenceBlock", "canonical"],
      "properties": {
        "name": {"const": "Ethereum Sepolia"},
        "chainId": {"const": 11155111},
        "rpcUrl": {"type": "string", "pattern": "^https://"},
        "officialDeploymentsUrl": {"const": "https://developers.uniswap.org/docs/protocols/v4/deployments"},
        "officialHookDeploymentUrl": {"const": "https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment"},
        "officialCreate2Url": {"const": "https://book.getfoundry.sh/guides/deterministic-deployments-using-create2"},
        "referenceBlock": {
          "type": "object", "additionalProperties": false,
          "required": ["number", "hash", "timestamp"],
          "properties": {
            "number": {"type": "integer", "minimum": 0},
            "hash": {"$ref": "#/$defs/bytes32"},
            "timestamp": {"type": "integer", "minimum": 0}
          }
        },
        "canonical": {
          "type": "object", "additionalProperties": false,
          "required": ["PoolManager", "StateView", "UniversalRouter", "Permit2", "Create2Proxy"],
          "properties": {
            "PoolManager": {"$ref": "#/$defs/canonicalContract"},
            "StateView": {"$ref": "#/$defs/canonicalContract"},
            "UniversalRouter": {"$ref": "#/$defs/canonicalContract"},
            "Permit2": {"$ref": "#/$defs/canonicalContract"},
            "Create2Proxy": {"$ref": "#/$defs/canonicalContract"}
          }
        }
      }
    },
    "signers": {
      "type": "object", "additionalProperties": false,
      "required": ["deployer", "curatorA", "curatorB"],
      "properties": {
        "deployer": {"$ref": "#/$defs/signer"},
        "curatorA": {"$ref": "#/$defs/signer"},
        "curatorB": {"$ref": "#/$defs/signer"}
      }
    },
    "roles": {
      "type": "object", "additionalProperties": false,
      "required": ["owner", "swapper", "depositor", "shareOwner", "recipient", "curatorOrder", "weights"],
      "properties": {
        "owner": {"$ref": "#/$defs/address"},
        "swapper": {"$ref": "#/$defs/address"},
        "depositor": {"$ref": "#/$defs/address"},
        "shareOwner": {"$ref": "#/$defs/address"},
        "recipient": {"$ref": "#/$defs/address"},
        "curatorOrder": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"$ref": "#/$defs/address"}},
        "weights": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"$ref": "#/$defs/uint"}}
      }
    },
    "toolchain": {
      "type": "object", "additionalProperties": false,
      "required": ["forge", "forgeCommit", "solc", "evmVersion", "viaIr", "optimizerRuns", "ffi", "dependencyLockSha256", "foundryTomlSha256", "remappingsSha256"],
      "properties": {
        "forge": {"const": "1.5.0-stable"},
        "forgeCommit": {"const": "1c57854462289b2e71ee7654cd6666217ed86ffd"},
        "solc": {"const": "0.8.26"},
        "evmVersion": {"const": "cancun"},
        "viaIr": {"const": true},
        "optimizerRuns": {"const": 200},
        "ffi": {"const": false},
        "dependencyLockSha256": {"$ref": "#/$defs/sha256"},
        "foundryTomlSha256": {"$ref": "#/$defs/sha256"},
        "remappingsSha256": {"$ref": "#/$defs/sha256"}
      }
    },
    "sources": {
      "type": "object", "additionalProperties": false,
      "required": ["root", "files"],
      "properties": {
        "root": {"const": "."},
        "files": {"type": "object", "minProperties": 1, "propertyNames": {"$ref": "#/$defs/path"}, "additionalProperties": {"$ref": "#/$defs/sha256"}}
      }
    },
    "artifacts": {
      "type": "object", "minProperties": 12, "maxProperties": 12,
      "propertyNames": {"enum": ["ForecastValidation", "FiveRangeAllocationExecution", "DirectExitExecution", "DirectExitLegacy", "DirectExitEvidenceLib", "DirectExitComparatorMath", "TokenA", "TokenB", "EnsembleRouter", "EnsembleScoring", "EnsembleHook", "EnsembleVault"]},
      "additionalProperties": {"$ref": "#/$defs/artifact"}
    },
    "libraries": {
      "type": "array", "minItems": 6, "maxItems": 6,
      "items": {
        "type": "object", "additionalProperties": false,
        "required": ["name", "stage", "dependsOn"],
        "properties": {
          "name": {"type": "string"},
          "stage": {"type": "string"},
          "dependsOn": {"type": "array", "items": {"type": "string"}, "uniqueItems": true}
        }
      }
    },
    "tokens": {
      "type": "object", "additionalProperties": false,
      "required": ["mintAmount", "depositAmount", "depositMinShares", "instances"],
      "properties": {
        "mintAmount": {"$ref": "#/$defs/uint"},
        "depositAmount": {"$ref": "#/$defs/uint"},
        "depositMinShares": {"$ref": "#/$defs/uint"},
        "instances": {
          "type": "array", "minItems": 2, "maxItems": 2,
          "items": {
            "type": "object", "additionalProperties": false,
            "required": ["deployment", "name", "symbol", "decimals"],
            "properties": {
              "deployment": {"enum": ["TokenA", "TokenB"]},
              "name": {"type": "string"},
              "symbol": {"type": "string"},
              "decimals": {"const": 18}
            }
          }
        }
      }
    },
    "pool": {
      "type": "object", "additionalProperties": false,
      "required": ["currency0", "currency1", "fee", "tickSpacing", "openingTick", "sqrtPriceX96", "gridHash", "poolId"],
      "properties": {
        "currency0": {"$ref": "#/$defs/address"},
        "currency1": {"$ref": "#/$defs/address"},
        "fee": {"const": 3000},
        "tickSpacing": {"const": 60},
        "openingTick": {"const": -120},
        "sqrtPriceX96": {"$ref": "#/$defs/uint"},
        "gridHash": {"$ref": "#/$defs/bytes32"},
        "poolId": {"$ref": "#/$defs/bytes32"}
      }
    },
    "hook": {
      "type": "object", "additionalProperties": false,
      "required": ["factory", "allHookMask", "afterSwapFlag", "salt", "initCodeHash", "predictedAddress", "miningAttempts", "maxMiningAttempts"],
      "properties": {
        "factory": {"$ref": "#/$defs/address"},
        "allHookMask": {"const": 16383},
        "afterSwapFlag": {"const": 64},
        "salt": {"$ref": "#/$defs/bytes32"},
        "initCodeHash": {"$ref": "#/$defs/bytes32"},
        "predictedAddress": {"$ref": "#/$defs/address"},
        "miningAttempts": {"type": "integer", "minimum": 1},
        "maxMiningAttempts": {"const": 1000000}
      }
    },
    "deployments": {
      "type": "object", "minProperties": 12, "maxProperties": 12,
      "propertyNames": {"enum": ["ForecastValidation", "FiveRangeAllocationExecution", "DirectExitExecution", "DirectExitLegacy", "DirectExitEvidenceLib", "DirectExitComparatorMath", "TokenA", "TokenB", "EnsembleRouter", "EnsembleScoring", "EnsembleHook", "EnsembleVault"]},
      "additionalProperties": {"$ref": "#/$defs/deployment"}
    },
    "universalRouter": {
      "type": "object", "additionalProperties": false,
      "required": ["sourceRepository", "sourceCommit", "peripheryRepository", "peripheryCommit", "executeSignature", "commandV4Swap", "actions", "exactInputSingleType", "minHopPriceX36", "hookData", "permit2Expiration"],
      "properties": {
        "sourceRepository": {"const": "https://github.com/Uniswap/universal-router"},
        "sourceCommit": {"type": "string", "pattern": "^[0-9a-f]{40}$"},
        "peripheryRepository": {"const": "https://github.com/Uniswap/v4-periphery"},
        "peripheryCommit": {"type": "string", "pattern": "^[0-9a-f]{40}$"},
        "executeSignature": {"const": "execute(bytes,bytes[],uint256)"},
        "commandV4Swap": {"const": "0x10"},
        "actions": {
          "type": "object", "additionalProperties": false,
          "required": ["swapExactInSingle", "settleAll", "takeAll"],
          "properties": {
            "swapExactInSingle": {"const": "0x06"},
            "settleAll": {"const": "0x0c"},
            "takeAll": {"const": "0x0f"}
          }
        },
        "exactInputSingleType": {"type": "string", "minLength": 1},
        "minHopPriceX36": {"$ref": "#/$defs/uint"},
        "hookData": {"const": "0x"},
        "permit2Expiration": {"type": "integer", "minimum": 1}
      }
    },
    "lifecycle": {
      "type": "object", "additionalProperties": false,
      "required": ["scenario", "epoch", "generation", "config", "forecastA", "forecastB", "depositMark", "allocationMark", "positionSalts", "swaps", "partialExit", "removeFiveRange", "fullExit", "claims", "obligations"],
      "properties": {
        "scenario": {"const": "k5-two-curator-partial-full-v1"},
        "epoch": {"const": 1},
        "generation": {"const": 1},
        "config": {
          "type": "object", "additionalProperties": false,
          "required": ["commitDuration", "revealDuration", "observationDuration", "activationDeadline", "fixedCloseCap", "callbackGracePeriod", "tickSpacing", "centralHalfWidth", "passiveAnchorWad", "tickSecondsPackingSafety"],
          "properties": {
            "commitDuration": {"const": 600},
            "revealDuration": {"const": 600},
            "observationDuration": {"const": 900},
            "activationDeadline": {"type": "integer", "minimum": 1},
            "fixedCloseCap": {"type": "integer", "minimum": 1},
            "callbackGracePeriod": {"const": 120},
            "tickSpacing": {"const": 60},
            "centralHalfWidth": {"const": 120},
            "passiveAnchorWad": {"$ref": "#/$defs/uint"},
            "tickSecondsPackingSafety": {"const": 1}
          }
        },
        "forecastA": {"$ref": "#/properties/lifecycle/properties/forecastB"},
        "forecastB": {
          "type": "object", "additionalProperties": false,
          "required": ["qWad", "saltRef"],
          "properties": {
            "qWad": {"type": "array", "minItems": 5, "maxItems": 5, "items": {"$ref": "#/$defs/uint"}},
            "saltRef": {"type": "string", "minLength": 1}
          }
        },
        "depositMark": {"$ref": "#/properties/lifecycle/properties/allocationMark"},
        "allocationMark": {
          "type": "object", "additionalProperties": false,
          "required": ["mark0", "mark1", "markDecimals", "quoteDecimals", "sourceIdentity", "observedAt", "maxAge"],
          "properties": {
            "mark0": {"$ref": "#/$defs/uint"},
            "mark1": {"$ref": "#/$defs/uint"},
            "markDecimals": {"const": 18},
            "quoteDecimals": {"const": 18},
            "sourceIdentity": {"$ref": "#/$defs/bytes32"},
            "observedAt": {"type": "integer", "minimum": 1},
            "maxAge": {"type": "integer", "minimum": 1}
          }
        },
        "positionSalts": {"type": "array", "minItems": 5, "maxItems": 5, "items": {"$ref": "#/$defs/bytes32"}},
        "swaps": {
          "type": "array", "minItems": 2, "maxItems": 2,
          "items": {
            "type": "object", "additionalProperties": false,
            "required": ["zeroForOne", "amountIn", "amountOutMinimum", "deadline"],
            "properties": {
              "zeroForOne": {"type": "boolean"},
              "amountIn": {"$ref": "#/$defs/uint"},
              "amountOutMinimum": {"$ref": "#/$defs/uint"},
              "deadline": {"type": "integer", "minimum": 1}
            }
          }
        },
        "partialExit": {
          "type": "object", "additionalProperties": false,
          "required": ["burnRule", "amount0Minimum", "amount1Minimum", "updateComparator"],
          "properties": {
            "burnRule": {"const": "floor(totalSupply/4)"},
            "amount0Minimum": {"$ref": "#/$defs/uint"},
            "amount1Minimum": {"$ref": "#/$defs/uint"},
            "updateComparator": {"const": false}
          }
        },
        "removeFiveRange": {
          "type": "object", "additionalProperties": false,
          "required": ["amount0Minimum", "amount1Minimum"],
          "properties": {
            "amount0Minimum": {"$ref": "#/$defs/uint"},
            "amount1Minimum": {"$ref": "#/$defs/uint"}
          }
        },
        "fullExit": {
          "type": "object", "additionalProperties": false,
          "required": ["burnRule", "amount0Minimum", "amount1Minimum", "updateComparator"],
          "properties": {
            "burnRule": {"const": "totalSupply"},
            "amount0Minimum": {"$ref": "#/$defs/uint"},
            "amount1Minimum": {"$ref": "#/$defs/uint"},
            "updateComparator": {"const": false}
          }
        },
        "claims": {"type": "array", "maxItems": 0},
        "obligations": {"type": "array", "maxItems": 0}
      }
    },
    "policies": {
      "type": "object", "additionalProperties": false,
      "required": ["gasLimitHeadroomBps", "baseFeeHeadroomBps", "priorityFeeHeadroomBps", "absoluteMaxFeePerGasWei", "absoluteMaxPriorityFeePerGasWei", "maxGasPerTransaction", "maxBlockGasShareBps", "maxDeployerCostWei", "maxCuratorCostWei", "minDeployerRemainingWei", "receiptTimeoutSeconds", "finalityTimeoutSeconds"],
      "properties": {
        "gasLimitHeadroomBps": {"const": 12000},
        "baseFeeHeadroomBps": {"const": 40000},
        "priorityFeeHeadroomBps": {"const": 30000},
        "absoluteMaxFeePerGasWei": {"$ref": "#/$defs/uint"},
        "absoluteMaxPriorityFeePerGasWei": {"$ref": "#/$defs/uint"},
        "maxGasPerTransaction": {"$ref": "#/$defs/uint"},
        "maxBlockGasShareBps": {"const": 1000},
        "maxDeployerCostWei": {"$ref": "#/$defs/uint"},
        "maxCuratorCostWei": {"$ref": "#/$defs/uint"},
        "minDeployerRemainingWei": {"$ref": "#/$defs/uint"},
        "receiptTimeoutSeconds": {"type": "integer", "minimum": 1},
        "finalityTimeoutSeconds": {"type": "integer", "minimum": 1}
      }
    },
    "stages": {"type": "array", "minItems": 39, "maxItems": 39, "items": {"$ref": "#/$defs/stage"}},
    "reviews": {
      "type": "object", "additionalProperties": false,
      "required": ["hook6Acceptance", "hook6ProductionManifest", "runnerSpec", "runnerQuality", "soliditySpec", "solidityQuality"],
      "properties": {
        "hook6Acceptance": {"$ref": "#/$defs/review"},
        "hook6ProductionManifest": {"$ref": "#/$defs/review"},
        "runnerSpec": {"$ref": "#/$defs/review"},
        "runnerQuality": {"$ref": "#/$defs/review"},
        "soliditySpec": {"$ref": "#/$defs/review"},
        "solidityQuality": {"$ref": "#/$defs/review"}
      }
    },
    "broadcastAuthorizationPath": {"const": "verification/HOOK-7-ETHEREUM-SEPOLIA-BROADCAST-AUTHORIZATION.json"},
    "limitations": {"type": "array", "minItems": 7, "items": {"type": "string", "minLength": 1}, "uniqueItems": true}
  }
}
```

### 3.3 Cross-field invariants

Schema validation alone is insufficient. `manifest.py` must enforce all of the following before any RPC-signing path:

1. Exact key sets and exact 12 artifact/deployment names: six libraries, TokenA, TokenB, Router, Scoring, Hook, Vault. No PoolManager or local fixture appears as a new deployment.
2. The six library order and DirectExitLegacy dependency equal §1.2. Every artifact link reference has exactly one deployed address; no unresolved or overlapping span exists.
3. Owner, swapper, depositor, share owner, and recipient equal the deployer. Curator order and weights equal §0.1 and sum to WAD.
4. Signer account names, keystore paths, Keychain service/account identifiers, and addresses equal `verification/testnet-wallets.json`. Keystores are regular `0600` files with no symlink components. The runner checks public account address without decrypting the keystore.
5. Every ordinary CREATE address equals canonical `(sender, nonce)` prediction. Token currency order is numeric and strict. Hook factory, salt, initcode hash, prediction, flags, and vacancy agree. PoolId is independently recomputed from the exact PoolKey, and gridHash is independently recomputed from chain ID, PoolId, opening tick, tick spacing, and central half-width.
6. Every constructor argument is canonically ABI encoded and equals the typed manifest values. `creationInputSha256` covers linked creation bytecode plus constructor args; Hook factory calldata is `salt || creationInput`.
7. `positionSalts` are independently recomputed for chain, PoolId, epoch 1, grid, Router, and range index. No local salt or PoolId is reused.
8. Forecast vectors equal §1.4, sum to WAD, and satisfy the accepted Q_MIN rules. `saltRef` is only a private-storage identifier, never a salt.
9. Exact deadlines, marks, Permit2 expiration, and manifest expiry are consistent with the reference block and stage order. A past deadline or insufficient application/observation window fails closed.
10. `depositMinShares` and both swap minimum outputs are nonzero. Swap directions are `true` then `false`; amounts equal §1.4; hookData is empty; native value is zero. Universal Router signature, command, actions, tuple, `minHopPriceX36`, source pins, and Permit2 expiration equal the reviewed §1.5 freeze; no fallback encoding is tried.
11. Claims and obligations are empty. Comparator updates are false. Partial and full burn rules are exact. Partial-exit, residual-removal, and full-exit frozen token minimums must be no greater than the independent exact residual/coreTaken calculation at simulation; any live value below a frozen minimum blocks rather than weakening the request.
12. The 39 stages equal §4.1 in identity, operation, sender, and dependencies. `S01.libraryForecast` has `dependsOn=[]`; every later stage has exactly the immediately preceding stage ID as its sole dependency. The typed operation and stage ID select all arguments from the manifest; there is no generic call operation.
13. Proposed policy defaults are `absoluteMaxFeePerGasWei=100000000000`, `absoluteMaxPriorityFeePerGasWei=2000000000`, `maxGasPerTransaction=15000000`, `maxDeployerCostWei=500000000000000000`, `maxCuratorCostWei=20000000000000000` per curator, and `minDeployerRemainingWei=250000000000000000`. These are conservative proposed caps for coordinator review, not gas estimates.
14. Every review path/hash exists and binds the current source and manifest set. HOOK-6 acceptance must be final, integrated, and approved; the older quality FAIL never satisfies it.
15. `limitations` explicitly retain unauthenticated owner marks, no production security, no economic-performance claim, no target gasleft equivalence, no Reactive path, no publication, and no submission approval.

## 4. Public CLI and exact stage graph

### 4.1 Transaction stages

There is exactly one intended transaction per stage. `S28`, `S31`, `S36`, and `S37` additionally have time predicates. All other transitions require the preceding stage's receipt and readback.

| Stage | Operation | Sender | Required binding |
|---|---|---|---|
| S01.libraryForecast | deploy-library | deployer | ForecastValidation |
| S02.libraryFiveRange | deploy-library | deployer | FiveRangeAllocationExecution |
| S03.libraryDirectExitExecution | deploy-library | deployer | DirectExitExecution |
| S04.libraryDirectExitLegacy | deploy-library | deployer | DirectExitLegacy, explicit FiveRange link |
| S05.libraryDirectExitEvidence | deploy-library | deployer | DirectExitEvidenceLib |
| S06.libraryDirectExitComparatorMath | deploy-library | deployer | DirectExitComparatorMath |
| S07.tokenA | deploy-token | deployer | Frozen TokenA constructor and CREATE address |
| S08.tokenB | deploy-token | deployer | Frozen TokenB constructor and CREATE address |
| S09.router | deploy-router | deployer | Canonical manager and proposed owner |
| S10.scoring | deploy-scoring | deployer | Canonical Scoring and ForecastValidation links |
| S11.hook | deploy-hook | deployer | Exact salt/initcode/factory/prediction/AFTER_SWAP-only flags |
| S12.setHook | set-hook | deployer | One-time Router Hook wiring |
| S13.vault | deploy-vault | deployer | Router, Hook, quote decimals 18 |
| S14.setVault | set-vault | deployer | One-time Router Vault wiring |
| S15.initializePool | initialize-pool | deployer | IDLE, exact sqrt price, PoolId, tick -120 |
| S16.mintA | mint | deployer | TokenA mint to deployer, exact amount |
| S17.mintB | mint | deployer | TokenB mint to deployer, exact amount |
| S18.approveVaultA | approve-vault | deployer | TokenA to Vault, exact deposit amount |
| S19.approveVaultB | approve-vault | deployer | TokenB to Vault, exact deposit amount |
| S20.approvePermit2A | approve-permit2 | deployer | TokenA to Permit2, exact swap amount |
| S21.approvePermit2B | approve-permit2 | deployer | TokenB to Permit2, exact swap amount |
| S22.permit2RouterA | permit2-approve-router | deployer | TokenA to current Universal Router, exact amount/expiration |
| S23.permit2RouterB | permit2-approve-router | deployer | TokenB to current Universal Router, exact amount/expiration |
| S24.deposit | deposit | deployer | Exact two-token amounts, minimum shares, frozen mark |
| S25.openEpoch | open-epoch | deployer | Exact config, actual slot0-derived grid, epoch 1 |
| S26.commitA | commit | curatorA | Domain-bound commitment; private salt is not logged |
| S27.commitB | commit | curatorB | Domain-bound commitment; private salt is not logged |
| S28.beginReveal | begin-reveal | deployer | Both commits and `timestamp >= commitDeadline` |
| S29.revealA | reveal | curatorA | Exact qA and matching private salt |
| S30.revealB | reveal | curatorB | Exact qB and matching private salt |
| S31.lockCohort | lock-cohort | deployer | Both reveals and `timestamp >= revealDeadline` |
| S32.applyFiveRange | apply-five-range | deployer | Exact request and whole plan, five Router-owned positions |
| S33.swapZeroForOne | swap | deployer | Current Universal Router, exact input/min-out/deadline |
| S34.swapOneForZero | swap | deployer | Opposite direction, exact input/min-out/deadline |
| S35.partialExit | partial-exit | deployer | Five current rows, exact nonce/supply/hashes/min-outs |
| S36.requestClose | request-close | deployer | `timestamp >= observationEndsAt`, complete flush |
| S37.finalize | finalize | deployer | CLOSING, grace elapsed, canonical scoring |
| S38.removeFiveRange | remove-five-range | deployer | Residual rows after partial exit, exact min-outs |
| S39.fullExit | full-exit | deployer | NONE inventory, all remaining shares, exact residual accounting |

### 4.2 Command surface

Run from the repository root. The public RPC default is `https://ethereum-sepolia-rpc.publicnode.com`; an alternate `--rpc-url` must be non-secret HTTPS. Never place a credentialed RPC URL, password, key, seed, or reveal salt in argv.

```bash
python3 tools/testnet/ethereum_sepolia.py preflight \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-sepolia-<run-id> \
  [--rpc-url https://ethereum-sepolia-rpc.publicnode.com] [--through S39.fullExit]

python3 tools/testnet/ethereum_sepolia.py fork-rehearsal \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-sepolia-fork-<run-id> \
  [--rpc-url https://ethereum-sepolia-rpc.publicnode.com]

python3 tools/testnet/ethereum_sepolia.py simulate \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-sepolia-<run-id> \
  --stage S01.libraryForecast [--rpc-url https://ethereum-sepolia-rpc.publicnode.com]

python3 tools/testnet/ethereum_sepolia.py broadcast \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-sepolia-<run-id> \
  --stage S01.libraryForecast \
  --authorization verification/HOOK-7-ETHEREUM-SEPOLIA-BROADCAST-AUTHORIZATION.json \
  [--rpc-url https://ethereum-sepolia-rpc.publicnode.com]

python3 tools/testnet/ethereum_sepolia.py verify \
  --manifest verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json \
  --run-dir /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-sepolia-<run-id> \
  [--rpc-url https://ethereum-sepolia-rpc.publicnode.com] [--require-finalized]
```

Command semantics:

- `preflight` creates a fresh owned `0700` run directory on first use, copies the exact manifest and frozen artifacts, validates all static gates, re-reads official addresses, checks chain/code/roles/nonces/balances/pool/Hook vacancy, computes the complete deployment plan, and writes a read-only report. On an existing run it requires the same owned `0700` root and exact manifest hash, preserves the journal, and atomically refreshes only preflight evidence; it never wipes or reinitializes a run. `--through` defaults to S39. A deployment-only prefix may pass with unfunded curators only if it contains no commit/reveal; the report must still say `LIFECYCLE_BLOCKED_UNFUNDED_CURATORS`. Any stage from S26 onward requires both curator balances and exact fee budgets.
- `fork-rehearsal` requires a distinct fresh owned directory and accepted manifest. It starts a new loopback Anvil fork at a recorded block with `--auto-impersonate`, funds only test gas balances through Anvil RPC before Forge starts, and executes every stage through the real scripts using `--broadcast --unlocked --sender <role> --slow`. It uses no keystore, password, private key, or live signing. It must complete both swaps, partial/full exits, all negative controls, and cleanup. A proposal rehearsal is non-authoritative; a final accepted-manifest rehearsal is required before broadcast.
- `simulate` is read-only and operates only on the next unresolved stage. It builds exact sender/nonce/to/value/calldata, runs direct `eth_call` and `eth_estimateGas` at one pinned block, then runs the Forge script without `--broadcast` in an isolated private protocol copy. It compares transaction count, sender, nonce, target, input, value, return data, logs, and declared state assertions. It writes `simulations/<stage>.json` with hashes and expiry. It never unlocks an account.
- `broadcast` operates on one stage only. It requires an accepted manifest, final fork evidence, valid authorization, a matching unexpired simulation, and a fresh read-only revalidation. It then signs exactly one transaction through the encrypted Foundry account. It never uses Forge `--resume`, `--verify`, a private-key argument, or automatic replacement. A completed stage returns its existing verified result without signing again.
- `verify` independently reconstructs artifacts, creation inputs, linked runtimes, immutable values, receipts, logs, readbacks, PoolId, positions, lifecycle, accounting, and finality from raw RPC and frozen artifacts. `--require-finalized` requires every accepted receipt block to be at or below a freshly queried `finalized` block with unchanged block hash. Explorer data is neither required nor consumed.

Exit codes are `0=PASS`, `2=BLOCKED_BEFORE_SIGNING`, `3=SIMULATION_MISMATCH`, `4=RECEIPT_OR_READBACK_FAILURE`, `5=OUTCOME_UNKNOWN_MANUAL_RECONCILIATION_REQUIRED`, and `1=OTHER_FAIL_CLOSED_ERROR`. No error path prints sensitive material.

## 5. Solidity script contract for Writer B

### 5.1 `DeployEthereumSepolia.s.sol`

Expose only:

```text
run(string manifestPath, string stageId, string privateSaltPath)
```

`run` reads and validates the manifest, resolves the exact stage and role, checks `block.chainid == 11155111`, calls `vm.startBroadcast(roleAddress)`, executes one typed operation, and calls `vm.stopBroadcast()`. Python supplies the matching `--sender`; live broadcast additionally supplies the matching `--account`. `privateSaltPath` must be empty for every stage except commit/reveal; for those stages it is the descriptor-validated private reveals file path, never a salt or password. The script must not read private keys or passwords and must not use FFI.

Implementation requirements:

- Use a stage-ID switch and typed constructors/calls. No arbitrary calldata dispatcher and no fallback execution path.
- Import the existing `MockERC20` fixture from `solmate/src/test/utils/mocks/MockERC20.sol`; do not create a new token contract.
- Use `new` for ordinary CREATE stages only under the broadcast frame so deployer/nonces match the frozen predictions.
- For Hook, construct linked `type(EnsembleHook).creationCode ++ abi.encode(constructorArgs)` and call only the fixed CREATE2 proxy with `salt || initcode`. Require success, exact predicted address, nonempty code, and exact flags. This explicit factory call gives the fork and live paths identical calldata.
- Check all constructor/wiring preconditions in the script as defense in depth: canonical manager/router/scoring, token order/decimals, owner/curators/weights, empty prediction, zero existing Hook/Vault wiring, IDLE pool initialization, exact role, and current phase.
- For commits and reveals, use only `privateSaltPath` to load the salt from the descriptor-validated private reveals file. The salt never appears in `--sig`, environment, console output, or the shared manifest. The private isolated working copy retains Forge artifacts; sanitized public evidence omits them.
- Build Universal Router calldata locally from the frozen ABI tuple. Do not import an unpinned periphery package or call an SDK/API.
- Do not log calldata for commit/reveal. Do not call `console.log` with private values. Do not emit a second transaction for convenience, batching, funding, or repair.

### 5.2 `VerifyEthereumSepolia.s.sol`

Expose only:

```text
run(string manifestPath)
```

This is a read-only script with no broadcast, signing, environment-secret, FFI, explorer, or write path. It checks chain ID, canonical and deployed code hashes, exact links/immutables, token metadata/order, Router/Hook/Vault identities, roster/weights, Hook permissions, PoolKey/PoolId, initialized pool, current phase, canonical scoring records, Router-owned positions, allowances, and final residual state.

Python remains an independent verifier. A self-declared `verified=true`, matching address alone, or explorer source badge is not accepted. Historical opening tick, receipts, event transaction/log identities, and finalized block proof come from raw evidence rather than current-state guesses.

## 6. Secret and filesystem handling

### 6.1 Existing encrypted Foundry accounts and Keychain

Use only the three existing accounts in `verification/testnet-wallets.json`. Never import a new key through the runner and never request a private key, seed, or password in chat/MCP.

For each live signing invocation:

1. Verify the encrypted keystore is an owned regular `0600` file and the public Foundry account address equals the manifest role.
2. Create an `os.pipe()` in the runner. Spawn `/usr/bin/security find-generic-password -w -s <keychainService> -a <keychainAccount>` with stdout attached directly to the pipe's write FD. The password does not enter Python memory, a file, environment, argv, or logs.
3. Spawn Forge with `--account <foundryAccount> --password-file /dev/fd/<readFD>` and `pass_fds=(readFD,)`. Close unused descriptors in parent/children, wait for both processes, and check Keychain/Forge exit status without capturing the password stream.
4. Never use `--password`, `--unsafe-password`, a password environment variable, a password pathname in the repository, or a persistent unlocked signer. A Keychain denial, timeout, empty result, account mismatch, or unexpected prompt stops before broadcast.
5. Unit tests use a synthetic pipe producer and canary only. They assert that the canary is absent from argv, environment, stdout/stderr, journal, simulation, and public evidence. They never call real Keychain.

### 6.2 Commit/reveal salts

Salts are independent cryptographically random 32-byte values generated locally per manifest/epoch/curator. They are not the fixed local `0xAAAA`/`0xBBBB` fixtures.

Persist them only in `run-dir/private/reveals.json`, an owned `0600` descriptor-relative file outside the repository. The record binds manifest hash, chain, Hook, PoolId, epoch, grid, roster, curator, q hash, commitment, and salt. Reuse is permitted only when every binding matches. Any mismatch stops rather than regenerating a salt after commit.

The shared manifest contains only `saltRef`. Simulations, logs, error messages, MCP, chat, and sanitized evidence omit the salt and private reveal calldata. After reveal, the raw transaction is publicly readable onchain, but the runner still does not reproduce the salt in reports.

### 6.3 Isolated writes and Forge artifacts

Live and fork run directories are fresh owned `0700` trees under the designated scratch root. Use descriptor-relative no-follow traversal, exclusive `0600` writes, atomic same-directory replacement, hardlink/symlink rejection, and fsync of file and parent for journal transitions. Reject preexisting output targets, path traversal, aliases, overlapping input/output trees, and world-writable roots.

Before Forge simulation/broadcast, create a private protocol working copy containing only frozen regular files needed from `src`, `script`, `lib`, `foundry.toml`, `remappings.txt`, and the dependency lock. Reject symlink/hardlink surprises. Forge `out`, `cache`, dry-run, and `broadcast` outputs remain in that private copy, never in the production tree. Rebuilt artifacts must match the frozen artifacts; only compiler-assigned top-level `id` and source maps may be normalized for rebuild comparison, never executable bytes, ABI, links, immutables, metadata, or method identifiers.

## 7. Simulation, gas, fees, receipts, and finality

### 7.1 Exact transaction and fee construction

For the next stage, freeze `(chainId, sender, nonce, to-or-CREATE, value=0, data)` before estimating gas. Estimate at a pinned block, then set:

```text
priorityFee = min(absoluteMaxPriorityFeePerGasWei,
                  ceil(suggestedPriorityFee * priorityFeeHeadroomBps / 10000))
maxFee = min(absoluteMaxFeePerGasWei,
             ceil(pinnedBaseFee * baseFeeHeadroomBps / 10000)
             + priorityFee)
gasLimit = ceil(estimatedGas * gasLimitHeadroomBps / 10000)
```

Require `maxFee >= pinnedBaseFee + priorityFee`, `gasLimit <= maxGasPerTransaction`, and `gasLimit <= pinnedBlockGasLimit * maxBlockGasShareBps / 10000`. Re-run `eth_call` and Forge dry-run with the final gas/fee/nonce fields. Sum worst-case `gasLimit * maxFee` by role and require actual balances to cover all remaining transactions plus the role cost/reserve policy. `maxCuratorCostWei` is the all-in per-curator cap, including its reserve; `minDeployerRemainingWei` is additional to the deployer's remaining worst-case transaction cost. The observed 2.5 ETH is not itself a budget proof.

`eth_estimateGas` and receipt `gasUsed` are diagnostics. They do not replace HOOK-6's accepted `gasleft()` operation-gate evidence and do not establish a target-chain operation-gas claim.

### 7.2 Simulation equality

A simulation record binds manifest/source/artifact hashes, stage, exact transaction, pinned block hash/number/timestamp, canonical code hashes, expected return data, expected raw logs, pre/post read calls, gas/fee caps, and expiry.

Broadcast refuses if any of these differ: manifest or reviewed source hash, chain, canonical runtime, sender, nonce, target, calldata, value, stage predecessor, current code vacancy/occupancy rule, return data, event emitter/topic/data/order, token delta, PoolId, position owner/salt, role, or state assertion. Gas and actual receipt block metadata are recorded separately.

For time-dependent calls, only explicitly declared timestamp-derived fields may differ between dry-run and receipt. They must satisfy the same exact relations recomputed at the actual receipt block: deadline ordering, observation start/end, flush interval, grace, score inputs, and event fields. There is no general "close enough" tolerance. Any other difference is `SIMULATION_MISMATCH` and blocks the next stage.

### 7.3 Receipt and finalized proof

After submission, retain the transaction hash immediately. Fetch both `eth_getTransactionReceipt` and `eth_getTransactionByHash`; require receipt status 1 and exact transaction hash/from/to-or-CREATE/nonce/input/value, expected contract address for CREATE, expected receipt block hash/number, gas used within the limit, and canonical logs. Read back every postcondition at the receipt block and current block. A status-0 receipt is preserved and stops the run; never retry it automatically.

A stage becomes `READBACK_VERIFIED`, not finalized, after these checks. Final acceptance additionally queries `finalized`, requires every receipt block number to be at or below it, re-fetches each receipt block, and requires the original block hash. A fixed confirmation count, `latest`, `safe`, explorer status, or receipt existence alone is not finality proof.

### 7.4 Broadcast authorization schema

The coordinator's authorization file is separate from the manifest and has this exact shape:

```json
{
  "schema": "ensemblelp.ethereum-sepolia.broadcast-authorization.v1",
  "chainId": 11155111,
  "manifestPath": "verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json",
  "manifestSha256": "<64 lowercase hex characters>",
  "runId": "<journal run identifier>",
  "forkEvidenceSha256": "<64 lowercase hex characters>",
  "preflightEvidenceSha256": "<64 lowercase hex characters>",
  "approvedStages": ["S01.libraryForecast"],
  "notBefore": "<RFC3339 timestamp>",
  "expiresAt": "<RFC3339 timestamp>",
  "maxDeployerCostWei": "<decimal string>",
  "maxCuratorCostWei": "<decimal string>",
  "publicationApproved": false,
  "submissionApproved": false,
  "coordinatorModel": "Kimi K3.1 Pro",
  "userDirective": "Ethereum Sepolia testnet deployment only"
}
```

Unknown keys and wildcards are invalid. `approvedStages` is an explicit unique subset of the 39 stage IDs. The run, manifest, fork, and preflight hashes must match current evidence; authorization expiry must be no later than manifest expiry; cost caps must be no greater than manifest caps. Each broadcast binds the authorization file hash into its journal record. Changing the file requires a fresh preflight and does not retroactively validate earlier transactions. `publicationApproved` and `submissionApproved` must remain false in this lane.

## 8. Failure and idempotent resume

### 8.1 Journal states

`journal.json`, schema `ensemblelp.ethereum-sepolia.journal.v1`, stores one record per stage:

```text
PENDING -> SIMULATED -> SIGNING -> SUBMITTED -> INCLUDED -> READBACK_VERIFIED -> FINALIZED
```

Failure states are `BLOCKED`, `FAILED_KNOWN`, and `OUTCOME_UNKNOWN`. Every transition is atomic and binds the previous record hash, manifest hash, simulation hash, and exact transaction hash when known.

- `SIMULATED` expires; it never authorizes a later stale broadcast.
- On restart after `SIGNING` or `SUBMITTED`, inspect the private Forge artifacts and chain by exact hash/sender/nonce before doing anything else. Do not sign again.
- If the exact transaction is found, authenticate its receipt and continue readback. If it is not found but the nonce is still unused and no ambiguous artifact exists, mark `BLOCKED` and require a fresh simulation plus coordinator decision. If the nonce is occupied by another transaction, the hash is unavailable, or evidence conflicts, mark `OUTCOME_UNKNOWN` and stop for manual reconciliation.
- Never use Forge `--resume`, automatic fee bump, replacement transaction, blind retry, or next-stage execution while an earlier outcome is unknown.

### 8.2 Resume without duplicate deployment or mutation

- A `READBACK_VERIFIED` or `FINALIZED` stage is a no-op that returns existing evidence and spawns no signer.
- For an ordinary CREATE deployment, initial preflight requires empty code at the predicted address. Resume accepts nonempty code only with the exact matching deployment transaction/receipt, creation input, constructor args, linked runtime, and immutable bindings.
- For Hook, initial occupied prediction is always a refusal. Resume permits occupancy only under the same exact CREATE2 receipt/runtime proof. A matching address without that proof is external drift, not adoption.
- One-time `setHook`/`setVault` and pool initialization resume only through the exact receipt and readback. A preexisting value without the matching receipt stops the run.
- Lifecycle operations resume only through exact receipt identity, canonical events, and state/accounting readback. Current phase alone cannot prove that this runner performed an operation.
- A new manifest hash does not automatically resume an old run. The coordinator must prove unchanged deployment identities and explicitly rebind reviews/authorization; any initcode, role, nonce, token, pool, or stage change requires a fresh run and Hook mine where applicable.

## 9. Negative controls

### 9.1 Writer A unit controls

A's tests must prove rejection before signing for:

1. Mainnet, Unichain, unknown chain, loopback live RPC, malformed chain response, or chain change between simulation and broadcast.
2. Empty/wrong canonical code, wrong runtime SHA-256/Keccak, wrong PoolManager/StateView/Universal Router/Permit2/CREATE2 proxy, or official-address drift.
3. Duplicate JSON keys, unknown fields, floats, malformed addresses/hex, bad schema/revision, expired/stale manifest, source/artifact/review drift, and absent/failed/stale HOOK-6 acceptance.
4. Wrong owner/deployer/curator/order/weights/account alias, unexpected latest/pending nonce, unknown nonce consumer, or role balance below the exact lifecycle budget.
5. Wrong Hook mask/flags/salt/initcode/prediction, initially occupied prediction, wrong CREATE address, unresolved/overlapping links, auto-library deployment, or occupied address without exact resume proof.
6. Wrong token order/decimals/metadata, conflicting initialized PoolId, wrong opening tick/grid/PoolId, or local fixture/PositionManager substitution.
7. Simulation revert, noncanonical/trailing ABI output, wrong return/log/state diff, stale simulation, wrong stage, excessive gas/fee, or simulation/broadcast calldata mismatch.
8. Missing/expired/wrong-hash authorization, password/canary in argv/environment/log, Keychain failure, missing FD inheritance, unexpected Forge transaction count, or any explorer-verify flag.
9. Timeout before/after submission, missing hash, status 0, reorged block, unavailable finality, duplicate journal transition, partial write, symlink/hardlink/path escape, and completed-stage no-op resume.
10. Wrong Universal Router command/action/tuple/field order/min-out/deadline/hookData, insufficient Permit2 approval/expiration, wrong position owner/salt/order/omission, partial/full residual mismatch, missing score, and private salt leakage.

Every generated mutation case must have a unique stable name and an actual attempted/executed result. No skipped case counts as a pass.

### 9.2 Writer B Solidity and fork controls

B's isolated tests must cover:

- Wrong chain/stage/sender, zero or wrong manager/Router/Scoring/owner, wrong library link, unexpected second transaction, and forbidden arbitrary call.
- Wrong token order/decimals, Hook wrong permission/occupied address/prediction, repeated Hook/Vault wiring, conflicting pool, wrong grid, and non-IDLE initialization.
- Wrong curator/commitment/salt/phase, stale/future mark, insufficient balance/allowance, mutated allocation request/plan/probe/lambda/salt/source, and atomic rollback.
- Universal Router wrong command/action/tuple, min-out and deadline failure, nonempty hookData, zero hook delta requirement, opposite-direction tick chaining, and no Universal Router position ownership.
- Partial exit omitted/wrong/reordered rows, wrong nonce/supply/support/inventory hash, excessive min-out, residual mismatch, and exact valid retry on the fork only.
- Close before end, incomplete observation, early finalize, malformed scoring rejection through the real Hook, residual removal after partial, full-exit omitted asset, and final zero-liquidity/zero-supply proof.
- Verify script rejection for every coordinated runtime, immutable, role, PoolId, position, event, and final-state drift.

Fork positives must use canonical PoolManager state, the exact current Universal Router and Permit2, real CREATE2 deployment, five direct-core Router-owned positions, two actual swaps, positive two-token attributable fees, canonical Scoring, and partial/full exit accounting. No mock scoring, local PoolManager, PositionManager, owner bypass, or claim fixture is acceptable.

## 10. Spec-then-quality gates and actual acceptance matrix

### 10.1 Implementation and review order

1. Coordinator closes final integrated HOOK-6 acceptance and freezes the proposed manifest schema/stage contract.
2. A writes focused failing Python tests, observes behavioral RED, implements minimally, and runs all A tests. B writes focused failing script/fork tests, observes behavioral RED when the Forge lock permits, and implements minimally. Neither edits the other's files or existing production/local-demo files.
3. Fresh specification reviewers compare exact requirements, public seams, ownership, topology, schema, failure behavior, and test oracles. Open spec findings block quality review.
4. Fresh quality/security reviewers inspect signing, secrets, authorization, RPC trust, atomicity, arithmetic, links/immutables, resume races, filesystem containment, fork fidelity, and evidence honesty.
5. Writers repair with regression-first tests; affected reviews repeat on new hashes. Worker-local results are not integrated acceptance.
6. After writers quiesce and the Forge/Anvil lock is released, the coordinator reruns all focused and regression gates sequentially, reconciles actual test identities/counts/skips, and freezes the accepted manifest.
7. Read-only preflight and final target-fork rehearsal precede every live simulation. Broadcast requires explicit matching authorization. Final acceptance requires all receipts/readbacks and finalized proof.

### 10.2 Acceptance matrix

No row below is currently executed or passed by this design.

| Gate | Required actual evidence | Pass condition | Current state |
|---|---|---|---|
| HOOK-6 prerequisite | Final integrated acceptance and exact production manifest | Final approval binds every current production/source/test hash; older FAIL is closed | **Blocked; no final acceptance found** |
| A unit suite | `python3 -m unittest discover -s tools/testnet -p 'test_*.py' -v` raw output | Every named test collected and passes, zero skips, no real credential/network/Forge use | Not implemented/run |
| B format/build | From `protocol/`: `forge fmt --check` on the five new files and `forge build --force --sizes --offline` | Exit 0, Solc 0.8.26/Cancun/via-IR/optimizer 200, EIP-170 sizes pass, warnings retained | Not implemented/run; Forge locked |
| B isolated deployment/negative suite | Focused Forge JSON and text output for `EthereumSepoliaDeployment` and `EthereumSepoliaNegative` | Every required identity succeeds, zero unexpected skips/failures, negative controls actually reach intended oracle | Not implemented/run |
| B target-fork suite | Focused `EthereumSepoliaForkLifecycle` at a fresh pinned Sepolia fork | Full K5 lifecycle and both Universal Router swaps pass with exact accounting and no local substitutes | Not implemented/run |
| Specification reviews | Four assigned review reports, with runner and Solidity spec first | PASS on exact hashes; no open scope/behavior finding | Not started |
| Quality/security reviews | Runner and Solidity quality reports only after respective spec PASS | PASS on exact hashes; all important findings closed | Not started |
| Live preflight | Raw official/RPC capture and frozen manifest report | Chain/code/hash/role/nonce/funding/vacancy/artifact/review checks all pass; curators funded for lifecycle | Not run; curator funding observed zero |
| Final fork rehearsal | Complete private fork journal, receipts, readbacks, negative report, cleanup | All 39 stages exactly once, expected events/state/accounting, no unexpected transaction, owned process cleanup | Not run |
| Live simulations | One exact simulation per next stage | Exact calldata/return/log/state predicates and gas/fee caps pass before that stage signs | Not run |
| Authorized broadcast | Matching authorization, encrypted-account FD proof, raw receipts | Only approved stages, one transaction each, status 1, no duplicate/resume/replacement | Not authorized by this document; not run |
| Independent verification | `verify --require-finalized` plus raw artifacts/RPC | All runtime/immutable/role/pool/position/lifecycle/accounting evidence matches; every receipt finalized | Not run |
| Coordinator acceptance | `HOOK-7-ETHEREUM-SEPOLIA-ACCEPTANCE.md` and sanitized evidence | Coordinator reconciles exact counts/hashes/reviews/finality and states remaining non-claims | Not started |

## 11. Explicit non-goals and stop conditions

Stop before signing or further broadcast on wrong chain, mainnet request, unexpected code/address/hash/role/nonce, stale manifest or review, unaccepted HOOK-6, unfunded lifecycle curator, occupied Hook prediction, conflicting pool, unexpected library deployment, simulation mismatch, excessive gas/fee, failed receipt, unexplained token delta, omitted position, residual mismatch, missing finality, or unknown transaction outcome.

There is no automatic curator funding, faucet claim, owner repair, keeper, callback, oracle substitution, explorer verification, source publication, sponsor contact, or submission path. Unichain and Base require separate manifests, fresh canonical checks, mining, tokens, roles, PoolIds, reviews, and evidence. Ethereum Sepolia success would remain testnet execution evidence only, not production security, oracle authenticity, economic performance, publication, or submission approval.

## 12. Authorities used for this design

Repository evidence:

- `verification/HOOK-7-ETHEREUM-SEPOLIA-READINESS.md`
- `verification/HOOK-7-TESTNET-READINESS.md`
- `verification/HOOK-9-CURRENT-UHI11-SPONSOR-RESEARCH.md`
- `verification/testnet-wallets.json`
- `verification/HOOK-6-VAULT-DEMO-SPEC-REVIEW-03.md`
- `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md`
- `docs/agents/ENSEMBLELP-SPONSOR-INTEGRATIONS.md`
- `docs/agents/REACTIVE-MCP.md`
- `docs/DEMO.md`
- `protocol/script/VaultDemo.s.sol`
- `tools/vault_demo/README.txt`, `abi_support.py`, `local_vault_demo.py`, and `test_local_vault_demo.py`

Execution-time official/source checks, not current deployment claims:

- Uniswap deployments: <https://developers.uniswap.org/docs/protocols/v4/deployments>
- Hook deployment/CREATE2 guidance: <https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment>
- Foundry deterministic CREATE2 proxy guidance: <https://book.getfoundry.sh/guides/deterministic-deployments-using-create2>
- Universal Router `Commands.sol`: <https://github.com/Uniswap/universal-router/blob/main/contracts/libraries/Commands.sol>
- Universal Router `execute` implementation: <https://github.com/Uniswap/universal-router/blob/main/contracts/UniversalRouter.sol>
- V4 periphery `Actions.sol`: <https://github.com/Uniswap/v4-periphery/blob/main/src/libraries/Actions.sol>
- V4 periphery `IV4Router.sol`: <https://github.com/Uniswap/v4-periphery/blob/main/src/interfaces/IV4Router.sol>

The coordinator must pin the exact source commit and revalidate these references against deployed runtime behavior. A URL or current-main source listing is not a substitute for the required fork and live read-only simulations.
