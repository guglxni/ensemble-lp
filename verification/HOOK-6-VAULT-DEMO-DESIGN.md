# HOOK-6 integrated Vault and direct-exit local demo design

**Status:** DESIGN ONLY. No implementation is authorized by this document.

**Implementation gate:** `verification/HOOK-5B-ACCEPTANCE.md` accepts the frozen production HOOK-5B snapshot within its reviewed local scope. That snapshot must remain unchanged. Before any integrated-demo source, script, test, build, or execution work starts, this repaired design must separately pass a fresh independent design re-review; this repair itself is not that review or an implementation authorization.

**Revision-02 evidence gate:** the swap-vector revision in S15/S25 and sections 6.3–6.4 must pass a fresh independent design review 03 before it may be used to repair canonical evidence or reclassify the existing integrated execution. This revision is not that review and does not close any gas, mutation, negative, replay, authentication, or acceptance gate.

**Owned deliverable when later authorized:** a new, separate owned-Anvil demo. The approved `tools/demo/` core demo, its evidence, and all existing production/test files remain unchanged by this design task.

## 1. Purpose and non-claims

The demo must execute the real `EnsembleVault.deposit` and `EnsembleVault.exit` entrypoints against the real `EnsembleRouter`, `EnsembleHook`, and pinned Uniswap v4 `PoolManager`. It must not stop at hook allocation, simulate Vault accounting in Python, call exit libraries directly, or use a test Vault subclass.

One canonical sequential scenario is designed to cover:

- IDLE cash inception and a non-divisible later deposit;
- an exact-proportional K0 partial exit with explicit residue evidence;
- a later deposit after that exact transition;
- a nonzero-burn/nonzero-withdrawal-remainder quarantine and a rejected later deposit;
- active center/K1 and five-range/K5 direct-core partial exits with real position reductions and fee collection;
- named non-position claims and obligations;
- center owner-removal followed by K0 cash synchronization;
- five-range owner-removal followed by last-holder K0 settlement;
- full retirement and fresh generations.

The canonical path deliberately uses `updateComparator=false` for active K1/K5 exits. The exact-proportional comparator transition is proved by the deterministic K0 vector; active-position exact comparator closure is not claimed. K1/K5 no-update exits must leave the comparator unavailable even when their technical cash and position settlement succeeds.

This is local software evidence only. It is not a production security audit, economic result, profitability result, oracle integration, target-chain gas estimate, testnet deployment, or availability guarantee. Owner-supplied marks are test inputs with a recorded source identity, **not authenticated oracle data**. Local claim sources are fixtures, not production claim adapters. Unsupported assets and claims remain outside the demonstrated support boundary.

## 2. Binding sources and design consequences

This design follows `docs/DEMO.md`, `TESTING.md`, `SECURITY.md`, `docs/CONTRACTS.md`, `MATH.md` section 6, the HOOK-5A acceptance, the locally accepted HOOK-5B production snapshot and `verification/HOOK-5B-ACCEPTANCE.md`, the strengthened core-demo review in `verification/HOOK-6-DEMO-REVIEW-04.md`, and the current accepted sources/tests.

Important consequences:

1. The pinned dependency is `v4-core` commit `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`, with the existing `foundry.toml` toolchain and `protocol/dependencies.lock.json` as source inputs.
2. The production path is `Vault -> Router -> PoolManager.unlock -> Router.unlockCallback -> DirectExitExecution`. A direct library call is a negative case, never the demo path.
3. `B` and `T` are snapshotted immediately before the exit. Position burns, position fees, cash claims, claims, and obligations use that same denominator.
4. A partial exit may technically succeed while the comparator transition is rejected. That outcome must be visible as quarantine, not hidden as a failed transaction or an approximate benchmark update.
5. Full retirement is unconditional once technical settlement succeeds. Comparator rejection does not prevent retirement, but the retirement record must preserve the rejected/non-exact evidence.
6. Owner removal does not update the Vault's cached cash. A later K0 exit synchronizes that cache from actual Router residuals.
7. Deposit remainders and withdrawal residues have different units and roles. Withdrawal residue must never be added to the deposit-remainder accumulators.
8. Exit nonces and support versions are read from the live Vault and persist across generations; the demo must not reset them in its request builder.
9. Library-defined events are emitted by the Vault or Router through library execution. The ABI comes from the library artifact, but the expected emitter is the calling production contract, not the library address.
10. No `vm.etch`, storage writes, test-only Vault subclass, mocked Router/Hook/PoolManager, or Python-invented payout is admissible in the canonical run.

## 3. Future package and public entrypoints

The future implementation should add only a separate package such as:

- `tools/vault_demo/local_vault_demo.py` — runner, RPC capture, independent accounting oracle, verifier, replay comparator, and owned-process lifecycle;
- `tools/vault_demo/test_local_vault_demo.py` — unit, mutation, and cleanup tests;
- `tools/vault_demo/README.md` — exact commands and limitations;
- `protocol/script/LocalVaultDemo.s.sol` — staged deployment helpers plus the exact local fixture contracts `LocalVaultClaimSource` and read-only `LocalVaultStateReader`; the existing `LocalSwapRouter` artifact is reused. None is a Vault/exit replacement, and the state reader only exposes pinned `StateLibrary` reads;
- `protocol/test/integration/VaultDemoGas.t.sol` — operation-level deposit/exit gas labels if the existing gas suites do not cover a required label;
- `demo/vault-local/evidence.json` and `demo/vault-local/artifacts/` — generated canonical evidence and the exact captured artifact bundle, never hand-authored;
- `demo/vault-local/replay-report.json` — generated fresh-replay comparison result, never hand-authored.

The CLI should expose:

```text
python3 tools/vault_demo/local_vault_demo.py run --evidence demo/vault-local/evidence.json
python3 tools/vault_demo/local_vault_demo.py verify --evidence demo/vault-local/evidence.json
python3 tools/vault_demo/local_vault_demo.py replay --evidence demo/vault-local/evidence.json --fresh-evidence <new-path>
python3 tools/vault_demo/local_vault_demo.py mutate --evidence demo/vault-local/evidence.json
python3 -m unittest tools.vault_demo.test_local_vault_demo -v
```

`run` performs the canonical sequential scenario on a new owned Anvil. `verify` is strictly offline and calls the complete shared validator/preflight. `replay` first calls that exact same validator/preflight on the input and captured artifact bundle, then starts a different new owned Anvil only if preflight passes, writes separate fresh evidence, runs the same validator on the fresh evidence, and performs the complete raw comparison in section 9.2. It must not overwrite or bless the input evidence. `mutate` is a regression driver: it invokes the real public `verify` and `replay` entrypoints for every applicable mutation and an unchanged benign control, and records the rejection phase and reason rather than testing only a helper.

Production entrypoints exercised directly are:

- `EnsembleVault.previewDeposit`, `deposit`, `exit`, `configureExitSupport`, `exitSupportHash`, `getInventory`, `getInceptionRecord`, `comparatorRetirements`, `nextExitNonce`, `exitSupportVersion`, `consumedClaimIds`, and `consumedObligationIds`;
- `EnsembleHook.initializePool`, `openEpoch`, `commit`, `beginReveal`, `reveal`, `lockCohort`, `previewCenterPosition`, `applyCenterPosition`, `requestClose`, `finalizeManual`, `removeCenterPosition`, `resetEpoch`, `getState`, `getPolicy`, and `centerPosition`;
- `EnsembleRouter.previewFiveRangeAllocation`, `applyFiveRangeAllocation`, `removeFiveRangeAllocation`, `validateDirectExitInventory`, `setVault`, and the existing hook-wiring entrypoint;
- the pinned `PoolManager` only through the production Router/Hook paths, plus state reads and the local swap fixture.

## 4. Chain, deployment, and library topology

### 4.1 Owned chain

