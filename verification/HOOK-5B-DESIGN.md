# HOOK-5B Design: all-phase two-token vault exit

**Status: DESIGN ONLY — REPAIR 03. Production exit remains `NOT_IMPLEMENTED`. Fresh independent design re-review is required before implementation.**

This is a proposed implementation contract and test design, not an implementation, deployment approval, user-funds availability claim, or economic/security approval. Repair 03 resolves `HOOK-5B-DESIGN-REVIEW-03.md` F6 by preserving both HOOK-5A remainder fields exclusively as scaled deposit accumulators and making all withdrawal residues per-exit, mark-bound evidence with explicit evaluation/application semantics. It preserves Repair 02's F5/F15 exact-proportional comparator controls and Repair 01's F1–F4 closures. The current HOOK-5A regression basis reported by `verification/HOOK-5A-REVIEW-MANIFEST-02.json` is **190 Forge identities and 77 full Python discovery tests**, including the earlier 188 HOOK-5A identities, the preflight's 165 Forge identities, and the 18 math-fixture tests as subsets. The final accepted HOOK-5A manifest controls: if its accepted identities, counts, or integration assumptions differ, HOOK-5B must rebase to that manifest before implementation acceptance. The HOOK-5 preflight specification review `PASS` and quality/security review `APPROVED` cover test-only preflight evidence only. No production or test source is changed by this design.

Binding inputs reviewed:

- `docs/CONTRACTS.md` §7.1 and §7.2;
- `MATH.md` §6.2 and §6.5;
- `PRD.md` §3.2 and the active-phase exception in §4;
- `PLAN.md` §6;
- `verification/HOOK-5-PREFLIGHT.md`, its manifest, specification review, and quality review;
- `verification/HOOK-5B-DESIGN-REVIEW-03.md`, prior Repair 01/02 receipts and reviews, and `verification/HOOK-5A-REVIEW-MANIFEST-02.json`;
- `EnsembleRouter.sol`, `EnsembleHook.sol`, `EnsembleEpochController.sol`, `EnsembleVault.sol`, `EnsembleTypes.sol`, `AllocationExecutionTypes.sol`, `VaultTypes.sol`, `Inventory.sol`, `ReturnAccounting.sol`, `DirectPositionRegistry.sol`, and `ExitPreflightRouter.sol`.

## 1. Selected v0.1 behavior

The design selects the following bounded envelope:

1. One Solmate ERC20 accounting-share token from HOOK-5A represents a two-token claim. This is not ERC-4626.
2. A shareholder or an approved operator can exit in every lifecycle phase. No phase, oracle, mark, forecast, score, benchmark, HWM, Reactive callback, close, or finalization check gates the technical exit.
3. The Vault authenticates `B`, `T`, share ownership/allowance, nonce, recipient, current inventory, and support descriptors. The Router independently revalidates every asset boundary.
4. One fixed PoolId and ordinary ERC20 `token0`/`token1` are supported. Native currency, ERC6909 settlement, rebasing, fee-on-transfer, underpaying, and arbitrary callback tokens are unsupported.
5. Production inventory is exactly cash-only (`K=0`), one live center position (`K=1`), or the fixed five-range set (`K=5` as originally applied, including defensive zero-liquidity rows). Production `K=2..4` is not defined or admitted. The preflight's `K=2..4` probes remain test-only primitive evidence, not production fixtures or gas requirements.
6. Every nonzero position first performs zero-liquidity collection of all currently attributable fees. A partial exit then burns `floor(B*L/T)` only when that value is nonzero. A full exit burns all `L`. A zero-liquidity row is retained in the canonical residual rows but core calls for that row are skipped.
7. Pre-exit free cash, in-flight position fees, reduction principal, non-position claims, and named obligations remain separate. Combined per-token minimums apply to the actual user payout, not to position output alone and not to a quote-valued amount.
8. Partial exits are repeatable. Full exit removes all current positions, collects all supported claims, pays all named obligations, leaves zero supported Router token residuals, clears current inventory, and unconditionally retires and clears/quarantines the active comparator. Share supply reaches zero only when the complete full-exit transaction and all of these postconditions succeed. The next zero-supply IDLE deposit starts a fresh generation.
9. Active exits do not mutate phase, observation origin, tick chain, elapsed bins, swap count, historical active-set hash, allocation hash, score, or policy state.
10. `rho=0`; there is no fee mint, crystallization, or HWM mutation. Comparator accounting is a separate, failure-isolated post-exit transition with the exact withdrawal and closure rules in §10. A partial exit keeps the comparator available only after a requested, valid, **exact-proportional** transition: a positive quote flow burns a positive synthetic amount with zero scaled synthetic withdrawal remainder, while a zero quote flow burns zero and has zero synthetic remainder. No update, invalid mark, failure, zero-burn positive flow, nonzero synthetic withdrawal remainder, or otherwise unrepresentable flow makes it sticky-unavailable without reverting technical settlement. `actualRemainderTotal` and `syntheticRemainderTotal` remain exclusively the HOOK-5A scaled **deposit** accumulators in quoteAtomic-times-actual-share and quoteAtomic-times-synthetic-share units respectively. Every partial exit—applied, rejected, or not requested—leaves both byte-for-byte unchanged. Withdrawal residues exist only as per-exit, mark-bound evidence with explicit `NOT_REQUESTED`/`UNAVAILABLE`/`EVALUATED` and applied flags; no cumulative quote-denominated withdrawal total is stored or added across exits or marks. Rejected attempts leave basket, supply, and both deposit accumulators byte-for-byte unchanged and quarantined. Later deposits in that inception are blocked while unavailable.
11. Owner-removal cash synchronization is **exit-mediated**. Actual Router cash is authoritative and cached Vault cash never gates a technical exit. After owner removal/reset, deposits remain blocked until a remaining or last shareholder successfully performs a `K=0` exit that refreshes cached cash to actual residual cash. A later same-inception deposit additionally requires an available comparator; a last-holder full exit instead clears the generation for fresh inception. No direct owner-operation callback is selected for v0.1.

## 2. Evaluation of the proposed architecture: required refinements

The proposed direction is sound only with the following corrections.

### 2.1 Library execution needs an authenticated Router self-call, not library storage mutation

A public linked library invoked with `DELEGATECALL` has `address(this)==Router` but preserves the caller's `msg.sender`. A direct call to that same library has `address(this)==DirectExitExecution`. Therefore:

- the manager-only outer Router callback authenticates the manager and pending digest;
- it makes an external self-call to a Router `executeDirectExit` function;
- that function alone checks `msg.sender==address(this)` and rechecks the digest;
- it delegatecalls `DirectExitExecution.execute`;
- the library checks `address(this)==operation.router`, never authorizes with `msg.sender`, and performs only core/token/claim work plus arithmetic;
- the Router self-call, after the library returns, performs all Router storage transitions and the narrow Hook center-liquidity callback.

The library must not declare Router, Hook, or Vault storage layouts and must not write their storage directly. This avoids duplicate layout declarations, direct-library impersonation, and authorization mistakes inside delegatecall.

### 2.2 Vault-only validation is insufficient

User-supplied rows are not authoritative merely because the Vault checked them. The Router entrypoint and the library inside the manager callback must independently validate:

- current epoch and inventory kind;
- the current Router/Hook hash;
- deterministic row order and exact row count;
- the derived PoolKey/PoolId;
- actual core liquidity for `(PoolId, Router, lower, upper, salt)`;
- the rule that `K=0` is permitted only when no center or five-range inventory is live.

The hash authorizes the row identities and expected liquidity; core reads prove the actual current liquidity.

### 2.3 “Skip zero rows” must not mean “omit rows from the hash”

A zero-liquidity poke on an empty pinned-core position reverts `CannotUpdateEmptyPosition`. The library must skip collection and burn calls for a row whose actual liquidity is zero. It must not silently drop that row from a fixed five-range residual array or accept an omitted nonzero row. Partial residual hashes use the complete canonical row array with updated liquidity values.

### 2.4 Actual Router token balances, not a cached Vault cash ledger, are authoritative

Legacy owner removal and center increase/reduce can change Router cash outside a Vault exit. The Router snapshots actual token balances immediately before unlock. The Vault cash fields are an accounting cache updated to the actual post-exit residual, never a technical-exit gate and never a duplicate position ledger.

v0.1 selects **exit-mediated synchronization**, not a direct Router/Hook-to-Vault owner-operation callback:

- `EnsembleVault.exit` and `EnsembleRouter.exit` do not call `Inventory.requireCashOnly` and do not compare cached cash with actual cash before settlement. The receipt's actual pre-exit balances and actual post-exit residuals replace the cache only after technical success.
- The existing deposit path retains exact `Inventory.requireCashOnly` equality. Consequently, owner removal, center increase/reduce followed by removal, and reset can leave deposits blocked even though exits remain available.
- After owner removal and reset to `IDLE`, a remaining shareholder performs a `K=0` exit with empty rows and zero current inventory hash. For `0<B<T`, actual residual cash is paid pro rata and the cache is set to the exact remaining Router balances. A later deposit is admitted only if that same exit also left the comparator available through §10's exact-proportional transition. With `updateComparator=false`, an invalid mark, a comparator revert/false return, a zero-burn positive flow, a nonzero synthetic withdrawal remainder, or another unrepresentable flow, the cache is synchronized but same-inception deposits remain blocked by `ComparatorUnavailable`.
- A last shareholder performs the same `K=0` exit with `B=T`. It pays all actual residual cash, requires zero Router supported-token residuals, sets supply and cached cash to zero, retires/clears the active comparator, and permits a fresh zero-supply inception once the Hook is `IDLE`. No separate synchronization exit is required after that full exit.
- Owner operations themselves never mutate the Vault cache or comparator and never call the Vault. There is no unspecified direct callback, callback failure mode, or callback reentrancy path in v0.1.

### 2.5 Clearing descriptors alone does not prove “exactly once”

An owner could otherwise clear and later re-add the same claim or obligation. The Vault must persist consumed claim and obligation IDs, reject reuse during configuration, bind a support version into the support hash, and mark IDs consumed only after Router success. Old descriptors disappear after exit; later exits use resulting free cash unless explicitly new, unique support descriptors have been configured and the user accepts their new hash.

### 2.6 Dust requires a no-burn branch

When `0<B<T` and `floor(B*L/T)==0`, the library still collects all attributable fees and pays `floor(B*fee/T)`, but it must not issue a second zero-delta `modifyLiquidity` call masquerading as a burn. Reduction principal is zero, liquidity is unchanged, and the current position hash remains unchanged for that row.

### 2.7 Donations need separate partial and full rules

- A donation before the pre-exit snapshot is free cash and participates pro rata.
- A cross-token donation during a claim is not claim attribution and does not enter the current cash leg.
- A partial exit may retain that donation as additional backing for remaining holders; the receipt identifies it separately.
- A full exit reverts on any final supported token residual, including a donation. Disabling the donation must permit an exact retry.

### 2.8 Legacy removal must use current residual evidence while preserving original evidence

For five-range inventory, `fiveRangePositionSetHash` and `fiveRangeAllocationEvidenceHash` remain immutable application evidence. A new `fiveRangeCurrentPositionSetHash` is the only mutable current-set hash. Legacy removal validates current residual rows against the new hash, skips actual zero-liquidity rows, clears active/current state, and leaves the original hashes and Hook observation hash unchanged.

For center inventory, `_centerPositions` remains the current row. The exit callback changes only its liquidity. Historical `_state.activePositionSetHash`, allocation evidence, and observation fields are untouched.

### 2.9 Comparator failure is isolated, but its lifecycle is unconditional

A normal internal comparator revert after payout would roll back the technical exit. The Vault therefore uses an external self-call to an only-self comparator transition inside `try/catch`. The comparator subcall is atomic by itself.

Every successful technical exit then has exactly one comparator lifecycle outcome:

- a partial exit with `updateComparator=true` remains available only if §10's complete exact-proportional transition succeeds, including positive burn and zero scaled synthetic withdrawal remainder for every `F>0`;
- `updateComparator=false`, an invalid/stale mark, arithmetic failure, false return, revert, zero-burn positive flow, nonzero synthetic withdrawal remainder, token-leg bound failure, post-basket quote mismatch, or other unrepresentable flow makes the current inception sticky-unavailable while leaving its basket/supply and both scaled deposit accumulators byte-for-byte unchanged as quarantined historical state;
- per-exit withdrawal evidence is `NOT_REQUESTED` when no update was requested, `UNAVAILABLE` when a requested calculation cannot be fully evaluated, and `EVALUATED` when both typed withdrawal values were computed, whether the transition was then applied or rejected; an evaluated rejection retains its actual nonzero values and must never be serialized as an applied or zero-residue transition;
- no `actualWithdrawalResidueTotal`, cumulative synthetic withdrawal remainder, or other cross-exit/cross-mark withdrawal accumulator exists;
- comparator unavailability blocks later same-inception preview/deposit and can never be cleared by another exit in that inception, but never blocks a technical exit, payout, cash synchronization, share burn, or residual-inventory commit;
- every full actual exit unconditionally writes the generation's retirement evidence, including its typed per-exit withdrawal evidence and pre-attempt scaled deposit accumulators, and clears active `passiveBasket0`, `passiveBasket1`, `benchmarkShares`, both active **deposit** accumulators, active inception hash, and comparator availability after any requested comparator attempt. This occurs for no-update, invalid-mark, false/revert, zero-burn, nonzero-synthetic-remainder, other unrepresentable-flow, and exact-closure paths alike.

