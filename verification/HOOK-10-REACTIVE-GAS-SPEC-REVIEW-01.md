---
document: hook-10-reactive-gas-spec-review-01
date: 2026-12-03
reviewer: independent subagent
verdict: ACCEPT_WITH_FINDINGS
reviewed_commit: 192b5fa1e3f18aabf08d3c573481ef1bad297f54 (branch feat/reactive-lasna-testnet), compared with 210fdfb
---

# HOOK-10 Reactive callback gas change: independent specification review 01

## Verdict

**ACCEPT_WITH_FINDINGS. No blockers.**

- The change is what the owner decision allows: one constant in `IOmniReactiveMinimal.sol` (600000 to 2_500_000) plus spec and test text. The RC, the adapter, the types and the Hook interface are byte-identical to `210fdfb`.
- Every measurement in the design record that I could re-derive is true: the gas figures, the five failed deliveries, the 1,574,480 manual finalize, the 200,000 proxy reserve and the fee model.
- 2,500,000 is arithmetically justified. The 25% margin rule holds on the design's own sum (26.6%). My independent proxy-level probes put the real margin near 28-32% (rough, +/-3%).
- One major finding is a puzzle the design record does not disclose. The failed finalize deliveries consumed measurably less gas than the proxy forwards, so "the callback ran out of gas" is the best explanation but its exact mechanism is unexplained (finding 1). The simulation that fixes 1.75M as the threshold is only retained as a summary (finding 2).
- The rest are minor evidence-labelling, test-strength and stale-text findings. All have concrete fixes.
- Run 03 (the live callback-driven finalize) remains the real validation. Nothing here proves callback-driven finalization.

The one open scope question is in finding 9. The commit also changes funding reserves, adds a runtime gate and edits `ci.yml`, none of which the decision names. All are benign and none touches frozen contract behaviour.

I did not edit any source, test, spec or evidence file. I made no commit and sent no transaction. I touched no keystore, Keychain or `~/.ssh` path. The only write inside the repo is this file. Mutation copies and a clean-archive copy lived under `/tmp` and were deleted. A temporary `HOME` directory inside the workspace was also deleted. `git status --short` is empty after my work.

## Files reviewed (sha256)

```
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol            (identical at 210fdfb)
b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab  protocol/src/reactive/EnsembleReactiveAdapter.sol          (identical at 210fdfb)
1be1f338865a7ae4e371123912053fb788d38413713b3f8f1dfacd5e9d9bef67  protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol  (210fdfb: 17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed)
01bd38343e951f23bc770cbb3368c972ed97613402d2a8b47c65a53b2bd0f085  protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol (identical at 210fdfb)
362ebc68b6d8169b92529a6a34c9297f37545b6e690b790318a811b73dac64a6  protocol/src/reactive/types/ReactiveKeeperTypes.sol        (identical at 210fdfb)
c69ec05b99a0a9350d52441f659227ddb41b40d208e1b59dce4778179e3feba4  protocol/test/reactive/EnsembleEpochReactive.t.sol
156a3a6ee387c96fe35a31f3d9aa358151a8ec2915257f3f57dc24a7db46741a  protocol/test/reactive/ReactiveKeeperIntegration.t.sol
f475a1c0d391fa0732cc7b963cb97821a7bdecd6317fed495995c2c1710211d6  protocol/test/reactive/ReactiveKeeperFuzz.t.sol
64e7d94d195d6166644aaf6ce3c35ab11d3e9f5c870767b3fa102491d7ac6388  protocol/test/reactive/mocks/MockOmniSystem.sol
b38a2d2e331273ea4430df8bc86777ba993dc52c25c9abfd495446549bba21d5  tools/testnet_live/reactive_lane.py
c722d87ae1404d707b7f865cde75f5de56eee6bb4827a80216041b3150d4bd66  tools/testnet_live/test_reactive_lane.py
07d0f5f36bc42125fc8bdf200fd1427a2262230446387900aac1b1a160b192db  tools/testnet_live/report.py
3727793309ad8682e57ce19ed269328b98b3d765dc1caae1f08bd5e5c4b88bc6  tools/testnet_live/test_report.py
85b6484a1da593eec04dcdfbc2dfe3d2ca0a971af5321915f37cd2682d6a1161  tools/testnet_live/lane.py
bbf498fd5c7ece981b3a29c8ec54afbb47a1f4fc0f37d07e41576736dcb07507  tools/reactive/monitor.py
6d95a0f0f1e69e621b3d4963f52c861f4595ba88f7c1842b8c98f626c4d5d938  tools/reactive/report.py
d674761b941845be364e2a48facde64e077ad98466624404563454ab1754418d  tools/reactive/tests/test_live_mcp_compat.py
26e0111be69befed3578ab306b4f1c8a72fd1ee20dca682d05ea113f29b9bb3f  .github/workflows/ci.yml
02851b12d1f2c04cea2fc53003d0467f16fe0f9ad5f174d5f1e23552a0876791  docs/agents/REACTIVE-IMPLEMENTATION-02.md
76e739812260cb7048c5121ea146d5a2c9d4cb91bb3acb664e58368d318b1a06  docs/TESTNET.md
336f6ce22e812702c09ba30087eccbb353c22e197a040d6f1abfbf6b853c9981  tools/reactive/README.md
259b13b51afd5eaa8fcbd009dfe5c2656238a2d3807dfaca1367b98cfa565ad2  verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md
66e651e2ddbe0e3eff580a5efb5dbdfdaf18e1be512a502e32bed3f5f8e53e37  verification/HOOK-10-REACTIVE-USER-DECISION-2026-12-03-GAS.md
3db3bc18a9e28d8cb944bacc2ec68b35b1f19151526f378eb328f692b711f4b1  verification/HOOK-10-REACTIVE-USER-DECISION-2026-12-03.md
cc8893e3ce13b72e842c22241e57c70e85bb5f2088a671ac18df0f4f5475cdd9  verification/HOOK-10-REACTIVE-TESTNET-FINDING-02.md
10b8b63584a71ec601eddc6d151c9353a1d2058a50617d217fdd05e532ea3854  verification/HOOK-10-REACTIVE-FILTER-REVIEW-RESPONSE-01.md
686583e4773d312e5507587cca503fe7751816e426ea9501aac25cb2c2a78c5f  verification/reactive-gas-fix/RED-evidence.md
2621b591dfb4ec5654183981de622023923159dc0bf67c7f6a11610e0011a784  verification/reactive-gas-fix/green-results.md
4322b64986a51d508ec56c1e2810dc3293eab96259eae6a4d34a48d7a4e3ca5c  verification/reactive-gas-fix/ci_forge.sh
8950a34c3d7a9652bab1294527bc8e556eb70a4c0d5378935b4ad1414892d6e7  deployments/reactive/run-02/state.json
8854d761ef7bb3f511eb6a30678822975651d453680e2c6ef73ed9e40c9bfaed  deployments/reactive/run-02/summary.json
eae9f293f147bc5a60612bba527f9ef80b7fa015475ab5bbeded02d1e5bb2b49  deployments/reactive/run-02/diagnosis-finalize-gas-simulation.json
2439f86606ce68dd71b6a4d6a211ef6f226e474bec86cab79f37664b6f8c2e52  deployments/reactive/run-02/verify.json
3a9b3d2eba138d18ee9c938fea35edddec20c1a7bf33794310feff24eca8c8a6  research/reactive-keeper/sources/reactive-economy.txt
b9b19966fe190ac4f412f2f7b11530e3223428ee6a57e77931314180abdccf67  verification/reactive-mcp/lasna-testnet-03/20261203T065501Z_plan_rc_epoch-keeper-gas-2500000.json
c0440671d6855fd10fe5c166c8033c8b6975528aeaab0ed37052152f36feb7e2  verification/reactive-mcp/lasna-testnet-03/20261203T065508Z_search_docs_callback-gas-limit-bounds.json
93ed59c2441a84db50ffd04ba7a13840fca58628589f9c730be146e69385a813  verification/reactive-mcp/lasna-testnet-03/20261203T065513Z_estimate_cost_callback-2500000.json
9efaa472f735b7f580dae838e51ee7f0031791ef2092d0e73b782d5d6a89e354  verification/reactive-mcp/lasna-testnet-03/20261203T065518Z_get_network_info_lasna.json
a854df553a65be1a5ca3a7202006fe98d90c39fd478f2327b2d5b660f307d915  verification/reactive-mcp/lasna-testnet-03/20261203T070003Z_decode_callback_run02-close-callback.json
afcdb5731032480b117455e7a1edc29d18ad1697825d01d28665df68281eaeea  verification/reactive-mcp/lasna-testnet-03/20261203T070207Z_check_rc_source_rc-EnsembleEpochReactive-gas03.json
c70871c5be64e39b08c30056fda63b0b9d2dca87c29c558acd822c18f965057e  verification/reactive-mcp/lasna-testnet-03/20261203T070216Z_check_rc_source_adapter-EnsembleReactiveAdapter-gas03.json
```