- RPC: loopback only, chain ID `31337`.
- Accounts: Anvil unlocked accounts for owner/deployer, Alice, Bob, and recipients. No private keys or credentials are recorded.
- Genesis: captured and authenticated before deployment.
- Hook: real CREATE2 deployment mined for `AFTER_SWAP_FLAG`; no code etching.
- Pool: initialized at opening tick `-120`, fee `3000`, tick spacing `60`.
- Tokens: two real local ERC20 fixtures ordered by address; all amounts are atomic units.
- Swap fixture: the existing local `LocalSwapRouter`, redeployed and authenticated in this demo. Claim and pinned-StateLibrary read fixtures: new `LocalVaultClaimSource` and `LocalVaultStateReader`, explicitly labelled as fixtures.

### 4.2 Exact artifact, runtime, library, and source-derived edge sets

The exact deployed-artifact and runtime name set for this design is the following **16 names**, no more and no fewer:

```text
ForecastValidation
FiveRangeAllocationExecution
DirectExitExecution
DirectExitLegacy
DirectExitEvidenceLib
DirectExitComparatorMath
PoolManager
TokenA
TokenB
EnsembleRouter
EnsembleScoring
EnsembleHook
EnsembleVault
LocalSwapRouter
LocalVaultClaimSource
LocalVaultStateReader
```

The exact externally linked library subset is **six names**: `ForecastValidation`, `FiveRangeAllocationExecution`, `DirectExitExecution`, `DirectExitLegacy`, `DirectExitEvidenceLib`, and `DirectExitComparatorMath`. `TokenA` and `TokenB` are distinct deployment/runtime names backed by the same `MockERC20` artifact. `LocalVaultDemo` is a deployment script, not an additional runtime name. The captured artifact bundle has exactly one `<name>.json` and one whole-artifact SHA-256 for each of the 16 names. Missing, extra, duplicate, unknown, or mislabeled artifact/runtime/library records fail closed.

The implementation must derive actual creation and runtime graphs from each captured artifact's `linkReferences`. For the frozen accepted sources, the expected edges and reference multiplicities are:

| Consumer | External library | Creation references | Runtime references |
|---|---|---:|---:|
| `EnsembleHook` | `ForecastValidation` | 2 | 2 |
| `EnsembleScoring` | `ForecastValidation` | 2 | 2 |
| `EnsembleRouter` | `DirectExitEvidenceLib` | 1 | 1 |
| `EnsembleRouter` | `DirectExitExecution` | 3 | 3 |
| `EnsembleRouter` | `DirectExitLegacy` | 4 | 4 |
| `EnsembleRouter` | `FiveRangeAllocationExecution` | 2 | 2 |
| `EnsembleVault` | `DirectExitComparatorMath` | 1 | 1 |
| `EnsembleVault` | `DirectExitEvidenceLib` | 2 | 2 |
| `DirectExitLegacy` | `FiveRangeAllocationExecution` | 1 | 1 |

In particular, Hook has no `FiveRangeAllocationExecution` edge; Router has all four listed exit/allocation edges; Vault has both listed exit-library edges; and Legacy has its FiveRange edge. All other named deployed artifacts, including both new local fixtures, are expected to have zero external links. `Inventory`, `ReturnAccounting`, `AllocationMath`, and other internal libraries are not standalone deployments merely because they are imported.

The verifier recomputes every count and offset from the artifacts rather than trusting this table, a self-declared count, or a historical total. The table is the source-derived expectation for the frozen snapshot; an actual unexpected/missing edge, unresolved placeholder, or changed count stops the run and requires fresh review rather than a silent table edit. Counts of transactions, receipts, logs, reads, and blocks are likewise computed from captured arrays, never set to historical acceptance constants.

### 4.3 Deployment, creation, immutable, and named-runtime authentication

For every one of the 16 deployed artifact instances, evidence binds:

- exact name, artifact bundle path and whole-artifact SHA-256;
- ABI, creation-bytecode, and deployed-bytecode hashes, source-file hashes, and compiler settings;
- deployer, nonce, transaction hash, exact raw creation input, ABI constructor arguments, complete raw receipt, and receipt `contractAddress`;
- CREATE2 salt, factory identity, init-code hash, and predicted address where applicable;
- every creation/runtime `linkReferences` source path, library name, declared span, resolved address, and derived count;
- the complete raw `deployedBytecode.immutableReferences` mapping, including AST identifiers and every `{start,length}` span, plus the actual bytes and hash of each declared span at deployment and finalization;
- deployment-block and final-block raw runtime code, full byte length, full-code SHA-256, and containing blocks.

Named runtime reconstruction is normative and applies equally to Vault, both new fixtures, and every core contract/library:

1. Require the exact 16-name runtime set and exactly one runtime address for each name. Read raw code at deployment and finalization; empty code, duplicate names/addresses where prohibited, or an unknown name fails.
2. Start with that name's captured `deployedBytecode.object`. Resolve **every** artifact-declared runtime link span with the explicit address of that exact library name. Reject unresolved, extra, overlapping, out-of-bounds, or wrong-length spans.
3. Form the mask solely from the union of that artifact's declared `immutableReferences` spans. Validate every span is in bounds and nonoverlapping. Do not mask link spans after resolution, arbitrary differing bytes, or any undeclared “immutable-looking” region.
4. Compare the linked artifact template to raw runtime byte-for-byte everywhere outside that declared mask. Any outside-mask difference fails. Compare address, complete raw code, byte length, full-code SHA-256, creation/runtime link counts, immutable span count/declarations/values, and all match flags to the reconstructed record. A `verified` flag or matching hash annotation alone is not evidence.
5. Require deployment and final immutable-span bytes to be identical and independently bind their expected values to constructor arguments, fixed pool/deployment identity, or the library's own deployment address as applicable. Masking an immutable span never makes its recorded value unauthenticated: fresh replay also compares the complete raw runtime bytes exactly.

Every one of the six libraries must have exactly one explicitly named `S01` library-deployment stage, exactly one successful deployment transaction and raw receipt in that stage, a matching transaction hash and receipt `contractAddress`, exact linked creation input, and exactly one same-named runtime at that address. The canonical stage/name bindings are:

```text
S01.libraryForecast                -> ForecastValidation
S01.libraryFiveRange               -> FiveRangeAllocationExecution
S01.libraryDirectExitExecution     -> DirectExitExecution
S01.libraryDirectExitLegacy        -> DirectExitLegacy
S01.libraryDirectExitEvidence      -> DirectExitEvidenceLib
S01.libraryDirectExitComparatorMath -> DirectExitComparatorMath
```

`DirectExitLegacy` creation input must be reconstructed with its explicit `FiveRangeAllocationExecution` address; Vault creation must use its explicit ComparatorMath/Evidence addresses; Router and Hook/Scoring creation inputs likewise use their complete named graphs. A library auto-deployed as a side effect of a consumer stage is missing explicit evidence and fails.

For **every** named deployment, not only Router, reconstruct linked creation bytecode from the captured artifact, append the exact ABI constructor arguments, and compare the resulting bytes to the raw transaction input. Bind transaction hash, sender/nonce, receipt address, creation hash, and artifact-declared creation link count. Hook additionally requires the CREATE2/init-code/permission checks. Missing, duplicate, renamed, stage-swapped, or receipt-only deployment annotations fail closed.

## 5. Canonical stage topology

Stages are explicit graph nodes. Each stage declares its transactions, expected reverts, clock actions, logs, readbacks, and postconditions. A stage is green only when every child artifact authenticates.