The technical receipt, share burn, actual cash update, support consumption, and full-exit clearing are not undone by comparator failure. Only the isolated comparator subcall may fail without reverting settlement; the outer full-exit retirement/clearing writes are mandatory atomic postconditions.

### 2.10 Size is a hard design constraint, not an assumption

The accepted Hook has only 596 runtime bytes of EIP-170 headroom. The two narrow Hook additions must fit; otherwise implementation stops for a separately reviewed size refactor. The Router has 3,460 bytes of accepted headroom. No authorization, residual, or reconciliation check may be removed merely to fit.

## 3. Exact file ownership

Paths are relative to `/Users/aaryanguglani/Projects/ensemble-lp`.

### HOOK-5B implementation ownership after this design is approved

- Create `protocol/src/types/DirectExitTypes.sol` — all shared Router/Vault exit operation, descriptor, and receipt types.
- Create `protocol/src/libraries/DirectExitExecution.sol` — linked, stateless execution and inventory-validation library.
- Modify `protocol/src/EnsembleRouter.sol` — Vault wiring, exit entrypoint, callback domain, only-self execution/commit, current five-range hash, and residual-aware legacy removal.
- Modify `protocol/src/EnsembleHook.sol` — center current-row view and narrow Router-only residual-liquidity callback.
- Create `protocol/test/fixtures/DirectExitAdversaries.sol` — narrow claim, token, callback, and donation adversaries.
- Create `protocol/test/integration/DirectExitLifecycle.t.sol` — accounting, phase, residual, legacy, and reset tests.
- Create `protocol/test/integration/DirectExitFailureRecovery.t.sol` — authorization, reentrancy, rollback, and retry tests.
- Create `protocol/test/integration/DirectExitGas.t.sol` — operation-level production-path gas measurements.
- Create the final verification/review artifacts only after implementation and execution exist.

### HOOK-5A ownership; required integration, not edited by HOOK-5B

- `protocol/src/EnsembleVault.sol`
- `protocol/src/types/VaultTypes.sol`
- `protocol/src/libraries/Inventory.sol`
- `protocol/src/libraries/ReturnAccounting.sol`
- `protocol/test/unit/Inventory.t.sol`
- `protocol/test/unit/ReturnAccounting.t.sol`
- `protocol/test/integration/TwoAssetDeposit.t.sol` and other deposit-only tests

HOOK-5A imports shared exit types from `DirectExitTypes.sol`; it must not redefine them. HOOK-5B does not edit the accepted preflight fixture or its tests. Existing lifecycle tests should remain source-compatible: with no prior partial exit, current and original five-range hashes are equal.

## 4. Shared types and external interfaces

The following are schema definitions, not implementation bodies.

### 4.1 `DirectExitTypes.sol`

```solidity
bytes32 constant DIRECT_EXIT_DOMAIN = keccak256("ENSEMBLELP_DIRECT_EXIT_V1");
bytes32 constant DIRECT_EXIT_SUPPORT_DOMAIN = keccak256("ENSEMBLELP_DIRECT_EXIT_SUPPORT_V1");

enum ExitInventoryKind { NONE, CENTER, FIVE_RANGE }

struct ExitClaimDescriptor {
    bytes32 id;
    address source;
    uint8 tokenIndex;       // 0 or 1
    uint256 expectedAmount; // token atoms
}

struct ExitObligationDescriptor {
    bytes32 id;
    address recipient;
    uint8 tokenIndex;       // 0 or 1
    uint256 amount;         // token atoms
}

struct DirectExitRequest {
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    PlannedPosition[] positions; // canonical current rows; liquidity is expected actual L
    uint256 sharesBurned;        // B, authenticated by Vault
    uint256 totalSharesBefore;   // T, authenticated by Vault
    uint64 nonce;                // current Vault nonce for shareOwner
    uint64 supportVersion;       // current Vault support version
    address shareOwner;
    address initiator;           // owner or approved operator
    address recipient;
    uint256 minToken0Out;
    uint256 minToken1Out;
    bytes32 expectedInventoryHash;
    bytes32 expectedSupportHash;
    ExitClaimDescriptor[] claims;
    ExitObligationDescriptor[] obligations;
}

struct DirectExitOperation {
    bytes32 domain;              // DIRECT_EXIT_DOMAIN; first callback word
    address router;
    address vault;
    PoolKey key;                 // derived from Hook, never supplied by user
    bytes32 poolId;
    DirectExitRequest request;
    uint256 preExitFreeCash0;    // Router balance immediately before unlock
    uint256 preExitFreeCash1;
}

struct DirectExitLegReceipt {
    PlannedPosition position;    // position.liquidity == liquidityBefore
    uint128 liquidityBefore;
    uint128 liquidityBurn;
    uint128 liquidityAfter;
    uint256 fullPrincipal0;      // comparator snapshot for all L, token atoms
    uint256 fullPrincipal1;
    uint256 attributableFee0;
    uint256 attributableFee1;
    uint256 collectionCallerDelta0;
    uint256 collectionCallerDelta1;
    uint256 burnFee0;
    uint256 burnFee1;
    uint256 reductionPrincipal0;
    uint256 reductionPrincipal1;
    uint256 positionFeePay0;
    uint256 positionFeePay1;
}

struct DirectExitReceipt {
    bytes32 operationDigest;
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    bytes32 inventoryHashBefore;
    bytes32 inventoryHashAfter;
    bytes32 supportHashBefore;
    uint256 sharesBurned;
    uint256 totalSharesBefore;
    uint256 preExitFreeCash0;
    uint256 preExitFreeCash1;
    uint256 preExitPositionPrincipal0;
    uint256 preExitPositionPrincipal1;
    uint256 collectedFee0;
    uint256 collectedFee1;
    uint256 reductionPrincipal0;
    uint256 reductionPrincipal1;
    uint256 coreTaken0;
    uint256 coreTaken1;
    uint256 collectedNonPositionClaim0;
    uint256 collectedNonPositionClaim1;
    uint256 namedObligation0;
    uint256 namedObligation1;
    uint256 positionFeePay0;
    uint256 positionFeePay1;
    uint256 positionExitPay0;
    uint256 positionExitPay1;
    uint256 cashClaimPay0;
    uint256 cashClaimPay1;
    uint256 payout0;
    uint256 payout1;
    uint256 expectedResidual0;
    uint256 expectedResidual1;
    uint256 donation0;
    uint256 donation1;
    uint256 routerResidual0;
    uint256 routerResidual1;
    DirectExitLegReceipt[] legs;
}

interface IEnsembleExitClaimSource {
    function collect(bytes32 claimId, Currency currency, uint256 expectedAmount)
        external
        returns (uint256 collected);
}
```

The support hash is:

```text
keccak256(abi.encode(
    DIRECT_EXIT_SUPPORT_DOMAIN,
    block.chainid,
    vault,
    router,
    poolId,
    supportVersion,
    claims,
    obligations
))
```

v0.1 bounds are at most one nonzero claim descriptor per token and one nonzero obligation descriptor per token (`<=2` of each). Zero amounts use an omitted descriptor. IDs are nonzero and unique. This matches the measured preflight envelope while leaving generalization for a later reviewed slice.

### 4.2 Router additions

```solidity
address public vault;
mapping(uint64 epoch => bytes32 currentHash) public fiveRangeCurrentPositionSetHash;

function setVault(address vault_) external; // owner-only, one-time, identity-checked

function validateDirectExitInventory(
    uint64 epoch,
    ExitInventoryKind kind,
    PlannedPosition[] calldata positions
) external view returns (bytes32 currentHash);

function exit(DirectExitRequest calldata request)
    external
    returns (DirectExitReceipt memory receipt); // Vault only

function executeDirectExit(DirectExitOperation calldata operation)
    external
    returns (DirectExitReceipt memory receipt); // Router self-call only
```

`setVault` rejects zero, repeat configuration, wrong Router/Hook/manager/PoolId, and token-order mismatch. It is called only after the HOOK-5A Vault is deployed and before user funds are admitted.

The pending digest is exactly:

```text
keccak256(abi.encode(
    block.chainid,
    address(this),       // Router
    hook,
    manager,
    operation            // contains domain, Router, Vault, key, PoolId,
                         // full request, and pre-exit cash
))
```

The existing single `_pendingOperationDigest` slot is reused. No second pending ledger is introduced.

### 4.3 Hook additions

```solidity
function centerPosition(uint64 epoch)
    external
    view
    returns (PlannedPosition memory current);

function updateCenterPositionAfterExit(uint64 epoch, uint128 liquidityAfter)
    external; // Router only
```

The callback requires `msg.sender==router`, `epoch==_state.epoch`, and `liquidityAfter<=_centerPositions[epoch].liquidity`. It writes only `_centerPositions[epoch].liquidity` (or deletes the row when zero). It has no phase check and does not touch `_state`, `_policies`, scores, timestamps, ticks, or elapsed bins. Equality is required for a dust partial exit.

### 4.4 Library functions

```solidity
library DirectExitExecution {
    function validateInventory(
        IPoolManager manager,
        address router,
        address hook,
        uint64 epoch,
        ExitInventoryKind kind,
        PlannedPosition[] memory positions
    ) public view returns (bytes32 currentHash);

    function execute(
        IPoolManager manager,
        address hook,
        DirectExitOperation memory operation,
        bytes32 operationDigest
    ) public returns (DirectExitReceipt memory receipt);
}
```

`execute` first requires `address(this)==operation.router`. It contains no `msg.sender` check and no storage declaration. `validateInventory` is safe as a direct view call because it mutates nothing and receives the explicit position-owner Router.

### 4.5 HOOK-5A Vault interface required by this design

`VaultTypes.sol` composes shared types and adds comparator fields; it does not duplicate them.

```solidity
struct VaultExitRequest {
    address shareOwner;
    uint256 sharesBurned;
    uint256 expectedTotalSupply;
    uint64 expectedNonce;
    uint64 epoch;
    ExitInventoryKind inventoryKind;
    PlannedPosition[] positions;
    bytes32 expectedInventoryHash;
    bytes32 expectedSupportHash;
    address recipient;
    uint256 minToken0Out;
    uint256 minToken1Out;
    bool updateComparator;
    CommonMark comparatorMark;
}

enum ComparatorEvaluationStatus { NOT_REQUESTED, UNAVAILABLE, EVALUATED }

struct ComparatorExitEvidence {
    ComparatorEvaluationStatus evaluationStatus;
    bool transitionApplied;
    CommonMark mark;                    // valid iff evaluationStatus == EVALUATED
    uint256 actualEntitlementQuote;     // E; quoteAtomic at this mark, iff EVALUATED
    uint256 actualWithdrawalQuote;      // F; quoteAtomic at this mark, iff EVALUATED
    uint256 actualWithdrawalResidue;    // E-F; quoteAtomic at this mark, iff EVALUATED
    uint256 syntheticBurn;              // synthetic shares, iff EVALUATED
    uint256 syntheticWithdrawalRemainder; // quoteAtomic*syntheticShare, iff EVALUATED
}

struct VaultExitReceipt {
    DirectExitReceipt technical;
    uint256 actualSupplyAfter;
    uint256 benchmarkSupplyAfter;  // active value after exit; zero on every full exit
    uint64 generation;             // exited generation, including after retirement
    bytes32 inceptionHash;         // exited historical identity, not necessarily active after exit
    bool comparatorAvailable;      // active availability after exit; false on every full exit
    ComparatorExitEvidence comparatorEvidence;
    bool comparatorClosureExact;   // historical closure evidence only; never active availability
}

struct ComparatorSnapshot {
    uint256 passiveBasket0;
    uint256 passiveBasket1;
    uint256 benchmarkShares;
    uint256 actualRemainderTotal;    // DEPOSIT ONLY: quoteAtomic*actualShare
    uint256 syntheticRemainderTotal; // DEPOSIT ONLY: quoteAtomic*syntheticShare
                                     // unchanged by attempts/partials; full outer clear zeroes active
    uint64 generation;
    bytes32 inceptionHash;
    bool available;
}

struct ComparatorRetirementRecord {
    bytes32 operationDigest;
    uint64 generation;
    bytes32 inceptionHash;
    ComparatorSnapshot before;
    ComparatorSnapshot afterAttempt;
    bool updateRequested;
    ComparatorExitEvidence withdrawalEvidence; // per-exit only; never cumulative
    bool exactClosure;
}

mapping(uint64 generation => InceptionRecord) public inceptionRecords;
mapping(uint64 generation => ComparatorRetirementRecord) public comparatorRetirements;

function exit(VaultExitRequest calldata request)
    external
    nonReentrant
    returns (VaultExitReceipt memory receipt);

function configureExitSupport(
    ExitClaimDescriptor[] calldata claims,
    ExitObligationDescriptor[] calldata obligations
) external; // Hook owner only, nonReentrant

function exitSupportHash() external view returns (bytes32);
function nextExitNonce(address shareOwner) external view returns (uint64);
function getInceptionRecord(uint64 generation) external view returns (InceptionRecord memory);

function applyComparatorExit(
    DirectExitReceipt calldata technical,
    CommonMark calldata mark
) external returns (bool applied, ComparatorExitEvidence memory evidence);
// Vault self-call only; exact-proportional rules in §10
```

