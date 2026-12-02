---
document: hook-10-reactive-integration-design-02
date: 2026-12-02
status: REPAIRED_DESIGN_PENDING_FRESH_INDEPENDENT_REVIEW_02
model: Kimi K3.1 Pro only
implementation: NOT_STARTED
production_changes: NONE
repairs_review: verification/HOOK-10-REACTIVE-DESIGN-REVIEW.md
repairs_review_sha256: 363aba6f860eba96265e2b75d511d86cdf63304b2fdb8438a0ad20f35a4906b0
supersedes_for_review: verification/HOOK-10-REACTIVE-INTEGRATION-DESIGN.md
---

# HOOK-10 Reactive integration design 02

This revision preserves the original design and review as historical artifacts. It repairs findings I-1 through I-3 and M-1/M-2 without changing the validated authorization, Omni ABI, replay, research, or evidence boundaries.

## 1. Decision and present state

**Chosen seam:** one Lasna Reactive contract (RC) per destination lane, Hook, epoch, and configuration, driven by the retained `Cron100` plan, plus one chain-local destination adapter per RC. The adapter accepts only the exact callback proxy and exact RC address, and its only protocol write calls are the already-public, already-time-gated `requestClose()` and `finalizeManual()` functions.

**No accepted-production change is needed or proposed.** `protocol/src/EnsembleHook.sol`, `protocol/src/EnsembleEpochController.sol`, their types, Router, Vault, scoring module, allocation code, inventory, ownership, and deployment configuration remain untouched.

**Current repository state:** no EnsembleLP Reactive contract, destination adapter, active subscription, callback, deployed keeper, or live keeper evidence exists. `protocol/src/reactive/**`, `protocol/test/reactive/**`, and `protocol/script/reactive/**` are new future paths, not current implementation. The read-only monitor under `tools/reactive/**` exists separately and is being repaired by its own owner. Its old manifest and failed review are historical inputs only; this packet neither inherits live authentication nor declares the repair accepted.

This document is a design, not authorization to implement, deploy, fund, sign, broadcast, publish, or submit. Fresh independent design review must pass before Solidity WriterA starts.

## 2. Retained inputs and generated-code disposition

The design uses the existing captures only; no MCP call, web search, or new primary fetch was needed.