| Stage | Real action | Required result/evidence |
|---|---|---|
| `S00.preflight` | Hash sources/config; check tools and loopback; start owned Anvil | Genesis, process ownership, toolchain, and clean source baseline captured |
| `S01.libraries` | Deploy the exact six libraries in six explicitly named child stages | One creation transaction/receipt/runtime per library; complete creation/runtime/link graph authenticated |
| `S02.core` | Deploy pinned PoolManager, tokens, Router, Scoring | Real runtime, immutable, creation-input, and constructor evidence |
| `S03.hook` | Mine salt; CREATE2 Hook; wire Router; deploy swap fixture | Correct permission bits, fixed PoolKey/PoolId, one-time wiring |
| `S04.vault` | Deploy production Vault, `LocalVaultClaimSource`, and read-only `LocalVaultStateReader`; `setVault`; fund/approve users | Vault/fixture identity and named runtimes, quote decimals, token order, allowances, no test subclass |
| `S05.g1.inception` | Alice deposits the K0 opening vector in IDLE | Generation 1, exact atoms/shares/basket/inception hash |
| `S06.g1.nonDivisibleDeposit` | Deposit at changed mark | Independent actual/synthetic mint and scaled remainders |
| `S07.g1.exactPartial` | K0 partial exit with comparator update | Exact payout, residue, synthetic burn, divergent supplies, comparator remains available |
| `S08.g1.laterDeposit` | Deposit after exact partial | Withdrawal residue excluded; deposit totals continue exactly |
| `S09.g1.quarantine` | Small K0 partial with comparator update | Technical payout succeeds; comparator transition rejected and quarantined |
| `S10.g1.blockedDeposit` | Send later deposit as an actual reverting transaction | `ComparatorUnavailable`, status 0, no logs/state/token mutation |
| `S11.g1.retire` | Full K0 exit with comparator update | All cash paid, zero supply/inventory, non-exact retirement preserved |
| `S12.g2.fresh` | Fresh larger IDLE inception for center flow | Generation 2, new inception hash, zero carried remainders |
| `S13.e1.open` | Initialize/open; commit/reveal both curators; lock cohort | Actual epoch/grid/policy/commitment evidence |
| `S14.e1.center` | Apply K1 center with liquidity `1e18` | Real PoolManager mint, exact settlement, ACTIVE observation origin |
| `S15.e1.feesSupport` | Execute two real opposite-direction non-crossing exact-input swaps: `zeroForOne=true` with `1e15`, then `zeroForOne=false` with `1e15`; configure one claim and one obligation | Raw Hook previous/current tick chain and PoolManager tick/delta evidence; positive fee growth on both token legs; support hash/version and exact descriptors |
| `S16.g2.k1Partial` | Active CENTER exit, `B=floor(T/4)`, no comparator update | Same-pre-state raw slot0/position/fee-growth reads for the leg; independent principal/fee oracle; raw post-state, core takes, token deltas and events; nonzero collected fees on both tokens; residual position; comparator unavailable |
| `S17.e1.close` | Close and finalize after observation end | Frozen observation and FINALIZED phase |
| `S18.e1.ownerRemoval` | Call `hook.removeCenterPosition(0,0)` on the residual center; reset to IDLE | Explicit zero min-out calldata, same raw-core pre/post oracle for residual removal, zero center liquidity, actual Router cash, stale Vault cache exposed |
| `S19.g2.k0Sync` | K0 partial exit without comparator update | Cached cash synchronizes to actual residual; comparator remains unavailable |
| `S20.g2.syncBlockedDeposit` | Actual later-deposit revert | Cash synchronization does not clear comparator quarantine |
| `S21.g2.retire` | Last-holder K0 full exit | Full residual settlement and generation-2 retirement |
| `S22.g3.fresh` | Fresh larger IDLE inception for five-range flow | Generation 3, fresh hash and clean active accumulators |
| `S23.e2.open` | Reset-aware reopen; commit/reveal; lock | Epoch 2 binds current tick and new policy/grid |
| `S24.e2.fiveRange` | Preview and apply real K5 allocation | Five real positions, exact plan/request, active set/evidence hashes |
| `S25.e2.fees` | Execute two real opposite-direction non-crossing exact-input swaps: `zeroForOne=true` with `1e20`, then `zeroForOne=false` with `1e20` | Raw previous/current tick chain in both directions, no allocated-range boundary crossing, and positive fee growth on both token legs |
| `S26.g3.k5Partial` | Active FIVE_RANGE exit, `B=floor(T/4)`, no comparator update | Same-pre-state raw slot0/position/fee-growth reads for all five ordered legs; independent principal/fee oracle; raw post-state, core takes, token deltas and events; nonzero aggregate collected fees on both tokens; residual set hash; comparator unavailable |
| `S27.e2.closeRemove` | Close/finalize; call `router.removeFiveRangeAllocation(epoch,residualRows,0,0)`; reset | Explicit zero min-out calldata, same raw-core pre/post oracle for every residual leg, all five residual positions removed, actual Router cash remains |
| `S28.g3.lastHolder` | K0 full exit in IDLE | Last-holder residual paid; no position or supported cash residual |
| `S29.g4.fresh` | Fresh public inception | Generation 4 and clean new comparator/inventory generation |
| `S30.final` | Final full readback/runtime/block capture; stop owned process | All graph invariants green; no child process/listener remains |

If this sequence cannot execute as designed, the implementation must stop and report the failing stage. It must not silently delete K1/K5, replace them with cash-only exits, or split the evidence into a weaker scenario. A later explicitly reviewed revision may split lanes if a real deterministic blocker is found.

## 6. Input vectors

### 6.1 Common valuation and epoch inputs

`CommonMark` uses `markDecimals=18`, `quoteDecimals=18`, `maxAge=100`, a current `observedAt`, and `sourceIdentity=keccak256("local-anvil-owner-marks-v1")`. Unit marks are `mark0=mark1=1e18`. The changed K0 deposit mark is `mark0=2e18`, `mark1=1e18`.

These values are owner-supplied local marks. They are not read from a pool, Chainlink, or any external oracle and must be labelled accordingly in every deposit/comparator record.

Both epoch openings use:

```text
commitDuration=10
revealDuration=20
observationDuration=100
activationDeadline=openedAt+100
fixedCloseCap=openedAt+200
callbackGracePeriod=30
tickSpacing=60
centralHalfWidth=120
passiveAnchorWad=0
tickSecondsPackingSafety=1
```

Curator forecasts are the approved core-demo vectors:

```text
qA = [0.1e18, 0.2e18, 0.4e18, 0.2e18, 0.1e18]
qB = [0.1e18, 0.1e18, 0.2e18, 0.25e18, 0.35e18]
weights = [WAD/2, WAD/2]
saltA = bytes32(uint256(0xaaaa))
saltB = bytes32(uint256(0xbbbb))
```

Commitments are recomputed from live chain ID, Hook, PoolId, epoch, opening tick, grid hash, roster hash, curator, forecast, and salt. No commitment is copied from prior evidence.

### 6.2 Exact K0 cross-flow vector

This is the retained production-vector behavior from `DirectExitCrossFlow.t.sol`, not a newly invented arithmetic oracle. The offline verifier nevertheless recomputes every equation independently.

| Step | Input | Required exact evidence |
|---|---|---|
| Inception | `deposit(50,50,100,unitMark)` | actual/synthetic mint `100/100`; supplies `100/100`; cash and basket `50/50`; remainders `0/0`; generation 1 |
| Non-divisible deposit | `deposit(30,76,90,mark0=2e18)` | NAV `150`; flow quote `136`; mint `90/90`; per-flow remainders `100/100`; supplies `190/190`; cash/basket `80/126`; totals `100/100` |
| Exact partial | `B=96,T=190`, update true, unit mark, min out `40/63` | payout/residual `40/63` and `40/63`; entitlement `E=104`; withdrawal quote `F=103`; actual residue `1`; synthetic burn `95`; synthetic remainder `0`; supplies `94/95`; transition applied; comparator available |
| Later deposit | `deposit(17,19,32,unitMark)` | NAV `103`; flow quote `36`; mint `32/33`; remainders `88/21`; supplies `126/128`; cash/basket `57/82`; totals `188/121` |
| Quarantine | `B=3,T=126`, update true, unit mark, min out `1/1` | payout `1/1`; residual `56/81`; `E=3,F=2`; actual residue `1`; synthetic burn `1`; synthetic remainder `117`; supplies `123/128`; transition rejected; comparator unavailable |
| Blocked deposit | `deposit(1,1,0,unitMark)` | actual revert `Inventory.ComparatorUnavailable`; supply `123`, cash `56/81`, basket `57/82`, and totals `188/121` unchanged |
| Full retirement | `B=T=123`, update true, unit mark, min out `56/81` | payout `56/81`; residual `0/0`; `E=F=137`; actual residue `0`; synthetic burn `126`; synthetic remainder `22`; active supplies/inventory zero; closure non-exact; retirement preserves historical totals `188/121` |