`ComparatorExitEvidence` has exact optional-evidence semantics. `NOT_REQUESTED` is used only when `updateComparator=false`; `UNAVAILABLE` is used when a requested attempt cannot compute the complete marked `E`, `F`, burn, and both residues; `EVALUATED` means every evidence field is available and typed at the included mark, including on a rejected zero-burn, nonzero-synthetic-remainder, leg-bound, requote, or closure attempt. `transitionApplied=true` is permitted only with `EVALUATED` and a fully successful §10 transition, and the returned `applied` flag must always equal `evidence.transitionApplied`. For `NOT_REQUESTED` and `UNAVAILABLE`, numeric evidence fields are zero-filled ABI placeholders, are not available, and must not be interpreted as zero residues. For an evaluated rejection, the evidence retains the computed values—especially a nonzero `syntheticWithdrawalRemainder`—while `transitionApplied=false`. No field in this struct or elsewhere accumulates withdrawal evidence across exits or marks. `VaultExitReceipt.comparatorClosureExact` is false on every partial exit and, on a full exit, equals the retirement record's `exactClosure`.

`Inventory.State` and `InventorySnapshot` add `bool comparatorAvailable`. The two mappings above are `EnsembleVault` storage declarations; the structs belong in `VaultTypes.sol`. `Inventory.initialize` requires the completely cleared zero-supply state in §10.5, sets `comparatorAvailable=true`, and the inception path writes both `_inception` and `inceptionRecords[newGeneration]`. `Inventory.recordLater` requires availability and is the only operation that adds to `actualRemainderTotal` and `syntheticRemainderTotal`, using only that deposit's scaled `DepositEvidence.actualRemainder` and `.syntheticRemainder`. The existing no-argument `getInceptionRecord()` remains source-compatible and returns the latest historical inception; the generation overload returns immutable historical evidence even after active state is cleared. `_inception` is therefore historical/latest evidence, not authority for the active comparator.

The Vault transforms `VaultExitRequest` into `DirectExitRequest`: it supplies actual `T`, actual nonce, actual support version, `initiator=msg.sender`, and the stored descriptor arrays. It never accepts `T`, descriptors, or support version as user-asserted facts. Before calling the Router it snapshots the active comparator into `ComparatorSnapshot.before`; after any requested comparator attempt it snapshots `afterAttempt`. A full exit writes exactly one `comparatorRetirements[generation]` record, including the per-exit `withdrawalEvidence`, before clearing active state. A partial exit writes no retirement record and no cumulative withdrawal storage; its evidence exists only in the receipt and events.

## 5. Authoritative inventory model

### 5.1 Current hashes

- `NONE`: current hash is `bytes32(0)` and rows are empty. Both center current liquidity and five-range active/current state must be empty. `NONE` with empty rows/hash zero is the only admitted inventory after center removal, five-range removal, or full exit.
- `CENTER`: exactly one row with **nonzero** liquidity. Its salt/lower/upper/liquidity must equal `hook.centerPosition(epoch)`. Current hash is always `DirectPositionRegistry.positionSetHash(chainId, poolId, Router, rows)` for that one live row. A zero-liquidity or deleted center row is not a live `CENTER` request and must use `NONE`; no zero-row center hash is defined.
- `FIVE_RANGE`: exactly the fixed five current rows. Hash must equal `fiveRangeCurrentPositionSetHash[epoch]`; active must be true. Rows remain in deterministic `(lower,upper,salt)` order. PoolId is fixed, so this is the specified `(poolId,lower,upper,salt)` ordering for the supported single-pool design. Defensive zero-liquidity rows remain canonical `K=5` rows.

No other production count or kind exists. In particular, `K=2..4`, a one-row zero-liquidity `CENTER`, and `NONE` with nonempty rows or nonzero hash revert `InvalidPositionSet`/`InventoryMismatch`. Both center and five-range live simultaneously is `DirectExitInventoryConflict`. Supplying `NONE` or a smaller set while either is live is `LiveInventoryOmitted`.

### 5.2 Application and historical evidence

- Center application already stores `_centerPositions`; no new center ledger is added.
- Five-range application sets both `fiveRangePositionSetHash[epoch]` and `fiveRangeCurrentPositionSetHash[epoch]` to the original application hash.
- `fiveRangePositionSetHash`, `fiveRangeAllocationEvidenceHash`, `EpochState.activePositionSetHash`, and allocation hashes are never rewritten by exit or legacy removal.

### 5.3 Partial exit

- Five-range: active remains true; current hash becomes the hash of all five rows with actual `liquidityAfter` values.
- Center: Hook current liquidity becomes actual `liquidityAfter`; historical state is unchanged.
- Dust partial: liquidity and current position hash can remain unchanged while supply, cash, fee checkpoints, support version, and nonce change.

### 5.4 Full exit

- Five-range: active becomes false and current hash becomes zero.
- Center: current row liquidity becomes zero and the row is deleted.
- The next exit request uses `NONE`, an empty row array, and `expectedInventoryHash=bytes32(0)`; a zero-liquidity center row is never a live `CENTER`.
- Original position/allocation evidence remains available for historical reads.
- The Vault independently performs the unconditional comparator retirement/clearing in §10.4. Full-exit success is not complete until supply, cached cash, active comparator fields, and current Router/Hook inventory all satisfy §7.5.

### 5.5 Legacy owner operations and reset

Five-range legacy removal now checks:

1. current epoch is `FINALIZED` and active is true;
2. supplied rows hash to actual current hash and stored current hash;
3. stored original hash still equals `state.activePositionSetHash`;
4. every supplied row's liquidity equals actual Router-owned core liquidity.

A zero row is receipted as zero and skipped. A nonzero row is fully burned with the existing exact principal-plus-fee removal path. Success clears active/current only. The receipt's historical `activeSetHash` remains the original application hash; the operation's existing `activePositionSetHash` field carries the current hash for ABI compatibility.

Center legacy removal already uses `_centerPositions`; after a partial exit it therefore burns exactly the residual liquidity. Center increase/reduce also continue from that residual value. Every successful center or five-range owner removal leaves `NONE`/empty rows/hash zero. These owner operations do not update Vault cached cash or comparator state.

`resetEpoch` continues to reject nonzero center current liquidity or true five-range active state. Consequently:

- a partial exit still blocks reset;
- full exit permits reset only after the ordinary close/finalize path;
- legacy residual removal permits reset;
- reopening cannot omit old live principal;
- finalized historical observation and original allocation evidence remain intact;
- after removal/reset, the Vault cache can differ from actual Router cash. Deposits remain blocked until the §2.4 successful `K=0` synchronization exit, and then still require comparator availability. Technical `K=0` exits remain available throughout that desynchronized state.

## 6. Exact call stack and authorization boundary

1. **User/operator → `EnsembleVault.exit`.** Vault enters `nonReentrant` before any external call.
2. Vault validates recipient, `0<B<=T`, `T==totalSupply`, expected supply, share balance, allowance when `msg.sender!=shareOwner`, current nonce, current epoch, expected support hash, and descriptor bounds/IDs. It snapshots `ComparatorSnapshot.before`. It does **not** compare cached cash with actual Router cash and does not require comparator availability or a valid mark.
3. Vault calls `router.validateDirectExitInventory` and compares the result with `expectedInventoryHash`. This is a precheck, not the sole authorization. Only `K=0`, live nonzero `K=1`, and canonical `K=5` are admitted.
4. Vault constructs the complete Router request and calls `router.exit` while still locked.
5. Router requires `msg.sender==vault`, no pending operation, configured Hook/Vault, and a valid current inventory. It independently recomputes the versioned support hash from the supplied descriptor arrays and requires `expectedSupportHash` to match. It derives PoolKey/PoolId from Hook, snapshots actual Router token balances, constructs `DirectExitOperation`, stores the pending digest, and calls `manager.unlock(abi.encode(operation))`.
6. **PoolManager → `Router.unlockCallback`.** Router requires `msg.sender==manager`, nonzero pending digest, and `DIRECT_EXIT_DOMAIN`.
7. Outer `_unlockDirectExit` decodes the operation, recomputes and requires the exact digest, then externally self-calls `this.executeDirectExit(operation)`.
8. Router `executeDirectExit` requires `msg.sender==address(this)` and rechecks the digest. It delegatecalls the immutable linked `DirectExitExecution.execute` with the Router as `address(this)`.
9. The library checks `address(this)==operation.router`, revalidates inventory/core liquidity, and performs the complete bounded core/token/claim sequence. It returns a rich receipt and performs no Router/Hook/Vault storage writes.
10. Router self-call commits five-range current state, calls `hook.updateCenterPositionAfterExit` for a live center residual, or performs no position commit for `NONE`. Full center/five-range exits leave `NONE`/empty rows/hash zero. It emits the Router exit evidence and returns the receipt.
11. Outer callback deletes the pending digest only after self-call success and returns the ABI receipt. PoolManager requires zero outstanding deltas and relocks.
12. Router returns the receipt to Vault.
13. Vault verifies receipt identity/support totals, marks descriptor IDs consumed, clears support descriptors and increments support version, sets cached cash to actual Router residuals, increments the shareholder nonce, deducts operator allowance if applicable, and burns `B` from `shareOwner`. All of these writes are success-only and atomic with the preceding core work. Cached-cash equality was never a precondition.
14. Vault performs the comparator lifecycle on every exit. The isolated comparator attempt never mutates either scaled deposit accumulator, and every partial exit leaves both unchanged; only the later unconditional full-exit clearing zeroes their active values after retirement evidence is written. If `updateComparator=true`, it calls `this.applyComparatorExit` inside `try/catch`, receiving `(applied,evidence)`. On a partial exit, only `applied=true` with `evidence.evaluationStatus=EVALUATED` and the complete exact-proportional transition preserves availability: `F>0` requires `syntheticBurn>0` and `syntheticWithdrawalRemainder==0`, while `F==0` requires zero burn/synthetic remainder and zero token legs. A fully calculated rejection returns `applied=false` with `EVALUATED` evidence and its actual computed residue values; an early invalid mark/arithmetic failure returns `UNAVAILABLE` or reverts, and the outer catch normalizes it to `UNAVAILABLE`. `updateComparator=false` skips the subcall and constructs `NOT_REQUESTED` evidence. Every false/revert/no-update path sets `comparatorAvailable=false`. The isolated attempt writes no basket or supply unless every applicable check passes and never writes either deposit accumulator. On a full exit, the Vault first sets availability false, snapshots `afterAttempt`, writes `comparatorRetirements[generation]` including the per-exit evidence, and unconditionally clears active basket, benchmark supply, both **deposit** accumulators, active inception hash, and availability regardless of the attempt's result. Exact closure is historical evidence, not active availability.
15. Vault emits the user exit receipt with operation digest, token payouts, residuals, supply after, inventory hashes, support hash/version, exited generation/inception identity, `ComparatorExitEvidence`, closure flag, and active comparator availability. Every `EVALUATED` attempt emits `ComparatorWithdrawalEvaluated` with the operation/generation/inception identity, complete common mark, `E`, `F`, `actualWithdrawalResidue`, `syntheticBurn`, `syntheticWithdrawalRemainder`, and `transitionApplied`; this event is emitted for evaluated rejections as well as applied transitions, so a rejected nonzero synthetic remainder is never collapsed to zero or omitted. A successful exact-proportional partial also emits `ComparatorExactWithdrawal` with pre/post `Q` and `S`, zero `syntheticWithdrawalRemainder`, and both unchanged scaled deposit accumulators. `NOT_REQUESTED` and `UNAVAILABLE` paths emit no numeric withdrawal-residue event; they emit `ComparatorAvailabilityChanged(...,false,reason)` with the explicit evaluation status. Partial failure paths additionally emit a quarantine event containing byte-for-byte pre-exit basket/supply/deposit-accumulator evidence and, only when `EVALUATED`, the typed per-exit withdrawal evidence. The reason distinguishes zero synthetic burn from nonzero synthetic withdrawal remainder, and no tentative reduced-basket or rejected-residue state is emitted as applied. Full paths emit `ComparatorRetired` with the retirement-record identity and its typed per-exit evidence.

Any failure before step 13 restores all core, token, Router, Hook, and Vault state. Any unexpected failure in step 13 also reverts the entire transaction. Only the deliberately isolated comparator subcall failure in step 14 is non-reverting for technical settlement. The outer availability transition and full-exit retirement/clearing are required postconditions and remain atomic with settlement.

## 7. Execution and accounting sequence

