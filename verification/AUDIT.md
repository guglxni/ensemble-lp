---
status: in_progress_red_checks_not_final_acceptance
artifact: ensemble-lp-documentation-verification
scope: local documentation/specification and tiny reference helpers only
---

# EnsembleLP pack audit — interim receipt

This is an evidence file, not a smart-contract or economic audit. This document was created while the real workspace check still had failures; its presence does not assert an internal document is correct, external source current, a sponsor accepted an entry or a deployer executed anything.

## Already executed helper checks

Exact command `python -m unittest discover -s tools/tests -v` completed with **10/10 tests passing** before the newly added source-origin controls. The observed runner was `python 3.14.9`, resolved via `sys.executable` to the local Hermes Python environment. This is **not** identical to separately observed `python3 3.12.6`. Future evidence must record the executable actually used and must not silently conflate these interpreters.

Focused audit test RED observed: expected an invalid temporary workspace link to return nonzero; the unmodified workspace CLI returned `0`. Corrected isolated fixture and actual public CLI were then used. The fix was executed and the focused test and earlier 10-test suite passed. Subsequent artifact-origin tests intentionally added a new RED before the next repair; the full latest combined count must come from the latest generated report, not this line.

## First whole-workspace run

Command `python tools/audit_docs.py --workspace`, with stdout to [`audit-docs.json`](audit-docs.json), executed with exit status **1**:

| Class | Count | Treatment |
|---|---:|---|
| Markdown documents enumerated | 107 | Includes retained reference captures, not just primary user documents |
| q-vector fixture errors | 0 | Normalization/floor cases only, not AMM math |
| `missing_relative_target` findings | 12 | Path corrections / referenced audit / novelty surfaces addressed during repair |
| `target_outside_workspace` findings | 93 | Most concern captured reference raw web-origin links; these require explicit upstream-origin interpretation, not rewriting the raw texts |
| `unbalanced_code_fences` findings | 1 | Additional allocation fence removed after actual file inspection |

The directory and source-origin boundary are described in [`../research/artifact-origins.json`](../research/artifact-origins.json). Annotation declares the **capture origin**, not that each remote resolved link was freshly fetched nor that the source's legal/reuse permission transfers. That is not license-adoption verification.

## Other finished research / factual sources

The global synthesis source register was programmatically counted at **321 entries**, IDs observed through 321. Child citation IDs must be applied only via `research/source-map.json`; original child-ledgers include a known duplicate-source conflict that must remain disclosed. Inline citation verification and source-bearing-chapter Sources blocks are still separately due. The numeric max/count says nothing about semantic support, source availability or correct content mapping.

No exact source-citation structure pass should be copied from an earlier incomplete artifact. Canonical ERC pressure mat fits exist, plus retained explicitly bad historical Hedge intermediates. Source retention and generated math reference fixtures are not product contracts/deployments.

## Outstanding at this interim point

- Complete narrowly scoped captured-source resolution tests and regenerate the complete current structural report.
- Create/derive Sources blocks from the selected canonical ledger; audit every actual source-bearing primary document and preserve child-local citation systems. No content-only strict-green citation claim yet.
- Verify full selected repository pins and reused package/license files where needed, not merely URL syntax or metadata identifier shape. Supplementary SDK/AI-repo material remains under review and not an adopted product dependency.
- Independent specification acceptance and subsequent quality/security review, with actual files/hashes bound to those reviews.
- Root document map updates and optional packaging/manifests after review corrections are actually re-audited.
- No `AGENTS.md` or `CLAUDE.md`. Their requested creation was blocked by host approval; no alias bypass or hidden equivalent has been created. `skills/ensemblelp/SKILL.md` is a project-local documentary workflow, not global registration.
- No Git repository, Solidity product/UI compilation, v4 local execution, external signed API transaction, live Reactive callback, market-data/statistical LP proving run, official organizer registration, Project ID, acceptance or submission has occurred. Event eligibility, late procedure and any current sponsor track remain unresolved in [ENTRY-GATE](../docs/ENTRY-GATE.md).

Read the newer generated [citation report](CITATIONS.md), [source-scope ledger report](SCOPES.json) and [review records](REVIEW-LOG.md) if present **with their recorded statuses**, not filenames alone. Future work must not turn a draft document's proposed capabilities into a production funding recommendation.
