# HOOK-5B Repair 02 — retained stateful cross-flow receipt

**Status: test-only repair evidence; repair-local specification re-review PASS. Independent specification acceptance and then quality/security review remain required.** This receipt makes no production-defect, deployment, user-funds availability, economic, publication, or submission claim.

## Binding inputs and scope

- Design: `verification/HOOK-5B-DESIGN.md`, SHA-256 `90275b07ccd46bfd0ea6b80f1a4995d124f7db3daadf865ea2242d63e36d3ef4`.
- Failed specification review: `verification/HOOK-5B-SPEC-REVIEW-02.md`, SHA-256 `5d3480109863601a19a2138d1c8d767015fbf269f96292160ff85fe8d2880742`.
- Review manifest: `verification/HOOK-5B-REVIEW-MANIFEST-02.json`, SHA-256 `d938e01a1cd81ff55a87b1620dcfca11f478e90b6680e913ebc72485d7cbe7a3`.
- Sole retained repository test addition: `protocol/test/integration/DirectExitCrossFlow.t.sol`.
- Sole retained repository receipt addition: this file.
- Owned pre-change test, temporary-mutation target, and hashes: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook5b-repair02/owned-backup/`.
- All 45/45 manifest files matched before the repair and after every final gate. No production source, existing test, fixture, demo, tool, document, manifest, dependency, or configuration bytes changed finally.
- No root Git, network, RPC, deployment, credential, publication, or submission action occurred. Demo regressions used their existing owned local fixtures only.

## Retained real-Vault continuous vector

`DirectExitCrossFlowTest` inherits `DirectExitTestBase` without overriding `_createVault`, so `setUp` deploys the production `EnsembleVault`. The test calls only public Vault/Router/token flows and public evidence reads. It contains no test-only Vault storage setter, `vm.store`, or comparator-state injection.

All amounts below are token atoms or quoteAtomic as identified. Deposit residues and synthetic withdrawal remainders are quoteAtomic-times-share values in their respective actual/synthetic share units; `actualWithdrawalResidue` is per-exit quoteAtomic at the included mark.

| Step | Public transition and exact evidence | Post-state assertions |
|---|---|---|
| Inception | `deposit(50,50,100)` at marks `1/1`; actual/synthetic mint `100/100` | Supply `100/100`; cash and basket `50/50`; generation 1; available |
| Non-divisible deposit | `deposit(30,76,90)` at marks `2/1`; pre-NAV/supply `150/100` for both domains; flow `136`; mint `90/90`; residues `100/100`; identity `136*100 = 90*150 + 100` | Supply `190/190`; cash and basket `80/126`; accumulators `100/100`; generation/inception unchanged; available |
| Exact-proportional partial | `exit B=96,T=190,nonce=0,support=0` at marks `1/1`; payout `40/63`; `E=104`, `F=103`, actual residue `1`; synthetic burn `95`, remainder `0`; identity `103*190 = 95*206`; `EVALUATED`, applied | Actual/synthetic supply `94/95`; cash and basket `40/63`; both accumulators remain `100/100`; available; non-exact partial closure flag |
| Later residue-producing deposit | `deposit(17,19,32)` at marks `1/1`; actual pre-supply/NAV `94/103`, synthetic `95/103`; flow `36`; mint `32/33`; residues `88/21`; identities `36*94 = 32*103 + 88` and `36*95 = 33*103 + 21` | Supply `126/128`; cash and basket `57/82`; accumulators exactly `100+88=188` and `100+21=121`; same generation/inception; available |
| Evaluated rejection | `exit B=3,T=126,nonce=1,support=1` at marks `1/1`; technical payout `1/1`; `E=3`, `F=2`, actual residue `1`; synthetic burn `1`, remainder `117`; identity `2*128 = 1*139 + 117`; `EVALUATED`, not applied | Technical supply/cash become `123` and `56/81`; synthetic basket/supply remain `57/82` and `128`; accumulators remain `188/121`; sticky unavailable; preview and deposit both revert `ComparatorUnavailable` without supply/token mutation |
| Full retirement | `exit B=T=123,nonce=2,support=2`; payout `56/81`; `E=F=137`, actual residue `0`; synthetic burn `126`, remainder `22`; identity `137*128 = 126*139 + 22`; `EVALUATED`, not applied | Retirement operation/generation/inception bind correctly; before and after-attempt snapshots preserve basket `57/82`, synthetic supply `128`, and historical accumulators `188/121`; `exactClosure=false`; active cash/basket/supply/accumulators/hash clear; generation 1 inception history remains |
| Fresh inception | `deposit(1,1,2)` at marks `1/1`; mint `2/2`; zero residues; new hash | Generation 2; supply `2/2`; cash and basket `1/1`; active accumulators `0/0`; available; generation 1 historical inception still readable |

The test also asserts exact holder share balances, ALICE token deltas, Router token balances, technical pre-cash/residuals, receipt supply/generation/inception, availability, and retirement evidence at every corresponding step. Full retirement returns all generation 1 principal to ALICE before the fresh deposit.

## First-pass and mutation-sensitivity evidence

The implementation was already working, so no behavioral RED is claimed.

1. `first-pass.log` stopped at a Solidity literal-overload compile error before test execution. Explicit `uint256` oracle types fixed this harness error.
2. `first-meaningful.log` executed the real flow but exposed a test-only memory alias between `openingMark` and `depositMark`; production coherently returned `E=144,F=143,residue=1` at the aliased `2/1` mark. Separate mark construction fixed the fixture.
3. `first-pass-green.log` reached the later rejection but used `B=2`, which pays `0/1` and fails the test's `1/1` min-out. `B=3` supplies the intended `1/1` payout and unchanged synthetic vector.
4. `first-pass-green2.log` is the first valid complete run: **1 PASS, 0 failed, 0 skipped**, test gas `2,642,787`. This is test-strengthening PASS, not behavioral RED.
5. Bounded mutation control: temporarily changed only `DirectExitComparatorMath.sol` positive-flow validity from `syntheticBurn != 0 && syntheticRemainder == 0` to `syntheticBurn != 0`. `mutation-red.log`: the continuous test **FAILED**, proving sensitivity to acceptance of a nonzero synthetic remainder.
6. Restored the exact guard immediately. `restored-green.log`: **1 PASS**. Byte comparison against the owned backup passed for both the production library and pre-existing comparator test. No production mutation remains.

Evidence log SHA-256 values:

- First valid PASS `first-pass-green2.log`: `047d7b67b9dc4dd698b5142ec467552cc7f29efb8ce1f763a5c166c995fb7ad7`.
- Mutation RED `mutation-red.log`: `c00fc25379a77b1ac8bf6c28eee3700f7c89aebcc0a0fc6e24d0b632648737b9`.
- Restored PASS `restored-green.log`: `d9f384142fbc44f92a01eba670b9750170947e78cb4e88c9429242ded90e046f`.

## Final verification gates

Forge commands ran from `protocol/` with Foundry `1.5.0-stable`, Solc `0.8.26`, offline. Python commands ran separately from the repository root with Python `3.12.6`.

| Gate | Exact command | Result |
|---|---|---|
| Baseline Forge JSON | `forge test -vvv --json --offline` | **254 unique Success**, 0 failed/skipped/duplicates; exact manifest identity set |
| Final Forge JSON | `forge test -vvv --json --offline` | **255 unique Success**, 0 failed/skipped/duplicates |
| Identity preservation | programmatic baseline/final comparison | **254/254 preserved**; exactly one expected `DirectExitCrossFlowTest` addition; 0 missing/unexpected |
| Formatting | `forge fmt --check` | PASS, empty output |
| Forced sizes | `forge build --force --sizes --offline` | PASS; **124 files**, Solc 0.8.26; existing warnings retained |
| Python helpers | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/tests -v` | **77/77 OK**, including 18 math-fixture tests |
| Demo regressions | `PYTHONDONTWRITEBYTECODE=1 python3 tools/demo/test_local_demo.py -v` | **17/17 OK** |
| Normal operation gas | `forge test --match-contract 'DirectExitGas|DirectExitMixedDecimalTest' -vv --offline` | PASS; **33 labels**, every value exactly matches Repair 01 |
| Separate gas report | `forge test --match-contract 'DirectExitGas|DirectExitMixedDecimalTest' -vv --gas-report --offline` | PASS; same **33 labels**, every value exactly matches Repair 01 |