## Commands run (exit code, counts)

| # | Command (cwd) | Exit | Result |
|---|---|---|---|
| 1 | `git diff --stat 210fdfb 192b5fa -- protocol/src` and `git diff --name-only 210fdfb 192b5fa -- '*.sol'` (root) | 0 | one src file changed (`IOmniReactiveMinimal.sol`, 1 line); only 3 `.sol` files differ, 2 of them tests |
| 2 | `git show 210fdfb:<f> \| shasum -a 256` vs `shasum -a 256 <f>` for the RC, adapter, `ReactiveKeeperTypes.sol` and `IEnsembleEpochKeeperHook.sol` | 0 | all four identical |
| 3 | `forge fmt --check` (protocol) | 0 | clean |
| 4 | `forge test --offline --match-path 'test/reactive/*'` (protocol) | 0 | **61 passed**, 0 failed |
| 5 | `bash verification/reactive-gas-fix/ci_forge.sh` (the CI batch loop) | 0 | 10 batches over 39 files: 19+17+16+11+41+49+56+38+86+16 = **349 passed**, 0 failed (matches `green-results.md`) |
| 6 | `python3 -m unittest discover -s tools/tests` (root, Python 3.14.7) | 0 | 77 tests OK |
| 7 | `python3 -m unittest discover -s tools/testnet_live -t . -p 'test_*.py'` | 0 | 45 tests OK |
| 8 | `python3 -m unittest discover -s tools/reactive/tests` | 0 | 160 tests OK |
| 9 | CI replay (task 7): `git archive HEAD` extracted to a temp dir, `env -i PATH=<py3.12.6>:/usr/bin:/bin HOME=<temp dir in the workspace> python3 -m unittest ...` for the three CI steps | 0 / 0 / 0 | 77 OK; 45 OK (skipped=2: `cast not installed`); 160 OK |
| 10 | `python3 -m tools.testnet_live.report` in the clean archive, then `diff docs/TESTNET.md` | 0 | regenerates byte-identical |
| 11 | `forge build --sizes --skip test --skip script --offline` (temp copy) | 0 | RC 3,665 B, adapter 4,208 B (matches the design record) |
| 12 | Mutation runs (tables below), all in `/tmp/mut` copies | n/a | see tables |
| 13 | Live read-only: `cast receipt` / `cast tx` for the 3 named txs, the other 4 failed deliveries and the 5 NOT_DUE deliveries; `cast call` on the callback proxy (`reserves`, `debts`, `_extraGas`, `_maxChargeGas`, `_gasPriceCoeffPer1000`); `cast call` / `cast rpc eth_estimateGas` through the proxy with `--from <validator>` (no state change); `cast call` on the Lasna system contract; `cast block latest` | 0 | results in the sections below |

