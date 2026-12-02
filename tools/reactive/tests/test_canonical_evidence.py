import hashlib
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

from tools.reactive.canonical import (
    CanonicalError,
    dumps,
    loads,
    parse_chain_int,
    parse_hex_quantity,
    sha256,
    validate_address,
    validate_hash32,
    validate_https_url,
)
from tools.reactive.evidence import EvidenceStore


ADDRESS = "0x0000000000000000000000000000000000000001"
TX_HASH = "0x" + "ab" * 32


class CanonicalJsonTests(unittest.TestCase):
    def test_canonical_json_is_sorted_compact_and_newline_terminated(self):
        encoded = dumps({"z": 1, "a": {"b": True, "a": None}})
        self.assertEqual(encoded, b'{"a":{"a":null,"b":true},"z":1}\n')
        self.assertEqual(sha256(encoded), hashlib.sha256(encoded).hexdigest())
        self.assertEqual(loads(encoded), {"a": {"a": None, "b": True}, "z": 1})

    def test_duplicate_keys_are_rejected_at_every_depth(self):
        for raw in (b'{"a":1,"a":2}', b'{"outer":{"a":1,"a":2}}'):
            with self.subTest(raw=raw), self.assertRaisesRegex(CanonicalError, "duplicate"):
                loads(raw)

    def test_floats_nonfinite_numbers_and_invalid_utf8_are_rejected(self):
        for raw in (b'{"n":1.0}', b'{"n":NaN}', b'{"n":Infinity}', b'\xff'):
            with self.subTest(raw=raw), self.assertRaises(CanonicalError):
                loads(raw)
        with self.assertRaises(CanonicalError):
            dumps({"n": 1.0})

    def test_identifier_validation_is_exact(self):
        self.assertEqual(validate_address(ADDRESS), ADDRESS)
        self.assertEqual(validate_hash32(TX_HASH), TX_HASH)
        for value in (ADDRESS[:-1], ADDRESS + "0", "0X" + ADDRESS[2:], True, None):
            with self.subTest(value=value), self.assertRaises(CanonicalError):
                validate_address(value)
        for value in (TX_HASH[:-2], TX_HASH + "00", "ab" * 32):
            with self.subTest(value=value), self.assertRaises(CanonicalError):
                validate_hash32(value)

    def test_chain_integers_have_bounds_and_reject_booleans_and_floats(self):
        self.assertEqual(parse_chain_int("0x10", "n"), 16)
        self.assertEqual(parse_chain_int("16", "n"), 16)
        self.assertEqual(parse_chain_int(16, "n"), 16)
        for value in (True, 1.0, "1.0", "-1", -1, "0x", "0xzz", None):
            with self.subTest(value=value), self.assertRaises(CanonicalError):
                parse_chain_int(value, "n")
        with self.assertRaises(CanonicalError):
            parse_chain_int(11, "n", maximum=10)

    def test_rpc_quantities_are_canonical(self):
        self.assertEqual(parse_hex_quantity("0x0", "block"), 0)
        self.assertEqual(parse_hex_quantity("0x10", "block"), 16)
        for value in ("0x00", "0x01", "0X10", "10", 10, True):
            with self.subTest(value=value), self.assertRaises(CanonicalError):
                parse_hex_quantity(value, "block")

    def test_live_urls_are_strict_and_sanitized(self):
        self.assertEqual(
            validate_https_url("https://RPC.example:443/path"),
            "https://rpc.example/path",
        )
        secret_urls = (
            "http://rpc.example",
            "https://user:password@rpc.example",
            "https://rpc.example/?apiKey=secret-canary",
            "https://rpc.example/#secret-canary",
            "https://localhost/rpc",
            "https://127.0.0.1/rpc",
            "https://[::1]/rpc",
            "https://10.0.0.2/rpc",
        )
        for value in secret_urls:
            with self.subTest(value=value), self.assertRaises(CanonicalError) as caught:
                validate_https_url(value)
            self.assertNotIn("secret-canary", str(caught.exception))
            self.assertNotIn("password", str(caught.exception))


class EvidenceStoreTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name) / "runs"

    def tearDown(self):
        self.temporary.cleanup()

    def test_evidence_and_result_writes_are_hashed_and_permissioned(self):
        store = EvidenceStore(self.root)
        reference = store.record(
            "mcp-diagnostic",
            {"tool": "get_network_info", "endpoint": "https://mcp.rnk.dev/mcp"},
            b'{"verdict":"OK"}\n',
            {"exit_status": 0, "attempt": 1},
        )
        result = {"schema_version": 1, "kind": "network", "evidence": [reference]}
        output_hash = store.write_result(result, "NETWORK OK\n")

        run_mode = stat.S_IMODE(store.run_dir.stat().st_mode)
        self.assertEqual(run_mode, 0o700)
        for path in store.run_dir.rglob("*"):
            if path.is_file():
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600, path)
        self.assertEqual(output_hash, hashlib.sha256((store.run_dir / "result.json").read_bytes()).hexdigest())
        manifest = loads((store.run_dir / "manifest.json").read_bytes())
        self.assertEqual(manifest["result_sha256"], output_hash)
        self.assertEqual(manifest["summary_sha256"], sha256(b"NETWORK OK\n"))
        self.assertEqual(reference["response_sha256"], sha256(b'{"verdict":"OK"}\n'))
        self.assertEqual(loads((store.run_dir / reference["request_file"]).read_bytes())["tool"], "get_network_info")

    def test_every_store_gets_a_fresh_run_directory(self):
        first = EvidenceStore(self.root)
        second = EvidenceStore(self.root)
        self.assertNotEqual(first.run_dir, second.run_dir)
        self.assertEqual(len(list(self.root.iterdir())), 2)

    def test_atomic_writer_refuses_symlinked_run_root(self):
        target = Path(self.temporary.name) / "target"
        target.mkdir()
        self.root.symlink_to(target, target_is_directory=True)
        with self.assertRaises(CanonicalError):
            EvidenceStore(self.root)


if __name__ == "__main__":
    unittest.main()
