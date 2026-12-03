---
document: reactive-implementation-writer-contract
date: 2026-12-02
status: COMPLETE_INSTRUCTIONS_BLOCKED_ON_FRESH_DESIGN_REVIEW
model: Kimi K3.1 Pro only
implementation: NOT_STARTED
---

> **SUPERSEDED NOTE (2026-12-03):** the Cron100 log-shape text in this v1 contract (`opCode == 1`, non-indexed `data`) is wrong for the real Lasna network. The binding text is `REACTIVE-IMPLEMENTATION-02.md` as amended by `verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md`; the `600000` callback gas limit here was also superseded (`HOOK-10-REACTIVE-GAS-DESIGN-03.md`, now `2550000`).


# Reactive implementation instructions

## 1. Purpose and hard boundary

This is the WriterA/WriterB contract for `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md`. It freezes files, declarations, behavior, tests, evidence, and acceptance order. It is not Solidity implementation, deployment design, or permission to transact.

The selected design adds a standalone Lasna RC and a chain-local adapter without modifying accepted EnsembleLP production contracts. The adapter invokes only the existing public `requestClose()` and `finalizeManual()` functions after their actual authorization and time gates were inspected. No owner/executor path is added.

**WriterA is blocked until a fresh independent Kimi K3.1 Pro design reviewer accepts both documents, including the standalone minimal-Omni-ABI/legal boundary.** WriterA's self-review cannot satisfy this gate.

No writer may perform Git mutations, wallet/Keychain operations, signing, faucet/bridge/funding operations, broadcast, publication, sponsor contact, or submission. Other agents own Forge/Anvil procedure and deployment design.

## 2. Disjoint ownership

| Owner | Exclusive paths | May read | Must not edit |
|---|---|---|---|
| **WriterA: future Solidity implementer** | New files only under `protocol/src/reactive/**`, `protocol/test/reactive/**`, `protocol/script/reactive/**`; new source-check artifacts under `verification/reactive-mcp/keeper/**` | Existing production source/tests/types, retained Reactive captures, this design | Every existing production file; `protocol/foundry.toml`; dependency locks/remappings outside the new paths; `tools/reactive/**`; deployment documents owned by others |
| **WriterB: monitor implementer** | Existing isolated `tools/reactive/**` and its own assigned verification outputs | Deployed addresses/receipts when later supplied | `protocol/**`; WriterA reports; deployment scripts |
| Fresh design reviewer | One assigned review report | Both design documents and retained evidence | Source/tests under review |
| Fresh spec reviewer, then quality/security reviewer | Their assigned review reports only | Exact frozen WriterA source/test hashes and evidence | Source/tests under review |
| Deployment agent | Separately assigned deployment manifests/scripts/readiness evidence | Reviewed WriterA artifacts and WriterB CLI | WriterA/WriterB source unless explicitly reassigned |
| Coordinator | Integration manifest, acceptance report, final hashes | All retained evidence | No silent repair of a writer/reviewer artifact |

File-disjoint work does not permit schema drift. Any change to the declarations in §3 returns the packet to design review and blocks downstream writers.

## 3. Frozen WriterA public contract

### 3.1 Compiler and source boundary

All new project Solidity uses `pragma solidity 0.8.26`, the existing Cancun/via-IR profile, and no new production dependency. WriterA must not import the retained `^0.8.29` Omni implementation. Instead, it authors the minimum factual interfaces and small local controller logic needed for the exact Omni ABI.

The pinned Omni callback source authenticates an immutable `_CALLBACK_SENDER`; the Reactive base supplies the system contract and wildcard; the log interface supplies block/transaction/log identity.[6][7][8] These facts may be mirrored in declarations. The legal/interface review required by `TESTING.md` §5 must accept the boundary before implementation.

### 3.2 Proposed file manifest

```text
protocol/src/reactive/
  EnsembleEpochReactive.sol
  EnsembleReactiveAdapter.sol
  interfaces/
    IEnsembleEpochKeeperHook.sol
    IOmniReactiveMinimal.sol
  types/
    ReactiveKeeperTypes.sol

protocol/test/reactive/
  EnsembleEpochReactive.t.sol
  EnsembleReactiveAdapter.t.sol
  ReactiveKeeperIntegration.t.sol
  ReactiveKeeperFuzz.t.sol
  ReactiveKeeperFork.t.sol
  mocks/
    MockOmniSystem.sol
    MockCallbackProxy.sol
    MockKeeperHook.sol
    MockFeeToken.sol

protocol/script/reactive/
  ReactiveKeeperConfig.s.sol
  DeployReactiveEthereumSepolia.s.sol
  DeployReactiveUnichainSepolia.s.sol
  DeployReactiveBaseSepolia.s.sol
  VerifyReactiveLane.s.sol
```

The script paths are **reserved future interfaces**, not authorization to write broadcast logic before the separate deployment design exists. `ReactiveKeeperConfig.s.sol` may hold typed reviewed configuration only. Chain-specific scripts must consume the deployment agent's accepted manifest; they must not invent addresses, credentials, tokens, PoolIds, or funding values.

Mocks stay under `protocol/test/reactive/mocks/**` and never enter production scripts or deployment manifests. Existing real-Hook test helpers may be imported read-only, but not edited.

### 3.3 Constants

