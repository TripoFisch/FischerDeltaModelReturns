"""Offline compute bundle format, file inventory and verified result import.

Local workers and remote clients use the same limits, identity checks and
atomic result installation. This module neither schedules jobs nor uses SSH.
"""

from __future__ import annotations

import contextlib
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tarfile
import tempfile


ID = re.compile(r"[0-9a-f]{64}\Z")
MAX_BYTES = 16 * 1024**3
MAX_FILES = 50_000
MANIFEST_BYTES = 4 * 1024**2
CHUNK = 1024**2


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _id(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("Expected a 64-character lowercase SHA-256 job ID")
    return value


def _relative(name):
    if not isinstance(name, str) or not name or "\\" in name or ":" in name or "\0" in name:
        raise ValueError("Invalid archive path")
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != name or name == ".":
        raise ValueError("Archive path must be normalized and relative")
    return path


def _regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular file: {path.name}")


def _remove(path, parent):
    """Only remove our own temporary directory inside its checked parent."""
    path, parent = Path(path).resolve(), Path(parent).resolve()
    if path == parent or not path.is_relative_to(parent):
        raise ValueError("Temporary directory escapes its parent")
    if path.exists():
        # Inputs become read-only after acceptance; Windows also needs this.
        for p in path.rglob("*"):
            if not p.is_symlink():
                p.chmod(0o700 if p.is_dir() else 0o600)
        path.chmod(0o700)
        shutil.rmtree(path)


def _inventory(root, exclude=()):
    files = []
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlinks are not allowed in compute artifacts")
        if p.is_dir():
            continue
        _regular(p)
        name = p.relative_to(root).as_posix()
        _relative(name)
        if name not in exclude:
            files.append({"path": name, "size": p.stat().st_size, "sha256": digest(p)})
    return files


def _manifest(value, result=False):
    name = "fdmr-compute-result" if result else "fdmr-compute-input"
    if not isinstance(value, dict) or value.get("format") != name or value.get("version") != 1:
        raise ValueError("Unsupported compute archive format")
    if result:
        _id(value.get("job_id"))
    else:
        _id(value.get("id"))
        expected = hashlib.sha256(canonical({k: v for k, v in value.items() if k != "id"})).hexdigest()
        if value["id"] != expected:
            raise ValueError("Input manifest identity mismatch")
        _id(value.get("code_sha256"))
        limits = value.get("limits", {})
        if set(limits) != {"threads", "timeout_s"} or limits["threads"] != 1:
            raise ValueError("This worker runs one compute thread per job")
        if type(limits["timeout_s"]) is not int or not 1 <= limits["timeout_s"] <= 86400:
            raise ValueError("Job timeout must be 1..86400 seconds")
    records = value.get("files")
    if not isinstance(records, list) or not records or len(records) > MAX_FILES:
        raise ValueError("Invalid artifact inventory")
    seen, total = {}, 0
    for entry in records:
        if not isinstance(entry, dict) or set(entry) != {"path", "size", "sha256"}:
            raise ValueError("Invalid artifact record")
        path = str(_relative(entry["path"]))
        if path in seen or path in ("manifest.json", "result.json"):
            raise ValueError("Duplicate or reserved artifact path")
        if type(entry["size"]) is not int or entry["size"] < 0:
            raise ValueError("Invalid artifact size")
        _id(entry["sha256"])
        total += entry["size"]
        seen[path] = entry
    if total > MAX_BYTES:
        raise ValueError("Compute archive exceeds unpacked byte limit")
    return seen


def _write_archive(path, root, manifest, result=False):
    """Deterministic gzip/tar; only regular files and a JSON manifest."""
    _manifest(manifest, result)
    with path.open("xb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w|", format=tarfile.USTAR_FORMAT) as tar:
            import io

            data = canonical(manifest) + b"\n"
            item = tarfile.TarInfo("result.json" if result else "manifest.json")
            item.size, item.mode = len(data), 0o444
            tar.addfile(item, io.BytesIO(data))
            for entry in manifest["files"]:
                p = root / entry["path"]
                _regular(p)
                if p.stat().st_size != entry["size"] or digest(p) != entry["sha256"]:
                    raise ValueError("Artifact changed while packaging")
                item = tarfile.TarInfo(entry["path"])
                item.size, item.mode = entry["size"], 0o444
                with p.open("rb") as stream:
                    tar.addfile(item, stream)


def _header(stream):
    raw = stream.read(512)
    if len(raw) != 512:
        raise ValueError("Truncated tar header")
    if raw == b"\0" * 512:
        # USTAR permits record padding, but not another hidden archive.
        tail = stream.read(10241)
        if len(tail) < 512 or len(tail) > 10240 or tail.strip(b"\0"):
            raise ValueError("Invalid tar end or excessive padding")
        return None
    info = tarfile.TarInfo.frombuf(raw, "utf-8", "strict")
    # Reject PAX/GNU extension headers before they can allocate unbounded
    # metadata. Our writer uses plain USTAR regular files only.
    if info.type not in (tarfile.REGTYPE, tarfile.AREGTYPE) or info.size < 0:
        raise ValueError("Only plain regular USTAR members are accepted")
    return info


def _padding(stream, size):
    padding = (-size) % 512
    if stream.read(padding) != b"\0" * padding:
        raise ValueError("Invalid or truncated tar padding")


def _read_archive(path, dest=None, result=False):
    _regular(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Compressed archive exceeds byte limit")
    header = "result.json" if result else "manifest.json"
    with gzip.open(path, "rb") as stream:
        first = _header(stream)
        if first is None or first.name != header or first.size > MANIFEST_BYTES:
            raise ValueError("Archive must start with its bounded JSON manifest")
        raw = stream.read(first.size)
        if len(raw) != first.size:
            raise ValueError("Truncated manifest")
        _padding(stream, first.size)
        value = json.loads(raw)
        expected = _manifest(value, result)
        seen = set()
        if dest is not None:
            (dest / header).write_bytes(raw)
        while (item := _header(stream)) is not None:
            name = str(_relative(item.name))
            if not item.isfile() or name not in expected or name in seen or item.size != expected[name]["size"]:
                raise ValueError("Unexpected, repeated or non-regular archive member")
            seen.add(name)
            h = hashlib.sha256()
            target = contextlib.nullcontext(None)
            if dest is not None:
                p = dest / name
                p.parent.mkdir(parents=True, exist_ok=True)
                target = p.open("xb")
            with target as out:
                left = item.size
                while left:
                    data = stream.read(min(CHUNK, left))
                    if not data:
                        raise ValueError("Truncated archive member")
                    left -= len(data)
                    h.update(data)
                    if out is not None:
                        out.write(data)
                if out is not None:
                    out.flush()
                    os.fsync(out.fileno())
            _padding(stream, item.size)
            if h.hexdigest() != expected[name]["sha256"]:
                raise ValueError(f"Artifact digest mismatch: {name}")
        if seen != set(expected):
            raise ValueError("Archive is missing inventoried files")
    return value


def read_bundle_manifest(path):
    """Check the entire archive before returning its input manifest."""
    return _read_archive(Path(path))


def import_results(archive, destination, expected_job_id):
    """Install verified files for the expected job in a new destination."""
    destination = Path(destination)
    _id(expected_job_id)
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".compute-result-", dir=destination.parent))
    try:
        result = _read_archive(Path(archive), stage, result=True)
        if result["job_id"] != expected_job_id:
            raise ValueError("Received results for a different job")
        stage.rename(destination)
        return result
    finally:
        _remove(stage, destination.parent)
