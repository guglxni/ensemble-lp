"""Writer A manifest and review-binding controls; local synthetic fixtures only."""
from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

from tools.testnet import manifest as m


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "verification/testnet-readiness/ethereum-sepolia/router-abi/design-06"
EXAMPLE = ROOT / "verification/HOOK-7-ETHEREUM-SEPOLIA-PROPOSED-EXAMPLE-06.json"
DESIGN_REVIEW = ROOT / "verification/HOOK-7-ETHEREUM-SEPOLIA-RUNNER-DESIGN-REVIEW-06.md"


class CanonicalJsonTests(unittest.TestCase):
    def test_canonical_json_is_sorted_compact_utf8_with_one_lf(self):
        value = {"z": "é", "a": [True, None, 1]}
        self.assertEqual(
            m.canonical_json(value),
            '{"a":[true,null,1],"z":"é"}\n'.encode("utf-8"),
        )
        self.assertEqual(m.compact_json(value), m.canonical_json(value)[:-1])

    def test_recursive_duplicate_keys_and_nonfinite_numbers_are_rejected(self):
        for raw in (
            b'{"a":1,"a":2}',
            b'{"outer":{"a":1,"a":2}}',
            b'{"a":NaN}',
            b'{"a":Infinity}',
        ):
            with self.subTest(raw=raw), self.assertRaises(m.ManifestError):
                m.parse_json(raw)

    def test_exact_file_hash_and_source_root_algorithms(self):
        self.assertEqual(hashlib.sha256(b"abc").hexdigest(), m.sha256(b"abc"))
        paths = [row["path"] for row in m.load_json(BASE / "source-inventory.json")["pendingWriterFiles"]]
        self.assertEqual(
            m.pending_writer_root(paths),
            "9f986c352151ed9ec0d9cfa1a8384ebf843c20cb510c32fc3a92bf30591a27dc",
        )
        mapping = {path: "PENDING_WRITER_IMPLEMENTATION" for path in paths}
        self.assertEqual(m.source_root(mapping), m.pending_writer_root(paths))
        self.assertNotEqual(m.source_root({**mapping, paths[0]: "0" * 64}), m.source_root(mapping))

    def test_uint_hex_address_and_timestamp_parsers_fail_closed(self):
        for value in ("0", "1", str(2**256 - 1)):
            self.assertEqual(m.parse_uint(value), int(value))
        for value in (0, True, "", "00", "+1", "-1", str(2**256)):
            with self.subTest(uint=value), self.assertRaises(m.ManifestError):
                m.parse_uint(value)
        self.assertEqual(m.parse_hex("0x"), b"")
        for value in ("0X00", "0x0", "0xz0", "00"):
            with self.subTest(hex=value), self.assertRaises(m.ManifestError):
                m.parse_hex(value)
        self.assertEqual(m.parse_rfc3339("2026-12-02T01:02:03Z").year, 2026)
        for value in ("2026-12-02", "2026-12-02 01:02:03Z", "not-a-time"):
            with self.subTest(time=value), self.assertRaises(m.ManifestError):
                m.parse_rfc3339(value)


class DesignBindingTests(unittest.TestCase):
    def test_real_design_review_pass_binds_freeze_and_exact_design(self):
        review = m.load_design_review(DESIGN_REVIEW)
        self.assertEqual(review["verdict"], "PASS")
        self.assertEqual(review["design06Sha256"], m.DESIGN06_SHA256)
        self.assertEqual(review["designFreezeRootSha256"], m.DESIGN_FREEZE_ROOT)
        self.assertEqual(m.sha256(DESIGN_REVIEW.read_bytes()), m.DESIGN_REVIEW_SHA256)

    def test_design_review_rejects_forward_or_root_drift(self):
        original = DESIGN_REVIEW.read_text(encoding="utf-8")
        for label, old, new in (
            ("root", m.DESIGN_FREEZE_ROOT, "0" * 64),
            ("design", m.DESIGN06_SHA256, "1" * 64),
            ("forward", '"bindsProposedManifest": false', '"bindsProposedManifest": true'),
        ):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "review.md"
                mutated = original.replace(old, new, 1)
                if label in ("root", "design"):
                    # Replace inside the machine-readable binding, not the
                    # earlier prose occurrence of the same digest.
                    binding_at = mutated.index('"schema": "ensemblelp.ethereum-sepolia.design-review-binding.v5"')
                    prefix, suffix = mutated[:binding_at], mutated[binding_at:]
                    mutated = prefix + suffix.replace(old, new, 1)
                path.write_text(mutated, encoding="utf-8")
                with self.assertRaises(m.ManifestError):
                    m.load_design_review(path)

    def test_example_schema_inventory_and_retained_artifacts_validate(self):
        loaded = m.load_manifest(EXAMPLE, ROOT, allow_example=True)
        self.assertEqual(loaded.document["revision"], 6)
        self.assertEqual(loaded.document["status"], "PROPOSED_EXAMPLE_NON_EXECUTABLE")
        self.assertEqual(loaded.sha256, "9cb1a032ee20d9b76217b437c4ed00bd341e4ebd20ea347b69369e6536522568")
        self.assertEqual(len(loaded.inventory["files"]), 214)
        self.assertEqual(len(loaded.document["artifacts"]), 12)

    def test_example_cannot_reach_execution_gate(self):
        loaded = m.load_manifest(EXAMPLE, ROOT, allow_example=True)
        with self.assertRaisesRegex(m.ManifestError, "ACCEPTED_FOR_EXECUTION"):
            m.require_accepted(loaded)
        with self.assertRaisesRegex(m.ManifestError, "example"):
            m.require_accepted(loaded, operation="simulate")

    def test_real_shaped_synthetic_fixture_is_not_accepted_as_real_execution_input(self):
        path = BASE / "workflow/accepted-manifest-real-shaped.json"
        with self.assertRaises(m.ManifestError):
            m.load_manifest(path, ROOT, allow_example=False)

    def test_real_design_freeze_canonical_members_and_root(self):
        freeze = m.verify_design_freeze(ROOT)
        self.assertEqual(len(freeze["members"]), 279)
        self.assertEqual(freeze["designFreezeRootSha256"], m.DESIGN_FREEZE_ROOT)
        self.assertEqual(m.design_freeze_root(freeze["members"]), m.DESIGN_FREEZE_ROOT)
        with self.assertRaises(m.ManifestError):
            m.design_freeze_root([freeze["members"][0], freeze["members"][0]])

    def test_signer_metadata_binds_wallet_registry_without_opening_keystores(self):
        document = m.load_json(EXAMPLE)
        m.validate_signer_metadata(document, ROOT)
        mutant = copy.deepcopy(document)
        mutant["signers"]["deployer"]["foundryAccount"] = "other-account"
        with self.assertRaises(m.ManifestError):
            m.validate_signer_metadata(mutant, ROOT)


class ManifestNegativeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = m.load_json(EXAMPLE)

    def validate(self, mutant):
        m.validate_manifest(mutant, ROOT, allow_example=True, verify_files=False)

    def test_chain_schema_revision_and_pending_root_mutations(self):
        cases = []
        for label, mutate in (
            ("mainnet", lambda d: d["chain"].__setitem__("chainId", 1)),
            ("schema", lambda d: d.__setitem__("schema", "wrong")),
            ("revision", lambda d: d.__setitem__("revision", 5)),
            ("unknown-key", lambda d: d.__setitem__("unexpected", True)),
            ("float", lambda d: d["chain"]["referenceBlock"].__setitem__("number", 1.5)),
            ("pending-root", lambda d: d["sources"].__setitem__("pendingWriterFilesRootSha256", "0" * 64)),
            ("nonnull-execution-root", lambda d: d["sources"].__setitem__("executionRootHash", "0" * 64)),
        ):
            cases.append((label, mutate))
        for label, mutate in cases:
            with self.subTest(label=label):
                mutant = copy.deepcopy(self.document)
                mutate(mutant)
                with self.assertRaises(m.ManifestError):
                    self.validate(mutant)

    def test_pending_writer_replacement_duplicate_and_owner_drift(self):
        for label, mutate in (
            ("replacement", lambda rows: rows[0].__setitem__("path", "tools/testnet/not-owned.py")),
            ("duplicate", lambda rows: rows.__setitem__(1, copy.deepcopy(rows[0]))),
            ("owner", lambda rows: rows[0].__setitem__("owner", "WriterA")),
        ):
            with self.subTest(label=label):
                mutant = copy.deepcopy(self.document)
                rows = mutant["sources"]["pendingWriterFiles"]
                mutate(rows)
                if label == "duplicate":
                    with self.assertRaises(m.ManifestError):
                        m.pending_writer_root([r["path"] for r in rows])
                else:
                    mutant["sources"]["pendingWriterFilesRootSha256"] = m.pending_writer_root([r["path"] for r in rows])
                with self.assertRaises(m.ManifestError):
                    self.validate(mutant)

    def test_artifact_root_and_hash_drift(self):
        for label, mutate in (
            ("file", lambda a: a["retained"].__setitem__("sha256", "0" * 64)),
            ("abi", lambda a: a["retained"].__setitem__("abiSha256", "0" * 64)),
            ("root", lambda a: None),
        ):
            with self.subTest(label=label):
                mutant = copy.deepcopy(self.document)
                if label == "root":
                    mutant["reviewBinding"]["retainedArtifactSetRootSha256"] = "0" * 64
                else:
                    mutate(mutant["artifacts"]["EnsembleRouter"])
                with self.assertRaises(m.ManifestError):
                    self.validate(mutant)

    def test_contained_file_rejects_escape_symlink_and_hardlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "ok").write_bytes(b"ok")
            os.chmod(root / "ok", 0o600)
            self.assertEqual(m.read_contained(root, "ok"), b"ok")
            with self.assertRaises(m.ManifestError):
                m.read_contained(root, "../escape")
            (root / "target").write_bytes(b"target")
            (root / "alias").symlink_to(root / "target")
            with self.assertRaises(m.ManifestError):
                m.read_contained(root, "alias")
            os.link(root / "target", root / "hard")
            with self.assertRaises(m.ManifestError):
                m.read_contained(root, "hard")


if __name__ == "__main__":
    unittest.main()