```solidity
uint256 constant LASNA_CHAIN_ID = 5318007;
address constant SYSTEM = 0x8888888888888888888888888888888888888888;
address constant CRON_EMITTER = 0x0000000000000000000000000000000000fffFfF;
uint256 constant CRON100_TOPIC_0 =
    0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70;
uint256 constant REACTIVE_IGNORE =
    0xa65f96fc951c35ead38878e0f0b7a3c744a6f5ccc1476b313353ce31712313ad;
uint64 constant CALLBACK_GAS_LIMIT = 600000;
string constant KEEP_EPOCH_SIGNATURE =
    "keepEpoch(address,address,uint64,bytes32,bytes32)";
bytes4 constant KEEP_EPOCH_SELECTOR = 0xeecbeb07;
bytes32 constant REACTIVE_KEEPER_DOMAIN =
    keccak256("ENSEMBLELP_REACTIVE_EPOCH_KEEPER_V1");
```

The callback string must remain canonical. Replacing `address`/`uint64` with aliases or adding parameter names changes the selector and is a test failure. The first payload argument is always `address(0)` for network replacement with the RC address.[1]

### 3.4 Shared types

`ReactiveKeeperTypes.sol` imports `Phase`, `EpochConfig`, and `EpochState` from the existing `types/EnsembleTypes.sol` without changing them.

```solidity
struct ReactiveLaneConfig {
    uint256 destinationChainId;
    address hook;
    bytes32 poolId;
    uint64 epoch;
    bytes32 expectedConfigHash;
    uint32 maxRequests;
}

struct AdapterLaneConfig {
    uint256 destinationChainId;
    address callbackProxy;
    address reactive;
    address hook;
    bytes32 poolId;
    uint64 epoch;
    bytes32 expectedConfigHash;
}

enum KeepAction {
    NONE,
    REQUEST_CLOSE,
    FINALIZE_MANUAL
}

enum KeepOutcome {
    DUPLICATE,
    NOT_DUE,
    PHASE_NOT_ACTIONABLE,
    ALREADY_SATISFIED
}
```

One `ReactiveLaneConfig` is used by exactly one RC. One `AdapterLaneConfig` is used by exactly one adapter. There is no array of Hooks, epochs, proxies, or destinations and no owner-extensible allowlist.

### 3.5 Minimal Omni declarations

`IOmniReactiveMinimal.sol` declares only the required factual surface:

```solidity
interface IPayableMinimal {
    function debt(address account) external view returns (uint256);
    function reserves(address account) external view returns (uint256);
}

interface ISystemContractMinimal is IPayableMinimal {
    struct CallbackConfiguration_V_1_0 {
        uint256 chainId;
        address recipient;
        uint64 gasLimit;
        bytes payload;
    }

    function subscribe(
        uint256 chainId,
        address contractAddress,
        uint256 topic0,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3
    ) external;

    function unsubscribe(
        uint256 chainId,
        address contractAddress,
        uint256 topic0,
        uint256 topic1,
        uint256 topic2,
        uint256 topic3
    ) external;

    function requestCallbackV_1_0(CallbackConfiguration_V_1_0 memory config) external;
}

struct OmniLogRecord {
    uint256 chainId;
    address contractAddress;
    uint256 topic0;
    uint256 topic1;
    uint256 topic2;
    uint256 topic3;
    bytes data;
    uint256 blockNumber;
    uint256 opCode;
    uint256 blockHash;
    uint256 txHash;
    uint256 logIndex;
}
```

The RC's `react(OmniLogRecord calldata)` uses the same field order and ABI as the pinned `IReactive.LogRecord`.[8] The local struct name does not affect the external tuple encoding. `opCode` is the original topic count; Cron100 must use `opCode == 1`, with one non-indexed `uint256` block number in `data`.

Both RC and adapter expose `receive() external payable`, `pay(uint256 amount) external` guarded by `onlyServiceProvider`, and `coverDebt() external`. Internal payment logic must send only to the immutable service provider, never to an arbitrary recipient. Canonical payment/auth errors are preserved:

```solidity
error NotAuthorized(address caller, address provider);
error CallbackNotAuthorized(address sender, address expectedSender);
error InsufficientFunds(uint256 required, uint256 available);
error TransferFailed();
```

### 3.6 Production Hook read/write interface

```solidity
interface IEnsembleEpochKeeperHook {
    function poolId() external view returns (bytes32);
    function getConfigHash(uint64 epoch) external view returns (bytes32);
    function getState() external view returns (EpochState memory);
    function getConfig() external view returns (EpochConfig memory);
    function requestClose() external;
    function finalizeManual() external;
}
```

This interface is deliberately incapable of calling scoring, weights, marks, forecasts, allocation, Router, Vault, PoolManager, position removal, or arbitrary Hook functions.

### 3.7 RC external surface

```solidity
constructor(ReactiveLaneConfig memory config) payable;
function setCallback(address callback) external;       // owner, exactly once
function pause() external;                             // owner
function resume() external payable;                    // owner
function react(OmniLogRecord calldata logRecord) external; // onlySystem
function coverDebt() external;
function pay(uint256 amount) external;                 // onlySystem provider
receive() external payable;
```

Public immutable/read getters must expose `owner`, `DESTINATION_CHAIN_ID`, `HOOK`, `POOL_ID`, `EPOCH`, `EXPECTED_CONFIG_HASH`, `MAX_REQUESTS`, `callback`, `remainingRequests`, and `subscribed`.

Constructor requirements:

- `block.chainid == LASNA_CHAIN_ID`;
- nonzero Hook, PoolId, epoch, expected config hash, and `maxRequests`;
- supported nonzero destination chain, with Ethereum reference `11155111` first;
- exact constructor subscription from the RC itself to `(block.chainid, CRON_EMITTER, CRON100_TOPIC_0, REACTIVE_IGNORE, REACTIVE_IGNORE, REACTIVE_IGNORE)`.

`setCallback` requires owner, nonzero callback, and current callback zero. `pause` requires owner and unsubscribes the identical six values. `resume` requires owner, configured callback, nonzero remaining requests, covers debt, and resubscribes the identical values. It never replenishes `remainingRequests`.