## Task 1. Scope: PASS (with minor scope note 9)

- `git diff --stat 210fdfb 192b5fa -- protocol/src` shows a single file, with a one-line change:
  ```
  -uint64 constant CALLBACK_GAS_LIMIT = 600000;
  +uint64 constant CALLBACK_GAS_LIMIT = 2_500_000;
  ```
  Every other line of `IOmniReactiveMinimal.sol` (selector `0xeecbeb07`, signature, `REACTIVE_KEEPER_DOMAIN`, cron constants, interfaces) is unchanged.
- The RC, adapter, `ReactiveKeeperTypes.sol` and `IEnsembleEpochKeeperHook.sol` have identical sha256 at `210fdfb` and at HEAD. The RC hash is also the one the filter review recorded.
- `deployments/` is unchanged between `210fdfb` and HEAD. The run-01 files (`deployments/reactive/{summary,state,verify}.json`, `monitor/`) have not changed since `66ce11c`.
- The spec diff (`docs/agents/REACTIVE-IMPLEMENTATION-02.md`) touches only the gas constant line, one amendment paragraph, the `requestCallbackV_1_0` step, the `decode-callback --gas-limit` example, the decoded-identity row, the acceptance step 6 and reviewer question 6. All encode the gas figure.
- Test diffs encode the figure: the literal 2_500_000, the margin test and the `LOCAL_EVM_GAS_CEILING` rename. The Python and monitor tests are additive.
- Beyond the letter of "the constant and text/tests that encode it", the commit also contains the items in finding 9.

## Task 2. Are the measurements true and correctly interpreted?

### Re-derived from the live chain (Ethereum Sepolia, read-only)

| Claim in the design record | Re-derived | Result |
|---|---|---|
| Close callback tx `0xb2fe57d8...ea8f`: 282,665 gas of a 600,000 tx | receipt `gasUsed` 0x45029 = 282,665, tx gas 600,000, status 1; logs from Hook, adapter (`EpochKeepApplied`) and a fee transfer | TRUE |
| 5 failed deliveries used 321,222 each (`0x019ce74f...a02f` and 4 more) | all five receipts = 321,222 gas, tx gas 600,000, status 1, `CallbackFailure` from the proxy | TRUE |
| Manual `finalizeManual()` `0x409a09b2...2d76`: 1,574,480 gas | receipt 0x180650 = 1,574,480; selector `0x97479e9c` = `finalizeManual()`; run 01's fallback finalize `0xf496451c...d7874` is also 1,574,480 ("identical") | TRUE |
| Proxy overhead 200,000 = `_extraGas` + `_maxChargeGas` | live proxy `_extraGas()` = 150,000 and `_maxChargeGas()` = 50,000. Calling the proxy via `eth_call` with too little gas reverts `0x23e228cb(gasleft, 200000)` | TRUE. Confirmed on chain, not only by the MCP's heuristic ("confidence: likely") |
| Gas price about 1.2e-7 gwei | the 11 callback txs paid 377 to 1,987 wei (3.8e-7 to 2.0e-6 gwei); the MCP figure 1.24e-7 gwei is a snapshot | OVERSTATED PRECISION (finding 3) |
| Run 02's 11 callbacks cost about 3.5e-9 ETH | proxy reserve now 4,999,996,491,224,587 wei of 5e15; spent 3,508,775,413 wei = 3.5e-9 ETH; proxy debt 0 | TRUE |
| Block gas limit 200,000,000 | `cast block latest` gasLimit 199,999,429 | TRUE |
| RC spent about 0.152 lREACT | Lasna `reserves(RC)` = 0.8480977 of 1.0, spent 0.1519023 | TRUE; per-tick figure is off (finding 4) |

### Fee model (the cost claim "charged on gas used, failed callbacks charged in full")

The proxy's `_gasPriceCoeffPer1000()` is 1,100, so C = 1.1. The Transfer log in each receipt is the fee. The ratio `fee / (1.1 * effectiveGasPrice) - 150,000` gives the callee gas the proxy bills ("g_used"):

| Delivery | tx gasUsed | fee / gas price | g_used = fee/(1.1 p) - 150k | tx gasUsed - g_used |
|---|---|---|---:|---:|
| NOT_DUE (4 identical ones) | 115,992 / 115,980 / 115,968 | 222,576 | about 52.3k | about 63.6k |
| REQUEST_CLOSE | 282,665 | 405,709 | about 218.8k | about 63.8k |
| FAILED finalize (x5) | 321,222 | 447,6xx-448,360 | about 257.3k | about 63.9k |

- The formula `fee = p_base * C * (g_used + K)` and "failed callbacks are charged in full" are both confirmed (a failed delivery is billed for its gas).
- The constant gap of about 63.7k between tx gas and billed `g_used` across all three outcomes suggests `g_used` is the gas consumed between the proxy's `gasleft()` readings around the target call.
- The first NOT_DUE tx used 218,627 gas but was billed the same as its 115,992-gas siblings. The extra 100k was proxy cold-storage setup outside the measured region.

### The open puzzle: 321,222 of 600,000 (finding 1)

What the data implies:

- Callee gas actually consumed by the failed finalize delivery was about 257k.
- The gas forwarded to the adapter at a 600,000 tx limit is about 340k, not 257k. I measured this with the proxy's own behaviour:
  - `eth_estimateGas` of the proxy call against an `INVALID`-opcode adapter, at a 600,000 cap, returns 403,774 gross.
  - 403,774 minus the 63.7k outside overhead is about 340k forwarded.
  - At a 2.5M cap the same probe returns 2,311,665 (about 2.29M forwarded); at 1M it returns 823,384.
  - The proxy therefore keeps about 190-200k and forwards the rest, as documented (`_extraGas`, `_maxChargeGas`).