### 7.1 Request validation

- `0<B<=T`, `T>0`, correct owner/operator authorization, current nonce, and current supply.
- Recipient is nonzero and is not Router, PoolManager, or Vault. Obligation recipients are nonzero and not Router or PoolManager.
- `epoch==hook.getState().epoch`; no phase restriction.
- Rows and actual liquidity match current inventory as specified above: production `K` is only `0`, `1`, or `5`; post-removal/full-exit recovery uses `NONE` with empty rows/hash zero.
- Cached `cash0/cash1` is not read as an exit validity condition. Actual Router balances alone authorize the cash leg, including stale-cache recovery after owner removal.
- Comparator availability and mark validity are not technical-exit preconditions.
- Claims/obligations are bounded, unique, nonzero, correctly token-indexed, and unconsumed.
- `expectedSupportHash` equals the hash of the complete stored descriptors and version.
- `expectedInventoryHash` equals current hash; `expectedTotalSupply` equals actual `T`.

### 7.2 Per-position work

For each canonical row:

1. Read `(L, feeGrowthInside0LastX128, feeGrowthInside1LastX128)` with owner `Router` and require equality with supplied liquidity.
2. If `L==0`, set all fee/principal/burn outputs to zero, retain `liquidityAfter=0`, and skip core calls.
3. Read current fee growth inside and independently compute `fee_j=mulDiv(currentInside_j-lastInside_j,L,Q128)` using the pinned wrapping subtraction semantics.
4. Capture full-liquidity principal atoms for the comparator using pre-exit slot0 and pinned `SqrtPriceMath` branches. This is token-atomic inventory evidence, not an oracle valuation.
5. Call `modifyLiquidity(...,liquidityDelta=0,salt)`. Require fee outputs exactly equal independent `fee_j`, caller delta equals fees, and liquidity remains `L`.
6. Compute `burn=L` when `B==T`, otherwise `mulDiv(B,L,T)`.
7. If `burn>0`, call negative `modifyLiquidity` by exactly `burn`. Require zero further fees, nonnegative caller delta, reduction principal equal to that delta, and actual residual `L-burn`.
8. If `burn==0` on a partial exit, make no burn call. Principal is zero and residual is `L`.
9. Compute `positionFeePay_j=mulDiv(B,fee_j,T)` and aggregate all signed deltas with checked `int256` addition. Pinned-core `int128` casts remain fail-closed availability bounds.

### 7.3 Core take and claims

Take aggregate core output exactly once per token to Router and require:

```text
coreTaken_j == sum_i(attributableFee_i_j + reductionPrincipal_i_j)
```

Then collect each typed claim exactly once. For each claim, measure only the named token's Router balance delta and require both returned amount and measured delta to equal `expectedAmount`. Another token's donation is not claim revenue.

### 7.4 Cash, payout, and minimums

For token `j`:

```text
NetCash_j       = preExitFreeCash_j + actualClaim_j - namedObligation_j
CashClaimPay_j  = floor(B * NetCash_j / T)
PositionExitPay_j = sum_i(reductionPrincipal_i_j + PositionFeePay_i_j)
Payout_j        = PositionExitPay_j + CashClaimPay_j
```

`grossCash_j<namedObligation_j` reverts. Obligations are paid in full separately and are not included in user payout. `Payout_j` must meet the corresponding combined `minTokenjOut`.

Transfer exact payout and obligation amounts with return-value and sender/recipient balance-delta checks. In-flight fees and principal never enter the pre-exit cash snapshot.

### 7.5 Residual reconciliation

Before donations, expected partial backing is:

```text
expectedResidual_j =
    (collectedFee_j - positionFeePay_j)
  + (NetCash_j - cashClaimPay_j)
```

Equivalently, reconcile actual balances against pre-cash plus core take plus claims less payout and obligations. Actual residual below expected is `BalanceMismatch`. Any excess is reported as `donation_j` and retained as new free-cash backing for a partial exit.

For `B==T`, require all actual current position liquidity to be zero and both actual Router supported-token balances to be zero after all transfers. Otherwise revert `FullExitResidual`. The Vault's full-exit postconditions additionally require all of the following, independent of `updateComparator`, mark validity, comparator return, or comparator revert:

- actual share supply and the exiting owner's balance are zero, and cached `cash0=cash1=0`;
- current support descriptors are empty and current Router/Hook inventory is `NONE` with empty rows/hash zero;
- `comparatorRetirements[generation]` contains the operation digest, exited inception identity, immutable before/after-attempt snapshots with both scaled deposit accumulators, request status, per-exit `withdrawalEvidence` (including evaluation/application status and mark-bound values when evaluated), and exact-closure flag;
- active `passiveBasket0=passiveBasket1=benchmarkShares=0`;
- active `actualRemainderTotal=syntheticRemainderTotal=0` solely as full-exit clearing of the two **deposit** accumulators, active `inceptionHash=bytes32(0)`, and `comparatorAvailable=false`; historical snapshots and per-exit withdrawal evidence retain their distinct units;
- `generation` is retained as the last-used value, `_inception` remains the latest historical record, and `inceptionRecords[generation]` remains immutable per-generation evidence.

Thus a subsequent zero-supply IDLE preview/deposit sees zero actual/cached cash and a completely cleared active comparator, and `Inventory.initialize` can create `generation+1` with a fresh inception hash. No later exit in the retired generation is possible because `T=0`.

## 8. Storage transition table

| Owner | State | Apply / before exit | Partial success | Full success | Legacy removal |
|---|---|---|---|---|---|
| Router | `_pendingOperationDigest` | zero outside operation | digest throughout execution, then zero | same | same existing guard |
| Router | `vault` | zero then one-time configured | unchanged | unchanged | unchanged |
| Router | `fiveRangeAllocationActive[e]` | false→true at apply | remains true | true→false | true→false |
| Router | `fiveRangeCurrentPositionSetHash[e]` | zero→original hash at apply | original/current→residual hash | current→zero | current→zero |
| Router | `fiveRangePositionSetHash[e]` | original application hash | unchanged | unchanged | unchanged |
| Router | `fiveRangeAllocationEvidenceHash[e]` | original evidence | unchanged | unchanged | unchanged |
| Hook | `_centerPositions[e].liquidity` | zero→L at apply | `L→L-burn` (equal for dust) | `L→0`, row deleted | residual→0, row deleted |
| Hook | `_state` and `_policies` | existing evidence | byte-for-byte unchanged by exit | unchanged by exit | unchanged |
| Vault | share supply / owner balance | `T` / balance | `T-B` / `balance-B` after Router success | zero / zero | not changed |
| Vault | operator allowance | current allowance | exact `B` deduction after success when applicable | same | not changed |
| Vault | `nextExitNonce[shareOwner]` | `n` | `n+1` | `n+1` | not changed |
| Vault | cached `cash0/cash1` | accounting cache only; never an exit gate | actual Router residual, including donations | zero | unchanged/stale until a successful `K=0` exit refreshes actual residual |
| Vault | support arrays | stored named descriptors | cleared; IDs consumed; version incremented | same | not changed |
| Vault | support hash | versioned nonempty/empty hash | new empty-descriptor hash at new version | same | not changed |
| Vault | consumed IDs | persistent false | true only for executed IDs | same | not changed |
| Vault | `comparatorAvailable` | true at inception | remains true only for a requested valid exact-proportional transition; zero-burn positive flow, nonzero synthetic withdrawal remainder, no-update, or any other failure makes it false and sticky | always false | unchanged |
| Vault | `passiveBasket0/1`, `benchmarkShares` | active generation values | exact §10 proportional token-leg/supply update on success; otherwise byte-for-byte unchanged but quarantined, with no reduced basket paired to unchanged/rounded supply | snapshotted, then all zero | unchanged |
| Vault | `actualRemainderTotal` / `syntheticRemainderTotal` | active **scaled deposit-only** accumulators: quoteAtomic*actualShare / quoteAtomic*syntheticShare | byte-for-byte unchanged on applied, evaluated-rejected, unavailable, and not-requested exits; only a later valid deposit adds its own scaled deposit residues | snapshotted with their deposit units, then both cleared to zero | unchanged |
| Vault | per-exit withdrawal evidence | no active cumulative field | receipt/event only; `NOT_REQUESTED`, `UNAVAILABLE`, or `EVALUATED`, with applied flag and mark-bound typed values only when evaluated; never added to deposit accumulators or across exits/marks | stored only in this generation's retirement record and receipt/events, never as a cumulative total | unchanged |
| Vault | active `generation` / `inceptionHash` | current identity | unchanged | generation retained; active hash zero | unchanged |
| Vault | `_inception`, `inceptionRecords[g]` | latest and per-generation historical evidence | unchanged | unchanged | unchanged |
| Vault | `comparatorRetirements[g]` | absent for active generation | absent | exactly one before/after-attempt record with per-exit `withdrawalEvidence` written before clearing | absent/unchanged |

No Vault position ledger is added. No library storage layout is declared. Used IDs persist across generations to prevent replay. A partial unavailable comparator's nonzero basket/supply and scaled deposit accumulators are quarantined evidence only: the deposit gate never values or reuses them. In particular, a rejected positive-flow attempt never writes the reduced basket with unchanged or rounded supply. Its `syntheticWithdrawalRemainder`, when evaluation completed, is per-exit rejection evidence in quoteAtomic-times-synthetic-share units; its `actualWithdrawalResidue` is separately in this exit's quoteAtomic at the included mark. Neither is an addition to either active deposit accumulator, and no cumulative withdrawal-residue storage exists.

## 9. Error taxonomy

All errors below are atomic unless explicitly identified as comparator-only.

### Router boundary

- `ZeroVault`, `VaultAlreadySet`, `VaultMismatch`, `VaultNotConfigured`: deployment/wiring failures.
- `UnauthorizedVault`: direct non-Vault exit call.
- `UnauthorizedSelfCall`: direct external call to `executeDirectExit`.
- Existing `UnauthorizedManager`: forged manager callback origin.
- Existing `PendingOperationExists`: nested/reentrant Router operation.
- Existing `PendingOperationMismatch`: missing, stale, mutated, wrong-domain, wrong-Vault, or replayed callback.
- `DirectExitInventoryConflict`: center and five-range both appear live.
- `DirectExitResidualMismatch`: receipt residual rows do not match actual core state during Router commit.

### Library validation and execution

- `InvalidExecutionContext`: direct library execution where `address(this)!=operation.router`.
- `InvalidExitOperation`: bad domain, Router, Vault, PoolKey/PoolId, epoch, or support binding.
- `InvalidShares`: `B==0`, `B>T`, or `T==0`.
- `InvalidRecipient`: forbidden/zero payout or obligation recipient.
- `TooManyPositions`: more than five rows.
- `InvalidPositionSet`, `PositionOrderMismatch`: wrong count/kind, duplicate, misordered, or malformed rows.
- `InventoryMismatch`, `LiveInventoryOmitted`: stale/wrong hash, wrong current row, or cash-only request with live inventory.
- `PositionLiquidityMismatch`: supplied, actual, collection, burn, or residual liquidity mismatch.
- `FeeAttributionMismatch`: independent fee expectation differs from zero-liquidity collection.
- `PrincipalFeeDecompositionMismatch`: burn has further fees, negative output, or core-take decomposition mismatch.
- `DeltaOverflow`, `NegativeOutput`: checked aggregation/sign/cast boundary failure.
- `InvalidExitSupport`, `DuplicateClaim`, `DuplicateObligation`: malformed or repeated descriptors.
- `ClaimMismatch`: reverting, missing, lying, short, overpaying, or wrong-token claim.
- `ObligationsExceedNetCash`: full named obligations are not covered.
- `MinOutNotMet`: either combined token payout is below its minimum.
- `InsufficientTokenBalance`, `ERC20TransferFailed`, `SettlementMismatch`, `BalanceMismatch`: exact token/core settlement failure.
- `FullExitResidual`: nonzero current position or supported token residual on `B==T`.

### Hook

Use existing `UnauthorizedRouter` for a forged center residual callback and existing `OperationMismatch` for wrong epoch or a liquidity increase. No new phase error is added to exit.

### Vault / HOOK-5A

