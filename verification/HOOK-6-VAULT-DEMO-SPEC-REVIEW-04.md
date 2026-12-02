# HOOK-6 Vault Demo Specification Review 04

## Verdict

**PASS**

- CRITICAL: **0**
- IMPORTANT: **0**
- MINOR: **0**

No specification, quality, security, or reproducibility finding remains open in the reviewed candidate. This is a fresh execution-based review, not acceptance of the historical spec03 report or the candidate's self-reports.

## Scope and binding inputs

Repository: `/Users/aaryanguglani/Projects/ensemble-lp`

- Review manifest: `verification/HOOK-6-VAULT-DEMO-REVIEW-MANIFEST-04.json`
  - SHA-256: `54139a18f8e95301e0e41993cbd19f4edf458335ee243260938fff1c867df895`
  - Independently recomputed **84/84** file hashes: all matched.
- Accepted HOOK-5B production manifest: `verification/HOOK-5B-REVIEW-MANIFEST-03.json`
  - SHA-256: `3daf8c947536f39d5f76e47afa93a3c298d0c34d0a1e94ecc26dad634605c4be`
  - Independently recomputed **47/47** production hashes: all matched.
- Four HOOK-6 core controls also matched the review manifest:
  - `protocol/script/VaultDemo.s.sol`: `27d3b77e22fc5bc48adcad21f76f4a3068e4a9f0feca9035c6479bd710682fae`
  - `protocol/test/fixtures/VaultDemoNegativeAdversaries.sol`: `58e3e058a4ef91dbadaae6f9eafa2106d1851ccd5bca9f7e8b514b49e6f7a8ca`
  - `protocol/test/integration/VaultDemoGas.t.sol`: `c2acc5a1f9424ed5386b10e9a9b4cde3c99e80797c07405261776f5c0c633b7d`
  - `protocol/test/integration/VaultDemoNegative.t.sol`: `590a483be212d58a071470b88f6582bd7cb5c5673b8eb73a9343953d2ae3612f`
- Repair receipt: `verification/HOOK-6-VAULT-DEMO-TOOLING-REPAIR-02.md`
  - SHA-256: `f5526d6eeb293c8fd7d1e504821b50469d568713e57f8a4439162ba4ca331b65`
- Prior FAIL review: `verification/HOOK-6-VAULT-DEMO-QUALITY-REVIEW-02.md`
  - SHA-256: `56711f4f0498e8bb691152b83b5574fc751ce28ea2bc350c28bf2c3c05eab284`

Tools used: Forge/Anvil `1.6.0-dev` (stable `1.5.1`), Python `3.14.3`, and `eth_abi 5.3.1`. All chain execution was against owned loopback Anvil instances. No external RPC, wallet, deployment, Git operation, or candidate edit was used.

## Build and test execution

All commands below were actually executed against the manifest-bound tree.

| Check | Independent result |
|---|---|
| `forge test --json --offline` | **288/288 passed**, 0 failed, 15 suites; identities matched the canonical report |
| `forge fmt --check` | exit 0 |
| `forge build --force --sizes --offline` | exit 0; size table produced |
| `python3 -m unittest tools.vault_demo.test_local_vault_demo -v` | **77/77 passed** |
| `python3 -m unittest discover -s tools/tests -v` | **77/77 passed** |
| `python3 -m unittest tools.demo.test_local_demo -v` | **17/17 passed** |

Forge JSON SHA-256: `b737f844eb6aa1307164ea3702397c474d169d5776b3aa617e5d73db8e692de1`.

Forced-build/size log SHA-256: `63dc299c1a7d1092f3936b721ad25e5a96257841dded0f5f6c823627169b8ef1`.

## Offline verification and fresh replay

The public `verify` entrypoint returned exit 0 for each of:

1. `demo/vault/evidence.json`
2. `demo/vault-replay/evidence.json`
3. A newly created replay under the owned scratch directory

Each verification reported the same semantic counts: 37 stages, 75 transactions, 75 receipts, 165 logs, 791 readbacks, 84 blocks, 16 deployments, 16 runtime records, 6 libraries, 36 negative results, and 26 operation-gas labels.