The verifier must also check the exact full-precision identities already present in the retained vector, including `136*100 = 90*150 + 100`, `103*190 = 95*206`, `36*94 = 32*103 + 88`, `36*95 = 33*103 + 21`, `2*128 = 1*139 + 117`, and `137*128 = 126*139 + 22`.

After retirement, the canonical fresh generation uses `CAPITAL=1e22` on each token rather than the retained test's final `1/1` atoms, because the same generation must fund K1. Freshness is proved by generation, inception hash, clean remainders, exact opening basket, and historical-record separation, not by reusing the old amount.

### 6.3 K1 center vector

1. Generation-2 inception is `deposit(CAPITAL,CAPITAL,preview.actualMint,currentUnitMark)` in IDLE.
2. Apply `hook.applyCenterPosition(1e18,max0,max1)` after cohort lock. First simulate the call and obtain exact settled amounts; then use those amounts as `max0/max1` in the broadcast call. Record both simulation and transaction.
3. Execute two real exact-input swaps through `LocalSwapRouter`, first `zeroForOne=true` with exact input `1e15`, then `zeroForOne=false` with exact input `1e15`. For each swap, bind the raw Hook `SwapObserved.previousTick/currentTick`, raw PoolManager `Swap.tick`, pre/post `getState.lastTick`, and same-block slot0 tick as specified in section 6.5. Require the first current tick to be below its previous tick and the second above its previous tick, with no allocated-position boundary crossed.
4. Fund the deployed `LocalVaultClaimSource` and configure:
   - claim: `id=bytes32("vault-demo-claim-0")`, `tokenIndex=0`, `expectedAmount=5e18`;
   - obligation: `id=bytes32("vault-demo-obligation-1")`, `tokenIndex=1`, `recipient=BOB`, `amount=3e18`.
5. Read the live support version and hash after configuration. Do not assume version zero.
6. Build the exit from live state: Alice as owner/initiator/recipient, `B=floor(T/4)`, current nonce/epoch/support hash, `CENTER`, one current `hook.centerPosition(epoch)` row, and the Router-validated inventory hash.
7. Before broadcast, capture the complete same-pre-state raw `LocalVaultStateReader`/pinned `StateLibrary` read set in section 6.5 at the exact parent block of the exit transaction. Lock the independent expected leg and aggregate values from those raw reads before inspecting any receipt output. Set `updateComparator=false` and use a zero/unused comparator mark. Obtain a preflight `eth_call` result, compare it to that independent expectation, and use the independently confirmed payout as `minToken0Out/minToken1Out` before broadcast. The preflight and receipt are outputs under test, never oracle inputs.
8. Broadcast exactly the preflighted request. Capture the corresponding raw post-state reads at the exit block and cross-bind every independently computed value to raw Router/Vault events, the two core `ModifyLiquidity` logs, core takes, token deltas, residual position, claims/obligations, and residuals. Require independently recomputed aggregate attributable/collected fees to be greater than zero for **both** token0 and token1.
9. After close/finalization, owner removal is exactly `hook.removeCenterPosition(0,0)` using the residual center row. The explicit zero minima are the canonical calldata and replay inputs. Capture the same raw-core pre/post read set for the residual removal and independently reconcile its principal/fees and token deltas. Separate negative lanes must show excessive token0 and token1 minima revert atomically and that the canonical zero-minimum retry succeeds; zero minima are a local deterministic vector, not a production slippage-safety claim.
10. After center owner-removal and reset, use a K0 cash-sync exit with `B=floor(T/2)` for the then-current remaining supply, `NONE`, empty positions, no comparator update, and independently confirmed preflight min-out. The following retirement burns that generation's entire remaining supply.

### 6.4 K5 five-range vector

1. Generation-3 inception repeats the larger fresh IDLE deposit.
2. After reset, derive opening tick and grid hash from the live pool and epoch state; do not reuse epoch-1 commitments.
3. Build `AllocationRequest` from aggregate policy, actual Router token balances, current owner marks, and current timestamp. Use `previewFiveRangeAllocation`; broadcast the exact request/plan pair.
4. Execute two real exact-input swaps through `LocalSwapRouter`, first `zeroForOne=true` with exact input `1e20`, then `zeroForOne=false` with exact input `1e20`. Require the actual previous/current tick chain, opposite tick movement, and no crossing of any allocated-position boundary. Retain the explicit non-crossed-tick scope.
5. For the partial exit, use `B=floor(T/4)`, `FIVE_RANGE`, the five current ordered rows, live nonce/support version/epoch, and Router-validated inventory hash. Set `updateComparator=false`.
6. At the exact exit parent block, capture the complete same-pre-state raw slot0, position-info, and fee-growth-inside read set for **every** ordered leg under section 6.5. Independently lock all leg and aggregate expectations before reading receipt outputs; preflight with `eth_call`, compare to those expectations, and use only the independently confirmed payout for min-out.
7. Broadcast the exact request and capture corresponding raw post-state reads at the exit block. Cross-bind all five legs and aggregates to raw Router/Vault events, ordered core logs, core takes, token deltas, residual rows/set hash, and post-state. Require independently recomputed aggregate attributable/collected fees greater than zero on both token legs; a zero-fee K5 fixture is not canonical evidence.
8. After finalization, construct owner removal from the exit evidence's independently verified residual `liquidityAfter` rows, not the original apply liquidity. The exact canonical call is `router.removeFiveRangeAllocation(epoch,residualRows,0,0)`. Both explicit zero minima are calldata and replay inputs. Capture the same raw-core pre/post reads for every residual removal leg and independently reconcile principal/fees, core takes, and token deltas. Separate excessive-minimum negatives on each token must roll back and allow the canonical zero-minimum retry.
9. After owner removal and reset, the last-holder exit burns the entire remaining supply with `NONE`, an empty position array, and zero inventory hash.
10. Finish with the retained fresh-inception vector `deposit(1,1,2,currentUnitMark)`. It must create generation 4 with actual/synthetic mint `2/2`, zero opening remainders, and no carry-over from generation 3.

**Revision-02 rationale:** the original K1 swap sizes (`1e18` then `2e18`) were mutually incompatible with the simultaneous requirements of center liquidity `1e18` and no allocated-boundary crossing: the first exact-input swap crosses the allocated center boundary. This revision adopts the deterministic non-crossing local fixture sizes actually executed for K1 and K5. It changes only those fixture swap sizes, not protocol semantics, K1/K5 geometry, independent raw-core accounting, or any evidence or acceptance requirement. These fixture amounts are not protocol safety boundaries.

### 6.5 Mandatory raw-core oracle for every K1/K5 leg

This subsection applies to the S16/S26 Vault partial exits and, for residual principal/fee reconciliation, to every S18/S27 owner-removal leg. `LocalVaultStateReader` is a read-only fixture whose external view functions directly expose the pinned `StateLibrary` functions; its raw calls and results are evidence, while its contract is never on the production mutation path.

**Exact block tags and raw reads.** For an exit/removal transaction in block `N`, the pre-state tag is the exact canonical quantity tag for `N-1`, cross-bound to that block's raw hash and to the transaction's parent block. The post-state tag is the exact quantity tag for `N`, cross-bound to the receipt `blockHash`; automine and stage ordering must make the exit/removal the sole transaction in block `N`, with no intervening transaction. Every read record retains the exact JSON-RPC request, target, calldata, block tag, raw result/error, and raw block hash binding. At the **same pre-state tag**, capture:

- one raw `StateLibrary.getSlot0(manager,poolId)` result for the pool, including at minimum `sqrtPriceX96` and `tick`, linked to every leg;
- for every ordered row `(lower,upper,salt)`, raw `StateLibrary.getPositionInfo(manager,poolId,router,lower,upper,salt)` returning `liquidity`, `feeGrowthInside0LastX128`, and `feeGrowthInside1LastX128`;
- for every ordered row, raw `StateLibrary.getFeeGrowthInside(manager,poolId,lower,upper)` returning both `feeGrowthInside0X128` and `feeGrowthInside1X128`.

