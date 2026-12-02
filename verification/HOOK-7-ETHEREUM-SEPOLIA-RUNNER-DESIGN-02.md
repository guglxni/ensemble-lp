---
document: hook-7-ethereum-sepolia-runner-design-02
date: 2026-12-02
status: repaired proposed design; fresh independent review required; no implementation or execution
model: Kimi K3.1 Pro only
supersedes: verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN.md
---

# HOOK-7 Ethereum Sepolia runner repaired design 02

## 0. Decision and inheritance

This design repairs every finding in review SHA-256 `6e636b30069e5a3453f6af55b01f4c2e3f73c89cae39002f1d19af953703d3c7` against superseded design SHA-256 `d3dc36b3072d5421613253ae956956eae64ad498e122c0210296f6fcb19a451a`. Those files remain unchanged. Except where this document expressly replaces a rule, the superseded design's role freeze, deployment topology, secret/filesystem controls, exact gas/fee rules, receipt/finality rules, negative controls, and non-goals are inherited. A conflict resolves to this document.

**No writer dispatch is permitted until a fresh independent design review PASS binds this design and the resolved router ABI.** The Universal Router pre-implementation source gate is resolved by `verification/HOOK-7-UNIVERSAL-ROUTER-ABI.md`; it is not a substitute for that review. HOOK-6 final integrated acceptance remains absent and is a separate blocker. No coordinator final execution manifest, Writer A/B source, Forge/Anvil run, Git operation, wallet/Keychain access, signing, broadcast, publication, or submission is created or authorized here.

The example `verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE.json` is deliberately `PROPOSED_EXAMPLE_NON_EXECUTABLE`. Its 22 placeholder source hashes are permitted only in that example status. A real `PROPOSED_FREEZE` must have zero placeholders, exact existing files, current artifacts, fresh timestamps/nonces, and all prerequisite approvals.

## 1. CRITICAL-01: non-circular proposed/review/final/ledger binding

### 1.1 Artifact classes and one-way hashes

1. **Proposed manifest** (`PROPOSED_FREEZE`): exact UTF-8 bytes, schema below, no `manifestSha256` field and no writer-review hashes. `proposedManifestSha256 = SHA256(exact proposed bytes)` is computed externally.
2. **Design review and four writer reviews**: each binds the proposed hash, the exact 81-file source root hash, artifact root hash, design-02 hash, and router-resolution hash. Each contains `bindsFinalExecutionManifest=false` and `finalExecutionManifestSha256=null`. A review never claims to bind a later final hash.
3. **Final execution manifest** (`ACCEPTED_FOR_EXECUTION`): coordinator-created later artifact. It contains `finalizedFrom={proposedManifestPath,proposedManifestSha256}` and no writer-review hashes. `finalExecutionManifestSha256 = SHA256(exact final bytes)` is external.
4. **Execution acceptance/broadcast ledger**: separate later JSON binding the proposed hash, final hash, all review hashes, source/artifact roots, HOOK-6 acceptance, router evidence, and later fork/preflight evidence. It is the only artifact that binds final-manifest and review hashes together. Its own hash is external.

The source root is `SHA256(concat(for each path sorted by UTF-8 bytes: UTF8(path) || 00 || ASCII(fileSha256) || 0a))`. The artifact root is `SHA256` of canonical JSON (sorted keys, no insignificant whitespace) mapping each of the 12 artifact names to its five schema fields. Any file, status, hash, or set change requires a new proposed revision and affected reviews.

### 1.2 Exact review-binding schema

Every Markdown review carries this YAML/JSON binding block; unknown keys are invalid:

```json
{
  "schema": "ensemblelp.ethereum-sepolia.review-binding.v1",
  "verdict": "PASS",
  "review": "design|runnerSpec|runnerQuality|soliditySpec|solidityQuality",
  "proposedManifestPath": "verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json",
  "proposedManifestSha256": "<64 lowercase hex>",
  "sourceSetRootSha256": "<64 lowercase hex>",
  "artifactSetRootSha256": "<64 lowercase hex>",
  "design02Sha256": "<64 lowercase hex>",
  "routerAbiResolutionSha256": "<64 lowercase hex>",
  "bindsFinalExecutionManifest": false,
  "finalExecutionManifestSha256": null
}
```

Specification review precedes quality review. A FAIL, stale hash, missing exact source set, or wrong model blocks the next state.

### 1.3 Exact execution-acceptance ledger schema

The future ledger uses `ensemblelp.ethereum-sepolia.execution-acceptance.v1` and exactly these fields:

```json
{
  "schema": "ensemblelp.ethereum-sepolia.execution-acceptance.v1",
  "status": "ACCEPTED_FOR_EXECUTION|FORK_VERIFIED|AUTHORIZED_FOR_BROADCAST",
  "chainId": 11155111,
  "proposedManifestPath": "verification/HOOK-7-ETHEREUM-SEPOLIA-MANIFEST.json",
  "proposedManifestSha256": "<64 lowercase hex>",
  "finalExecutionManifestPath": "verification/HOOK-7-ETHEREUM-SEPOLIA-EXECUTION-MANIFEST.json",
  "finalExecutionManifestSha256": "<64 lowercase hex>",
  "sourceSetRootSha256": "<64 lowercase hex>",
  "artifactSetRootSha256": "<64 lowercase hex>",
  "reviews": {
    "design": {"path": "<path>", "sha256": "<64 lowercase hex>", "verdict": "PASS"},
    "runnerSpec": {"path": "<path>", "sha256": "<64 lowercase hex>", "verdict": "PASS"},
    "runnerQuality": {"path": "<path>", "sha256": "<64 lowercase hex>", "verdict": "PASS"},
    "soliditySpec": {"path": "<path>", "sha256": "<64 lowercase hex>", "verdict": "PASS"},
    "solidityQuality": {"path": "<path>", "sha256": "<64 lowercase hex>", "verdict": "PASS"}
  },
  "hook6Acceptance": {"path": "<path>", "sha256": "<64 lowercase hex>"},
  "routerEvidenceManifest": {"path": "verification/testnet-readiness/ethereum-sepolia/router-abi/evidence-manifest.json", "sha256": "<64 lowercase hex>"},
  "forkEvidenceSha256": "<64 lowercase hex or null>",
  "preflightEvidenceSha256": "<64 lowercase hex or null>",
  "approvedStages": ["<explicit unique stage IDs>"],
  "notBefore": "<RFC3339>",
  "expiresAt": "<RFC3339>",
  "publicationApproved": false,
  "submissionApproved": false
}
```

`FORK_VERIFIED` requires non-null fork evidence; `AUTHORIZED_FOR_BROADCAST` additionally requires non-null preflight evidence, an explicit stage subset, and a separate matching broadcast authorization. Unknown keys, wildcards, and true publication/submission flags are invalid.

### 1.4 Status transitions and worked construct/validate fixture

Transitions are `DRAFT -> PROPOSED_FREEZE -> DESIGN_REVIEW_PASS -> IMPLEMENTATION_REVIEW_PASS -> ACCEPTED_FOR_EXECUTION -> FORK_VERIFIED -> AUTHORIZED_FOR_BROADCAST`. Execution stages then follow `SIMULATED -> SIGNING -> SUBMITTED -> INCLUDED -> READBACK_VERIFIED -> FINALIZED`; they never rewrite review bindings.

The following toy fixture exercises the complete one-way construction with real SHA-256 values over canonical JSON plus newline:

| Artifact | SHA-256 |
|---|---|
| proposed `{"schema":"ensemblelp.ethereum-sepolia.manifest.v2","status":"PROPOSED_FREEZE"}` | `113139d10732ccacf5917e303da6e339312880810fe78436ccd609fec6668c1d` |
| runnerSpec | `2fd789fb77f58a07ea2f01e6a2192a5089bde3e678e1bfffb225389c0eeee37c` |
| runnerQuality | `faf400955fb222c6f6e19b1eeaadfd488caeb4b7e15d5fb33f8ed1c083f5548f` |
| soliditySpec | `4c8a2cd9fe23aad203236cddbbb0bec2305f9b916c48f5f79b0c7f81e79eb714` |
| solidityQuality | `229a3d04e551df0f0bf0e2131c475de9396d2012e7e49b37b4c66bde2e15d5a4` |
| final with `finalizedFrom.proposedManifestSha256` | `947dbe6e0bfd79ecba443e5027e39dd438f231e0ed3669897fc04772e8968efb` |
| acceptance ledger binding proposed + final + all four reviews | `4b39a91b745cc2a3ae9d71a2bc038dd6756eae7d05d2f706ba0ad72ddb314d3b` |