`setCallback` is also the arming seam. The deployment agent must prove the target epoch is already open and that Hook, PoolId, current epoch, and config hash match before authorizing that call; otherwise the RC remains paused with callback unset. The RC cannot read destination state, so this is an operational gate rather than a fictitious onchain check. Resume requires the same fresh destination readback. WriterA unit tests must cover the paused/unset behavior and the adapter's charged-misconfiguration rejection, while the deployment checklist covers arm-after-open.

### 3.8 RC events and errors

```solidity
event CallbackRecipientSet(
    address indexed callback,
    uint256 indexed destinationChainId,
    address indexed hook,
    uint64 epoch,
    bytes32 expectedConfigHash
);
event KeeperPaused(address indexed owner);
event KeeperResumed(address indexed owner, uint256 remainingRequests);
event EpochCallbackRequested(
    bytes32 indexed requestKey,
    address indexed callback,
    address indexed hook,
    uint64 epoch,
    bytes32 expectedConfigHash,
    uint256 destinationChainId,
    uint256 cronBlockNumber,
    uint256 cronBlockHash,
    uint256 cronTxHash,
    uint256 cronLogIndex,
    uint64 gasLimit,
    uint256 remainingRequests
);
event DebtCovered(address indexed caller, uint256 amount);

error NotOwner(address caller);
error InvalidLaneConfig();
error CallbackAlreadySet(address callback);
error CallbackNotSet();
error NoRequestsRemaining();
```

### 3.9 Exact `react()` behavior

The function must return without a callback when the recipient is unset, paused/unsubscribed, or request budget exhausted. For a live configuration it must also return without a callback for any log that fails one of these checks:

- `chainId == LASNA_CHAIN_ID`;
- `contractAddress == CRON_EMITTER`;
- `topic0 == CRON100_TOPIC_0`;
- `opCode == 1`;
- `abi.decode(data, (uint256)) == blockNumber`;
- `topic1`, `topic2`, and `topic3` are zero in the delivered log.

Do not revert as a log filter; Reactive documents warn that reverted reactions are still charged.[1] The `onlySystem` caller check itself must revert for unauthorized callers.

For an exact live tick:

1. compute `requestKey` using every field in design §6.4;
2. decrement `remainingRequests` by one;
3. encode only `keepEpoch(address,address,uint64,bytes32,bytes32)` with `(address(0), HOOK, EPOCH, EXPECTED_CONFIG_HASH, requestKey)`;
4. call `SYSTEM.requestCallbackV_1_0` with fixed destination, `_callback`, and `600000` gas;
5. emit `EpochCallbackRequested` with the full cron and lane identity.

If the system request reverts, the entire RC call reverts and the decrement/event roll back. No other external call is allowed.

### 3.10 Adapter external surface

```solidity
constructor(AdapterLaneConfig memory config) payable;
function keepEpoch(
    address reactive,
    address hook,
    uint64 epoch,
    bytes32 expectedConfigHash,
    bytes32 requestKey
) external;                                             // both auth modifiers
function consumed(bytes32 requestKey) external view returns (bool);
function coverDebt() external;
function pay(uint256 amount) external;                  // only callback proxy
receive() external payable;
```

Public immutable/read getters expose `DESTINATION_CHAIN_ID`, `HOOK`, `POOL_ID`, `EPOCH`, `EXPECTED_CONFIG_HASH`, `_SERVICE_PROVIDER`, and `_CALLBACK_SENDER`.

Constructor requirements:

- `block.chainid == config.destinationChainId`;
- nonzero proxy, RC, Hook, PoolId, epoch, and expected config hash;
- `_SERVICE_PROVIDER == config.callbackProxy`;
- `_CALLBACK_SENDER == config.reactive`;
- no owner, setter, fallback, arbitrary target/data/value, delegatecall, token, Router, Vault, or PoolManager surface.

### 3.11 Adapter events and errors

```solidity
event EpochKeepApplied(
    bytes32 indexed requestKey,
    address indexed hook,
    uint64 indexed epoch,
    KeepAction action,
    Phase priorPhase,
    Phase resultingPhase,
    bytes32 expectedConfigHash
);
event EpochKeepIgnored(
    bytes32 indexed requestKey,
    address indexed hook,
    uint64 indexed epoch,
    KeepOutcome outcome,
    Phase observedPhase
);
event DebtCovered(address indexed caller, uint256 amount);

error InvalidAdapterConfig();
error HookMismatch(address expected, address actual);
error PoolMismatch(bytes32 expected, bytes32 actual);
error EpochMismatch(uint64 expected, uint64 actual);
error ConfigMismatch(bytes32 expected, bytes32 actual);
error ZeroRequestKey();
error ObservationIncomplete(uint64 expectedEnd, uint64 actualCursor);
error PostTransitionMismatch(Phase expected, Phase actual);
```

`keepEpoch` applies `onlyServiceProvider` and `onlyCallbackSender(reactive)` in that order. Reactive documentation requires both checks to authenticate the proxy path and originating RC.[2]

### 3.12 Adapter transition requirements

The implementation must follow design §7 exactly:

- validate Hook, PoolId, epoch, both config-hash reads, and current state epoch before action;
- exact consumed key: emit `DUPLICATE`, no Hook call;
- matching `FINALIZED`: mark consumed and emit `ALREADY_SATISFIED`, no Hook call;
- `IDLE`/`COMMIT`/`REVEAL`: emit `PHASE_NOT_ACTIONABLE`, do not consume;
- early `ACTIVE` or early `CLOSING`: emit `NOT_DUE`, do not consume;
- due `ACTIVE`: call only `requestClose`, require post-phase `CLOSING`, consume, emit applied;
- due `CLOSING` with incomplete cursor: revert `ObservationIncomplete`;
- due `CLOSING` with complete cursor: call only `finalizeManual`, require post-phase `FINALIZED`, consume, emit applied;
- any Hook revert or postcondition mismatch reverts the entire adapter call, including consumption and events.

