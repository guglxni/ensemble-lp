# Citation verification record

**Scope:** an actual citation-structure/evidence-rendering audit of coordinator chapters and retained specialist reports. This is **not** a semantic fact-check of every source, a remote availability sweep, an event/prize certification, an API integration result or product/security approval.

## Current command-backed result

| Check | Actual result | Meaning and limit |
|---|---:|---|
| Master ledger rows | **321** | IDs and URLs were preserved through the quote-restoration merge. |
| Master IDs unique | **Yes** | Checked programmatically; child namespaces remain separate from master IDs. |
| Coordinator and specialist reports checked | **34** | Actual document paths and scoped ledger paths are listed in `verification/SCOPES.json`. |
| Public helper CLI checks exited zero | **34/34** | Exact stdout and commands are in [`citation-cli-verification.json`](citation-cli-verification.json); scoped ledgers avoid forcing global IDs into child-local numbering. |
| Generated generated evidence blocks | **Matched** | Each selected ledger was rendered with the installed helper's `evidence` style; available retained quotes survive in the rendered block. This is not universal quote coverage. |
| Missing displayed quote control | **Rejected by exact-block check** | A removed displayed quote altered the expected complete block even though numeric IDs and URLs remained; an unchanged control matched. |
| Legacy child duplicate | **Retained and disclosed** | Reuse child ID `77` has two historical URLs in its raw ledger. Do not silently pick one as factual attribution. [`../research/source-map.json`](../research/source-map.json) preserves the ambiguity; current helper structure passes do not erase it. |

The registered source count at initial synthesis was **319**; the subsequently observed **321**-record master ledger is a later state. The earlier count is not overwritten with a fictitious historical total.

## Command pattern actually exercised

The actual helper was read from the loaded `grounded-citations` skill's reported path, not invented installation instructions:

```sh
python "$GROUNDED_CITATIONS_HELPER" \
  --ledger "$DOCUMENT_SCOPED_LEDGER" \
  verify "$DOCUMENT" \
  --strict
```

Then generate/update the selected `evidence` block:

```sh
python "$GROUNDED_CITATIONS_HELPER" \
  --ledger "$DOCUMENT_SCOPED_LEDGER" \
  render --style evidence --replace-in "$DOCUMENT"
```

**Do not run that render against a child report with the global master ledger.** The required child-ID → master-ID relationship is retained in the source map and scoped ledgers. The mechanical coordinator renderer wrote controlled per-document selections and exact rendered blocks using the helper library; the public CLI verification was then independently executed on every file. Plain totals alone must not substitute for inspecting `document`, `selected_ledger` and `return_code` in the retained reports.

## What was and was not established

- **Established:** every cited integer in the 34 checked documents exists in the named scoped ledger, the generated Sources list agrees with the selected source IDs/URLs, and available retained quotes are projected by the explicit evidence render. Quotes were previously accepted by the helper's matching rules against the retained pages; the quote merge did not fabricate wording or overwrite source identity.
- **Not universally established:** that every source supports every paraphrase, that all current/event/partner claims are true or current, that all source URLs are still reachable, that all citations have verbatim evidence, or that the product and its economics have been implemented or validated.
- **Still required:** the independent specification/repository/helper reviews and their recorded gaps. A structurally valid quote can still be attached to an overly broad claim. No `--min-coverage` threshold is being claimed because that line-oriented heuristic cannot distinguish normative proposals/algorithms from external factual assertions.

## Operational boundaries

- Do not renumber an existing cited source merely to make a text pass. Bind citations to the same source record and regenerate the affected Sources blocks after substantive edits.
- Older direct ERC-4626 text, canonical source snapshots and legacy intermediate fixture outputs must remain distinguished from current authoritative wording. The initial moved-source pointer is retained; canonical ERC-4626 is a separate pinned source in the master record.
- Secrets and connection access were not searched or used for this citation audit. The separate secret scanner produced candidates, not a measured number of real credentials; see `SECRET-SCAN.json` and keep raw candidate output out of publication.
- No transaction, tie to a real PoolId, authenticated Uniswap API action, deployment, organizer submission, Git repository initialization or verified late Project Idea occurred through this work.

Primary evidence: [`SCOPES.json`](SCOPES.json), [`citation-cli-verification.json`](citation-cli-verification.json), [`../research/citations.json`](../research/citations.json), and [`../research/source-map.json`](../research/source-map.json). Report file hashes belong in the final acceptance manifest, not a claim copied from an obsolete intermediate report.
