---
document: reactive-implementation-writer-contract-02
date: 2026-12-02
status: REPAIRED_INSTRUCTIONS_BLOCKED_ON_FRESH_DESIGN_REVIEW_02
model: Kimi K3.1 Pro only
implementation: NOT_STARTED
repairs_review: verification/HOOK-10-REACTIVE-DESIGN-REVIEW.md
repairs_review_sha256: 363aba6f860eba96265e2b75d511d86cdf63304b2fdb8438a0ad20f35a4906b0
supersedes_for_review: docs/agents/REACTIVE-IMPLEMENTATION.md
---

# Reactive implementation instructions 02

This revision preserves the original writer contract and failed review. It closes all five review findings while retaining the validated keeper seam and evidence boundaries.

## 1. Purpose and hard boundary

This is the WriterA/WriterB contract for `verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN-02.md`. It freezes files, declarations, behavior, tests, evidence, and acceptance order. It is not Solidity implementation, deployment design, or permission to transact.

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
uint64 constant CALLBACK_GAS_LIMIT = 2_550_000; // amended 2026-12-03 from 600000 (verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md)
string constant KEEP_EPOCH_SIGNATURE =
    "keepEpoch(address,address,uint64,bytes32,bytes32)";
bytes4 constant KEEP_EPOCH_SELECTOR = 0xeecbeb07;
bytes32 constant REACTIVE_KEEPER_DOMAIN =
    keccak256("ENSEMBLELP_REACTIVE_EPOCH_KEEPER_V1");