The finalize due timestamp is computed with checked addition from `observationEndsAt` and the Hook's stored `callbackGracePeriod`; overflow reverts rather than wrapping.

## 4. WriterB existing monitor interface

WriterB owns `tools/reactive/**`. WriterA must call the CLI but must not edit it. The retained monitor is stdlib-only, read-only, and labels MCP evidence `mcp-diagnostic` separately from direct `json-rpc-independent` reads. Its current manifest records 54 passing synthetic tests from a prior coordinator run; that is not a fresh WriterA test result or live deployment proof.

### 4.1 Common process contract

```bash
python3 -m tools.reactive [--run-root PRIVATE_RUN_ROOT] [--fixture FIXTURE.json]
  [--mcp-endpoint HTTPS_URL] [--timeout SECONDS] [--attempts N] [--human] COMMAND ...
```

- Exit `0`: `OK` or `WARN`; exit `1`: `FAIL`; exit `2`: invalid input/evidence; exit `3`: `UNAVAILABLE`.
- Every component emits `result.json`, deterministic `summary.txt`, `manifest.json`, and raw `evidence/NNNN-{request.json,response.bin,metadata.json}` in a fresh private run directory.
- Common result fields are `schema_version`, `kind`, `mode`, `verdict`, `summary`, `findings`, `data`, and `evidence`.
- Evidence records contain `id`, `transport`, `request_file`, `request_sha256`, `response_file`, `response_sha256`, `metadata_file`, and `metadata_sha256`.
- Live URLs are non-secret HTTPS only. Fixtures are always labelled `synthetic`; a synthetic `OK` is not live evidence.

### 4.2 Exact commands for the Ethereum reference lane

```bash
python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT network \
  --require-lane 11155111:0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT subscriptions \
  --rc RC_ADDRESS --deployer DEPLOYER_ADDRESS \
  --origin-chain-id 5318007 \
  --origin-contract 0x0000000000000000000000000000000000fffFfF \
  --topic0 0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70 \
  --topic1 any --topic2 any --topic3 any

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT health --rc RC_ADDRESS

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT trace-origin \
  --chain-id 5318007 --tx CRON_TX_HASH --log-index CRON_LOG_INDEX --rc RC_ADDRESS

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT trace-reactive --tx REACTIVE_TX_HASH

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT destination \
  --chain-id 11155111 --rpc-url DESTINATION_HTTPS_RPC --tx DESTINATION_TX_HASH

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT report \
  --input NETWORK_RUN/result.json \
  --input SUBSCRIPTIONS_RUN/result.json \
  --input HEALTH_RUN/result.json \
  --input ORIGIN_RUN/result.json \
  --input REACTIVE_RUN/result.json \
  --input DESTINATION_RUN/result.json \
  --max-callback-delay-blocks 100
```

For later lanes, replace the required lane, destination chain/RPC, and all contract/receipt identities. Unichain uses `1301:0x775c9B990ADe401060B78D0e98684eEf8d2466C1`; Base uses `84532:0x476F44b11F5C942c58f4c8E3d0300E5710743585`. These are retained registry values, not a substitute for fresh validation.[4]

### 4.3 Component `data` schemas

| `kind` | Required normalized fields for a complete result |
|---|---|
| `network` | `network`, `chain_id`, `system_contract`, `head`, `sequencer_ingesting`, `diagnostic_verdict`, `lanes`, `required_lanes` |
| `subscriptions` | `rc`, `deployer`, `deployer_check`, `expected_filter`, `subscriptions`, `deployer_subscriptions` |
| `health` | `rc`, `debt`, `reserves`, `balance`, `active_subscription_count`, `can_pay`, `can_react`, `payment_failure_count`, `react_revert_count` |
| `trace-origin` | `origin_chain_id`, `transaction_hash`, `log_index`, `rc`, `reactive_transaction_hashes`, `callbacks`, `source_block_hash`, `source_block_number`, `source_finalized`, `diagnostic_verdict` |
| `trace-reactive` | `reactive_transaction_hash`, `origin`, `callbacks`, `react_succeeded`, `diagnostic_verdict` |
| `destination` | `chain_id`, `transaction_hash`, `rpc_url`, `receipt_status`, `block_number`, `block_hash`, `canonical_block_hash`, `latest_block_number`, `latest_block_hash`, `finalized_block_number`, `finalized_block_hash`, `finalized`, `confirmations` |

Normalized callbacks contain `destination_chain_id`, `transaction_hash`, `recipient`, `proxy`, `sender`, `status`, and `request_key`. The aggregate report binds every input by `input_sha256` and emits `research_checks` with IDs `xchainwatcher-event-relation`, `conditional-callback-atomicity`, `xir-domain-delivery-identity`, `bridge-accounting-conservation`, and `value-transfer-conservation`.

### 4.4 Monitor limits WriterA must supplement

The monitor can relate identities and independently authenticate receipt/finality evidence. It cannot prove adapter runtime authorization or Hook state semantics from a receipt alone. The evidence agent must additionally retain:

- adapter immutable readback and runtime code hash;
- `EpochKeepApplied`/`EpochKeepIgnored` logs;
- Hook `getState()` before and after the callback block;
- occupancy cursor/end and grace checks;
- inventory, position liquidity, protocol token balances, and Vault supply before/after;
- exact duplicate and manual-recovery outcomes.

The report's cross-chain block-delay value is a diagnostic heuristic, not a common clock or finality proof. Use actual source/destination timestamps for operational latency analysis. `WARN` is not acceptance for a required finality or identity gate.