The new replay was then independently verified offline. Its report had `status=success`, `semanticComparison=true`, `externalRpcUsed=false`, and `processGroupReaped=listenerGone=logClosed=true` with Anvil return code 0. The fresh output root was mode 0700 and the evidence file mode 0600.

- Original evidence SHA-256: `022e8cce1756b71ea8a94a45c41ec1ce44379509441d5a72bb05522fbaa0b56c`
- Canonical replay evidence SHA-256: `1147c081faac27f081e7f500ce7ae838471b5d365c4efc11b69daf5f65c353b0`
- New fresh replay evidence SHA-256: `db9beb025f33a8f631d0bfb1b8569aa643f40d738fb2d4a7e8d86c9e637ecf22`
- New fresh replay report SHA-256: `98fef5939cc31186a3e303f397de6607c1093dca18a7938e91fdd828d733b297`

An independently written recursive comparison, rather than the runner's comparison routine, found:

- Original versus canonical replay: **0 normalized evidence differences** and all normalized Forge logs equal.
- Original versus new fresh replay: **0 normalized evidence differences** and all normalized Forge logs equal.
- The new replay had 4,429 raw differences, fully classified as 3,468 transport fields, 865 RPC request IDs, 90 raw wall-clock log hashes, 5 process identity/log-name fields, and the run/replay mode field. **Zero unexpected raw differences** remained.

## Complete fresh mutation matrix

The complete matrix was rerun with `--jobs 64` against a copied input tree under owned scratch storage. The command exited 0.

Fresh report: `mutation-input/mutation-report.json` under the review scratch directory.

Fresh report SHA-256: `1bbf086236b1f34527ddf572f61116140997a15413791f7c6e90785b8dd50639`.

Independent parsing of every case record, not just the report summary, established:

- generated = attempted = executed = passed = **14,706**
- skipped = **0**
- categories = **188**
- unique case names = **14,706**
- `caseIndex` identities were contiguous from **0 through 14,705**
- pre-owned-chain rejections = **14,702**
- post-owned-chain comparisons = **4**
- every pre-chain case had nonzero verify and replay exits and its expected reason in both errors
- no pre-chain case started an owned chain
- every post-chain case had the required accept/reject exits and complete process-group, listener, and log cleanup
- `externalRpcUsed=false`
- `scratchCleanup=true`, and the mutation scratch directory was absent after completion

The four post-chain controls behaved as specified:

| Control | verify | replay |
|---|---:|---:|
| unchanged benign control | 0 | 0 |
| wall-clock-only benign control | 0 | 0 |
| chain-coherent raw-plus-decoded mutation | 0 | 1 |
| arbitrary Forge content with honestly recomputed hashes | 0 | 1 |

Independent mutation-audit record SHA-256: `1223ee14d333e5ab2055d6dabb52e0a348fabe20fcbdb2dcbf46a5ceb593d87e`.

## Adversarial reproduction of the five repaired findings

A separate public-entrypoint probe suite completed **24/24** checks with zero failures. Probe result SHA-256: `3ad0edaf252de45d29ad62c3c5466942bc373aeb293b25c8cd5523c855f191d2`.

### 1. Descriptor-relative filesystem containment and process cleanup

- A parent-directory swap at the final artifact read was triggered. Verification still read the original descriptor-held artifact, exited 0, and left the external sentinel artifact unchanged.
- A parent-directory swap during a new artifact write was triggered. The external directory retained only its sentinel; no external artifact was created.
- A parent-directory swap during atomic replacement was triggered. The external directory again retained only its unchanged sentinel.
- A preexisting mode-0777 output root was rejected before an Anvil log or process was created.
- A forced mutation-CLI timeout reaped both a real child and grandchild. The normal-completion control also reaped both.

### 2. Fresh owned output root

The preexisting world-writable root probe failed closed with `fresh owned 0700 output root required; preexisting root rejected`. The successful fresh replay separately demonstrated the required 0700/0600 modes.

### 3. Forge gas and log normalization

- Changing whole-test gas while honestly recomputing raw and normalized command hashes was rejected by both verify and replay with `operation gas semantic log hash mismatch`.
- Changing negative JSON gas while recomputing its raw and normalized hashes was rejected by both with `negative semantic log hash mismatch`.
- Adding arbitrary non-wall-clock text and JSON log content with all dependent hashes honestly recomputed passed offline verification but was rejected after the owned chain with `fresh raw/semantic replay mismatch at commands[1].normalizedStdoutSha256`; cleanup was complete.
- Changing only explicit wall-clock durations passed both verification and fresh replay with zero semantic deviations.