Validation recomputes each hash, confirms the proposed bytes contain neither their own hash nor review hashes, confirms every review contains the proposed hash and null final hash, confirms the final contains only the backward proposed reference, and confirms only the ledger contains the final-plus-review join. The ledger hash is absent from its own bytes. There is no fixed point or self-reference.

## 2. IMPORTANT-01: Universal Router pre-implementation hard gate

The only authenticated resolution is the five-field tuple in `verification/HOOK-7-UNIVERSAL-ROUTER-ABI.md`. Before either writer starts, the coordinator must bind that document, its evidence manifest, and both source pins into the proposed manifest and fresh design PASS:

- runtime `0x3A9D48AB9751398BbFa63ad67599Bb04e4BdF98b`, chain `11155111`, SHA-256 `eb3c56c399548364f753d0e8a363dcdbc626127e3000fdc589e93d31f1513786`;
- Universal Router `6a43ced9f7caa7d35cac4bd4fa7da7cf7fc07a1f`; v4-periphery `39f762be4da8fdac49e1d1e067a44a98d3dfebbc`; v4-core submodule `b619b6718e31aa5b4fa0286520c455ceb950276d`;
- `execute(bytes,bytes[],uint256)`, selector `0x3593564c`, command `0x10`, actions `0x060c0f`;
- `ExactInputSingleParams = ((address,address,uint24,int24,address),bool,uint128,uint128,bytes)`;
- `minHopPriceX36=null`: the field is absent, not zero;
- `SETTLE_ALL=(inputCurrency,uint256 amountIn)`, `TAKE_ALL=(outputCurrency,uint256 amountOutMinimum)`;
- empty hookData, zero native value, output to the original external `execute` caller (deployer/recipient), with no recipient parameter.

Any inability to reauthenticate one encoding is `BLOCKED`. There is no six-field attempt, SDK fallback, alternate action order, two-argument execute fallback, or writer-selected encoding. The retained positive and negative exact-calldata fixtures are mandatory Writer A/B test inputs. Fork and live read-only simulations remain additional later gates.

## 3. IMPORTANT-02: exact typed values and calldata for all 39 stages

### 3.1 Frozen request, plan, rows, and derivations

The manifest directly contains the complete `AllocationRequest` and `AllocationPlan`, including every leg, position, probe, lambda, amount, quote value/budget/spend/residual, token residual, sqrt price, application tick, reserve, and source identity. `wholeRequestHash=keccak256(abi.encode(request))`; `wholePlanHash=keccak256(abi.encode(plan))`. `currentRows` equals `plan.legs[i].position` in order and `currentRowsHash=keccak256(abi.encode(chainId,poolId,router,currentRows))`.

- **S32:** calldata uses exactly those request/plan values and both whole hashes. Require `fixedCloseCap >= activationDeadline + 900` with checked arithmetic. On the actual receipt require `applyTimestamp <= activationDeadline`, `observationStartedAt == applyTimestamp`, `observationEndsAt == min(applyTimestamp + 900,fixedCloseCap)`, and exactly `observationEndsAt - observationStartedAt == 900`.
- **S35:** `positions=currentRows`. The complete request freezes owner, burn, supply, nonce, epoch, kind, inventory/support hashes, recipient, nonzero minima, false comparator update, and zero comparator mark. The authenticated S35 receipt's legs yield `residualRows[i] = (current salt/lower/upper, leg.liquidityAfter)`; never reuse pre-partial liquidity. `residualRowsHash` and post-state supply/nonce/support/inventory/cash are independently recomputed and bound.
- **S38:** `rows=partialExit.residualRows`, epoch 1, and minima from the removal oracle below. Require exact `taken0/taken1` and zero liquidity in every row.
- **S39:** complete cash-only request uses `inventoryKind=NONE`, empty positions, zero inventory hash, all remaining shares, post-S35/S38 nonce/support/supply/cash values, nonzero minima, false update, and zero mark. Require zero final supply and residual.
- **S25:** the ignored `int24` placeholder is exactly `0`; the third argument is the independently recomputed grid hash.

For a real run, dynamic values are frozen into the next-stage simulation from named manifest fields, authenticated prior receipts, and pinned readbacks at one block hash. Any derived-value drift invalidates simulation and broadcast. The example includes concrete complete requests/plans/rows and expected calldata or private reveal hashes for every stage.

### 3.2 IMPORTANT-04: operation-specific independent min-out oracles

For **S35 and S39**, independently recompute `reductionPrincipal{0,1}` and `cashClaimPay{0,1}` from pinned slot0, position fee growth, current/residual rows, supply/burn, authenticated receipts, and Router cash. The reviewed conservative policy is `PRINCIPAL_PLUS_CASH_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS`:

```text
expectedPayoutX = reductionPrincipalX + cashClaimPayX
minTokenXOut = floor(expectedPayoutX * 99 / 100) > 0
```

Attributable fees and donations are excluded from the floor, so the actual payout must be at least the independently expected principal-plus-cash value and the frozen minimum. Separately require exact actual `payout{0,1}`, residual rows/hashes, Router cash, collected/attributable fees, reduction principal, donations, supply, nonce, support, and claims/obligations. S35 must have positive attributable fees on both token legs; S39 is cash-only and does not require position fees. Residual is never the payout min-out oracle.

For **S38**, use `PRINCIPAL_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS`: independently compute residual-position principal `taken{0,1}`, set each minimum to `floor(takenX*99/100)>0`, require exact actual `taken{0,1}`, and require zero remaining liquidity. Fees/donations are separately reconciled, never substituted for `taken`.

## 4. IMPORTANT-03: descriptor-held per-run mutual exclusion

Before journal revalidation, every `simulate`, `broadcast`, resume, or completed-stage no-op opens the owned run directory by descriptor and a no-follow regular `run.lock` descriptor (`0600`, `O_CLOEXEC`) and acquires nonblocking exclusive `flock`. The descriptor is held across revalidation, `SIMULATED -> SIGNING`, signer invocation, submission, and initial receipt reconciliation through `READBACK_VERIFIED` or a durable failure/unknown-outcome record. It is never in `pass_fds`; only the protected password pipe descriptor is inherited.

A second process fails `LOCK_HELD` / exit 2 before any Keychain, signer, Forge, or transaction invocation. Atomic journal replacement remains necessary but is not the lock. A kernel crash releases the lock; a stale lock file alone never blocks or authorizes resume. Restart reconciles exact hash/sender/nonce/private artifacts before any new signature and never blindly deletes a lock or retries. A `READBACK_VERIFIED`/`FINALIZED` stage returns existing evidence with zero signer calls.

Required real OS-process controls (synthetic signer/RPC only, never live credentials):

1. Two processes race one run/stage behind a barrier: exactly one lock winner, one synthetic signer invocation, one synthetic transaction; the loser fails before a Keychain stub is entered.
2. Kill the winner after `SIGNING` and after `SUBMITTED`: the next process observes released kernel lock and reconciles without another signature; an untouched stale lock file is not treated as ownership.
3. Completed-stage no-op and two-process completed-stage race both produce zero signer invocations and zero new transactions.
4. Fork/exec inheritance inspection proves the lock descriptor is absent from signer children and the password read FD alone is present.

## 5. MINOR-01/02: example and exact 81-file source closure

The schema below and the non-executable example are normative shape fixtures. `sources.files` must equal exactly these 81 paths: the 47 files from `verification/HOOK-5B-REVIEW-MANIFEST-03.json`, 16 Writer A files, five Writer B files, `tools/vault_demo/abi_support.py`, four toolchain/dependency files, and eight review inputs. Omissions and additions fail before review or execution. The example's `sources.placeholders` lists only its 22 not-yet-created inputs (21 Writer files plus HOOK-6 final acceptance); any placeholder in a real proposed/final manifest is invalid.

