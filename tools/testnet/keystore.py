"""Encrypted Foundry account metadata and secret-free process transport.

No function in this module decrypts a keystore or returns password bytes.
"""
from __future__ import annotations

from pathlib import Path
import os
import re
import signal
import subprocess

from .manifest import ManifestError, parse_json, read_contained, sha256


class KeystoreError(ValueError):
    """An encrypted-account or protected-process invariant failed."""


def validate_keystore(path: Path | str, *, expected_address: str) -> dict:
    """Read only public keystore metadata through contained descriptors."""
    try:
        candidate = Path(path)
        if not candidate.is_absolute():
            raise KeystoreError("keystore path must be absolute")
        candidate = candidate.absolute()
        root = Path(candidate.anchor)
        relative = candidate.relative_to(root).as_posix()
        raw = read_contained(
            root, relative, max_bytes=1024 * 1024,
            require_owner=True, required_mode=0o600,
        )
        document = parse_json(raw)
    except (ManifestError, OSError, ValueError) as exc:
        if isinstance(exc, KeystoreError):
            raise
        raise KeystoreError("keystore is unavailable or invalid") from None
    if not isinstance(document, dict) or document.get("version") != 3:
        raise KeystoreError("unsupported encrypted keystore")
    crypto = document.get("crypto", document.get("Crypto"))
    if not isinstance(crypto, dict):
        raise KeystoreError("encrypted keystore crypto metadata is absent")
    address = document.get("address")
    if not isinstance(address, str) or not re.fullmatch(r"(?:0x)?[0-9a-fA-F]{40}", address):
        raise KeystoreError("encrypted keystore address is invalid")
    actual = "0x" + address.removeprefix("0x").lower()
    if actual != expected_address.lower():
        raise KeystoreError("encrypted keystore account mismatch")
    return {"address": expected_address, "sha256": sha256(raw)}


_FORBIDDEN_FLAGS = {
    "--password", "--unsafe-password", "--private-key", "--privatekey",
    "--resume", "--verify",
}
_FORBIDDEN_ENV = ("password", "privatekey", "seed", "mnemonic", "secret")


def _validate_process_inputs(keychain_argv, signer_argv, environment, canaries) -> None:
    if not isinstance(keychain_argv, (list, tuple)) or not keychain_argv or not isinstance(signer_argv, (list, tuple)) or not signer_argv:
        raise KeystoreError("protected process arguments are absent")
    if any(not isinstance(arg, str) or not arg for arg in (*keychain_argv, *signer_argv)):
        raise KeystoreError("protected process arguments must be nonempty strings")
    for arg in signer_argv:
        lowered = arg.lower()
        flag = lowered.split("=", 1)[0]
        if flag in _FORBIDDEN_FLAGS or lowered.startswith("--password-file="):
            raise KeystoreError("forbidden signer argument")
    password_file_positions = [index for index, arg in enumerate(signer_argv) if arg == "--password-file"]
    if password_file_positions and (len(password_file_positions) != 1 or signer_argv[password_file_positions[0]:password_file_positions[0] + 2] != ["--password-file", "{password_fd}"]):
        raise KeystoreError("password file must use the protected FD")
    if sum(arg == "{password_fd}" for arg in signer_argv) != 1:
        raise KeystoreError("signer requires exactly one protected FD placeholder")
    if not isinstance(environment, dict) or any(not isinstance(key, str) or not isinstance(value, str) for key, value in environment.items()):
        raise KeystoreError("protected process environment is invalid")
    for key in environment:
        normalized = re.sub(r"[^a-z]", "", key.lower())
        if any(token in normalized for token in _FORBIDDEN_ENV):
            raise KeystoreError("secret-like environment variable is forbidden")
    for canary in canaries:
        if not isinstance(canary, str) or not canary:
            raise KeystoreError("secret canaries must be nonempty strings")
        for arg in (*keychain_argv, *signer_argv):
            if canary in arg:
                raise KeystoreError("secret canary in process arguments")
        if any(canary in key or canary in value for key, value in environment.items()):
            raise KeystoreError("secret canary in process environment")


def _kill_process(process) -> None:
    if process is None or process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (OSError, AttributeError):
        try:
            process.kill()
        except OSError:
            pass


