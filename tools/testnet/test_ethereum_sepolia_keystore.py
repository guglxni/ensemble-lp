"""Synthetic encrypted-keystore and protected-FD transport controls."""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from tools.testnet import journal as j
from tools.testnet import keystore as k


ADDRESS = "0x503906a0743D146cb0202b7De09e1218bd05285d"


def keystore_document(address=ADDRESS):
    return {
        "address": address[2:].lower(),
        "crypto": {
            "cipher": "aes-128-ctr",
            "ciphertext": "00" * 32,
            "cipherparams": {"iv": "00" * 16},
            "kdf": "scrypt",
            "kdfparams": {"n": 2, "r": 1, "p": 1, "dklen": 32, "salt": "00" * 32},
            "mac": "00" * 32,
        },
        "id": "00000000-0000-0000-0000-000000000000",
        "version": 3,
    }


class KeystoreFileTests(unittest.TestCase):
    def test_owned_0600_keystore_binds_public_address_without_decryption(self):
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            path = Path(temp) / "account.json"
            path.write_text(json.dumps(keystore_document()), encoding="utf-8")
            os.chmod(path, 0o600)
            result = k.validate_keystore(path, expected_address=ADDRESS)
            self.assertEqual(result["address"], ADDRESS)
            self.assertRegex(result["sha256"], r"^[0-9a-f]{64}$")
            with self.assertRaises(k.KeystoreError):
                k.validate_keystore(path, expected_address="0x" + "11" * 20)

    def test_keystore_rejects_wrong_mode_hardlink_and_symlink_components(self):
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            root = Path(temp)
            path = root / "account.json"
            path.write_text(json.dumps(keystore_document()), encoding="utf-8")
            os.chmod(path, 0o644)
            with self.assertRaises(k.KeystoreError):
                k.validate_keystore(path, expected_address=ADDRESS)
            os.chmod(path, 0o600)
            os.link(path, root / "hard.json")
            with self.assertRaises(k.KeystoreError):
                k.validate_keystore(root / "hard.json", expected_address=ADDRESS)
            (root / "alias.json").symlink_to(path)
            with self.assertRaises(k.KeystoreError):
                k.validate_keystore(root / "alias.json", expected_address=ADDRESS)
            real = root / "real"
            real.mkdir()
            linked = root / "linked"
            linked.symlink_to(real, target_is_directory=True)
            with self.assertRaises(k.KeystoreError):
                k.validate_keystore(linked / "account.json", expected_address=ADDRESS)


class ProtectedProcessTests(unittest.TestCase):
    def test_forbidden_arguments_environment_and_canaries_stop_before_spawn(self):
        for argv, env, canary in (
            (["forge", "--password", "x"], {}, None),
            (["forge", "--unsafe-password", "x"], {}, None),
            (["forge", "--private-key", "x"], {}, None),
            (["forge", "--resume"], {}, None),
            (["forge", "--verify"], {}, None),
            (["forge"], {"PASSWORD": "x"}, None),
            (["forge", "synthetic-canary"], {}, "synthetic-canary"),
        ):
            with self.subTest(argv=argv, env=env):
                with self.assertRaises(k.KeystoreError):
                    k.run_password_protected(
                        ["synthetic-producer"], argv, environment=env,
                        canaries=[canary] if canary else [], timeout=1,
                    )

    def test_real_synthetic_pipe_inherits_only_password_fd_and_never_returns_secret(self):
        canary = "synthetic-password-canary-7f9c"
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            run = j.RunDirectory.create(Path(temp) / "run")
            try:
                with j.RunLock(run) as lock:
                    result_path = Path(temp) / "child-result.json"
                    producer = [
                        sys.executable, "-c",
                        "import os; os.write(1, bytes.fromhex('" + canary.encode().hex() + "'))",
                    ]
                    child = (
                        "import hashlib,json,os,sys; "
                        "fd=int(sys.argv[1].rsplit('/',1)[1]); data=os.read(fd,4096); "
                        "fds=sorted(int(x) for x in os.listdir('/dev/fd') if x.isdigit()); "
                        "open(sys.argv[2],'w').write(json.dumps({'length':len(data),'sha256':hashlib.sha256(data).hexdigest(),'readFd':fd,'fds':fds}))"
                    )
                    result = k.run_password_protected(
                        producer,
                        [sys.executable, "-c", child, "{password_fd}", str(result_path)],
                        canaries=[canary], timeout=10,
                    )
                    observed = json.loads(result_path.read_text())
                    self.assertEqual(observed["length"], len(canary))
                    self.assertIn(observed["readFd"], observed["fds"])
                    self.assertNotIn(lock.fd, observed["fds"])
                    self.assertEqual(result["keychainReturnCode"], 0)
                    self.assertEqual(result["signerReturnCode"], 0)
                    self.assertNotIn(canary, json.dumps(result))
                    self.assertNotIn(canary, json.dumps(producer))
            finally:
                run.close()

    def test_keychain_failure_is_fail_closed(self):
        reader = "import os,sys; fd=int(sys.argv[1].rsplit('/',1)[1]); os.read(fd,4096)"
        with self.assertRaises(k.KeystoreError):
            k.run_password_protected(
                [sys.executable, "-c", "raise SystemExit(7)"],
                [sys.executable, "-c", reader, "{password_fd}"],
                timeout=5,
            )

    def test_high_level_account_invocation_binds_keystore_account_and_keychain_identity(self):
        canary = "synthetic-high-level-password"
        with tempfile.TemporaryDirectory(dir="/Volumes/MacExt/Backups/dotfiles/hermes/cache/scratch") as temp:
            root = Path(temp)
            path = root / "account.json"
            path.write_text(json.dumps(keystore_document()), encoding="utf-8")
            os.chmod(path, 0o600)
            signer = {
                "address": ADDRESS,
                "foundryAccount": "ensemblelp-testnet-deployer",
                "keystore": str(path),
                "keychainService": "ensemblelp-testnet",
                "keychainAccount": "ensemblelp-testnet-deployer",
            }
            self.assertEqual(
                k.keychain_command(signer),
                ["/usr/bin/security", "find-generic-password", "-w", "-s", "ensemblelp-testnet", "-a", "ensemblelp-testnet-deployer"],
            )
            output = root / "invocation.json"
            child = (
                "import json,os,sys; account=sys.argv[sys.argv.index('--account')+1]; "
                "password_path=sys.argv[sys.argv.index('--password-file')+1]; "
                "fd=int(password_path.rsplit('/',1)[1]); data=os.read(fd,4096); "
                "open(sys.argv[1],'w').write(json.dumps({'account':account,'length':len(data)}))"
            )
            producer = [sys.executable, "-c", "import os; os.write(1, bytes.fromhex('" + canary.encode().hex() + "'))"]
            result = k.invoke_foundry(
                signer, [sys.executable, "-c", child, str(output)],
                keychain_argv=producer, canaries=[canary], timeout=10,
            )
            self.assertEqual(result["signerReturnCode"], 0)
            observed = json.loads(output.read_text())
            self.assertEqual(observed, {"account": "ensemblelp-testnet-deployer", "length": len(canary)})
            with self.assertRaises(k.KeystoreError):
                k.invoke_foundry(signer, ["forge", "--account", "other"], keychain_argv=producer)


if __name__ == "__main__":
    unittest.main()