- So the failed finalize did not burn all forwarded gas: roughly 80k+ was left unspent. A pure OOG inside the Hook/scoring frames would consume about 63/64 of the forwarded gas, because EIP-150 retention only returns about 1/64 per frame.

What it does and does not mean:

- **It does not exclude gas as the cause.** The adapter-level `eth_call` in `diagnosis-finalize-gas-simulation.json` is monotone in the gas limit (fails at 375k, 600k, 1M and 1.5M; succeeds at 2M and 3M) against the same Hook state. A call that needs more than 1.5M gross cannot succeed with about 340k forwarded. A deterministic non-gas revert at about 257k would also have reverted at 2M and 3M. Authorization, `ObservationIncomplete` and `GracePeriodActive` all sit before any heavy work, and `InvalidScoreResult` is deterministic.
- **It does mean the mechanism is not "all forwarded gas consumed".** Candidates I cannot separate with retained evidence:
  - (a) the proxy forwards less than my 340k estimate on that path;
  - (b) a gas-dependent revert path in the scoring module or its dependencies (the Hook calls `scoring.score(...)` as a plain external call; `DirectExitEvidence.sol` uses a try/catch elsewhere in the repo);
  - (c) the proxy's `g_used` metering excludes something I have not identified.
- The design record states "reverted at the proxy ... 321,222 gas used" and attributes it to the limit, without noting that this is below the forwarded budget. The `DESIGN-03` table should say so.
- **Residual risk for run 03:** if the cause includes a proxy-path effect that the adapter-level simulation skips, 2.5M may not be sufficient. The design's own run-03 validation step (eth_call at the configured limit through the proxy path, then the live tick) is the correct control. Keep it mandatory, and keep any manual finalize labelled a fallback.
- **Not reproducible now:** the Hook is FINALIZED, so the CLOSING path cannot be re-measured. `publicnode` is not an archive (`Archive requests require a personal token`), so `cast run` of the historical txs fails. I did not rewind Hook storage on a local fork, because with already-written score slots the SSTORE costs would be wrong.

### Is the retained simulation sufficient and honestly labelled? (finding 2)

`diagnosis-finalize-gas-simulation.json`:

- Honest label: the file states that nothing was sent and that gas-limit values include the call's own 21,000 intrinsic cost.
- Content: reverts at 375k, 600k, 1M and 1.5M; succeeds at 2M and 3M.
- **No 1,750,000 row.** The design record and Finding 02 both say "succeeds at 1,750,000"; the retained file only carries `bisectedMinimumGasLimitWithin5000: 1750000`, a summary with no raw bisection steps.
- No revert data, block number, timestamp or state hash is retained.
- The `conclusion` string says "roughly 1.6M" while the bisected figure is 1.75M. The two are consistent only because the 1,574,480 manual figure is net of refunds and the threshold is gross.
- It is a summary, not auditable evidence. It does corroborate: the manual finalize used 1,574,480 net, and a threshold near 1.73-1.75M gross implies about 0.15M of refunds (about 9%, under the 20% cap).
- The simulation is adapter-level (called as the proxy address). It skips the proxy's own reserve and settlement behaviour, so the 2.5M figure is a sum of parts, not a measured proxy-level pass.
- **The design arithmetic double counts intrinsic gas.** It uses "target frame 1,750,000" and then adds `PROXY_INTRINSIC_GAS` 25,224 on top. The eth_call limit already contained about 21k+ of its own intrinsic gas. This is conservative (about 1.1%). The real callback tx's intrinsic is 24,652 (21,000 plus calldata for 341 zero and 143 nonzero bytes), not exactly 25,224.

## Task 3. Is 2,500,000 justified? PASS (with findings 3, 4, 5, 10)

Arithmetic (re-computed):

- Measured worst case: 1,750,000 + 200,000 + 25,224 = **1,975,224**.
- With 25% margin: 1,975,224 x 1.25 = **2,469,030**.
- 2,500,000 / 1,975,224 = 1.2657, so the margin is **26.6%**.
- A 2.2M limit would leave 11.4%, and 3.0M would leave 51.9%. Both match the design record.
- The margin rule (at least 25%) holds. It sits at the low end of the "25-30%" band.
- **Independent proxy-level check:**
  - At a 2.5M tx limit the proxy forwards about 2.2-2.3M (from the burn-all `estimateGas` envelope, which is imprecise by a few percent).
  - The adapter frame needs about 1.73M net of the eth_call's own intrinsic.
  - That is a real margin of roughly 28-32%.
  - So the design's 26.6% is conservative, not optimistic.

Bounds:

- **Minimum 100,000 and the 900,000 cap on `react()` transactions:** both are in the retained docs capture (`research/reactive-keeper/sources/reactive-economy.txt` lines 113-125) and in the MCP `search_docs` result at docs commit `a7904f2`. There is no stated callback maximum in either.
- **Live docs:** I could not re-fetch `https://dev.reactive.network/economy` (the WebFetch tool is not available to a subagent). I relied on the retained capture (sha256 `3a9b3d2e...c8a6`).
- **System contract:** I simulated `requestCallbackV_1_0` from the run-02 RC address on Lasna via `eth_call`, for 11155111 and the adapter, at gas limits 99,999, 100,000, 600,000, 2,500,000, 16,777,216, 50,000,000 and 2^64-1. All returned success.
  - The system contract enforces no upper bound and, contrary to the docs, no lower bound at request time. Both limits are therefore validator-side.
  - Request-time acceptance is not evidence of delivery. A validator-side callback maximum cannot be excluded until run 03.