- Existing `ReentrantCall`: Vault reentry, including from tokens or claims.
- `InvalidShares`, `ShareBalanceInsufficient`, `ShareAllowanceInsufficient`: share authentication failure.
- `ExitNonceMismatch`, `ExitRequestMismatch`: replay, stale supply, stale inventory, stale support hash, or wrong epoch.
- `ClaimAlreadyConsumed`, `ObligationAlreadyConsumed`, `InvalidExitSupport`: descriptor configuration/replay failure.
- `ComparatorUnavailable`: preview/deposit attempted while the current inception is quarantined. This error is never used to gate a technical exit.
- Comparator mark/flow/arithmetic/closure errors remain inside `applyComparatorExit`; they include explicit zero-synthetic-burn, nonzero-synthetic-withdrawal-remainder, token-leg-bound, post-basket-quote-mismatch, and full-closure failures. For `F>0`, either `syntheticBurn==0` or `syntheticWithdrawalRemainder!=0` rejects before any comparator write. Once the complete marked calculation has been evaluated, these and later leg/requote/closure rejections return `applied=false` with `EVALUATED` per-exit evidence rather than reverting away that evidence; earlier failures return `UNAVAILABLE` or revert. The outer exit catches a revert or accepts a false return without reverting technical settlement, preserves both scaled deposit accumulators byte-for-byte, and emits `ComparatorAvailabilityChanged(generation,inceptionHash,operationDigest,false,reason)` with distinct zero-burn and nonzero-synthetic-remainder reasons plus unchanged quarantine evidence. `ComparatorWithdrawalEvaluated` carries the actual computed values and `transitionApplied=false` for an evaluated rejection; `NOT_REQUESTED`/`UNAVAILABLE` paths emit no numeric residue values. A successful exact-proportional partial transition emits availability `true`, `ComparatorWithdrawalEvaluated` with `transitionApplied=true`, and `ComparatorExactWithdrawal` with exact flow/burn/zero-synthetic-remainder, preserved `Q/S`, and unchanged deposit accumulators. Every full exit emits `ComparatorRetired` with the retirement-record identity and typed per-exit evidence, whether closure is exact, evaluation fails, or the isolated attempt reverts.

Every expected-revert integration test must snapshot complete relevant state and finish with a valid retry. A bare selector assertion is insufficient.

## 10. Comparator lifecycle, exact-proportional withdrawal, and deposit gates

### 10.1 Pre-flow evidence and common units

The technical receipt supplies pre-flow token-atomic evidence:

```text
actualInventory_j = I_j =
    preExitFreeCash_j
  + preExitPositionPrincipal_j
  + collectedFee_j
  + collectedNonPositionClaim_j
  - namedObligation_j
```

For the exited generation, define `T`, `B`, actual payout `F_j=technical.payoutj`, passive basket `P_j=passiveBasketj`, synthetic supply `S=benchmarkShares`, actual scaled **deposit** accumulator `R_A=actualRemainderTotal`, and synthetic scaled **deposit** accumulator `R_S=syntheticRemainderTotal`. Their units are respectively quoteAtomic-times-actual-share and quoteAtomic-times-synthetic-share, exactly as in corrected HOOK-5A `MATH.md` §6.2 and `ReturnAccounting.laterDeposit`. Neither is a quoteAtomic balance or a withdrawal-residue total. The Vault uses one contemporaneous `CommonMark` and the existing `ReturnAccounting.validateMark`/`quotePair` orientation and token decimals. No quote-valued balance is substituted for a token basket leg.

```text
A = quotePair(I0, I1, mark)                 // actual pre-flow total NAV, quoteAtomic
Q = quotePair(P0, P1, mark)                 // passive pre-flow total NAV, quoteAtomic
F = quotePair(F0, F1, mark)                 // external withdrawal flow, quoteAtomic
a = floor(A / T)                            // actual pre-flow diagnostic NAV/share
q = floor(Q / S)                            // synthetic pre-flow diagnostic NAV/share
```

`q` is diagnostic only and is never a withdrawal divisor. This exit's `actualWithdrawalResidue` below is quoteAtomic **at this exit's included common mark**. This exit's `syntheticWithdrawalRemainder` is a quoteAtomic-times-synthetic-share scaled numerator residue. These per-exit values are never added to `R_A`, `R_S`, each other, or a value from another exit/mark. There is no cumulative quote-denominated withdrawal total. Actual shares decrease by exactly the authenticated `B` in the outer exit. The comparator subcall never burns actual shares, applies TWR subperioding, mutates HWM, changes `rho`, or writes either scaled deposit accumulator.

The §4.5 evidence status is binding: `NOT_REQUESTED` means no comparator calculation was requested; `UNAVAILABLE` means a requested attempt did not complete the marked calculation and has no available residue values; `EVALUATED` means the included mark, `E`, `F`, `actualWithdrawalResidue`, `syntheticBurn`, and `syntheticWithdrawalRemainder` are all available. `EVALUATED` is independent of `transitionApplied`: an evaluated rejection retains the computed values, including a nonzero synthetic remainder, while an unrequested or unevaluated attempt must not be described as having zero residues.

### 10.2 Exact-proportional synthetic withdrawal and separate per-exit residues

v0.1 selects conservative exact-proportional availability. There is no ceil, per-share approximation, active-basket-only reduction, cumulative withdrawal-residue ledger, or implementation-time remainder choice:

```text
actualEntitlementQuote E = mulDiv(B, A, T)       // one full-precision floor
actualWithdrawalResidue = E - F                  // quoteAtomic at this exit's mark

syntheticBurn = FullMath.mulDiv(F, S, Q)         // synthetic shares
syntheticWithdrawalRemainder = mulmod(F, S, Q)   // quoteAtomic*syntheticShare

F * S = syntheticBurn * Q + syntheticWithdrawalRemainder

P'_j = P_j - F_j                                 // exact token-atomic subtraction
S'   = S - syntheticBurn
Q'   = Q - F                                     // exact post-flow passive quote NAV
```

Throughout the isolated comparator attempt and after every partial exit (before the separate full-exit active clearing in §10.4):

```text
active actualRemainderTotal    = R_A  // unchanged scaled DEPOSIT accumulator
active syntheticRemainderTotal = R_S  // unchanged scaled DEPOSIT accumulator
```

The synthetic identity is exact mathematical/full-width arithmetic, with `syntheticWithdrawalRemainder` in quoteAtomic-times-synthetic-share units. `FullMath.mulDiv` and EVM `mulmod` use the full `F*S` intermediate; implementation must not compute a truncating `uint256` product first. `Q>0` is required, a `mulDiv` quotient overflow fails closed, and the identity may be verified with full-width/reference arithmetic even when `F*S` or `syntheticBurn*Q` exceeds `uint256`. The single `mulDiv(B,A,T)` avoids a second denominator floor and makes a fully paid `B=T` actual withdrawal have `E=A`. `actualWithdrawalResidue` is only receipt/event/retirement evidence for this exit and mark; it is never accumulated.

A requested comparator transition is valid only when every common condition holds:

1. the active comparator was available before this exit, generation is nonzero, and active inception hash equals the historical inception identity;
2. mark validation succeeds, `T>0`, `0<B<=T`, `S>0`, `A>0`, `Q>0`, `a>0`, and diagnostic `q>0`;
3. every quote conversion and subtraction needed for the transition/evidence is checked and representable; `FullMath.mulDiv`/`mulmod` satisfy their full-width contract without requiring the intermediate product itself to fit `uint256`; no cross-exit residue addition is performed;
4. `E>=F`, so `actualWithdrawalResidue` is nonnegative;
5. `F0<=P0`, `F1<=P1`, `F<=Q`, and `syntheticBurn<=S`, so token legs, passive quote NAV, and synthetic supply cannot underflow;
6. if `F>0`, then `syntheticBurn>0` **and** `syntheticWithdrawalRemainder==0`; if `F==0`, then `F0=F1=0` and `syntheticBurn=syntheticWithdrawalRemainder=0`;
7. after exact token-leg subtraction, `quotePair(P'_0,P'_1,mark)==Q'`, so quote-conversion rounding cannot make the stored post basket differ from the exact `Q-F` transition.

For a positive available flow, zero synthetic remainder gives `F*S=syntheticBurn*Q`, hence `Q'*S=Q*S'` and therefore `Q'/S'=Q/S` exactly. Together with condition 7, this proves that the stored passive basket and synthetic supply preserve the pre-flow ratio; positive diagnostic post NAV/share alone is not sufficient. For `F==0`, basket, quote NAV, and synthetic supply are unchanged. A positive flow with either zero burn or nonzero synthetic remainder is rejected before any write. Both scaled deposit accumulators remain unchanged on success and rejection. `actualWithdrawalResidue` and `syntheticWithdrawalRemainder` remain separate per-exit evidence types and are never accumulated into any active or historical cross-exit total.

### 10.3 Partial exit: exact-proportional success or sticky quarantine

For `0<B<T`, a requested available transition additionally requires `S'>0`, `Q'>0`, and positive diagnostic `floor(Q'/S')`. Exact proportionality implies this diagnostic equals pre-flow `q`. On complete success, `applyComparatorExit` writes exactly `P'_0`, `P'_1`, and `S'`; it writes neither `actualRemainderTotal` nor `syntheticRemainderTotal`, returns `(true,evidence)` with `evaluationStatus=EVALUATED` and `transitionApplied=true`, and the outer Vault leaves `comparatorAvailable=true`. Generation and inception hash are unchanged. Actual supply is exactly `T-B`; there is no second actual or synthetic supply transition. The successful events record this exit's `actualWithdrawalResidue` in quoteAtomic at the included mark, zero `syntheticWithdrawalRemainder` in quoteAtomic-times-synthetic-share units, exact `Q/S` preservation, and both unchanged scaled deposit accumulators.

On `updateComparator=false`, the Vault does not call the comparator, constructs `NOT_REQUESTED` evidence, and sets `comparatorAvailable=false`. If a requested attempt fails before the complete marked calculation, evidence is `UNAVAILABLE`; numeric placeholders are not residue evidence. Once calculation completes, zero-burn, nonzero-synthetic-remainder, token-leg-bound, post-basket-requote, zero-post-transition, or other rejection returns `applied=false` with `EVALUATED` evidence and the actual computed values. A revert is normalized to `UNAVAILABLE`. In every no-update/failure case, `P_j`, `S`, `R_A`, `R_S`, generation, and inception hash remain byte-for-byte at their pre-exit values as quarantined evidence. The Vault must not write a reduced basket with unchanged or rounded supply and must not add any actual or synthetic withdrawal residue to either deposit accumulator or to a cross-exit total. Technical exit, exact payout, cash synchronization, share burn, support consumption, and residual-inventory commit still succeed; later same-generation preview/deposit remains blocked.

The binding boundary vectors are:

```text
S=10, Q=100, F=5:
  F*S=50, syntheticBurn=0, syntheticWithdrawalRemainder=50
  EVALUATED + transitionApplied=false; REJECT zero burn.
  Tentative Q'=95/S'=10 is never stored; R_A and R_S are unchanged.

S=10, Q=100, F=15:
  F*S=150, syntheticBurn=1, syntheticWithdrawalRemainder=50
  EVALUATED + transitionApplied=false; REJECT despite nonzero burn.
  Tentative Q'/S'=85/9=9.444..., diagnostic floor=9 versus pre-flow 10;
  nothing is stored; the emitted remainder is 50, never zero; R_A/R_S unchanged.

S=10, Q=100, F=10:
  F*S=100, syntheticBurn=1, syntheticWithdrawalRemainder=0
  EVALUATED + transitionApplied=true when token-leg/requote and all other checks pass.
  Q'=90, S'=9, Q'/S'=10 exactly; R_A and R_S unchanged; later deposit is admitted.
```

Unavailability is sticky for that inception: later exits may request comparator attempts, but an already unavailable comparator fails the active-availability precondition, cannot become available again, and follows the same explicit evidence-status rules. Repeated tiny technical withdrawals therefore cannot drain an available generation's passive basket while supply stays unchanged; the first non-exact attempt quarantines the comparator without changing its basket/supply or either scaled deposit accumulator. Technical exits remain available with or without marks. Only a full actual exit retires the generation and permits a later fresh inception.

### 10.4 Full exit: exact closure is optional evidence, clearing is unconditional

For `B=T`, `applyComparatorExit` returns `applied=true` only if §10.2 succeeds and all of these exact-closure conditions hold:

```text
F > 0
syntheticBurn == S
syntheticWithdrawalRemainder == 0       // quoteAtomic*syntheticShare, this exit
S' == 0 and Q' == 0
P'_0 == 0 and P'_1 == 0
actualWithdrawalResidue == 0            // quoteAtomic at this exit's mark
R_A == 0                                // quoteAtomic*actualShare, DEPOSIT history
R_S == 0                                // quoteAtomic*syntheticShare, DEPOSIT history
```

These are independent typed predicates, never terms in a sum. The exact payout must consume both passive legs and all passive quote NAV, the synthetic burn must consume all synthetic shares with zero scaled synthetic withdrawal remainder, this exit's `actualWithdrawalResidue` must be zero, and both preexisting scaled deposit accumulators must independently be zero. Because comparator attempts and partial exits never mutate either deposit accumulator, any nonzero actual or synthetic deposit history makes `exactClosure=false`; a withdrawal cannot offset, erase, or be added to that history. Full-exit active clearing happens only after the retirement snapshot and does not rewrite that history. A nonzero basket, synthetic supply, actual per-exit withdrawal residue, synthetic withdrawal remainder, or either deposit accumulator rejects the comparator attempt without tentative writes. If calculation completed, the rejection retains `EVALUATED` evidence with `transitionApplied=false`; it is not approximate closure.

Regardless of whether an update was requested, evaluation completed, or exact closure succeeded, the outer Vault then:

1. sets active availability false and snapshots `afterAttempt` (a rejected/reverted attempt has pre-attempt basket/supply/scaled-deposit-accumulator values; an exact closure has zero basket/supply and already-zero deposit accumulators);
2. writes `comparatorRetirements[generation]` with `before`, `afterAttempt`, operation digest, `updateRequested`, per-exit `withdrawalEvidence`, and `exactClosure=(B==T && withdrawalEvidence.transitionApplied)`;
3. clears active `passiveBasket0`, `passiveBasket1`, `benchmarkShares`, `actualRemainderTotal`, `syntheticRemainderTotal`, and `inceptionHash` to zero, retains `generation`, and leaves `comparatorAvailable=false`; the two zeroed accumulator fields are active **deposit** state only, while the retirement snapshots and per-exit withdrawal evidence retain their separate historical units;
4. preserves `_inception`, `inceptionRecords[generation]`, the retirement record, technical receipt, and events as historical evidence.

`comparatorClosureExact=true` is only a historical flag and never represents a sum of quoteAtomic and scaled residues. Active `comparatorAvailable` is false after **every** full exit, including exact closure, no update, invalid mark, false return, revert, zero-burn positive flow, nonzero synthetic withdrawal remainder, nonzero deposit history, and other unrepresentable flow. Every such full exit still permits fresh inception after the ordinary lifecycle/reset requirements.

### 10.5 Deposit admission and stale-benchmark prohibition

The common preview/deposit path retains the existing IDLE, no-active-five-range, and exact actual-versus-cached cash checks, then applies these generation rules:

- **Later deposit (`totalSupply>0`):** require `comparatorAvailable=true`, nonzero active inception hash, and positive benchmark supply before calling `ReturnAccounting.laterDeposit`. Otherwise revert `ComparatorUnavailable`. A quarantined basket is never passed to `laterDeposit`, so stale benchmark reuse is impossible. This gate is independent of cash synchronization: after owner removal/reset, a successful `K=0` exit must first refresh cached cash, and only an exact-proportional available comparator transition can then enable the later deposit. A valid exact-proportional control followed by a later deposit must succeed with the existing independent full-precision actual/synthetic issuance. The preceding exit leaves `R_A` and `R_S` unchanged; the later deposit alone computes its own `actualRemainder=(flowQuote*actualSupplyPre) mod actualNavPre` and `syntheticRemainder=(flowQuote*benchmarkSupplyPre) mod benchmarkNavPre` and adds them, with checked arithmetic, to the respective scaled deposit accumulators. No withdrawal residue participates in either addition.
- **Fresh inception (`totalSupply==0`):** require actual and cached cash zero, both passive legs zero, benchmark supply zero, both scaled **deposit** accumulators zero, active inception hash zero, and `comparatorAvailable=false`. `Inventory.initialize` then increments the retained generation, installs the new inception hash and exact opening basket/supply, resets both deposit accumulators to zero, and sets availability true. It also writes immutable `inceptionRecords[newGeneration]` and the latest `_inception` record. There is no cumulative withdrawal field to reset; historical retirement and per-exit receipt/event evidence remain unchanged and correctly typed.

A zero-supply state with uncleared comparator or cash state still reverts `Inventory.NonemptyInventory`; it cannot silently reuse or reset a generation except through the successful full-exit postconditions above.

### 10.6 Exit-mediated owner-removal sequences

The selected synchronization policy has the following exact sequences:

- **Remaining holder:** owner removal → reset to IDLE → deposit rejected while cached cash differs from actual → successful partial `K=0` exit with empty rows/hash zero → cached cash equals actual residual. If the exact-proportional comparator transition succeeded, a later deposit reuses the generation and computes actual/synthetic issuance from refreshed actual cash and the exact updated passive basket; both deposit accumulators are unchanged by the exit and then continue only with that deposit's scaled residues. If no update was requested, a positive flow had zero burn or nonzero synthetic withdrawal remainder, or the transition otherwise failed, that later deposit reverts `ComparatorUnavailable` even though cash is synchronized.
- **Last holder:** owner removal → reset to IDLE → successful `B=T` `K=0` exit with empty rows/hash zero → all actual residual cash paid, actual/cached cash and supply zero, comparator retired/cleared → fresh-generation deposit. No prior partial exit or direct callback is required.
- **Center:** the same rules apply after full center owner removal without a prior partial, and after partial exit → FINALIZED center increase/reduce from residual liquidity → full owner removal → reset. Center increase/reduce alone does not synchronize the Vault and does not permit reset while liquidity remains live.
- **Five-range:** the same rules apply after full owner removal without a prior partial, and after partial exit → FINALIZED residual-aware owner removal → reset. Original application hashes remain historical; current state is `NONE` before the recovery exit.

### 10.7 Fee boundary

Comparator unavailability never means numeric zero benchmark value. `rho` remains zero, HWM remains unavailable and unmodified, and no fee, profit, or outperformance claim is derived from either an exact-proportional or unavailable transition.

## 11. RED/GREEN test matrix

These are planned tests, not executed results. RED means the new test fails to compile or fails for the named missing behavior before HOOK-5B implementation. GREEN requires real PoolManager/token state and exact assertions, followed by regression of all accepted tests.

### 11.1 Lifecycle, accounting, and residual tests — `DirectExitLifecycle.t.sol`

| Test | RED condition | GREEN acceptance |
|---|---|---|
| `test_cashOnlyExitWorksInIdleCommitAndRevealWithoutMarksOrScore` | No Vault exit | `K=0` partial/full exits work in all three phases with stale/no marks; exact cash vectors and no phase change |
| `test_activeCenterPartialExitPreservesObservationAndLaterSwaps` | No active exception | Exact fee/principal/cash payout; `_state` byte-for-byte unchanged; current center L reduced; later real swaps continue tick/bin accounting |
| `test_activeFiveRangePartialExitPreservesObservation` | No current five-range residual hash | All five legs reconcile; current hash updates; original hashes and complete observation state unchanged |
| `test_closingAndFinalizedExitNeedNoCallbackOrFinalization` | Legacy phase-only removal is the only path | Position exits succeed in CLOSING and FINALIZED without oracle, score, callback, or owner action |
| `test_supportedK0K1K5PartialAndFullAccounting` | Production path absent | Cash-only `K=0`, live center `K=1`, and five-range `K=5` partial/full exits reconcile every leg and balance exactly; no production `K=2..4` request or fixture is admitted |
| `test_mixedSixEighteenDecimalsUseAtomicUnits` | No mixed-decimal production exit | No decimal normalization in B/T, fees, principal, claims, obligations, minOut, or residuals |
| `test_zeroFeeAndBothTokenFeeCases` | No production fee checkpoint path | Zero-fee case pays no phantom fee; opposite real swaps generate and reconcile both-token fees exactly once |
| `test_dustPartialCollectsFeesWithoutBurnAndCanRepeat` | Preflight rejects zero burn | `floor(B*L/T)==0`; one collection, no burn call, L/current hash unchanged, fee share paid; immediate repeat collects zero; later swaps use unchanged L |
| `test_repeatedPartialExitsUseNewSupplyResidualsAndNoDoubleClaims` | No residual/support ledger | At least three partials with new swaps between; new B/T each time, exact current hashes/cash residues, claims/obligations only once, consumed IDs reject reuse; comparator-update cases use exact-proportional flows and assert preserved `Q/S` and unchanged `R_A` and `R_S` |
| `test_fullExitAfterPartialsLeavesNoSupportedResidual` | No last-holder settlement | Final `B=T` burns all residual L, pays all fees/cash/new claims/obligations, leaves zero Router balances/current inventory/supply/cash cache, writes retirement evidence preserving historical scaled deposit accumulators and per-exit withdrawal units, clears active basket/supply/both deposit accumulators/hash/availability, and retains generation/history |
| `test_fullExitRejectsLateDonationAndExactRetrySucceeds` | Donation handling absent | One atom donated during claim causes `FullExitResidual`; complete rollback; same request without donation succeeds |
| `test_partialCrossTokenDonationIsDeferredBacking` | Donation is misattributed or unaccounted | Donation excluded from current claim/net cash/minOut, reported separately, retained, and included in the next exit's pre-cash |
| `test_preSnapshotDonationIsCurrentFreeCash` | No snapshot boundary | Donation before entry participates pro rata exactly once |
| `test_zeroLiquidityResidualRowsAreSkippedNotOmitted` | Empty-position poke reverts | Defensive mixed zero/nonzero current fixture skips only zero-row core calls, retains canonical rows/hash, and reconciles nonzero rows |
| `test_centerLegacyRemovalAfterPartialUsesResidual` | Original-L removal would revert | After finalize, owner removal burns exact residual L, takes principal+fees, clears current row, preserves historical hash |
| `test_fiveRangeLegacyRemovalAfterPartialUsesCurrentRows` | Original-plan validation rejects residual | Current rows succeed; original rows revert; active/current clear; original application/evidence hashes remain |
| `test_legacyRemovalSkipsDefensiveZeroRows` | Empty rows break removal | Mixed zero/nonzero current fixture removes only nonzero rows and succeeds with exact aggregate take |
| `test_resetBlockedByPartialAndAllowedAfterFullOrLegacyRemoval` | Reset can omit residual inventory | Partial blocks reset; full or legacy residual removal permits reset/reopen; finalized history preserved and new epoch cannot inherit old live rows |
| `test_centerIncreaseReduceAfterPartialUseResidual` | Stale center accounting | Existing owner operations in FINALIZED start from post-exit L and retain exact token limits |
| `test_centerRemovalWithoutPriorPartialRequiresK0CashSync` | Post-removal deposit/sync policy unspecified | Full center owner removal with no prior partial → reset leaves `NONE`/empty/hash zero and stale cache; preview/deposit reverts before sync; remaining holder's valid exact-proportional partial `K=0` exit uses actual cash, refreshes cache/comparator with preserved `Q/S` and unchanged `R_A` and `R_S`, then later deposit reuses generation with exact actual/synthetic mint |
| `test_centerPartialIncreaseReduceRemovalThenK0SyncAndLaterDeposit` | Center sequence stops at reset | Valid exact-proportional partial exit → FINALIZED increase/reduce from residual → full removal → reset → valid exact-proportional partial `K=0` sync → later deposit; assert actual/cached cash, passive legs, preserved `Q/S`, synthetic supply, unchanged `R_A` and `R_S`, actual/synthetic mint, and reused generation at every step |
| `test_fiveRangeRemovalWithoutPriorPartialRequiresK0CashSync` | Five-range post-removal recovery unspecified | Full residual-aware owner removal with no prior partial → reset → valid exact-proportional partial `K=0` sync → later deposit with exact refreshed actual/passive values, preserved `Q/S`, unchanged `R_A` and `R_S`, and reused generation; original hashes remain historical |
| `test_fiveRangePartialRemovalThenK0SyncAndLaterDeposit` | Partial/removal cash drift omitted | Valid exact-proportional partial exit → FINALIZED current-row owner removal → reset → valid exact-proportional partial `K=0` sync → later deposit; exact actual/cached cash, basket, preserved `Q/S`, benchmark supply, unchanged-by-exit `R_A` and `R_S`, both mints, and subsequent deposit-only scaled residue additions/totals and generation are asserted |
| `test_k0SyncWithoutComparatorUpdateStillBlocksLaterDeposit` | Cash sync incorrectly implies comparator availability | After center and five-range removal/reset, a no-update partial `K=0` exit synchronizes actual/cached cash but makes comparator unavailable; later preview/deposit reverts `ComparatorUnavailable` and cannot consume the quarantined basket |
| `test_lastHolderK0FullExitAfterRemovalPaysResidualAndReincepts` | Last-holder stale-cache recovery unspecified | After owner removal/reset with no prior partial, last holder's `B=T` `K=0` exit ignores stale cache as a gate, pays all actual residual, zeroes supply/cash/inventory/comparator, writes retirement, then zero-supply IDLE deposit creates generation+1 with exact fresh opening mint/basket |
| `test_zeroLiquidityCenterUsesNoneEmptyRowsAndZeroHash` | Zero center row treated as live | After center full exit or owner removal, `CENTER` with a zero row reverts; `NONE` with empty rows/hash zero succeeds for recovery; `NONE` with rows or nonzero hash reverts |
| `test_activeFullExitStillClosesAndFinalizesNormally` | Full exit corrupts observation | Active full exit leaves observation state untouched; later close/finalize and historical evidence work; reset sees no live inventory |

### 11.2 Authorization, failure, and retry tests — `DirectExitFailureRecovery.t.sol`

