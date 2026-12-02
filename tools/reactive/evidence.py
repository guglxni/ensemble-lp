"""Descriptor-safe, atomic evidence output within fresh private run dirs."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

from .canonical import CanonicalError, dumps, sha256


class EvidenceStore:
    def __init__(self, root: str | os.PathLike[str]):
        self.root = Path(root)
        if self.root.is_symlink():
            raise CanonicalError("evidence root must not be a symlink")
        try:
            self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
            os.chmod(self.root, 0o700)
            self.run_dir = Path(tempfile.mkdtemp(prefix="run-", dir=self.root))
            os.chmod(self.run_dir, 0o700)
            (self.run_dir / "evidence").mkdir(mode=0o700)
        except OSError as exc:
            raise CanonicalError("cannot create private evidence run directory") from exc
        self._counter = 0

    def _atomic_write(self, relative: str, data: bytes) -> str:
        if not isinstance(data, bytes):
            raise CanonicalError("evidence writes require bytes")
        target = self.run_dir / relative
        try:
            target.relative_to(self.run_dir)
        except ValueError as exc:
            raise CanonicalError("evidence path escapes run directory") from exc
        if target.is_symlink() or not target.parent.is_dir() or target.parent.is_symlink():
            raise CanonicalError("unsafe evidence output path")
        temporary = target.with_name(f".{target.name}.tmp-{os.getpid()}-{self._counter}")
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = None
        try:
            descriptor = os.open(temporary, flags, 0o600)
            view = memoryview(data)
            while view:
                written = os.write(descriptor, view)
                view = view[written:]
            os.fsync(descriptor)
            os.close(descriptor)
            descriptor = None
            os.replace(temporary, target)
            directory = os.open(target.parent, os.O_RDONLY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        except OSError as exc:
            if descriptor is not None:
                os.close(descriptor)
            try:
                temporary.unlink()
            except OSError:
                pass
            raise CanonicalError("atomic evidence write failed") from exc
        return sha256(data)

    def record(
        self,
        transport: str,
        request: Any,
        response: bytes,
        metadata: Any,
    ) -> dict[str, Any]:
        self._counter += 1
        prefix = f"evidence/{self._counter:04d}"
        request_bytes = dumps(request)
        metadata_bytes = dumps(metadata)
        request_hash = self._atomic_write(prefix + "-request.json", request_bytes)
        response_hash = self._atomic_write(prefix + "-response.bin", response)
        metadata_hash = self._atomic_write(prefix + "-metadata.json", metadata_bytes)
        return {
            "id": f"evidence-{self._counter:04d}",
            "transport": transport,
            "request_file": prefix + "-request.json",
            "request_sha256": request_hash,
            "response_file": prefix + "-response.bin",
            "response_sha256": response_hash,
            "metadata_file": prefix + "-metadata.json",
            "metadata_sha256": metadata_hash,
        }

    def write_result(self, result: Any, summary: str) -> str:
        result_bytes = dumps(result)
        summary_bytes = summary.encode("utf-8")
        result_hash = sha256(result_bytes)
        summary_hash = sha256(summary_bytes)
        manifest = {
            "schema_version": 1,
            "kind": "reactive-monitor-output-manifest",
            "result_file": "result.json",
            "result_sha256": result_hash,
            "summary_file": "summary.txt",
            "summary_sha256": summary_hash,
        }
        writes = (
            ("result.json", result_bytes),
            ("summary.txt", summary_bytes),
            ("manifest.json", dumps(manifest)),
        )
        previous: dict[str, bytes | None] = {}
        for name, _data in writes:
            target = self.run_dir / name
            try:
                if target.is_symlink() or (target.exists() and not target.is_file()):
                    raise CanonicalError("unsafe existing evidence output path")
                previous[name] = target.read_bytes() if target.exists() else None
            except OSError as exc:
                raise CanonicalError("cannot snapshot prior evidence bundle") from exc
        written: list[str] = []
        try:
            for name, data in writes:
                self._atomic_write(name, data)
                written.append(name)
        except CanonicalError as original:
            try:
                for name in reversed(written):
                    target = self.run_dir / name
                    old = previous[name]
                    if old is None:
                        target.unlink(missing_ok=True)
                    else:
                        self._atomic_write(name, old)
            except (CanonicalError, OSError) as rollback:
                raise CanonicalError("atomic evidence write rollback failed") from rollback
            raise original
        return result_hash