- **Ethereum Sepolia:** block gas limit 199,999,429 (about 200M). The EIP-7825 per-tx cap 16,777,216 is a stated constant. 2.5M fits both.

Cost claims:

- "Callback fee on gas used, failed callbacks charged": TRUE (fee-model table above).
- "RC pays only its `react()` cost on Lasna; the callback gas limit does not change it": consistent. The RC reserve moved 0.1519 lREACT over the run for 11 ticks.
- Adapter reserve and RC reserve sizing: see findings 3 and 4.

Unsupported claims in the design record:

- "Confirmed with `plan_rc` at gasLimit 2500000: OK_PLAN" (finding 5).
- "(1e-9 ETH ... 1.2e-7 gwei)" and the "price spike headroom" for the adapter reserve (finding 3).
- "the exact-tick test pins the literal" (finding 5).
- "about 40 ticks" for 0.5 lREACT (finding 4).

## Task 4. Do the tests pin the behaviour? PASS (with finding 6)

Tests:

- `EnsembleEpochReactive.t.sol:323`, inside `test_capturedRealLasnaCron100RecordRequestsCallback`, asserts `requested.gasLimit == 2_500_000` as a literal. The design record calls it "the exact-tick test", which is imprecise.
- `test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin` (lines 341-352) pins the 25% margin on its own copies of the measurements, the 100,000 minimum, the 16,777,216 cap and an upper bound of exactly 2_500_000.
- `ReactiveKeeperIntegration.t.sol`'s `LOCAL_EVM_GAS_CEILING = 600_000` is behaviour-neutral. It keeps the old local ceilings and documents that they are no longer the callback limit.
- Python:
  - `FrozenConstantTests` pins the equality.
  - `CallbackGasGateTests` covers the requirement formula, the passing and failing limits, bounds, and that `LEGACY_PARAMETERS["callbackGasLimit"] == 600000`.
  - `CallbackGasDecodingTests` covers the monitor.

### Mutation table (all on temp copies; baselines re-verified green first)

Solidity (`forge test --offline --match-path 'test/reactive/*'`, 61 tests):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| F1 | constant 600000 | 59/61, 2 fail | `test_capturedRealLasna...` (literal, `600000 != 2500000`); margin test (`60,000,000 < 246,903,000`) |
| F2 | 2_499_999 | 60/61, 1 fail | literal assertion only (the margin test passes, as expected: still above 2.469M) |
| F3 | 2_500_001 | 2 fail | literal; margin test upper bound (`2500001 > 2500000`) |
| F4 | 2_600_001 | 2 fail | literal; upper bound |
| F5 | 2_300_000 | 2 fail | literal; margin (`230,000,000 < 246,903,000`) |
| F6 | 3_000_000 | 2 fail | literal; upper bound |
| F7 | 1_000_000 | 2 fail | literal; margin |
| F8 | test constant `LIVE_FINALIZE_ADAPTER_FRAME_GAS` 1.75M to 1.9M (limit stays 2.5M) | 1 fail | margin test (`250,000,000 < 265,653,000`) |
| F9 | margin multiplier 125 to 100 | **survives** | none (a self-weakening change to the test; expected) |
| F10 | upper bound in the test relaxed to 9.5M | **survives** | none (same) |

RC behaviour mutants (the filter and ordering fixes the response doc claims):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| R1 | decrement `remainingRequests` after the system call | 1 fail | `test_budgetIsDecrementedBeforeTheSystemCallSoReentryCannotExceedIt` (panic) |
| R2 | `opCode != 2` to `!= 1` | 12 fail | the exact-tick, captured-record, unset/exhausted, fuzz and others |
| R3 | drop the `topic1 != blockNumber` check | 1 fail | `test_malformedOrMismatchedCronLogs...` ("topic1 zero") |
| R4 | drop the `data.length != 0` check | 2 fail | malformed-logs test ("32-byte data (superseded)") and a fuzz counterexample |

Python gas gate, constants and runner (`tools.testnet_live`, 45 tests; run with `PYTHONPYCACHEPREFIX` to avoid stale `.pyc`; the first sweep was discarded because same-size edits could have used cached bytecode):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| P1 | `CALLBACK_GAS_LIMIT` 600000 | killed | `test_configured_limit_passes_and_the_old_limit_is_rejected`, `test_callback_constants_match_frozen_spec` |
| P2 | 2_499_999 | killed | `test_callback_constants_match_frozen_spec` only |
| P3 | 2_500_001 | killed | same |
| P4 | 2_600_001 | killed | constants test and the `assertLess(.., 2_600_000)` |
| P5 | `LIVE_FINALIZE_FRAME_GAS` 1.9M | killed | `test_configured_limit_passes...` (the gate rejects 2.5M) |
| P6 | `GAS_MARGIN_PERCENT` 20 | killed | `test_requirement_is_the_measured_worst_case_plus_margin` |
| P7 | gate requirement loosened by 100k | killed | `test_bounds_are_enforced` |
| P8 | `LEGACY_PARAMETERS["callbackGasLimit"]` 2.5M (rewrites history) | killed | `test_summary_parameters_keep_the_gas_limit_of_each_run`, reserves test |
| P9 | **`check_callback_gas(...)` removed from `keeper_preflight`** | **survives** | none |
| P10 | gate cap boundary `>` to `>=` | survives | none (16,777,216 not tested as valid) |
| P11 | gate minimum boundary `<` to `<=` | survives | none |
| P12 | **`write_summary` merge order swapped** (legacy overrides recorded) | **survives** | none (a run-03 summary could show 600000) |
| P13 | **`run_live` records 600000 for new runs** | **survives** | none |
| P14 | `PROXY_RESERVED_GAS` 150k (the MCP `estimate_cost` figure) | survives | none (2.40M still below 2.5M; not wrong, just unpinned) |

