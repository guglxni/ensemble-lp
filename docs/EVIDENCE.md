# Evidence and Reality Register

**Project:** EnsembleLP  
**Workspace inspected:** `/Users/aaryanguglani/Projects/ensemble-lp`  
**Inspection date:** 2026-11-19

This register distinguishes observed state from design intent. Its citations support source/provenance statements, not assertions that a proposed mechanism has been implemented or validated.

## Observed current state

| Item | Observed state | What this does not establish |
|---|---|---|
| Product implementation | None in the workspace. | No Solidity compilation, smart-contract security, deployed behavior or live APY is claimed. |
| Git repository | No repository initialized at this root. | No code review, signed commit, publication, CI result or public release exists here. |
| Root project license | UNSELECTED. | Public source reachability, read-only research checkouts and individual permissive file notices do not select or clear a project-wide license. |
| Original proposal artifacts | Snapshotted in `research/baseline/` from the prior form and cited memo. | They are not frozen production requirements; corrections later in the pack supersede the historical claim where explicitly identified. |
| GitHub access | `gh auth status` succeeded for the user's public-repository/CLI workflow during preparation. | Authentication alone does not prove a repo exists, a license permits use, code runs, or an upstream integration is live. |
| UHI registered Project ID | Not verified. | The docs do not imply any form has been submitted or registration is still open. |
| UHI11 partner-prize categories | Not verified from a participant-only sheet. | General sponsor/history material is not a promise of a matching current bounty. |
| Retained references | Read-only source checkouts/captures are described in `docs/REPO-INTEGRATIONS.md`; none is product source or a dependency lock. | No product contract, UI or API integration was exercised. |
| Actual API auth/admission | No Uniswap Developer Platform/API key test performed or authorized in this task. | Documentation discovery does not prove API availability on a specific account or chain. |
| Actual user transactions | None. | No real funds, custody claim, organizer action or remote state change was carried out. |

## Source and metadata checks performed

The original research and citation IDs are retained in `research/citations.json`; source numbers must not be reassigned in the text to fit a different claim. Specialist workstreams and owned output folders are recorded in `research/workstreams.json`. Their results require coordinator reconciliation and independent evidence review before adoption.

The initial `ethereum/EIPs` request failed and is preserved as a diagnostic. The authoritative standards reference is the `ethereum/ERCs` record at exact verified revision `10eca3cea34986aeeac0af98ad061ab8928dc15d`, path `ERCS/erc-4626.md`, retained with metadata at [`erc-4626-canonical.md`](../research/integrator/erc-4626-canonical.md) and [`ercs-metadata.json`](../research/integrator/ercs-metadata.json). It defines tokenized vaults against a single underlying EIP-20 token; the citation role remains [320].

Consequently, the original form sentence presenting pooled two-token LP shares simply as ERC-4626 is **under correction**, not accepted as sound interface design. The specification needs a truthful multi-token exit model or an explicit, separately explained single-asset conversion/liveness tradeoff; calling paired-token emergency exit `redeem()` into one standard asset would not become compatible by terminology alone. An available repository's pinned code is reference evidence, not authority to change user funds access.

For source acquisition, a first metadata/extraction attempt failed on expected SHA response parsing; a second failed because it asserted an unobserved text shape before reading the body. The corrected run validated the actual 40-hex SHA, requested the specific path at that revision, verified the expected standard title/description, and wrote the retained source plus machine-readable metadata under `research/integrator/`. No successful parse or correct command is being claimed for those earlier attempts.

## Protected instruction-file attempts

The user requested instruction-file families. Direct writes through the authorized file tool were attempted for:

- `AGENTS.md`
- `CLAUDE.md`

Both were blocked by the host because their explicit protected-file approval prompts timed out without a user response. Neither file was created. Identical content was **not** routed through another filename, a shell or a code interpreter to evade the block. This counts as an actual unresolved packaging omission, not a completed instruction-file deliverable. The ordinary product, security, testing and contribution documents remain usable on their own until those protected-file writes are interactively approved.

The project-local `skills/ensemblelp/SKILL.md` was permitted and exists. It is a project-domain guide, not proof that Hermes discovers it automatically as a global skill. Do not declare it registered.

## Standards-of-proof matrix

Use one exact label or narrower in all implementation documentation and UI:

1. **Planned** — design/requirement only, no executed code.
2. **Primary source read** — specific URL/document/source record was retrieved and inspected; does not mean code is adopted or runs.
3. **Pinned source inspected** — named owner/repo, full commit and file(s) read; does not prove compatibility with the target deployment.
4. **Locally executed** — command and output retained on named source hashes and runtime.
5. **Integration test executed** — real target integration ran locally against its real adapter; mocks were not silently substituted.
6. **Fork verified** — identified target state/version executed through an actual fork test.
7. **Testnet verified** — publicly readable transaction and callback evidence captured for the specific addresses.
8. **Independently reviewed** — separate reviewer accepted artifact bound to exact source hashes, with no open blocking findings.
9. **Externally admitted/accepted** — official host/grant/organizer record supports that status. Code evidence alone is never this label.
10. **Production validated** — not implied by any lower level; needs an explicit separate scope.

A failing test, pending callback, partial report, missing source, absent permission and unknown current status must remain distinguishable. A command exiting zero after swallowing the real parser error is not acceptable evidence.

## What this pack still needs before implementation

This project has specialist source packets, retained evidence, and coordinator integration notes; source reconciliation is not product verification. The citation renderer, link audit, and integrated-spec review remain parent-controlled. No product source, build, integration, test, deployment, or submission has occurred here.

No final architecture should silently remove the forecast-distribution input or reclothe it as a return-scored sleeve allocator. The stated gap being tested is that pre-execution distribution forecasts, later calibration and realized LP economics can be aggregated transparently into one shared position surface. This remains an unverified product hypothesis and research contribution, not established yield.

## Delivery scope

The end result of this task is a source-linked architecture and development specification for requested future implementation. It is **not** a written stub repo with fake test results, a branded toolkit of unrelated sponsors, a guarantee of a winning result, a financial-product certification, or approval for publishing a public repository/deploying contracts/submitting contest forms.

**The canonical master source block remains generated, not edited by hand.** The displayed `Sources` block still contains the earlier malformed ERC revision and must be rerendered by the parent citation renderer before delivery.

[28] https://github.com/ethereum/ercs/blob/master/ERCS/erc-4626.md

## Sources

[28] https://github.com/ethereum/ercs/blob/master/ERCS/erc-4626.md
[320] https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md — ERC-4626 canonical text; malformed 38-hex source URL corrected after exact GitHub commit and retained text verification
    > "Tokenized Vaults with a single underlying EIP-20 token."
