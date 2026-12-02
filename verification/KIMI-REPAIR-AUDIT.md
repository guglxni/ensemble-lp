# Kimi repair evidence: documentation audit K06 and K10

Status: repaired and locally verified; independent review is still required. This receipt is not an approval.

## Scope and root cause

Changed only `tools/audit_docs.py`, `tools/tests/test_audit_docs.py`, and this receipt. No Git, deployment, credential, chain, backend, frontend, mathematical, or documentation behavior was changed.

K06 was reproduced before implementation with a synthetic root and an outside-root Markdown symlink. On unmodified source, `os.walk(followlinks=False)` prevented directory descent but `Path.is_file()` followed the file symlink:

| Origin metadata | Direct behavior | CLI behavior |
|---|---|---|
| Absent | `Escape.md` admitted; `audit_links()` returned `[]` | Exit 0; valid JSON; 2 documents; no findings |
| Valid empty configuration | `Escape.md` admitted; `audit_links()` raised `ValueError` | Exit 1; no valid JSON; containment traceback |

K10 was independently reproduced by `ruff check --no-cache tools/audit_docs.py tools/tests/test_audit_docs.py`: one F401 for `from tools import audit_docs`. That import alone was removed; tests were not weakened.

## Implemented policy

- Every Markdown document symlink is rejected, whether its target is inside or outside the workspace. It is not followed, read, or audited.
- Rejected symlinks are excluded from `documents` and `documents_scanned`; the CLI emits one deterministic finding for each and exits nonzero. Ordinary in-root documents retain their prior auditing and deterministic ordering.
- Every non-symlink discovery candidate is resolved and checked for root containment before `is_file()` or content auditing.
- `artifact_origin()` performs the same guard before origin-metadata handling, so containment failure returns a finding rather than raising `ValueError`.
- Direct `audit_links()` calls inherit the `artifact_origin()` guard. Direct `audit_json_fences()` and `audit_skill_frontmatter()` calls reject symlinks before `read_text()`.
- Findings contain only the safe lexical in-root document path, never the resolved target, outside content, or an absolute target path.

Stable symlink finding emitted by the CLI:

```json
{
  "document": "Escape.md",
  "code": "symlinked_document",
  "detail": "document symlinks are not audited"
}
```

Direct helper findings omit `document`, consistent with existing helper behavior. A non-symlink document resolving outside the root uses code `document_outside_workspace` and detail `document resolves outside this workspace`.

## Source hashes and runtime

| File | Before repair | RED / final test bytes | Final implementation bytes |
|---|---|---|---|
| `tools/audit_docs.py` | `d6e81c365d4f3921a85ba0172c4de2bb2d7ffddda2e20818903bf7924ef50c29` | unchanged at RED | `cbd5366c9a4d05808258d400c43117b262f79c51143bd326094395e1d24ea4a8` |
| `tools/tests/test_audit_docs.py` | `507054e92919b605fe572b51647c5d8b29d0d826f25daf40fd295352bd3d17d3` | `566f17fc8ed82052c0bd9aa491769905e0ad0515cc5c7dd7dd5ca7092a74c438` | `566f17fc8ed82052c0bd9aa491769905e0ad0515cc5c7dd7dd5ca7092a74c438` |

Runtime: `/usr/local/bin/python3`, Python 3.12.6. Ruff: `/Library/Frameworks/Python.framework/Versions/3.12/bin/ruff`, Ruff 0.15.0. All test commands ran from `/Users/aaryanguglani/Projects/ensemble-lp` with `PYTHONDONTWRITEBYTECODE=1`.

## RED evidence

Baseline focused suite:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_audit_docs -v
Ran 38 tests in 0.663s — OK
```

The 38 exact `unittest.TestCase.id()` values were frozen in scratch before test edits. Three regressions were then added and run against the unchanged implementation hash above:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v \
  tools.tests.test_audit_docs.DocumentationAuditTests.test_outside_document_symlink_is_rejected_before_any_audit_read \
  tools.tests.test_audit_docs.DocumentationAuditTests.test_in_root_document_symlink_is_rejected_but_ordinary_document_is_audited \
  tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_rejects_outside_document_symlink_with_structured_json
Ran 3 tests in 0.065s — FAILED (failures=4, errors=1)
```

Observed RED causes were the intended defects: no-metadata direct audit returned `[]`; metadata direct audit raised `ValueError`; the in-root alias was admitted; no-metadata CLI admitted `Escape.md`; metadata CLI did not emit structured JSON.

## GREEN and regression evidence

Focused regressions after implementation:

```text
Ran 3 tests in 0.070s — OK
```

Complete focused suite:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tools.tests.test_audit_docs -v
Ran 41 tests in 0.681s — OK
```

Programmatic identity reconciliation reported baseline 38, current 41, missing `[]`, duplicates none, and exactly these three additions:

- `test_outside_document_symlink_is_rejected_before_any_audit_read`
- `test_in_root_document_symlink_is_rejected_but_ordinary_document_is_audited`
- `test_workspace_cli_rejects_outside_document_symlink_with_structured_json`

The original standalone repro was rerun unchanged against the repair. Both metadata variants reported: symlink not admitted, no direct exception, `symlinked_document`, CLI exit 1, valid JSON, no traceback, and one accepted ordinary document. The CLI tests also assert that outside sentinel content and absolute synthetic paths are absent from output.

Lint and no-bytecode compilation:

```text
ruff check --no-cache tools/audit_docs.py tools/tests/test_audit_docs.py
All checks passed!

PYTHONDONTWRITEBYTECODE=1 python3 -c 'from pathlib import Path; paths=[Path("tools/audit_docs.py"), Path("tools/tests/test_audit_docs.py")]; [compile(path.read_bytes(), str(path), "exec") for path in paths]; print("compiled=2 project_bytecode=0")'
compiled=2 project_bytecode=0
```

## Residual verification boundary

The integrated normal-workspace audit was deliberately left to the coordinator because other writers were active; no claim is made here about its final document count or integrated findings. The focused synthetic ordinary-document controls and all pre-existing audit tests pass. No self-approval, deployment, external effect, or production/security certification is asserted.