```text
MATH.md
demo/local/evidence.json
protocol/NOTICE.md
protocol/dependencies.lock.json
protocol/foundry.toml
protocol/remappings.txt
protocol/script/DeployEthereumSepolia.s.sol
protocol/script/VerifyEthereumSepolia.s.sol
protocol/src/EnsembleHook.sol
protocol/src/EnsembleRouter.sol
protocol/src/EnsembleVault.sol
protocol/src/libraries/DirectExitComparatorMath.sol
protocol/src/libraries/DirectExitEvidence.sol
protocol/src/libraries/DirectExitExecution.sol
protocol/src/libraries/DirectExitLegacy.sol
protocol/src/libraries/Inventory.sol
protocol/src/libraries/ReturnAccounting.sol
protocol/src/types/DirectExitTypes.sol
protocol/src/types/VaultTypes.sol
protocol/test/fixtures/DirectExitAdversaries.sol
protocol/test/integration/DirectExitAuthorization.t.sol
protocol/test/integration/DirectExitComparator.t.sol
protocol/test/integration/DirectExitCrossFlow.t.sol
protocol/test/integration/DirectExitEvents.t.sol
protocol/test/integration/DirectExitFailureRecovery.t.sol
protocol/test/integration/DirectExitFuzzMatrix.t.sol
protocol/test/integration/DirectExitGas.t.sol
protocol/test/integration/DirectExitGasMatrix.t.sol
protocol/test/integration/DirectExitInventoryValidation.t.sol
protocol/test/integration/DirectExitLifecycle.t.sol
protocol/test/integration/DirectExitMixedDecimal.t.sol
protocol/test/integration/DirectExitNumericBoundary.t.sol
protocol/test/integration/DirectExitRecovery.t.sol
protocol/test/integration/DirectExitRepairBase.t.sol
protocol/test/integration/DirectExitRepairMatrix.t.sol
protocol/test/integration/DirectExitResidualMatrix.t.sol
protocol/test/integration/DirectExitRouterBoundary.t.sol
protocol/test/integration/TwoAssetDeposit.t.sol
protocol/test/integration/V4HarnessBase.t.sol
protocol/test/testnet/EthereumSepoliaDeployment.t.sol
protocol/test/testnet/EthereumSepoliaForkLifecycle.t.sol
protocol/test/testnet/EthereumSepoliaNegative.t.sol
protocol/test/unit/Inventory.t.sol
tools/demo/README.md
tools/demo/local_demo.py
tools/demo/test_local_demo.py
tools/testnet/README.md
tools/testnet/__init__.py
tools/testnet/artifacts.py
tools/testnet/ethereum_sepolia.py
tools/testnet/evidence.py
tools/testnet/journal.py
tools/testnet/keystore.py
tools/testnet/manifest.py
tools/testnet/plan.py
tools/testnet/rpc.py
tools/testnet/test_ethereum_sepolia_evidence.py
tools/testnet/test_ethereum_sepolia_journal.py
tools/testnet/test_ethereum_sepolia_keystore.py
tools/testnet/test_ethereum_sepolia_manifest.py
tools/testnet/test_ethereum_sepolia_plan.py
tools/testnet/test_ethereum_sepolia_rpc.py
tools/vault_demo/abi_support.py
verification/HOOK-5A-ACCEPTANCE.md
verification/HOOK-5A-REVIEW-MANIFEST-02.json
verification/HOOK-5B-DESIGN-REVIEW-04.md
verification/HOOK-5B-DESIGN.md
verification/HOOK-5B-IMPLEMENTATION.md
verification/HOOK-5B-REPAIR-01.md
verification/HOOK-5B-REPAIR-02.md
verification/HOOK-6-DEMO-REBIND-01.md
verification/HOOK-6-DEMO-REPAIR-02.md
verification/HOOK-6-DEMO-REPAIR-03.md
verification/HOOK-6-VAULT-DEMO-ACCEPTANCE.md
verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-03.json
verification/HOOK-7-ETHEREUM-SEPOLIA-READINESS.md
verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-02.md
verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-REVIEW.md
verification/HOOK-7-UNIVERSAL-ROUTER-ABI.md
verification/testnet-readiness/ethereum-sepolia/router-abi/evidence-manifest.json
verification/testnet-wallets.json
```

## 6. MINOR-03/04/05: observation, reveal secrecy, and one URL validator

The exact 900-second rule is normative in §3.1 and checked again on the S32 receipt; no capped shorter run may retain this scenario name.

For S29/S30, public simulations store only `encoding=private-domain-hash`, domain `ensemblelp.ethereum-sepolia.reveal-calldata.v1`, chain/Hook/epoch/curator/q hash, exact calldata SHA-256/Keccak-256, and nonsecret sender/nonce/target/value/gas metadata. They never store raw reveal calldata or salt. Broadcast re-reads the descriptor-held private reveals file, recomputes raw calldata privately, and compares both hashes without printing either secret. All Forge dry-run/broadcast artifacts containing reveal calldata remain in the private `0700` working copy. A synthetic canary test proves absence from every public record, journal, simulation, argv, environment, stdout/stderr, and sanitized evidence file. Commit calldata contains only the commitment and is not secret.

One strict nonsecret HTTPS validator is applied to both `chain.rpcUrl` and `--rpc-url` before any value is logged or passed to a child. It accepts only the exact reviewed public endpoint `https://ethereum-sepolia-rpc.publicnode.com` (optionally one literal trailing `/`, with the override required to byte-equal the manifest after that single declared comparison). It rejects whitespace/control characters, non-HTTPS, userinfo, every query, every fragment, credentials/tokens, percent-encoded hosts/paths, explicit non-443 ports, other hosts, IP literals, loopback, localhost, private/link-local/unspecified/reserved destinations, and DNS results that are not all globally routable. Rejection logs only `RPC_URL_REJECTED` and `manifest|override`, never the rejected value. A new endpoint requires a new reviewed manifest, not an override exception.

## 7. Normative Draft 2020-12 manifest schema

Cross-field rules in this document are equally normative. JSON must have recursively unique keys; unknown keys, floats, booleans as integers, malformed addresses/hex, noncanonical ABI values, and duplicate names/stages are invalid. `expectedCalldata.encoding=hex` requires `data`; `private-domain-hash` forbids `data` and requires `domain`. `PROPOSED_EXAMPLE_NON_EXECUTABLE` is forbidden for preflight, simulation, signing, and broadcast. `ACCEPTED_FOR_EXECUTION` requires non-null `finalizedFrom`; other statuses require null.

