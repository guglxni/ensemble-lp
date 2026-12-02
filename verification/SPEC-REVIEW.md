# EnsembleLP specification acceptance review

**Review type:** read-only specification/build-handoff acceptance review; not a security audit, code review, economic validation, novelty clearance, or deployment certificate.  
**Workspace:** `/Users/aaryanguglani/Projects/ensemble-lp`  
**Reviewed against:** the requested researched concept and implementable handoff, with the documented status that EnsembleLP itself is intentionally unbuilt, unsubmitted, and undeployed.

## Verdict

**Not accepted as a complete, internally coherent build handoff yet.** The pack is unusually explicit about synthetic versus observed evidence, the two-token share boundary, selective integrations, and the absence of an implementation. Its research breadth and non-overclaiming posture are strong. However, several unresolved contradictions affect the central forecast-to-position chronology, exit behavior, score/economic semantics, and which protocol path a builder should implement. These are specification defects, not requests to pretend product code already exists.

Fix the delivery-blocking items below, then rerun the documentation/citation evidence and obtain a fresh independent acceptance review. Items marked **pre-build** may remain unresolved for a research-only document only if they are clearly labeled as gates and are not presented as settled interface/math.

## Findings

### SR-01 — BLOCKER: outcome measurement starts before the forecast cohort is locked

**Evidence:** `docs/CONTRACTS.md` §3 (lines 156–165) opens `COMMIT` while capturing `openedAt`, reference tick, and grid. Its §4 algorithm (lines 188–204) accrues time in `COMMIT`, `REVEAL`, and `ACTIVE`; `MATH.md` §3 (lines 55–61) defines the scored interval as `observationEndsAt - openedAt`. `ARCHITECTURE.md` §4 (lines 104–113) explicitly says measurement starts on `COMMIT`. But forecasts are accepted during the commit window (`PRD.md` §3.1, lines 35–42), and allocation does not happen until after reveal (`PRD.md` §4, lines 72–80).

A curator who commits later in `COMMIT` can observe part of the interval being scored before committing. The histogram also includes time before the forecast-driven allocation is applied. That defeats the claimed pre-outcome score and makes “forecast changes shared liquidity, then measure its consequence” an invalid causal timeline. A fixed grid does not fix this timing leak.

**Required correction:** separate epoch/grid setup from the forecast outcome window. Define commit and reveal cutoffs, lock the eligible q cohort before any scored interval, and start occupancy only at a specified event after that lock—preferably the actual successful `ALLOCATION_APPLIED` transaction for the allocation-performance experiment. Add explicit `observationStartedAt`/starting tick semantics, accrue only during the observation phase, and define the zero-swap interval from that start. If a different forecast-only window is intended, name and report it separately from time under the applied positions. Update PRD, architecture, contracts, math, requirements, fixtures, and tests consistently; add a negative test proving no pre-lock seconds can enter y.

### SR-02 — BLOCKER: active-epoch exit behavior is delegated to a nonexistent ADR

**Evidence:** `PRD.md` §4, line 82 says deposits/exits are blocked except for bounded-exit mechanics “accepted under ADR-007”; no `ADR-007` file exists in the workspace. `docs/DECISIONS.md` is a D-01–D-10 decision log, not ADR-007. Elsewhere the pack promises emergency/pro-rata exit independent of oracle and callback (`PRD.md` lines 82–83; `docs/CONTRACTS.md` §7; `SECURITY.md` §7), but does not define the stateful exit operation during active measurement.

A mid-epoch reduction of positions changes capital, available inventory, and potentially allocation state for remaining shareholders. “Exit independent of oracle” states a goal but is not enough to implement or test the mechanism safely.

**Required correction:** remove the dangling ADR reference and make an explicit decision in the canonical spec: which phases allow exit; whether exit removes a pro-rata portion of each router-owned position and cash/fees; how min-outs, gas/rounding, and residual dust are handled; how the resulting share/position state is represented for the remainder of the epoch; and how score measurement remains valid. Include the exit’s actual PoolManager path and acceptance cases for stale marks, failed callbacks, partial positions, and the last shareholder. If the chosen safe design disallows exits in some phase, state that limitation plainly rather than implying general emergency availability.

