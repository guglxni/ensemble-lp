---
name: ensemblelp
description: Implement and verify forecast-scored Uniswap v4 vaults.
version: 0.1.0
author: Aaryan Guglani (guglxni), Hermes Agent
license: UNLICENSED
platforms: [macos, linux]
metadata:
  hermes:
    tags: [uniswap-v4, liquidity, mechanism-design, solidity]
    related_skills: [test-driven-development]
---

# EnsembleLP

Use this project-local playbook when implementing the forecast-scored liquidity design in this workspace. It is not a registered global Hermes skill and it does not assert that a registry, license grant or executable already exists.

## When to Use

Use when editing EnsembleLP contracts, accounting, fixed-point math, keeper/callback adapters, evidence replay or its verification UI. Use only for this workspace and the confirmed working design.

Do not use for unrelated AMM work, live funds, autonomous mainnet execution, promise of yield, untrusted code evaluation or modifying global user configuration. The project-local file is not automatically discovered by a fresh agent unless its tool supports this location; otherwise read it explicitly with `read_file`.

## Prerequisites

Read `docs/EVIDENCE.md`, `PRD.md`, `REQUIREMENTS.md`, `docs/CONTRACTS.md`, `MATH.md`, `SECURITY.md`, and `PLAN.md` first. In this run, host approval expired for the requested `AGENTS.md` and `CLAUDE.md` writes; neither file was created and neither is substituted through an alias. If one later becomes legitimately present, read and honor its actual scope. The wallet signer, API keys, RPC secrets and Project ID belong to the user, not this skill. Document and use environment variable names only, never credentials.

The future build stack is Solidity/Foundry and a chosen web/data environment; consult `docs/DEPENDENCIES.md`, `docs/REPO-INTEGRATIONS.md` and `docs/API-INTEGRATIONS.md` before selecting an exact version. Absence of a local clone is intentional in the specification state.

## Procedure

1. Establish the user's requested change and the existing base and working-tree state. Completion: exact target scope, inherited edits and installed binaries/tool paths are known.
2. Define or load the owning requirement and shared-types entry. Completion: no second meaning, unit, duplicate time basis or incompatible callback is introduced elsewhere.
3. For contracts, specify the same sample in tests and UI: one pool ID, curator identities, bin-relative distributions, tick range mapping and independently measured outcome. Completion: input values and schema/decimal units bind across contract, test, replay and display.
4. Write a focused failing test with `test-driven-development`, then invoke it using terminal with the actual selected launcher. Completion: expected behavioral RED is observed and executed, rather than parse failure or test discovery zero.
5. Add the smallest implementation. Completion: that test passes using the real contract/API boundary, then related suites expose their named executed/failing/skipped counts.
6. Reconcile protocol meaning at the boundary. Enforce IDs and units; handle known rounding rather than coerce all errors. Repeat separate false-data, duplicate-epoch, wrong-caller and stale-oracle tests. Completion: negative results hold settlement without inventing an observation and without blocking safe exit.
7. Supply actual evidence only. Completion: screenshots, events, narrative, interface actions and numbers either link to an executed artifact/receipt or declare themselves planned/demo fixtures. No claim of live automation follows a manual fallback.
8. Stop for an independent spec review, then an independent quality/security review of the same stable bytes. Completion: no critical/important accounting, authorization, replay or inventory finding is open; no source change has outrun the reviewed manifest.
9. Refresh `docs/EVIDENCE.md` only with observed command and source revision output. Completion: the pack differentiates planned, implemented, locally executed, fork verified, testnet verified and externally admitted states.

## Core numeric gates

Every forecast vector has a fixed bucket count and declared fixed-point normalization. The combined distribution conserves mass within an explicit rounding rule; submitted malformed evidence must be rejected rather than mutated. Any score/log/weight approximation has bounded input domains, deterministic rounding and independent numeric comparison.

- The LP/vault ledger reconciles external assets, user-share claims, pool-owned inventory, uncollected fees and benchmark/shadow values as separate quantities. A passive comparator is not spendable vault capital. Markout is an attributed reference-horizon metric, not automatically a second subtraction from NAV. Exit/redeem semantics in this spec remain a proposed bounded accounting contract, not a built or guaranteed available path.

Every curator/callback action is authenticated to exact allowed pool and epoch; no curator data can become arbitrary destination calldata. Loops over bins, curators and queued observations must stay bounded by protocol allowances.

## Pitfalls

- A tokenized vault share does not automatically turn a two-token LP inventory into a proper single-asset ERC-4626 interface. Keep emergency pro-rata exit distinct from any standard-style deposit conversion.
- Aiming capital where price spends time does not account by itself for competing fee share, future volume, adverse selection, range capital cost or callback lags. Such economics are a separate falsifiable layer.
- Proper categorical scoring under particular score-linear utility does not imply truthfulness of the entire nonlinear AUM-influence and performance-fee system.
- Repeated swaps in one block, bins outside a finite grid, quantized residual mass and out-of-range tail values are features of the state contract, not rare edge footnotes.
- Fast testnets, low gas, managed-pool exclusivity and scheduled callbacks do not eliminate MEV, inventory risk or oracle dependency. Never call these solved.
- Old Reactive or UHI project patterns may target different networks/API conventions. Compare source and current docs at a full pinned commit; do not transfer claimed tests to new code.
- Git commit/SKU pin/CI success versus live call key admission versus organizer approval are different evidence states. Do not merge them.

## Verification

Use `TESTING.md` to select applicable local, integration, fork, failure and replay gates. Test artifact availability, parse behavior, exact counts and numerical threat fixtures; independently mutate one ledger value and require rejection. Always rerun affected tests after math or adapter changes.

The acceptance claim must be bounded by commands and results actually executed, with file and commit hashes. Never attach "audited," "provably optimal," "guaranteed APY," "trustless," "fully automated" or a sponsor award/prize category to this design without the corresponding proof and explicit organizer/source confirmation.
