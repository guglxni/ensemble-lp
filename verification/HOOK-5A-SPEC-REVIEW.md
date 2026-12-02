# HOOK-5A Independent Vault Accounting Specification Review

## Verdict: PASS — exact HOOK-5A scope only

The reviewed bytes implement the specified custom two-token accounting-share vault for **IDLE-only, recorded-cash-only deposits**. No reachable specification violation was reproduced or derived in that admitted envelope. Unsupported inventory, valuation, phase, transfer, rounding, and re-inception states fail closed without share or inventory mutation.

**Production exit: NOT_IMPLEMENTED.** This PASS is not production exit, deployment, user-funds availability, economic-security, outperformance, publication, submission, or submission-eligibility approval. It is a specification review, not a production quality/security review.

## Findings and residual severity

- **CRITICAL:** none.
- **IMPORTANT:** none.
- **Current HOOK-5A specification failures:** none.
- **Scoped residual — HOOK-5B availability blocker, not a current HOOK-5A accounting defect:** real owner allocation/removal changes Router cash without synchronizing `Inventory.State.cash0/cash1`. A later IDLE deposit can therefore become unavailable. The current exact-balance gate rejects that unsupported state before token, share, basket, benchmark-supply, remainder, generation, or inception mutation; it does not mint against stale cash. HOOK-5B must add an authorized, synchronized owner-removal/exit accounting path before such later deposits can be supported.

## Frozen review surface and integrity

Reviewed the exact `verification/HOOK-5A-REVIEW-MANIFEST.json`, whose SHA-256 is:

```text
fc744a5c5dbc82c221e319fbb8fa8420085d42c1598076e6df633c824f0484c9
```

- Recomputed all **15/15 manifest file hashes before review** and again after probe removal/final verification: exact matches, zero missing or changed files.
- Recomputed all **14/14 HOOK-5 preflight manifest hashes** and **26/26 accepted HOOK-4C2 manifest hashes** after final verification: exact matches. This includes the accepted production sources, tests, configuration, dependency lock, and binding review artifacts.
- Binding requirements read: PRD §3.2 and §6, MATH §6.1–6.4, PLAN §6, the four new production files, three new test files, both preflight reviews, and the HOOK-5A implementation receipt.
- No production edit, root Git operation, network/RPC call, deployment, credential use, publication, or submission action occurred. Unrelated workspace drift was not used as review evidence.
- The independent probe source and generated probe artifact were deleted. This report is the only retained repository addition from this review.

## 1. Custom shares and exact two-token transfer boundary — PASS

`EnsembleVault` inherits Solmate `ERC20`, not ERC-4626 (`EnsembleVault.sol:27,73-75`). Its deposit API accepts both token amounts; no `asset()` or `totalAssets()` single-underlying API exists. The retained integration test confirms both selectors revert (`TwoAssetDeposit.t.sol:201-209`).

`_pullExact` transfers each declared amount directly from the depositor to the existing Router and independently requires exact post-transfer deltas for **both Router balances and both depositor balances** (`EnsembleVault.sol:219-232`). Underpayment, fee-on-transfer-style short credit, false return values, and depositor-side mismatches therefore revert the whole transaction. The `nonReentrant` modifier covers the complete preview/pull/accounting/mint path (`104-109,162-217`). The retained underpaying-token test and the independent guaranteed-second-leg reentrancy probe confirmed atomic rollback and valid benign retry.

## 2. IDLE-only and cash-only admission — PASS

Both preview and deposit use `_previewDeposit`, which requires:

1. real Hook phase `IDLE`;
2. no active current-epoch five-range allocation;
3. actual Router token balances exactly equal to recorded cash (`EnsembleVault.sol:125-139`).

The center-position path is also closed by the lifecycle invariant: center application leaves IDLE, and `resetEpoch` cannot restore IDLE while either the current center position or five-range allocation remains active (`EnsembleHook.sol:278-295`). Thus the absence of a separate center-position check in the Vault does not open an active-position deposit path.

This is deliberately narrower than the PRD's eventual IDLE-or-fully-FINALIZED entry policy and matches the exact HOOK-5A scope. FINALIZED, COMMIT, REVEAL, ACTIVE, CLOSING, active-position, donated, deflated, claim-bearing, and otherwise unreconciled states are unsupported rather than approximated.

## 3. Inception, positive funding, and fresh re-inception — PASS

