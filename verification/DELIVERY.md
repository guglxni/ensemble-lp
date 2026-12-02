# EnsembleLP documentation pack handoff

## Start here

This is the coordinator's local handoff for EnsembleLP. Read [`README.md`](../README.md) first, followed by [`PROPOSAL.md`](../PROPOSAL.md), [`PRD.md`](../PRD.md), [`MATH.md`](../MATH.md), [`docs/ALLOCATION.md`](../docs/ALLOCATION.md) and [`PLAN.md`](../PLAN.md).

The proposal combines committed forecasts of future **time-in-price-bin occupancy**, calibration-bounded curator influence, a proposed allocation into ordinary Uniswap v4 concentrated-liquidity positions, and separate forecast/economic evidence ledgers. The narrow proposed core uses a static-fee pool, a measurement-only `afterSwap` hook, and a separately specified direct-router position/settlement path. Optional APIs, automation, feeds, dynamic fees, custom accounting and sponsor technologies are not assumed necessary.

**The product is not implemented, deployed, audited or approved for user funds.** No UI, EnsembleLP Solidity, protocol integration or guaranteed active exit exists. Forecast skill is not LP profitability. The coordinator did not initialize a root Git repository, push code, submit the event form or obtain a UHI11 Project ID.

## Independently reviewed scope

- [`SPEC-REVIEW-3.md`](SPEC-REVIEW-3.md) is **APPROVED for the exact 16 primary-document hashes** in [`CORE-REVIEW-MANIFEST.json`](CORE-REVIEW-MANIFEST.json). Its scope is specification quality and consistency with the proposed future gates, not production acceptance.
- [`HELPER-QUALITY-CLOSED.md`](HELPER-QUALITY-CLOSED.md), together with [`accepted-helper-manifest.json`](accepted-helper-manifest.json), approves only the four hash-bound documentation/reference helpers and their tests. **54 unique helper tests passed** and all 51 previous identities remain in the current set.
- The canonical synthetic fixture has **18 JSON keys** and SHA-256 `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`; its generator reproduces the stored bytes. It is arithmetic, not a backtest or economic result.
- The integrated installed citation CLI record is [`citation-cli-integrated.json`](citation-cli-integrated.json): **34 scoped documents**, **31 with citations**, **3 expected no-citation scopes**, **68 actual CLI calls**, and unchanged scoped-document hashes across the pass. There are **323 master source records**. This establishes structural IDs, URLs and retained quote-block agreement, not the truth of every source or claim.

Historical rejected reviews remain preserved. They are evidence of issues that prompted repairs, not current approvals. The citation record retains the ambiguous duplicate child-source ID `77` instead of guessing its mapping.

## Research and repository evidence

The research pack covers the Uniswap v4 core/periphery and APIs, sponsor and automation options, ETHGlobal award projects, relevant forecasting/TradFi material, competitors, security concerns, and reusable code/licensing boundaries.

The bounded project scan covers **17 showcase award entries across 11 event-years**. It is not an exhaustive novelty census or evidence of judge intent. [`docs/REPO-INTEGRATIONS.md`](../docs/REPO-INTEGRATIONS.md) plus [`REPO-AUDIT.md`](REPO-AUDIT.md) record exact selected GitHub pins and observed limitations. Parent readback covered **18 selected commit/path references**; reachability is not adoption or license approval.

Strata's pinned README/license evidence supports bounded attribution of commit/reveal reputation weighting, a `beforeSwap` dynamic-fee idea and a root MIT license. It does not validate results or clear every dependency. v4-core requires file-by-file licensing treatment; v4-periphery retains the reported MIT/GPL conflict; Reactive reference material has an explicit rights blocker. The new project has no selected root license. No referenced repository was adopted as an EnsembleLP product dependency.

Read [`docs/API-INTEGRATIONS.md`](../docs/API-INTEGRATIONS.md) before using Uniswap's LP transaction-building APIs: the application remains responsible for signing, broadcasting and chain verification. `/lp/check_approval` is distinct from `/lp/create`. No authenticated LP API transaction or existing hook-position compatibility test was performed. The two-token LP share/redemption design is not automatically ERC-4626.

ERC source ID `320` points to its corrected canonical URL in the master ledger while the discrepancy record retains the former malformed URL. `README.md` also includes a disclosed historical visible `[320]` entry before its final generated `## Sources` block; use the final generated block and [`erc-pin-discrepancy.json`](erc-pin-discrepancy.json), not that historical entry, for the corrected source.

## Pre-build gates that remain open

1. Select an exact coherent compiler/dependency set and complete file-level license review before code reuse.
2. Map direct-core reduce/collect/settlement and amount math to exact pinned source. Independently establish `callerDelta` principal and `feesAccrued` separation, attributable per-position fee claims, donation edge cases, atomic two-token settlement and last-holder residuals. Do not silently exclude uncollectable assets or sweep unowned hook deltas.
3. Verify allocation feasibility monotonicity before bisection, token0/token1 orientation, decimal/mark scales, rounding/residue and maximal fit across all five bins. An infeasible transition must not reshape probabilities, consume unrelated assets or begin an observation epoch.
4. Test zero/one/two-reveal and repeated missing/re-entry cohorts, positive observation denominators and invalid timestamp/config inputs before attesting to scoring or reward behavior.
5. Profile worst-case **K=5** gas/stack and exercise exits, rollback and settlement. No gas bound, transaction availability or safe-rescue behavior is established by this documentation.
6. Keep `rho=0` unless a separately designed, tested and audited nonzero-fee policy exists. No liquidity utility, optimal allocation or superior return has been demonstrated.

The independently approved specification leaves these as fail-closed implementation gates. Passing them is not inferred from the documentation helpers or repo pins.

## Package contents and exclusions

The local delivery bundle contains the proposal/specification, research and selected retained evidence, canonical ledgers and pin metadata, approved helpers/tests, current synthetic fixture, and review evidence. Its manifest records included and excluded paths and verifies archive bytes against their canonical sources.

It does **not** include complete third-party Git checkouts or histories, Git internals, dependency/build caches, Python bytecode, transient red/intermediate logs or other runtime residue. The complete read-only reference checkouts remain in the canonical workspace, not in the archive. No product source was created by deleting those caches or reference histories.

**`verification/gitleaks.json` is explicitly excluded.** Its scanner output has **40 candidate findings across 16 files**, not 40 confirmed credentials. Classification is incomplete, so this is not a clean security scan. Only metadata-only summaries without candidate matched/secret text are retained. No credential values are intentionally included in this handoff. The local archive is not a license-cleared or security-approved external publication.

Use the form copy in [`docs/SUBMISSION-FORM.md`](../docs/SUBMISSION-FORM.md) only as editable text and consult [`docs/ENTRY-GATE.md`](../docs/ENTRY-GATE.md) before any event action. Idea-form submission was not performed or accepted late. Event eligibility, sponsor/prize participation and any late-entry process remain unverified. Manual/portal actions require a separate user decision.

## Repeat the documentation checks

From the package root, use the installed Python runtime:

```bash
python -m unittest discover -s tools/tests -v
python tools/audit_docs.py --workspace
python -m tools.math_fixture
```

These checks cover documentation/reference helpers and synthetic fixture behavior only. They are not compilation, deployment, protocol-protection, market-performance, prize-eligibility or audit tests.
