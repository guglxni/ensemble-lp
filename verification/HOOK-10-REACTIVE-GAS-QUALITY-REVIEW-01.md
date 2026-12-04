---
document: hook-10-reactive-gas-quality-review-01
date: 2026-12-03
reviewer: independent subagent
verdict: ACCEPT_WITH_FINDINGS
reviewed_commit: c272dc3087b779dabbc095bc0c04f2849cf7abd4 (branch feat/reactive-lasna-testnet), compared with 210fdfb and 192b5fa
---

# HOOK-10 Reactive callback gas change: independent quality and security review 01

## Verdict

**ACCEPT_WITH_FINDINGS. No blockers.** One open major item (finding 1) is a test and robustness gap in the new read-only `gas_probe`. A second, disclosed uncertainty (finding 2) is the unexplained 321,222-gas failure. Run 03 is still the real validation.

- **The gas increase itself is safe.** The RC, adapter and Hook interface are byte-identical to `210fdfb`. The only source change is the constant. I found no new griefing, billing or reserve-drain vector that the larger limit creates. Worst-case numbers are in task A.
- **Reserve sizing holds up.** After the author's fix the adapter reserve is back at 0.005 ETH, and I confirmed that sizing from the proxy source. The RC reserve of 0.5 lREACT also holds against the request budget (task A).
- **`delivery_calldata` is correct.** It reproduces the real run-02 validator calldata byte for byte, which I re-derived from the chain.
- **`--gas-probe` cannot send a transaction.** I traced every call it makes (task B). It does unlock the Keychain for no reason (finding 5).
- **Every Forge and Python suite passes at the expected counts.** The CI steps pass on a clean Python 3.12 environment with no network, no Foundry and an empty HOME. `docs/TESTNET.md` regenerates byte-identically.
- **Most of the spec review's findings are fixed.** Findings 3, 4, 5 and 6 are fixed or mostly fixed, finding 8 partly, and findings 1, 2 and 7 only partly. See "Spec-review findings".
- **The remaining findings are quality issues.** Surviving mutants show that the probe and several live-network helpers have no tests. The generated report keeps some hard-coded narrative. The runner has minor failure-mode gaps.

I did not edit any source, test, spec or evidence file, made no commit and sent no transaction. I touched no keystore, Keychain or `~/.ssh` path. All RPC use was read-only: `cast call`, `cast tx`, `cast receipt`, `eth_call` and `eth_simulateV1`. Mutation copies lived under `/tmp/qmut`. The clean-archive copy lived in `.qrev-tmp` inside the workspace. Both are deleted. `git status --short` is empty apart from this report. No secret was printed or read.

## Files reviewed (sha256)

```
ae2cf3cc0e95d06bd01695f08ec3f0fb8104ea2fbf27b3c41108d2321787ea5c  protocol/src/reactive/EnsembleEpochReactive.sol (identical at 210fdfb)
b40e9d83fdeafa24378e0232fffead15557f4905db3e084718c29a1d4ad885ab  protocol/src/reactive/EnsembleReactiveAdapter.sol (identical at 210fdfb)
1be1f338865a7ae4e371123912053fb788d38413713b3f8f1dfacd5e9d9bef67  protocol/src/reactive/interfaces/IOmniReactiveMinimal.sol (210fdfb: 17a003165fa1c0e02a7f4a554715fba98cfbebd4d98978f35bc972ceb56914ed)
01bd38343e951f23bc770cbb3368c972ed97613402d2a8b47c65a53b2bd0f085  protocol/src/reactive/interfaces/IEnsembleEpochKeeperHook.sol
362ebc68b6d8169b92529a6a34c9297f37545b6e690b790318a811b73dac64a6  protocol/src/reactive/types/ReactiveKeeperTypes.sol
c69ec05b99a0a9350d52441f659227ddb41b40d208e1b59dce4778179e3feba4  protocol/test/reactive/EnsembleEpochReactive.t.sol
156a3a6ee387c96fe35a31f3d9aa358151a8ec2915257f3f57dc24a7db46741a  protocol/test/reactive/ReactiveKeeperIntegration.t.sol
9046ca09768250933a26fb69c3513123988c7905e89e8036cefd3f9c89da347a  tools/testnet_live/reactive_lane.py
7e00246ff3ce831cb5e7e4d17aad9cf5ea76b58e5b4875d2ef2bd3175d68b43c  tools/testnet_live/test_reactive_lane.py
ccea582e5b10bf88121d0915c188c765c7f687010fd805b4874493686e8745d4  tools/testnet_live/report.py
0b426a17163e5cad9b73023aa27d9c346a914015e4863397a3712bc011db7ecb  tools/testnet_live/test_report.py
85b6484a1da593eec04dcdfbc2dfe3d2ca0a971af5321915f37cd2682d6a1161  tools/testnet_live/lane.py
bbf498fd5c7ece981b3a29c8ec54afbb47a1f4fc0f37d07e41576736dcb07507  tools/reactive/monitor.py
6d95a0f0f1e69e621b3d4963f52c861f4595ba88f7c1842b8c98f626c4d5d938  tools/reactive/report.py
d674761b941845be364e2a48facde64e077ad98466624404563454ab1754418d  tools/reactive/tests/test_live_mcp_compat.py
26e0111be69befed3578ab306b4f1c8a72fd1ee20dca682d05ea113f29b9bb3f  .github/workflows/ci.yml
5cb3fd443ed8a783240557dae3a42ecc8b65e48583e88084ee42b9d33c6d493e  docs/TESTNET.md
c09c2c265979e4b6b369cb0f47dff3ef26cc8e461e4648402374bd826a511e56  docs/agents/REACTIVE-IMPLEMENTATION-02.md
9802da0db5c4d98677ada47653b2faefff396f005939001fdf21dd428335d6e9  verification/HOOK-10-REACTIVE-GAS-DESIGN-03.md
9a56335808bacadabb10c6ac4573f07da77693cb19eaf02f28cc0946b262aa46  verification/HOOK-10-REACTIVE-USER-DECISION-2026-12-03-GAS.md
57a50c78a775e6918d44d00d2f84cca5cd7351b372bdc9687c70d4c7ca965de2  verification/HOOK-10-REACTIVE-GAS-SPEC-REVIEW-01.md
10b8b63584a71ec601eddc6d151c9353a1d2058a50617d217fdd05e532ea3854  verification/HOOK-10-REACTIVE-FILTER-REVIEW-RESPONSE-01.md
4322b64986a51d508ec56c1e2810dc3293eab96259eae6a4d34a48d7a4e3ca5c  verification/reactive-gas-fix/ci_forge.sh
8854d761ef7bb3f511eb6a30678822975651d453680e2c6ef73ed9e40c9bfaed  deployments/reactive/run-02/summary.json
eae9f293f147bc5a60612bba527f9ef80b7fa015475ab5bbeded02d1e5bb2b49  deployments/reactive/run-02/diagnosis-finalize-gas-simulation.json
8950a34c3d7a9652bab1294527bc8e556eb70a4c0d5378935b4ad1414892d6e7  deployments/reactive/run-02/state.json
```