```

**Amended 2026-12-03 (HOOK-10-REACTIVE-GAS-DESIGN-03, owner decision `HOOK-10-REACTIVE-USER-DECISION-2026-12-03-GAS.md`):** `CALLBACK_GAS_LIMIT` is `2_550_000`, not `600000`. The earlier figure came from Forge, which under-measures the finalize path about 4x versus Ethereum Sepolia; live finalization through the proxy path needs a callback limit of at least 2,003,515 (measured on the live node with the epoch state reconstructed); 2,550,000 is that plus a 27% margin. Only this constant changed; the selector, payload and every other frozen item are unchanged.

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

The RC's `react(OmniLogRecord calldata)` uses the same field order and ABI as the pinned `IReactive.LogRecord`.[8] The local struct name does not affect the external tuple encoding. `opCode` is the original topic count. **Amended 2026-12-03 (HOOK-10-REACTIVE-FILTER-DESIGN-02):** the live Lasna Cron100 log has two topics, so Cron100 uses `opCode == 2`, with the block number as the **indexed** `topic1` and an empty `data` payload; the earlier `opCode == 1` / non-indexed-`data` text was contradicted by on-chain evidence.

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

`setCallback` is the recipient-configuration half of arming, not proof that the lane is armed. The deployment agent must prove the target epoch is already open, current, and independently validated for exact Hook, PoolId, current epoch, and current/stored config hash **before RC deployment**. The only normal order is validate destination, deploy RC (constructor subscribes immediately), deploy adapter, then call `setCallback(adapter)`. Operational `armed` requires both `callback == adapter` and `subscribed == true`. There is no future-epoch deployment alternative and no `startPaused` interface change.

If an unavoidable deferral occurs after RC construction, the owner must call `pause()` immediately; the deployment record must disclose possible construction-to-pause cron billing because an unset callback does not pause the constructor-created subscription. `resume()` repeats the full fresh destination validation before resubscribing. WriterA unit tests retain unset/paused no-callback behavior and charged-misconfiguration rejection, while deployment tests prove the validate/deploy/adapter/arm order, the `armed` conjunction, immediate-pause deferral disclosure, and fresh resume validation. The RC cannot read destination state, so these are operational gates rather than fictitious onchain checks.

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
- `opCode == 2` (amended 2026-12-03; was `1`);
- `topic1 == blockNumber`, the indexed Cron block number (amended; was a `data` decode);
- `topic2` and `topic3` are zero in the delivered log;
- `data.length == 0` (amended; was a 32-byte payload).

The amendment is limited to this filter and is recorded in `verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md` under the user decision in `verification/HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md`; the earlier shape is now an explicit negative case.

Do not revert as a log filter; Reactive documents warn that reverted reactions are still charged.[1] The `onlySystem` caller check itself must revert for unauthorized callers.

For an exact live tick:

1. compute `requestKey` using every field in design §6.4;
2. decrement `remainingRequests` by one;
3. encode only `keepEpoch(address,address,uint64,bytes32,bytes32)` with `(address(0), HOOK, EPOCH, EXPECTED_CONFIG_HASH, requestKey)`;
4. call `SYSTEM.requestCallbackV_1_0` with fixed destination, `_callback`, and `2550000` gas (amended 2026-12-03 from `600000`);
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
- matching `FINALIZED`, including zero-valid/failed-allocation `NO_APPLIED_FORECAST`: mark consumed and emit `ALREADY_SATISFIED`, no Hook call, no score record/hash, and unchanged inventory;
- `IDLE`/`COMMIT`/`REVEAL`: emit `PHASE_NOT_ACTIONABLE`, do not consume;
- early `ACTIVE` or early `CLOSING`: emit `NOT_DUE`, do not consume;
- due `ACTIVE`: call only `requestClose`, require post-phase `CLOSING`, consume, emit applied;
- due `CLOSING` with incomplete cursor: revert `ObservationIncomplete`;
- due `CLOSING` with complete cursor: call only `finalizeManual`, require post-phase `FINALIZED`, consume, emit applied;
- any Hook revert or postcondition mismatch reverts the entire adapter call, including consumption and events.

The finalize due timestamp is computed with checked addition from `observationEndsAt` and the Hook's stored `callbackGracePeriod`; overflow reverts rather than wrapping.

## 4. WriterB repaired monitor interface

WriterB/monitor repair owns `tools/reactive/**`. WriterA must call the CLI but must not edit it. The repaired monitor is stdlib-only, read-only, and labels MCP evidence `mcp-diagnostic` separately from direct `json-rpc-independent` reads. The old manifest and failed monitor review are not a repaired handoff. This packet asserts no inherited test count or monitor acceptance.

Before any live aggregate can support G5/G6, the monitor owner must supply a new handoff containing: exact SHA-256 for every repaired source, test, README, and manifest file; the exact compile/test commands and exit codes; fresh tests run/passed/failed/skipped counts; and deterministic seven-component synthetic reports. A fresh independent Kimi K3.1 Pro monitor specification review must accept those exact hashes and outputs. WriterA remains file-disjoint and may proceed only under the separate design gate, but G6 and any G5 use of live monitor evidence remain blocked until this monitor gate passes.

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

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT decode-callback \
  --reactive-tx REACTIVE_TX_HASH \
  --destination-chain-id 11155111 \
  --recipient ADAPTER_ADDRESS \
  --gas-limit 2550000 \
  --rc RC_ADDRESS \
  --function-signature 'keepEpoch(address,address,uint64,bytes32,bytes32)'

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT destination \
  --chain-id 11155111 --rpc-url DESTINATION_HTTPS_RPC --tx DESTINATION_TX_HASH

python3 -m tools.reactive --run-root PRIVATE_RUN_ROOT report \
  --input NETWORK_RUN/result.json \
  --input SUBSCRIPTIONS_RUN/result.json \
  --input HEALTH_RUN/result.json \
  --input ORIGIN_RUN/result.json \
  --input REACTIVE_RUN/result.json \
  --input DECODE_RUN/result.json \
  --input DESTINATION_RUN/result.json \
  --expected-callback-recipient ADAPTER_ADDRESS \
  --expected-request-key REQUEST_KEY \
  --max-callback-delay-blocks 100
```

The canonical function signature is mandatory for this keeper even though the generic parser makes the option optional. For pre-deployment/static ABI inspection only, replace `--reactive-tx REACTIVE_TX_HASH` with `--payload RAW_PAYLOAD` and retain every other decode argument. Exactly one of `--reactive-tx` or `--payload` is required; zero or both is invalid input. A payload-only decode cannot authenticate a post-deployment live relation and must remain `UNAVAILABLE` for that purpose.

Run a separate seven-component relation/report for each close or finalize callback whenever request keys differ, with that callback's own `REACTIVE_TX_HASH`, `DESTINATION_TX_HASH`, and `--expected-request-key`. Do not aggregate close and finalize callbacks under one key. `--expected-callback-recipient` and `--expected-request-key` are mandatory acceptance inputs, not optional decorations.

For later lanes, replace the required lane, destination chain/RPC, and all contract/receipt identities. Unichain uses `1301:0x775c9B990ADe401060B78D0e98684eEf8d2466C1`; Base uses `84532:0x476F44b11F5C942c58f4c8E3d0300E5710743585`. These are retained registry values, not a substitute for fresh validation.[4]

### 4.3 Component `data` schemas

| `kind` | Required normalized fields for a complete result |
|---|---|
| `network` | `network`, `chain_id`, `system_contract`, `head`, `sequencer_ingesting`, `diagnostic_verdict`, `lanes`, `required_lanes` |
| `subscriptions` | `rc`, `deployer`, `deployer_check`, `diagnostic_verdict`, `expected_filter`, `subscriptions`, `deployer_subscriptions` |
| `health` | `rc`, `diagnostic_verdict`, `debt`, `reserves`, `balance`, `active_subscription_count`, `can_pay`, `can_react`, `payment_failure_count`, `react_revert_count` |
| `trace-origin` | `origin_chain_id`, `transaction_hash`, `log_index`, `rc`, `reactive_transaction_hashes`, `callbacks`, `source_block_hash`, `source_block_number`, `source_finalized`, `diagnostic_verdict` |
| `trace-reactive` | `reactive_transaction_hash`, `origin`, `callbacks`, `react_succeeded`, `diagnostic_verdict` |
| `decode-callback` | `reactive_transaction_hash`, `payload`, `destination_chain_id`, `recipient`, `gas_limit`, `rc`, `function_signature`, `diagnostic_verdict`, `first_address_slot_valid`, `gas_valid`, `recipient_has_code`, `callback_sender_matches_rc`, `destination_debt`, `destination_debt_clear`, `decoded_destination_chain_id`, `decoded_recipient`, `decoded_rc`, `decoded_gas_limit` |
| `destination` | `chain_id`, `transaction_hash`, `rpc_url`, `receipt_status`, `block_number`, `block_hash`, `canonical_block_hash`, `latest_block_number`, `latest_block_hash`, `finalized_block_number`, `finalized_block_hash`, `finalized`, `confirmations` |

Normalized callbacks contain `destination_chain_id`, `transaction_hash`, `recipient`, `proxy`, `sender`, `status`, and `request_key`. The aggregate report binds every input by `input_sha256` and emits `research_checks` with IDs `xchainwatcher-event-relation`, `conditional-callback-atomicity`, `xir-domain-delivery-identity`, `bridge-accounting-conservation`, and `value-transfer-conservation`.

#### Frozen `decode-callback` acceptance oracle

| Field/group | Required live acceptance | Unknown, false, or mismatch |
|---|---|---|
| Input source and signature | Exactly one of `reactive_transaction_hash` or `payload`; post-deployment relation requires the Reactive hash; `function_signature == keepEpoch(address,address,uint64,bytes32,bytes32)` | Zero/both sources or wrong/missing canonical signature is invalid input; payload-only post-deployment relation is `UNAVAILABLE`. |
| `diagnostic_verdict` | Exactly `OK_DECODE` with no diagnostic finding | Any other value produces `UNAVAILABLE`, or `FAIL` when the diagnostic reports failure. |
| `first_address_slot_valid`, `gas_valid`, `recipient_has_code`, `callback_sender_matches_rc` | Every value is exactly `true` | `null`/missing required data produces `UNAVAILABLE`; `false` produces `FAIL`. |
| `destination_debt`, `destination_debt_clear` | Numeric debt is `0` and debt-clear is `true` | Unknown required debt state is `UNAVAILABLE`; positive debt or `false` is `FAIL`. |
| Decoded identity | `decoded_destination_chain_id == 11155111`, `decoded_recipient == ADAPTER_ADDRESS`, `decoded_rc == RC_ADDRESS`, and `decoded_gas_limit == 2550000` for the reference lane (was `600000` before the 2026-12-03 amendment) | Any missing decoded identity is `UNAVAILABLE`; any mismatch is `FAIL`. |
| Component/aggregate verdict | Component verdict equals its worst nested finding; all seven authenticated inputs are present; report policy contains the exact expected recipient/key | Missing decode or required expectation is `UNAVAILABLE`; identity/relation mismatch is `FAIL`; a required `WARN` is not acceptance. |

False, mismatched, missing, or unknown required values can never be converted into acceptance by a top-level asserted `OK`. The aggregate must derive component severity from validated findings, authenticate each adjacent output manifest and raw evidence chain, and replay successful component content before a live report is eligible.

### 4.4 Monitor limits WriterA must supplement

The monitor can relate identities and independently authenticate receipt/finality evidence. It cannot prove adapter runtime authorization or Hook state semantics from a receipt alone. The evidence agent must additionally retain:

- adapter immutable readback and runtime code hash;
- `EpochKeepApplied`/`EpochKeepIgnored` logs;
- Hook `getState()` before and after the callback block, including locked policy/config/roster/allocation identity;
- for one-/two-valid finalization, exact production-oracle score-set hash, curator/epoch score records, forecast scored flags, persistent weights, and next-epoch roster hash; for zero-valid/no-applied, absence of score records/hash;
- occupancy cursor/end and grace checks;
- inventory, position liquidity, protocol token balances, and Vault supply before/after;
- exact duplicate and manual-recovery outcomes.

The report's cross-chain block-delay value is a diagnostic heuristic, not a common clock or finality proof. Use actual source/destination timestamps for operational latency analysis. `WARN` is not acceptance for a required finality or identity gate.

### 4.5 Research checks are executable relations

WriterB's XChainWatcher check must decode and relate cron, Reactive, callback, `decode-callback`, and destination records by explicit identity and anomaly rules, following the paper's decode/relate/evaluate model.[11] Its conditional-callback checks must treat evaluation, delivery, and the eventual write as delayed and non-atomic.[12] Its XIR checks must bind chain, RC sender, proxy, expected recipient, expected request key, decoded identity, and delivery identity across the protocol boundary.[13]

The two accounting checks remain `NOT_APPLICABLE` unless actual value-transfer inputs exist. Count of Monte Crypto motivates an explicit conservation invariant, but this keeper's required invariant is unchanged protocol inventory and no value transfer, not an invented zero-volume bridge flow.[14]

## 5. WriterA TDD sequence

For each row: write the named failing test, observe RED for the intended reason, add the minimum source, observe GREEN, then run the Reactive regression suite. Do not write the full contracts first. Existing production behavior is not rewritten to make a test easier.

### 5.1 RC unit order

1. Constructor rejects wrong chain, zero fields, and zero request cap.
2. Constructor performs exact RC-owned Cron100 subscription with three Omni wildcards.
3. Non-system `react` caller reverts `NotAuthorized`.
4. Unset callback, paused state, and exhausted budget return without callback.
5. Wrong chain/emitter/topic/opCode/data/topics return without callback, including the superseded `opCode 1` / non-indexed-data shape; the exact record captured from Lasna block 9804500 requests a callback.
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
9. Matching `FINALIZED` emits `ALREADY_SATISFIED` without a Hook write and consumes; include `NO_APPLIED_FORECAST` with no score record/hash, unchanged scored flags/weights/roster, and unchanged inventory.
10. Exact duplicate after close/finalize emits `DUPLICATE` and makes no Hook call.
11. Distinct keys cannot close twice or finalize twice.
12. Manual close/finalize races produce the same no-op/post-state behavior.
13. Hook revert rolls back consumption and applied logs.
14. `pay`/`coverDebt` pay only the callback proxy.

### 5.3 Real-Hook integration order

Use the existing pinned-v4 test harness and actual `EnsembleHook`; do not rely only on mocks.

1. Drive reachable one-valid and two-valid epochs to real `ACTIVE` through the existing direct-core allocation path. Handle zero-valid separately as row 6; never force it into `ACTIVE` or `CLOSING`.
2. Before observation end, authenticated callback is `NOT_DUE` and all locked state/inventory is unchanged.
3. At end, authenticated callback flushes occupancy to the exclusive end and performs exactly `ACTIVE → CLOSING`.
4. Before grace expiry, callback is `NOT_DUE`.
5. At/after grace with complete occupancy, reachable one-/two-valid callbacks perform exactly `CLOSING → FINALIZED` and the exact expected production scoring writes in rows 9-10.
6. For zero-valid, call real `lockCohort()` and require immediate `FINALIZED/NO_APPLIED_FORECAST`. An authenticated adapter callback then emits `ALREADY_SATISFIED`, consumes that request key, performs no Hook write, creates no curator/epoch score record or predictor score-set hash, leaves forecast scored flags/weights/roster and inventory unchanged, and is measured as an adapter no-op. There is no zero-valid `finalizeManual()` call or gas case.
7. Exact duplicate and distinct later keys cannot repeat either transition.
8. Manual close then callback, manual finalize then callback, and callback then manual call preserve one transition.
9. Around every call, assert unchanged `_state.policyDigest`, `getPolicyDigest(epoch)`, policy aggregate vector, policy grid/roster/allocation hashes and reason, `_state.rosterHash`, grid/config, `activePositionSetHash`, `allocationHash`, position liquidity, Router/Vault/Hook token balances, and Vault supply. Do not assert that the complete `PolicyRecord`, persistent weights, or `getRoster()` hash are unchanged after valid scoring finalization.
10. For one-/two-valid finalization, call the existing production `EnsembleScoring.score` oracle with the stored forecast vectors, validity flags, pre-finalization weights, and closed `elapsedSeconds`. Using its exact `yWad`, scores, and new weights, compute the expected score-set hash with `SCORE_SET_DOMAIN`, chain, Hook, PoolId, epoch, grid, closed `_state.rosterHash`, availability, scores, old weights, and new weights; compute expected next-epoch roster hash as the production roster hash of the existing curators and new weights. Assert exact `getPolicy(epoch).predictorScoreSetHash`, available curator records for each valid curator, exact epoch score record, valid forecast `scored` flags, persistent `getRoster()` weights/hash, and unchanged closed `_state.rosterHash`. For one-valid, the missing curator remains unavailable/unscored and both weights and the persistent roster hash remain at their priors.
11. For zero-valid and every other `NO_APPLIED_FORECAST` fixture, require zero `predictorScoreSetHash`, `ScoreUnavailable` for epoch/curator score reads, no scored forecasts, and unchanged weights/roster.
12. Drive every existing malformed-scoring mode and a reverting scoring module through the authenticated adapter/real-Hook finalization path. Require revert and exact rollback of the entire Hook and adapter transition: closing state/reason, score records/hash, forecast flags, weights/roster, inventory, request-key consumption, and applied/scoring events all remain at their pre-call values or absent. Repeat a later valid callback as the retry control where the fixture permits.
13. Measure actual adapter-plus-Hook gas for close and reachable one-/two-valid finalization. Measure zero-valid only as the authenticated `FINALIZED/NO_APPLIED_FORECAST` adapter no-op in row 6.

## 6. Mandatory adversarial and fuzz matrix

| Class | Required vectors | Oracle |
|---|---|---|
| Authentication | wrong EOA; wrong proxy; correct proxy/wrong RC; wrong RC/wrong proxy; legacy RVM-style caller | Always reject before Hook read/write. |
| Domain | wrong destination, Hook, PoolId, epoch, config, generation/state mismatch, cross-lane replay | Exact error; no consumption or transition. |
| Cron decoding | wrong emitter/topic/opCode (0, 1, 3); non-empty data; `topic1` missing or not equal to `blockNumber`; nonzero `topic2`/`topic3`; the superseded shape | Return without callback; no budget decrement. |
| Request identity | same tx/different log; same log index/different tx; same block number/different hash; same epoch/different lane | Keys differ; exact duplicate alone collides. |
| Time | one second before end; at end; before grace; at grace; timestamp/addition overflow | No early write; checked boundary behavior. |
| Phase | IDLE, COMMIT, REVEAL, ACTIVE, CLOSING, FINALIZED; unexpected mock phase | Only the two specified transitions occur. |
| Duplicates | duplicate cron log; duplicate callback; distinct cron ticks; repeated resume | No double transition; budget cannot be reset. |
| Reorder | finalize callback before close; close after manual close; finalize after manual finalize | Phase-safe no-op or valid remaining action only. |
| Reorg | source block hash replacement; destination receipt noncanonical; finalized-hash conflict | Explicit reorg/failure; no applied acceptance. |
| Debt | RC debt; adapter debt; zero reserves; balance without reserves; top-up then resume | Execution unavailable until debt clears; state revalidated. |
| Gas | below callback minimum; proxy overhead; out-of-gas Hook call; high real flush/finalize path | No applied claim; measured limit/headroom required. Amended 2026-12-03: headroom is measured node-side on the live chain (Forge under-measures finalize about 4x); see HOOK-10-REACTIVE-GAS-DESIGN-03. |
| Failed callback | proxy `CallbackFailure`; Hook revert; postcondition mismatch; empty callback record | Failure/unknown stays distinct; consumption rolls back. |
| Value conservation | unsolicited token before callback; fee-only adapter balance change; malicious mock Hook attempting reentry; behavior-mutating malicious mock Hook making an unexpected token/value transfer | No protocol inventory delta; unexpected external call fails; the unchanged real conservation assertion detects the malicious transfer. |
| Fuzz domains | random keys, epochs, configs, phases, timestamps, log identities, gas, and caller/proxy/RC combinations | Invariants in design §9 hold for every input. |

Fuzz tests must bound timestamps to checked arithmetic domains and include explicit overflow vectors separately. A fuzz campaign is not a substitute for the named boundary tests.

## 7. Mutation testing

WriterA must disclose each temporary mutation, prove the named test fails, restore the exact reviewed source, and rerun GREEN. Retain before/after hashes and output. Never leave a mutation in the source or weaken an assertion.

| Mutation | Test that must fail |
|---|---|
| Remove `onlySystem` | Non-system fabricated cron log requests a callback. |
| Weaken any cron-filter check (opCode 2, `topic1 == blockNumber`, `topic2/3 == 0`, empty data) *(added 2026-12-03)* | The labelled vector in `test_malformedOrMismatchedCronLogsReturnWithoutCallback` and the superseded-shape test fail. |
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
| WriterA-owned malicious mock Hook performs an unexpected token/value transfer during callback | Keep the real conservation snapshot/assertion unchanged; the named conservation test must FAIL on the transfer. Restore the exact benign mock and rerun GREEN, retaining before/after mock hashes and RED/GREEN output. This is a behavior-mutating fixture/oracle-sensitivity control, not deletion of an assertion. |

## 8. Fork and differential tests

Fork tests are future local simulations, not live testnet execution. They run only after unit/integration GREEN and use non-secret RPC environment variables supplied at that time.

1. **Lasna fork:** require chain `5318007` and runtime code at the system/cron addresses; deploy the reviewed RC locally on the fork; validate exact subscription/callback encoding against the retained Omni ABI. A pranked system call is explicitly a simulation.
2. **Ethereum Sepolia fork:** require chain `11155111`, canonical PoolManager code from the accepted deployment manifest, and callback proxy code; run the real-Hook adapter path with exact proxy/RC identities. The retained official v4 and unified deployment listings support the reference mapping but must be revalidated at execution time.[9][10]
3. **Unichain Sepolia fork:** repeat independently at `1301` with its own PoolManager, Hook, PoolId, tokens, RC, adapter, and config.
4. **Base Sepolia fork:** repeat independently at `84532`; do not reuse Unichain or Ethereum addresses as evidence.
5. **ABI differential:** compare the locally encoded callback request with the retained plan's selector and payload layout; use WriterB `decode-callback --payload ... --function-signature 'keepEpoch(address,address,uint64,bytes32,bytes32)'` for static inspection and `--reactive-tx` for the exact live configuration.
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
- `decode_callback` with exact raw payload or Reactive transaction, destination chain, recipient, `2550000` gas, RC, canonical function signature, and `network: "lasna"`;
- `estimate_cost` with measured react gas, actual Cron100 policy, expected callback count, and current destination gas;
- stop on any chain/proxy/selector/sender/overhead/debt mismatch.

## 10. Testnet evidence gates

No testnet transaction is authorized by this document. After separate approval and deployment design acceptance, each lane must pass this order. The repaired-monitor exact-hash/test-count handoff and fresh independent monitor specification acceptance in §4 are mandatory before any live aggregate can support these gates.

1. **Pre-flight network:** fresh `get_network_info`/WriterB `network`; exact Lasna system and lane proxy; sequencer status not failed; canonical destination v4 runtime verified by deployment agent.
2. **Source/artifact freeze and pre-construction validation:** reviewed source, bytecode, constructor arguments, config, and review hashes match the deployment manifest. Before RC deployment, direct destination reads prove the target epoch is already open, current, non-superseded, and exact for Hook, PoolId, epoch, and current/stored config. Then deploy RC, deploy adapter, and arm with `setCallback`; require `callback == adapter && subscribed`. No future-epoch alternative is allowed. Any unavoidable post-construction deferral requires immediate owner pause and construction-to-pause billing disclosure; resume repeats fresh validation.
3. **Subscription:** WriterB `subscriptions` proves exact active RC-owned filter and no active deployer-EOA filter; `validate_subscription` agrees.
4. **Health:** WriterB `health` proves zero debt, usable reserves/balance, active subscription, `canPay`, and `canReact`; destination proxy reads prove adapter debt zero and adequate native reserves. Positive debt is an execution stop, not a successful-but-delayed state.[3]
5. **Cron-to-RC trace:** exact cron transaction/log; `trace-origin` relates it to the RC and Reactive transaction; `trace-reactive` proves successful react and exact callback request.
6. **Callback decode:** run the exact seventh `decode-callback --reactive-tx` command with canonical signature. Require diagnostic `OK_DECODE`; first address slot, gas, recipient code, and sender/RC checks all `true`; destination debt `0` and debt-clear `true`; decoded destination, recipient, RC, and `2550000` gas exactly match. Unknown required data is `UNAVAILABLE`; false/mismatch is not acceptance.
7. **Independent destination:** WriterB `destination` proves receipt status, canonical hash, and finalized block; no `WARN` remains for required finality.
8. **Applied state:** adapter event and direct Hook readback prove the exact transition or authenticated already-finalized no-op; callback request/receipt alone is insufficient. Locked identity remains unchanged. One-/two-valid finalization matches the exact production scoring writes; zero-valid/no-applied has no score record/hash.
9. **No value transfer:** inventory and balance snapshots remain unchanged except declared operator fee accounts.
10. **Replay:** exact duplicate callback is ignored; distinct later tick cannot repeat the transition.
11. **Recovery:** induced debt/failed callback is diagnosed, operationally recovered only under separate approval, and direct public Hook fallback is demonstrated without owner bypass.
12. **Pause:** after finalization, RC is paused through the separately authorized admin process and active subscription readback confirms it; unused budget is not represented as spent.
13. **Aggregate report:** WriterB `report` includes exactly the seven required component results for this callback, including `decode-callback`, plus the exact `--expected-callback-recipient` and `--expected-request-key`. Use separate close/finalize relations when keys differ. It has no unresolved `FAIL`/`UNAVAILABLE`; every required `WARN` is explicitly adjudicated and is not acceptance for a required field. Supplemental runtime/state/scoring/no-value evidence is attached because the monitor cannot prove it.

Ethereum Sepolia must complete this sequence before Unichain or Base is attempted. Each later lane repeats every gate with fresh chain-local evidence. Historical UHI8/UHI9 outcomes are relevant only as past sponsor context, not as a reason to skip these gates.[15][16] The Reactive UHI9 retrospective's emphasis on checking actual onchain callbacks is likewise historical evidence guidance, not current eligibility or a substitute for destination state proof.[17]

## 11. Acceptance matrix

All implementation rows are `PENDING` until real artifacts and outputs exist. A document's existence is not a test pass.

| ID | Acceptance item | Owner | Required proof | Current |
|---|---|---|---|---|
| A00 | Complete 02 design and writer contract | Coordinator | Both 02 documents; strict citation/evidence verification; SHA-256 | Complete for this packet only |
| A01 | Fresh independent design review 02 precedes Solidity | Fresh reviewer | Accepted 02 report binds both new document hashes and all repaired oracles/interfaces | Pending |
| A02 | No accepted-production diff | Coordinator | Path inventory confirms writes only in WriterA new paths | Pending |
| A03 | Compiler/dependency boundary | WriterA + reviewer | `0.8.26` build; no production config/dependency edit; legal/interface note accepted | Pending |
| A04 | RC constructor/subscription | WriterA | §5.1 tests 1-2 GREEN | Pending |
| A05 | RC cron decoding and fixed payload | WriterA | §5.1 tests 3-8 GREEN; selector `0xeecbeb07` | Pending |
| A06 | RC admin/payment bounds | WriterA | §5.1 tests 9-11 GREEN | Pending |
| A07 | Adapter two-sided auth/domain | WriterA | §5.2 tests 1-5 GREEN | Pending |
| A08 | Adapter state machine/idempotency | WriterA | §5.2 tests 6-13 GREEN | Pending |
| A09 | Adapter payment bounds | WriterA | §5.2 test 14 GREEN | Pending |
| A10 | Real pinned-v4 Hook integration | WriterA | §5.3 all cases GREEN with actual Hook, exact locked-identity/scoring oracle, reachable one-/two-valid finalize, zero-valid no-op, malformed-scoring rollback | Pending |
| A11 | Adversarial/fuzz matrix | WriterA | Every §6 class has named executed tests, zero unexpected skips | Pending |
| A12 | Mutation sensitivity | WriterA | Every §7 mutation fails its named test; malicious-mock transfer fails the unchanged conservation oracle; exact sources/mocks restored; GREEN rerun and hashes retained | Pending |
| A13 | Gas measurements | WriterA | Real close and one-/two-valid finalize, zero-valid authenticated no-op, other no-op/react measurements with headroom (live node-side figures since 2026-12-03: HOOK-10-REACTIVE-GAS-DESIGN-03) | Pending |
| A14 | Fork/differential simulations | WriterA | §8 named fork results, clearly not live claims | Pending |
| A15 | MCP source checks | WriterA | Explicit-kind report after every source revision, bound to hashes | Pending |
| A16 | Repaired WriterB handoff and synthetic regressions | WriterB/monitor repair | Exact repaired source/test/manifest SHA-256 set; fresh run/passed/failed/skipped counts and exits; deterministic seven-component reports including decode and recipient/key policy | Pending repaired handoff |
| A16M | Fresh independent repaired-monitor specification acceptance | Fresh monitor reviewer | Accepted review binds A16 exact hashes/counts and all prior monitor findings; required before live aggregates support G5/G6 | Pending |
| A17 | Fresh specification review | Fresh reviewer | Accepted report on frozen source/test/config hashes | Pending |
| A18 | Fresh quality/security review | Fresh reviewer | Accepted after A17 on identical hashes | Pending |
| A19 | Deployment readiness | Deployment agent | Accepted manifest, canonical v4/proxy code, gas/budget/finality/recovery; A16M precedes any supporting live monitor aggregate | Pending |
| A20 | Ethereum subscription/health | Authorized testnet implementer | A16M plus §10 gates 1-4 | Pending |
| A21 | Ethereum trace/decode/finality/application | Authorized testnet implementer | A16M plus §10 gates 5-9, including seventh decode component and scoring oracle | Pending |
| A22 | Ethereum replay/recovery/pause | Authorized testnet implementer | §10 gates 10-13 with separate expected-key relations | Pending |
| A23 | Unichain independent lane | Authorized testnet implementer | A19-A22 repeated with fresh chain-local evidence | Pending |
| A24 | Base independent lane | Authorized testnet implementer | A19-A22 repeated with fresh chain-local evidence | Pending |
| A25 | Final integrated acceptance | Coordinator | Current hashes, raw exits/counts, reviews, receipts, no unresolved required warnings | Pending |

## 12. Review handoff

The fresh design reviewer must explicitly answer:

1. Is the no-production-change conclusion correct for the actual public functions?
2. Is the standalone minimal ABI legally and technically acceptable, or must implementation stop?
3. Does the request key bind sufficient cron, RC, destination, Hook, PoolId, epoch, and config identity?
4. Can any early, duplicate, delayed, reordered, reorged, or manual-racing callback cause an invalid transition?
5. Can any caller move funds, select scores/marks/weights, allocate/remove inventory, select arbitrary calldata, or bypass owner/time gates, while one-/two-valid finalization still performs the exact expected existing production scoring writes?
6. Are the callback gas limit (originally `600000`, raised to `2550000` on live evidence) and the retained cost figures correctly labelled, with zero-valid measured only as an authenticated already-finalized no-op?
7. Does the Lasna v4 finding block only direct LP deployment there, rather than RC automation to canonical-v4 destination chains?
8. Are WriterA and WriterB paths disjoint and executable, including the exact seventh `decode-callback` CLI, normalized schema/verdicts, aggregate recipient/key inputs, separate close/finalize relations, and repaired-monitor exact-hash/test-count plus fresh specification-review gate?
9. Does every research citation map to a concrete falsifying test without overstating the paper's guarantee?
10. Is the exact onchain evidence sufficient for judges to distinguish requested, decoded, delivered, finalized, and applied states?
11. Are immutable policy/inventory fields correctly separated from expected finalization writes, with zero-valid/no-applied score absence and full malformed-scoring/adapter rollback?
12. Does the malicious-mock behavior mutation prove the unchanged conservation oracle fails and then reruns GREEN after exact restoration, while retaining fixed-target arbitrary-call coverage?
13. Does deployment require an already-open independently validated epoch before constructor subscription, define armed as callback plus active subscription, remove future-epoch deployment, and handle deferral/resume billing and validation consistently without `startPaused`?

Only an accepted answer to all thirteen, bound to both 02 document SHA-256 values, permits WriterA to begin TDD.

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