def run_password_protected(
    keychain_argv: list[str], signer_argv: list[str], *, environment: dict | None = None,
    canaries: list[str] | tuple[str, ...] = (), timeout: float = 30.0,
    popen_factory=None,
) -> dict:
    """Connect producer stdout to one signer FD without reading secret bytes.

    The lock and every other runner descriptor remain CLOEXEC.  Only the pipe
    read FD is in ``pass_fds``; producer stdout is the pipe write FD.  No child
    output is captured or returned by this primitive.
    """
    environment = {} if environment is None else environment
    _validate_process_inputs(keychain_argv, signer_argv, environment, canaries)
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise KeystoreError("protected process timeout is invalid")
    popen = popen_factory or subprocess.Popen
    read_fd = write_fd = None
    producer = signer = None
    try:
        if hasattr(os, "pipe2"):
            read_fd, write_fd = os.pipe2(os.O_CLOEXEC)
        else:
            read_fd, write_fd = os.pipe()
            os.set_inheritable(read_fd, False)
            os.set_inheritable(write_fd, False)
        child_env = {"PATH": os.defpath, "HOME": str(Path.home()), "LANG": "C.UTF-8"}
        child_env.update(environment)
        producer = popen(
            list(keychain_argv), stdin=subprocess.DEVNULL, stdout=write_fd,
            stderr=subprocess.DEVNULL, env=child_env, close_fds=True,
            pass_fds=(), start_new_session=True,
        )
        os.close(write_fd)
        write_fd = None
        protected_argv = [arg.replace("{password_fd}", "/dev/fd/" + str(read_fd)) for arg in signer_argv]
        signer = popen(
            protected_argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, env=child_env, close_fds=True,
            pass_fds=(read_fd,), start_new_session=True,
        )
        os.close(read_fd)
        read_fd = None
        try:
            producer_code = producer.wait(timeout=timeout)
            signer_code = signer.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_process(producer)
            _kill_process(signer)
            producer.wait()
            signer.wait()
            raise KeystoreError("protected process timed out") from None
        if producer_code != 0 or signer_code != 0:
            raise KeystoreError("protected signer invocation failed")
        return {
            "keychainReturnCode": producer_code,
            "signerReturnCode": signer_code,
            "passwordFdInherited": True,
        }
    except KeystoreError:
        raise
    except (OSError, ValueError):
        raise KeystoreError("protected process could not be started") from None
    finally:
        if read_fd is not None:
            os.close(read_fd)
        if write_fd is not None:
            os.close(write_fd)
        if producer is not None and producer.poll() is None:
            _kill_process(producer)
            producer.wait()
        if signer is not None and signer.poll() is None:
            _kill_process(signer)
            signer.wait()


def keychain_command(signer: dict) -> list[str]:
    """Build the fixed Keychain lookup without reading or emitting a password."""
    required = ("keychainService", "keychainAccount", "foundryAccount")
    if not isinstance(signer, dict) or any(not isinstance(signer.get(key), str) or not signer[key] for key in required):
        raise KeystoreError("signer account metadata is incomplete")
    return [
        "/usr/bin/security", "find-generic-password", "-w",
        "-s", signer["keychainService"], "-a", signer["keychainAccount"],
    ]


def invoke_foundry(
    signer: dict, forge_argv: list[str], *, keychain_argv: list[str] | None = None,
    environment: dict | None = None, canaries=(), timeout: float = 30.0,
    popen_factory=None,
) -> dict:
    """Validate public account identity, then invoke one protected signer."""
    if not isinstance(signer, dict) or not isinstance(signer.get("address"), str):
        raise KeystoreError("signer metadata is invalid")
    metadata = validate_keystore(signer.get("keystore"), expected_address=signer["address"])
    if not isinstance(forge_argv, list) or not forge_argv or any(arg.lower().split("=", 1)[0] == "--account" for arg in forge_argv if isinstance(arg, str)):
        raise KeystoreError("Forge account argument must be runner-generated")
    command = list(forge_argv) + [
        "--account", signer["foundryAccount"], "--password-file", "{password_fd}",
    ]
    result = run_password_protected(
        keychain_command(signer) if keychain_argv is None else keychain_argv,
        command, environment=environment, canaries=canaries, timeout=timeout,
        popen_factory=popen_factory,
    )
    return {**result, "address": signer["address"], "keystoreSha256": metadata["sha256"]}
