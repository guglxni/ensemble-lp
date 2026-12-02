# Documentation helper dependency-scope repair

**Status:** independently approved for documentation-helper scope compatibility only; see `HELPER-SCOPE-REVIEW.md`.

## Root cause

Adding the local backend virtualenv introduced vendored FastAPI Markdown under `backend/.venv`. The workspace auditor recursively treated every Markdown file as first-party documentation and applied the project's skill-frontmatter rules to the vendored `fastapi/SKILL.md`. This was a scope/enumeration defect, not a vendored-file defect and not a reason to edit third-party content.

## Test-first evidence

Before the production change, byte-for-byte copies of the two owned files were preserved and verified at `/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch/ensemblelp-helper-scope-baseline/`.

- Added `test_workspace_cli_excludes_dependency_and_build_documents` to `tools/tests/test_audit_docs.py`.
- RED command: `python -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_excludes_dependency_and_build_documents -v`.
- RED result: exit 1; the fixture reported four documents, including `.venv`, `node_modules`, and `dist`, and vendored skill-frontmatter findings.
- Implemented `workspace_documents()` with deterministic `os.walk` pruning of dependency/build directories. Retained research captures and all other first-party Markdown remain in scope.
- GREEN command: same focused unittest; result exit 0, one test passed.
- Full command: `python -m unittest discover -s tools/tests -v`; result **55 tests passed**, preserving the prior 54 test identities and adding the named scope regression.
- Workspace command: `python tools/audit_docs.py --workspace`; result exit 0, **171 documents scanned**, zero document problems, zero fixture problems, no `.venv`, `node_modules`, or `dist` documents in the report.

## Scope and limits

This is a documentation-helper compatibility/scope repair only. It does not approve backend behavior, frontend behavior, protocol integration, economics, security, deployment, or external publication. The previous `HELPER-PATH-REVIEW.md` approval remains bound to its earlier hashes; this repair requires its own independent review.

## Current owned-file hashes

- `tools/audit_docs.py`: `d6e81c365d4f3921a85ba0172c4de2bb2d7ffddda2e20818903bf7924ef50c29`.
- `tools/tests/test_audit_docs.py`: `507054e92919b605fe572b51647c5d8b29d0d826f25daf40fd295352bd3d17d3`.

The independent verdict is recorded separately in `verification/HELPER-SCOPE-REVIEW.md` after review completion.