### 4.5 Research checks are executable relations

WriterB's XChainWatcher check must decode and relate cron, Reactive, callback, and destination records by explicit identity and anomaly rules, following the paper's decode/relate/evaluate model.[11] Its conditional-callback checks must treat evaluation, delivery, and the eventual write as delayed and non-atomic.[12] Its XIR checks must bind chain, RC sender, proxy, and delivery identity across the protocol boundary.[13]

The two accounting checks remain `NOT_APPLICABLE` unless actual value-transfer inputs exist. Count of Monte Crypto motivates an explicit conservation invariant, but this keeper's required invariant is unchanged protocol inventory and no value transfer, not an invented zero-volume bridge flow.[14]

## 5. WriterA TDD sequence

For each row: write the named failing test, observe RED for the intended reason, add the minimum source, observe GREEN, then run the Reactive regression suite. Do not write the full contracts first. Existing production behavior is not rewritten to make a test easier.

### 5.1 RC unit order

1. Constructor rejects wrong chain, zero fields, and zero request cap.
2. Constructor performs exact RC-owned Cron100 subscription with three Omni wildcards.
3. Non-system `react` caller reverts `NotAuthorized`.
4. Unset callback, paused state, and exhausted budget return without callback.
5. Wrong chain/emitter/topic/opCode/data/topics return without callback.
6. Exact tick emits one callback request with canonical selector, zero injected-address placeholder, fixed destination/recipient/gas, and exact arguments.
7. Request key changes for each of block hash, transaction hash, log index, destination, callback, Hook, PoolId, epoch, and config; exact duplicate input keeps the same key.
8. Request budget decrements once; system-request revert rolls back decrement/event.
9. `setCallback` is owner-only, nonzero, one-time, and emits the exact lane event.
10. Pause/unsubscribe and resume/subscribe use identical six fields; resume covers debt and cannot reset budget.
11. `pay` and `coverDebt` pay only the system provider; wrong caller, insufficient balance, and failed transfer revert appropriately.

### 5.2 Adapter unit order

1. Constructor rejects wrong destination chain and zero fields; immutables read back exactly.
2. Direct EOA with forged `reactive` fails proxy authentication.
3. Correct proxy with wrong injected RC fails `CallbackNotAuthorized`.
4. Wrong Hook, PoolId, epoch, supplied config, stored epoch config, or state config fails its exact error.
5. Zero request key reverts.
6. Early `ACTIVE`, early `CLOSING`, and non-actionable phases emit the required no-op and do not consume.
7. Due `ACTIVE` calls only `requestClose`, emits applied, and consumes; post-phase mismatch reverts.
8. Due `CLOSING` with incomplete observation reverts; complete observation calls only `finalizeManual` and consumes.
9. Matching `FINALIZED` emits `ALREADY_SATISFIED` without a Hook write and consumes.
10. Exact duplicate after close/finalize emits `DUPLICATE` and makes no Hook call.
11. Distinct keys cannot close twice or finalize twice.
12. Manual close/finalize races produce the same no-op/post-state behavior.
13. Hook revert rolls back consumption and applied logs.
14. `pay`/`coverDebt` pay only the callback proxy.

### 5.3 Real-Hook integration order

Use the existing pinned-v4 test harness and actual `EnsembleHook`; do not rely only on mocks.

1. Drive a valid epoch to real `ACTIVE` through the existing direct-core allocation path.
2. Before observation end, authenticated callback is `NOT_DUE` and all state/inventory is unchanged.
3. At end, authenticated callback flushes occupancy to the exclusive end and performs exactly `ACTIVE → CLOSING`.
4. Before grace expiry, callback is `NOT_DUE`.
5. At/after grace with complete occupancy, callback performs exactly `CLOSING → FINALIZED`.
6. Verify zero-, one-, and two-valid cohort behavior supported by existing production fixtures; the adapter supplies no score or weight input.
7. Exact duplicate and distinct later keys cannot repeat either transition.
8. Manual close then callback, manual finalize then callback, and callback then manual call preserve one transition.
9. Snapshot and compare `activePositionSetHash`, `allocationHash`, grid/config/policy identity, position liquidity, Router/Vault/Hook token balances, and Vault supply around every call.
10. Measure actual adapter-plus-Hook gas for close and each supported finalization cohort.

## 6. Mandatory adversarial and fuzz matrix

| Class | Required vectors | Oracle |
|---|---|---|
| Authentication | wrong EOA; wrong proxy; correct proxy/wrong RC; wrong RC/wrong proxy; legacy RVM-style caller | Always reject before Hook read/write. |
| Domain | wrong destination, Hook, PoolId, epoch, config, generation/state mismatch, cross-lane replay | Exact error; no consumption or transition. |
| Cron decoding | wrong emitter/topic/opCode; malformed data; wrong block number; nonzero unused topics | Return without callback; no budget decrement. |
| Request identity | same tx/different log; same log index/different tx; same block number/different hash; same epoch/different lane | Keys differ; exact duplicate alone collides. |
| Time | one second before end; at end; before grace; at grace; timestamp/addition overflow | No early write; checked boundary behavior. |
| Phase | IDLE, COMMIT, REVEAL, ACTIVE, CLOSING, FINALIZED; unexpected mock phase | Only the two specified transitions occur. |
| Duplicates | duplicate cron log; duplicate callback; distinct cron ticks; repeated resume | No double transition; budget cannot be reset. |
| Reorder | finalize callback before close; close after manual close; finalize after manual finalize | Phase-safe no-op or valid remaining action only. |
| Reorg | source block hash replacement; destination receipt noncanonical; finalized-hash conflict | Explicit reorg/failure; no applied acceptance. |
| Debt | RC debt; adapter debt; zero reserves; balance without reserves; top-up then resume | Execution unavailable until debt clears; state revalidated. |
| Gas | below callback minimum; proxy overhead; out-of-gas Hook call; high real flush/finalize path | No applied claim; measured limit/headroom required. |
| Failed callback | proxy `CallbackFailure`; Hook revert; postcondition mismatch; empty callback record | Failure/unknown stays distinct; consumption rolls back. |
| Value conservation | unsolicited token before callback; fee-only adapter balance change; malicious mock Hook attempting reentry | No protocol inventory delta; unexpected external call fails. |
| Fuzz domains | random keys, epochs, configs, phases, timestamps, log identities, gas, and caller/proxy/RC combinations | Invariants in design §9 hold for every input. |

