# HOOK-0 — actual v4 toolchain evidence

## Scope

Created `protocol/` as the actual local Solidity track after the user redirected work away from further synthetic-console hardening. No deployment, transaction, publication, Git root, or event submission occurred.

## Verified inputs

- Foundry `1.5.0-stable`, tool commit `1c57854462289b2e71ee7654cd6666217ed86ffd`.
- `Uniswap/v4-core` exact commit `bea7f6d1c11cd5dc4f0d5151ffa37a1c239feee6`: GitHub identity/API commit and detached local HEAD matched; recursive submodules initialized; status clean.
- `foundry-rs/forge-std` exact commit `15b2df92a05d4d2f76a06653872fefb287e0e01c`: GitHub identity/API commit and detached local HEAD matched; status clean.
- Exact nested revisions and per-file license boundary are recorded in `protocol/dependencies.lock.json` and `protocol/NOTICE.md`.

## Harness RED/GREEN

1. Wrote `test/Toolchain.t.sol` before remappings. `forge test --match-path test/Toolchain.t.sol -vvv` failed with the expected unresolved `v4-core/src/...` imports (Foundry auto-remapping produced `src/src`). Log: scratch `ensemblelp-toolchain-red.log`.
2. Added explicit `remappings.txt` and reran the same command.
3. Actual result: 65 files compiled with Solc `0.8.26`; two tests passed, zero failed/skipped. The tests verify `AFTER_SWAP_FLAG == 1 << 6` and deploy the pinned `PoolManager`, checking nonempty bytecode and initial owner. Log: scratch `ensemblelp-toolchain-green.log`.
4. `forge config --json` confirmed Solc `0.8.26`, Cancun, via-IR true, optimizer 200, FFI false.

## Installation pitfall resolved

`forge install --no-git` first failed from the parent root, then installed without intact top-level/nested Git metadata when run inside `protocol/`. That generated directory was moved to scratch and replaced with exact fail-closed `gh repo clone` checkouts, detached commits and recursive submodule verification. The incomplete snapshot is not a product dependency.

## Boundary

This is a real pinned-v4 compile/execution harness only. It is not yet an EnsembleLP hook, position integration, economic result, security approval, deployment, or eligible submission.
