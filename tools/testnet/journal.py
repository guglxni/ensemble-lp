"""Owned run directories, descriptor-held flock, and atomic hash-chained journals."""
from __future__ import annotations

from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import stat
from typing import Any

from .manifest import ManifestError, canonical_json, compact_json, parse_json, read_contained, sha256


JOURNAL_SCHEMA = "ensemblelp.ethereum-sepolia.journal.v1"
ZERO_HASH = "0" * 64
TERMINAL_STATES = {"READBACK_VERIFIED", "FINALIZED"}
FAILURE_STATES = {"BLOCKED", "FAILED_KNOWN", "OUTCOME_UNKNOWN"}
TRANSITIONS = {
    "PENDING": {"SIMULATED", "BLOCKED"},
    "SIMULATED": {"SIGNING", "BLOCKED"},
    "SIGNING": {"SUBMITTED", "BLOCKED", "OUTCOME_UNKNOWN"},
    "SUBMITTED": {"INCLUDED", "FAILED_KNOWN", "OUTCOME_UNKNOWN"},
    "INCLUDED": {"READBACK_VERIFIED", "FAILED_KNOWN", "OUTCOME_UNKNOWN"},
    "READBACK_VERIFIED": {"FINALIZED"},
    "FINALIZED": set(),
    "BLOCKED": set(),
    "FAILED_KNOWN": set(),
    "OUTCOME_UNKNOWN": set(),
}


class JournalError(ValueError):
    pass


def _uid() -> int:
    return os.getuid() if hasattr(os, "getuid") else 0


def _check_components(path: Path) -> None:
    if not path.is_absolute():
        raise JournalError("run path must be absolute")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(mode):
            raise JournalError("run path contains a symlink")


def _relative_parts(relative: str) -> list[str]:
    if not isinstance(relative, str) or not relative or relative.startswith(("/", "\\")) or "\\" in relative:
        raise JournalError("unsafe run-relative path")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or any(part in ("", ".", "..") for part in pure.parts):
        raise JournalError("unsafe run-relative path")
    return list(pure.parts)