| Test | RED condition | GREEN acceptance |
|---|---|---|
| `test_onlyVaultCanEnterRouterExitAndVaultWiringIsOneTime` | Router exit unprotected | Non-Vault calls revert; zero/repeat/wrong-identity Vault wiring reverts; canonical Vault succeeds |
| `test_shareOwnerOperatorSupplyAndNonceAreAuthenticated` | B/T supplied by user | Bad owner, balance, allowance, expected T, B=0, B>T, and nonce replay revert before core work; approved operator succeeds once with exact allowance/nonce transition |
| `test_expectedHashesBindOwnerFrontRunning` | MinOut alone is the only protection | Changed rows, current L, support descriptors/version, supply, epoch, recipient, or B invalidate digest/request; refreshed valid request succeeds |
| `test_directLibraryCallCannotImpersonateRouter` | Library trusts `msg.sender` | Direct valid-operation library call reverts `InvalidExecutionContext`; crafted library-as-router call cannot touch Router/Hook/Vault state |
| `test_forgedCallbackAndSelfCallAreRejected` | Callback domain missing | EOA callback → `UnauthorizedManager`; manager-pranked missing/stale/mutated callback → `PendingOperationMismatch`; direct self-execute → `UnauthorizedSelfCall`; direct Hook update → `UnauthorizedRouter` |
| `test_callbackDigestBindsEveryRequestField` | Partial digest coverage | Independently mutate domain, chain context where harness permits, Router, Hook, manager, Vault, key, B/T, nonce, owner, initiator, recipient, minOut, rows, cash, claims, obligations, and versions; all fail closed |
| `test_nestedTokenUnlockAndVaultReentryAreAtomic` | No production reentrancy boundary | Nested manager unlock is rejected; token attempting Vault/Router reentry hits locks; all state rolls back if token reverts; exact benign token retry succeeds |
| `test_reentrantClaimCannotDoubleExitOrDoubleCollect` | Claim callback unguarded | One nested attempt is rejected; exact-paying claim can complete outer exit once; immediate second collection is zero; short/lying claim reverts everything and valid retry succeeds |
| `test_revertingShortOverpayingAndWrongTokenClaimsRollback` | Claim returned amount trusted | Every mismatch restores positions, fee checkpoints, ticks, Router/Hook/Vault state, and all balances; exact retry succeeds |
| `test_namedObligationsPaidExactlyOnceAndCoverageFailureRollsBack` | Obligations pro-rated or repeated | Full recipients paid on first success only; later exits pay zero for consumed IDs; insufficient gross cash reverts before share burn with valid retry |
| `test_combinedMinOutFailureRollsBackCoreClaimsAndSupply` | Minimum applied to wrong leg | Token0/token1 exact combined minimum succeeds; +1 on either reverts after core/claims and restores all state; exact retry succeeds |
| `test_omittedWrongMisorderedAndAboveCapPositionsFailClosed` | Hash-only or Vault-only validation | Omission, wrong salt/owner/pool, duplicates, wrong order, stale L, unsupported count/kind, zero-row `CENTER`, and `K=0` with live inventory all revert without mutation; valid `K=0/1/5` retries succeed |
| `test_successOnlyBurnAndResidualUpdatesOnLateFailure` | Burn occurs before external work | Injected late transfer/residual failure leaves supply, balances, allowance, nonce, support IDs, current hashes, and cash cache unchanged |
| `test_invalidComparatorNeverRevertsTechnicalExit` | Mark validation gates exit | Stale/future/zero/incompatible marks and forced pre-evaluation comparator arithmetic failure still pay exact tokens and burn shares; evidence is `UNAVAILABLE`, no numeric withdrawal-residue event is emitted, both scaled deposit accumulators remain unchanged, comparator becomes sticky-unavailable, later same-inception deposit is blocked, and HWM/rho are unchanged |
| `test_validComparatorUpdatesExactlyOnceSeparatelyFromShares` | Comparator conflated with actual supply or deposit accumulators | Independently compute `E`, per-exit `actualWithdrawalResidue=E-F`, `FullMath.mulDiv(F,S,Q)`, `mulmod(F,S,Q)`, exact basket/`Q'`, and synthetic supply from §10.2. Require `EVALUATED`/`transitionApplied=true`, exact mark-bound receipt/event values, unchanged `R_A` and `R_S`, actual supply changed only by B, preserved post-transition `Q/S`, and no cumulative withdrawal write, TWR reburn, or HWM mutation. A separate `F=0` zero-token-leg control has zero burn/synthetic remainder and preserves basket/supply/both deposit accumulators |
| `test_zeroSyntheticBurnWithdrawalQuarantinesWithoutDilution` | Positive sub-share withdrawal remains available | With `S=10,Q=100,F=5` and valid `F0<=P0,F1<=P1`, assert `syntheticBurn=0`, scaled `syntheticWithdrawalRemainder=50`, `EVALUATED`, and `transitionApplied=false`; the evaluated event carries 50, not zero. Technical payout, share burn, cash sync, and residual commit succeed, while basket/supply/`R_A`/`R_S` remain byte-for-byte unchanged, availability becomes sticky false with the zero-burn reason, no rejected residue is accumulated, and later deposit reverts `ComparatorUnavailable` |
| `test_nonzeroBurnWithNonzeroWithdrawalRemainderQuarantines` | Positive burn alone is treated as sufficient | With `S=10,Q=100,F=15`, assert `syntheticBurn=1`, scaled `syntheticWithdrawalRemainder=50`, `EVALUATED`, and `transitionApplied=false`; the tentative `Q'=85,S'=9` would reduce exact NAV/share from 10 to `85/9=9.444...` (diagnostic floor 9), but the isolated attempt rejects before writes. Technical payout succeeds, basket/supply/both scaled deposit accumulators remain byte-for-byte unchanged/quarantined, the evaluated event and reason carry the actual nonzero remainder, and later deposit is blocked |
| `test_exactProportionalWithdrawalPreservesNavAndAllowsLaterDeposit` | No valid exact-proportional control | With `S=10,Q=100,F=10`, valid bounded token legs and exact post-basket requote produce `syntheticBurn=1`, `syntheticWithdrawalRemainder=0`, `Q'=90,S'=9`, and NAV/share 10 before and after. Assert exact token-leg subtraction, per-exit `actualWithdrawalResidue=E-10` at the included mark, `EVALUATED`/`transitionApplied=true`, unchanged `R_A` and `R_S`, exact-withdrawal events, and availability true. A later same-generation preview/deposit succeeds with independent actual/synthetic issuance and adds only that deposit's scaled residues to the two accumulators |
| `test_crossFlowDepositAccumulatorsIgnoreWithdrawalResidues` | Exit residue is added to either HOOK-5A deposit accumulator | Start with a non-divisible actual deposit `flowQuote=150,actualSupplyPre=100,actualNavPre=160`: mint 93 and `R_A=120` quoteAtomic*actualShare. Use independent synthetic inputs `flowQuote=150,benchmarkSupplyPre=70,benchmarkNavPre=110`: mint 95 and `R_S=50` quoteAtomic*syntheticShare. Apply an exact-proportional partial exit with `actualWithdrawalResidue>0` and zero synthetic remainder: both totals remain exactly 120/50. Then make a valid later deposit with common `flowQuote=170`, actual `supplyPre=120,navPre=210` and synthetic `supplyPre=90,navPre=140`: actual mint 97/residue 30 and synthetic mint 109/residue 40 produce totals exactly 150/90, with no withdrawal term. A later evaluated rejection with nonzero synthetic withdrawal remainder leaves 150/90 unchanged. A full exit records historical 150/90 with their scaled units, makes `exactClosure=false`, clears active accumulators to zero, and permits fresh generation+1 inception |
| `test_perExitWithdrawalEvidenceIsMarkBoundAndNeverCumulative` | Quote residues are added across exits or marks | Execute two available exact-proportional partial exits at different valid common marks, with independently computed actual residues and zero synthetic remainders. Each receipt/event carries its own complete mark, `E`, `F`, and quoteAtomic `actualWithdrawalResidue`; neither value changes `R_A`/`R_S`, and no storage or historical record contains their sum or any cumulative actual/synthetic withdrawal total. Retirement preserves each exited generation's final per-exit evidence without reinterpreting earlier mark units |
| `test_crossFlowOverflowZeroFlowAndZeroResidueControls` | Full-width or zero-flow controls hide unit mixing | Use deposit products above 256 bits and an independent integer oracle to verify scaled deposit residues and checked accumulator additions. For an exact-proportional exit with `E=F`, require zero per-exit actual residue, zero synthetic remainder, and unchanged deposit accumulators. For `F=0`, require zero token legs/burn/synthetic remainder, `EVALUATED` evidence, and unchanged basket/supply/accumulators. Independently force quotient overflow and zero denominator before evaluation: require `UNAVAILABLE`, no numeric residue event, technical settlement, and unchanged quarantine state; full-width valid controls remain `EVALUATED` |
| `test_repeatedTinyWithdrawalsCannotDrainAvailableGeneration` | Repeated sub-share flows reduce basket at constant supply | Repeat the valid-mark `S=10,Q=100,F=5` technical withdrawal attempt. Every technical payout succeeds, but the first attempt quarantines the comparator and later attempts cannot reactivate or mutate it; basket/supply/both scaled deposit accumulators remain at their original values, each evaluated rejection retains remainder 50 without accumulating it, and no sequence drains passive value while synthetic supply stays unchanged |
| `test_partialExitWithoutComparatorUpdateQuarantinesBenchmark` | Optional update leaves live stale comparator | IDLE cash-only partial no-update exit settles exactly, emits `NOT_REQUESTED` with no numeric withdrawal evidence, preserves basket/supply/both scaled deposit accumulators only as quarantined evidence, sets availability false, and makes later preview/deposit revert `ComparatorUnavailable` without actual/synthetic mint or inventory mutation |
| `test_partialComparatorRevertSettlesAndBlocksStaleReuse` | Comparator failure rolls back exit or is ignored | In IDLE cash-only and post-removal synchronized states, forced pre-evaluation false/revert and arithmetic failures settle technically with `UNAVAILABLE` evidence; evaluated token-leg-bound, post-requote-mismatch, and other unrepresentable payout/basket cases settle with `EVALUATED`/`transitionApplied=false` and actual computed values. All preserve both deposit accumulators, synchronize actual cash, and block later deposit until full retirement/fresh inception |
| `test_invalidExactProportionalAttemptThenFullExitClearsAndReincepts` | Quarantine survives full retirement or blocks fresh inception | Independently after the F=5 zero-burn and F=15 nonzero-synthetic-remainder partial failures, perform a full exit with a requested comparator attempt; technical settlement and retirement succeed, `afterAttempt` preserves unchanged quarantined basket/supply/scaled deposit accumulators, the retirement record keeps typed per-exit evidence, every active comparator field then clears, and zero-supply IDLE deposit creates generation+1 with a fresh hash |
| `test_fullExitWithoutComparatorUpdateClearsAndReincepts` | Full exit leaves nonzero benchmark state | Full no-update exit writes before/after retirement evidence with `NOT_REQUESTED` withdrawal status, zeroes active basket/supply/both deposit accumulators/active hash/availability without erasing historical units, preserves inception history, then close/finalize/reset and zero-supply deposit succeed with generation+1 and fresh hash |
| `test_fullExitInvalidMarksClearAndReincept` | Invalid mark prevents technical/full cleanup | Independently exercise stale, future, zero, wrong-decimals/source marks on full exits; technical payout and unconditional clearing succeed, retirement evidence is `UNAVAILABLE` with no numeric residue claim, and each subsequent fresh IDLE inception succeeds |
| `test_fullExitComparatorRevertClearsAndReincepts` | Revert bypasses full cleanup | Forced comparator false/revert and pre-evaluation arithmetic failures do not revert technical exit; retirement evidence is `UNAVAILABLE`, all active comparator fields clear, historical evidence remains, reset/reopen and fresh deposit succeed. Evaluated closure failures instead retain their computed per-exit evidence with `transitionApplied=false` |
| `test_exactFullComparatorClosureAndFailureControls` | Closure semantics delegated, approximate, or unit-mixed | Exact vector satisfies `F=Q`, full synthetic burn, zero quoteAtomic*syntheticShare `syntheticWithdrawalRemainder`, zero basket/supply, zero quoteAtomic `actualWithdrawalResidue` at this mark, and independently zero `R_A` quoteAtomic*actualShare and `R_S` quoteAtomic*syntheticShare deposit histories; it records `exactClosure=true` and still clears active availability. Independently inject nonzero basket, synthetic supply, actual per-exit residue, synthetic withdrawal remainder, and either nonzero scaled deposit accumulator: each records failure without tentative comparator writes or unit mixing and still clears/reincepts |
| `test_comparatorFullWidthMulDivMulModAndTokenLegBounds` | Truncated product, missing remainder identity, or unchecked token-leg subtraction | Use `F=2^200,S=2^100,Q=2^250`: full-width `F*S=2^300` exceeds `uint256`, while `syntheticBurn=2^50`, `syntheticWithdrawalRemainder=0`, and exact post `Q'/S'` equals pre `Q/S`; verify against independent full-width arithmetic, `EVALUATED` evidence, and unchanged `R_A`/`R_S`. Independently inject `F0=P0+1` and `F1=P1+1` after evaluation for `EVALUATED` rejection with available values; inject quotient overflow and zero denominator before evaluation for `UNAVAILABLE`. Every failure isolates the comparator attempt with technical settlement and unchanged quarantine. Use a fresh generation for the valid exact control |
| `test_unavailableComparatorCannotReactivateWithinGeneration` | Later valid update revives stale state | After no-update/failure partial, a later valid-mark exit cannot set availability true or alter quarantined comparator values; technical exits continue and only full retirement permits a fresh available generation |
| `test_fullExitResidualDetectsEverySupportedAssetLeg` | Position-only residual check | Independently inject token0/token1 cash, claim, obligation, donation, and residual-L failures; all revert atomically and supported retry succeeds |
| `test_extremeCoreNumericBoundariesFailClosedWithSupportedRetry` | Unchecked casts assumed safe | Per-call/aggregate int128 and core liquidity limits revert without partial mutation; return to measured supported values succeeds |