Monitor and report (`tools/reactive/tests`, 160 tests; `HOME` must be a non-symlinked path, see finding 11):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| M1 | gas-limit mismatch never detected | killed | `test_old_limit_against_the_new_expectation_is_a_mismatch` |
| M2 | real cron emitter requires 1 topic (old shape) | killed | `CronEventPolicyTests` (2) and `CallbackGasDecodingTests` |
| M3 | report rejects `not-reported-by-mcp` | killed | `test_report_schema_accepts_the_not_reported_deployer_state...` |
| M4 | topic label normalizer `fullmatch` to `match` | killed | `test_label_must_match_exactly...` |
| M5 | flat/nested conflict ignored | killed | `test_conflicting_flat_and_nested_health_fields...` |
| M6 | truncated list ignored | killed | `test_truncated_subscription_list_is_unavailable...` |
| M7 | nested active-count conflict ignored | killed | `test_conflicting_flat_and_nested_health_fields...` |

Weak spots: the gate is tested as a function but its wiring is not, the run-03 summary parameters are not tested, and the Python and Solidity constants are never cross-checked (finding 6).

## Task 5. Remaining encodings of 600000 outside historical evidence: PASS (with finding 8)

Searched all tracked text (`.md`, `.py`, `.sol`, `.yml`, `.toml`) outside `deployments/`, `demo/`, `research/`, `verification/reactive-mcp/` and vendored paths, with whole-word matching.

Intentional, correct:

- `docs/agents/REACTIVE-IMPLEMENTATION-02.md`: the four "was 600000" amendments.
- `reactive_lane.py:94` `LEGACY_PARAMETERS["callbackGasLimit"] = 600000` and its test.
- `test_reactive_lane.py:131,146` (a decode fixture with a historical gas word).
- `test_report.py:125` (a historical failure row).
- The old-limit rejection tests: `test_reactive_lane.py:276`, `test_live_mcp_compat.py:206`.
- The Forge "old limit cannot reach the target" assertion (`EnsembleEpochReactive.t.sol:345-346`).
- `LOCAL_EVM_GAS_CEILING` (a local ceiling, not the live limit).
- Historical records (run 01/02 evidence, findings, earlier reviews, `RED-evidence.md`).

Stale or ambiguous (all minor, none changes behaviour):

- `README.md:534` says "the frozen 600000 callback gas limit" in present tense and does not mention the amendment.
- `docs/agents/REACTIVE-IMPLEMENTATION.md` (v1) lines 91, 301, 589 and 655 still say 600000. Its superseded note names only the Cron100 shape, not gas.
- `verification/HOOK-10-REACTIVE-FILTER-DESIGN-02.md:45` says "600000 gas stays frozen", with no pointer to the gas decision.
- `deployments/reactive/PLAN.md:31` is a run-01 planning note.
- The run-02 spec acceptance row `A13` ("Gas measurements ... Pending") still describes the old local-measurement approach.

Report generator:

- `tools/testnet_live/report.py` reads the per-run `summary['parameters']['callbackGasLimit']` (lines 144 and 198). It does not hard-code the number.
- `docs/TESTNET.md` regenerates **byte-identical** from the retained run 01/02 summaries and still shows `600000` for both (lines 255 and 326).
- Rendering the run-02 summary with `callbackGasLimit` patched to 2500000 shows `gas limit 2500000`.
- Gaps (finding 7): `main()` renders only run 01 and run 02, so a run-03 summary needs a generator edit to appear on the page. The failure narrative at `report.py:197-199` hard-codes "frozen", "about 375k reaches the target" and "runs out of gas ... needs a separate decision". That would be false text if run 03 had failures at 2.5M.
- Ordering: `run_live` stores `"callbackGasLimit": CALLBACK_GAS_LIMIT` in the run's parameters via `setdefault`. `write_summary` merges `{**LEGACY_PARAMETERS, **recorded}`. By reading the code, a run-03 summary will show 2500000 and run 01/02 stay 600000. Nothing tests the merge (mutants P12 and P13 survive).

## Task 6. Re-review of the earlier review fixes (marked PENDING)

Method: read `HOOK-10-REACTIVE-FILTER-REVIEW-RESPONSE-01.md`, then inspected `git diff 1c654dc..HEAD` for the named paths. For fixes that live in code I applied mutants to see whether a test would notice. PASS means the fix exists and works as described; "(untested)" means no unit test exercises it.

### Spec-review findings

| # | Finding | Result | Evidence |
|---|---|---|---|
| 1 | monitor required a one-topic Cron100 event | **PASS** | `monitor.py` `event_policy_finding`: the real cron emitter requires exactly 2 topics, other emitters keep 1. Tests in `CronEventPolicyTests`. Mutants M1/M2 killed. |
| 2 | old-shape artifacts, no superseded pointer | **PASS** | `docs/agents/REACTIVE-IMPLEMENTATION.md` has a SUPERSEDED note pointing to `-02` plus the filter design. The note covers the filter shape only, not gas (finding 8). |
| 3 | 15 negative vectors in one assertion | **PASS** | `_assertIgnoredTick(keeper, tick, label)` with 15 labelled vectors. R3 and R4 each fail with their own vector label. |
| 4 | RED log without command, exit, hash; no fuzz RED | **PASS** | `verification/reactive-filter-fix/RED-evidence.md` records source sha256, command, exit code and a second run that includes the fuzz counterexample. I did not re-execute the RED runs. |
| 5 | "independent" authentication wording | **PASS** | `HOOK-10-REACTIVE-FILTER-DESIGN-02.md:39` now says the topic1/blockNumber cross-check is "a consistency check, not independent authentication". |
| 6 | strict filter fails silently if the shape changes | **PASS** (accepted) | Documented as a residual risk. The live run-02 callbacks are the canary and passed. |
| 7 | review file name, mutation-table row | **PASS** (limited) | The spec review file exists under the corrected name. I could not tell which row was meant; the mutation table is in the quality review. |
| 8 | full suite not re-run by reviewer | **PASS** | `green-results.md` records 347 tests; I re-ran: 349 now (the 2 added gas tests and the earlier additions), 0 failed. |