```json
{
  "$defs": {
    "address": {
      "pattern": "^0x[0-9a-fA-F]{40}$",
      "type": "string"
    },
    "allocationLeg": {
      "additionalProperties": false,
      "properties": {
        "amount0": {
          "$ref": "#/$defs/uint"
        },
        "amount1": {
          "$ref": "#/$defs/uint"
        },
        "position": {
          "$ref": "#/$defs/plannedPosition"
        },
        "probeLiquidity": {
          "$ref": "#/$defs/uint"
        },
        "quoteValue": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "position",
        "probeLiquidity",
        "amount0",
        "amount1",
        "quoteValue"
      ],
      "type": "object"
    },
    "allocationPlan": {
      "additionalProperties": false,
      "properties": {
        "applicationTick": {
          "type": "integer"
        },
        "lambdaWad": {
          "$ref": "#/$defs/uint"
        },
        "legs": {
          "items": {
            "$ref": "#/$defs/allocationLeg"
          },
          "maxItems": 5,
          "minItems": 5,
          "type": "array"
        },
        "quoteBudget": {
          "$ref": "#/$defs/uint"
        },
        "quoteResidual": {
          "$ref": "#/$defs/uint"
        },
        "quoteSpend": {
          "$ref": "#/$defs/uint"
        },
        "reserved0": {
          "$ref": "#/$defs/uint"
        },
        "reserved1": {
          "$ref": "#/$defs/uint"
        },
        "sourceIdentity": {
          "$ref": "#/$defs/bytes32"
        },
        "sqrtPriceX96": {
          "$ref": "#/$defs/uint"
        },
        "token0Residual": {
          "$ref": "#/$defs/uint"
        },
        "token1Residual": {
          "$ref": "#/$defs/uint"
        },
        "totalAmount0": {
          "$ref": "#/$defs/uint"
        },
        "totalAmount1": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "legs",
        "lambdaWad",
        "totalAmount0",
        "totalAmount1",
        "quoteBudget",
        "quoteSpend",
        "quoteResidual",
        "token0Residual",
        "token1Residual",
        "sqrtPriceX96",
        "applicationTick",
        "reserved0",
        "reserved1",
        "sourceIdentity"
      ],
      "type": "object"
    },
    "allocationRequest": {
      "additionalProperties": false,
      "properties": {
        "available0": {
          "$ref": "#/$defs/uint"
        },
        "available1": {
          "$ref": "#/$defs/uint"
        },
        "mark0": {
          "$ref": "#/$defs/uint"
        },
        "mark1": {
          "$ref": "#/$defs/uint"
        },
        "markDecimals": {
          "const": 18
        },
        "markTimestamp": {
          "minimum": 1,
          "type": "integer"
        },
        "maxMarkAge": {
          "minimum": 1,
          "type": "integer"
        },
        "qWad": {
          "items": {
            "$ref": "#/$defs/uint"
          },
          "maxItems": 5,
          "minItems": 5,
          "type": "array"
        },
        "quoteDecimals": {
          "const": 18
        },
        "reserved0": {
          "$ref": "#/$defs/uint"
        },
        "reserved1": {
          "$ref": "#/$defs/uint"
        },
        "sourceIdentity": {
          "$ref": "#/$defs/bytes32"
        }
      },
      "required": [
        "qWad",
        "available0",
        "available1",
        "reserved0",
        "reserved1",
        "mark0",
        "mark1",
        "markDecimals",
        "quoteDecimals",
        "markTimestamp",
        "maxMarkAge",
        "sourceIdentity"
      ],
      "type": "object"
    },
    "artifact": {
      "additionalProperties": false,
      "properties": {
        "abiSha256": {
          "$ref": "#/$defs/sha256"
        },
        "creationTemplateSha256": {
          "$ref": "#/$defs/sha256"
        },
        "path": {
          "$ref": "#/$defs/path"
        },
        "runtimeTemplateSha256": {
          "$ref": "#/$defs/sha256"
        },
        "sha256": {
          "$ref": "#/$defs/sha256"
        }
      },
      "required": [
        "path",
        "sha256",
        "abiSha256",
        "creationTemplateSha256",
        "runtimeTemplateSha256"
      ],
      "type": "object"
    },
    "bytes32": {
      "pattern": "^0x[0-9a-fA-F]{64}$",
      "type": "string"
    },
    "canonicalContract": {
      "additionalProperties": false,
      "properties": {
        "address": {
          "$ref": "#/$defs/address"
        },
        "runtimeKeccak256": {
          "$ref": "#/$defs/bytes32"
        },
        "runtimeSha256": {
          "$ref": "#/$defs/sha256"
        }
      },
      "required": [
        "address",
        "runtimeSha256",
        "runtimeKeccak256"
      ],
      "type": "object"
    },
    "commonMark": {
      "additionalProperties": false,
      "properties": {
        "mark0": {
          "$ref": "#/$defs/uint"
        },
        "mark1": {
          "$ref": "#/$defs/uint"
        },
        "markDecimals": {
          "maximum": 255,
          "minimum": 0,
          "type": "integer"
        },
        "maxAge": {
          "minimum": 0,
          "type": "integer"
        },
        "observedAt": {
          "minimum": 0,
          "type": "integer"
        },
        "quoteDecimals": {
          "maximum": 255,
          "minimum": 0,
          "type": "integer"
        },
        "sourceIdentity": {
          "$ref": "#/$defs/bytes32"
        }
      },
      "required": [
        "mark0",
        "mark1",
        "markDecimals",
        "quoteDecimals",
        "sourceIdentity",
        "observedAt",
        "maxAge"
      ],
      "type": "object"
    },
    "deployment": {
      "additionalProperties": false,
      "properties": {
        "address": {
          "$ref": "#/$defs/address"
        },
        "artifact": {
          "minLength": 1,
          "type": "string"
        },
        "constructorArgs": {
          "$ref": "#/$defs/hex"
        },
        "creationInputSha256": {
          "$ref": "#/$defs/sha256"
        },
        "kind": {
          "enum": [
            "CREATE",
            "CREATE2_FACTORY"
          ]
        },
        "nonce": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "artifact",
        "kind",
        "address",
        "nonce",
        "constructorArgs",
        "creationInputSha256"
      ],
      "type": "object"
    },
    "exitOracle": {
      "additionalProperties": false,
      "properties": {
        "cashClaimPay0": {
          "$ref": "#/$defs/uint"
        },
        "cashClaimPay1": {
          "$ref": "#/$defs/uint"
        },
        "expectedPayout0": {
          "$ref": "#/$defs/uint"
        },
        "expectedPayout1": {
          "$ref": "#/$defs/uint"
        },
        "minToken0Out": {
          "$ref": "#/$defs/uint"
        },
        "minToken1Out": {
          "$ref": "#/$defs/uint"
        },
        "pinnedSqrtPriceX96": {
          "$ref": "#/$defs/uint"
        },
        "policy": {
          "const": "PRINCIPAL_PLUS_CASH_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS"
        },
        "positiveAttributableFeesRequired": {
          "type": "boolean"
        },
        "preExitFreeCash0": {
          "$ref": "#/$defs/uint"
        },
        "preExitFreeCash1": {
          "$ref": "#/$defs/uint"
        },
        "reductionPrincipal0": {
          "$ref": "#/$defs/uint"
        },
        "reductionPrincipal1": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "policy",
        "pinnedSqrtPriceX96",
        "preExitFreeCash0",
        "preExitFreeCash1",
        "reductionPrincipal0",
        "reductionPrincipal1",
        "cashClaimPay0",
        "cashClaimPay1",
        "expectedPayout0",
        "expectedPayout1",
        "minToken0Out",
        "minToken1Out",
        "positiveAttributableFeesRequired"
      ],
      "type": "object"
    },
    "expectedCalldata": {
      "additionalProperties": false,
      "properties": {
        "data": {
          "$ref": "#/$defs/hex"
        },
        "domain": {
          "minLength": 1,
          "type": "string"
        },
        "encoding": {
          "enum": [
            "hex",
            "private-domain-hash"
          ]
        },
        "keccak256": {
          "$ref": "#/$defs/bytes32"
        },
        "sha256": {
          "$ref": "#/$defs/sha256"
        }
      },
      "required": [
        "encoding",
        "sha256",
        "keccak256"
      ],
      "type": "object"
    },
    "hex": {
      "pattern": "^0x(?:[0-9a-fA-F]{2})*$",
      "type": "string"
    },
    "path": {
      "pattern": "^(?!/)(?!.*(?:^|/)\\.\\.(?:/|$)).+$",
      "type": "string"
    },
    "plannedPosition": {
      "additionalProperties": false,
      "properties": {
        "liquidity": {
          "$ref": "#/$defs/uint"
        },
        "lower": {
          "maximum": 887272,
          "minimum": -887272,
          "type": "integer"
        },
        "salt": {
          "$ref": "#/$defs/bytes32"
        },
        "upper": {
          "maximum": 887272,
          "minimum": -887272,
          "type": "integer"
        }
      },
      "required": [
        "salt",
        "lower",
        "upper",
        "liquidity"
      ],
      "type": "object"
    },
    "postExitState": {
      "additionalProperties": false,
      "properties": {
        "cash0": {
          "$ref": "#/$defs/uint"
        },
        "cash1": {
          "$ref": "#/$defs/uint"
        },
        "inventoryHash": {
          "$ref": "#/$defs/bytes32"
        },
        "nextExitNonce": {
          "minimum": 0,
          "type": "integer"
        },
        "supportHash": {
          "$ref": "#/$defs/bytes32"
        },
        "supportVersion": {
          "minimum": 0,
          "type": "integer"
        },
        "totalSupply": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "totalSupply",
        "nextExitNonce",
        "supportVersion",
        "inventoryHash",
        "supportHash",
        "cash0",
        "cash1"
      ],
      "type": "object"
    },
    "removalOracle": {
      "additionalProperties": false,
      "properties": {
        "minToken0Out": {
          "$ref": "#/$defs/uint"
        },
        "minToken1Out": {
          "$ref": "#/$defs/uint"
        },
        "pinnedSqrtPriceX96": {
          "$ref": "#/$defs/uint"
        },
        "policy": {
          "const": "PRINCIPAL_99_PERCENT_EXCLUDING_FEES_AND_DONATIONS"
        },
        "taken0": {
          "$ref": "#/$defs/uint"
        },
        "taken1": {
          "$ref": "#/$defs/uint"
        },
        "zeroLiquidity": {
          "const": true
        }
      },
      "required": [
        "policy",
        "pinnedSqrtPriceX96",
        "taken0",
        "taken1",
        "minToken0Out",
        "minToken1Out",
        "zeroLiquidity"
      ],
      "type": "object"
    },
    "review": {
      "additionalProperties": false,
      "properties": {
        "path": {
          "$ref": "#/$defs/path"
        },
        "sha256": {
          "$ref": "#/$defs/sha256"
        }
      },
      "required": [
        "path",
        "sha256"
      ],
      "type": "object"
    },
    "rfc3339": {
      "format": "date-time",
      "type": "string"
    },
    "sha256": {
      "pattern": "^[0-9a-f]{64}$",
      "type": "string"
    },
    "signer": {
      "additionalProperties": false,
      "properties": {
        "address": {
          "$ref": "#/$defs/address"
        },
        "foundryAccount": {
          "minLength": 1,
          "type": "string"
        },
        "keychainAccount": {
          "minLength": 1,
          "type": "string"
        },
        "keychainService": {
          "minLength": 1,
          "type": "string"
        },
        "keystore": {
          "minLength": 1,
          "type": "string"
        },
        "startNonce": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "address",
        "foundryAccount",
        "keystore",
        "keychainService",
        "keychainAccount",
        "startNonce"
      ],
      "type": "object"
    },
    "stage": {
      "additionalProperties": false,
      "properties": {
        "dependsOn": {
          "items": {
            "type": "string"
          },
          "type": "array",
          "uniqueItems": true
        },
        "expectedCalldata": {
          "$ref": "#/$defs/expectedCalldata"
        },
        "from": {
          "$ref": "#/$defs/address"
        },
        "id": {
          "pattern": "^S[0-9]{2}\\.[a-zA-Z0-9.-]+$",
          "type": "string"
        },
        "nonce": {
          "$ref": "#/$defs/uint"
        },
        "operation": {
          "enum": [
            "deploy-library",
            "deploy-token",
            "deploy-router",
            "deploy-scoring",
            "deploy-hook",
            "set-hook",
            "deploy-vault",
            "set-vault",
            "initialize-pool",
            "mint",
            "approve-vault",
            "approve-permit2",
            "permit2-approve-router",
            "deposit",
            "open-epoch",
            "commit",
            "begin-reveal",
            "reveal",
            "lock-cohort",
            "apply-five-range",
            "swap",
            "partial-exit",
            "request-close",
            "finalize",
            "remove-five-range",
            "full-exit"
          ]
        },
        "senderRole": {
          "enum": [
            "deployer",
            "curatorA",
            "curatorB"
          ]
        },
        "to": {
          "anyOf": [
            {
              "$ref": "#/$defs/address"
            },
            {
              "type": "null"
            }
          ]
        },
        "typedOperation": {
          "type": "object"
        },
        "value": {
          "const": "0"
        }
      },
      "required": [
        "id",
        "operation",
        "senderRole",
        "dependsOn",
        "from",
        "to",
        "nonce",
        "value",
        "typedOperation",
        "expectedCalldata"
      ],
      "type": "object"
    },
    "uint": {
      "pattern": "^(0|[1-9][0-9]*)$",
      "type": "string"
    },
    "vaultExitRequest": {
      "additionalProperties": false,
      "properties": {
        "comparatorMark": {
          "$ref": "#/$defs/commonMark"
        },
        "epoch": {
          "const": 1
        },
        "expectedInventoryHash": {
          "$ref": "#/$defs/bytes32"
        },
        "expectedNonce": {
          "minimum": 0,
          "type": "integer"
        },
        "expectedSupportHash": {
          "$ref": "#/$defs/bytes32"
        },
        "expectedTotalSupply": {
          "$ref": "#/$defs/uint"
        },
        "inventoryKind": {
          "maximum": 2,
          "minimum": 0,
          "type": "integer"
        },
        "minToken0Out": {
          "$ref": "#/$defs/uint"
        },
        "minToken1Out": {
          "$ref": "#/$defs/uint"
        },
        "positions": {
          "items": {
            "$ref": "#/$defs/plannedPosition"
          },
          "maxItems": 5,
          "type": "array"
        },
        "recipient": {
          "$ref": "#/$defs/address"
        },
        "shareOwner": {
          "$ref": "#/$defs/address"
        },
        "sharesBurned": {
          "$ref": "#/$defs/uint"
        },
        "updateComparator": {
          "const": false
        }
      },
      "required": [
        "shareOwner",
        "sharesBurned",
        "expectedTotalSupply",
        "expectedNonce",
        "epoch",
        "inventoryKind",
        "positions",
        "expectedInventoryHash",
        "expectedSupportHash",
        "recipient",
        "minToken0Out",
        "minToken1Out",
        "updateComparator",
        "comparatorMark"
      ],
      "type": "object"
    }
  },
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "additionalProperties": false,
  "properties": {
    "artifacts": {
      "additionalProperties": {
        "$ref": "#/$defs/artifact"
      },
      "maxProperties": 12,
      "minProperties": 12,
      "propertyNames": {
        "enum": [
          "ForecastValidation",
          "FiveRangeAllocationExecution",
          "DirectExitExecution",
          "DirectExitLegacy",
          "DirectExitEvidenceLib",
          "DirectExitComparatorMath",
          "TokenA",
          "TokenB",
          "EnsembleRouter",
          "EnsembleScoring",
          "EnsembleHook",
          "EnsembleVault"
        ]
      },
      "type": "object"
    },
    "broadcastAuthorizationPath": {
      "const": "verification/HOOK-7-ETHEREUM-SEPOLIA-BROADCAST-AUTHORIZATION.json"
    },
    "chain": {
      "additionalProperties": false,
      "properties": {
        "canonical": {
          "additionalProperties": false,
          "properties": {
            "Create2Proxy": {
              "$ref": "#/$defs/canonicalContract"
            },
            "Permit2": {
              "$ref": "#/$defs/canonicalContract"
            },
            "PoolManager": {
              "$ref": "#/$defs/canonicalContract"
            },
            "StateView": {
              "$ref": "#/$defs/canonicalContract"
            },
            "UniversalRouter": {
              "$ref": "#/$defs/canonicalContract"
            }
          },
          "required": [
            "PoolManager",
            "StateView",
            "UniversalRouter",
            "Permit2",
            "Create2Proxy"
          ],
          "type": "object"
        },
        "chainId": {
          "const": 11155111
        },
        "name": {
          "const": "Ethereum Sepolia"
        },
        "officialCreate2Url": {
          "const": "https://book.getfoundry.sh/guides/deterministic-deployments-using-create2"
        },
        "officialDeploymentsUrl": {
          "const": "https://developers.uniswap.org/docs/protocols/v4/deployments"
        },
        "officialHookDeploymentUrl": {
          "const": "https://developers.uniswap.org/docs/protocols/v4/guides/hooks/hook-deployment"
        },
        "referenceBlock": {
          "additionalProperties": false,
          "properties": {
            "hash": {
              "$ref": "#/$defs/bytes32"
            },
            "number": {
              "minimum": 0,
              "type": "integer"
            },
            "timestamp": {
              "minimum": 0,
              "type": "integer"
            }
          },
          "required": [
            "number",
            "hash",
            "timestamp"
          ],
          "type": "object"
        },
        "rpcUrl": {
          "const": "https://ethereum-sepolia-rpc.publicnode.com"
        }
      },
      "required": [
        "name",
        "chainId",
        "rpcUrl",
        "officialDeploymentsUrl",
        "officialHookDeploymentUrl",
        "officialCreate2Url",
        "referenceBlock",
        "canonical"
      ],
      "type": "object"
    },
    "createdAt": {
      "$ref": "#/$defs/rfc3339"
    },
    "deployments": {
      "additionalProperties": {
        "$ref": "#/$defs/deployment"
      },
      "maxProperties": 12,
      "minProperties": 12,
      "propertyNames": {
        "enum": [
          "ForecastValidation",
          "FiveRangeAllocationExecution",
          "DirectExitExecution",
          "DirectExitLegacy",
          "DirectExitEvidenceLib",
          "DirectExitComparatorMath",
          "TokenA",
          "TokenB",
          "EnsembleRouter",
          "EnsembleScoring",
          "EnsembleHook",
          "EnsembleVault"
        ]
      },
      "type": "object"
    },
    "hook": {
      "additionalProperties": false,
      "properties": {
        "afterSwapFlag": {
          "const": 64
        },
        "allHookMask": {
          "const": 16383
        },
        "factory": {
          "$ref": "#/$defs/address"
        },
        "initCodeHash": {
          "$ref": "#/$defs/bytes32"
        },
        "maxMiningAttempts": {
          "const": 1000000
        },
        "miningAttempts": {
          "minimum": 1,
          "type": "integer"
        },
        "predictedAddress": {
          "$ref": "#/$defs/address"
        },
        "salt": {
          "$ref": "#/$defs/bytes32"
        }
      },
      "required": [
        "factory",
        "allHookMask",
        "afterSwapFlag",
        "salt",
        "initCodeHash",
        "predictedAddress",
        "miningAttempts",
        "maxMiningAttempts"
      ],
      "type": "object"
    },
    "libraries": {
      "items": {
        "additionalProperties": false,
        "properties": {
          "dependsOn": {
            "items": {
              "type": "string"
            },
            "type": "array",
            "uniqueItems": true
          },
          "name": {
            "type": "string"
          },
          "stage": {
            "type": "string"
          }
        },
        "required": [
          "name",
          "stage",
          "dependsOn"
        ],
        "type": "object"
      },
      "maxItems": 6,
      "minItems": 6,
      "type": "array"
    },
    "lifecycle": {
      "additionalProperties": false,
      "properties": {
        "allocationMark": {
          "$ref": "#/$defs/commonMark"
        },
        "allocationPlan": {
          "$ref": "#/$defs/allocationPlan"
        },
        "allocationRequest": {
          "$ref": "#/$defs/allocationRequest"
        },
        "claims": {
          "maxItems": 0,
          "type": "array"
        },
        "config": {
          "additionalProperties": false,
          "properties": {
            "activationDeadline": {
              "minimum": 1,
              "type": "integer"
            },
            "callbackGracePeriod": {
              "const": 120
            },
            "centralHalfWidth": {
              "const": 120
            },
            "commitDuration": {
              "const": 600
            },
            "fixedCloseCap": {
              "minimum": 1,
              "type": "integer"
            },
            "observationDuration": {
              "const": 900
            },
            "passiveAnchorWad": {
              "$ref": "#/$defs/uint"
            },
            "revealDuration": {
              "const": 600
            },
            "tickSecondsPackingSafety": {
              "const": 1
            },
            "tickSpacing": {
              "const": 60
            }
          },
          "required": [
            "commitDuration",
            "revealDuration",
            "observationDuration",
            "activationDeadline",
            "fixedCloseCap",
            "callbackGracePeriod",
            "tickSpacing",
            "centralHalfWidth",
            "passiveAnchorWad",
            "tickSecondsPackingSafety"
          ],
          "type": "object"
        },
        "currentRows": {
          "items": {
            "$ref": "#/$defs/plannedPosition"
          },
          "maxItems": 5,
          "minItems": 5,
          "type": "array"
        },
        "currentRowsHash": {
          "$ref": "#/$defs/bytes32"
        },
        "depositMark": {
          "$ref": "#/$defs/commonMark"
        },
        "epoch": {
          "const": 1
        },
        "forecastA": {
          "$ref": "#/properties/lifecycle/properties/forecastB"
        },
        "forecastB": {
          "additionalProperties": false,
          "properties": {
            "qWad": {
              "items": {
                "$ref": "#/$defs/uint"
              },
              "maxItems": 5,
              "minItems": 5,
              "type": "array"
            },
            "saltRef": {
              "minLength": 1,
              "type": "string"
            }
          },
          "required": [
            "qWad",
            "saltRef"
          ],
          "type": "object"
        },
        "fullExit": {
          "additionalProperties": false,
          "properties": {
            "burnRule": {
              "const": "totalSupply"
            },
            "independentOracle": {
              "$ref": "#/$defs/exitOracle"
            },
            "postState": {
              "$ref": "#/$defs/postExitState"
            },
            "request": {
              "$ref": "#/$defs/vaultExitRequest"
            }
          },
          "required": [
            "burnRule",
            "request",
            "independentOracle",
            "postState"
          ],
          "type": "object"
        },
        "generation": {
          "const": 1
        },
        "obligations": {
          "maxItems": 0,
          "type": "array"
        },
        "openingReferenceTickPlaceholder": {
          "const": 0
        },
        "partialExit": {
          "additionalProperties": false,
          "properties": {
            "burnRule": {
              "const": "floor(totalSupply/4)"
            },
            "independentOracle": {
              "$ref": "#/$defs/exitOracle"
            },
            "postState": {
              "$ref": "#/$defs/postExitState"
            },
            "request": {
              "$ref": "#/$defs/vaultExitRequest"
            },
            "residualRows": {
              "items": {
                "$ref": "#/$defs/plannedPosition"
              },
              "maxItems": 5,
              "minItems": 5,
              "type": "array"
            },
            "residualRowsHash": {
              "$ref": "#/$defs/bytes32"
            }
          },
          "required": [
            "burnRule",
            "request",
            "independentOracle",
            "residualRows",
            "residualRowsHash",
            "postState"
          ],
          "type": "object"
        },
        "removeFiveRange": {
          "additionalProperties": false,
          "properties": {
            "epoch": {
              "const": 1
            },
            "independentOracle": {
              "$ref": "#/$defs/removalOracle"
            },
            "minToken0Out": {
              "$ref": "#/$defs/uint"
            },
            "minToken1Out": {
              "$ref": "#/$defs/uint"
            },
            "rows": {
              "items": {
                "$ref": "#/$defs/plannedPosition"
              },
              "maxItems": 5,
              "minItems": 5,
              "type": "array"
            }
          },
          "required": [
            "epoch",
            "rows",
            "minToken0Out",
            "minToken1Out",
            "independentOracle"
          ],
          "type": "object"
        },
        "scenario": {
          "const": "k5-two-curator-partial-full-v1"
        },
        "swaps": {
          "items": {
            "additionalProperties": false,
            "properties": {
              "amountIn": {
                "$ref": "#/$defs/uint"
              },
              "amountOutMinimum": {
                "$ref": "#/$defs/uint"
              },
              "deadline": {
                "minimum": 1,
                "type": "integer"
              },
              "zeroForOne": {
                "type": "boolean"
              }
            },
            "required": [
              "zeroForOne",
              "amountIn",
              "amountOutMinimum",
              "deadline"
            ],
            "type": "object"
          },
          "maxItems": 2,
          "minItems": 2,
          "type": "array"
        },
        "wholePlanHash": {
          "$ref": "#/$defs/bytes32"
        },
        "wholeRequestHash": {
          "$ref": "#/$defs/bytes32"
        }
      },
      "required": [
        "scenario",
        "epoch",
        "generation",
        "config",
        "openingReferenceTickPlaceholder",
        "forecastA",
        "forecastB",
        "depositMark",
        "allocationMark",
        "allocationRequest",
        "allocationPlan",
        "wholeRequestHash",
        "wholePlanHash",
        "currentRows",
        "currentRowsHash",
        "swaps",
        "partialExit",
        "removeFiveRange",
        "fullExit",
        "claims",
        "obligations"
      ],
      "type": "object"
    },
    "limitations": {
      "items": {
        "minLength": 1,
        "type": "string"
      },
      "minItems": 9,
      "type": "array",
      "uniqueItems": true
    },
    "manifestId": {
      "minLength": 1,
      "type": "string"
    },
    "policies": {
      "additionalProperties": false,
      "properties": {
        "absoluteMaxFeePerGasWei": {
          "$ref": "#/$defs/uint"
        },
        "absoluteMaxPriorityFeePerGasWei": {
          "$ref": "#/$defs/uint"
        },
        "baseFeeHeadroomBps": {
          "const": 40000
        },
        "finalityTimeoutSeconds": {
          "minimum": 1,
          "type": "integer"
        },
        "gasLimitHeadroomBps": {
          "const": 12000
        },
        "maxBlockGasShareBps": {
          "const": 1000
        },
        "maxCuratorCostWei": {
          "$ref": "#/$defs/uint"
        },
        "maxDeployerCostWei": {
          "$ref": "#/$defs/uint"
        },
        "maxGasPerTransaction": {
          "$ref": "#/$defs/uint"
        },
        "minDeployerRemainingWei": {
          "$ref": "#/$defs/uint"
        },
        "priorityFeeHeadroomBps": {
          "const": 30000
        },
        "receiptTimeoutSeconds": {
          "minimum": 1,
          "type": "integer"
        }
      },
      "required": [
        "gasLimitHeadroomBps",
        "baseFeeHeadroomBps",
        "priorityFeeHeadroomBps",
        "absoluteMaxFeePerGasWei",
        "absoluteMaxPriorityFeePerGasWei",
        "maxGasPerTransaction",
        "maxBlockGasShareBps",
        "maxDeployerCostWei",
        "maxCuratorCostWei",
        "minDeployerRemainingWei",
        "receiptTimeoutSeconds",
        "finalityTimeoutSeconds"
      ],
      "type": "object"
    },
    "pool": {
      "additionalProperties": false,
      "properties": {
        "currency0": {
          "$ref": "#/$defs/address"
        },
        "currency1": {
          "$ref": "#/$defs/address"
        },
        "fee": {
          "const": 3000
        },
        "gridHash": {
          "$ref": "#/$defs/bytes32"
        },
        "openingTick": {
          "const": -120
        },
        "poolId": {
          "$ref": "#/$defs/bytes32"
        },
        "rosterHash": {
          "$ref": "#/$defs/bytes32"
        },
        "sqrtPriceX96": {
          "$ref": "#/$defs/uint"
        },
        "tickSpacing": {
          "const": 60
        }
      },
      "required": [
        "currency0",
        "currency1",
        "fee",
        "tickSpacing",
        "openingTick",
        "sqrtPriceX96",
        "gridHash",
        "poolId",
        "rosterHash"
      ],
      "type": "object"
    },
    "reviewBinding": {
      "additionalProperties": false,
      "properties": {
        "acceptanceLedgerPath": {
          "const": "verification/HOOK-7-ETHEREUM-SEPOLIA-EXECUTION-ACCEPTANCE.json"
        },
        "finalExecutionManifestReviewHashesEmbedded": {
          "const": false
        },
        "finalizedFrom": {
          "anyOf": [
            {
              "type": "null"
            },
            {
              "additionalProperties": false,
              "properties": {
                "proposedManifestPath": {
                  "$ref": "#/$defs/path"
                },
                "proposedManifestSha256": {
                  "$ref": "#/$defs/sha256"
                }
              },
              "required": [
                "proposedManifestPath",
                "proposedManifestSha256"
              ],
              "type": "object"
            }
          ]
        },
        "hook6Acceptance": {
          "$ref": "#/$defs/review"
        },
        "hook6ProductionManifest": {
          "$ref": "#/$defs/review"
        },
        "proposedHashAlgorithm": {
          "const": "SHA256_EXACT_FILE_BYTES"
        },
        "reviewPaths": {
          "items": {
            "pattern": "^verification/HOOK-7-ETHEREUM-SEPOLIA-(RUNNER|SOLIDITY)-(SPEC|QUALITY)-REVIEW\\.md$",
            "type": "string"
          },
          "maxItems": 4,
          "minItems": 4,
          "type": "array",
          "uniqueItems": true
        },
        "writerReviewsEmbedded": {
          "const": false
        }
      },
      "required": [
        "proposedHashAlgorithm",
        "writerReviewsEmbedded",
        "reviewPaths",
        "finalExecutionManifestReviewHashesEmbedded",
        "acceptanceLedgerPath",
        "hook6Acceptance",
        "hook6ProductionManifest",
        "finalizedFrom"
      ],
      "type": "object"
    },
    "revision": {
      "const": 2
    },
    "roles": {
      "additionalProperties": false,
      "properties": {
        "curatorOrder": {
          "items": {
            "$ref": "#/$defs/address"
          },
          "maxItems": 2,
          "minItems": 2,
          "type": "array"
        },
        "depositor": {
          "$ref": "#/$defs/address"
        },
        "owner": {
          "$ref": "#/$defs/address"
        },
        "recipient": {
          "$ref": "#/$defs/address"
        },
        "shareOwner": {
          "$ref": "#/$defs/address"
        },
        "swapper": {
          "$ref": "#/$defs/address"
        },
        "weights": {
          "items": {
            "$ref": "#/$defs/uint"
          },
          "maxItems": 2,
          "minItems": 2,
          "type": "array"
        }
      },
      "required": [
        "owner",
        "swapper",
        "depositor",
        "shareOwner",
        "recipient",
        "curatorOrder",
        "weights"
      ],
      "type": "object"
    },
    "schema": {
      "const": "ensemblelp.ethereum-sepolia.manifest.v2"
    },
    "signers": {
      "additionalProperties": false,
      "properties": {
        "curatorA": {
          "$ref": "#/$defs/signer"
        },
        "curatorB": {
          "$ref": "#/$defs/signer"
        },
        "deployer": {
          "$ref": "#/$defs/signer"
        }
      },
      "required": [
        "deployer",
        "curatorA",
        "curatorB"
      ],
      "type": "object"
    },
    "sources": {
      "additionalProperties": false,
      "properties": {
        "files": {
          "additionalProperties": {
            "$ref": "#/$defs/sha256"
          },
          "maxProperties": 81,
          "minProperties": 81,
          "propertyNames": {
            "$ref": "#/$defs/path"
          },
          "type": "object"
        },
        "placeholders": {
          "items": {
            "$ref": "#/$defs/path"
          },
          "type": "array",
          "uniqueItems": true
        },
        "requiredSet": {
          "const": "hook-7-source-closure-81-v1"
        },
        "root": {
          "const": "."
        },
        "rootHash": {
          "$ref": "#/$defs/sha256"
        }
      },
      "required": [
        "root",
        "requiredSet",
        "rootHash",
        "files",
        "placeholders"
      ],
      "type": "object"
    },
    "stages": {
      "items": {
        "$ref": "#/$defs/stage"
      },
      "maxItems": 39,
      "minItems": 39,
      "type": "array"
    },
    "status": {
      "enum": [
        "PROPOSED_EXAMPLE_NON_EXECUTABLE",
        "PROPOSED_FREEZE",
        "ACCEPTED_FOR_EXECUTION"
      ]
    },
    "tokens": {
      "additionalProperties": false,
      "properties": {
        "depositAmount": {
          "$ref": "#/$defs/uint"
        },
        "depositMinShares": {
          "$ref": "#/$defs/uint"
        },
        "instances": {
          "items": {
            "additionalProperties": false,
            "properties": {
              "decimals": {
                "const": 18
              },
              "deployment": {
                "enum": [
                  "TokenA",
                  "TokenB"
                ]
              },
              "name": {
                "type": "string"
              },
              "symbol": {
                "type": "string"
              }
            },
            "required": [
              "deployment",
              "name",
              "symbol",
              "decimals"
            ],
            "type": "object"
          },
          "maxItems": 2,
          "minItems": 2,
          "type": "array"
        },
        "mintAmount": {
          "$ref": "#/$defs/uint"
        }
      },
      "required": [
        "mintAmount",
        "depositAmount",
        "depositMinShares",
        "instances"
      ],
      "type": "object"
    },
    "toolchain": {
      "additionalProperties": false,
      "properties": {
        "dependencyLockSha256": {
          "$ref": "#/$defs/sha256"
        },
        "evmVersion": {
          "const": "cancun"
        },
        "ffi": {
          "const": false
        },
        "forge": {
          "const": "1.5.0-stable"
        },
        "forgeCommit": {
          "const": "1c57854462289b2e71ee7654cd6666217ed86ffd"
        },
        "foundryTomlSha256": {
          "$ref": "#/$defs/sha256"
        },
        "optimizerRuns": {
          "const": 200
        },
        "remappingsSha256": {
          "$ref": "#/$defs/sha256"
        },
        "solc": {
          "const": "0.8.26"
        },
        "viaIr": {
          "const": true
        }
      },
      "required": [
        "forge",
        "forgeCommit",
        "solc",
        "evmVersion",
        "viaIr",
        "optimizerRuns",
        "ffi",
        "dependencyLockSha256",
        "foundryTomlSha256",
        "remappingsSha256"
      ],
      "type": "object"
    },
    "universalRouter": {
      "additionalProperties": false,
      "properties": {
        "abiResolutionPath": {
          "const": "verification/HOOK-7-UNIVERSAL-ROUTER-ABI.md"
        },
        "abiResolutionSha256": {
          "$ref": "#/$defs/sha256"
        },
        "actions": {
          "additionalProperties": false,
          "properties": {
            "settleAll": {
              "const": "0x0c"
            },
            "swapExactInSingle": {
              "const": "0x06"
            },
            "takeAll": {
              "const": "0x0f"
            }
          },
          "required": [
            "swapExactInSingle",
            "settleAll",
            "takeAll"
          ],
          "type": "object"
        },
        "commandV4Swap": {
          "const": "0x10"
        },
        "evidenceManifestPath": {
          "const": "verification/testnet-readiness/ethereum-sepolia/router-abi/evidence-manifest.json"
        },
        "evidenceManifestSha256": {
          "$ref": "#/$defs/sha256"
        },
        "exactInputSingleType": {
          "const": "((address,address,uint24,int24,address),bool,uint128,uint128,bytes)"
        },
        "executeSelector": {
          "const": "0x3593564c"
        },
        "executeSignature": {
          "const": "execute(bytes,bytes[],uint256)"
        },
        "fixturesPath": {
          "const": "verification/testnet-readiness/ethereum-sepolia/router-abi/router-calldata-fixtures.json"
        },
        "fixturesSha256": {
          "$ref": "#/$defs/sha256"
        },
        "hookData": {
          "const": "0x"
        },
        "minHopPriceX36": {
          "type": "null"
        },
        "peripheryCommit": {
          "const": "39f762be4da8fdac49e1d1e067a44a98d3dfebbc"
        },
        "peripheryRepository": {
          "const": "https://github.com/Uniswap/v4-periphery"
        },
        "permit2Expiration": {
          "minimum": 1,
          "type": "integer"
        },
        "recipientSemantics": {
          "const": "ORIGINAL_EXECUTE_CALLER"
        },
        "sourceCommit": {
          "const": "6a43ced9f7caa7d35cac4bd4fa7da7cf7fc07a1f"
        },
        "sourceRepository": {
          "const": "https://github.com/Uniswap/universal-router"
        },
        "v4CoreCommit": {
          "const": "b619b6718e31aa5b4fa0286520c455ceb950276d"
        }
      },
      "required": [
        "sourceRepository",
        "sourceCommit",
        "peripheryRepository",
        "peripheryCommit",
        "v4CoreCommit",
        "abiResolutionPath",
        "abiResolutionSha256",
        "evidenceManifestPath",
        "evidenceManifestSha256",
        "fixturesPath",
        "fixturesSha256",
        "executeSignature",
        "executeSelector",
        "commandV4Swap",
        "actions",
        "exactInputSingleType",
        "minHopPriceX36",
        "hookData",
        "permit2Expiration",
        "recipientSemantics"
      ],
      "type": "object"
    },
    "validity": {
      "additionalProperties": false,
      "properties": {
        "expiresAt": {
          "$ref": "#/$defs/rfc3339"
        },
        "maxPreflightAgeSeconds": {
          "minimum": 1,
          "type": "integer"
        },
        "maxSimulationAgeSeconds": {
          "minimum": 1,
          "type": "integer"
        },
        "maxSimulationBlocks": {
          "minimum": 0,
          "type": "integer"
        }
      },
      "required": [
        "expiresAt",
        "maxPreflightAgeSeconds",
        "maxSimulationAgeSeconds",
        "maxSimulationBlocks"
      ],
      "type": "object"
    }
  },
  "required": [
    "schema",
    "manifestId",
    "revision",
    "status",
    "createdAt",
    "validity",
    "chain",
    "signers",
    "roles",
    "toolchain",
    "sources",
    "artifacts",
    "libraries",
    "tokens",
    "pool",
    "hook",
    "deployments",
    "universalRouter",
    "lifecycle",
    "policies",
    "stages",
    "reviewBinding",
    "broadcastAuthorizationPath",
    "limitations"
  ],
  "type": "object"
}
```

