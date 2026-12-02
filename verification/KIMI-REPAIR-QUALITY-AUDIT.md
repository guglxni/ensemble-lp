# Kimi repair receipt: documentation audit containment

## Status and scope

Implemented Q01 and Q02 from `verification/KIMI-QUALITY-REVIEW-03.md` in the two permitted Python files. This is an implementation and test receipt, not self-approval. Fresh specification and quality/security reviews are still required.

Changed only:

- `tools/audit_docs.py`
- `tools/tests/test_audit_docs.py`
- `verification/KIMI-REPAIR-QUALITY-AUDIT.md` (this receipt)

No backend, frontend, documentation-content, package, Git, credential, wallet, chain, deployment, publication, AGENTS.md, or CLAUDE.md change was made. No dependency was installed. The full workspace audit was not run, as directed; only focused synthetic audit tests and scoped static checks were run.

## Root causes

### Q01: auxiliary symlinks and check/read races

The original implementation used three different pathname-based `Path.read_text()` readers for each Markdown document, plus independent pathname readers for origin metadata and the fixture. Document containment was checked before those reads, but the opened object was not bound to the checked object. Origin metadata and fixture loading had no final-symlink or root-containment enforcement. Consequently:

- an outside `research/artifact-origins.json` symlink could silently change captured-link semantics;
- an outside `research/integrator/math-fixture.json` symlink could produce an apparent pass;
- replacing a document or its parent after `artifact_origin()` returned could make a later pathname read consume outside bytes;
- independent link, JSON-fence, and SKILL-frontmatter readers could observe different document versions.

### Q02: unstructured read failures

Invalid UTF-8, disappearance, and other `OSError`/`UnicodeError` failures escaped the per-document loop. The CLI could emit a traceback and local paths instead of structured JSON, and it did not continue auditing other ordinary documents.

### Additional defects found during repair

- A FIFO named `*.md` was silently skipped by traversal and could produce an apparent pass.
- `missing_ok=True` returned before containment, so absent metadata below an outside `research/` parent symlink looked like ordinary missing metadata.
- Pathname-only stat checks could be defeated by an alternating parent-symlink race. This led to the final directory-descriptor-anchored implementation rather than relying only on repeated pathname checks.
- An unreadable global origin file initially suppressed unrelated ordinary-document link findings in the first repair candidate. Ordinary local-link checks now continue while retaining `invalid_artifact_origin`; captured research documents still fail closed.

## Contained-open and snapshot policy

All production document, origin-metadata, and fixture text reads now use `_read_contained_text()`:

1. Resolve the trusted workspace root and require the candidate's resolved path to remain below it.
2. Use `lstat()` to reject a final symlink and reject non-regular files before opening.
3. Require nonzero `O_NOFOLLOW` and `O_DIRECTORY`, plus `dir_fd` support. If safe opening is unavailable, fail closed with a structured error.
4. Resolve the contained path, then open the root and every parent component relative to directory descriptors with `O_NOFOLLOW | O_DIRECTORY`. Open the final component relative to its parent descriptor with `O_NOFOLLOW`. No path component is followed as a symlink during this open sequence.
5. Compare device+inode and regular-file status across lexical `lstat`, lexical `stat`, resolved-path `stat`, and opened-descriptor `fstat`. Repeat lexical and resolved path identity checks before and after reading. A replacement, parent swap, inode mismatch, disappearance, or non-regular object fails before any outside bytes can be returned.
6. Read bytes only from the bound descriptor with `os.read()`; never reopen by pathname. Decode once as strict UTF-8.
7. Close the final descriptor and all intermediate directory descriptors on every path.

`main()` captures each document exactly once and passes that same text snapshot to `audit_links(..., text=text)`, `audit_json_fences(..., text=text, root=ROOT)`, and, when applicable, `audit_skill_frontmatter(..., text=text, root=ROOT)`. Direct helper calls without a snapshot use the same contained-read function. A post-capture pathname swap therefore produces a containment/read finding or leaves checks operating only on the original contained snapshot, never on mixed or outside bytes.

Findings use only the existing safe lexical workspace-relative document path and fixed diagnostic strings. Read failures do not include resolved symlink targets, outside contents, exception text, or absolute local paths.

## Structured outcomes

- Missing origin metadata below a contained path retains the existing no-origin behavior.
- Outside, symlinked, non-regular, unreadable, invalid-UTF-8, or invalid-JSON origin metadata returns `invalid_artifact_origin`.
- Outside, symlinked, missing, non-regular, or unreadable fixture input returns `fixture_problems: [{"field": "fixture", "code": "unreadable_fixture"}]`.
- Malformed fixture JSON returns `fixture_problems: [{"field": "fixture", "code": "invalid_fixture_json"}]`.
- Invalid UTF-8, disappearance, descriptor `OSError`, and other document read failures return `unreadable_document`; more specific existing containment codes remain possible.
- Non-regular Markdown directory entries are reported as `unreadable_document` without being opened.
- Per-document failures do not abort other ordinary documents. Any fixture or document problem retains final exit 1 with valid JSON.
- Unreadable global origin metadata does not suppress ordinary local-link findings. Captured research documents do not fall back to ordinary-link semantics.

## RED evidence

The preserved original production file is at:

`/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-repair-baseline-phqa8pzi/tools/audit_docs.py`

Its SHA-256 is `cbd5366c9a4d05808258d400c43117b262f79c51143bd326094395e1d24ea4a8`, exactly matching the pre-repair project hash. The original test hash was `566f17fc8ed82052c0bd9aa491769905e0ad0515cc5c7dd7dd5ca7092a74c438`.

Focused RED commands were run from `/Users/aaryanguglani/Projects/ensemble-lp` before the relevant implementation changes:

| Regression | Exact command | Observed RED |
|---|---|---|
| Outside origin symlink | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_outside_artifact_origin_symlink_is_rejected_without_changing_links -v` | Ran 1; 1 failure. `with_metadata=True` returned `issues=[]` instead of `invalid_artifact_origin`. |
| Outside fixture symlink | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_rejects_outside_fixture_symlink_with_structured_json -v` | Ran 1; 1 failure. CLI returned 0 instead of 1. |
| Post-check final-document swap | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_document_swap_after_origin_containment_check_cannot_read_outside -v` | Ran 1; 1 failure. Outside link text produced `missing_relative_target` instead of `symlinked_document`. |
| Invalid UTF-8 | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_reports_invalid_utf8_and_continues_other_documents -v` | Ran 1; 1 failure. Stdout was not JSON; stderr contained `Traceback` and `UnicodeDecodeError`. |
| Alternating parent race before directory-descriptor anchoring | `PYTHONDONTWRITEBYTECODE=1 TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_alternating_parent_race_cannot_match_checks_to_outside_open -v` | Ran 1; 1 failure. The pre-anchor candidate returned an outside-derived `missing_relative_target` instead of `unreadable_document`. |
| Non-regular Markdown FIFO | `PYTHONDONTWRITEBYTECODE=1 TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_rejects_nonregular_document_without_opening_it -v` | Ran 1; 1 failure on both original and pre-traversal-fix candidate. CLI returned 0 instead of 1. |
| Missing metadata below outside parent | `PYTHONDONTWRITEBYTECODE=1 TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch python3 -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_missing_origin_below_outside_parent_symlink_is_rejected -v` | Ran 1; 1 failure on both original and pre-missing-path-fix candidate. Returned `[]` instead of `invalid_artifact_origin`. |

The final regression file was also run in full against the preserved original production bytes:

```sh
cd /Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-kimi-repair-baseline-phqa8pzi
PYTHONDONTWRITEBYTECODE=1 \
TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch \
PYTHONPATH=. \
python3 -m unittest tools.tests.test_audit_docs -v
```

Result: **58 tests run, 18 failures + 1 error**. All 16 new adversarial test methods were RED; the failure count includes the four separate fixture-failure subtests. All 41 pre-existing tests and the intentional ordinary-only determinism control passed. The disappearing-file case reproduced `FileNotFoundError`; invalid UTF-8 and malformed/unreadable fixture variants reproduced their original tracebacks.

## GREEN and regression evidence

Final complete audit test command, run from `/Users/aaryanguglani/Projects/ensemble-lp`:

```sh
PYTHONDONTWRITEBYTECODE=1 \
TMPDIR=/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch \
python3 -m unittest tools.tests.test_audit_docs -v
```

Result: **58 tests run, 58 passed, 0 failed, 0 errors, 0 skipped** in 1.048 seconds. This includes all 41 original test identities plus 17 intentional additions. Programmatic collection comparison reported:

```json
{
  "baseline_count": 41,
  "current_count": 58,
  "missing_baseline_identities": [],
  "added_count": 17,
  "duplicate_current_identities": 0
}
```

The 17 additions cover outside origin metadata with and without metadata variants, outside fixture symlinks, malformed/missing/non-regular/invalid-UTF-8 fixtures, final and parent swaps, alternating parent races, inode replacement during open, single-snapshot reuse, invalid UTF-8, disappearance, descriptor `OSError`, non-regular Markdown, unavailable no-follow/dirfd support, unrelated first-party finding preservation, and ordinary-only deterministic CLI behavior.

Scoped Ruff:

```sh
ruff check --no-cache tools/audit_docs.py tools/tests/test_audit_docs.py
```

Result: exit 0, `All checks passed!` with Ruff 0.15.0.

No-bytecode compilation used Python 3.12.6 with `PYTHONDONTWRITEBYTECODE=1` and executed `compile(Path(name).read_bytes(), name, "exec")` for each owned Python file. Both compiled successfully; no project bytecode was written. The same identity-check process exited 0 after asserting the exact counts above.

Runtime identity:

- `python3`: `/usr/local/bin/python3`, Python 3.12.6
- `ruff`: `/Library/Frameworks/Python.framework/Versions/3.12/bin/ruff`, Ruff 0.15.0

## Final source hashes

| File | Bytes | SHA-256 |
|---|---:|---|
| `tools/audit_docs.py` | 33,947 | `ed56cfb4b61db330e7d7eb0d82911b358e5d8b4e14539c14b77570df591777d3` |
| `tools/tests/test_audit_docs.py` | 68,074 | `a6199c8b00bb0ba77d484b0345d79b7208c72de29ce9b099c9a6070f8b3c6d2b` |

## Residual platform and verification limits

- The secure open path was exercised on local macOS filesystems with Python 3.12.6. Platforms without `O_NOFOLLOW`, `O_DIRECTORY`, or `dir_fd` support intentionally receive structured unreadable-file failures rather than a fallback pathname read. Those alternate platforms were not executed.
- Device+inode checks depend on filesystem identity semantics. Network, foreign, inode-reusing, and non-POSIX filesystems were not tested.
- Deterministic monkeypatch hooks exercise the real public helper/main seams at final-swap, parent-swap, open-time identity replacement, post-link snapshot, disappearance, and read-error boundaries. They are regression evidence, not an exhaustive proof against every possible concurrent filesystem interleaving.
- For backward compatibility, direct `audit_json_fences(document)` and `audit_skill_frontmatter(document)` calls without an explicit root use `document.parent` as their local containment root. The CLI and `audit_links()` use the actual workspace root.
- No full workspace audit, backend/frontend suite, browser run, deployment, wallet, transaction, or external-network behavior was exercised. Coordinator-integrated verification and fresh independent reviews remain necessary.