### Quality/security review findings

| # | Finding | Result | Evidence |
|---|---|---|---|
| 1 | `report.py` rejected `deployer_check = not-reported-by-mcp` | **PASS** | `report.py:244` accepts exactly `{"checked","not-configured","not-reported-by-mcp"}`. Test `test_report_schema_accepts_the_not_reported...`. Mutant M3 killed. |
| 2 | runner could not redeploy (committed `state.json`) | **PASS** (untested) | `--run NAME` (`reactive_lane.py:889-916`, label regex `fullmatch`). Run-02 artifacts live under `deployments/reactive/run-02/`. Run-01 files are untouched since `66ce11c`. A `fullmatch` to `match` mutant survives. |
| 3 | signing retries could double-send | **PASS** (partly tested) | `cast()` forces `attempts = 1` for signing. `guarded_signing` refuses when the pending nonce moved. `GuardedSigningTests` kills the "nonce check disabled" mutant. The "attempts not forced to 1" mutant survives. |
| 4 | faucet journaled only after the wait | **PASS** (untested) | `fund_lasna`: the tx is journaled right after the send receipt and before the long credit wait. The faucet is skipped when the balance covers `MIN_REUSE_LREACT_WEI`. A narrow window remains between receipt and journal. A "faucet always skipped" mutant survives. |
| 5 | looser label normalizers | **PASS** | `_LABELLED_TOPIC`/`_CHAIN_LABEL` `fullmatch` with bounded classes. Mutant M4 killed. |
| 6 | failure can leave a subscribed RC | **PASS** | RC reserves are deposited before the adapter (`arm_keeper`). `main()` prints an explicit `--finish` warning on failure (`reactive_lane.py:943`). |
| 7 | preflight/readback gaps, no `depositTo` caps | **PASS** (untested) | `assert_cross_binding` checks 13 immutables before funding the adapter. Reserve caps `RC_RESERVE_CAP_WEI`/`ADAPTER_RESERVE_CAP_WEI` are checked before each deposit. Mutants "cross-binding removed" and "RC cap removed" both survive. |
| 8 | `script_stage` skipped the chain-ID check | **PASS** (untested) | `ReactiveRun.script_stage` calls `expect_chain` before every broadcast. The "check removed" mutant survives. |
| 9 | surviving mutants, aggregated vectors, fuzz | **PASS** | M27 (gas constant) and M30 (decrement after the external call) are both killed now (F1-F7, R1). The reentrant-system mock (`setReenter`) is real. Fuzz `forceRealShape` reaches the valid branch, and `testFuzz_realCron100ShapeAlwaysRequestsOneCallback` exists. |
| 10 | full `react` path never ran against the real system contract | **PASS (closed by run 02)** | Run 02 delivered real callbacks: 5 NOT_DUE and 1 REQUEST_CLOSE, verified on chain above. |
| 11 | topic1 not bound; flat-vs-nested; truncation | **PASS** | Flat/nested conflicts raise `CanonicalError` (M5, M7 killed). `subscriptionsTruncated` gives UNAVAILABLE (M6 killed). The topic1 binding is documented as left to the RC filter. |
| 12 | decision record did not mention the monitor | **PASS** | Stated in the response doc; present in the filter decision file. |
| 13 | password files after SIGTERM | **PASS** (untested) | `reactive_lane.py:898-902` installs SIGTERM/SIGINT handlers that raise `SystemExit`, so the `finally` calls `wallets.cleanup()`. |
| 14 | CLI tests need `$HOME` write access | **PASS** | Documented in `ci.yml`. In my run the CLI tests also need `HOME` to be a non-symlinked path (finding 11). |

Summary: all 22 claimed fixes exist in the code or docs and none was found broken. Seven live-network helpers in the runner (items 2, 3 partly, 4, 7, 8, 13 and the SIGTERM path) have no unit tests, so those claims rest on code reading only.

## Task 7. CI workflow change: PASS

- The new steps run `unittest discover -s tools/testnet_live -t . -p 'test_*.py'` and `unittest discover -s tools/reactive/tests`. Both discover and run on a clean `git archive HEAD` extraction using Python 3.12.6, stdlib only.
- Environment used: `env -i PATH=<py3.12>:/usr/bin:/bin HOME=<dir inside the workspace>`. No `cast` or `forge` on `PATH`, no network use, no keystore or Keychain access.
- Results: helper tests 77 OK; lane, runner and report tests 45 OK (2 skipped with `cast not installed`, as the CI comment says); monitor tests 160 OK. `HOME` stayed empty afterwards.
- Remaining CI risk is only the macOS `HOME` symlink case (finding 11), which does not apply to `ubuntu-latest`.

## Findings