### SR-03 — BLOCKER: the markout sign convention contradicts its own definition

**Evidence:** `MATH.md` §7, lines 339–347 defines `q_in` as units “sold by the pool” and `q_out` as units “received,” then calculates `m = q_in*p_in - q_out*p_out`. The token0-in/token1-out example in line 347 instead reads like `q_in` is what the pool received and `q_out` what it paid. Those perspectives reverse the sign. The stated research interpretation is that positive markout is favorable to the LP (`PROPOSAL.md` sources [11], [12]; `research/PAPERS.md`), so the current naming could invert a diagnostic or later cost attribution.

**Required correction:** define amounts explicitly from the pool’s perspective—for example, `amountReceivedByPool` and `amountPaidByPool`—and specify `markout = value(received) - value(paid)` at the later common-numeraire marks, with the exact Uniswap signed-delta conversion. Add both token0-for-token1 and token1-for-token0 worked tests with a known external-price move and expected favorable/unfavorable signs. Keep markout diagnostic-only unless its non-duplication with NAV is separately proven.

### SR-04 — BLOCKER for performance accounting: comparator flow formula has ambiguous, incompatible units

**Evidence:** `MATH.md` §6.2 (lines 278–292) initializes `passiveIndex_open` to actual NAV per share, then changes `passiveIndex` on a share mint/burn by multiplying by `N'_shares/N_shares`. `docs/CONTRACTS.md` §7 (lines 282–303) later compares `matchedPassiveHodlIndex` with actual `navPerShare` and HWM. A per-share index should not mechanically scale with share supply; a total benchmark account could scale, but would not then have the stated per-share units. The text itself notes a separate asset-unit reference may be needed, but does not select a method.

With `rho=0`, this does not authorize a fee today, but the distinction is central to the promised economic report and is a dangerous implementation ambiguity.

**Required correction:** choose one well-defined object: (a) per-share/TWR-linked benchmark return series, unchanged by share supply and calculated across external-flow subperiods, or (b) a separate benchmark portfolio with units, asset basket, and benchmark-price-based issuance/redemption at each flow. Define how two-token deposits/withdrawals and fees enter it, how it is compared with NAV/share, and how HWM resets. Do not use one field as both total benchmark value and per-share index. Add deposit/withdraw invariants for late entrants, partial exits, same-price flows, and benchmark outperformance without actual portfolio improvement.

### SR-05 — BLOCKER for deterministic policy: missing-reveal weight semantics are not frozen

**Evidence:** `PRD.md` §3.1, line 41 says a missing/invalid reveal receives no score and leaves previous weight unchanged. `MATH.md` §4.5, lines 176–183 says missing reveals are unscored and current valid forecasts are aggregated; §4.4 updates weights with `tau/C` and then normalizes (lines 159–174). `docs/CONTRACTS.md` §5 (lines 231–235) says valid-cohort influence is normalized. The text does not settle whether `C` and normalization include the full roster or only scored reveals, whether a missing curator’s persistent raw weight changes indirectly during normalization, or how re-entry works.

This affects the aggregate q, influence history, and Alice/Bob outcomes in the normal partial-reveal case; the current fixture tests only both curators present.

**Required correction:** specify persistent stored weights versus normalized active-cohort weights and the exact update set. State whether the exploration prior uses roster size or eligible count; define the no-valid and one-valid cases and re-entry. Add exact vectors for 0/1/2 valid reveals and consecutive missing/revealing epochs, and verify the on-chain and reference implementation agree.

### SR-06 — MUST FIX before implementation: allocation-value units and starting inventory are not fully specified