### 11.3 Regression and invariants

- All **190 Forge identities reported by the current HOOK-5A manifest-02** remain, with every new HOOK-5B identity added explicitly; programmatic identity comparison must show zero missing, unexpected, skipped, or duplicate successes. The earlier 188 HOOK-5A identities and preflight's 165 identities are subsets, not the regression total. The final accepted HOOK-5A manifest controls and any difference must be rebased into this gate before acceptance.
- The full current **77-test Python discovery suite** passes, including all 18 math-fixture tests. Running only the 18-test subset does not satisfy this gate; the final accepted HOOK-5A manifest likewise controls if its accepted Python surface changes.
- Existing center/five-range no-partial removal tests remain source-compatible and pass.
- The accepted preflight `K=2..4` probes remain unchanged test-only primitive evidence. They are not counted as production HOOK-5B execution fixtures and create no production gas requirement.
- Invariant sequence: apply → non-divisible actual/synthetic deposits → swaps → partial exits in varying order/phases → optional later valid deposits → optional legacy owner operations → `K=0` cash synchronization where required → full exit or legacy removal → reset/reopen → fresh or exactly reused generation deposit as permitted. At every step assert actual core liquidity equals current rows, original evidence is immutable, supported token conservation holds, cached cash equals actual only after deposit/sync, and comparator availability matches the exact-proportional transition history. Across every partial exit, assert `actualRemainderTotal` and `syntheticRemainderTotal` are byte-for-byte unchanged; across every later deposit, assert only that deposit's scaled actual/synthetic numerator residues are added. Assert withdrawal evidence is per-exit and mark-bound, with `NOT_REQUESTED`/`UNAVAILABLE`/`EVALUATED` and application status coherent, and no cumulative withdrawal total exists.
- Fuzz `B/T`, dust boundaries, cash/fees/claims/obligations, mixed decimals, full-width deposit and withdrawal `mulDiv`/`mulmod` identities, zero-burn and nonzero-synthetic-remainder rejection, exact `Q/S` preservation, `F0/F1` leg bounds, actual-versus-synthetic scaled deposit residue separation, per-exit actual quote residue versus scaled synthetic withdrawal remainder separation, evidence availability on applied/evaluated-rejected/unavailable/not-requested paths, closure boundaries, and repeated exits within explicitly bounded core numeric ranges. Include products above `uint256`, multiple marks, zero flow, zero actual residue, and nonzero deposit history at full closure; unsupported quotients or other extremes must fail closed, never wrap or mutate either deposit accumulator.

## 12. Runtime-size and production gas gates

### 12.1 Runtime budget

Accepted forced-build runtime sizes from the preflight are:

| Artifact | Accepted bytes | EIP-170 headroom |
|---|---:|---:|
| `EnsembleHook` | 23,980 | 596 |
| `EnsembleRouter` | 21,116 | 3,460 |
| `FiveRangeAllocationExecution` | 14,172 | 10,404 |
| Test-only `ExitPreflightRouter` | 14,329 | not a deployment candidate |

Required post-implementation checks:

- `EnsembleHook<=24,576`, including center view/callback; 596 bytes is the entire available addition budget.
- `EnsembleRouter<=24,576`, including Vault wiring, dispatch, self-call, current inventory, and legacy residual handling; 3,460 bytes is the entire available addition budget.
- `DirectExitExecution<=24,576` and `EnsembleVault<=24,576`; every other linked production library also passes.
- Verify actual linked library runtime bytes and addresses in the deployment manifest. A nonzero address or `code.length` alone is insufficient.
- Run `forge build --force --sizes --offline` and programmatic artifact readback. Report all lint warnings; do not call a warning-filled build clean.

If Hook or Router exceeds budget, stop. Do not weaken authentication, residual checks, or evidence preservation. Any further Hook extraction must use the same only-self/storage-owner pattern and a fresh design review; no duplicate storage-layout library is permitted.

### 12.2 Actual production-path gas profiling

Measure `gasleft()` immediately around the external `vault.exit` call, not around the preflight probe and not whole-test Forge gas. Keep normal runs separate from `--gas-report` and expected reverts.

Required production matrix:

- `K=0`, `K=1`, and `K=5` only, each partial and full as applicable; there is no production `K=2..4` measurement requirement;
- zero-fee and both-token nonzero-fee fixtures;
- crossed initialized ticks and higher-work opposite swaps;
- claims plus obligations, mixed 6/18 decimals, dust partial, repeated partial, and full-after-partials;
- comparator valid exact-proportional, zero-flow, zero-burn quarantine, nonzero-burn/nonzero-synthetic-remainder quarantine, no-update/`NOT_REQUESTED`, pre-evaluation/`UNAVAILABLE`, evaluated-rejection, invalid-mark, forced-revert, exact-closure, nonzero-deposit-history closure-failure, and later-deposit accumulator-continuation paths;
- owner-removal/reset followed by remaining-holder partial and last-holder full `K=0` synchronization exits;
- direct supported-token behavior and separately labelled adversarial token gas fixtures;
- normal and gas-report values recorded independently with exact source hashes.

The preflight `K=2..4` probes remain test-only primitive evidence and are explicitly excluded from this production matrix. The preflight K=5 full probe's 651,365 normal-run gas is only a baseline for the test-only sequence. Production Vault authorization, linked execution, self-calls, residual commits, share burn, and support updates will differ; no regression ratio or universal worst case may be inferred.

Before user funds, repeat measurements with the actual selected token runtimes, PoolId, hook configuration, tick layout, linked library addresses, and deployment compiler bytes. Select and document the target chain's block-gas limit and safety reserve at that later deployment review. Unprofiled token behavior, organic fee-growth wraparound, extreme core `int128` boundaries, or unmeasured adversarial tick/storage state leaves availability unapproved.

## 13. Selected v0.1 decisions and remaining implementation gates

1. **Claim/obligation multiplicity:** general enumerable adapters are not specified. Choose at most one typed claim and one typed obligation per token at a time, with persistent consumed IDs. Generalization requires another bounded design and gas review.
2. **Comparator exact-proportional withdrawal and unit separation:** the binding rule is §10.2's `E=mulDiv(B,A,T)`, per-exit `actualWithdrawalResidue=E-F` in quoteAtomic at the included mark, `syntheticBurn=FullMath.mulDiv(F,S,Q)`, and per-exit `syntheticWithdrawalRemainder=mulmod(F,S,Q)` in quoteAtomic-times-synthetic-share units, with exact token-leg subtraction and post-basket requote equality. `R_A=actualRemainderTotal` and `R_S=syntheticRemainderTotal` remain scaled deposit-only accumulators in their distinct quoteAtomic-times-share units and are unchanged by every comparator attempt and partial exit; a full exit snapshots their historical values before zeroing active state. No cumulative withdrawal field or cross-mark addition exists. `NOT_REQUESTED`, `UNAVAILABLE`, and `EVALUATED` evidence is explicit; an evaluated rejection retains actual values with `transitionApplied=false`. An available positive partial flow requires both nonzero burn and zero synthetic withdrawal remainder; zero flow requires zero token legs/burn/synthetic remainder. Every available partial preserves `Q/S` exactly. Rejected attempts leave basket/supply/both deposit accumulators unchanged/quarantined. Full exact closure requires §10.4's independent zero basket/supply, per-exit actual/synthetic withdrawal, and scaled deposit-history predicates, but every full exit retires and clears active state regardless of closure.
3. **Comparator deposit gate:** no update, invalid mark, false/revert, arithmetic failure, zero-burn positive flow, nonzero synthetic withdrawal remainder, token-leg bound failure, post-requote mismatch, or other unrepresentable flow makes the current inception sticky-unavailable without reverting technical settlement. Later same-inception deposits are blocked; no stale basket is reused. A later valid deposit alone continues the two scaled deposit accumulators with its own full-precision deposit residues. Only full retirement and a fresh zero-supply inception restore availability.
4. **Owner-removal cash synchronization:** select exit-mediated `K=0` recovery exactly as §2.4 and §10.6. Actual Router cash is authoritative, cached cash never gates exit, and no direct owner-operation callback exists. A remaining holder's sync exit enables later deposit only with an available comparator; a last holder's full sync exit enables fresh inception.
5. **Production position envelope:** only `K=0`, live nonzero center `K=1`, and canonical five-range `K=5` exist. `K=2..4` is preflight test-only evidence. Empty `NONE` rows/hash zero follow removal/full exit; a zero-liquidity center row is not live `CENTER`.
6. **Zero rows in five-range current state:** normal positive application plus `B<T` cannot create a zero row, but defensive support is retained for legacy/drift safety. Skip core calls, never omit canonical rows.
7. **Partial donations:** accept them only as excess backing after exact expected-residual reconciliation; full exit rejects them. This avoids theft/liveness tradeoffs from forcing all partial exits to revert on unsolicited value.
8. **Hook size:** whether the two narrow additions fit 596 bytes is unknowable until compiled. This is a hard implementation gate, not a reason to move storage into the library.
9. **Production token/claim adapters:** only exact ordinary ERC20 and narrow immutable typed claim sources are v0.1 candidates. Upgradeable or arbitrary-calldata claim adapters are excluded pending separate trust review.
10. **Replay mechanism:** use per-shareholder success-incremented nonce plus expected supply/inventory/support hashes. No separate signature scheme is added for v0.1; owner/operator `msg.sender` authorization is sufficient.
11. **Full active exit:** leave the epoch ACTIVE and preserve observation exactly. Do not synthesize a close or score merely because inventory reached zero; ordinary close/finalize remains a separate transaction.

## 14. Completion gates for the future implementation

HOOK-5B implementation may begin only after a fresh independent design re-review accepts Repair 03. HOOK-5B is complete only when all of the following are true on the exact production bytes:

1. The file ownership and shared-type boundary above are preserved.
2. Every RED/GREEN behavior is implemented and executed with real pinned-core integration, complete rollback snapshots, and valid retries.
3. The comparator lifecycle and unit-separation gate is proven on every exit: full-width `mulDiv`/`mulmod` identities and token-leg bounds; valid exact-proportional partial updates with preserved `Q/S` and byte-for-byte unchanged scaled deposit accumulators `R_A` and `R_S`; per-exit `actualWithdrawalResidue` in quoteAtomic at the included mark and `syntheticWithdrawalRemainder` in quoteAtomic-times-synthetic-share units, with no cumulative withdrawal field or cross-exit/mark addition; coherent `NOT_REQUESTED`/`UNAVAILABLE`/`EVALUATED` and applied flags, including actual nonzero evidence on evaluated rejection; F5 zero-burn and F15 nonzero-burn/nonzero-synthetic-remainder quarantine with technical payout success and unchanged basket/supply/deposit accumulators; repeated-tiny-withdrawal drain resistance; the binding non-divisible-deposit → nonzero-actual-residue exact partial → later valid scaled-deposit accumulation → rejected-nonzero-synthetic-remainder cross-flow; multiple-mark non-cumulative evidence; overflow, zero-flow, and zero-actual-residue controls; no-update/invalid-mark/false/revert/unrepresentable quarantine; blocked stale-benchmark deposits; invalid-attempt-then-full-exit clearing/re-inception; unconditional full-exit retirement/clearing with historical units preserved; and independent exact-closure/failure predicates, including `exactClosure=false` for nonzero deposit history.
4. Exit-mediated owner-removal recovery is proven for center and five-range, with and without prior partials, center increase/reduce, remaining-holder partial `K=0` sync, last-holder full `K=0` sync, exact later-deposit issuance or comparator gate, and no direct callback.
5. All **190 Forge identities in the current HOOK-5A manifest-02 baseline** plus every new HOOK-5B identity pass with programmatic identity counts and zero missing/unexpected/skipped/duplicate successes. The full current **77-test Python discovery suite**, including the 18 math-fixture tests, passes. The final accepted HOOK-5A manifest controls; any accepted identity/count or integration-assumption delta is rebased into this gate rather than silently retaining 190/77.
6. Production execution and gas evidence cover only `K=0`, `K=1`, and `K=5`; production `K=2..4` requirements are absent and preflight probes remain test-only. Runtime sizes, linked runtime/address evidence, formatting, lint report, and the complete production-path gas matrix are captured.
7. Fresh specification review passes first, then fresh quality/security review approves the exact changed source and tests.
8. Actual deployment-token/pool/gas/core-limit gates are separately resolved before any user-funds or availability claim.

Until then, this document selects an architecture and test contract only; production exit remains `NOT_IMPLEMENTED`, and no deployment, safety, availability, economic, publication, or submission claim is made.