Fuzz tests must bound timestamps to checked arithmetic domains and include explicit overflow vectors separately. A fuzz campaign is not a substitute for the named boundary tests.

## 7. Mutation testing

WriterA must disclose each temporary mutation, prove the named test fails, restore the exact reviewed source, and rerun GREEN. Retain before/after hashes and output. Never leave a mutation in the source or weaken an assertion.

| Mutation | Test that must fail |
|---|---|
| Remove `onlySystem` | Non-system fabricated cron log requests a callback. |
| Remove `onlyServiceProvider` | Direct EOA forges the injected RC. |
| Remove `onlyCallbackSender` | Correct proxy with wrong RC reaches the Hook. |
| Remove PoolId check | Same Hook interface with wrong PoolId is accepted. |
| Remove epoch/config check | Stale epoch/config callback reaches the Hook. |
| Omit tx hash or log index from request key | Two distinct cron identities collide. |
| Consume on `NOT_DUE` | Delayed valid delivery can no longer apply. |
| Remove post-phase assertion | Mock Hook no-op is emitted as `APPLIED`. |
| Change callback signature to a type alias | Selector/payload differential test fails. |
| Drift one unsubscribe field | Pause leaves the mock subscription active. |
| Reset request budget on resume | Pause/resume exceeds the original cap. |
| Skip debt cover on resume | Indebted RC resumes without settlement. |
| Replace fixed Hook with caller-supplied target | Arbitrary-target static/authorization test fails. |
| Skip inventory snapshot assertion | Malicious mock transfers value without detection. |

## 8. Fork and differential tests

Fork tests are future local simulations, not live testnet execution. They run only after unit/integration GREEN and use non-secret RPC environment variables supplied at that time.

1. **Lasna fork:** require chain `5318007` and runtime code at the system/cron addresses; deploy the reviewed RC locally on the fork; validate exact subscription/callback encoding against the retained Omni ABI. A pranked system call is explicitly a simulation.
2. **Ethereum Sepolia fork:** require chain `11155111`, canonical PoolManager code from the accepted deployment manifest, and callback proxy code; run the real-Hook adapter path with exact proxy/RC identities. The retained official v4 and unified deployment listings support the reference mapping but must be revalidated at execution time.[9][10]
3. **Unichain Sepolia fork:** repeat independently at `1301` with its own PoolManager, Hook, PoolId, tokens, RC, adapter, and config.
4. **Base Sepolia fork:** repeat independently at `84532`; do not reuse Unichain or Ethereum addresses as evidence.
5. **ABI differential:** compare the locally encoded callback request with the retained plan's selector and payload layout; use `decode_callback` later for the exact live configuration.
6. **Reorg/finality doubles:** use WriterB synthetic fixtures for canonical-block mismatch and finality conflicts; do not present them as observed chain reorgs.

No Forge/Anvil launcher or deployment procedure is authored here; the assigned agents must consume these test requirements in their own design.

## 9. MCP and static-verification gates

The unchanged retained `plan_rc` and `get_rc_template` artifacts satisfy the pre-design inputs. Do not regenerate them to seek a preferable answer. Generated code remains a hypothesis, and `check_rc_source` is required after every source change.[5]

For every WriterA source revision:

1. record SHA-256 for all `protocol/src/reactive/**` files and the exact source string sent;
2. call `check_rc_source(source: COMPLETE_SOURCE, kind: "reactive")` for the RC source closure;
3. call `check_rc_source(source: COMPLETE_SOURCE, kind: "callback")` for the adapter source closure;
4. retain raw report, verdict, findings, limits, timestamp, and hashes under a new `verification/reactive-mcp/keeper/` filename;
5. resolve every finding or document why it is a false positive with independent reviewer acceptance;
6. repeat after every change, including review fixes.

The captured schema permits `kind: "reactive" | "callback" | "auto"`; WriterA must use the explicit kind, not auto detection. Static checks do not replace local tests or fresh reviews.

Before later testnet configuration, the separately authorized implementer must also:

- `validate_subscription` with `chainId: 5318007`, cron emitter, exact Cron100 topic, three `REACTIVE_IGNORE` values, actual `rc`, and `network: "lasna"`;
- `decode_callback` with exact raw payload or Reactive transaction, destination chain, recipient, `600000` gas, RC, canonical function signature, and `network: "lasna"`;
- `estimate_cost` with measured react gas, actual Cron100 policy, expected callback count, and current destination gas;
- stop on any chain/proxy/selector/sender/overhead/debt mismatch.

## 10. Testnet evidence gates

No testnet transaction is authorized by this document. After separate approval and deployment design acceptance, each lane must pass this order:

1. **Pre-flight network:** fresh `get_network_info`/WriterB `network`; exact Lasna system and lane proxy; sequencer status not failed; canonical destination v4 runtime verified by deployment agent.
2. **Source/artifact freeze:** reviewed source, bytecode, constructor arguments, config, and review hashes match the deployment manifest. Before `setCallback`, direct destination reads prove the target epoch is already open and still current; otherwise remain paused/unarmed.
3. **Subscription:** WriterB `subscriptions` proves exact active RC-owned filter and no active deployer-EOA filter; `validate_subscription` agrees.
4. **Health:** WriterB `health` proves zero debt, usable reserves/balance, active subscription, `canPay`, and `canReact`; destination proxy reads prove adapter debt zero and adequate native reserves. Positive debt is an execution stop, not a successful-but-delayed state.[3]
5. **Cron-to-RC trace:** exact cron transaction/log; `trace-origin` relates it to the RC and Reactive transaction; `trace-reactive` proves successful react and exact callback request.
6. **Callback decode:** first address slot, RC, recipient, selector, destination, gas, code, and debt all match.
7. **Independent destination:** WriterB `destination` proves receipt status, canonical hash, and finalized block; no `WARN` remains for required finality.
8. **Applied state:** adapter event and direct Hook readback prove the exact transition; callback request/receipt alone is insufficient.
9. **No value transfer:** inventory and balance snapshots remain unchanged except declared operator fee accounts.
10. **Replay:** exact duplicate callback is ignored; distinct later tick cannot repeat the transition.
11. **Recovery:** induced debt/failed callback is diagnosed, operationally recovered only under separate approval, and direct public Hook fallback is demonstrated without owner bypass.
12. **Pause:** after finalization, RC is paused through the separately authorized admin process and active subscription readback confirms it; unused budget is not represented as spent.
13. **Aggregate report:** WriterB `report` has no unresolved `FAIL`/`UNAVAILABLE`; every required `WARN` is explicitly adjudicated. Supplemental runtime/state/no-value evidence is attached because the monitor cannot prove it.

Ethereum Sepolia must complete this sequence before Unichain or Base is attempted. Each later lane repeats every gate with fresh chain-local evidence. Historical UHI8/UHI9 outcomes are relevant only as past sponsor context, not as a reason to skip these gates.[15][16] The Reactive UHI9 retrospective's emphasis on checking actual onchain callbacks is likewise historical evidence guidance, not current eligibility or a substitute for destination state proof.[17]

## 11. Acceptance matrix

All implementation rows are `PENDING` until real artifacts and outputs exist. A document's existence is not a test pass.

| ID | Acceptance item | Owner | Required proof | Current |
|---|---|---|---|---|
| A00 | Complete design and writer contract | Coordinator | Both documents; strict citation/evidence verification; SHA-256 | Complete for this packet only |
| A01 | Fresh independent design review precedes Solidity | Fresh reviewer | Accepted report binds both document hashes and minimal-ABI/legal seam | Pending |
| A02 | No accepted-production diff | Coordinator | Path inventory confirms writes only in WriterA new paths | Pending |
| A03 | Compiler/dependency boundary | WriterA + reviewer | `0.8.26` build; no production config/dependency edit; legal/interface note accepted | Pending |
| A04 | RC constructor/subscription | WriterA | §5.1 tests 1-2 GREEN | Pending |
| A05 | RC cron decoding and fixed payload | WriterA | §5.1 tests 3-8 GREEN; selector `0xeecbeb07` | Pending |
| A06 | RC admin/payment bounds | WriterA | §5.1 tests 9-11 GREEN | Pending |
| A07 | Adapter two-sided auth/domain | WriterA | §5.2 tests 1-5 GREEN | Pending |
| A08 | Adapter state machine/idempotency | WriterA | §5.2 tests 6-13 GREEN | Pending |
| A09 | Adapter payment bounds | WriterA | §5.2 test 14 GREEN | Pending |
| A10 | Real pinned-v4 Hook integration | WriterA | §5.3 all cases GREEN with actual Hook | Pending |
| A11 | Adversarial/fuzz matrix | WriterA | Every §6 class has named executed tests, zero unexpected skips | Pending |
| A12 | Mutation sensitivity | WriterA | Every §7 mutation fails its named test, source restored, GREEN rerun | Pending |
| A13 | Gas measurements | WriterA | Real close/finalize and no-op/react measurements with headroom | Pending |
| A14 | Fork/differential simulations | WriterA | §8 named fork results, clearly not live claims | Pending |
| A15 | MCP source checks | WriterA | Explicit-kind report after every source revision, bound to hashes | Pending |
| A16 | WriterB synthetic regressions | WriterB | Current exact suite result and canonical report determinism | Pending fresh handoff |
| A17 | Fresh specification review | Fresh reviewer | Accepted report on frozen source/test/config hashes | Pending |
| A18 | Fresh quality/security review | Fresh reviewer | Accepted after A17 on identical hashes | Pending |
| A19 | Deployment readiness | Deployment agent | Accepted manifest, canonical v4/proxy code, gas/budget/finality/recovery | Pending |
| A20 | Ethereum subscription/health | Authorized testnet implementer | §10 gates 1-4 | Pending |
| A21 | Ethereum trace/finality/application | Authorized testnet implementer | §10 gates 5-9 | Pending |
| A22 | Ethereum replay/recovery/pause | Authorized testnet implementer | §10 gates 10-13 | Pending |
| A23 | Unichain independent lane | Authorized testnet implementer | A19-A22 repeated with fresh chain-local evidence | Pending |
| A24 | Base independent lane | Authorized testnet implementer | A19-A22 repeated with fresh chain-local evidence | Pending |
| A25 | Final integrated acceptance | Coordinator | Current hashes, raw exits/counts, reviews, receipts, no unresolved required warnings | Pending |

## 12. Review handoff

The fresh design reviewer must explicitly answer:

