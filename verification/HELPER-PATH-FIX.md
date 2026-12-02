# Helper path repair receipt — 2026-11-29

## Symptom and root cause

The first baseline rerun during the new development task produced **17 failures** in the existing 54-test helper suite. Every failure had the same root cause: a subprocess invoked through macOS's `/var` symlink while `ROOT` was resolved through `/private/var`; `Path(__file__).relative_to(ROOT)` then raised `ValueError` before emitting structured JSON.

Focused reproduction:

```text
python -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_catches_bad_link -v
→ FAIL; /var/.../tools/audit_docs.py is not in the subpath of /private/var/...
```

## Test-first repair

Strengthened the existing healthy CLI test with `report["audit_script"] == "tools/audit_docs.py"`; it remained RED for the same path-resolution exception. Changed only the source expression to `Path(__file__).resolve().relative_to(ROOT)`.

Focused GREEN:

```text
python -m unittest tools.tests.test_audit_docs.DocumentationAuditTests.test_workspace_cli_with_healthy_full_fixture_returns_zero -v
→ Ran 1 test ... OK (exit 0)
```

Full regression:

```text
python -m unittest discover -s tools/tests -v
→ Ran 54 tests ... OK (exit 0)
```

Workspace audit after the new development documents:

```text
python tools/audit_docs.py --workspace
→ 149 documents scanned; 0 document problems; 0 fixture problems (exit 0)
```

## Current hashes

- `tools/audit_docs.py`: `7221bb7b8275c8edcc2b114a2104a75e722204f0914d04c0bb9f4faa34a5f65b`
- `tools/tests/test_audit_docs.py`: `03fc19823ef2befdf42d00a7970087732114e9bb07926e0884e2490ff9d056a8`
- Canonical fixture unchanged: `3e7edd07a12bf59ac84d8a02a8707ec3681d1d3e1994856748b0403aeddb1a93`

This is a documentation-helper compatibility repair, not a product test or a new helper-quality approval. Prior helper approvals remain historical and do not transfer to these changed bytes; fresh review is required before calling the modified helper scope independently approved.