At the exact post-state tag, capture the corresponding slot0, complete position-info, and two-token fee-growth-inside reads for every leg. Missing, extra, duplicated, reordered, wrong-owner, wrong-pool, wrong-block, or decoded-only reads fail. The raw row identity and pre-liquidity must equal the calldata row; canonical S16/S26 rows all have positive pre-liquidity.

**Independent pinned arithmetic.** The offline verifier and the fresh replay runner must each compute expectations from the raw reads with an independent arbitrary-precision integer implementation of the pinned `TickMath`, `SqrtPriceMath`, `FullMath`, and wrapping fee-growth semantics. They must not call `DirectExitExecution._principal`, copy a production receipt field, or treat an `eth_call`/event/receipt output as an oracle input. For each leg let `P` be raw pre-state `sqrtPriceX96`, `L` raw pre-liquidity, `A=TickMath.getSqrtPriceAtTick(lower)`, `C=TickMath.getSqrtPriceAtTick(upper)`, `Q96=2^96`, and `Q128=2^128`. For `0<a<b`, reproduce the pinned rounding exactly:

```text
amount0Down(a,b,L) = floor( floor(((L << 96) * (b-a)) / b) / a )
amount1Down(a,b,L) = floor(L * (b-a) / Q96)

principal(P,A,C,L):
  if P < A:  (amount0Down(A,C,L), 0)
  if A <= P < C:
             (amount0Down(P,C,L), amount1Down(A,P,L))
  if P >= C: (0, amount1Down(A,C,L))
```

The nested floor in `amount0Down` is intentional: it matches pinned `FullMath.mulDiv(numerator1,numerator2,b)` followed by division by `a`, rather than substituting a differently rounded single quotient. For the S16/S26 zero-liquidity collection followed by burn, independently compute for each token `j`:

```text
burnL                 = L                              if B == T
                      = floor(B * L / T)               otherwise
fullPrincipal_j       = principal(P,A,C,L)[j]
reductionPrincipal_j  = principal(P,A,C,burnL)[j]
growthDelta_j         = (feeGrowthInsidejX128 - feeGrowthInsidejLastX128) mod 2^256
attributableFee_j     = floor(growthDelta_j * L / Q128)
positionFeePay_j      = floor(B * attributableFee_j / T)
liquidityAfter        = L - burnL
burnFee_j             = 0
collectionCallerDelta_j = attributableFee_j
```

All multiplications use full precision before the shown floor. The verifier checks the post-state position's liquidity against `liquidityAfter` and both post `feeGrowthInside*LastX128` values against the raw pre-state `getFeeGrowthInside` results. With no swap inside the exit/removal transaction, post slot0 and post fee-growth-inside must remain consistent with the pre-state reads. Zero-burn and zero-liquidity defensive behavior, where applicable, follows the pinned path rather than inventing a principal or fee.

**Aggregates and raw cross-binding.** Independently sum each token's attributable fees, reduction principal, fee payments, and full principal over the ordered legs. Require:

```text
collectedFee_j       = sum(attributableFee_j)
reductionPrincipal_j = sum(reductionPrincipal_j)
positionFeePay_j     = sum(positionFeePay_j)
coreTaken_j          = collectedFee_j + reductionPrincipal_j
positionExitPay_j    = reductionPrincipal_j + positionFeePay_j
```

Only after locking these expectations does the verifier decode and compare the raw Router `DirectExitEvidence` and Vault `DirectExit` payloads. Every leg's `fullPrincipal*`, `attributableFee*`, `collectionCallerDelta*`, `burnFee*`, `reductionPrincipal*`, `positionFeePay*`, and `liquidityAfter`, and every aggregate receipt field, must equal the independent values. For each nonempty partial-exit leg, ordered raw PoolManager `ModifyLiquidity` logs must show the zero-liquidity collection followed by exactly `-burnL` when nonzero, with the same PoolId, Router sender, ticks, and salt. These logs do **not** supply token amounts.

Reconstruct each core take from the same transaction's raw PoolManager-to-Router ERC20 `Transfer` log and PoolManager/Router pre/post token balance deltas; require it to equal independently computed `coreTaken_j`. Then bind recipient payout, obligation transfers, claim collection, Router residuals, and Vault cached cash to the equations in section 7.2 and to raw token deltas. Post-state reads and the residual position-set hash must match the independently derived residual rows. Owner-removal evidence uses the same raw inputs and pinned arithmetic for the residual rows and the exact production removal sequence; receipt `taken*` fields remain outputs.

**Tick chain and positive-fee predicates.** For each of the two swaps in S15 and S25, raw Hook `SwapObserved` and PoolManager `Swap` logs must satisfy:

```text
swap1.previousTick = hook.lastTick before swap1
swap1.currentTick  = poolManagerSwap1.tick = slot0.tick after swap1
                   = hook.lastTick after swap1
swap2.previousTick = swap1.currentTick = hook.lastTick before swap2
swap2.currentTick  = poolManagerSwap2.tick = slot0.tick after swap2
                   = hook.lastTick after swap2
swap1.currentTick < swap1.previousTick       // zeroForOne=true
swap2.currentTick > swap2.previousTick       // zeroForOne=false
```

Both events must bind the same PoolId/epoch and actual `LocalSwapRouter` sender, with exactly one accepted pre-end Hook observation per swap. No swap may cross an allocated position's lower/upper initialized-tick boundary; crossed-tick evidence remains outside this canonical scope. At S16 and S26, independently recomputed `sum(attributableFee0)`, `sum(attributableFee1)`, `collectedFee0`, and `collectedFee1` must each be strictly greater than zero, and the raw per-leg collection deltas must sum to those same positive aggregates. A zero-fee, frozen-tick, same-direction, or boundary-crossing fixture fails rather than being relabelled as canonical two-token non-crossed fee evidence.

Fresh replay performs the same raw reads and independent recomputation from the new chain's pre-state, then applies section 9.2's exact original-versus-fresh raw readback comparison. Neither entrypoint can make a coordinated receipt/decoded-event mutation valid merely because it agrees with itself.

## 7. Required state and evidence invariants

### 7.1 Every deposit

- Preview and broadcast use identical amounts, mark, and current state; broadcast mint equals preview.
- Depositor decreases and Router increases by exactly `amount0/amount1`; no approximate or fee-adjusted amount is accepted.
- Actual supply changes once by `actualMint`; synthetic benchmark supply changes once by `syntheticMint`.
- Inception has zero pre-supply, positive two-token funding, identical actual/passive opening baskets, equal opening actual/synthetic supplies, and a domain-bound inception hash.
- Later issuance uses pre-flow total NAV and total supply, not a floored NAV/share denominator.
- Per-flow remainders satisfy the full-precision quotient/remainder equations and accumulate only from deposits.
- A fresh generation resets active remainders and basket state while historical inception and retirement records remain readable.
- Comparator unavailability blocks both preview and deposit without token or supply mutation.

### 7.2 Every exit

For each token leg `j`, with pre-exit `B` and `T`:

```text
grossCash_j       = preExitFreeCash_j + collectedNonPositionClaim_j
netCash_j         = grossCash_j - namedObligation_j
positionExitPay_j = reductionPrincipal_j + positionFeePay_j
cashClaimPay_j    = floor(B * netCash_j / T)
payout_j          = positionExitPay_j + cashClaimPay_j
expectedResidual_j = (collectedFee_j - positionFeePay_j)
                   + (netCash_j - cashClaimPay_j)
donation_j        = routerResidual_j - expectedResidual_j
```

The evidence must prove:

- request nonce, epoch, supply, owner, initiator, recipient, support hash, inventory kind/hash, and positions equal the pre-transaction readbacks;
- operation digest and domain fields are recomputed, not copied from the receipt alone;
- for every K1/K5 leg, the complete same-pre-state and corresponding post-state raw reads, exact block tags, independent pinned arithmetic, raw event/core-take/token-delta cross-binding, actual tick chain, and positive two-token aggregate fee predicates in section 6.5; receipt and preflight fields are compared outputs, never oracle inputs;
- each position's pre-liquidity, burn, post-liquidity, principal reduction, attributable fee, collection delta, and fee entitlement reconcile to those independent raw-core computations, not merely to another production receipt field;
- recipient token deltas equal payout; obligation recipient deltas equal the named obligation exactly once;
- Router residuals equal actual token balances and update Vault cached cash exactly;
- full exit leaves zero residual position liquidity and zero supported Router cash; any omitted supported asset or late donation fails the transaction;
- `nextExitNonce` and `exitSupportVersion` increment exactly once, shares burn exactly once, and any operator allowance decreases exactly once if an operator lane is added;
- the Vault `DirectExit`, Router `DirectExitEvidence`, comparator events, token transfers, PoolManager logs, and receipt all refer to the same operation digest and transaction.

### 7.3 Comparator and residue evidence

- `EVALUATED` is distinct from `UNAVAILABLE_NOT_REQUESTED`; `transitionApplied` is recorded separately.
- Exact K0 partial transition preserves comparator availability despite actual/synthetic supply divergence.
- The quarantine vector leaves actual cash `56/81` but passive basket `57/82`, benchmark supply `128`, and deposit totals `188/121`; it must not “repair” the benchmark by copying actual cash.
- Withdrawal residue is quote/share arithmetic evidence, not a deposit remainder and not spendable token cash.
- Full retirement stores the pre-retirement comparator snapshot, attempted transition, evidence, operation digest, generation, inception hash, and exact-closure flag before active state is cleared.
- K1/K5 no-update exits emit the expected unavailable/not-requested evidence and never mutate the passive basket to an approximation.

### 7.4 Claims and obligations

- Support hash recomputation binds domain, chain, Vault, Router, PoolId, current version, and complete ordered descriptors.
- Claim source, token index, expected amount, and actual collected amount match exactly.
- Claim and obligation IDs become consumed exactly once and cannot be replayed in a later configuration.
- The obligation is paid in full as a named liability; it is not mistakenly pro-rated as a user payout.
- Later exits use empty support arrays after the Vault clears them and must not recollect the earlier claim or repay the obligation.
- Short, overpaying, wrong-token, reverting, and reentrant claim behaviors belong to negative tests and must be atomic.

### 7.5 Recovery and retirement

- After K1 partial exit, the residual center row is used by close/finalize/owner removal; canonical calldata is exactly `hook.removeCenterPosition(0,0)`.
- K5 owner removal uses all five residual rows and current liquidity in exactly `router.removeFiveRangeAllocation(epoch,residualRows,0,0)`; omitted, reordered, stale, or original-liquidity rows are invalid.
- Both owner-removal minimum-output arguments are deliberately zero in the canonical local vector and are encoded explicitly in transaction calldata and replay inputs. Separate excessive-minimum rollback/retry controls remain mandatory; no production slippage bound is inferred.
- Owner removal changes actual Router cash but not the Vault cache; the pre-K0-sync readback must show that difference explicitly.
- K0 sync uses actual Router residuals and no positions. It synchronizes cash but does not clear comparator quarantine when no update was requested.
- Last-holder K0 full exit after owner removal pays all supported residual cash and permits a fresh generation.
- Historical generation records are never overwritten by re-inception.

## 8. Evidence schema

The evidence document should use `schema="ensemblelp.vault-demo.evidence.v1"`. The following shape is normative; additional raw fields may be retained, but required fields may not be omitted.

```json
{
  "schema": "ensemblelp.vault-demo.evidence.v1",
  "mode": "run|replay",
  "status": "success|failed",
  "scenario": {"id": "k0-k1-k5-sequential", "stageGraph": [], "currentStage": ""},
  "chain": {"chainId": 31337, "rpc": "loopback", "genesisBlockId": "", "finalBlockId": ""},
  "process": {"pid": 0, "processGroup": 0, "owned": true, "command": [], "stdout": "", "stderr": "", "cleanup": {}},
  "toolchain": {"forge": "", "anvil": "", "solc": "", "python": "", "foundryTomlSha256": ""},
  "sources": {"root": "", "files": {}, "dependencyLockSha256": "", "postRunHashesMatch": false},
  "artifactBundle": {"directory": "", "names": [], "artifactHashes": {}, "complete": false},
  "artifacts": {},
  "deployments": [],
  "libraries": [],
  "libraryEdges": [],
  "runtimes": [],
  "accounts": {},
  "stages": [],
  "transactions": [],
  "receipts": [],
  "logs": [],
  "readbacks": [],
  "blocks": [],
  "clockActions": [],
  "operationGas": [],
  "negativeResults": [],
  "summary": {},
  "limitations": []
}
```

Required record semantics:

- **Stage:** `id`, dependencies, operation names, input vector hash, transaction IDs, readback IDs (including every raw-core pre/post read), expected/post state, and failure reason if any.
- **Transaction:** exact raw JSON-RPC request and raw transaction, sender, recipient, nonce, value, gas, selector, full calldata/create input, decoded arguments, transaction hash, block ID/hash, expected status, and receipt ID. Reverting transactions retain the same authentication fields and require status 0.
- **Receipt:** complete raw receipt without dropped fields, including transaction hash/index, `blockHash`/number, status, gas used, cumulative gas, effective gas price, logs bloom, contract address where relevant, type, and the complete ordered raw log set linked to log records.
- **Log:** raw address/topics/data, transaction/log index, block number/hash, ABI artifact hash, decoded event name/arguments, expected emitter, and canonical re-encoding check. Unknown, extra, or silently skipped logs fail verification. Decoded annotations are derived views, never raw evidence substitutes.
- **Readback:** method, exact call/request, exact block tag and cross-bound block hash, raw result/error, ABI artifact, decoded value, expected value or independent predicate, and linked stage/leg. Every historical raw read is retained, including all section-6.5 reads and every runtime read. Simulations such as exit preflight are labelled `eth_call`, not transactions or oracle inputs.
- **Block:** complete raw block, hash, parent hash, number, timestamp, and complete ordered contained transaction hash list. Include genesis and **every** sequential block through the final block, including transaction, clock-action, and empty blocks; a selected-block-only chain is insufficient.
- **Artifact/deployment/runtime:** the exact 16-name bundle and all creation, link, immutable-reference, raw runtime, length/hash/count, named library stage/receipt, and final-block data in sections 4.2–4.3.
- **Operation gas:** semantic label, test identity, source/artifact hash, operation, `gasleft` before/after, computed operation gas, raw log path/hash, and normal-vs-gas-report mode.
- **Replay report:** original/fresh evidence hashes, exact raw transaction/receipt/readback/runtime/genesis/block comparison counts computed by traversal, semantic comparison result, rejection phase if failed, external-RPC false assertion, and owned-process cleanup. Paths/PIDs/wall-clock metadata are excluded only from deterministic comparison, not from cleanup validation.
- **Summary:** counts computed by traversing the actual arrays/graph. The verifier recomputes them and rejects stale or hand-written totals.

The evidence file's SHA-256 may be recorded in a separate receipt/manifest. A self-hash field inside the same JSON is not required and must not create a circular integrity claim.

## 9. Shared validation, offline verification, and fresh replay

### 9.1 One complete validator/preflight; `verify` is offline only

There is exactly one complete evidence-validation routine, `validate_preflight`, with one set of rules. `verify` calls it with RPC and process startup disabled. `replay` calls the same routine, on the same input bytes and captured artifact bundle, before creating an owned process; it must not use a weaker loader or a replay-only subset. The routine must:

