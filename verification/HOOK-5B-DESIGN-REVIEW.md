# HOOK-5B Independent Exit Architecture Design Review

## Verdict: FAIL — do not start implementation from the current design

The direct-core execution and authorization pattern is generally implementable, but the design does not close the HOOK-5A comparator/inventory lifecycle. In particular, a successful full technical exit can permanently prevent every later deposit, and a partial exit can leave a stale passive benchmark that the current deposit path would continue to use. The production position-count test envelope is also internally inconsistent.

This is a design review only. It is not production approval, user-funds availability approval, deployment approval, or economic/security approval. Preflight and local-demo evidence was treated as supporting evidence only.

## Reviewed basis

- `verification/HOOK-5B-DESIGN.md`
- `docs/CONTRACTS.md` §7.1–7.2, `MATH.md` §6.1–6.5, `PRD.md` §3.2/§4/§6, and `PLAN.md` §6
- Current HOOK-5A `EnsembleVault.sol`, `VaultTypes.sol`, `Inventory.sol`, and `ReturnAccounting.sol`
- Current `EnsembleRouter.sol`, `EnsembleHook.sol`, `EnsembleTypes.sol`, `AllocationExecutionTypes.sol`, and `DirectPositionRegistry.sol`
- HOOK-5 preflight receipt/specification/quality reviews and `ExitPreflightRouter.sol`
- `verification/HOOK-5A-SPEC-REVIEW.md`, especially its mandatory post-owner-removal synchronization residual

No production source, test, design document, dependency, Git state, network state, or deployment was changed. This report is the only written artifact.

## Critical findings

### F1. Full exit can permanently brick re-inception; partial exit can leave a stale live benchmark

**Evidence.**

- `VaultExitRequest.updateComparator` is optional (`HOOK-5B-DESIGN.md:361`), and the only comparator transition is performed when the caller requests it (`459`). There is no unconditional benchmark lifecycle transition in the technical success path (`458–460`, `527`, `541–548`).
- Current HOOK-5A zero-supply deposit requires `passiveBasket0 == 0`, `passiveBasket1 == 0`, and `benchmarkShares == 0` (`EnsembleVault.sol:133–141`; `Inventory.sol:29–41`). Those fields are not the Router cash cache and are not cleared by the proposed technical full-exit postconditions.
- Current later deposits always value the stored passive basket and stored synthetic supply (`EnsembleVault.sol:142–157`; `ReturnAccounting.sol:76–109`). The design does not specify a deposit gate when comparator state becomes unavailable.

**Reachable failures.**

1. A last shareholder exits with `updateComparator=false`. Router cash, current positions, actual shares, and cached cash can all correctly reach zero, but the HOOK-5A passive basket and synthetic benchmark supply remain nonzero. Every later preview/deposit reverts `Inventory.NonemptyInventory`. No further exit can repair this because `T=0` and exit requires `0<B<=T`. Re-inception is therefore permanently blocked.
2. A partial exit with `updateComparator=false` leaves the old passive basket and synthetic supply untouched even though actual shares and assets changed. After inventory removal/reset and cash synchronization, the current later-deposit path can mint synthetic shares against that stale, non-flow-matched benchmark unless HOOK-5B adds a new gate that the design has not specified.
3. The same stale-state question arises when the isolated comparator call reverts or returns false. “Sticky unavailable” is named, but its effect on later deposits is not defined. Technical exit must remain available; silently continuing comparator-dependent deposits is not a valid alternative.
4. The design itself leaves actual withdrawal-remainder semantics unresolved (`HOOK-5B-DESIGN.md:627`, `732`). An implementation-ready design cannot delegate that choice to a future specification review.

**Required design changes.**

- Define a comparator lifecycle transition on **every** exit, independently of whether a valid mark was supplied and independently of technical payout success:
  - a successful exact comparator transition may keep the current inception available;
  - no requested update, invalid mark, arithmetic failure, false return, or unrepresentable flow must make the current inception's comparator unavailable without reverting the technical exit;
  - later deposits in that inception must either be explicitly blocked while unavailable or follow a separately specified, reviewed accounting rule. The current silent reuse of stale benchmark state is prohibited.
- On **every** full actual exit, clear or quarantine the active `passiveBasket0`, `passiveBasket1`, `benchmarkShares`, and associated active comparator state regardless of `updateComparator` or mark validity, while preserving whatever historical evidence the design requires. The next zero-supply deposit must be able to start a fresh generation/inception. Add this to the full-exit postconditions and storage table.
- Resolve the actual withdrawal-remainder rule in the binding specification before implementing comparator withdrawal updates. Alternatively, explicitly defer comparator withdrawal updates: mark the current comparator unavailable on every withdrawal and use the unconditional full-exit reset above. Do not leave this as an implementation-time choice.
- Add real integration tests for:
  - full exit with `updateComparator=false`, followed by reset and successful fresh-inception deposit;
  - full exit with invalid/stale marks and comparator revert, followed by successful fresh inception;
  - partial exit without comparator update, proving later same-inception deposit cannot use stale benchmark state;
  - partial exit with forced comparator failure, proving technical settlement succeeds and the specified later-deposit gate holds;
  - valid partial comparator transition followed by owner removal/reset and a later deposit with exact actual and synthetic issuance;
  - exact full comparator closure and the nonzero-remainder/nonzero-basket closure-failure controls.

## Important findings

### F2. The mandatory owner-removal cash synchronization path is not established

