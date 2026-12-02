import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
from decimal import Decimal
from pathlib import Path

import tools.audit_docs as audit_docs
from tools.audit_docs import (
    artifact_origin,
    audit_links,
    audit_json_fences,
    audit_skill_frontmatter,
    full_fixture_problems,
    normalized_sums_and_floor,
    workspace_documents,
)


class DocumentationAuditTests(unittest.TestCase):
    def test_relative_link_resolution_and_traversal_rejection(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-audit-") as temp:
            root = Path(temp)
            (root / "docs").mkdir()
            (root / "docs" / "OK.md").write_text("# present\n")
            (root / "README.md").write_text(
                "[ok](docs/OK.md) [bad](docs/MISSING.md) "
                "[outside](../../outside.md) [web](https://example.com/x_(y))\n"
            )
            issues = audit_links(root, root / "README.md")
            codes = [issue["code"] for issue in issues]
            self.assertEqual(codes.count("missing_relative_target"), 1)
            self.assertEqual(codes.count("target_outside_workspace"), 1)
            self.assertFalse(any(issue.get("target") == "docs/OK.md" for issue in issues))

    def test_outside_document_symlink_is_rejected_before_any_audit_read(self):
        expected = [{"code": "symlinked_document", "detail": "document symlinks are not audited"}]
        for with_metadata in (False, True):
            with self.subTest(with_metadata=with_metadata), tempfile.TemporaryDirectory(
                prefix="ensemblelp-document-symlink-", dir=os.environ.get("TMPDIR")
            ) as temp:
                base = Path(temp)
                root = base / "root"
                root.mkdir()
                outside = base / "outside.md"
                outside.write_text('# OUTSIDE_SENTINEL\n```json\n{"broken": }\n```\n')
                document = root / "Escape.md"
                document.symlink_to(outside)
                if with_metadata:
                    (root / "research").mkdir()
                    (root / "research" / "artifact-origins.json").write_text(json.dumps({
                        "schema_version": 1, "documents": {}, "directories": {},
                    }))
                self.assertEqual(audit_links(root, document), expected)
                self.assertEqual(audit_json_fences(document), expected)
                origin, origin_problems = artifact_origin(root, document)
                self.assertIsNone(origin)
                self.assertEqual(origin_problems, expected)
                self.assertEqual(workspace_documents(root), [])

    def test_document_swap_after_origin_containment_check_cannot_read_outside(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-document-race-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            root.mkdir()
            document = root / "README.md"
            document.write_text("# benign\n")
            outside = base / "outside.md"
            outside.write_text("[escape](OUTSIDE_SENTINEL.md)\n")
            original_artifact_origin = artifact_origin

            def swap_after_check(checked_root, checked_document):
                result = original_artifact_origin(checked_root, checked_document)
                checked_document.unlink()
                checked_document.symlink_to(outside)
                return result

            with mock.patch("tools.audit_docs.artifact_origin", side_effect=swap_after_check):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["symlinked_document"])
            self.assertNotIn("OUTSIDE_SENTINEL", json.dumps(issues))
            self.assertNotIn(str(base), json.dumps(issues))

    def test_parent_symlink_swap_after_containment_check_cannot_read_outside(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-parent-race-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            document = root / "docs" / "README.md"
            document.parent.mkdir(parents=True)
            document.write_text("# benign\n")
            outside_directory = base / "outside-directory"
            outside_directory.mkdir()
            (outside_directory / "README.md").write_text("[escape](OUTSIDE_SENTINEL.md)\n")
            original_artifact_origin = artifact_origin

            def swap_parent_after_check(checked_root, checked_document):
                result = original_artifact_origin(checked_root, checked_document)
                document.parent.rename(root / "docs-original")
                document.parent.symlink_to(outside_directory, target_is_directory=True)
                return result

            with mock.patch("tools.audit_docs.artifact_origin", side_effect=swap_parent_after_check):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["document_outside_workspace"])
            self.assertNotIn("OUTSIDE_SENTINEL", json.dumps(issues))
            self.assertNotIn(str(base), json.dumps(issues))

    def test_document_identity_change_during_open_is_rejected_before_read(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-identity-race-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            root.mkdir()
            document = root / "README.md"
            document.write_text("# benign\n")
            outside = base / "outside.md"
            outside.write_text("[escape](OUTSIDE_SENTINEL.md)\n")
            original_open = os.open
            original_read_text = Path.read_text

            def replace_with_new_file():
                document.unlink()
                shutil.copyfile(outside, document)

            def racy_open(path, flags, mode=0o777, **kwargs):
                final_component_open = kwargs.get("dir_fd") is not None and Path(path).name == document.name
                if Path(path) == document or final_component_open:
                    replace_with_new_file()
                return original_open(path, flags, mode, **kwargs)

            def racy_read_text(path, *args, **kwargs):
                if path == document:
                    replace_with_new_file()
                return original_read_text(path, *args, **kwargs)

            with mock.patch.object(os, "open", side_effect=racy_open), mock.patch.object(
                Path, "read_text", new=racy_read_text
            ):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["unreadable_document"])
            self.assertNotIn("OUTSIDE_SENTINEL", json.dumps(issues))
            self.assertNotIn(str(base), json.dumps(issues))

    def test_document_read_fails_closed_when_nofollow_is_unavailable(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-no-nofollow-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = root / "README.md"
            document.write_text("# benign\n")
            with mock.patch.object(os, "O_NOFOLLOW", 0):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["unreadable_document"])
            self.assertNotIn(str(root), json.dumps(issues))

    def test_document_read_fails_closed_without_dirfd_support(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-no-dirfd-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = root / "README.md"
            document.write_text("# benign\n")
            with mock.patch.object(os, "supports_dir_fd", set()):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["unreadable_document"])
            self.assertNotIn(str(root), json.dumps(issues))

    def test_document_descriptor_oserror_is_structured(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-read-oserror-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = root / "README.md"
            document.write_text("# benign\n")
            with mock.patch.object(os, "read", side_effect=OSError("synthetic read failure")):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["unreadable_document"])
            self.assertNotIn("synthetic read failure", json.dumps(issues))
            self.assertNotIn(str(root), json.dumps(issues))

    def test_alternating_parent_race_cannot_match_checks_to_outside_open(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-alternating-parent-race-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            inside_directory = root / "inside-docs"
            inside_directory.mkdir(parents=True)
            document = root / "docs" / "README.md"
            (inside_directory / "README.md").write_text("# benign\n")
            outside_directory = base / "outside-directory"
            outside_directory.mkdir()
            (outside_directory / "README.md").write_text("[escape](OUTSIDE_SENTINEL.md)\n")
            document.parent.symlink_to(inside_directory, target_is_directory=True)
            original_lstat = Path.lstat
            original_resolve = Path.resolve
            original_stat = Path.stat

            def point_parent(target):
                document.parent.unlink()
                document.parent.symlink_to(target, target_is_directory=True)

            def racy_lstat(path, *args, **kwargs):
                if path == document:
                    point_parent(outside_directory)
                return original_lstat(path, *args, **kwargs)

            def racy_resolve(path, *args, **kwargs):
                if path == document:
                    point_parent(inside_directory)
                return original_resolve(path, *args, **kwargs)

            def racy_stat(path, *args, **kwargs):
                if path == document:
                    point_parent(outside_directory)
                return original_stat(path, *args, **kwargs)

            with (
                mock.patch.object(Path, "lstat", new=racy_lstat),
                mock.patch.object(Path, "resolve", new=racy_resolve),
                mock.patch.object(Path, "stat", new=racy_stat),
            ):
                issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["unreadable_document"])
            self.assertNotIn("OUTSIDE_SENTINEL", json.dumps(issues))
            self.assertNotIn(str(base), json.dumps(issues))

    def test_missing_origin_below_outside_parent_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-parent-missing-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            root.mkdir()
            document = root / "README.md"
            document.write_text("# benign\n")
            outside_research = base / "outside-research"
            outside_research.mkdir()
            (root / "research").symlink_to(outside_research, target_is_directory=True)
            issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["invalid_artifact_origin"])
            self.assertNotIn(str(base), json.dumps(issues))

    def test_outside_artifact_origin_symlink_is_rejected_without_changing_links(self):
        for with_metadata in (False, True):
            with self.subTest(with_metadata=with_metadata), tempfile.TemporaryDirectory(
                prefix="ensemblelp-origin-symlink-", dir=os.environ.get("TMPDIR")
            ) as temp:
                base = Path(temp)
                root = base / "root"
                capture = root / "research" / "raw" / "capture.md"
                capture.parent.mkdir(parents=True)
                capture.write_text("[guide](/guide)\n")
                if with_metadata:
                    outside = base / "outside-origin.json"
                    outside.write_text(json.dumps({
                        "schema_version": 1,
                        "documents": {},
                        "directories": {"research/raw": {
                            "origin": "https://example.invalid",
                            "classification": "captured_reference",
                        }},
                    }))
                    (root / "research" / "artifact-origins.json").symlink_to(outside)
                    issues = audit_links(root, capture)
                    self.assertEqual([row["code"] for row in issues], ["invalid_artifact_origin"])
                    self.assertNotIn(str(base), json.dumps(issues))
                else:
                    self.assertEqual(
                        [row["code"] for row in audit_links(root, capture)],
                        ["missing_relative_target"],
                    )

    def test_in_root_document_symlink_is_rejected_but_ordinary_document_is_audited(self):
        expected = [{"code": "symlinked_document", "detail": "document symlinks are not audited"}]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-in-root-symlink-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            ordinary = root / "Ordinary.md"
            ordinary.write_text("# benign\n")
            document = root / "Alias.md"
            document.symlink_to(ordinary)
            self.assertEqual(workspace_documents(root), [ordinary])
            self.assertEqual(audit_links(root, document), expected)
            self.assertEqual(audit_json_fences(document), expected)
            self.assertEqual(audit_links(root, ordinary), [])
            self.assertEqual(audit_json_fences(ordinary), [])

    def test_json_fences_are_actually_parsed(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-audit-") as temp:
            doc = Path(temp) / "example.md"
            doc.write_text('```json\n{"ok": true}\n```\n```json\n{"broken": }\n```\n')
            issues = audit_json_fences(doc)
            self.assertEqual(len(issues), 1)
            self.assertEqual(issues[0]["code"], "invalid_json_fence")
            self.assertNotIn("broken", issues[0]["detail"])

    def test_matched_mismatched_closer_still_validates_invalid_json(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-audit-", dir=os.environ.get("TMPDIR")) as temp:
            doc = Path(temp) / "example.md"
            doc.write_text('```json\n{"broken": }\n```python\n```\n')
            issues = audit_json_fences(doc)
            codes = {row["code"] for row in issues}
            self.assertIn("mismatched_json_fence", codes)
            self.assertIn("invalid_json_fence", codes)

    def test_mismatched_json_fence_closer_is_reported(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-audit-", dir=os.environ.get("TMPDIR")) as temp:
            doc = Path(temp) / "example.md"
            doc.write_text('```json\n{"broken": }\n```python\n```\n')
            issues = audit_json_fences(doc)
            self.assertTrue(any(row["code"] == "invalid_json_fence" for row in issues), issues)
            self.assertTrue(any(row["code"] == "mismatched_json_fence" for row in issues), issues)

    def test_invalid_skill_description_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-audit-") as temp:
            doc = Path(temp) / "SKILL.md"
            doc.write_text("---\nname: ensemblelp\ndescription: " + "x" * 61 + "\n---\nbody\n")
            issues = audit_skill_frontmatter(doc)
            self.assertTrue(any(issue["code"] == "invalid_skill_description" for issue in issues))

    def test_fixture_validator_rejects_missing_and_nonfinite_numeric_shapes(self):
        source = Path(__file__).resolve().parents[2]
        fixture = json.loads((source / "research" / "integrator" / "math-fixture.json").read_text())
        fixture["eta"] = "NaN"
        fixture["weights_after_round"] = ["Infinity", "-Infinity"]
        fixture["scores_relative_nats"] = ["Infinity", "-Infinity"]
        fixture["losses"] = ["Infinity", "-Infinity"]
        problems = full_fixture_problems(fixture)
        self.assertTrue(any(row["field"] == "eta" and row["code"] == "invalid_numeric_scalar" for row in problems), problems)
        self.assertTrue(any(row["field"] == "scores_relative_nats" and row["code"] == "invalid_numeric_vector" for row in problems), problems)

    def test_full_fixture_validator_rejects_bool_schema_and_extra_dimensions(self):
        source = Path(__file__).resolve().parents[2]
        fixture = json.loads((source / "research" / "integrator" / "math-fixture.json").read_text())
        fixture["schema_version"] = True
        fixture["q_A_initial"] = ["0.2", "0.2", "0.2", "0.2", "0.19", "0.01"]
        problems = full_fixture_problems(fixture)
        codes_by_field = {row["field"]: row["code"] for row in problems}
        self.assertEqual(codes_by_field["schema_version"], "invalid_schema_version")
        self.assertEqual(codes_by_field["q_A_initial"], "wrong_vector_shape")

    def test_full_fixture_validator_requires_all_canonical_fields(self):
        source = Path(__file__).resolve().parents[2]
        fixture = json.loads((source / "research" / "integrator" / "math-fixture.json").read_text())
        self.assertEqual(full_fixture_problems(fixture), [])
        del fixture["weights_after_round"]
        self.assertIn(
            {"field": "weights_after_round", "code": "missing_required_field"},
            full_fixture_problems(fixture),
        )


    def test_full_fixture_validator_rejects_score_loss_relation_mutation(self):
        source = Path(__file__).resolve().parents[2]
        fixture = json.loads((source / "research" / "integrator" / "math-fixture.json").read_text())
        fixture["losses"][0] = "0.5"
        self.assertIn(
            {"field": "losses", "code": "derived_value_mismatch"},
            full_fixture_problems(fixture),
        )

    def test_full_fixture_validator_rejects_derived_result_mutation(self):
        source = Path(__file__).resolve().parents[2]
        fixture = json.loads((source / "research" / "integrator" / "math-fixture.json").read_text())
        fixture["weights_after_round"] = ["0.999", "0.001"]
        self.assertIn(
            {"field": "weights_after_round", "code": "derived_value_mismatch"},
            full_fixture_problems(fixture),
        )

    def test_math_invariants_and_negative_control(self):
        good = json.loads(json.dumps({
            "q_A_initial": ["0.10", "0.20", "0.40", "0.20", "0.10"],
            "q_A_deliberate_change": ["0.10", "0.15", "0.50", "0.15", "0.10"],
            "q_B": ["0.10", "0.10", "0.20", "0.25", "0.35"],
        }))
        self.assertEqual(normalized_sums_and_floor(good), [])
        bad = json.loads(json.dumps(good))
        bad["q_B"][0] = "0.00"
        self.assertTrue(normalized_sums_and_floor(bad))

    def test_workspace_cli_catches_bad_link(self):
        """CLI consumes --workspace and fails rather than checking only q."""
        source = Path(__file__).resolve().parents[2]
        scratch = os.environ.get("TMPDIR", tempfile.gettempdir())
        with tempfile.TemporaryDirectory(prefix="ensemblelp-cli-", dir=scratch) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "Present.md").write_text("# Present\n")
            (root / "README.md").write_text("[present](Present.md)\n[missing](Missing.md)\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertEqual(report.get("documents_scanned"), 2)
            self.assertEqual(
                [row for row in report["document_problems"] if row["code"] == "missing_relative_target"],
                [{"document": "README.md", "code": "missing_relative_target",
                  "detail": "local link target is absent", "line": 2, "target": "Missing.md"}],
            )

    def test_workspace_cli_reports_invalid_utf8_and_continues_other_documents(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-invalid-utf8-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "Bad.md").write_bytes(b"\xff\xfe")
            (root / "README.md").write_text("[missing](Missing.md)\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertEqual(report["documents"], ["Bad.md", "README.md"])
            self.assertEqual(report["documents_scanned"], 2)
            self.assertEqual(
                [row for row in report["document_problems"] if row["code"] == "unreadable_document"],
                [{"document": "Bad.md", "code": "unreadable_document",
                  "detail": "document cannot be read as a contained regular UTF-8 file"}],
            )
            self.assertTrue(any(
                row.get("document") == "README.md" and row["code"] == "missing_relative_target"
                for row in report["document_problems"]
            ), report)
            self.assertNotIn("Traceback", completed.stderr)
            self.assertNotIn(str(root), completed.stdout + completed.stderr)

    def test_workspace_main_normalizes_unresolved_root_for_safe_relative_paths(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-unresolved-root-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "README.md").write_text("# benign\n")
            unresolved_root = root / ".." / root.name
            stdout = io.StringIO()
            with (
                mock.patch.object(audit_docs, "ROOT", unresolved_root),
                mock.patch.object(audit_docs, "__file__", str(root / "tools" / "audit_docs.py")),
                mock.patch.object(sys, "argv", ["audit_docs.py", "--workspace"]),
                redirect_stdout(stdout),
            ):
                result = audit_docs.main()
            report = json.loads(stdout.getvalue())
            self.assertEqual(result, 0)
            self.assertEqual(report["audit_script"], "tools/audit_docs.py")
            self.assertEqual(report["documents"], ["README.md"])
            self.assertEqual(report["documents_scanned"], 1)
            self.assertEqual(report["document_problems"], [])

    def test_workspace_main_reports_disappearing_document_and_continues(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-disappearing-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            disappearing = root / "Disappearing.md"
            disappearing.write_text("# transient\n")
            (root / "README.md").write_text("[missing](Missing.md)\n")
            original_walk = audit_docs._workspace_document_audit

            def disappear_after_walk(checked_root):
                documents, problems = original_walk(checked_root)
                disappearing.unlink()
                return documents, problems

            stdout = io.StringIO()
            with (
                mock.patch.object(audit_docs, "ROOT", root),
                mock.patch.object(audit_docs, "__file__", str(root / "tools" / "audit_docs.py")),
                mock.patch.object(audit_docs, "_workspace_document_audit", side_effect=disappear_after_walk),
                mock.patch.object(sys, "argv", ["audit_docs.py", "--workspace"]),
                redirect_stdout(stdout),
            ):
                result = audit_docs.main()
            report = json.loads(stdout.getvalue())
            self.assertEqual(result, 1)
            self.assertEqual(report["documents"], ["Disappearing.md", "README.md"])
            self.assertEqual(report["documents_scanned"], 2)
            self.assertEqual(
                [row for row in report["document_problems"] if row["code"] == "unreadable_document"],
                [{"document": "Disappearing.md", "code": "unreadable_document",
                  "detail": "document cannot be read as a contained regular UTF-8 file"}],
            )
            self.assertTrue(any(
                row.get("document") == "README.md" and row["code"] == "missing_relative_target"
                for row in report["document_problems"]
            ), report)
            self.assertNotIn(str(root), stdout.getvalue())

    def test_workspace_main_reuses_single_document_snapshot_across_checks(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-snapshot-cli-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            self._copy_public_audit_workspace(source, root)
            document = root / "README.md"
            document.write_text("# benign\n")
            outside = base / "outside.md"
            outside.write_text('```json\n{"OUTSIDE_SENTINEL": }\n```\n')
            original_links = audit_docs.audit_links

            def swap_after_links(*args, **kwargs):
                result = original_links(*args, **kwargs)
                document.unlink()
                shutil.copyfile(outside, document)
                return result

            stdout = io.StringIO()
            with (
                mock.patch.object(audit_docs, "ROOT", root),
                mock.patch.object(audit_docs, "__file__", str(root / "tools" / "audit_docs.py")),
                mock.patch.object(audit_docs, "audit_links", side_effect=swap_after_links),
                mock.patch.object(sys, "argv", ["audit_docs.py", "--workspace"]),
                redirect_stdout(stdout),
            ):
                result = audit_docs.main()
            report = json.loads(stdout.getvalue())
            self.assertEqual(result, 0)
            self.assertEqual(report["documents"], ["README.md"])
            self.assertEqual(report["documents_scanned"], 1)
            self.assertEqual(report["document_problems"], [])
            self.assertNotIn("OUTSIDE_SENTINEL", stdout.getvalue())
            self.assertNotIn(str(base), stdout.getvalue())

    @staticmethod
    def _copy_public_audit_workspace(source, root):
        # These CLI fixtures exercise the auditor, not unrelated tool documentation.
        shutil.copytree(
            source / "tools",
            root / "tools",
            ignore=shutil.ignore_patterns("__pycache__", "demo", "reactive", "testnet", "testnet_live", "vault_demo"),
        )
        (root / "research" / "integrator").mkdir(parents=True)
        shutil.copy2(
            source / "research" / "integrator" / "math-fixture.json",
            root / "research" / "integrator" / "math-fixture.json",
        )
        shutil.copy2(source / "research" / "artifact-origins.json", root / "research" / "artifact-origins.json")

    @staticmethod
    def _read_cli_report(completed):
        if completed.returncode not in (0, 1) or not completed.stdout.startswith("{"):
            raise AssertionError("checker did not emit structured audit JSON; stderr is " + completed.stderr[-1500:])
        return json.loads(completed.stdout)

    def test_workspace_cli_with_healthy_full_fixture_returns_zero(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-cli-positive-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "README.md").write_text("# benign\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 0)
            self.assertEqual(report["audit_script"], "tools/audit_docs.py")
            self.assertEqual(report["fixture_problems"], [])
            self.assertEqual(report["document_problems"], [])

    def test_workspace_cli_ordinary_only_runs_are_deterministic(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-deterministic-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "Present.md").write_text("# Present\n")
            (root / "README.md").write_text("[present](Present.md)\n")
            command = [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"]
            first = subprocess.run(command, cwd=root, capture_output=True, check=False)
            second = subprocess.run(command, cwd=root, capture_output=True, check=False)
            self.assertEqual(first.returncode, 0)
            self.assertEqual(second.returncode, 0)
            self.assertEqual(first.stdout, second.stdout)
            self.assertEqual(first.stderr, b"")
            self.assertEqual(second.stderr, b"")
            report = json.loads(first.stdout)
            self.assertEqual(report["documents"], ["Present.md", "README.md"])
            self.assertEqual(report["documents_scanned"], 2)
            self.assertEqual(report["fixture_problems"], [])
            self.assertEqual(report["document_problems"], [])

    def test_workspace_cli_rejects_outside_document_symlink_with_structured_json(self):
        source = Path(__file__).resolve().parents[2]
        expected = [{
            "document": "Escape.md",
            "code": "symlinked_document",
            "detail": "document symlinks are not audited",
        }]
        for with_metadata in (False, True):
            with self.subTest(with_metadata=with_metadata), tempfile.TemporaryDirectory(
                prefix="ensemblelp-symlink-cli-", dir=os.environ.get("TMPDIR")
            ) as temp:
                base = Path(temp)
                root = base / "root"
                self._copy_public_audit_workspace(source, root)
                if not with_metadata:
                    (root / "research" / "artifact-origins.json").unlink()
                outside = base / "outside.md"
                outside.write_text('# OUTSIDE_SENTINEL\n```json\n{"broken": }\n```\n')
                (root / "README.md").write_text("# benign\n")
                (root / "Escape.md").symlink_to(outside)
                completed = subprocess.run(
                    [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                    cwd=root, text=True, capture_output=True, check=False,
                )
                report = self._read_cli_report(completed)
                self.assertEqual(completed.returncode, 1)
                self.assertNotIn("Traceback", completed.stderr)
                self.assertEqual(report["documents"], ["README.md"])
                self.assertEqual(report["documents_scanned"], 1)
                self.assertEqual(report["document_problems"], expected)
                self.assertNotIn("OUTSIDE_SENTINEL", completed.stdout + completed.stderr)
                self.assertNotIn(str(base), completed.stdout)

    def test_workspace_cli_rejects_nonregular_document_without_opening_it(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-nonregular-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            os.mkfifo(root / "Pipe.md")
            (root / "README.md").write_text("# benign\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False, timeout=10,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertEqual(report["documents"], ["README.md"])
            self.assertEqual(report["documents_scanned"], 1)
            self.assertEqual(report["document_problems"], [{
                "document": "Pipe.md",
                "code": "unreadable_document",
                "detail": "document cannot be read as a contained regular UTF-8 file",
            }])
            self.assertNotIn("Traceback", completed.stderr)
            self.assertNotIn(str(root), completed.stdout + completed.stderr)

    def test_workspace_cli_rejects_outside_origin_symlink_without_suppressing_other_findings(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-symlink-cli-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            self._copy_public_audit_workspace(source, root)
            capture = root / "research" / "raw" / "capture.md"
            capture.parent.mkdir(parents=True)
            capture.write_text("[guide](/guide)\n")
            outside = base / "outside-origin.json"
            outside.write_text(json.dumps({
                "schema_version": 1,
                "documents": {},
                "directories": {"research/raw": {
                    "origin": "https://example.invalid",
                    "classification": "captured_reference",
                }},
            }))
            origins_path = root / "research" / "artifact-origins.json"
            origins_path.unlink()
            origins_path.symlink_to(outside)
            (root / "README.md").write_text("[missing](Missing.md)\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertEqual(report["documents"], ["README.md", "research/raw/capture.md"])
            self.assertEqual(report["documents_scanned"], 2)
            self.assertTrue(any(
                row.get("document") == "research/raw/capture.md"
                and row["code"] == "invalid_artifact_origin"
                for row in report["document_problems"]
            ), report)
            self.assertTrue(any(
                row.get("document") == "README.md" and row["code"] == "missing_relative_target"
                for row in report["document_problems"]
            ), report)
            self.assertNotIn("Traceback", completed.stderr)
            self.assertNotIn(str(base), completed.stdout + completed.stderr)

    def test_workspace_cli_excludes_dependency_and_build_documents(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-scope-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "README.md").write_text("# first-party documentation\n")
            vendored_documents = (
                "backend/.venv/lib/python3.12/site-packages/fastapi/SKILL.md",
                "frontend/node_modules/example/SKILL.md",
                "frontend/dist/generated.md",
            )
            for relative in vendored_documents:
                document = root / relative
                document.parent.mkdir(parents=True, exist_ok=True)
                document.write_text("---\nname: vendored\n---\nnot a first-party skill\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
            self.assertEqual(report["documents"], ["README.md"])
            self.assertEqual(report["documents_scanned"], 1)
            self.assertEqual(report["document_problems"], [])

    def test_workspace_cli_rejects_outside_fixture_symlink_with_structured_json(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-fixture-symlink-cli-", dir=os.environ.get("TMPDIR")) as temp:
            base = Path(temp)
            root = base / "root"
            self._copy_public_audit_workspace(source, root)
            fixture_path = root / "research" / "integrator" / "math-fixture.json"
            outside = base / "outside-fixture.json"
            shutil.copy2(fixture_path, outside)
            fixture_path.unlink()
            fixture_path.symlink_to(outside)
            (root / "README.md").write_text("# benign\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertEqual(report["fixture_problems"], [{"field": "fixture", "code": "unreadable_fixture"}])
            self.assertEqual(report["documents"], ["README.md"])
            self.assertEqual(report["documents_scanned"], 1)
            self.assertEqual(report["document_problems"], [])
            self.assertNotIn("Traceback", completed.stderr)
            self.assertNotIn(str(base), completed.stdout + completed.stderr)

    def test_workspace_cli_reports_fixture_read_and_json_failures(self):
        source = Path(__file__).resolve().parents[2]
        variants = (
            ("malformed", "invalid_fixture_json"),
            ("invalid_utf8", "unreadable_fixture"),
            ("missing", "unreadable_fixture"),
            ("non_regular", "unreadable_fixture"),
        )
        for variant, expected_code in variants:
            with self.subTest(variant=variant), tempfile.TemporaryDirectory(
                prefix="ensemblelp-fixture-unreadable-cli-", dir=os.environ.get("TMPDIR")
            ) as temp:
                root = Path(temp)
                self._copy_public_audit_workspace(source, root)
                fixture_path = root / "research" / "integrator" / "math-fixture.json"
                if variant == "malformed":
                    fixture_path.write_text("{not json")
                elif variant == "invalid_utf8":
                    fixture_path.write_bytes(b"\xff\xfe")
                elif variant == "missing":
                    fixture_path.unlink()
                else:
                    fixture_path.unlink()
                    fixture_path.mkdir()
                (root / "README.md").write_text("# benign\n")
                completed = subprocess.run(
                    [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                    cwd=root, text=True, capture_output=True, check=False,
                )
                report = self._read_cli_report(completed)
                self.assertEqual(completed.returncode, 1)
                self.assertEqual(report["fixture_problems"], [{"field": "fixture", "code": expected_code}])
                self.assertEqual(report["documents"], ["README.md"])
                self.assertEqual(report["documents_scanned"], 1)
                self.assertEqual(report["document_problems"], [])
                self.assertNotIn("Traceback", completed.stderr)
                self.assertNotIn(str(root), completed.stdout + completed.stderr)

    def test_workspace_cli_rejects_independent_fixture_field_mutations(self):
        source = Path(__file__).resolve().parents[2]
        mutations = [
            ("prior_weights", ["0", "0"], "invalid_probability_vector"),
            ("observed_outcome_for_math_example", ["1", "1", "1", "1", "1"], "mass_not_one"),
        ]
        for field, value, expected_code in mutations:
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory(prefix="ensemblelp-fixture-cli-", dir=os.environ.get("TMPDIR")) as temp:
                    root = Path(temp)
                    self._copy_public_audit_workspace(source, root)
                    fixture_path = root / "research" / "integrator" / "math-fixture.json"
                    fixture = json.loads(fixture_path.read_text())
                    fixture[field] = value
                    fixture_path.write_text(json.dumps(fixture))
                    (root / "README.md").write_text("# benign\n")
                    completed = subprocess.run(
                        [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                        cwd=root, text=True, capture_output=True, check=False,
                    )
                    report = self._read_cli_report(completed)
                    self.assertEqual(completed.returncode, 1)
                    self.assertTrue(any(row.get("code") == expected_code for row in report["fixture_problems"]), report)


    def test_fixture_cli_mutations_cover_parameter_and_output_domains(self):
        source = Path(__file__).resolve().parents[2]
        mutations = [
            ("eta", "-0.1", "invalid_parameter_domain"),
            ("tau", "1.1", "invalid_parameter_domain"),
            ("weights_after_round", ["0", "1"], "invalid_probability_vector"),
            ("schema_version", True, "invalid_schema_version"),
            ("bins", ["far-below", "below", "center", "above", "other"], "invalid_bin_names"),
            ("scores_relative_nats", ["1", "1"], "derived_value_mismatch"),
            ("losses", ["NaN", "Infinity"], "invalid_numeric_vector"),
        ]
        for field, value, expected_code in mutations:
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory(prefix="ensemblelp-fixture-domain-cli-", dir=os.environ.get("TMPDIR")) as temp:
                    root = Path(temp)
                    self._copy_public_audit_workspace(source, root)
                    fixture_path = root / "research" / "integrator" / "math-fixture.json"
                    fixture = json.loads(fixture_path.read_text())
                    fixture[field] = value
                    fixture_path.write_text(json.dumps(fixture))
                    (root / "README.md").write_text("# benign\n")
                    completed = subprocess.run(
                        [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                        cwd=root, text=True, capture_output=True, check=False,
                    )
                    report = self._read_cli_report(completed)
                    self.assertEqual(completed.returncode, 1)
                    self.assertTrue(any(row.get("code") == expected_code for row in report["fixture_problems"]), report)

    def test_workspace_cli_reports_malformed_json_fence_closer(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-fence-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "README.md").write_text('```json\n{"broken": }\n```python\n```\n')
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertTrue(any(row["code"] == "mismatched_json_fence" for row in report["document_problems"]), report)
            self.assertTrue(any(row["code"] == "invalid_json_fence" for row in report["document_problems"]), report)

    def test_workspace_cli_rejects_captured_absolute_origin_escape(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            (root / "research" / "raw").mkdir(parents=True)
            (root / "research" / "raw" / "capture.md").write_text("[escape](https://evil.invalid/path)\n")
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "directories": {"research/raw": {
                    "origin": "https://example.invalid", "classification": "captured_reference"
                }},
                "documents": {},
            }))
            (root / "README.md").write_text("# benign\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertTrue(any(
                row.get("document") == "research/raw/capture.md" and row["code"] == "invalid_upstream_link"
                and row.get("target") == "https://evil.invalid/path"
                for row in report["document_problems"]
            ), report)

    def test_captured_malformed_url_is_structured_and_other_hosts_stay_rejected(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-malformed-url-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = self._write_allowlisted_capture(
                root,
                "[malformed](https://[::1) [same](https://example.invalid/guide) "
                "[blocked](https://evil.invalid/path)\n",
                ["github.com"],
            )
            issues = audit_links(root, document)
            self.assertEqual(
                [(row["code"], row.get("target")) for row in issues],
                [("invalid_upstream_link", "https://[::1"),
                 ("invalid_upstream_link", "https://evil.invalid/path")],
            )

    def test_workspace_cli_reports_malformed_captured_url_as_structured_json(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-malformed-url-cli-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            capture = root / "research" / "raw" / "capture.md"
            capture.parent.mkdir(parents=True)
            capture.write_text(
                "[malformed](https://[::1) [same](https://example.invalid/guide) "
                "[blocked](https://evil.invalid/path)\n"
            )
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "directories": {"research/raw": {
                    "origin": "https://example.invalid", "classification": "captured_reference",
                    "allowed_https_hostnames": ["github.com"],
                }},
                "documents": {},
            }))
            (root / "README.md").write_text("# benign\n")
            capture.write_text("[same](https://example.invalid/guide)\n")
            positive = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            positive_report = self._read_cli_report(positive)
            self.assertEqual(positive.returncode, 0, positive.stdout + positive.stderr)
            self.assertEqual(positive_report["fixture_problems"], [])
            self.assertEqual(positive_report["document_problems"], [])

            capture.write_text(
                "[malformed](https://[::1) [same](https://example.invalid/guide) "
                "[blocked](https://evil.invalid/path)\n"
            )
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertNotIn("Traceback", completed.stderr)
            malformed_rows = [
                row for row in report["document_problems"]
                if row.get("document") == "research/raw/capture.md"
            ]
            self.assertEqual(
                [(row["code"], row.get("target")) for row in malformed_rows],
                [("invalid_upstream_link", "https://[::1"),
                 ("invalid_upstream_link", "https://evil.invalid/path")],
            )

    def test_captured_absolute_links_must_match_declared_https_origin(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-escape-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research" / "raw").mkdir(parents=True)
            document = root / "research" / "raw" / "capture.md"
            metadata = root / "research" / "artifact-origins.json"
            metadata.write_text(json.dumps({
                "schema_version": 1,
                "directories": {"research/raw": {
                    "origin": "https://example.invalid", "classification": "captured_reference"
                }},
                "documents": {},
            }))
            document.write_text("[same](https://example.invalid/guide) [escape](https://evil.invalid/path)\n")
            issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["invalid_upstream_link"])
            self.assertEqual(issues[0]["target"], "https://evil.invalid/path")

    def test_captured_origin_rejects_scheme_relative_and_off_https_targets(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-protocol-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research" / "raw").mkdir(parents=True)
            document = root / "research" / "raw" / "capture.md"
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "directories": {"research/raw": {"origin": "https://example.invalid", "classification": "captured_reference"}},
                "documents": {},
            }))
            document.write_text("[escape](//evil.invalid/path) [downgrade](http://example.invalid/path)\n")
            issues = audit_links(root, document)
            self.assertEqual([row["target"] for row in issues], ["//evil.invalid/path", "http://example.invalid/path"])
            self.assertEqual([row["code"] for row in issues], ["invalid_upstream_link", "invalid_upstream_link"])

    def test_captured_source_root_link_uses_declared_origin(self):
        """Owned reference captures keep bytes but resolve upstream web paths."""
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research" / "raw" / "nested").mkdir(parents=True)
            document = root / "research" / "raw" / "nested" / "capture.md"
            document.write_text("[upstream](/guide)\n")
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "directories": {"research/raw": {"origin": "https://example.invalid", "classification": "captured_reference"}},
                "documents": {},
            }))
            self.assertEqual(audit_links(root, document), [])




    def test_captured_origin_configuration_rejects_authority_bypass(self):
        for origin in ("https://user@example.invalid", "https://example.invalid:444"):
            with self.subTest(origin=origin), tempfile.TemporaryDirectory(prefix="ensemblelp-origin-config-", dir=os.environ.get("TMPDIR")) as temp:
                root = Path(temp)
                (root / "research" / "raw").mkdir(parents=True)
                document = root / "research" / "raw" / "capture.md"
                document.write_text("[guide](/guide)\n")
                (root / "research" / "artifact-origins.json").write_text(json.dumps({
                    "schema_version": 1,
                    "directories": {"research/raw": {"origin": origin, "classification": "captured_reference"}},
                    "documents": {},
                }))
                self.assertEqual([row["code"] for row in audit_links(root, document)], ["invalid_artifact_origin"])
    def test_unmatched_captured_origin_does_not_hide_unrelated_invalid_configuration(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-configuration-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research" / "raw").mkdir(parents=True)
            document = root / "research" / "raw" / "capture.md"
            document.write_text("[bad](https://evil.invalid/path)\n")
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "documents": {"research/elsewhere.md": {
                    "origin": "http://evil.invalid", "classification": "captured_reference"
                }},
                "directories": {"research/raw": {
                    "origin": "https://example.invalid", "classification": "captured_reference"
                }},
            }))
            self.assertEqual(audit_links(root, document), [{
                "code": "invalid_upstream_link",
                "detail": "captured link cannot escape its declared HTTPS origin",
                "line": 1,
                "target": "https://evil.invalid/path",
            }])

    def test_captured_origin_path_is_allowed_for_repository_blob_reference(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-repository-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research").mkdir(parents=True)
            document = root / "research" / "captured.md"
            document.write_text("[source](../../guide.md)\n")
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "documents": {"research/captured.md": {
                    "origin": "https://github.com/ethereum/ERCs/blob/abc123/ERCS/erc-4626.md",
                    "classification": "captured_reference",
                }},
                "directories": {},
            }))
            self.assertEqual(audit_links(root, document), [])

    def test_unmapped_project_artifact_still_rejects_web_root_path(self):
        """Origin mapping is allowlisted and cannot change ordinary docs."""
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-negative-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research" / "other").mkdir(parents=True)
            document = root / "research" / "other" / "capture.md"
            document.write_text("[not-mapped](/guide)\n")
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "directories": {
                    "research/raw": {"origin": "https://example.invalid", "classification": "captured_reference"}
                },
                "documents": {},
            }))
            self.assertEqual([row["code"] for row in audit_links(root, document)], ["missing_relative_target"])

    def test_root_absolute_links_resolve_from_project_root_without_weakening_containment(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-root-links-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "docs" / "nested").mkdir(parents=True)
            document = root / "docs" / "nested" / "README.md"
            document.write_text(
                "[root](/MATH.md) [nested-root](/docs/nested/target.md) "
                "[missing](/absent.md) [escape](/../outside.md)\n"
            )
            (root / "MATH.md").write_text("# math\n")
            (root / "docs" / "nested" / "target.md").write_text("# target\n")
            (root / "outside.md").write_text("# in-workspace, not escaped\n")
            issues = audit_links(root, document)
            self.assertEqual(
                [(row["code"], row.get("target")) for row in issues],
                [("missing_relative_target", "/absent.md"), ("target_outside_workspace", "/../outside.md")],
            )

    def test_artifact_origin_escaping_mappings_fail_closed_without_reading_outside(self):
        for mapping_kind in ("relative", "absolute"):
            with self.subTest(mapping_kind=mapping_kind), tempfile.TemporaryDirectory(
                prefix="ensemblelp-origin-path-", dir=os.environ.get("TMPDIR")
            ) as temp:
                root = Path(temp)
                (root / "research" / "raw").mkdir(parents=True)
                document = root / "research" / "raw" / "inside.md"
                document.write_text("[guide](/guide)\n")
                key = "../outside/capture.md" if mapping_kind == "relative" else str(root.parent / f"{root.name}-outside-capture.md")
                outside = Path(key) if Path(key).is_absolute() else (root / key).resolve()
                self.assertFalse(outside.exists())
                (root / "research" / "artifact-origins.json").write_text(json.dumps({
                    "schema_version": 1,
                    "documents": {key: {
                        "origin": "https://example.invalid", "classification": "captured_reference"
                    }},
                    "directories": {},
                }))
                issues = audit_links(root, document)
                self.assertEqual([row["code"] for row in issues], ["invalid_artifact_origin"])
                self.assertEqual(issues[0].get("mapping"), key)
                self.assertFalse(outside.exists())

    def test_workspace_cli_rejects_escaping_artifact_origin_mapping_as_structured_json(self):
        source = Path(__file__).resolve().parents[2]
        for mapping_kind in ("relative", "absolute"):
            with self.subTest(mapping_kind=mapping_kind), tempfile.TemporaryDirectory(
                prefix="ensemblelp-origin-cli-escape-", dir=os.environ.get("TMPDIR")
            ) as temp:
                root = Path(temp)
                self._copy_public_audit_workspace(source, root)
                (root / "README.md").write_text("# benign\n")
                mapping = "../outside" if mapping_kind == "relative" else str(root.parent / f"{root.name}-external-origin")
                (root / "research" / "artifact-origins.json").write_text(json.dumps({
                    "schema_version": 1,
                    "documents": {},
                    "directories": {mapping: {
                        "origin": "https://example.invalid", "classification": "captured_reference"
                    }},
                }))
                completed = subprocess.run(
                    [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                    cwd=root, text=True, capture_output=True, check=False,
                )
                report = self._read_cli_report(completed)
                self.assertEqual(completed.returncode, 1)
                self.assertNotIn("Traceback", completed.stderr)
                self.assertTrue(any(
                    row.get("code") == "invalid_artifact_origin"
                    and row.get("mapping") == mapping
                    for row in report["document_problems"]
                ), report)

    def test_fixture_validator_recomputes_multiplicative_prior_hedge(self):
        source = Path(__file__).resolve().parents[2]
        fixture = json.loads((source / "research" / "integrator" / "math-fixture.json").read_text())
        fixture["prior_weights"] = ["0.9", "0.1"]
        prior = list(map(Decimal, fixture["prior_weights"]))
        q_a = list(map(Decimal, fixture["q_A_initial"]))
        q_change = list(map(Decimal, fixture["q_A_deliberate_change"]))
        q_b = list(map(Decimal, fixture["q_B"]))
        fixture["ensemble_initial"] = [str(q_a[i] * prior[0] + q_b[i] * prior[1]) for i in range(5)]
        fixture["ensemble_changed"] = [str(q_change[i] * prior[0] + q_b[i] * prior[1]) for i in range(5)]
        losses = list(map(Decimal, fixture["losses"]))
        eta, tau = map(Decimal, (fixture["eta"], fixture["tau"]))
        raw = [
            (Decimal(1) - tau) * prior[i] * (-eta * losses[i]).exp() + tau * prior[i]
            for i in range(2)
        ]
        fixture["weights_after_round"] = [str(raw[0] / sum(raw)), str(Decimal(1) - raw[0] / sum(raw))]
        self.assertEqual(full_fixture_problems(fixture), [])

    def test_artifact_origin_cannot_masquerade_as_project_document(self):
        """Captured-source classification is limited to the research tree."""
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-scope-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            (root / "research").mkdir()
            (root / "README.md").write_text("[secret bypass](/guide)\n")
            (root / "research" / "artifact-origins.json").write_text(json.dumps({
                "schema_version": 1,
                "directories": {},
                "documents": {"README.md": {
                    "origin": "https://example.invalid",
                    "classification": "captured_reference",
                }},
            }))
            self.assertEqual(
                [row["code"] for row in audit_links(root, root / "README.md")],
                ["invalid_artifact_origin"],
            )

    def test_captured_origin_rejects_malformed_configuration(self):
        payloads = (
            "{not json",
            json.dumps([]),
            json.dumps({"schema_version": True, "documents": {}, "directories": {}}),
        )
        for payload in payloads:
            with self.subTest(payload=payload), tempfile.TemporaryDirectory(
                prefix="ensemblelp-origin-malformed-", dir=os.environ.get("TMPDIR")
            ) as temp:
                root = Path(temp)
                (root / "research" / "raw").mkdir(parents=True)
                document = root / "research" / "raw" / "capture.md"
                document.write_text("[guide](/guide)\n")
                (root / "research" / "artifact-origins.json").write_text(payload)
                self.assertEqual(
                    [row["code"] for row in audit_links(root, document)],
                    ["invalid_artifact_origin"],
                )

    def test_captured_allowlist_accepts_same_origin_and_explicit_github_host(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-allowlist-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = self._write_allowlisted_capture(
                root,
                "[same](/guide) [external](https://github.com/Uniswap/v4-core) "
                "[default-port](https://github.com:443/Uniswap/v4-core)\n",
                ["github.com"],
            )
            self.assertEqual(audit_links(root, document), [])

    def test_captured_allowlist_rejects_arbitrary_hosts_and_authority_bypasses(self):
        targets = (
            "https://evil.invalid/path",
            "http://github.com/path",
            "https://user@github.com/path",
            "https://github.com:444/path",
            "https://api.github.com/path",
            "https://github.com.evil.invalid/path",
        )
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-allowlist-negative-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = self._write_allowlisted_capture(
                root,
                "\n".join(f"[case{i}]({target})" for i, target in enumerate(targets)),
                ["github.com"],
            )
            issues = audit_links(root, document)
            self.assertEqual([row["code"] for row in issues], ["invalid_upstream_link"] * len(targets))
            self.assertEqual([row["target"] for row in issues], list(targets))

    def test_captured_allowlist_rejects_explicit_nondefault_port(self):
        with tempfile.TemporaryDirectory(prefix="ensemblelp-origin-port-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            document = self._write_allowlisted_capture(
                root, "[port](https://github.com:444/path)\n", ["github.com"]
            )
            self.assertEqual([row["code"] for row in audit_links(root, document)], ["invalid_upstream_link"])

    def test_captured_allowlist_rejects_malformed_hostname_rules(self):
        invalid_rules = (
            None,
            False,
            "github.com",
            [True],
            ["GitHub.com"],
            ["https://github.com"],
            ["github.com/path"],
            ["user@github.com"],
            ["github.com?query"],
            ["github.com#fragment"],
            ["github.com:443"],
            ["-github.com"],
            ["github..com"],
        )
        for allowed in invalid_rules:
            with self.subTest(allowed=allowed), tempfile.TemporaryDirectory(
                prefix="ensemblelp-origin-allowlist-config-", dir=os.environ.get("TMPDIR")
            ) as temp:
                root = Path(temp)
                document = self._write_allowlisted_capture(root, "[guide](/guide)\n", allowed)
                self.assertEqual(
                    [row["code"] for row in audit_links(root, document)],
                    ["invalid_artifact_origin"],
                )

    def test_workspace_cli_uses_explicit_host_allowlist_and_rejects_unlisted_host(self):
        source = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory(prefix="ensemblelp-cli-allowlist-", dir=os.environ.get("TMPDIR")) as temp:
            root = Path(temp)
            self._copy_public_audit_workspace(source, root)
            capture = root / "research" / "uniswap-stack" / "notes" / "docs" / "capture.md"
            capture.parent.mkdir(parents=True)
            capture.write_text(
                "[allowed](https://github.com/Uniswap/v4-core) "
                "[blocked](https://evil.invalid/path)\n"
            )
            origins_path = root / "research" / "artifact-origins.json"
            origins = json.loads(origins_path.read_text())
            origins["directories"]["research/uniswap-stack/notes/docs"]["allowed_https_hostnames"] = ["github.com"]
            origins_path.write_text(json.dumps(origins))
            (root / "README.md").write_text("# benign\n")
            completed = subprocess.run(
                [sys.executable, str(root / "tools" / "audit_docs.py"), "--workspace"],
                cwd=root, text=True, capture_output=True, check=False,
            )
            report = self._read_cli_report(completed)
            self.assertEqual(completed.returncode, 1)
            self.assertEqual(
                [
                    (row.get("document"), row.get("target"), row["code"])
                    for row in report["document_problems"]
                    if row.get("document") == "research/uniswap-stack/notes/docs/capture.md"
                ],
                [("research/uniswap-stack/notes/docs/capture.md", "https://evil.invalid/path", "invalid_upstream_link")],
            )

    @staticmethod
    def _write_allowlisted_capture(root, text, allowed):
        document = root / "research" / "raw" / "capture.md"
        document.parent.mkdir(parents=True)
        document.write_text(text)
        (root / "research" / "artifact-origins.json").write_text(json.dumps({
            "schema_version": 1,
            "directories": {"research/raw": {
                "origin": "https://example.invalid", "classification": "captured_reference",
                "allowed_https_hostnames": allowed,
            }},
            "documents": {},
        }))
        return document


if __name__ == "__main__":
    unittest.main()