1. Validate schema, canonical integer/hex forms, unique IDs, exact 16-name artifact/runtime and six-name library sets, and all graph references; missing, extra, duplicate, or unknown records fail.
2. Read the pinned local source/artifact tree and captured artifact bundle using filesystem access only, re-hash every source and artifact, and compare captured pre/post hashes. Replay uses a scratch copy of the captured immutable artifact bundle so both entrypoints authenticate identical inputs.
3. Recompute every creation input, constructor encoding, CREATE2 prediction, library link, named runtime, declared immutable mask/value, address/code/length/hash/link count, and named library transaction/receipt/stage binding under sections 4.2–4.3.
4. Recompute selectors, full calldata, operation/support/inception/inventory hashes, event topics/decodings, and canonical raw-log re-encoding. Match every transaction hash to exactly one raw transaction, complete raw receipt, containing raw block, and complete ordered raw log set; check transaction membership/index, receipt `blockHash`, sequential block numbers, parent links, timestamps, and transaction lists.
5. Re-decode and independently check **every** historical raw readback request/result/error and exact block tag. Recompute all deposit, exit, comparator, claim/obligation, recovery, retirement, and fresh-generation invariants from raw pre/post readbacks.
6. For every K1/K5 leg, independently perform section 6.5's raw StateLibrary read validation, pinned SqrtPriceMath/fee-growth recomputation, tick-chain and positive-fee predicates, and raw Router/Vault event, core-take, token-delta, and post-state cross-binding before comparing receipt outputs.
7. Authenticate every runtime and linked library, including library-defined event emitter rules, and reject any raw/decoded disagreement even when the decoded annotations are mutually consistent.
8. Recompute summary counts and gas-label uniqueness; require process cleanup evidence and an explicit limitation list.

Offline verification proves internal and cryptographic consistency of the captured artifact and its sources. It does not prove that a chain is still running, authenticate an arbitrary uncrossreferenced chain hash, or establish that the transactions can happen again. A document that passes only this routine is not finally accepted until fresh replay also passes.

### 9.2 `replay`: complete fresh execution and raw authentication

Replay validates the original input first, rebuilds from the hashed accepted sources and captured artifacts, starts a different new owned Anvil, derives requests from new live readbacks, and executes the complete stage graph again. It writes separate fresh evidence and runs the same `validate_preflight` on that fresh evidence. It then compares original and fresh evidence at both raw and semantic levels. Normalization may canonicalize JSON key order and numeric/hex representation only; it must not drop `blockHash`, logs, readbacks, runtime bytes, block fields, or any other authenticated field.

The fresh replay comparator must require exact cardinality, identity, order, and equality for all of the following:

1. **Transactions and receipts:** every original raw transaction hash equals the fresh hash for the same stage/operation, and every complete normalized raw receipt equals the fresh receipt, explicitly including `transactionHash`, `transactionIndex`, `blockNumber`, **`blockHash`**, sender/recipient, `contractAddress`, status, all gas/price fields, logs bloom, type, and the **complete ordered raw logs** with raw address/topics/data and log indices. Raw transactions and calldata/create input are also compared. Missing, extra, reordered, or substituted receipts/logs fail.
2. **Every historical raw readback:** for every recorded read, compare exact method, target, calldata/request parameters, exact block tag and cross-bound block hash, and raw result/error, not only a decoded value or selected subset. This includes every section-6.5 pre/post read, simulations, deployment/final runtime reads, and negative/empty-state reads.
3. **Runtimes and library graph:** compare the exact 16 names, deployment/final addresses, complete raw runtime code, lengths/hashes, explicit library addresses and links, immutable declarations/values, creation identities, and named deployment receipts. Fresh runtime reconstruction is repeated independently rather than trusting recorded match flags.
4. **Genesis and every block:** compare the complete normalized genesis block and every sequential replayed block through final, explicitly including each block's **hash, parent hash, number, timestamp, and complete ordered transaction list**, plus the raw block binding of every transaction/receipt/readback. A missing empty block or changed timestamp fails.
5. **Semantic projection:** retain comparison of stages, exact inputs, decoded events, state transitions, accounting equations, library graph, and outcomes. This projection is additive and can never replace the raw comparisons above.

Only PIDs, process groups, log/evidence paths, wall-clock metadata, and evidence-file hashes are excluded from deterministic equality; their validity and cleanup are checked separately. Replay must not use old receipts as the expected accounting oracle: exact K0 constants come from the unchanged reviewed vector, while dynamic K1/K5 expectations are recomputed from the **fresh** chain's raw pre-state under section 6.5. Original raw receipts/readbacks are comparison targets for authentication, not arithmetic inputs. Any raw or semantic difference fails, and the replay report identifies the first exact differing path and whether rejection occurred before or after owned-chain execution. Final demo acceptance requires fresh replay success followed by successful offline verification of both original and fresh evidence files.

### 9.3 Rejection phases and unchanged control

Every mutation regression records one of two replay phases: `PRE_OWNED_CHAIN` when the shared validator rejects before Anvil creation, or `POST_OWNED_CHAIN` when a chain-coherent mutant passes internal preflight but fails fresh raw authentication. Post-owned-chain rejection still requires full owned-process cleanup and a failed replay report. Every offline-detectable mutation must fail both `verify` and `replay` in shared preflight. A deliberately chain-coherent raw-plus-decoded mutation used to prove post-chain authentication may pass offline **internal consistency only**, but it is not authenticated or accepted and must fail `replay`; such a control is additional to, never a substitute for, the both-entrypoint fail-closed mutations in section 10.3. The unchanged byte-for-byte benign control must pass `verify` and complete a fresh `replay` with every raw comparison green.

## 10. Negative and mutation plan

### 10.1 Canonical onchain negative

`S10` and `S20` send actual reverting deposit transactions. Each requires a transaction hash, status-0 receipt, decoded `ComparatorUnavailable` from a same-calldata `eth_call`, no successful Vault log, and unchanged supply, cash, basket, remainders, and token balances.

### 10.2 Separate fresh-chain negative lanes

These must not perturb the canonical vector:

- stale/future/zero/incompatible marks and `minShares` rejection;
- wrong nonce, supply, epoch, support hash, inventory hash, position order/omission, and min-out;
- unauthorized support configuration, owner removal, direct library call, forged callback, and wrong Vault/Router identity;
- short, overpaying, wrong-token, reverting, and reentrant claims;
- uncovered obligations and replayed claim/obligation IDs;
- late donation on full exit, followed by a valid recovery path;
- unrecorded Router cash on deposit and zero-supply uncleared re-inception.

Each negative records pre-state, exact calldata, revert selector/reason, receipt or simulation identity as applicable, and proof of no partial mutation.

### 10.3 Evidence mutations against both real public entrypoints

The mutation suite runs the actual document loader/`validate_preflight` through the public `verify` command and the public `replay` command, using a scratch copy of the exact captured artifact bundle. It never tests only a pure helper. Except for the explicitly labelled chain-coherent post-chain authentication control in section 9.3, every applicable mutation below must make **both** `verify` and `replay` fail for the intended reason, with replay rejection before owned-chain creation. Restoring the exact original evidence and artifact bytes must make `verify` pass and a fresh `replay` succeed. The unchanged benign control is mandatory in every mutation run.

At minimum, independently mutate:

- **Raw transaction/receipt identity:** transaction hash, raw transaction bytes, sender, recipient, nonce, selector, calldata, value, and status; receipt status, gas, contract address, logs bloom, block number, and `blockHash`. Include a coordinated raw-receipt plus decoded-annotation change; internal agreement between those views is not sufficient.
- **Raw logs:** emitter, topic, data, index, ordering, duplication, omission, and decoded argument. Include one coordinated raw-log plus decoded-event mutation and one chain-coherent raw-plus-decoded control whose rejection must be post-owned-chain under section 9.3.
- **Every historical readback:** block tag/hash, exact request, raw result/error, decoded value, and expected value. Include every section-6.5 pre/post read, and coordinate raw-plus-decoded changes to prove that the independent oracle and fresh replay do not trust annotations.
- **Genesis and every block:** genesis hash/parent/number/timestamp/transaction list; each recorded block's hash, parent, number, timestamp, and ordered transaction list; missing empty blocks and receipt/readback block bindings.
- **Exact name sets and complete runtime payloads:** remove, duplicate, rename, or add an artifact/runtime/library name. Preserve a runtime name while swapping the **complete same-name runtime payload**—address, deployment/final code, lengths, hashes, link/immutable counts and values, block numbers, and match flags—with another named runtime. Cover at least EvidenceLib/Execution, Legacy/FiveRange, Router/Vault, and Vault/each new fixture; generalize the control to all 16 names.
- **Library address and stage identity:** swap two library addresses; swap their transaction hashes, receipts, or named `S01` stages; coordinate address/stage/transaction swaps with consumer link annotations. Repeat for every one of the six libraries, including ComparatorMath and Legacy's FiveRange dependency. Wrong links and auto-deployed side-effect receipts fail.
- **Removed library evidence:** for each library in turn, remove its library record, named stage, deployment transaction, receipt, same-named runtime, or a consumer link resolution, including coordinated removal of more than one of those records. A name remaining in a dictionary is not deployment proof.
- **Falsified creation identity:** for Router, Vault, Hook, Scoring, Legacy, and both new fixtures, substitute another deployment transaction/hash/receipt address, alter exact creation input or constructor arguments, change creation/link hashes or counts, and honestly recompute the mutant artifact hash where applicable. Include coordinated metadata/name changes; the captured artifact and raw transaction must still reject the relabeling.
- **Artifact, source, ABI, and CREATE2 binding:** artifact hash, ABI hash, source hash, creation/deployed bytecode hash, link offset, CREATE2 salt, factory input/init-code hash, predicted Hook address, and permission bits.
- **Immutable identity:** alter an immutable-reference AST ID/start/length, add an undeclared mask span, remove a declared span, change a byte outside a declared mask, change a raw byte inside a declared mask, change its recorded value/hash, or make deployment/final immutable values differ. Include coordinated runtime-code/hash/immutable-value mutations. Only declared spans may be masked, and replay compares complete raw runtime bytes.
- **Independent K1/K5 oracle inputs and outputs:** pre-state `sqrtPriceX96`, liquidity, either `feeGrowthInside*LastX128`, either `getFeeGrowthInside` token result, exact pre/post block tag, post liquidity/last-growth, ordered `ModifyLiquidity` identity/delta, core-take transfer, and token delta. Separately poison every receipt leg/aggregate output while leaving raw oracle inputs unchanged, and require rejection rather than circular acceptance. Freeze/repeat a tick, reverse the required tick direction, break swap1-to-swap2 chaining, cross an allocated boundary, or zero either aggregate attributable/collected fee leg.
- **Vault and generation state:** generation, inception hash, supply, cash, passive basket, benchmark shares, either remainder total, comparator status, transition flag, and closure flag.
- **Support and operation binding:** claim amount, obligation recipient/amount, consumed ID, support version/hash, residual row/order/liquidity, explicit owner-removal min-out calldata, and operation digest.
- **Runner metadata:** gas label/mode, stage dependency, summary count, process ownership, cleanup result, replay comparison count, and rejection phase.

The test report lists each mutation's exact JSON path(s), expected validator/comparator reason, `verify` outcome, `replay` outcome, and `PRE_OWNED_CHAIN`/`POST_OWNED_CHAIN` phase. No coordinated raw+decoded, same-name payload, library-stage, creation-identity, or immutable mutation is considered covered by a single-field test elsewhere.

## 11. Operation gas labels

Two different measurements must remain separate:

1. **Transaction gas:** `receipt.gasUsed`, captured for every canonical transaction and labelled by stage/operation. This includes transaction and fixture overhead and is not called product operation gas.
2. **Operation gas:** `gasleft()` immediately before/after the actual external `vault.deposit` or `vault.exit` call in Forge integration tests. Labels must identify at least inception, later non-divisible deposit, K0 exact partial, K0 quarantine, K0 full, K1 partial/full or recovery, K5 partial/full or recovery, claims/obligations, and owner-removal/K0 sync where implemented.

Normal test output and `--gas-report` output are separate artifacts. The parser derives labels from actual output, requires nonempty unique semantic labels, and never treats a historical label count as the target. No gas number is extrapolated to a target chain.

## 12. Startup, failure, and cleanup

- Preflight must refuse a non-loopback endpoint, unexpected chain ID, missing pinned tool, source change during execution, or an already occupied demo port. It must not kill an unrelated listener.
- Launch Anvil in its own process group; record PID, process group, exact command, stdout/stderr, readiness response, and genesis.
- All clock changes are explicit `clockActions` with before/after blocks. No hidden wall-clock-dependent deadline is allowed.
- On success, expected revert, exception, timeout, signal, or verification failure, terminate only the owned process group, wait for exit, and verify the listener is gone.
- Preserve partial evidence with `status="failed"`, current stage, raw error, and cleanup result. A failed run cannot be labelled a valid demo merely because cleanup succeeded.
- Replay uses a separately owned process and evidence path. Shared-preflight rejection must occur before process creation where the mutation is offline-detectable; any post-owned-chain comparison rejection still terminates and reaps that process. Neither run modifies the approved core-demo evidence.

## 13. Test and acceptance plan

After a fresh independent design re-review explicitly accepts this repaired document, and without changing the accepted HOOK-5B production snapshot, implementation should proceed test-first:

1. **Schema/graph RED:** malformed references, wrong exact name sets, unknown logs, missing runtime/link/immutable data, falsified creation identity, and stale counts fail before a runner exists.
2. **Accounting RED:** the unchanged exact K0 vector and independent raw-core dynamic K1/K5 oracle fail against incomplete evidence, then pass only with real same-block pre/post state, actual tick chains, and nonzero two-token fees.
3. **Process RED:** occupied-port refusal, preflight rejection without process creation, post-chain rejection cleanup, timeout, signal, and failed-stage cleanup prove no orphaned Anvil.
4. **Focused production tests:** rerun the accepted HOOK-5A/5B integration suites and any new demo gas tests without changing prior test identities or production bytes.
5. **Canonical run:** execute every stage in section 5 and verify offline through the complete shared validator.
6. **Mutation suite:** every applicable section-10 mutation is rejected through both real public entrypoints with its pre/post-owned-chain phase recorded; the chain-coherent raw+decoded control fails fresh authentication, and the unchanged benign control passes both entrypoints. Every separate onchain negative is atomic.
7. **Fresh replay:** execute the full graph on a new owned Anvil, compare every original raw transaction hash, normalized receipt including `blockHash` and ordered raw logs, every historical raw readback, all named runtimes, genesis, and every block's hash/parent/number/timestamp/transaction list; retain semantic comparison and offline-verify both evidence files.
8. **Source binding:** re-hash all existing core-demo sources/evidence and the accepted HOOK-5B snapshot and show that the integrated demo did not edit or rebrand them.

Final acceptance requires actual logs and evidence for those steps. A design review, a successful build, a partial K0-only run, or a green Python unit suite alone is not integrated-demo acceptance.

## 14. Explicit scope bounds and unresolved dependencies

- **Blocking:** HOOK-5B is accepted only within `verification/HOOK-5B-ACCEPTANCE.md`'s local scope and must remain byte-identical. This repaired integrated-demo design still requires fresh independent design re-review before implementation; integrated execution evidence and final independent demo acceptance do not yet exist.
- **Artifact resolution:** the exact 16 deployed-artifact/runtime names and six library names are fixed by this design. Actual built link offsets, immutable-reference spans/values, runtime hashes, creation inputs, and final graph counts must be generated and authenticated later from captured artifacts; no historical hash or count is invented here.
- **Canonical scope:** same-decimal two-token fixtures, non-crossed K1/K5 swaps, exact K0 comparator transition, no-update K1/K5 comparator behavior, local claims, and owner-removal recovery. Crossed-tick K5, mixed 6/18 decimals, adversarial token modes, operator-initiated exits, and the complete fuzz matrix remain separate accepted-test concerns, not canonical demo claims.
- **Active exact comparator:** a deterministic production K1/K5 exact-proportional vector is not claimed. Adding one requires a separately reviewed vector using the production Vault, not a comparator test subclass or storage cheatcode.
- **Claims:** only explicitly named, exactly collectible local fixture claims and named obligations are demonstrated. Unsupported or unattributable claims remain fail-closed.
- **Valuation:** owner marks demonstrate input validation and accounting mechanics only. No oracle authenticity, market price, NAV truth, HWM, fee policy, or economic conclusion is established.
- **Gas and deployment:** local operation and receipt gas are diagnostics only. No testnet, target-chain, deployment, credential, publication, or submission action is included.