The design correctly makes actual Router balances authoritative (`HOOK-5B-DESIGN.md:65–67`), but it updates the Vault cash cache only on an exit (`458`, `544`). Legacy removal and center increase/reduce do not synchronize it. Current `Inventory.requireCashOnly` requires exact equality between cached and actual cash (`Inventory.sol:22–24`), and the HOOK-5A specification review explicitly left an authorized owner-removal/exit synchronization path as a mandatory HOOK-5B residual (`HOOK-5A-SPEC-REVIEW.md:14`, `89–106`, `149`).

Consequently, after owner removal and reset, an ordinary later deposit still reverts until a shareholder successfully performs another exit. An exit-mediated recovery is technically possible with `K=0`, but the design neither explicitly selects that recovery contract nor tests it. If immediate post-removal deposits are intended, the design does not provide them.

**Required design changes: select one exact policy.**

- **Direct synchronization:** specify an authenticated Router/Hook-to-Vault accounting callback after every owner removal and center increase/reduce, including exact actual-cash readback, failure atomicity, comparator treatment, and reentrancy behavior; or
- **Exit-mediated synchronization:** explicitly state that deposits remain blocked until a successful post-removal `K=0` exit refreshes the cache, and specify how remaining holders or the last holder can perform that recovery with stale cached cash and no live inventory.

In either case, add center and five-range integration sequences covering partial exit → owner removal/increase/reduce → reset → later deposit, plus full owner removal without a prior partial exit. Assert actual cash, cached cash, passive basket, synthetic supply, actual mint, synthetic mint, and fresh/reused generation exactly. A test that stops at reset/reopen does not close the HOOK-5A residual.

### F3. The production `K` envelope and required test/gas matrix contradict each other

The selected production envelope is only cash-only `K=0`, center `K=1`, and fixed five-range `K=5` (`HOOK-5B-DESIGN.md:24`, `399–403`). `ExitInventoryKind` has no arbitrary-`K` kind, and five-range validation requires exactly five rows. Nevertheless:

- `test_k0ThroughK5PartialAndFullAccounting` requires defensive `K=2..4` execution fixtures (`641`);
- the production gas matrix requires `K=0..5` partial and full (`717`).

There is no specified authoritative inventory kind or hash rule under which production `K=2`, `K=3`, or `K=4` can execute. These tests cannot be implemented as written without weakening inventory validation or inventing a new position-set class.

**Required design changes.**

- Restrict production execution and production gas requirements to `K=0`, `K=1`, and `K=5`; retain preflight `K=2..4` only as explicitly test-only primitive evidence, or propose a separately reviewed general-`K` inventory architecture.
- Clarify that a zero-liquidity center row is not a live `CENTER` inventory and that post-removal/post-full-exit cash uses `NONE` with an empty row array and zero current hash. Define the center current hash for the zero-liquidity case rather than only “when liquidity is nonzero” (`400`).

## Test-matrix correction

### F4. Regression requirements omit accepted HOOK-5A and Python coverage

`HOOK-5B-DESIGN.md:682–683` requires only the preflight's 165 Forge identities and 18 Python fixture tests. Current accepted HOOK-5A evidence is **188 Forge identities** and **77 full Python discovery tests** (`HOOK-5A-IMPLEMENTATION.md:106–117`; `HOOK-5A-SPEC-REVIEW.md:127–135`). The 165/18 preflight sets are subsets, not the current complete regression baseline.

**Required design change:** require all current accepted 188 Forge identities plus every new HOOK-5B identity, with no skips/duplicates, and the full current 77-test Python discovery suite, including the 18 math-fixture tests. Update completion gate 14.3 accordingly.

## Architecture checks that are sound at design level

These points do not cure the findings above, but they should be preserved in the revision:

- **External self-call and delegatecall:** the proposed outer manager callback → `this.executeDirectExit` → linked-library `DELEGATECALL` is a valid Solidity call pattern. The external self-call makes `msg.sender == address(this) == Router`; the delegatecall preserves that sender and Router storage context, while PoolManager still sees Router as the direct position owner. Keeping authorization out of the library's `msg.sender` logic is correct.
- **Pending digest timing:** retaining the digest through library execution and Router/Hook commit, then deleting it only after self-call success, is correct. A later PoolManager nonzero-delta failure reverts the callback and all commits; deletion before PoolManager's final internal settlement check does not create a persistent half-success.
- **Inventory evidence:** separating original application evidence from mutable current five-range residuals is coherent. Canonical zero rows must remain in hashes while empty-position core pokes are skipped. Legacy removal from current residual rows is compatible with reset's live-inventory guard.
- **Residual accounting:** the dust no-burn branch, per-position fee floor, separate reduction principal, actual pre-exit cash snapshot, one core take, partial donation treatment, and full supported-token residual check are internally consistent with CONTRACTS §7.1 and the preflight.
- **Support consumption:** persistent consumed IDs, versioned support hashes, success-only consumption, and bounded descriptors address owner clear/re-add replay.
- **Share/operator/nonce boundary:** Vault-derived `B/T`, actual initiator, owner/operator allowance authentication, expected supply, and success-incremented per-owner nonce are sufficient for the selected no-signature model when implemented as specified.
- **Comparator failure isolation:** an only-self external comparator subcall in `try/catch` is a valid way to prevent ordinary comparator reverts from rolling back technical settlement. F1 concerns the missing lifecycle/deposit semantics around that isolation, not the `try/catch` mechanism.
- **Runtime size:** the 596-byte Hook and 3,460-byte Router margins are correctly treated as hard compile gates, not assumed capacity. No size fit is approved by this review; no authorization or residual check may be removed to fit.

## Re-review entry conditions

A revised design can be reconsidered for **design PASS** only after F1–F3 are resolved explicitly and F4's regression matrix is corrected. The revision must name the exact storage transitions and deposit behavior, not merely add tests around an unspecified policy. Design PASS, if later issued, will still not be production approval.