1. Is the no-production-change conclusion correct for the actual public functions?
2. Is the standalone minimal ABI legally and technically acceptable, or must implementation stop?
3. Does the request key bind sufficient cron, RC, destination, Hook, PoolId, epoch, and config identity?
4. Can any early, duplicate, delayed, reordered, reorged, or manual-racing callback cause an invalid transition?
5. Can any caller move funds, set scores/marks/weights, allocate/remove inventory, select arbitrary calldata, or bypass owner/time gates?
6. Are `600000` gas and the retained cost figures correctly labelled as planning inputs requiring measurement?
7. Does the Lasna v4 finding block only direct LP deployment there, rather than RC automation to canonical-v4 destination chains?
8. Are WriterA and WriterB paths and evidence interfaces disjoint and executable?
9. Does every research citation map to a concrete falsifying test without overstating the paper's guarantee?
10. Is the exact onchain evidence sufficient for judges to distinguish requested, delivered, finalized, and applied states?

Only an accepted answer to all ten permits WriterA to begin TDD.

## Sources

[1] https://dev.reactive.network/reactive-contracts — Reactive Contracts
    > "Cron subscriptions bill on every tick whether or not your react() does anything."
    > "Reactive Network replaces the first 160 bits of the payload with the address of the reactive contract that requested the callback, so the destination can authenticate the sender."
    > "Either method causes the system contract to emit CallbackRequest, which the network picks up to submit the destination transaction."
[2] https://dev.reactive.network/callback-contracts — Callback Contracts
    > "Together they establish that the call came through the network and originated from the contract you trust. Use both, always."
    > "A failed callback still costs you."
    > "Getting callbackSender_ wrong is unrecoverable."
[3] https://dev.reactive.network/economy — Economy & System Interactions
    > "Execution stops whenever debt is greater than zero, not merely when a contract is underfunded."
    > "The maximum gas limit for reactive transactions is 900,000 units."
    > "Reactive Network enforces a minimum callback gas limit of 100,000 gas."
    > "Validators write these records after delivery, so an empty array means no callback has been recorded yet rather than that one failed."
[4] https://dev.reactive.network/origins-and-destinations — Origins & Destinations
    > "Mainnets and testnets must not be mixed: if the origin is a testnet, the destination must also be a testnet."
    > "Ethereum Sepolia✅11155111 0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4"
    > "Unichain Sepolia✅1301 0x775c9B990ADe401060B78D0e98684eEf8d2466C1"
[5] https://dev.reactive.network/reactive-mcp — Reactive MCP
    > "Generated code can be wrong. Read it before it goes on-chain, especially the parts that move funds."
    > "check_rc_source checks the result against common mistakes. Run it again after every change."
    > "Reactive MCP never asks for private keys and never sends transactions."
[6] https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractCallback.sol — Omni AbstractCallback
    > "if (callbackSender_ != _CALLBACK_SENDER) {"
    > "address public immutable _CALLBACK_SENDER;"
[7] https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/base/AbstractReactive.sol — Omni AbstractReactive
    > "ISystemContract internal constant SYSTEM = ISystemContract(payable(0x8888888888888888888888888888888888888888));"
    > "uint256 internal constant REACTIVE_IGNORE = 0xa65f96fc951c35ead38878e0f0b7a3c744a6f5ccc1476b313353ce31712313ad;"
[8] https://raw.githubusercontent.com/Reactive-Network/reactive-lib-omni/3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8/src/interfaces/IReactive.sol — Omni IReactive
    > "uint256 blockHash; uint256 txHash; uint256 logIndex;"
[9] https://developers.uniswap.org/docs/protocols/v4/deployments.md — Uniswap v4 Deployments
    > "Integrators should **no longer assume that they are deployed to the same addresses across chains** and be extremely careful to confirm mappings below."
    > "### Sepolia: 11155111"
    > "### Unichain Sepolia: 1301"
    > "### Base Sepolia: 84532"
[10] https://developers.uniswap.org/deployments — Uniswap Unified Deployments
    > "All Uniswap smart contract deployment addresses, covering every protocol and network."
    > "PoolManager 26 networks"
    > "Unichain SepoliaTestnet 0x00B036B58a818B1BC34d502D3fE730Db729e62AC"
[11] https://arxiv.org/abs/2410.02029 — XChainWatcher
    > "It operates in three main phases: (1) decoding events and transactions from multiple blockchains, (2) building logic relations from the extracted data, and (3) evaluating these relations against a set of detection rules."
[12] https://arxiv.org/abs/2609.12197 — Conditional Transaction Mechanisms
    > "A conditional transaction mechanism (CTM) decides which pending conditions to evaluate first because each evaluation delays the eventual write."
[13] https://arxiv.org/abs/2609.20010 — XIR
    > "This representation binds an application message to an ordered record of authenticated cross-chain protocol deliveries, preserving message identity and verification history across protocol boundaries."
[14] https://arxiv.org/abs/2410.01107 — Count of Monte Crypto
    > "We show that a simple invariant that balances cross-chain inflows and outflows is compatible with legitimate use, yet precisely identifies every known attack (and several likely attacks) in this data."
[15] https://x.com/AtriumAcademy/status/2037567254955802878 — Atrium UHI8 Reactive winners
    > "UHI8 hookathon results are in!"
    > "Congratulations to these devs for winning the @0xReactive prize"
[16] https://x.com/AtriumAcademy/status/2068004606781862237 — Atrium UHI9 Reactive winners
    > "UHI9 hookathon results are in!"
    > "Congratulations to these devs for winning the @0xReactive prize"
[17] https://blog.reactive.network/reactive-contracts-uniswap-hooks-the-first-wave-from-the-uhi9-hookathon — Reactive UHI9 usage retrospective
    > "The judges did something more useful than count claims: they checked whether each project's reactive contract actually fired a callback on-chain."
    > "Unistrata settles when the epoch closes."