**Evidence:** `docs/ALLOCATION.md` §3 (lines 55–84) computes `probeValue` as `amount0 * priceRefToken1PerToken0 + amount1`, and `Vpool(C)` similarly combines raw token amounts, while only saying decimal scale must be explicit (lines 62–66, 82). Different ERC-20 decimal bases cannot be added this way without conversion. The inventory inputs `C0/C1` are called “selected actual withdrawable token” inventory (lines 68–74); it is unclear how existing router-owned position principal and attributable fees are converted into available amounts when rebalancing rather than opening from idle cash. The rest of the pack correctly treats those positions and fees as real inventory.

**Required correction:** define a normalized common-quote unit equation with both token decimals and price scaling, and say precisely whether the atomic candidate first decreases/collects old positions before computing `C0/C1`, or includes their conservatively withdrawable amounts in the fit. Include liabilities, actual reserve constraints, and the resulting residual-cash ownership. Add heterogeneous-decimal, one-sided, existing-position, and fee-claim examples. No LP/token amount should be reported from `q` alone.

### SR-07 — MUST FIX for reader/build coherence: competing “critical path” recommendations remain in research reports

**Evidence:** the canonical product docs select a direct router-owned core position path and mark PositionManager/SDK/API as optional or conditional (`README.md` lines 43–48, 64–67; `ARCHITECTURE.md` §3; `docs/INTEGRATIONS.md` lines 15–26). In contrast, `research/developer-api/RESEARCH.md` executive lines 8–14 says “Use v4 hooks, PositionManager and the v4 SDK for the critical path.” `research/uniswap-stack/RESEARCH.md` opening decision (lines 7–9) proposes a purpose-created pool, position-owner gate and PositionManager-vs-direct-router branch; later language discusses permissioned liquidity. Those are not the selected open-pool/minimal-`afterSwap` design.

A builder following the research index can therefore choose a different position owner, liquidity gate, fee-collection path, API workflow, and exit model than the canonical spec.

**Required correction:** mark these paragraphs as prior alternatives superseded by the current canonical decision, or revise them to state the selected design and the precise conditional branch. Explicitly reconcile PoolManager/router versus PositionManager owner/salt, hook gating, collection, user exits, and API role. Keep the source research intact where appropriate, but prevent an unqualified stale recommendation from reading as current guidance.

### SR-08 — MUST FIX before delivery: verification summary is not synchronized with actual latest evidence

**Evidence:** I ran the commands below. The current workspace audit reports **112 Markdown documents and zero fixture/document problems**. The current `verification/SCOPES.json` records structural verification for 34 documents, 32 with citations, a 321-entry master register, and the disclosed legacy child ID 77 collision. However, `verification/AUDIT.md` still has `status: in_progress_red_checks_not_final_acceptance`, describes an earlier 107-document run with 12 local link failures/93 external-origin findings, and lists completion items as outstanding. `TESTING.md` also records earlier focused counts rather than the latest combined 13-test run.

These records may accurately preserve historical work, but there is no unambiguous final readout that binds the current helper/audit results and narrow review scope. Structural citation checks also do not establish that 321 sources materially support claims or are current; the scope file correctly says so.

**Required correction:** update or clearly supersede the interim audit with a dated final documentation-workspace receipt that states exact commands, interpreter, counts, and exclusions. Retain historical REDs as history, but do not leave the root-linked verification record in an in-progress state beside a green current JSON without an explicit status map. Keep structural source validation distinct from factual-support/currentness review.

### SR-09 — PRE-BUILD gate: no single complete, selected dependency/compiler profile yet

**Evidence:** `docs/REPO-INTEGRATIONS.md` supplies full SHA pins and careful licensing gates, but describes candidates, not a selected transitive lock. `docs/DEPENDENCIES.md` and the reports distinguish v4-core 0.8.26 from the v4-template 0.8.30 profile and the Reactive Omni `^0.8.29` profile; no root repo, lockfile, remappings, selected `solc`/EVM profile, or actual compile result exists. The pack appropriately states this as future work, but a builder cannot yet reproduce one chosen dependency closure directly.