## 8. Exact 39-stage graph and typed operations

Every stage has exactly one intended transaction. S01 has no dependency; each later stage has exactly the immediately preceding stage ID as its sole dependency. `from`, `to`, `nonce`, `value`, typed arguments, and expected calldata/hash are frozen in each stage record. S28/S31/S36/S37 also enforce their time predicates.

| Stage | Operation | Sender | Typed binding | dependsOn |
|---|---|---|---|---|
| S01.libraryForecast | deploy-library | deployer | ForecastValidation | [] |
| S02.libraryFiveRange | deploy-library | deployer | FiveRangeAllocationExecution | [`S01.libraryForecast`] |
| S03.libraryDirectExitExecution | deploy-library | deployer | DirectExitExecution | [`S02.libraryFiveRange`] |
| S04.libraryDirectExitLegacy | deploy-library | deployer | DirectExitLegacy linked to FiveRangeAllocationExecution | [`S03.libraryDirectExitExecution`] |
| S05.libraryDirectExitEvidence | deploy-library | deployer | DirectExitEvidenceLib | [`S04.libraryDirectExitLegacy`] |
| S06.libraryDirectExitComparatorMath | deploy-library | deployer | DirectExitComparatorMath | [`S05.libraryDirectExitEvidence`] |
| S07.tokenA | deploy-token | deployer | MockERC20 TokenA | [`S06.libraryDirectExitComparatorMath`] |
| S08.tokenB | deploy-token | deployer | MockERC20 TokenB | [`S07.tokenA`] |
| S09.router | deploy-router | deployer | EnsembleRouter(manager,owner) | [`S08.tokenB`] |
| S10.scoring | deploy-scoring | deployer | EnsembleScoring with ForecastValidation links | [`S09.router`] |
| S11.hook | deploy-hook | deployer | CREATE2 proxy salt || linked initcode | [`S10.scoring`] |
| S12.setHook | set-hook | deployer | setHook(hook) | [`S11.hook`] |
| S13.vault | deploy-vault | deployer | EnsembleVault(router,hook,18) | [`S12.setHook`] |
| S14.setVault | set-vault | deployer | setVault(vault) | [`S13.vault`] |
| S15.initializePool | initialize-pool | deployer | initializePool(sqrtPriceX96) | [`S14.setVault`] |
| S16.mintA | mint | deployer | TokenA.mint(deployer,mintAmount) | [`S15.initializePool`] |
| S17.mintB | mint | deployer | TokenB.mint(deployer,mintAmount) | [`S16.mintA`] |
| S18.approveVaultA | approve-vault | deployer | TokenA.approve(vault,depositAmount) | [`S17.mintB`] |
| S19.approveVaultB | approve-vault | deployer | TokenB.approve(vault,depositAmount) | [`S18.approveVaultA`] |
| S20.approvePermit2A | approve-permit2 | deployer | TokenA.approve(Permit2,amountIn) | [`S19.approveVaultB`] |
| S21.approvePermit2B | approve-permit2 | deployer | TokenB.approve(Permit2,amountIn) | [`S20.approvePermit2A`] |
| S22.permit2RouterA | permit2-approve-router | deployer | Permit2.approve(TokenA,router,uint160 amountIn,uint48 expiration) | [`S21.approvePermit2B`] |
| S23.permit2RouterB | permit2-approve-router | deployer | Permit2.approve(TokenB,router,uint160 amountIn,uint48 expiration) | [`S22.permit2RouterA`] |
| S24.deposit | deposit | deployer | deposit(amount0,amount1,minShares,CommonMark) | [`S23.permit2RouterB`] |
| S25.openEpoch | open-epoch | deployer | openEpoch(config,int24(0),gridHash) | [`S24.deposit`] |
| S26.commitA | commit | curatorA | commit(domain-bound commitment) | [`S25.openEpoch`] |
| S27.commitB | commit | curatorB | commit(domain-bound commitment) | [`S26.commitA`] |
| S28.beginReveal | begin-reveal | deployer | beginReveal() at/after commitDeadline | [`S27.commitB`] |
| S29.revealA | reveal | curatorA | reveal(qA,private salt); public hash only | [`S28.beginReveal`] |
| S30.revealB | reveal | curatorB | reveal(qB,private salt); public hash only | [`S29.revealA`] |
| S31.lockCohort | lock-cohort | deployer | lockCohort() at/after revealDeadline | [`S30.revealB`] |
| S32.applyFiveRange | apply-five-range | deployer | applyFiveRangeAllocation(complete request,complete plan) | [`S31.lockCohort`] |
| S33.swapZeroForOne | swap | deployer | five-field Universal Router call | [`S32.applyFiveRange`] |
| S34.swapOneForZero | swap | deployer | opposite five-field Universal Router call | [`S33.swapZeroForOne`] |
| S35.partialExit | partial-exit | deployer | exit(complete FIVE_RANGE request/current rows) | [`S34.swapOneForZero`] |
| S36.requestClose | request-close | deployer | requestClose() at/after observationEndsAt | [`S35.partialExit`] |
| S37.finalize | finalize | deployer | finalizeManual() after 120-second grace | [`S36.requestClose`] |
| S38.removeFiveRange | remove-five-range | deployer | removeFiveRangeAllocation(1,S35 residual rows,min0,min1) | [`S37.finalize`] |
| S39.fullExit | full-exit | deployer | exit(complete NONE request/post-S38 state) | [`S38.removeFiveRange`] |

## 9. Validation and remaining gates

Before delivery of this design, the example must pass Draft 2020-12 validation, exact 81-path closure/root checks, all 39 unique sequential stage/operation/sender/dependency checks, nonce/address/CREATE/CREATE2 checks, complete request/plan/row/request-hash checks, exact calldata re-encoding/hash checks for every public stage, private reveal hash controls, router positive/negative fixtures, min-out arithmetic, and the 900-second relation. These are static design-fixture checks, not Forge, fork, live-chain, writer-parser, or independent-review acceptance.

Remaining blockers are: fresh independent design review; final integrated HOOK-6 acceptance; creation and both-parser validation of the real 21 Writer files; four writer spec/quality reviews; final proposed/final manifests and non-circular acceptance ledger; current artifact rebuild; fresh preflight/funding; final target-fork rehearsal; live simulations; explicit broadcast authorization; receipts/readbacks/finality; and coordinator acceptance. No row is claimed passed by this design.