| Retained artifact | Controlling input | Disposition |
|---|---|---|
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-plan-epoch-keeper-ethereum.json` | Lasna `5318007`, `Cron100`, Ethereum Sepolia `11155111`, callback proxy, exact callback ABI, `600000` gas | Accepted as planning evidence, not as deployment proof. |
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-template-epoch-keeper-ethereum.md` | Omni pair shape, constructor subscription, first-address callback slot, deployment order | Rejected as a drop-in. It contains zero/TODO lane values, no pool/epoch/config binding, no replay state, no bounded request budget, and `^0.8.29` pragmas. |
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-network-lasna.json` | System contract, cron emitter, lane proxies, observed sequencer response, fee fields | Historical read-only capture. Re-resolve network health and fees at execution time. |
| `verification/reactive-mcp/keeper/2026-12-02T091850Z-estimate-cost-ethereum.json` | Planning-only reaction and callback estimates | Not a measurement or funding authorization. See §12. |
| `research/reactive-keeper/sources/omni-*.sol` | Exact Omni structs, constants, modifiers, and callback-sender semantics at commit `3ade0dcf1d27e67e5783ef807e73a1b9e0c0cce8` | Used to author a minimal factual ABI boundary; no library source is copied blindly. |
| `research/reactive-keeper/lasna-v4-search.json` | Mechanical scan of two official Uniswap deployment captures | Supports the bounded Lasna v4 finding in §3. |
| `tools/reactive/cli.py`, `tools/reactive/monitor.py`, and `tools/reactive/report.py` repair interface | Seven-component read-only CLI, including `decode-callback`, plus aggregate recipient/request-key expectations | Interface input only. WriterA and monitor repair remain file-disjoint; the repaired source closure, fresh test count, and fresh independent monitor specification acceptance are separate gates. |
| `verification/HOOK-10-MONITOR-MANIFEST.json` and `verification/HOOK-10-MONITOR-SPEC-REVIEW.md` | Prior stale manifest and failed review | Historical failed handoff only. Neither authenticates the repaired monitor nor supports live G5/G6 evidence. |

Reactive documentation says generated code can be wrong and requires `check_rc_source` after every change.[5] WriterA must therefore preserve each source-check report and source hash; a clean static result is not a design, specification, or security review.

### 2.1 Compiler and dependency seam

The accepted protocol is pinned to Solidity `0.8.26`, Cancun, and via-IR in `protocol/foundry.toml`. The retained Omni template and base sources declare `^0.8.29`. Changing the production compiler or silently adding the template dependency would violate the frozen build boundary.

The selected alternative is the already anticipated **separately authored minimal exact ABI/controller** path in `TESTING.md` §5:

- WriterA authors only the factual Omni interfaces, structs, constants, errors, and small payment/authentication logic needed by this keeper under `protocol/src/reactive/**`, using Solidity `0.8.26`.
- No `reactive-lib-omni` import, remapping, dependency installation, production compiler change, or `foundry.toml` edit is in the default path.
- The exact interface facts are pinned to the retained Omni commit. The pinned `AbstractCallback` stores an immutable callback sender and compares it with the injected address.[6] The pinned `AbstractReactive` supplies the Omni system address and wildcard sentinel.[7] The pinned `IReactive.LogRecord` carries block, transaction, and log identity.[8]
- This path remains gated on fresh design review and the legal/interface review required by `TESTING.md`. If that review does not accept the minimal-ABI boundary, WriterA stops. A separately isolated `0.8.29` profile is a new design alternative, not a fallback to apply unilaterally.

## 3. Lasna Uniswap v4 finding and why it does not block this design

The retained official Uniswap v4 deployment page lists canonical PoolManager deployments for Ethereum Sepolia `11155111`, Unichain Sepolia `1301`, and Base Sepolia `84532`, and warns integrators not to assume common addresses across chains.[9] The retained unified deployment page also enumerates PoolManager networks and those testnet deployments.[10]

The mechanical record `research/reactive-keeper/lasna-v4-search.json` reports **zero occurrences** of both `5318007` and case-insensitive `Lasna` in each of those two retained official captures. Therefore:

> **No official canonical Uniswap v4 PoolManager was found for Reactive Lasna `5318007` in the checked official Uniswap deployment listings.**

This is a bounded absence finding, not proof that no unofficial or later deployment exists. It blocks a direct EnsembleLP LP/Hook deployment on Lasna unless fresh official evidence establishes a canonical v4 deployment. It **does not** block an RC on Lasna from subscribing to `Cron100` and calling an adapter on Ethereum Sepolia, Unichain Sepolia, or Base Sepolia, where the retained official listings do identify canonical v4 PoolManagers. Reactive documents testnet origin/destination pairing and lists all three destination lanes.[4]

The Ethereum reference lane uses the retained planning values below. Later Unichain and Base lanes are independent deployments with fresh addresses, PoolIds, Hook initcode, tokens, roles, RCs, adapters, request keys, and evidence; they share no Vault, inventory, subscription, or callback state.

| Lane | Destination chain | Retained callback proxy | Retained official PoolManager | Status |
|---|---:|---|---|---|
| Ethereum reference | `11155111` | `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4` | `0xE03A1074c86CFeDd5C142C4F04F1a1536e203543` | Design first; no deployment. |
| Unichain independent | `1301` | `0x775c9B990ADe401060B78D0e98684eEf8d2466C1` | `0x00b036b58a818b1bc34d502d3fe730db729e62ac` | Later independent gate. |
| Base independent | `84532` | `0x476F44b11F5C942c58f4c8E3d0300E5710743585` | `0x05E73354cFDd6745C338b50BcFDfA3Aa6fA03408` | Later independent gate. |

All addresses require fresh official resolution and runtime-code verification by the separately owned deployment process. This table is not a broadcast manifest.

## 4. Production authorization inspection

### 4.1 `requestClose()`

`protocol/src/EnsembleHook.sol:271-278` declares `requestClose() external override` with no owner or router check. When the Hook is `ACTIVE`, observation is initialized, and `block.timestamp >= observationEndsAt`, it flushes occupancy to the exclusive observation end and delegates to `_requestClose()`.

`protocol/src/EnsembleEpochController.sol:206-211` then requires:

- phase exactly `ACTIVE`;
- initialized observation;
- current timestamp at or after `observationEndsAt`;
- transition only to `CLOSING`.

The adapter can therefore request close without becoming owner, Router, curator, scorer, or PoolManager. It cannot choose an earlier end, alter a tick, or supply occupancy.

### 4.2 `finalizeManual()`

`protocol/src/EnsembleHook.sol:192-204` declares `finalizeManual() external override`, also without an owner or router check. It rejects an incomplete observation, delegates to `_finalizeManual()`, and then invokes the existing finalization scoring path only when the stored cohort/finalization conditions require it.

`protocol/src/EnsembleEpochController.sol:193-200` requires:

- phase exactly `CLOSING`;
- initialized observation;
- current timestamp at or after `observationEndsAt + callbackGracePeriod`;
- transition only to `FINALIZED` with `OBSERVATION_COMPLETE`.

The adapter has **no direct score, mark, weight, allocation, removal, or forecast entrypoint**. It never supplies a score or weight. Calling the existing public `finalizeManual()` necessarily preserves that function's already accepted internal scoring and persistent-weight behavior; the integration adds no separate scoring authority and no way to choose its inputs.

### 4.3 Available read-only binding

The existing public views are sufficient:

- `poolId()` binds the immutable PoolId.
- `getConfigHash(epoch)` binds the epoch's opening configuration.
- `getState()` exposes phase, epoch, generation, observation end, grid, roster, allocation, config, policy, occupancy, and finalization reason.
- `getConfig()` exposes `callbackGracePeriod`.
- `getObservation()` exposes the observation cursor and end for close/finalize completeness checks.

No view or lifecycle production change is required. If a future target makes either write function owner-only, this adapter path stops. The minimal alternative would require a separately specified and independently reviewed owner/executor change; it must not be introduced as an owner bypass inside this keeper.

## 5. Architecture and trust boundaries

```text
Lasna 5318007                              Destination chain (Ethereum reference first)
-----------------                         ---------------------------------------------
Cron100 emitter                           canonical callback proxy
       |                                            |
       v                                            | msg.sender
EnsembleEpochReactive                               v
  onlySystem                              EnsembleReactiveAdapter
  exact cron filter                         onlyServiceProvider
  fixed lane config                         onlyCallbackSender(reactive == exact RC)
  bounded remainingRequests                 immutable Hook/PoolId/epoch/config
  requestKey from cron identity             consumed request keys
       |                                            |
       | requestCallbackV_1_0                       | exactly one of:
       | chainId / adapter / 600000                 |   Hook.requestClose()
       +------------------------------------------->|   Hook.finalizeManual()
                                                    |
                                                    v
                                          existing phase/time checks
```

There are three distinct transactions and evidence states:

1. the Lasna cron/Reactive transaction;
2. the callback request recorded by the system contract;
3. the later destination callback transaction and Hook state transition.

Reactive's `requestCallbackV_1_0` emits a `CallbackRequest` for network delivery; that request is not destination execution.[1] No atomicity is claimed among these steps. `requestClose()` and `finalizeManual()` always require separate callbacks and destination transactions.

## 6. Fixed lane configuration and identity

### 6.1 Constants

| Name | Value |
|---|---|
| `LASNA_CHAIN_ID` | `5318007` |
| `SYSTEM` | `0x8888888888888888888888888888888888888888` |
| `CRON_EMITTER` | `0x0000000000000000000000000000000000fffFfF` |
| `CRON100_TOPIC_0` | `0xb49937fb8970e19fd46d48f7e3fb00d659deac0347f79cd7cb542f0fc1503c70` |
| `REACTIVE_IGNORE` | `0xa65f96fc951c35ead38878e0f0b7a3c744a6f5ccc1476b313353ce31712313ad` |
| `CALLBACK_GAS_LIMIT` | `600000` |
| callback canonical string | `keepEpoch(address,address,uint64,bytes32,bytes32)` |
| callback selector | `0xeecbeb07` |
| request domain | `keccak256("ENSEMBLELP_REACTIVE_EPOCH_KEEPER_V1")` |

`Cron100` bills ticks even when `react()` does nothing, so the RC must support exact pause/unsubscribe and a bounded callback-request budget.[1]

### 6.2 RC immutables and bounded mutability

The RC constructor fixes:

- `DESTINATION_CHAIN_ID`;
- `HOOK`;
- `POOL_ID`;
- `EPOCH`;
- `EXPECTED_CONFIG_HASH`;
- `MAX_REQUESTS`, greater than zero;
- the owner used only for one-time recipient wiring, pause/resume, and no protocol state transition.

The destination epoch must already be open and independently validated **before RC deployment**. Direct destination reads must confirm the exact Hook, PoolId, current epoch, current/stored config hash, and non-superseded phase before the deployment agent authorizes construction. The required order is: validate the open destination epoch; deploy the RC, whose constructor immediately subscribes; deploy the adapter with that RC address; then call one owner-only `setCallback(address)` with the nonzero adapter. The recipient cannot be changed after being set. This preserves the documented deployment order while removing the template's indefinitely mutable recipient.[2]

**Arm-after-open rule:** there is no future-epoch deployment alternative. Operational `armed` means both `callback == ADAPTER` and `subscribed == true`; callback configuration alone is not armed. Because constructor subscription is active immediately, an unset callback is not paused and matching cron ticks remain billable even though `react()` returns without requesting a callback.[1] If an unavoidable deferral occurs after construction, the owner must call `pause()` immediately, disclose that construction-to-pause ticks could still be billed, and leave the lane unarmed. `resume()` requires a configured callback and repeats the complete fresh destination validation before resubscription. Arming or resuming against a future or already-superseded epoch is prohibited. No `startPaused` argument or other interface change is introduced; any such alternative requires a new design and fresh review.

`remainingRequests` starts at `MAX_REQUESTS` and decreases only when `react()` requests a callback. `pause()` unsubscribes the exact six-field filter. `resume()` covers debt, requires a configured recipient and nonzero remaining requests, and resubscribes the identical filter. Neither function changes Hook, PoolId, epoch, configuration, destination, gas, or request-key history.

The RC has no arbitrary target, data, value, or selector input. Its payload is always the exact five-argument callback with `address(0)` in the injected first slot. Omni overwrites that first address slot with the requesting RC address.[1]

### 6.3 Adapter immutables

The adapter constructor fixes and publicly exposes:

- `DESTINATION_CHAIN_ID`, which must equal `block.chainid` at construction;
- `HOOK`;
- `POOL_ID`;
- `EPOCH`;
- `EXPECTED_CONFIG_HASH`;
- `_SERVICE_PROVIDER`, the exact lane callback proxy;
- `_CALLBACK_SENDER`, the exact Lasna RC address.

The adapter has no owner and no setter for any field. `_CALLBACK_SENDER` is the Omni equivalent of the authorized Reactive sender historically called `rvmId` in older integration notes. **Omni has no separate RVM-side identity in this design:** the expected value is the RC address itself, and legacy `vmOnly`/RVM paths are prohibited. A wrong proxy or RC requires redeployment, consistent with the immutable callback-sender model.[2]

### 6.4 Request key

For an exact matching cron log, the RC computes:

```solidity
requestKey = keccak256(abi.encode(
    REQUEST_DOMAIN,
    address(this),                 // authorized RC / callback sender
    log_.chainId,                  // must be Lasna
    log_.contractAddress,          // must be cron emitter
    log_.topic0,                   // must be Cron100
    log_.blockNumber,
    log_.blockHash,
    log_.txHash,
    log_.logIndex,
    DESTINATION_CHAIN_ID,
    _callback,
    HOOK,
    POOL_ID,
    EPOCH,
    EXPECTED_CONFIG_HASH
));
```

This binds the application message to an ordered, auditable delivery identity rather than to epoch alone. The `LogRecord` fields needed for this binding exist in the pinned Omni interface.[8] A reorged cron log with a different block or transaction identity produces a different key; an exact duplicate produces the same key. Destination phase checks make both cases safe.

## 7. Destination state machine

### 7.1 Common validation

Before any no-op or write, `keepEpoch` must:

1. execute `onlyServiceProvider`, proving `msg.sender` is the exact proxy;
2. execute `onlyCallbackSender(reactive)`, proving the injected address is the exact RC;
3. reject a zero `requestKey`;
4. require `hook == HOOK`;
5. require `IEnsembleEpochKeeperHook(hook).poolId() == POOL_ID`;
6. require `epoch == EPOCH`;
7. require `expectedConfigHash == EXPECTED_CONFIG_HASH`, `getConfigHash(epoch) == expectedConfigHash`, and `getState().configHash == expectedConfigHash`;
8. require `getState().epoch == epoch`.

Authentication requires both proxy and RC checks; either alone is insufficient.[2] All external reads and writes are to the immutable allowlisted Hook. There is no user-selected target.

### 7.2 Action table

`consumed[requestKey]` is set only for an applied transition or an already-finalized idempotent success. It is not set for a not-due or non-actionable no-op. If a Hook call or postcondition fails, the whole adapter call reverts and any tentative consumption rolls back.

| Pre-state | Condition | Adapter behavior | Consumption |
|---|---|---|---|
| Any validated state | `consumed[requestKey]` | Emit `EpochKeepIgnored(DUPLICATE)` and return. | Unchanged. |
| `FINALIZED` | Matching epoch/config, including zero-valid or failed-allocation `NO_APPLIED_FORECAST` | Emit `EpochKeepIgnored(ALREADY_SATISFIED)`; no Hook call and no score record/hash. Zero-valid reaches this state directly from `lockCohort()`, never through `CLOSING`/`finalizeManual()`. | Set, so exact repeats are cheap no-ops. |
| `IDLE`, `COMMIT`, or `REVEAL` | Matching current epoch/config | Emit `EpochKeepIgnored(PHASE_NOT_ACTIONABLE)`; no Hook call. | Not set. |
| `ACTIVE` | `block.timestamp < observationEndsAt` | Emit `EpochKeepIgnored(NOT_DUE)`; no Hook call. | Not set; delayed delivery can still apply later. |
| `ACTIVE` | Observation initialized and time reached | Set pending consumption, call `requestClose()`, require post-phase `CLOSING`, emit `EpochKeepApplied(REQUEST_CLOSE)`. | Set on success. |
| `CLOSING` | Before `observationEndsAt + callbackGracePeriod` | Emit `EpochKeepIgnored(NOT_DUE)`; no Hook call. | Not set. |
| `CLOSING` | Grace reached but `lastObservedAt != observationEndsAt` | Revert `ObservationIncomplete`; never mark applied. | Unset by revert. |
| `CLOSING` | Grace reached and observation complete | Set pending consumption, call `finalizeManual()`, require post-phase `FINALIZED`, emit `EpochKeepApplied(FINALIZE_MANUAL)`. | Set on success. |

This state machine is deliberately safe under early, late, duplicate, reordered, manual-racing, and non-atomic delivery. A callback receipt alone never defines `APPLIED`; the adapter event is emitted only after the expected post-state is observed.

### 7.3 Manual recovery

Any caller can still invoke the Hook's public `requestClose()` or `finalizeManual()` directly. The same phase, time, occupancy, scoring, and rollback rules apply. Recovery never requires the RC owner and never changes a timestamp or observation. After manual close, the adapter can only finalize when due; after manual finalization, later callbacks become idempotent no-ops.

If the RC is indebted, paused, out of requests, or its callback repeatedly fails, the operator pauses further automation, funds through the proper fee route, and uses the direct public Hook path if the lifecycle is due. This is manual recovery, not Reactive success.

## 8. Required interfaces, types, events, and errors

The exact writer-facing declarations are specified in `docs/agents/REACTIVE-IMPLEMENTATION-02.md`. The security-relevant surface is summarized here.

### 8.1 RC events

- `CallbackRecipientSet(address indexed callback, uint256 indexed destinationChainId, address indexed hook, uint64 epoch, bytes32 expectedConfigHash)`.
- `KeeperPaused(address indexed owner)`.
- `KeeperResumed(address indexed owner, uint256 remainingRequests)`.
- `EpochCallbackRequested(bytes32 indexed requestKey, address indexed callback, address indexed hook, uint64 epoch, bytes32 expectedConfigHash, uint256 destinationChainId, uint256 cronBlockNumber, uint256 cronBlockHash, uint256 cronTxHash, uint256 cronLogIndex, uint64 gasLimit, uint256 remainingRequests)`.
- `DebtCovered(address indexed caller, uint256 amount)`.

The request event is the onchain link from cron identity to the destination `requestKey`.

### 8.2 Adapter events

- `EpochKeepApplied(bytes32 indexed requestKey, address indexed hook, uint64 indexed epoch, KeepAction action, Phase priorPhase, Phase resultingPhase, bytes32 expectedConfigHash)`.
- `EpochKeepIgnored(bytes32 indexed requestKey, address indexed hook, uint64 indexed epoch, KeepOutcome outcome, Phase observedPhase)`.
- `DebtCovered(address indexed caller, uint256 amount)`.

`KeepAction` is `NONE`, `REQUEST_CLOSE`, or `FINALIZE_MANUAL`. `KeepOutcome` is `DUPLICATE`, `NOT_DUE`, `PHASE_NOT_ACTIONABLE`, or `ALREADY_SATISFIED`.

### 8.3 Errors

The minimal payment/authentication boundary preserves the canonical error shapes `NotAuthorized(address,address)`, `CallbackNotAuthorized(address,address)`, `InsufficientFunds(uint256,uint256)`, and `TransferFailed()` so existing diagnostics can decode them. The pinned callback base uses `CallbackNotAuthorized` for a sender mismatch.[6]

Lane-specific failures are explicit: `InvalidLaneConfig`, `CallbackAlreadySet`, `CallbackNotSet`, `NoRequestsRemaining`, `InvalidAdapterConfig`, `HookMismatch`, `PoolMismatch`, `EpochMismatch`, `ConfigMismatch`, `ZeroRequestKey`, `ObservationIncomplete`, and `PostTransitionMismatch`. Admin calls use `NotOwner`; unexpected cron logs return without a callback rather than reverting as a billing-intensive filter.

## 9. Security invariants

1. **Two-sided authentication:** exact proxy caller and exact injected RC are mandatory.
2. **Single domain:** one adapter accepts one destination chain, Hook, PoolId, epoch, and config hash.
3. **Two writes only:** the only Hook write selectors emitted by adapter code are `requestClose()` and `finalizeManual()`.
4. **No fund movement:** no ERC-20 call, PoolManager unlock, Router/Vault call, position change, token transfer, bridge, swap, mint, burn, allocation, increase, reduction, or removal exists in keeper code.
5. **No direct scoring control:** no score, mark, weight, forecast, roster, policy, allocation hash, grid hash, or occupancy input is accepted from the RC or callback caller.
6. **No arbitrary execution:** no generic `(target, data, value)`, fallback dispatcher, delegatecall, or owner-selected Hook calldata exists.
7. **No owner bypass:** adapter has no owner; RC owner cannot alter the fixed lane or directly mutate the Hook.
8. **Idempotency:** exact duplicate request keys cannot repeat a transition; distinct/reordered callbacks cannot skip phase/time checks.
9. **Atomic rollback:** failed Hook calls and failed postconditions cannot leave a request consumed or emit an applied event.
10. **Locked identity and inventory conservation:** every keeper call leaves `_state.policyDigest`, `getPolicyDigest(epoch)`, the policy aggregate vector, policy grid/roster/allocation hashes and reason, `_state.rosterHash`, grid/config, `activePositionSetHash`, `allocationHash`, position liquidity, protocol token balances, and Vault supply unchanged. This does **not** claim that every `PolicyRecord` field or all persistent scoring state is unchanged.
11. **Expected finalization writes only:** for reachable one-/two-valid `CLOSING → FINALIZED` calls, the test oracle requires the exact expected `predictorScoreSetHash`, curator and epoch score records, valid-forecast `scored` flags, persistent weights, and next-epoch roster hash computed with the existing production `EnsembleScoring.score` oracle and production score-set/roster hashing. The adapter supplies none of these inputs. For zero-valid and other `NO_APPLIED_FORECAST` finalization, no curator/epoch score record or predictor score-set hash may be created and forecast scored flags, weights, and roster hash remain unchanged.
12. **Malformed scoring atomicity:** a malformed scoring result or scoring revert rolls back the entire Hook and adapter transition, including phase/reason changes, score/weight/roster writes, forecast flags, request-key consumption, and all applied/scoring events; the pre-call Hook and adapter state is retained.
13. **Bounded operation:** callback requests are capped; cron subscription can be paused; resume cannot reset the cap.
14. **Manual equivalence:** direct public recovery has the same authorization and time semantics as the automated path.

## 10. Finality, reorgs, duplicates, and non-atomic delivery

### 10.1 Evidence states

The monitor and evidence bundle must keep these states distinct:

- `CRON_OBSERVED`: exact Lasna cron transaction/log identified.
- `REACTIVE_APPLIED`: RC `react()` succeeded and emitted `EpochCallbackRequested`.
- `CALLBACK_REQUESTED`: system `CallbackRequest` and/or `getCallbacks` relation exists.
- `DESTINATION_RECEIPT_OBSERVED`: independent destination RPC returned a receipt.
- `DESTINATION_FINALIZED`: receipt block is canonical and at or below the RPC's finalized block.
- `LOCAL_ACTION_APPLIED`: adapter applied event and expected Hook post-state exist.
- `REORGED`, `FAILED`, `UNAVAILABLE`, or `MANUALLY_RECOVERED`: explicit alternatives, never collapsed into success.

Validators write callback records after delivery, and an empty callback array means no record yet rather than proven failure.[3]

### 10.2 Destination finality gate

For each destination callback:

1. read `eth_chainId` and require the exact lane;
2. read the receipt and require status `1` for an applied claim;
3. read the block at the receipt height and require the same block hash;
4. read `latest` and `finalized` blocks;
5. require `finalized.number >= receipt.number` and no finalized-hash conflict;
6. retain confirmations as a separate diagnostic, not a substitute for finality;
7. repeat after a later observation if the first result is pending or unavailable.

This is the exact independent destination policy implemented by WriterB's `destination` command. A testnet RPC's `finalized` tag is the declared evidence source; its absence is `UNAVAILABLE`/not final, never assumed final.

### 10.3 Lasna and cron reorgs

Retain cron chain, block number/hash, transaction hash, and log index from both the RC event and diagnostic trace. Require the Reactive transaction to relate to that exact cron identity. Recheck the Lasna block hash and sequencer/frontier evidence at acceptance time. The historical network capture's moving frontier is only a health observation, not a standing finality guarantee.

If a cron identity disappears or changes, mark the affected request `REORGED` and do not call it applied. A replacement cron identity produces a new request key; destination phase and post-state checks prevent a second close or finalize. If the destination receipt reorgs out, its consumed mapping and transition are also absent on the canonical branch, so a later valid callback can safely retry.

### 10.4 Duplicate and delayed callbacks

Exact duplicates carry the same request key and become no-ops after success. Distinct cron ticks carry different keys but cannot repeat a phase transition. A delayed close arriving after manual close follows the `CLOSING` rules; a delayed finalize arriving after manual finalization becomes `ALREADY_SATISFIED`. There is no exactly-once network assumption.

### 10.5 Non-atomicity

Cron evaluation, Reactive execution, callback request, destination inclusion, and finality are separate. Conditional-transaction research explicitly models evaluation delaying the eventual write; the implementation tests therefore treat delay and intervening manual writes as normal cases, not exceptional impossibilities.[12] No callback is described as atomic with a swap, allocation, close, or finalization.

## 11. Failure, debt, gas, and recovery policy

### 11.1 Debt and funding state

Any positive debt stops Reactive execution or callback delivery.[3] Balance, reserves, and debt are separate values. Before operation and after any failure, record:

- Lasna RC native balance, system-contract reserves, system-contract debt, active subscription count, payment failures, and react reverts;
- destination adapter native balance, proxy reserves, proxy debt, and proxy fee parameters;
- `canPay` and `canReact` diagnostics without treating them as destination proof.

The RC pays Lasna reaction fees in lREACT/REACT. Each destination adapter pays callback fees in that destination's native token, not lREACT.[2] Fee funds are operational budgets only and remain separate from protocol inventory.

Both contracts expose permissionless `coverDebt()` that reads the exact current debt and pays only the immutable service provider from the contract's own balance. Normal top-up uses the provider's `depositTo(address)` route in the separately authorized deployment process. No private key, keystore password, faucet, bridge, or funding action belongs to this design task.

### 11.2 Gas

`600000` is the retained requested callback gas limit, not a measurement. The documented protocol minimum is `100000`, and the Reactive transaction cap is `900000`; neither bound proves this implementation fits.[3] The proxy reserves overhead before invoking the adapter, so WriterA must measure actual adapter/Hook gas and the deployment process must decode the live callback configuration before operation.[2]

Required local measurements:

- `react()` gas for a matching cron tick, including one callback request, below the Reactive cap with explicit headroom;
- authenticated adapter no-op gas for duplicate, not-due, and already-finalized paths;
- a distinct authenticated zero-valid `FINALIZED/NO_APPLIED_FORECAST` adapter no-op measurement: `ALREADY_SATISFIED`, request key consumed, no Hook write, no score record or score-set hash, and unchanged inventory. Zero-valid `lockCohort()` finalizes immediately, so no zero-valid `CLOSING` state or `finalizeManual()` gas case may be manufactured;
- adapter plus real Hook `requestClose()` gas, including final occupancy flush;
- adapter plus real Hook `finalizeManual()` gas only for reachable one-valid and two-valid `CLOSING` fixtures supported by existing production tests;
- proxy `extraGas` and `maxChargeGas` read fresh on each destination;
- destination native-token upper bound recomputed from live fees and measured gas, not copied from the old estimate.

### 11.3 Failed callback

A failed callback can still be charged.[2] On `CallbackFailure`, reverted destination receipt, `InDebt`, `InsufficientGas`, authorization error, or Hook revert:

1. mark the callback failed and retain error data;
2. do not mark the request consumed offchain or the action applied;
3. check RC and adapter debt/reserves/balance and actual proxy overhead;
4. trace the exact Reactive transaction and destination receipt independently;
5. correct only the operational cause through a separately authorized action;
6. retry through a later valid cron callback or direct public Hook recovery;
7. require post-state and inventory checks before accepting recovery.

No automatic unbounded retry loop is permitted. Repeated authorization, domain, observation, or postcondition failures are stop conditions, not funding problems.

## 12. Retained cost estimate and budget rule

The retained Ethereum estimate assumed `reactGas = 200000` and `720` callbacks/day. It reported `0.03 REACT` per reaction, `797` Cron100 reactions/day, and `23.91144 REACT/day`, plus a destination upper-bound estimate of `0.00000000000825` native per callback and `0.00000000594` native/day at its captured fee inputs. Those figures are **planning assumptions, not current prices, measured gas, or a funding target**.

The implementation budget rule is:

- `MAX_REQUESTS` bounds destination callback requests for the lane/epoch;
- cron reactions continue until pause even if no callback is requested, so the operator must pause after confirmed finalization or abandonment;
- pre-operation lREACT budget must cover measured per-reaction cost times the maximum intended subscribed ticks plus explicit reserve headroom;
- each destination native budget must cover measured callback cost times `MAX_REQUESTS` plus proxy overhead and reserve headroom;
- the old `23.91144 REACT/day` figure must not be reused without a fresh `estimate_cost` using measured react gas and the actual request policy.

## 13. Exact onchain evidence judges can verify

A later accepted Ethereum reference run must provide all of the following; missing items remain unverified. Each close or finalize callback has its own seven-component relation/report whenever its request key differs; close and finalize evidence must never be merged under one expected key. The repaired monitor's exact source/manifest hashes, fresh executed test count, and fresh independent specification-review acceptance are prerequisites before any live aggregate can support G5/G6.

| # | Evidence | Verification relation |
|---|---|---|
| 1 | RC runtime and constructor/config readback | Lasna chain `5318007`; fixed destination, Hook, PoolId, epoch, config, gas, and request cap match the reviewed manifest. |
| 2 | Active RC-owned subscription | Exact chain `5318007`, cron emitter, Cron100 topic, three Omni wildcards; no deployer-EOA-owned active filter and no duplicate active filter. |
| 3 | Adapter runtime and immutable readback | Destination chain, exact proxy `_SERVICE_PROVIDER`, exact RC `_CALLBACK_SENDER`, Hook, PoolId, epoch, and config match. |
| 4 | Cron receipt | Exact Lasna transaction hash, log index, block number/hash, emitter, and topic. |
| 5 | Reactive receipt and RC event | `react()` succeeded; `EpochCallbackRequested.requestKey` binds the cron identity and fixed lane. |
| 6 | System callback record | `CallbackRequest`/`getCallbacks(reactiveTxHash)` names the same RC, destination chain, adapter, and eventual destination transaction; empty error data for success. |
| 7 | `decode-callback` result | Exact canonical signature, one Reactive-transaction source for post-deployment evidence, diagnostic verdict `OK_DECODE`, first address slot/gas valid, recipient code present, callback sender matches RC, destination debt zero/debt-clear true, and decoded destination/recipient/RC/`600000` gas match the request. Unknown required data is `UNAVAILABLE`; false or mismatched data is not acceptance. |
| 8 | Independent destination receipt | Correct chain, transaction hash, status, canonical block hash, latest/finalized blocks, confirmations, and finality result from direct RPC reads. |
| 9 | Adapter event | Same `requestKey`, Hook, epoch, action, prior phase, and resulting phase; ignored events are not represented as applied transitions. |
| 10 | Hook post-state and locked identity | `getState()` shows exactly `ACTIVE → CLOSING`, reachable one-/two-valid `CLOSING → FINALIZED`, or authenticated `FINALIZED/NO_APPLIED_FORECAST` no-op. Locked policy/config/roster/allocation/position-set identity remains unchanged. One-/two-valid finalization additionally matches the exact production scoring oracle for score-set hash, score records, scored flags, persistent weights, and next-epoch roster hash; zero-valid/no-applied creates none. |
| 11 | Occupancy evidence | Close flushes `lastObservedAt` to `observationEndsAt`; finalization cannot occur before end plus grace. |
| 12 | No-value-transfer evidence | No keeper-originated token/PoolManager/Router/Vault call or transfer; before/after inventory, position liquidity, protocol token balances, and Vault supply are unchanged except for explicitly separate operator fee balances. |
| 13 | Replay/recovery evidence | Exact duplicate is ignored; manual-before/after-callback cases cannot double transition; any failed/reorged path has explicit status and later valid evidence. |

The system contract's callback records include destination transaction hash and error data, but validators write them after delivery.[3] Judges must therefore use both the diagnostic relation and independent destination receipt/state evidence; neither alone is enough.

Historical sponsor material reinforces this evidence standard only: Atrium posts record Reactive prize winners at UHI8 and UHI9.[15][16] A Reactive retrospective says UHI9 judges checked whether callbacks actually fired onchain and describes epoch settlement as a relevant use case.[17] These are past results and a vendor retrospective, not proof of a current track, prize, eligibility, or safe EnsembleLP fund movement.

## 14. Research-to-test mapping

The papers inform concrete checks; they do not establish Reactive protocol guarantees or production security.

| Research | Design translation | Required concrete tests |
|---|---|---|
| XChainWatcher: decode multi-chain events, build relations, evaluate detection rules.[11] | Decode cron, RC request, callback record, `decode-callback`, destination receipt, adapter event, and Hook state into one relation keyed by cron identity and `requestKey`. | Wrong emitter/topic/chain; missing Reactive transaction; mismatched cron block/tx/log; missing/mismatched decode evidence; duplicate delivery; destination transaction mismatch; reverted receipt; reorged block; anomalous phase transition; missing finality. WriterB report checks plus WriterA event/state tests. |
| Conditional Transaction Mechanisms: evaluation delays the eventual write.[12] | Treat every callback as delayed and non-atomic; permit manual state changes between evaluation and write. | Early/not-due no-op; delayed close; delayed finalize; manual close before callback; manual finalize before callback; duplicate exact key; distinct keys racing one phase; callback request without delivery; no same-transaction atomicity claim. |
| XIR: bind application messages to authenticated delivery identity across protocol boundaries.[13] | Bind Lasna RC, cron identity, destination chain, proxy, adapter, Hook, PoolId, epoch, config, action, and request key. | Wrong RC with correct proxy; wrong proxy with correct RC; wrong destination; wrong Hook/PoolId/epoch/config; request-key collision controls when tx hash or log index changes; cross-lane replay fails. |
| Count of Monte Crypto: end-to-end value accounting detects anomalous cross-chain flows.[14] | This keeper has no bridge and should conserve protocol inventory by performing no value transfer at all. | Snapshot Router/Vault/Hook/token balances, position liquidity, active set, allocation hash, and Vault supply before/after every callback class; any unexpected delta fails. A behavior-mutating malicious mock Hook must make an unexpected token/value transfer and the unchanged real conservation assertion must FAIL; restoring the mock and rerunning GREEN proves oracle sensitivity without deleting the assertion. Bridge inflow/outflow accounting is `NOT_APPLICABLE`, not zero-valued evidence. |

## 15. Acceptance and writer gates

The full executable matrix is in `docs/agents/REACTIVE-IMPLEMENTATION-02.md`. The dependency order is binding:

1. **G0 — design packet complete:** this 02 design and 02 implementation instruction document exist with strict evidence citations.
2. **G1 — fresh independent design review 02:** a new Kimi K3.1 Pro reviewer accepts both 02 documents, the chosen seam, minimal-ABI/legal boundary, corrected scoring/no-op oracles, monitor interface, state machine, request identity, no-production-change conclusion, and writer interfaces. **No Solidity WriterA work precedes this verdict.**
3. **G1M — repaired-monitor handoff and fresh specification acceptance:** the monitor owner supplies exact SHA-256 hashes for every repaired source/test/manifest file and a fresh executed test count with skips/failures, then a fresh independent monitor specification reviewer accepts those exact hashes and evidence. This work remains file-disjoint from WriterA. No live aggregate may support G5/G6 before G1M passes, and G6 remains blocked until it passes.
4. **G2 — WriterA TDD:** exact disjoint protocol paths only; RED, minimal GREEN, regression, behavior-mutating oracle-sensitivity controls, real-Hook integration, and fork simulations.
5. **G3 — MCP source checks:** `check_rc_source` after every Reactive/callback source change, retaining source hash and report. No repeated plan/template regeneration is needed for the unchanged retained inputs.
6. **G4 — fresh reviews:** specification review first, then quality/security review on identical source/test hashes; repair and repeat as needed.
7. **G5 — deployment readiness:** separately owned Forge/Anvil and deployment design accepts exact manifests, canonical v4 addresses, gas, budgets, finality, recovery, and no-secret procedure. Any live monitor aggregate cited here must first satisfy G1M and contain all seven components.
8. **G6 — separately authorized testnet execution:** G1M plus subscription validation, health, origin/Reactive traces, callback decode, independent destination finality, Hook state/scoring oracle, replay, and no-value-transfer evidence all pass.
9. **G7 — later lanes:** Unichain and Base each repeat G5/G6 independently; Ethereum evidence is not reused as their proof.

No gate authorizes mainnet activity, publication, sponsor contact, or submission.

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