1. **Major. Failed finalize deliveries consumed less gas than the proxy forwards, and the design record does not say so.** Details are in the Task 2 puzzle section. Callee gas billed was about 257k against about 340k forwarded at a 600,000 limit, so about 80k was unspent, which is inconsistent with "all forwarded gas consumed". The adapter-level simulation still shows the required gas is above 1.5M, so gas is the best explanation, but the mechanism is open (proxy forwarding, a gas-dependent revert path, or metering). Fix: add a note to `HOOK-10-REACTIVE-GAS-DESIGN-03.md` and Finding 02 stating the 321,222 vs about 340k gap and that the cause is attributed by threshold evidence, not by trace. Make the run-03 pre-tick check run through the proxy path (the validator-sender `eth_call` to the proxy at the configured limit against the CLOSING Hook, reading the proxy `CallbackFailure` log by local trace). Capture a `debug_traceTransaction` of a run-03 failure on an archive node if one occurs.
2. **Minor. The simulation that fixes the 1.75M threshold is retained only as a summary.** `diagnosis-finalize-gas-simulation.json` has no 1,750,000 row, no bisection steps, no revert data and no block number, although the design record and Finding 02 say it succeeds at 1.75M. Its `conclusion` says "roughly 1.6M" for a 1.75M threshold (net versus gross gas). Fix: for run 03, retain the raw per-probe outputs (limit, result, revert data, block number, hook state hash). Reword the conclusion to say "1,574,480 net, about 1.75M gross threshold".
3. **Minor. Cost and gas-price claims are loose, and the reserve cut is not supported by them.**
   - The design record says "about 1.2e-7 gwei" and "about 1e-9 ETH for a 2M finalize". The 11 live callbacks paid 3.8e-7 to 2.0e-6 gwei. With the verified model (C=1.1, K=150,000) a 2.5M-limit callback is bounded at about 2.9M gas-equivalent, which is about 1.1e-9 to 5.8e-9 ETH at those prices, up to 6x higher than the stated figure.
   - The adapter reserve was cut from 0.005 to 0.002 ETH on a "headroom for a price spike" argument. At 1 gwei (about 10^3x the observed price) one such callback costs about 2.9e-3 ETH, more than the new reserve. Any proxy debt blocks deliveries.
   - Fix: restate the figures with observed prices and bounds, or keep 0.005 ETH. It costs nothing on testnet.
4. **Minor. RC per-tick cost is understated.** Run 02: 11 ticks (RC requests 19 down to 9) spent 0.1519 lREACT, which is 0.0138 per tick, not 0.0117; the MCP estimates 0.019. At 0.5 lREACT this is about 36 ticks (about 26 at the MCP figure), not about 40. It still exceeds `MAX_REQUESTS` 20. Fix: correct the figure, or keep 1.0 lREACT.
5. **Minor. Wording errors in the design record.** (a) "The exact-tick test pins the literal": it is `test_capturedRealLasnaCron100RecordRequestsCallback`. (b) "Confirmed with `plan_rc` at gasLimit 2500000: OK_PLAN" does not validate any bound; `plan_rc` templates the request. (c) The design record's front matter says "INDEPENDENT REVIEW: see the review files named below" and names none. Fix: edit the three statements. After this review the status line can name this file.
6. **Minor. Test-strength gaps.** The surviving mutants P9-P13 show the gate wiring in `keeper_preflight`, the run-03 summary parameters, and the gate boundaries are unpinned. The Python `CALLBACK_GAS_LIMIT` and the Solidity constant are independent copies that nothing cross-checks. The margin measurements are copied three times (Forge, Python, spec). Fix: add a test that parses `IOmniReactiveMinimal.sol` and compares it with `reactive_lane.CALLBACK_GAS_LIMIT`; a test that `keeper_preflight` fails when the constant is patched below the requirement; a test of `write_summary` parameters for a legacy and a new state; boundary tests at 16,777,216 and 100,000.
7. **Minor. Report generator is not run-03 ready.** `report.main()` renders only run 01 and run 02. The failure narrative at `report.py:197-199` hard-codes "frozen", "about 375k reaches the target" and "runs out of gas". Fix: add a run-03 slot and make that narrative conditional on `callbackGasLimit == 600000`, or neutral.
8. **Minor. Stale present-tense text.** `README.md:534`, `docs/agents/REACTIVE-IMPLEMENTATION.md` (v1; its superseded note names only the filter), `HOOK-10-REACTIVE-FILTER-DESIGN-02.md:45` ("600000 stays frozen") and the spec row `A13` ("Gas measurements ... Pending", no node-side requirement). Fix: add "amended by HOOK-10-REACTIVE-GAS-DESIGN-03" pointers, and state in `A13` that live gas must be measured on the node, not in Forge. Do not claim callback-driven finalization until run 03 shows it.
9. **Note. Scope extensions beyond the decision's letter.** The commit also changes `RC_RESERVE_WEI` (1.0 to 0.5 lREACT) and `ADAPTER_RESERVE_WEI` (0.005 to 0.002 ETH), adds the `check_callback_gas` gate and measurement constants, and edits `.github/workflows/ci.yml` plus the report test. None of it changes frozen contract behaviour and the owner authorised the new run, but the decision names only the constant and its text. Fix: have the owner acknowledge the reserve change in the next decision record, or revert the reserve values.
10. **Note. Accounting.** 26.6% is the margin on a sum of parts, with intrinsic gas counted twice (conservative, about 1%). The real intrinsic is 24,652 gas, not 25,224. The evidence folder carries three different "overhead" numbers: Lasna system `_extraGas` 100,000 plus `_maxChargeGas` 50,000, the Sepolia proxy `_extraGas` 150,000 plus `_maxChargeGas` 50,000 (which gives 200,000), and `estimate_cost`'s `proxyExtraGas` 150,000. Only the Sepolia proxy values apply to this limit (verified on chain). Only the two-valid cohort was measured; other cohorts and any future Sepolia gas repricing are unmeasured.
11. **Note. Local test environment.** The monitor CLI tests fail with "component parent is missing, symlinked, or unsafe" when `HOME` resolves through the macOS `/tmp` symlink (33 failures). They pass with a real path. CI on `ubuntu-latest` is unaffected, but the README should say `HOME` must not be under a symlink.

## What I could not verify

- The live Reactive docs page (WebFetch is unavailable to a subagent); I used the retained capture.
- The CLOSING-path adapter simulation and the historical failed-delivery traces (Hook FINALIZED; no archive access).
- Any validator-side behaviour for a 2.5M callback. Run 03 is the only evidence that can answer it.