External source read (not a repo file): the Sourcify-verified `CallbackProxy` implementation `0xF11DfbD53599332Ef3BB14CEaD24d7776E23DD80`, behind the proxy `0xAa14d9Cd0f788Ca23d11805986C1d8bd035D23b4`.

## Commands run (exit code, counts)

| # | Command (cwd) | Exit | Result |
|---|---|---|---|
| 1 | `git diff --stat 210fdfb HEAD`; `git diff 192b5fa c272dc3` (root) | 0 | 48 files at `210fdfb..HEAD`; 11 files at `192b5fa..c272dc3`; `protocol/src` has one 1-line change (the constant) |
| 2 | `git show 210fdfb:<f> \| shasum -a 256` against the working file, for the RC and adapter | 0 | both identical |
| 3 | `forge fmt --check` (protocol) | 0 | clean |
| 4 | `forge test --offline --match-path 'test/reactive/*'` | 0 | **61 passed**, 0 failed, 0 skipped (4 suites) |
| 5 | `bash verification/reactive-gas-fix/ci_forge.sh` | 0 | 10 batches over 39 files: 19+17+16+11+41+49+56+38+86+16 = **349 passed**, 0 failed, `FMT_EXIT=0`. A first run in a background shell stopped after batch 9 when the shell ended; the foreground re-run is the one counted. |
| 6 | `forge build --sizes --skip test --skip script --offline` (protocol) | 0 | RC 3,665 B, adapter 4,208 B, as the design record says |
| 7 | `python3 -m unittest discover -s tools/tests` (root, Python 3.14.7) | 0 (OK printed) | 77 tests OK |
| 8 | `python3 -m unittest discover -s tools/testnet_live -t . -p 'test_*.py'` | 0 (OK printed) | **54 tests OK**, 0 skipped with `cast` installed. The spec review's "45" was the count at `192b5fa`. |
| 9 | `python3 -m unittest discover -s tools/reactive/tests` (outside the sandbox) | 0 (OK printed) | 160 tests OK |
| 10 | Clean-runner replay: `git archive HEAD` extracted to `.qrev-tmp/src`, then `env -i PATH=<Python 3.12.6>:/usr/bin:/bin HOME=<empty dir in the workspace> PYTHONDONTWRITEBYTECODE=1` with the three CI commands | 0 / 0 / 0 | 77 OK; 54 OK with **skipped=3** (`cast not installed`); 160 OK. `HOME` was still empty afterwards. |
| 11 | `python3 -m tools.testnet_live.report`, twice, in the clean archive | 0 | wrote `docs/TESTNET.md` both times; `diff` against the committed file is empty; sha256 identical both runs (`5cb3fd44...493686e8`) |
| 12 | `cast tx 0x019ce74f...a02f input/--json --rpc-url https://ethereum-sepolia-rpc.publicnode.com` | 0 | input 970 chars; from `0xf9f61c1d...a14b0`; to the proxy; gas 0x927c0 = 600,000; gasPrice 991 wei |
| 13 | `delivery_calldata(chain_id=11155111, recipient=<run-02 adapter>, gas_limit=600000, payload=<bytes taken from the real tx>)` compared with the real input | 0 | **byte-for-byte equal** (970 characters) |
| 14 | `cast call <proxy> _extraGas()/_maxChargeGas()/_gasPriceCoeffPer1000()`; `cast block latest` | 0 | 150000 / 50000 / 1100; block gasLimit 200,000,000; baseFee 20 wei |
| 15 | `eth_simulateV1` of the real input from the validator with `gas` 600000, 1,000,000 and 2,500,000, with and without a state override replacing the adapter with `0xfe` (INVALID) | 0 | see task A, "burn-all" |
| 16 | Sourcify v2 fetch of the proxy and the implementation source; `cast implementation` | 0 | `CallbackProxy` source read (task A) |
| 17 | `ReactiveRun.assert_cross_binding(run-02 RC, run-02 adapter, run-02 epoch)` against the live chains, with a hand-built object (no wallet, no send) | 0 | all 12 other checks match; only `rc.subscribed` differs (`false` against `true`), as expected because run 02 paused the RC |
| 18 | `cast call <run-02 adapter> keepEpoch(...) --from <proxy> --gas-limit 600000 / 2500000` (the probe's call shape) | 0 | both return `0x` (success): the Hook is FINALIZED, so the call is a no-op |
| 19 | Mutation runs: `/tmp/qmut/cases.py` (Python, 41 mutants), `/tmp/qmut/fmut.py` (Forge, 9 mutants) | n/a | see the mutation table |

## A. Safety of the gas increase

### Mechanism (read from the proxy implementation source, not inferred)

`CallbackProxy._callback`:

- It reverts `InDebt` if the recipient has debt.
- It reads `gasInit = gasleft()`, requires `gasInit > _extraGas + _maxChargeGas` (200,000), and calls the recipient with `gas: gasInit - 200000`.
- It emits `CallbackFailure` if the call fails.
- It then bills `(_extraGas + gasInit - gasleft()) * (price * 1100 / 1000)` against the recipient's reserve, where `price = max(tx.gasprice, block.basefee)`.
- A shortfall becomes debt: the proxy calls `adapter.pay(debt)` with 50,000 gas and emits the blacklist event.

Consequences for the 2.5M limit:

- **Billing is on gas used.** Failed callbacks are billed for what they burned, and the proxy never reserves or checks gas against the reserve up front. A larger limit therefore raises only the worst-case bill of a burning callback, not any precondition.
- **Billing price comes from the validator's transaction.** Run 02: 991 to 1,058 wei.
- **The proxy is an upgradeable EIP-1967 proxy.** Its owner can change the extra-gas and charge-gas constants (finding 7).

### Worst-case cost per callback

The inputs are run-02 receipts:

| Case | tx gas used | Fee units (fee / price) | Billed callee gas (fee/(1.1p) - 150k) |
|---|---:|---:|---:|
| delivered close (`0xb2fe57d8...`) at 1,058 wei | 282,665 | 405,709 | about 218.8k |
| failed finalize at 600k (5 of 5 identical, `0x019ce74f...`) at 991 wei | 321,222 | 448,358 (fee 444,324,330 wei) | about 257.6k |

At the 2.5M limit, a callback that burns all forwarded gas is billed about:

- 1.1 x (150,000 + about 2.265M) = **about 2.66M fee units**.
- That is about 4.7 times a burn-all callback at 600k, which would be about 0.56M units.
- My estimate of gas forwarded at 2.5M is about 2.265M: the limit minus about 25k intrinsic, about 10k pre-call and the 200k reserved.
- The `0xfe`-adapter `eth_simulateV1` agrees: gross gas used 2,292,295 at 2.5M.

The reserve arithmetic, using the proxy reserve of 5e15 wei, gives:

| Price | One worst-case callback | Reserve covers |
|---|---:|---|
| 991 wei (run-02 observed) | 2.63e-9 ETH | about 1.9 million of them |
| 1,987 wei (highest run-02 price) | 5.3e-9 ETH | about 0.95 million |
| 1 gwei | 2.66e-3 ETH | about 1.9 |

- **Break-even for a single worst-case callback** is about 1.88 gwei, matching the design record's "roughly 2 gwei".
- **All 20 budgeted requests burning everything** is covered only up to about 0.094 gwei. Run-02 prices were about 10^-6 gwei, so the headroom there is about 10^5.
- **If a price spike exhausts the reserve,** the effect is debt, an `InDebt` revert on every later delivery, and the manual fallback. It is recoverable: a `depositTo` repays the debt first, and `coverDebt()` is public. No funds are lost.
- **The 0.005 ETH adapter reserve claim holds.** The author's `c272dc3` fix reverted the earlier cut to 0.002 ETH, which the spec review had flagged.

RC side: the request budget is 20 and 0.5 lREACT is the reserve.

- Run 02 measured 0.1519 lREACT over 11 ticks, which is **0.0138 per tick**. The design record now says 0.0138 and about 36 ticks, both correct.
- Ticks in run 02 were 100 Lasna blocks apart, about 108 to 120 s by destination timestamps. 36 ticks is about 65 to 70 minutes.
- The request budget of 20 is spent in about 36 to 40 minutes. The runner's `await_callbacks` timeout is 30 minutes, so the RC lives about 18 ticks, or about 0.25 lREACT, before `--finish`. 0.5 lREACT is sufficient.
- That the Lasna `react()` cost is independent of `gasLimit` is asserted in the design record. It was only measured at 600,000. Run 03's first tick is the first 2.5M measurement.

### Who can spend the adapter's gas budget or trigger the Hook

- **Adapter unchanged:** sha256 equal at `210fdfb` and HEAD.
- **`keepEpoch` is double-gated.** It requires `onlyServiceProvider` (the proxy) and `onlyCallbackSender(reactive)`. In the live flow the first argument is overwritten with the RC address. The real delivered payload shows `0x9b5E9c36...` = the RC, which I decoded from the tx input.
- **`pay` is `onlyServiceProvider`.** `coverDebt()` is public but only moves the adapter's own ETH balance to the proxy, which is zero by design.
- **The Hook's `requestClose()` and `finalizeManual()` are permissionless by design.** The adapter's phase and time checks keep a manual call from being harmful. A manual finalize turns later callbacks into cheap `ALREADY_SATISFIED` ignores.
- **Pre-existing vector (not created by this change):** any contract on Lasna can request a callback with `recipient = adapter`. The proxy bills the adapter's reserve. The adapter's modifiers revert immediately, so each spam callback costs about 0.2M fee units. At 991 wei that is about 2e-10 ETH. At 0.1 gwei about 230 such callbacks would exhaust 0.005 ETH. The attacker pays Lasna gas. The larger limit does not worsen this, because the revert is early and billing is on gas used. See note 13.

### Interaction with destination and Reactive limits

- **EIP-7825 cap 16,777,216, Reactive minimum 100,000:** 2.5M is inside both.
- **Sepolia block gas limit** is 200,000,000.
- **Per-call forwarding:** `gasInit - 200000` is below the 63/64 cap for any limit above about 12.8M, so the proxy forwards the full remainder.
- **Proxy constants:** `_extraGas` 150,000 + `_maxChargeGas` 50,000 = 200,000, read from the live proxy, and coefficient 1,100.
- **Frame margin:** adapter-level threshold about 1.75M gross; forwarded about 2.27M at 2.5M (about 27% margin).
- **Not verifiable here:** a validator-side callback maximum. Run 03 is the only evidence.

## B. Quality of the new runner pieces

| Piece | Result | Evidence |
|---|---|---|
| `check_callback_gas` | PASS | Rejects non-int, bool, below 100,000 and above 16,777,216, and below `required_callback_gas()` (2,469,030, which I recomputed). Wired into `keeper_preflight`. Mutant P4 killed. The minimum boundary (P6) is unpinned. |
| `merged_parameters` | PASS | `{**LEGACY, **recorded}` is correct. The order-swap mutant (P7) is killed. The run-02 summary still gets 600000 from the legacy value. A mutant that makes `run_live` record 600000 (P8) survives. |
| Reserve constants | PASS | Adapter 5e15 (restored); RC 5e17; caps 2e16 and 3e18; `MIN_REUSE` 0.8 lREACT. Pinned by `test_reserves_keep_the_reviewed_sizes` (P9 and P10 killed). The cap checks in `arm_keeper` compare constants to constants, so they are inert unless a constant is edited. |
| `delivery_calldata` | PASS | Byte-for-byte equal to the real run-02 transaction (command 13). The `deliverCallback(uint8,bytes)` version `0` and the struct field order are right (mutant P11 killed). Weak points: `cast` failures raise `CalledProcessError`, not `LaneError`; it uses the literal `"cast"` rather than `shutil.which`; and the test skips in CI (finding 8). |
| `gas_probe` | CONCERN | Read-only, argument order and chain correct, but untested and not robust (finding 1). |

### `gas_probe` trace: every call it can make

The sequence is `main()`, then `ReactiveRun(live=True)`, then `gas_probe()`:

1. `wallets.unlock()` reads the Keychain into 0600 files. This is **not needed by the probe** (finding 5). No signing argument is ever passed.
2. `epoch_state()` is `cast call <hook> getState()`. It is an `eth_call`.
3. `wait_until` polls `eth_getBlockByNumber`.
4. `adapter_call` is `cast call <adapter> keepEpoch(...) --from <proxy> --gas-limit N --rpc-url <lane RPC>`. It is an `eth_call` on the lane chain (Ethereum Sepolia), not Lasna. The argument order matches `keepEpoch(reactive, hook, epoch, configHash, requestKey)`.
5. `cast calldata`, `cast abi-encode` and `cast calldata deliverCallback` are pure encoders.
6. `eth_simulateV1` runs with `validation: false` on `latest`.
7. A final `epoch_state()`, then a local file write (`diagnosis-gas-probe.json`). It does not call `save()`.

**`--gas-probe` cannot send a transaction.** No `send`, `create`, `forge script` or `--unlocked` path is reachable from it. I confirmed that `eth_simulateV1` with this request shape works on the public node, using the real calldata against the FINALIZED Hook. It returns status 0x1 and an `EpochKeepIgnored` log.

### Correctness bugs and failure modes found

- **Grace precondition is hard-coded.** `wait_until(observationEndsAt + 31)` assumes `callbackGracePeriod == 30`. That is the script default but is configurable through `LIVE_GRACE_SECONDS`.
  - If the grace were longer, every adapter-level probe returns `NOT_DUE` (success) and reads as "ok at 600,000".
  - A FINALIZED Hook shows the same effect today: command 18 returns success at 600k.
  - The probe never reads the grace or checks `lastObservedAt == observationEndsAt`.
- **`ok` means only "did not revert".** For an `eth_call` of a void function, `ok` cannot distinguish "finalized" from "no-op" or from a non-gas revert (for example `ObservationIncomplete`).
- **Validity flag is narrow.** `valid` is only `phase_after == CLOSING`.
  - It ignores the proxy-level status. If the validator is no longer a proxy operator, the simulation reverts, and the report renders it as "no applied/failure log" with no status.
  - The phase is checked before the wait, not after.
- **Bisection is not robust.** It terminates (`hi - lo > 1000` halves each step) and uses the right endpoints. But `lo = max(limit for limit in failing if limit < min(passing))` raises `ValueError` when results are not monotone (command 18's logic shown on a synthetic case). The result is a traceback, no file, and no warning.
- **Probe race.** The probe waits until grace has passed. Cron ticks are about 110 s apart and the probe takes tens of seconds. The real finalize tick can land during the probe, in which case `valid=false`. The probe is advisory, because nothing can abort a callback once requested.

### Secret handling

PASS. Password files exist only via `Wallets`, in a 0700 temp directory with 0600 files. Only `--password-file <path>` reaches a command line. No password, key or Keychain value is placed in argv, environment, logs or state. `run()` copies the process environment into subprocesses but logs nothing from it. Errors print command tails (at most 2,500 characters of output), which contain no secrets. Two minor items are findings 3 and 5.

## C. Tests and mutation

All suites pass at the expected counts (commands 4 to 9). Two things worth knowing about the suites:

- The `cast`-dependent tests (3) skip on a runner without Foundry, including the byte-for-byte calldata test (finding 8).
- The macOS `HOME` symlink caveat from the spec review does not apply to ubuntu-latest.

### Mutation table

I ran 50 mutants in temp copies, each after confirming the baseline was green. Python mutants ran with `PYTHONDONTWRITEBYTECODE=1` and a throwaway `PYTHONPYCACHEPREFIX`.

Forge (`forge test --offline --match-path 'test/reactive/*'`, 61 tests):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| F1 | constant 600000 | 59/61, killed | `test_callbackGasLimitCoversLiveMeasuredFinalizeWithAtLeast25PercentMargin`, `test_capturedRealLasnaCron100RecordRequestsCallback` |
| F2 | 2_499_999 | killed | `test_capturedRealLasnaCron100RecordRequestsCallback` only (the literal) |
| F3 | 2_500_001 | killed | margin test (upper bound) and the literal |
| F4 | 2_300_000 | killed | margin test and the literal |
| F5 | 16_777_217 (above the EIP-7825 cap) | killed | margin test and the literal |
| F6 | RC hard-codes 600000 in the request | killed | the literal test and `test_exactTickRequestsCanonicalBoundedCallback` |
| F7 | RC event reports 600000, request correct | killed | `test_exactTickRequestsCanonicalBoundedCallback` (event parameter mismatch at `gasLimit`) |
| F8 | test margin multiplier 125 to 100 | **survives** | none (self-weakening of the test, expected) |
| F9 | test frame constant 1.75M to 1.9M | killed | margin test |

Python runner and report (`tools.testnet_live`, 54 tests):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| P1 | runner constant 600000 | killed | 4 tests, including `test_python_and_solidity_agree_on_the_callback_gas_limit` |
| P2 | 2_499_999 | killed | cross-check test, constants test, probe-limits test |
| P3 | `GAS_MARGIN_PERCENT` 20 | killed | `test_requirement_is_the_measured_worst_case_plus_margin` |
| P4 | `keeper_preflight` drops the gate | killed | `test_preflight_refuses_an_rc_whose_gas_limit_is_below_the_requirement` (was a survivor in the spec review) |
| P5 | gate cap `>` to `>=` | killed | `test_gate_accepts_the_requirement_and_the_destination_cap_but_nothing_above` |
| P6 | gate minimum `<` to `<=` | **survives** | none |
| P7 | `merged_parameters` order swapped | killed | two tests (was a survivor) |
| P8 | `run_live` records 600000 | **survives** | none |
| P9 | adapter reserve 0.002 ETH | killed | `test_reserves_keep_the_reviewed_sizes` |
| P10 | RC reserve 1.0 lREACT | killed | same |
| P11 | `delivery_calldata` version arg 1 | killed | the byte-for-byte test (needs `cast`) |
| P12 | `gas_probe` bisection step 1000 to 1 | **survives** | none (no test calls `gas_probe`) |
| P13 | `gas_probe` `valid` forced True | **survives** | none |
| P14 | `gas_probe` skips the grace wait | **survives** | none |
| P15 | `guarded_signing` nonce check disabled | killed | `test_moved_nonce_means_possible_broadcast_and_blocks_any_retry` |
| P16 | `cast()` signer attempts not forced to 1 | **survives** | none |
| P17 | `assert_cross_binding` call removed | **survives** | none |
| P18 | RC reserve cap check removed | survives (equivalent: constant against constant) | n/a |
| P19 | `script_stage` chain-ID check removed | **survives** | none |
| P20 | faucet reuse skip removed | **survives** | none |
| P21 | `REACTIVE_CALLBACK_SIGNER` altered | killed | probe-limits test (hard-coded lower-case literal) |
| P22 | SIGTERM handler removed | **survives** | none |
| R1 | report: `fallback_used` forced False | killed | `test_full_cycle_with_a_manual_fallback_is_never_called_proven` |
| R2 | report: `callback_proven` ignores applied | killed | `test_request_without_destination_application_is_not_a_success` |
| R3 | report: `full_cycle` needs only REQUEST_CLOSE | **survives** | none |
| R4 | report: table hard-codes 2500000 | **survives** | none |
| R5 | report: run glob only `run-02` | **survives** | none |
| R6 | report: probe section dropped | killed | `test_gas_probe_and_the_runs_own_gas_limit_are_rendered` |
| R7 | report: probe `valid` printed as True | **survives** | none |
| R8 | report: proxy row ignores `CallbackFailure` | killed | same |
| R9 | report: run-02 heading loses the gas note | **survives** | none |
| R10 | report: gas-simulation cause line removed | killed | same |

Monitor (`tools/reactive/tests`, 160 tests):

| # | Mutant | Result | Killed by |
|---|---|---|---|
| M1 | cron emitter needs one topic | killed | 3 tests (`test_real_two_topic_cron_log_matches_the_policy` and others) |
| M2 | topic-label `fullmatch` to `match` | killed | `test_label_must_match_exactly_including_trailing_text_and_newlines` |
| M3 | chain-label `fullmatch` to `match` | killed | `test_chain_label_must_be_a_name_followed_by_one_numeric_id` |
| M4 | flat/nested conflict ignored | killed | `test_conflicting_flat_and_nested_health_fields_are_malformed_not_silently_preferred` |
| M5 | nested active-count conflict ignored | killed | same |
| M6 | `deployer_check` always "checked" | killed | `test_deployer_check_is_not_claimed_when_the_mcp_does_not_report_it` |
| M7 | truncation ignored | killed | `test_truncated_subscription_list_is_unavailable_not_a_clean_absence` |
| M8 | `DEPLOYER_CHECK_NOT_REPORTED` removed | killed | same as M6 |
| M9 | `HEALTH_INCONSISTENT` removed | **survives** | none |

Totals: Forge 8 of 9 killed. Runner 11 of 22 killed (P18 is an equivalent mutant), report 5 of 10 killed, monitor 8 of 9 killed.

### What survives, ranked by importance

1. The probe has no tests at all (P12, P13, P14).
2. `assert_cross_binding` (P17), `script_stage` chain check (P19), faucet reuse (P20), SIGTERM (P22) and `cast()` attempts (P16) are untested.
3. The report's "closed AND finalized" condition (R3), the table's per-run limit (R4), the run glob (R5) and the displayed `valid` flag (R7) are untested.
4. `run_live`'s recorded limit (P8), the gate minimum (P6) and the monitor's `HEALTH_INCONSISTENT` (M9) are unpinned.

## D. `report.py` and `docs/TESTNET.md`

- **Deterministic:** regenerating twice gives identical output, and the output is identical to the committed file (sha256 `5cb3fd44...`).
- **Run 01 and run 02 keep their own parameters:** `gas limit 600000` appears at lines 255 and 326. The run-02 heading reads "callback gas limit 600000". Both read `summary['parameters']['callbackGasLimit']`.
- **A run-03 summary would render as 2500000:** `run_live` records it and `merged_parameters` prefers it over the legacy value. The generator now globs `run-[0-9][0-9]`, so run 03 appears without an edit.
- **It does not call a manually finalized epoch callback-driven.** The "closed AND finalized" branch requires both `REQUEST_CLOSE` and `FINALIZE_MANUAL` applied events and no `fallback-*` stage. I confirmed a REQUEST_CLOSE-only run without a fallback renders "not completed by callbacks". Mutants R1 and R2 are killed. R3 (relaxing the full-cycle condition) is not tested.

Over-claims and residual issues in the generated text:

- **Cause stated as established.**
  - Line 360 says the run-02 failure is "so `finalizeManual()` ran out of gas".
  - The design record itself says the mechanism is "not proven".
  - "the proxy withholds about 225k" is 200k + 25k intrinsic. The proxy withholds 200k.
- **Narrative not conditioned on the run's limit.**
  - If the gas-simulation file exists, the same sentence renders for any run, including "This run's callback gas limit was `2500000`... so finalizeManual() ran out of gas... changing it needed a separate owner decision". I confirmed this by rendering run 02's data with the limit patched to 2,500,000.
  - `test_gas_probe_and_the_runs_own_gas_limit_are_rendered` asserts that exact sentence for a 2.5M run.
  - It only renders if a run directory contains `diagnosis-finalize-gas-simulation.json`, which run 03's probe does not write.
- **Fallback claim without a fallback.** The "NOT achieved" line says "the epoch was finalized by a labelled manual fallback" whenever failures exist, even when no `fallback-*` transaction is in the summary.
- **Readback not conditioned.** The full-cycle "What this proves" text says "the Hook state is read back as `FINALIZED`" without checking `keeper.finalReadback`.

## E. CI workflow

PASS. Both new steps pass on a clean `git archive HEAD` with Python 3.12.6, `env -i PATH=<py3.12>:/usr/bin:/bin`, an empty HOME in the workspace, no `cast` or `forge` on PATH and no network (commands 10 and 11): 77 OK, 54 OK (skipped=3), 160 OK. `HOME` stayed empty. Caveats:

- The 3 skipped tests include the byte-for-byte calldata test, so CI never runs it (finding 8).
- `ubuntu-latest` was not exercised; I used macOS with Python 3.12.6.

## F. Re-review of the earlier review fixes

| Item | Verdict | Evidence |
|---|---|---|
| Nonce-guarded signing (`guarded_signing`) | **CONCERN** | The logic is right and tested: a moved nonce blocks every retry, deterministic failures never retry, and retries are bounded (P15 killed). `cast()` forces one attempt for signing, but a mutant that removes this (P16) survives. Weak points: it reads the `pending` nonce from a load-balanced public RPC, and there is no explicit-nonce guard or intent journal. A post-broadcast timeout aborts with a clear message, but a resume re-runs the unjournaled stage (a second RC deploy or faucet request). Bounded loss: 0.05 ETH and an orphan RC (finding 3). |
| Faucet-request journaling | **CONCERN** | The faucet transaction is journaled right after the send receipt, before the 25-minute credit wait. A resume waits and does not re-request. The reuse skip works. A window remains between broadcast and journal (finding 3). P20 survives. |
| `assert_cross_binding` | **PASS** | I ran it unmodified against the live run-02 RC, adapter and epoch. 12 of 13 checks matched. The one difference is `rc.subscribed` (paused), as expected. Getter names, argument order and lowercase handling are correct. It is untested in the suite (P17), and it does not assert the RC owner, `MAX_REQUESTS` or `remainingRequests` (only recorded by `readback`). |
| Reserve caps | **PASS** | Caps are 2e16 (adapter) and 3e18 (RC) and are checked before each deposit. They compare constants to constants and are therefore inert at runtime, and pinned by a unit test of the constants. |
| SIGTERM handling | **CONCERN** | SIGTERM and SIGINT raise `SystemExit`, so `finally` runs `wallets.cleanup()` and `fork.stop()`. The handler is installed after `Wallets()` but before `unlock()`, which is correct. SIGHUP (terminal closed during a 40-minute run) and SIGKILL are not handled, and the 0600 plaintext password files remain until a temp cleanup (finding 4). The handler is untested (P22). |
| Monitor label regexes | **PASS** | Both use `fullmatch` with bounded character classes. The hash is not validated against the label, but only the hash is used. Mutants M2 and M3 are killed. |
| Monitor flat/nested consistency | **PASS** | Conflicts raise `CanonicalError` (M4 and M5 killed). A non-dict `account` or `subscriptions` value is silently treated as empty (note 12). |
| Monitor deployer-check honesty | **PASS** | `deployer_check` is "checked" only when the MCP returned the `deployerSubscriptions` key. Otherwise "not-reported-by-mcp" plus a WARN finding. M6 and M8 are killed. |
| Monitor truncation | **PASS** | `subscriptionsTruncated` gives UNAVAILABLE (M7 killed). |
| Monitor health consistency | **PASS with gap** | `HEALTH_INCONSISTENT` (canPay true with positive debt) works but is unpinned (M9). |

### Spec-review findings (`HOOK-10-REACTIVE-GAS-SPEC-REVIEW-01.md`) and `c272dc3`

| # | Status in `c272dc3` | My assessment |
|---|---|---|
| 1 major, undisclosed 321,222 vs forwarded | Disclosed in the design record ("Open question recorded honestly"); a read-only probe was added | Partly. Disclosed and instrumented, but the mechanism is still unknown and `TESTNET.md` still states the cause as fact (finding 2). |
| 2 minor, simulation only a summary | "Limits of the retained run-02 simulation" added; the probe retains every step | Fixed for run 03. Run 02's file is unchanged by design. |
| 3 minor, cost claims, reserve cut | Prices restated from observed data; adapter reserve restored to 0.005 ETH | Fixed. I re-derived the 2 gwei figure (A). |
| 4 minor, RC per-tick | 0.0138 per tick, about 36 ticks | Fixed and verified. |
| 5 minor, wording | The three statements corrected; the status line names this review | Fixed. |
| 6 minor, test strength | Added the Python/Solidity cross-check, a preflight gate test, a `merged_parameters` test and the cap boundary | Mostly. The gate minimum, `run_live` recording and gate wiring beyond preflight remain unpinned (P6, P8). |
| 7 minor, report not run-03 ready | `run-NN` glob and headings added | Partly. The hard-coded narrative remains (D). |
| 8 minor, stale text | Pointers added to the v1 spec, the filter design and spec row A13 | Partly. `README.md:534` still says "the frozen 600000 callback gas limit" for a run-02 description with no mention of the raise (note 11). |
| 9 note, scope | The decision record now covers the reserves, the gate, CI and the report | Fixed. |
| 10 and 11 notes | Intrinsic-gas accounting and the HOME caveat were noted | Acknowledged. |

## Findings

1. **Major. `gas_probe` is untested and not robust, and its outputs can mislead.** It is the run-03 decision evidence.
   - **No unit test calls it.** Mutants P12 (bisection step), P13 (`valid` forced True) and P14 (grace wait removed) all survive.
   - **`ok` is a weak signal.** It records `eth_call` success only. A FINALIZED Hook, `NOT_DUE`, and a non-gas revert such as `ObservationIncomplete` are indistinguishable from a real finalize (command 18). The grace period is hard-coded as 30 s.
   - **Narrow validity flag.** `valid` ignores the proxy-level `status`, and the phase is read before the wait, not after.
   - **Bisection crashes on non-monotone results.** A `max()` over an empty set raises `ValueError`, which is uncaught (no file, no warning).
   - **Fix:** read `callbackGracePeriod` from `getConfig()` and assert `lastObservedAt == observationEndsAt` before probing. Run the adapter-level probes through `eth_simulateV1` and keep each result's logs (applied versus ignored versus nothing). Add `status` and a conclusive flag to `valid`. Handle non-monotone results by recording them. Add unit tests with a stubbed RPC that cover monotone, non-monotone, all-pass, all-fail, finalize-lands-mid-probe and NOT_DUE cases.
2. **Major (disclosed, open). The failing run-02 finalize did not exhaust the gas the proxy forwards, and the cause is still not shown.**
   - A `0xfe` (INVALID) adapter simulated through `deliverCallback` at 600,000 uses 421,983 gas gross. The real failing delivery used 321,222. That leaves about 100k of forwarded gas returned unburned. The callee therefore reverted with about 100k left rather than running out of gas.
   - The sharp adapter-level threshold at 1.5M to 1.75M still points to gas. The mechanism is not proven.
   - The probe races the next cron tick and is advisory.
   - **Fix:** before run 03's finalize tick, replay the delivery on an owned local Anvil fork of the current Sepolia head, with the Hook CLOSING past grace and the validator impersonated, at 600,000 and 2,500,000, using `--trace`. Keep the frame-level gas trace. Make the proxy-level probe a documented pre-tick step. Do not call run 03 successful until a callback-driven finalize is on chain.
3. **Minor. Signing retry safety depends on a public load-balanced nonce read, and a post-broadcast failure leaves no intent journal.**
   - `guarded_signing` compares the `pending` nonce. If a transient error follows a broadcast and the nonce read is stale, a retry could double-send.
   - After a post-broadcast failure the runner aborts correctly, but the stage is unjournaled, so a resume re-runs it (a second faucet request, or an orphan RC that is subscribed and unpaused).
   - The loss is bounded to testnet funds (0.05 ETH per faucet request) and an orphan RC that accrues Lasna debt.
   - **Fix:** journal the intended nonce before each send. Pass an explicit `--nonce` so a retry cannot be included twice. Add a unit test that the attempts-forced-to-1 behaviour (P16) holds.
4. **Minor. Password files are left on SIGHUP or SIGKILL.** Only SIGTERM and SIGINT raise `SystemExit`. A closed terminal during the 30-minute `await_callbacks` leaves the 0600 plaintext password files in a 0700 temp directory. **Fix:** also handle SIGHUP, register `atexit`, and test the handler (P22).
5. **Minor. `--gas-probe`, `--collect`, `--summary` and `--verify` unlock the Keychain without needing it.** `main()` calls `wallets.unlock()` before any branch. **Fix:** unlock only for `--live`, `--fork`, `--fallback`, `--pause` and `--finish`.
6. **Minor. Non-`LaneError` exceptions skip the "RC may still be subscribed" warning.** `Rpc.call` raises `URLError` or `TimeoutError`, `delivery_calldata` raises `CalledProcessError`, and the bisection can raise `ValueError`. None are caught, so a network error during `await_callbacks` prints a traceback and no warning while the RC keeps being billed. **Fix:** catch `Exception` in `main()`, print the same `--finish` warning, and convert the RPC errors to `LaneError`.
7. **Minor. The proxy overhead assumption is not checked at run time.** The preflight pins only the proxy's shell runtime hash. The proxy is an upgradeable EIP-1967 proxy, so its owner can change `_extraGas` and `_maxChargeGas`. **Fix:** in `keeper_preflight` assert `_extraGas() + _maxChargeGas() <= PROXY_RESERVED_GAS` (read-only), and record the implementation address.
8. **Minor. Test gaps beyond the probe.**
   - **Survivors:** P6, P8, P16, P17, P19, P20, P22, R3, R4, R5, R7, R9 and M9.
   - **CI skips the headline test:** the byte-for-byte `delivery_calldata` test skips on a runner without `cast`, so CI never runs it.
   - **Fix:** add an injected-transport `assert_cross_binding` test, a `run_live` recorded-parameters test, boundary tests for 100,000, and report tests for REQUEST_CLOSE-only and for a per-run limit. Make `delivery_calldata` pure Python (ABI encoding by hand) or install Foundry in the Python job.
9. **Minor. The deployed RC's gas limit is never read back from chain.** The runner trusts the Python constant, the working-tree source and the cross-check test. **Fix:** in `collect` or `verify`, assert every `rcRequests[*].gasLimit` equals `CALLBACK_GAS_LIMIT`, or compare the deployed runtime hash with the local build artifact.
10. **Minor. The generated report has hard-coded narrative.** See D. The failure-cause sentence is not conditioned on the run's limit and is pinned by a test for a 2.5M run. The "labelled manual fallback" and "read back as FINALIZED" statements are unconditional. **Fix:** condition each on the recorded data, and soften "ran out of gas" to the best-supported cause until run 03 shows the mechanism.
11. **Note. Stale or imprecise text.** `README.md:534` still presents "the frozen 600000 callback gas limit" with no mention of the raise. `docs/agents/REACTIVE-IMPLEMENTATION.md` (v1) lines 91, 301, 589 and 655 still say 600000, covered by the superseded note. `TESTNET.md` says "about 225k withheld" where the proxy withholds 200k.
12. **Note. Monitor leniency.** A non-dict `account` or `subscriptions` value in the health response is treated as empty rather than malformed.
13. **Note. Pre-existing billing vector, not worsened by this change.** An attacker-controlled RC can request callbacks to the adapter and bill its reserve at about 0.2M fee units each (A). The manual fallback and `depositTo` recover from the resulting debt.
14. **Note. `verification/reactive-gas-fix/ci_forge.sh` is not portable.** It hard-codes `/Users/aaryanguglani/...` and uses `--offline`, which the real CI step does not. It is evidence, not CI.

## What I could not verify

- Any validator-side behaviour at a 2.5M callback (run 03 only).
- The mechanism behind the 321,222-gas failure (the Hook is FINALIZED, and `publicnode` is not an archive node).
- `ubuntu-latest` itself (I replayed with Python 3.12.6 on macOS).
- The Lasna `react()` cost at a 2.5M `gasLimit`.
