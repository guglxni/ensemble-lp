# Kimi Repair: Audit Workspace Root Path Normalization

## Scope and root cause

- Repaired `tools/audit_docs.py` only at `main()`: the active workspace root is now normalized once with `root = ROOT.resolve()` and that same root is used for fixture reads, `audit_script` containment, document traversal, safe relative paths, and every document check.
- Added `test_workspace_main_normalizes_unresolved_root_for_safe_relative_paths` to `tools/tests/test_audit_docs.py`. It uses an unresolved `root / ".." / root.name` spelling to reproduce the resolved-`__file__` versus unresolved-`ROOT` mismatch deterministically without depending on the host temporary-directory spelling.
- Root cause: `Path(__file__).resolve().relative_to(ROOT)` compared a resolved path under `/private/var` (or a normalized path without `..`) with an unresolved root under `/var` (or one retaining `..`). Later workspace reads and relative-path calculations had the same mixed-spelling risk.
- No containment or race defenses were relaxed. Descriptor-based no-follow reads, regular-file identity checks, symlink rejection, single-snapshot document checks, and structured failure behavior are unchanged.

## Runtime and baseline

- Working directory: `/Users/aaryanguglani/Projects/ensemble-lp`
- Declared launcher: `python`
- Resolved executable: `/Volumes/MacExt/Backups/dotfiles/hermes/installs/20879192c80acbde/environments/c308de0542c043189485eae3448f21e1/venv/bin/python`
- Runtime: Python 3.14.9 on macOS
- Ruff: 0.15.0
- Requested final `TMPDIR`: `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch`
- Pre-repair SHA-256:
  - `tools/audit_docs.py`: `ed56cfb4b61db330e7d7eb0d82911b358e5d8b4e14539c14b77570df591777d3`
  - `tools/tests/test_audit_docs.py`: `a6199c8b00bb0ba77d484b0345d79b7208c72de29ce9b099c9a6070f8b3c6d2b`
- Pre-repair audit test inventory: 58 identities; sorted IDs joined with `\n` and one trailing newline had SHA-256 `db9e2c6c2071bd96f4fc4fa614809efd4560740dcfbb0d1ef7f60a1533522438`.

## RED evidence

1. With the requested `/Volumes` scratch `TMPDIR`, the two pre-existing focused tests initially passed (2 tests, `OK`). That path does not itself expose the `/var` alias, so it was not a valid reproduction of the reported failure.
2. Reproduced the exact reported spelling mismatch with:

   ```sh
   TMPDIR=/var/folders/6f/k4k6lb_j2_x96s4h1bmhwzc80000gn/T \
     python -m unittest -v \
     tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_main_reports_disappearing_document_and_continues \
     tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_main_reuses_single_document_snapshot_across_checks
   ```

   Result before the fix: 2 tests, 2 errors. Both raised `ValueError` at `tools/audit_docs.py:703`; resolved `__file__` began `/private/var/...` while patched `ROOT` began `/var/...`.
3. Ran the new deterministic regression before the production edit with the requested scratch `TMPDIR`:

   ```sh
   python -m unittest -v \
     tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_main_normalizes_unresolved_root_for_safe_relative_paths
   ```

   Result before the fix: 1 test, 1 error at the same `relative_to(ROOT)` line because resolved `__file__` was not lexically below the root containing `..`.

## GREEN and final verification

- Focused exact-alias rerun, including the new regression, with `TMPDIR=/var/folders/6f/k4k6lb_j2_x96s4h1bmhwzc80000gn/T`: **3 tests, OK**, exit 0.
- Full helper suite with the requested scratch `TMPDIR`:

  ```sh
  python -m unittest discover -s tools/tests -v
  ```

  Result: **77 tests run, OK**, exit 0; 0 failures, 0 errors, and no skips reported.
- Audit-module identity check after adding the regression: **59 identities total**, exactly one new regression, and all **58 original identities preserved**. Removing only the new ID reproduced the original identity-set SHA-256 `db9e2c6c2071bd96f4fc4fa614809efd4560740dcfbb0d1ef7f60a1533522438`.
- Full Ruff gate:

  ```sh
  ruff check tools
  ```

  Result: `All checks passed!`, exit 0.
- Normal contained audit with the requested scratch `TMPDIR`:

  ```sh
  python tools/audit_docs.py --workspace
  ```

  Final result after this receipt was added: exit 0; `audit_script` = `tools/audit_docs.py`; **201 documents scanned**; **0 fixture problems**; **0 document problems**. The pre-receipt run scanned 200 documents with the same zero-problem result; the one-document increase is this receipt.

## Final source hashes

- `tools/audit_docs.py`: `2c9c6f75eddccec08c30bad0f9b9e9527beffb05f1c15f1317710e66530a2b6a`
- `tools/tests/test_audit_docs.py`: `f07abcd3b190d24b6823f4a6f210d4c7b52451eec551ad2543fd776de6e363ee`

## Residual limits

- This repair normalizes the active root at the `main()` composition boundary; it does not change the audit's document scope, origin allowlist, fixture validation, or filesystem race/security policy.
- The audit remains limited to documentation structure and the named synthetic mathematical fixture; it is not code compilation, AMM behavior testing, factual-source verification, or deployment validation.
- No self-approval is claimed. Fresh specification and quality reviews remain required.