Final evidence digests:

- Baseline Forge JSON: `65a3847abeb058f1c2470ec44c38999c7fe70a3e94ab08af9963b5b92f88f4af`.
- Final Forge JSON: `9ec419487dca10bebe3c33538ee598e311666441da54255a5fade25d9dee189c`.
- Final sizes log: `82c1b452529ecb1e68fb69e3b673e0169890707485a9b0271de0a6e799262dc9`.
- Formatting log (empty): `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- Python 77 log: `1f7346d014d53d1e600d0cd78733a12506f80e4a98bd076bd360196afca24487`.
- Demo 17 log: `fbeb6d12c428919a37051c232645e7973f6b7e2d2a8fa67ee606869182cd3e64`.
- Normal gas log: `6ec931555a8c8f3248d350c1d57a8e957f2c82a1155de681ff94889107acffb3`.
- Gas-report log: `de92f1025662969e4776da3885517e4885fb64c21d59943d9a73fba6694452ef`.

Machine-readable identity, size, gas, manifest, and hash readbacks are retained beside the logs in `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/hook5b-repair02/`.

### Forced runtime sizes

Programmatic artifact readback matches every table value after normalizing link placeholders.

| Artifact | Runtime bytes | EIP-170 margin |
|---|---:|---:|
| EnsembleHook | 24,318 | 258 |
| EnsembleRouter | 24,095 | 481 |
| EnsembleVault | 24,064 | 512 |
| DirectExitEvidenceLib | 8,940 | 15,636 |
| DirectExitExecution | 15,258 | 9,318 |
| DirectExitLegacy | 15,063 | 9,513 |
| DirectExitComparatorMath | 2,927 | 21,649 |

The forced build is not warning-free: existing compiler mutability and Forge lint warnings/notes remain. No warning or check was suppressed for this repair.

## Final hashes and specification re-review

| File | SHA-256 |
|---|---|
| `protocol/test/integration/DirectExitCrossFlow.t.sol` | `087a61b3ce945d354e3f24a21fa07e0e99984e96afcabef2216227a355537d88` |
| `protocol/test/integration/DirectExitComparator.t.sol` | `8172bb3c8b8f6ed6c9c575fb01c3dda04ce06284e24f1bd811b1a7f0e791ee89` |
| `protocol/src/libraries/DirectExitComparatorMath.sol` | `27c598b32f2ff36221494cd137526bb1168273c24f16877a8b72cc6c0523331b` |
| `protocol/src/EnsembleVault.sol` | `f2d35e1c03e9a10e281464fee00faa291826dce6bbc7b0b953fe404a36c02585` |
| `protocol/src/EnsembleRouter.sol` | `e6d61cd26978810fd18e1b98c0b9e0cca5fa0391b75c4a200aeba700b4aee247` |
| `demo/local/evidence.json` | `0b548bb18e3d1bf2beefa75c4ace5319a5028b778b51b69677aef4c546baccbb` |

Fresh repair-local review of the final formatted test against design §11.2 `test_crossFlowDepositAccumulatorsIgnoreWithdrawalResidues` and §14 gate 3 found the complete ordered sequence present and executed. It specifically verified the nonzero actual residue on an exact partial, unchanged deposit-only accumulators on both partials, independent later-deposit residue additions, nonzero synthetic remainder on evaluated rejection with technical success, sticky deposit blockage, non-exact retirement with historical scaled evidence, active clearing, and fresh generation inception. The review found no remaining S02 retained-coverage gap and no production change to review.

This is not independent specification acceptance or quality/security approval. Those reviews must run in that order on the exact final bytes. Integrated Vault/exit demo evidence, authenticated production marks/oracle, target-chain/token runtime, linked deployment addresses/runtime, economic approval, deployment, publication, and submission remain separately gated.