class RunDirectory:
    def __init__(self, path: Path, fd: int):
        self.path = path
        self.fd = fd
        self._closed = False

    @classmethod
    def create(cls, path: Path) -> "RunDirectory":
        path = path.absolute()
        _check_components(path)
        parent = path.parent
        try:
            info = parent.stat()
        except OSError as exc:
            raise JournalError("run parent is unavailable") from exc
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != _uid() or info.st_mode & 0o022:
            raise JournalError("run parent must be owned and not group/world writable")
        try:
            path.mkdir(mode=0o700)
        except FileExistsError as exc:
            raise JournalError("run directory already exists") from exc
        return cls.open(path)

    @classmethod
    def open(cls, path: Path) -> "RunDirectory":
        path = path.absolute()
        _check_components(path)
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        try:
            fd = os.open(path, flags)
        except OSError as exc:
            raise JournalError("run directory is unavailable or symlinked") from exc
        try:
            info = os.fstat(fd)
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != _uid() or stat.S_IMODE(info.st_mode) != 0o700:
                raise JournalError("run directory must be owned mode 0700")
            return cls(path, fd)
        except Exception:
            os.close(fd)
            raise

    def close(self) -> None:
        if not self._closed:
            os.close(self.fd)
            self._closed = True

    def _parent_fd(self, relative: str, *, create: bool = False) -> tuple[int, list[int]]:
        parts = _relative_parts(relative)
        descriptors = [os.dup(self.fd)]
        current = descriptors[0]
        try:
            for part in parts[:-1]:
                try:
                    next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current)
                except FileNotFoundError:
                    if not create:
                        raise
                    os.mkdir(part, mode=0o700, dir_fd=current)
                    next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current)
                info = os.fstat(next_fd)
                if info.st_uid != _uid() or stat.S_IMODE(info.st_mode) != 0o700:
                    raise JournalError("run subdirectory must be owned mode 0700")
                descriptors.append(next_fd)
                current = next_fd
            return current, descriptors
        except Exception:
            for descriptor in reversed(descriptors):
                os.close(descriptor)
            raise

    def atomic_write_json(self, relative: str, value: Any) -> str:
        return self.atomic_write_bytes(relative, canonical_json(value))

    def atomic_write_bytes(self, relative: str, data: bytes) -> str:
        if not isinstance(data, bytes):
            raise JournalError("atomic output must be bytes")
        parts = _relative_parts(relative)
        parent_fd, descriptors = self._parent_fd(relative, create=True)
        temp_name = None
        file_fd = None
        try:
            try:
                info = os.stat(parts[-1], dir_fd=parent_fd, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != _uid() or stat.S_IMODE(info.st_mode) != 0o600:
                    raise JournalError("existing output must be owned non-hardlinked mode 0600")
            except FileNotFoundError:
                pass
            temp_name = "." + parts[-1] + ".tmp." + secrets.token_hex(8)
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
            if hasattr(os, "O_CLOEXEC"):
                flags |= os.O_CLOEXEC
            file_fd = os.open(temp_name, flags, 0o600, dir_fd=parent_fd)
            view = memoryview(data)
            while view:
                written = os.write(file_fd, view)
                view = view[written:]
            os.fsync(file_fd)
            os.close(file_fd)
            file_fd = None
            os.replace(temp_name, parts[-1], src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
            temp_name = None
            os.fsync(parent_fd)
            return sha256(data)
        except JournalError:
            raise
        except OSError as exc:
            raise JournalError("atomic run write failed") from exc
        finally:
            if file_fd is not None:
                os.close(file_fd)
            if temp_name is not None:
                try:
                    os.unlink(temp_name, dir_fd=parent_fd)
                except OSError:
                    pass
            for descriptor in reversed(descriptors):
                os.close(descriptor)

    def read_json(self, relative: str) -> Any:
        try:
            return parse_json(read_contained(self.path, relative))
        except ManifestError as exc:
            raise JournalError("run JSON is unavailable or invalid") from exc


class RunLock:
    def __init__(self, run: RunDirectory):
        self.run = run
        flags = os.O_RDWR | os.O_NOFOLLOW
        if hasattr(os, "O_CLOEXEC"):
            flags |= os.O_CLOEXEC
        try:
            try:
                self.fd = os.open("run.lock", flags | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=run.fd)
            except FileExistsError:
                self.fd = os.open("run.lock", flags, dir_fd=run.fd)
            info = os.fstat(self.fd)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != _uid() or stat.S_IMODE(info.st_mode) != 0o600:
                raise JournalError("run.lock must be owned non-hardlinked mode 0600")
            os.set_inheritable(self.fd, False)
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            if hasattr(self, "fd"):
                os.close(self.fd)
            raise JournalError("LOCK_HELD") from exc
        except Exception:
            if hasattr(self, "fd"):
                os.close(self.fd)
            raise

    def close(self) -> None:
        if self.fd is not None:
            try:
                fcntl.flock(self.fd, fcntl.LOCK_UN)
            finally:
                os.close(self.fd)
                self.fd = None

    def __enter__(self) -> "RunLock":
        return self

    def __exit__(self, _type, _value, _traceback) -> None:
        self.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _record_hash(record: dict) -> str:
    return sha256(canonical_json(record))


def _assert_public(value: Any, canaries: list[str]) -> None:
    forbidden_keys = {"salt", "rawcalldata", "privatereveal", "password", "privatekey", "seed"}

    def walk(item: Any) -> None:
        if isinstance(item, dict):
            for key, child in item.items():
                normalized = re.sub(r"[^a-z]", "", key.lower())
                if normalized in forbidden_keys:
                    raise JournalError("private field in public journal")
                walk(child)
        elif isinstance(item, list):
            for child in item:
                walk(child)

    walk(value)
    raw = compact_json(value)
    for canary in canaries:
        if canary and canary.encode("utf-8") in raw:
            raise JournalError("secret canary in public journal")


class Journal:
    def __init__(self, run: RunDirectory, document: dict):
        self.run = run
        self.document = document

    @classmethod
    def create(cls, run: RunDirectory, *, run_id: str, manifest_sha256: str, stage_ids: list[str]) -> "Journal":
        if not run_id or not re.fullmatch(r"[A-Za-z0-9._-]+", run_id) or not re.fullmatch(r"[0-9a-f]{64}", manifest_sha256):
            raise JournalError("invalid run/manifest identity")
        if not stage_ids or len(stage_ids) != len(set(stage_ids)):
            raise JournalError("journal stage IDs must be nonempty and unique")
        document = {
            "schema": JOURNAL_SCHEMA,
            "runId": run_id,
            "manifestSha256": manifest_sha256,
            "stages": {
                stage: {
                    "stageId": stage,
                    "state": "PENDING",
                    "previousRecordHash": ZERO_HASH,
                    "manifestSha256": manifest_sha256,
                    "simulationSha256": None,
                    "transactionHash": None,
                    "observedAt": None,
                    "evidence": {},
                }
                for stage in stage_ids
            },
            "history": {stage: [] for stage in stage_ids},
        }
        journal = cls(run, document)
        journal._write()
        return journal

    @classmethod
    def load(cls, run: RunDirectory, *, manifest_sha256: str) -> "Journal":
        document = run.read_json("journal.json")
        if not isinstance(document, dict) or set(document) != {"schema", "runId", "manifestSha256", "stages", "history"}:
            raise JournalError("journal shape")
        if document["schema"] != JOURNAL_SCHEMA or document["manifestSha256"] != manifest_sha256:
            raise JournalError("journal schema/manifest drift")
        if not isinstance(document["stages"], dict) or set(document["stages"]) != set(document["history"]):
            raise JournalError("journal stage/history mismatch")
        journal = cls(run, document)
        for stage, record in document["stages"].items():
            journal._validate_record(stage, record)
            history = document["history"][stage]
            if not isinstance(history, list) or any(not re.fullmatch(r"[0-9a-f]{64}", digest) for digest in history):
                raise JournalError("journal history shape")
            expected_previous = history[-1] if history else ZERO_HASH
            if record["previousRecordHash"] != expected_previous:
                raise JournalError("journal previous hash chain drift")
        return journal

    def _validate_record(self, stage: str, record: dict) -> None:
        expected = {"stageId", "state", "previousRecordHash", "manifestSha256", "simulationSha256", "transactionHash", "observedAt", "evidence"}
        if not isinstance(record, dict) or set(record) != expected or record["stageId"] != stage:
            raise JournalError("journal record shape")
        if record["state"] not in TRANSITIONS or record["manifestSha256"] != self.document["manifestSha256"]:
            raise JournalError("journal record state/manifest")
        if not re.fullmatch(r"[0-9a-f]{64}", record["previousRecordHash"]):
            raise JournalError("journal previous hash")

    def _write(self) -> None:
        self.run.atomic_write_json("journal.json", self.document)

    def record(self, stage_id: str) -> dict:
        try:
            return self.document["stages"][stage_id]
        except KeyError as exc:
            raise JournalError("unknown journal stage") from exc

    def transition(
        self,
        stage_id: str,
        new_state: str,
        *,
        simulation_sha256: str | None = None,
        transaction_hash: str | None = None,
        evidence: dict | None = None,
        canaries: list[str] | None = None,
    ) -> dict:
        if any(record["state"] == "OUTCOME_UNKNOWN" for record in self.document["stages"].values()):
            raise JournalError("manual reconciliation is required before any transition")
        old = self.record(stage_id)
        if new_state not in TRANSITIONS[old["state"]]:
            raise JournalError("invalid or duplicate journal transition")
        evidence = {} if evidence is None else evidence
        _assert_public(evidence, canaries or [])
        if simulation_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", simulation_sha256):
            raise JournalError("invalid simulation hash")
        if transaction_hash is not None:
            if not isinstance(transaction_hash, str) or not re.fullmatch(r"0x[0-9a-f]{64}", transaction_hash):
                raise JournalError("invalid transaction hash")
        previous = _record_hash(old)
        record = {
            "stageId": stage_id,
            "state": new_state,
            "previousRecordHash": previous,
            "manifestSha256": self.document["manifestSha256"],
            "simulationSha256": simulation_sha256 if simulation_sha256 is not None else old["simulationSha256"],
            "transactionHash": transaction_hash if transaction_hash is not None else old["transactionHash"],
            "observedAt": _now(),
            "evidence": evidence,
        }
        self.document["history"][stage_id].append(previous)
        self.document["stages"][stage_id] = record
        try:
            self._write()
        except Exception:
            self.document["history"][stage_id].pop()
            self.document["stages"][stage_id] = old
            raise
        return record

    def completed_noop(self, stage_id: str) -> dict:
        record = self.record(stage_id)
        if record["state"] not in TERMINAL_STATES:
            raise JournalError("stage is not complete")
        return record


def reconcile_resume(*, state: str, exact_transaction_found: bool, nonce_used: bool, ambiguous_artifact: bool) -> str:
    if state not in ("SIGNING", "SUBMITTED"):
        raise JournalError("resume reconciliation requires SIGNING or SUBMITTED")
    if exact_transaction_found:
        return "RECONCILE_RECEIPT"
    if nonce_used or ambiguous_artifact:
        return "OUTCOME_UNKNOWN"
    return "BLOCKED_FRESH_SIMULATION"