**Required correction before implementation (not a demand to build now):** choose the compatible core/test/OZ/math pins and compiler profile, inspect the exact transitive graph and licenses, and capture the lock/remappings/build command in the eventual repository. Keep Reactive and any API dependency out unless its separate version/license/admission gates pass. Do not convert current candidate pins into “tested” claims.

## What is coherent and appropriately bounded

- `README.md`, `PRD.md`, `PROPOSAL.md`, and `docs/FIXTURES.md` agree on the synthetic Alice change, unchanged Bob, equal initial weights, aggregate center mass 30%→35%, and that this is neither an LP amount nor profit.
- The corrected two-token share position is consistently **not** advertised as ERC-4626-compliant; real token inventory and LP positions are distinct from HODL/HWM references.
- The pack selects a narrow standard-fee v4 design, labels Reactive/Chainlink/API integrations as conditional, preserves manual fallback, and does not force dynamic fee, FHE, ZK, cross-chain, or LLM allocation features.
- `research/NOVELTY.md` makes a bounded differentiation hypothesis rather than claiming uniqueness. The ETHGlobal report states a bounded 17-winner/11-event-year sample, not a census or evidence of judge motivations.
- Missing implementation, target deployment, current project ID, live sponsor eligibility, authenticated API use, and entry status are expressly disclosed; they are expected absences for this spec-only deliverable, not requests for fabricated implementation evidence.

## Commands and evidence actually checked

From `/Users/aaryanguglani/Projects/ensemble-lp`:

```text
python -m unittest discover -s tools/tests -v
Ran 13 tests in 0.034s — OK (exit 0).

python tools/audit_docs.py --workspace
exit 0; documents_scanned: 112; fixture_problems: []; document_problems: [].
```

These are helper/reference and documentation-structure checks only—not Solidity compilation, Uniswap behavior, source factuality, legal review, economics, UI, or deployment. Structural citation evidence was read from `verification/SCOPES.json`; it covers ID/URL mappings and retained/generated evidence scopes, not substantive support or currentness.

## Files read / review coverage

Primary product/spec documents: `README.md`, `PRD.md`, `PROPOSAL.md`, `ARCHITECTURE.md`, `MATH.md`, `REQUIREMENTS.md`, `TESTING.md`, `PLAN.md`, `DESIGN.md`, `SECURITY.md`, `CONTRIBUTING.md`.

Build/interface and all top-level docs: `docs/ALLOCATION.md`, `docs/API-INTEGRATIONS.md`, `docs/CONTRACTS.md`, `docs/DECISIONS.md`, `docs/DEMO.md`, `docs/DEPENDENCIES.md`, `docs/ENTRY-GATE.md`, `docs/EVALUATION.md`, `docs/EVIDENCE.md`, `docs/FIXTURES.md`, `docs/INTEGRATIONS.md`, `docs/REPO-INTEGRATIONS.md`, `docs/SUBMISSION-FORM.md`.

Selected research/evidence: `research/NOVELTY.md`, `research/PAPERS.md`, `research/README.md`, `research/ethglobal-winners/RESEARCH.md`, `research/research-tradfi/RESEARCH.md`, `research/reuse-toolchain/RESEARCH.md`, `research/uhi-sponsors/RESEARCH.md`, `research/uniswap-stack/RESEARCH.md`, `research/developer-api/RESEARCH.md`, `research/integrator/math-fixture.json`, `verification/AUDIT.md`, `verification/SCOPES.json`, `verification/audit-docs.json`, and `tools/audit_docs.py`.

## Unreviewed / outside scope

No network retrieval, live source reopening, `gh` calls, clone, install, product implementation, or write outside this owned review report was performed. I did not substantively verify every citation or every one of the 112 captured Markdown artifacts, independently establish UHI11 eligibility/prizes, resolve legal licensing, or validate current external API/feed availability. The dated research/source claims should remain attributed to their retained reports until such checks are authorized. `AGENTS.md` and `CLAUDE.md` are absent and their host-blocked creation is disclosed in the pack; this review did not bypass that restriction. The result is specification acceptance only, not later code quality/security approval.
