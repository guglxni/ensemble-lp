"""Descriptor-held run locks, atomic journals, and idempotent resume controls."""
from __future__ import annotations

import multiprocessing
import os
from pathlib import Path
import tempfile
import unittest

from tools.testnet import journal as j


MANIFEST_HASH = "11" * 32
SIMULATION_HASH = "22" * 32
TX_HASH = "0x" + "33" * 32


def lock_worker(run_dir, barrier, queue):
    run = None
    try:
        run = j.RunDirectory.open(Path(run_dir))
        # Both children hold their own directory descriptor before either races
        # for the lock.  This removes startup skew from the synchronization.
        barrier.wait(timeout=10)
        with j.RunLock(run):
            queue.put("winner")
            import time
            time.sleep(0.2)
    except j.JournalError as exc:
        queue.put(str(exc))
    except Exception as exc:
        queue.put("UNEXPECTED:" + type(exc).__name__)
    finally:
        if run is not None:
            run.close()


class RunDirectoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch")
        self.root = Path(self.temp.name) / "run"
        self.run = j.RunDirectory.create(self.root)

    def tearDown(self):
        self.run.close()
        self.temp.cleanup()

    def test_owned_modes_lock_release_and_cloexec(self):
        self.assertEqual(self.root.stat().st_mode & 0o777, 0o700)
        with j.RunLock(self.run) as lock:
            self.assertTrue(os.get_inheritable(lock.fd) is False)
            with self.assertRaisesRegex(j.JournalError, "LOCK_HELD"):
                j.RunLock(self.run)
        # The regular lock file remains, but the released kernel lock does not
        # make it stale ownership and does not block a later process.
        self.assertTrue((self.root / "run.lock").exists())
        with j.RunLock(self.run):
            pass

    def test_atomic_json_and_no_follow_controls(self):
        self.run.atomic_write_json("journal.json", {"schema": "x", "value": 1})
        self.assertEqual((self.root / "journal.json").read_bytes(), b'{"schema":"x","value":1}\n')
        self.assertEqual((self.root / "journal.json").stat().st_mode & 0o777, 0o600)
        exact = b'{"manifest":  "exact-bytes"}\n'
        digest = self.run.atomic_write_bytes("manifest.json", exact)
        self.assertEqual((self.root / "manifest.json").read_bytes(), exact)
        self.assertEqual(digest, __import__("hashlib").sha256(exact).hexdigest())
        (self.root / "target").write_bytes(b"target")
        os.chmod(self.root / "target", 0o600)
        os.link(self.root / "target", self.root / "hard")
        with self.assertRaises(j.JournalError):
            self.run.atomic_write_json("hard", {"x": 1})
        (self.root / "alias").symlink_to(self.root / "target")
        with self.assertRaises(j.JournalError):
            self.run.atomic_write_json("alias", {"x": 1})
        with self.assertRaises(j.JournalError):
            self.run.atomic_write_json("../escape", {"x": 1})

    def test_two_process_lock_race_has_one_winner(self):
        ctx = multiprocessing.get_context("fork" if os.name == "posix" else "spawn")
        barrier = ctx.Barrier(2)
        queue = ctx.Queue()
        workers = [ctx.Process(target=lock_worker, args=(str(self.root), barrier, queue)) for _ in range(2)]
        try:
            for worker in workers:
                worker.start()
            results = [queue.get(timeout=15), queue.get(timeout=15)]
            for worker in workers:
                worker.join(timeout=15)
            self.assertEqual(results.count("winner"), 1)
            self.assertEqual(sum("LOCK_HELD" in result for result in results), 1, results)
            self.assertFalse(any(result.startswith("UNEXPECTED:") for result in results))
        finally:
            for worker in workers:
                if worker.is_alive():
                    worker.terminate()
                worker.join(timeout=5)


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch")
        self.run = j.RunDirectory.create(Path(self.temp.name) / "run")
        self.journal = j.Journal.create(self.run, run_id="run-1", manifest_sha256=MANIFEST_HASH, stage_ids=["S01.a", "S02.b"])

    def tearDown(self):
        self.run.close()
        self.temp.cleanup()

    def test_hash_chained_transitions_and_completed_noop(self):
        first = self.journal.transition("S01.a", "SIMULATED", simulation_sha256=SIMULATION_HASH)
        self.assertNotEqual(first["previousRecordHash"], "0" * 64)
        self.assertRegex(first["previousRecordHash"], r"^[0-9a-f]{64}$")
        self.journal.transition("S01.a", "SIGNING", simulation_sha256=SIMULATION_HASH)
        self.journal.transition("S01.a", "SUBMITTED", simulation_sha256=SIMULATION_HASH, transaction_hash=TX_HASH)
        self.journal.transition("S01.a", "INCLUDED", simulation_sha256=SIMULATION_HASH, transaction_hash=TX_HASH)
        verified = self.journal.transition("S01.a", "READBACK_VERIFIED", simulation_sha256=SIMULATION_HASH, transaction_hash=TX_HASH)
        noop = self.journal.completed_noop("S01.a")
        self.assertEqual(noop, verified)
        with self.assertRaises(j.JournalError):
            self.journal.transition("S01.a", "SIGNING", simulation_sha256=SIMULATION_HASH)
        reloaded = j.Journal.load(self.run, manifest_sha256=MANIFEST_HASH)
        self.assertEqual(reloaded.record("S01.a")["state"], "READBACK_VERIFIED")

    def test_unknown_outcome_and_resume_decisions(self):
        self.journal.transition("S01.a", "SIMULATED", simulation_sha256=SIMULATION_HASH)
        self.journal.transition("S01.a", "SIGNING", simulation_sha256=SIMULATION_HASH)
        self.journal.transition("S01.a", "OUTCOME_UNKNOWN", simulation_sha256=SIMULATION_HASH)
        with self.assertRaises(j.JournalError):
            self.journal.transition("S02.b", "SIMULATED", simulation_sha256=SIMULATION_HASH)
        self.assertEqual(j.reconcile_resume(state="SIGNING", exact_transaction_found=True, nonce_used=True, ambiguous_artifact=False), "RECONCILE_RECEIPT")
        self.assertEqual(j.reconcile_resume(state="SUBMITTED", exact_transaction_found=False, nonce_used=False, ambiguous_artifact=False), "BLOCKED_FRESH_SIMULATION")
        self.assertEqual(j.reconcile_resume(state="SUBMITTED", exact_transaction_found=False, nonce_used=True, ambiguous_artifact=False), "OUTCOME_UNKNOWN")

    def test_private_fields_and_canaries_never_reach_public_journal(self):
        canary = "synthetic-secret-canary"
        with self.assertRaises(j.JournalError):
            self.journal.transition("S01.a", "SIMULATED", simulation_sha256=SIMULATION_HASH, evidence={"salt": canary}, canaries=[canary])
        with self.assertRaises(j.JournalError):
            self.journal.transition("S01.a", "SIMULATED", simulation_sha256=SIMULATION_HASH, evidence={"note": canary}, canaries=[canary])
        self.assertFalse((self.run.path / "journal.json").exists() and canary.encode() in (self.run.path / "journal.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