### 4. Port, PID, readiness, and transport binding

Ports 1 and 65536 were rejected before chain start. Coordinated command/readiness URL-port changes, coordinated PID/process-group changes, a transaction transport change, and a readback transport change were all rejected before chain start with the expected transport error. No replay output root was created for these pre-chain failures.

### 5. Exact source, log, and schema controls

The following all failed closed in both verify and replay before chain start:

- wrong source root
- removal of `EnsembleEpochController.sol`
- unknown source key
- unknown artifact-hash key
- `accounts.unlocked=false`
- duplicate log identity
- unknown log annotation key

## Twelve repaired library-removal fixtures

The fixtures were inspected and directly applied. Transaction removal renumbers dependent identities so the case is not shadowed by an identity/order error. Receipt removal deliberately leaves the former consumer dangling at `missing-<receipt-id>` so it reaches the deployment-receipt oracle.

All 12 fresh matrix cases had verify exit 1 and replay exit 1 with the intended reason:

| Library | Transaction-removal oracle | Receipt-removal oracle |
|---|---|---|
| ForecastValidation | `deployment transaction binding mismatch ForecastValidation` | `missing deployment receipt ForecastValidation` |
| FiveRangeAllocationExecution | `deployment transaction binding mismatch FiveRangeAllocationExecution` | `missing deployment receipt FiveRangeAllocationExecution` |
| DirectExitExecution | `deployment transaction binding mismatch DirectExitExecution` | `missing deployment receipt DirectExitExecution` |
| DirectExitLegacy | `deployment transaction binding mismatch DirectExitLegacy` | `missing deployment receipt DirectExitLegacy` |
| DirectExitEvidenceLib | `deployment transaction binding mismatch DirectExitEvidenceLib` | `missing deployment receipt DirectExitEvidenceLib` |
| DirectExitComparatorMath | `deployment transaction binding mismatch DirectExitComparatorMath` | `missing deployment receipt DirectExitComparatorMath` |

A separate direct application of all 12 fixtures also reached those exact oracles; none was shadowed by `identity/order mismatch`.

## Independent semantic spot checks

These checks decoded or recomputed evidence independently of the validator's annotations:

- Raw `swapExactInput((address,address,uint24,int24,address),bool,int256)` calldata, selector `f2891293`:
  - `S15.e1.feesSupport:swap1`: `zeroForOne=true`, `amountSpecified=-1000000000000000`
  - `S25.e2.fees:swap2`: `zeroForOne=false`, `amountSpecified=-100000000000000000000`
- K0 vectors `(actualMint, syntheticMint, actualRemainder, syntheticRemainder, actualSupply, benchmarkSupply)`:
  - inception: `(100, 100, 0, 0, 100, 100)`
  - non-divisible deposit: `(90, 90, 100, 100, 190, 190)`
  - later deposit: `(32, 33, 188, 121, 126, 128)`
  - fresh generation: `(2, 2, 0, 0, 2, 2)`
- Receipt edges:
  - exact partial: available/applied, synthetic withdrawal remainder 0, supplies `(94,95)`
  - quarantine: unavailable/not applied, synthetic withdrawal remainder 117, supplies `(123,128)`
  - retirement: unavailable/not applied, synthetic withdrawal remainder 22, supplies `(0,0)`, `exactClosure=false`
- All nine recorded consumer/library edges matched independently counted creation and runtime link references.

Independent semantic-check record SHA-256: `65fa39a2cb1f9b92de2fe78bd640be97740c89b7a22722b00c289d3dabbfaa60`.

## Final state

- Final manifest recheck after all execution and probes: **84/84 matched**.
- Final accepted-production recheck: **47/47 matched**.
- Mutation scratch directories were absent and no review-owned Anvil, Forge, or runner process remained.
- No production, specification, tooling, evidence, or deployment file was modified to obtain this verdict.
- This PASS is limited to the local HOOK-6 demonstration and its offline/fresh-Anvil evidence. It is not a testnet/mainnet deployment approval or an external-RPC claim.
