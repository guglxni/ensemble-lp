# HOOK-6 demo repair 03 — final HOOK-5B evidence-library rebind

## Resolution

The S01 repair added `DirectExitEvidenceLib` to the Router link graph. The demo now explicitly deploys that fifth library in `library-direct-exit-evidence`, captures its artifact, authenticates its deployment receipt and runtime, and includes it in the exact library/runtime/artifact sets. Router link assertions derive matching nonzero creation/runtime counts from the captured artifact rather than hard-coding a historical count.

The exit-library evidence regression now covers removal of either `DirectExitLegacy` or `DirectExitEvidenceLib`. Documentation reflects the five-library, 12-artifact bundle. No evidence JSON was hand-edited; the final bundle was regenerated through actual owned Anvil execution.

## Final execution

- **33/33 receipts** replayed successfully.
- **55/55 historical readbacks** matched.
- **40 blocks plus genesis** authenticated.
- **12/12 named runtimes** recomputed from the exact 12-artifact SHA-256 bundle and replayed.
- Five explicitly deployed libraries; Router **10 creation links and 10 runtime links** verified from its artifact.
- Hook remains AFTER_SWAP-only.
- **17/17 demo regressions** passed, including library metadata swaps, named runtime swaps, falsified Router creation metadata, missing exit-library evidence, raw/decoded mutations, and Anvil cleanup.
- Offline verification passed with current source hashes. No Anvil process remained.

## Final identities

- Hook: `0xb431817706030353b0d299da07499E7842Ec4040`
- PoolId: `0xb66b8a6309c916263eb6561b4abf8f6e2eb2a9100b24c44732d5dc6be9a78612`
- Evidence SHA-256: `0b548bb18e3d1bf2beefa75c4ace5319a5028b778b51b69677aef4c546baccbb`
- Replay report SHA-256: `cf2ed1ff8e82b99d3a6c4b675683001dcc06e394334d698815759afed53ff499`
- Runner SHA-256: `d705ec0286b5e3b8b9b851ba1cba0e1d7901113efebcf18df4a99322fe456d03`
- Regression test SHA-256: `8adb37ebd881018ca5365716ed120442af97b7d0b14c096779f65baa5728b151`

This is local core-lifecycle demo evidence only. It does not simulate Vault deposits/exits and is not production security, testnet deployment, economic, publication, or submission approval.