At zero actual supply, the Vault requires zero actual Router cash and zero recorded cash, passive basket, and synthetic benchmark supply before inception (`EnsembleVault.sol:133-141`). `ReturnAccounting.inceptionDeposit` requires both token amounts to be positive, computes the common-quote opening value, and sets:

```text
S0 = openingQuote = actualMint = syntheticMint
actual opening NAV/share = openingQuote / S0 = 1 quote atom
benchmark opening NAV/share = openingQuote / S0 = 1 quote atom
```

See `ReturnAccounting.sol:54-74` and `44-52`. `Inventory.initialize` records the exact same two token-atomic amounts as actual cash and passive basket, sets benchmark supply to `S0`, resets per-generation remainder accumulators, increments generation, and installs the new inception hash (`Inventory.sol:26-42`). The Vault binds the inception record and event to that same evidence (`EnsembleVault.sol:169-187,235-260`).

A zero-supply state with any uncleared token/benchmark inventory rejects preview and deposit. Only a cleared state can re-incept, with a fresh generation and domain-bound hash. The production Vault exposes no withdraw, redeem, exit, or public burn path. Re-inception evidence uses an explicitly named test-only harness; it is not production exit evidence.

## 4. Marks and exact quoteAtomic orientation — PASS

`validateMark` enforces positive marks, token/mark/quote decimal bounds at most 36, nonzero source identity, nonzero observation time and max age, no future mark, staleness bounded by `block.timestamp - observedAt <= maxAge`, and exact equality with the Vault's immutable quote decimals (`ReturnAccounting.sol:23-33`; `EnsembleVault.sol:65-67,73-100,131`).

`quotePair` converts each token independently through the accepted `AllocationMath.quoteAtomic(amount, baseDecimals, quoteDecimals, markBaseInQuote, markDecimals)` and sums only common-quote atoms (`ReturnAccounting.sol:35-42`). The pinned implementation computes full-precision `x * mark * 10^quoteDecimals / (10^baseDecimals * 10^markDecimals)` with one final floor and checked overflow (`AllocationMath.sol:269-301`). Mixed 6/18-decimal integration evidence and independent decimal/freshness probes found no orientation, scale, or double-division error.

Marks remain supplied valuation evidence, not an authenticated oracle. That trust boundary is accurately disclosed and is not silently replaced by pool spot price.

## 5. Later actual and synthetic issuance — PASS

For a later deposit, `ReturnAccounting.laterDeposit` computes actual NAV from pre-flow actual cash and benchmark NAV from the pre-flow passive basket, using the same valid marks as the exact deposit flow (`ReturnAccounting.sol:76-109`). It then performs two independent calculations:

```text
actualNavPerShare = floor(actualNav / actualSupplyBefore)
benchmarkNavPerShare = floor(benchmarkNav / benchmarkSupplyBefore)
actualMint = floor(flowQuote / actualNavPerShare)
syntheticMint = floor(flowQuote / benchmarkNavPerShare)
actualRemainder = flowQuote - actualMint * actualNavPerShare
syntheticRemainder = flowQuote - syntheticMint * benchmarkNavPerShare
```

Zero supply, NAV, per-share NAV, flow, or either mint rejects. `Inventory.recordLater` adds the exact token atoms once to actual cash and passive basket, adds `syntheticMint` once to benchmark supply, and accumulates both floor remainders (`Inventory.sol:44-54`). The Vault mints only `actualMint` once to the depositor (`EnsembleVault.sol:188-191`). There is no TWR-triggered second supply transition.

`minShares` is checked against `actualMint` in the common preview path before any transfer (`EnsembleVault.sol:159,167-168`). `rho()` is exactly zero; `highWaterMark()` returns `available=false` with an explicitly unavailable numeric sentinel; no fee, HWM, or crystallization mutation exists (`280-287`).

## 6. Integration boundary: reproduced drift, truthful fail-closed behavior

`Inventory.requireCashOnly` is an exact equality check, not an approximation (`Inventory.sol:22-24`). The only inventory mutation methods in HOOK-5A are inception and later deposit; owner allocation/removal does not synchronize recorded cash. This creates a reachable post-removal availability limitation.

An independent real pinned-PoolManager probe performed:

```text
3 token0 + 4 token1 inception
-> real center-position application
-> close/finalize
-> full owner removal
-> reset to IDLE
-> later preview/deposit attempt
```

