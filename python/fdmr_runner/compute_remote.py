"""SSH transport for frozen research jobs on a separate compute host.

The queue and all its locks live on the worker's local disk. SSH transports
bundles, status and verified results; it does not share the observation store
or grant jobs a command to execute. The remote entry point is always
``python -m fdmr_runner.compute``. Configure host keys and authentication in
SSH before using this client; prompts and automatic host-key acceptance are
disabled.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import subprocess
import tempfile
from pathlib import Path, PurePosixPath

DEFAULT_PYTHON = "/home/fdmr/venv/bin/python"
DEFAULT_QUEUE = "/srv/fdmr-compute"
TRANSFER_TIMEOUT_S = 3600
STATUS_TIMEOUT_S = 60
MAX_REPLY_BYTES = 64 * 1024
STATES = {"queued", "running", "succeeded", "failed", "interrupted"}
HOST = re.compile(r"(?:[A-Za-z0-9_][A-Za-z0-9_.-]*@)?[A-Za-z0-9][A-Za-z0-9_.-]*")
JOB_ID = re.compile(r"[0-9a-f]{64}")


class RemoteError(RuntimeError):
    """A transport failure or an invalid compute-host response."""


def _job_id(value: str) -> str:
    if not isinstance(value, str) or not JOB_ID.fullmatch(value):
        raise ValueError("job id must be a lowercase 64-character SHA-256 digest")
    return value


def _remote_path(value: str, name: str) -> str:
    if not isinstance(value, str) or not value or any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError(f"{name} must be an absolute POSIX path without control characters")
    path = PurePosixPath(value)
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{name} must be an absolute POSIX path without '..'")
    return value


def _command(host: str, operation: str, remote_python: str, queue: str, job_id: str | None = None) -> list[str]:
    if not isinstance(host, str) or not HOST.fullmatch(host):
        raise ValueError("host must be an SSH host alias or user@host; use an alias for IPv6 or special SSH settings")
    args = [_remote_path(remote_python, "remote_python"), "-m", "fdmr_runner.compute",
            operation, _remote_path(queue, "queue")]
    if operation in ("status", "export"):
        args.append(_job_id(job_id))
    return ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
            "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=3",
            "--", host, shlex.join(args)]


def _run(command: list[str], *, stdin=None, stdout, timeout: int) -> None:
    # stderr is disk-backed too: neither a large bundle nor a verbose failure
    # should be accumulated in the coordinator's memory.
    with tempfile.TemporaryFile() as error:
        try:
            result = subprocess.run(command, stdin=stdin if stdin is not None else subprocess.DEVNULL,
                                    stdout=stdout, stderr=error, timeout=timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            raise RemoteError("SSH compute request timed out; its remote outcome may be unknown. "
                              "Query the job or resubmit the identical bundle to recover its identity.") from exc
        except OSError as exc:
            raise RemoteError(f"Could not start SSH compute request: {exc}") from exc
        if result.returncode:
            error.seek(0)
            detail = error.read(2000).decode("utf-8", errors="replace").strip()
            raise RemoteError(f"SSH compute request exited {result.returncode}" + (f": {detail}" if detail else ""))


def _reply(stream, expected_id: str | None = None) -> dict:
    stream.seek(0)
    raw = stream.read(MAX_REPLY_BYTES + 1)
    if len(raw) > MAX_REPLY_BYTES:
        raise RemoteError("Compute host returned an oversized JSON response")
    try:
        reply = json.loads(raw)
    except (ValueError, UnicodeDecodeError) as exc:
        raise RemoteError("Compute host did not return a JSON response") from exc
    if not isinstance(reply, dict):
        raise RemoteError("Compute host returned a non-object JSON response")
    try:
        _job_id(reply.get("id"))
    except ValueError as exc:
        raise RemoteError("Compute host returned an invalid job id") from exc
    if not isinstance(reply.get("status"), str) or reply["status"] not in STATES:
        raise RemoteError("Compute host returned an invalid job status")
    if expected_id is not None and reply["id"] != expected_id:
        raise RemoteError("Compute host returned a different job id")
    return reply


def submit(host: str, bundle: Path, *, remote_python: str = DEFAULT_PYTHON, queue: str = DEFAULT_QUEUE) -> dict:
    """Stream a frozen bundle to the host; identical bundles are idempotent.

    A failed connection can leave the remote receipt uncertain. Retain the
    exact bundle so the same submission can be retried safely.
    """
    from .compute_archive import read_bundle_manifest

    command = _command(host, "receive", remote_python, queue)
    bundle = Path(bundle)
    manifest = read_bundle_manifest(bundle)
    expected_id = _job_id(manifest["id"])
    with bundle.open("rb") as source, tempfile.TemporaryFile() as output:
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
        source.seek(0)
        _run(command, stdin=source, stdout=output, timeout=TRANSFER_TIMEOUT_S)
        reply = _reply(output, expected_id)
    if reply.get("bundle_sha256") != digest.hexdigest():
        raise RemoteError("Compute host acknowledged a different bundle digest")
    return reply


def status(host: str, job_id: str, *, remote_python: str = DEFAULT_PYTHON, queue: str = DEFAULT_QUEUE) -> dict:
    """Read one job's state without modifying the remote queue."""
    command = _command(host, "status", remote_python, queue, job_id)
    with tempfile.TemporaryFile() as output:
        _run(command, stdout=output, timeout=STATUS_TIMEOUT_S)
        return _reply(output, job_id)


def collect(host: str, job_id: str, destination: Path, *, remote_python: str = DEFAULT_PYTHON,
            queue: str = DEFAULT_QUEUE) -> dict:
    """Download into a temporary archive, verify it, then atomically import.

    The destination must be new. A failed transfer or verification never
    becomes a completed result directory. Existing results are not replaced.
    """
    from .compute_archive import import_results

    command = _command(host, "export", remote_python, queue, job_id)
    destination = Path(destination)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Result destination already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w+b", dir=destination.parent, prefix=f".fdmr-{job_id[:12]}-",
                                         suffix=".part", delete=False) as output:
            temporary = Path(output.name)
            _run(command, stdout=output, timeout=TRANSFER_TIMEOUT_S)
            output.flush()
            os.fsync(output.fileno())
        return import_results(temporary, destination, expected_job_id=job_id)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
