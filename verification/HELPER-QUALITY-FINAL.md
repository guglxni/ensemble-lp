# Independent helper quality acceptance

**Verdict: REQUEST_CHANGES — frozen helper snapshot only.** The ordinary score/aggregation input checks, JSON-fence recovery, captured-origin host allowlist and complete fixture consistency checks are materially improved from historical `verification/HELPER-REVIEW.md`; most of that report's findings are now closed. Independent probes found three important remaining failures and one minor API/CLI inconsistency. This is not product behavior, source-semantics, broad corpus-safety, factual-citation, or general security acceptance. The pack remains proposed/unbuilt.

## Snapshot, runtime, commands

Verified hashes at review start and end (unchanged):

| File | SHA-256 |
|---|---|
| `tools/audit_docs.py` | `8c16e51d52eb9e984dc5fd4c98ff6a3a5e48e9d95381955248333049431e49c9` |
| `tools/math_fixture.py` | `51875d162dfa8bd932ec17dd8fc55db8781dc98e5292234603ce8af223869bbf` |
| `tools/tests/test_audit_docs.py` | `1333ab65597c43e49cbd6149c0eedcc64b305fabba0222dc4388929fd118df37` |
| `tools/tests/test_math_fixture.py` | `36fc456a0afa89d795fb9ace0f02b104f5229d06e726ec301a74755bbbdb085f` |
| `research/integrator/math-fixture.json` (protected; unchanged) | `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93` |

Runtime: Python 3.12.6, pytest 8.4.1. `python3 -m unittest discover -s tools/tests -v`: **45 tests, exit 0**; actual names were collected and inspected. `python3 tools/audit_docs.py --workspace`: exit 0, 115 Markdown files, zero fixture/document problems. `python3 -m tools.math_fixture`: exit 0, emitted 18 keys identical to canonical fixture. `python3 -m json.tool research/integrator/math-fixture.json`: exit 0. Focused public-API/CLI scratch probes used synthetic workspaces only and are summarized below. One scratch assertion invocation initially failed to import from its separate working directory; rerunning with project `PYTHONPATH` executed and passed its assertions.

### Test identities/count history

The historical review records **13 tests** but does not name them individually. Current retained helper logs are inconsistent intermediate snapshots (38 and 45 tests), so there is no reliable named baseline from which to attribute the original 13. I inspected the current 45 distinct test names rather than dropping any; the historical review's listed coverage (weighted aggregation, higher-score direction, exact mass, invalid vectors, local links, malformed JSON, description length and origin classification) is represented among current tests. Current suite adds 32 distinct tests relative to the recorded historical count, but their exact prior-presence mapping cannot be established from available named historical evidence. `test_largest_remainder_correction_has_integer_wad_mass` now calls public `apportion_wad`, not a test-local arithmetic reconstruction.

## Concise failure matrix