Mint and burn rounding returned one fewer atom of each token. Actual Router balances became `2,999,999,999,999,999,999` and `3,999,999,999,999,999,999`, while HOOK-5A recorded cash remained `3e18` and `4e18`. Both preview and deposit reverted `Inventory.UnsupportedInventory`; actual supply remained exactly `7,000,000`, with no depositor or Router balance mutation from the rejected deposit.

This is **not a reachable accounting error in current HOOK-5A**: the unsupported state is blocked. If a completed removal happens to restore exactly the recorded vector, actual cash and recorded cash agree, no current position can remain after reset, and the passive basket still represents exact external flows rather than position performance.

It is nevertheless a mandatory **HOOK-5B residual**. A review-only synchronization control then used doubled marks and produced independent pre-flow values `actualNav=13,999,998`, `actualNavPerShare=1`, `benchmarkNav=14,000,000`, and `benchmarkNavPerShare=2`; the 4,000,000-quote flow minted 4,000,000 actual and 2,000,000 synthetic shares exactly once. This control demonstrates the required future accounting semantics; it is not a production synchronization or exit implementation.

## 7. Independent adversarial probes with benign controls

Five independent scratch tests passed:

1. **One-atom token1 donation desync:** preview and deposit rejected the extra atom without minting; reverting to the pre-donation snapshot allowed an exact 2,000,000-share benign deposit.
2. **Later rounding/minShares boundary:** with zero-decimal synthetic tokens, pre-flow NAV/share was 2 and flowQuote was 5. `minShares=3` rejected the 2-share mint without balance or inventory mutation; `minShares=2` succeeded with actual/synthetic mint 2, remainder 1 each, and both supplies exactly 202.
3. **Guaranteed reentrancy during the second transfer:** the token1 callback attempted a nested deposit after token0 had moved. The outer call reverted `ReentrantCall`, restoring both token balances and all vault state; disabling the attack allowed the identical deposit to succeed.
4. **Freshness and decimal boundaries:** `observedAt + maxAge` was accepted, one second later rejected `StaleMark`; wrong immutable quote decimals and `markDecimals=37` rejected; a valid control inception succeeded.
5. **Real owner-removal drift:** the full lifecycle and fail-closed behavior described above passed, followed by the explicitly review-only synchronized control and independent actual/synthetic issuance assertions.

Focused scratch result: **5 independent probes passed, 0 failed**. The file also inherited seven retained tests, giving 12 total Success results in that focused run; those inherited tests are not counted as independent probes.

```text
Scratch probe source SHA-256 before deletion:
01d1cd5f542989896ac6b572b41b37ff1a9460bd6dc94aeca5983f8b4a7397fd
Focused probe JSON SHA-256:
67639da51f17f7c3e4b9c1d413cf092071de3ebf4c25a5010ee3a2aee69c3ac6
```

## 8. Executed final verification

Commands ran separately from their indicated working directories:

- `protocol/`: `forge test -vvv --json --offline` — exit 0; **188 Success, 0 failed, 0 skipped, 188 unique identities**. Final JSON SHA-256: `3df4deb7feced1856bb69455b4a7a8cad638593c8397ac4d9f37275251691995`.
- Programmatic identity comparison — exact ordered match to the manifest; **165/165 prior identities preserved**, exactly **23/23 declared additions**, zero missing/unexpected identities, suite counts exact, and zero scratch-probe identities after removal.
- Repository root: `python3 -m unittest discover -s tools/tests -v` — exit 0; **77/77 passed**, `OK`.
- `protocol/`: `forge fmt --check` — exit 0, no output, rechecked after probe removal.
- `protocol/`: `forge build --sizes --force --offline` — exit 0; **99 files**, Solc **0.8.26**, successful forced compilation.

Runtime sizes exactly matched the manifest:

| Contract | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleEpochController | 11,351 | 13,225 |
| EnsembleHook | 23,980 | 596 |
| EnsembleRouter | 21,116 | 3,460 |
| EnsembleVault | 10,370 | 14,206 |
| FiveRangeAllocationExecution | 14,172 | 10,404 |

## Acceptance boundary

**PASS for the exact HOOK-5A custom two-token, IDLE-only, recorded-cash-only deposit slice.** The current implementation truthfully blocks unsupported post-allocation/removal cash states. HOOK-5B must synchronize those states through a separately reviewed authorized owner-removal/exit ledger before admitting them. No production exit, deployment, economic, security, publication, or submission approval is implied.