| Severity | Location | Reproduced behavior and expected behavior |
|---|---|---|
| **Important** | `tools/math_fixture.py:66-101`; semantic contract `MATH.md:163-170, 180-188` | `bounded_exponential_weights` adds `tau/count` instead of the documented `tau * old_weight`. With equal zero scores and old roster weights `[0.9, 0.1]`, eta `.2`, tau `.1`, cap `2`, helper returns `[.86,.14]`; the declared formula yields unchanged `[.9,.1]` because equal scores imply equal losses and a multiplicative update preserves relative weights. At tau `1`, it returns uniform `[.5,.5]`, also contrary to the stated formula. A valid nonuniform prior is expressly accepted by `_vector`, so this is reachable public API behavior, not only a fixture-input issue. Align the update with the published equation and add a public regression for a nonuniform prior / equal-score control. |
| **Important** | `tools/math_fixture.py:105-118` | WAD apportionment is computed at the ambient Decimal precision (default 28), so a near-tie can be rounded into the wrong largest-remainder winner. Public `apportion_wad([1, 1, 1.0000000000000000000000000000000000000001])` awarded the residual to index 0 (`[333333333333333334,333333333333333333,333333333333333333]`); exact rational comparison says index 2 has the larger remainder (`[333333333333333333,333333333333333333,333333333333333334]`). Both sum to WAD, but only the latter follows exact largest remainder in §4.6 (`MATH.md:198-204`). Fix precision/quotient-remainder comparison deterministically; exercise a near-tie beyond ordinary thirds. |
| **Important** | `tools/audit_docs.py:65-68` | An origin-mapping path outside root throws uncaught `ValueError` from `candidate.relative_to(root)`; CLI emits traceback/no JSON instead of a structured invalid-mapping problem and controlled nonzero result. Reproduced with `directories: {"../outside": ...}` via actual `--workspace`. Input validation should report malformed mapping paths and continue/fail closed without a traceback. Other malformed mapping *types* correctly return `invalid_artifact_origin`. |
| **Minor** | `tools/audit_docs.py:159-166` | Root-absolute local Markdown links (for example, `/MATH.md` in the source) are interpreted as filesystem-absolute, not project-root-relative: a benign link from `README.md` produces `target_outside_workspace` although `MATH.md` exists. Nested `../../MATH.md` works and the missing nested target is reported. This makes root and nested project-root resolution inconsistent; canonicalize leading `/` to workspace root before containment. No false negative was observed for traversal. |

**No Critical findings.** The Important findings above require **REQUEST_CHANGES** for this four-file snapshot.

## Positive controls and closed historical concerns

- Public `relative_log_score` accepts a valid positive-control occupancy and rejects all-zero, negative, wrong-bin vectors; public `aggregate` returns valid five bins and rejects wrong cardinality. Sub-floor forecasts/references, booleans and NaN/infinity are rejected by the current math helper/tests. Boundary probes confirm eta must be positive, tau accepts `[0,1]`, and loss cap zero is accepted; extremely large finite eta can raise Decimal `Overflow` (not assessed as a normal contract failure).
- Public `full_fixture_problems` is exercised through actual workspace CLI. Benign fixture exits 0; below-floor forecast, all-zero observed outcome and zero prior weights each exit 1 with field-specific issues. Historical finding that supporting fixture fields were ignored is closed; the full validator recomputes and checks the required relationships.
- `audit_json_fences` and `--workspace` reject mismatched JSON fence closers with invalid JSON. Captured references reject arbitrary hosts, scheme-relative escapes, userinfo, nondefault ports, subdomain impostors and malformed host lists. Benign GitHub allowlist references and same-origin links pass. Historical off-origin and malformed-fence findings are closed.
- Ordinary relative same-directory and nested targets, missing links, and outside-root traversal are actively checked; nested project-up path works. The historical unnecessary `../MATH.md` special case is gone.
- The historical helper report's claim that the math helper did not enforce the fixed five-bin/floor contract is superseded by current lines 27-39 and direct public calls; its concern about a manual apportionment test is likewise superseded.

## Remaining limitations and boundaries

- Reviewed `MATH.md`, `docs/FIXTURES.md`, and `ARCHITECTURE.md` only for the declared helper contract and review boundary. No product contract behavior was validated.
- The public math functions are Decimal reference helpers, not Solidity/fixed-point implementation or product economics. This review does not establish semantic truth of source documents, network reachability, license, all-document corpus safety, security of a deployed product, or future runtime behavior. Do not treat this result as broad security acceptance.
- Host comparison currently rejects explicit `:443` on the *same-origin* path because it compares raw `netloc` at `audit_docs.py:143`, even though `:443` is allowed for hosts on the explicit allowlist. This is a normalization/consistency edge case, not an escape bypass: it fails closed, so not counted as a finding.
- No project sources, tests, docs, configuration or fixture were edited. Scratch probes/files are under `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch`. The only project file created is this required report.
