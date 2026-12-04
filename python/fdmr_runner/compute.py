"""Offline research jobs on a dedicated compute host; SSH is the transport.

Inputs are content-addressed, verified snapshots. Each job has a local flock,
isolated attempts and an explicit terminal state. A stopped job is never
silently retried or promoted into the live forecast. See runner/compute/README.md.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid

from . import compute_jobs

CODE = Path(os.environ.get("FDMR_ROOT", Path(__file__).resolve().parents[2]))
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


def _atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with tmp.open("xb") as out:
            out.write(canonical(value) + b"\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
        _sync_directory(path.parent)
    finally:
        tmp.unlink(missing_ok=True)


def _sync_directory(path):
    if os.name == "posix":
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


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


def source_digest(code=CODE):
    """Portable source identity, including native sources and trusted harnesses.

    Normalize checkout newlines, but never normalize numerical input bytes.
    Git is not required on an archive-installed worker.
    """
    paths = []
    for folder in (code / "python", code / "crates", code / "tools/validation"):
        for p in folder.rglob("*"):
            if p.is_file() and p.suffix in (".py", ".rs", ".toml") and "tests" not in p.relative_to(code).parts:
                if "__pycache__" not in p.parts and "target" not in p.parts:
                    paths.append(p)
    paths += [code / "Cargo.toml", code / "Cargo.lock"]
    h = hashlib.sha256()
    for p in sorted(set(paths)):
        _regular(p)
        h.update(p.relative_to(code).as_posix().encode() + b"\0")
        h.update(hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).digest())
    return h.hexdigest()


def runtime_identity(code=CODE):
    import fdmr_py

    native = Path(fdmr_py.__file__).resolve()
    paths = [native, *native.parent.glob("*.so"), *native.parent.glob("*.pyd")]
    return {"code_sha256": source_digest(code), "python": sys.version,
            "native_sha256": {p.name: digest(p) for p in sorted(set(paths))},
            "packages": {name: importlib.metadata.version(name) for name in ("fdmr", "numpy", "scipy", "h5py")}}


def record_runtime(queue, code=CODE):
    value = runtime_identity(code)
    _atomic_json(queue / "runtime.json", value)
    return value


def _child_runtime(code, python, env):
    script = ("import json,sys; from pathlib import Path; from fdmr_runner import compute; "
              "root=Path(sys.argv[1]).resolve(); "
              "assert Path(compute.__file__).resolve()==root/'python/fdmr_runner/compute.py', 'Wrong runner import'; "
              "print(json.dumps(compute.runtime_identity(root)))")
    checked = subprocess.run([python, "-c", script, str(code)], cwd=code / "python", env=env,
                             capture_output=True, text=True, timeout=60, check=True)
    return json.loads(checked.stdout)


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
    return _read_archive(Path(path))


def prepare(kind, destination, *, code=CODE, timeout_s=3600, **kwargs):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".compute-prepare-", dir=destination.parent))
    try:
        payload = stage / "payload"
        job = compute_jobs.prepare_payload(kind, payload, **kwargs)
        compute_jobs.validate_job(job, payload)
        manifest = {"format": "fdmr-compute-input", "version": 1, "job": job,
                    "code_sha256": source_digest(code), "limits": {"threads": 1, "timeout_s": timeout_s},
                    "files": _inventory(payload)}
        manifest["id"] = hashlib.sha256(canonical(manifest)).hexdigest()
        archive = stage / "input.tar.gz"
        _write_archive(archive, payload, manifest)
        _read_archive(archive)  # also detects a source changing during the copy
        os.replace(archive, destination)
        return {"id": manifest["id"], "bundle_sha256": digest(destination), "path": str(destination)}
    finally:
        _remove(stage, destination.parent)


def receive(queue, stream):
    queue = Path(queue)
    incoming, jobs = queue / "incoming", queue / "jobs"
    incoming.mkdir(parents=True, exist_ok=True)
    jobs.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix="input-", dir=incoming))
    try:
        archive = stage / "input.tar.gz"
        count = 0
        with archive.open("xb") as out:
            while data := stream.read(CHUNK):
                count += len(data)
                if count > MAX_BYTES:
                    raise ValueError("Input transfer exceeds byte limit")
                out.write(data)
            out.flush()
            os.fsync(out.fileno())
        payload = stage / "input"
        payload.mkdir()
        manifest = _read_archive(archive, payload)
        compute_jobs.validate_job(manifest["job"], payload)
        sha = digest(archive)
        state = {"id": manifest["id"], "status": "queued", "attempt": 0,
                 "bundle_sha256": sha, "submitted_at": time.time()}
        _atomic_json(stage / "status.json", state)
        for p in payload.rglob("*"):
            if p.is_file():
                p.chmod(0o444)
        final = jobs / manifest["id"]
        try:
            stage.rename(final)
            _sync_directory(jobs)
        except OSError:
            if not final.is_dir():
                raise
            state = status(queue, manifest["id"])
            if state["bundle_sha256"] != sha:
                raise ValueError("Job identity already exists with different archive bytes")
        return state
    finally:
        _remove(stage, incoming)


def status(queue, job_id):
    path = Path(queue) / "jobs" / _id(job_id) / "status.json"
    _regular(path)
    return json.loads(path.read_text())


@contextlib.contextmanager
def _claim(job):
    import fcntl

    with (job / "claim.lock").open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        try:
            yield True
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def _verify_files(root, manifest):
    if _inventory(root, exclude=("manifest.json",)) != manifest["files"]:
        raise ValueError("Staged inputs changed after submission")


def _stop(proc):
    with contextlib.suppress(ProcessLookupError):
        os.killpg(proc.pid, signal.SIGTERM)
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(proc.pid, signal.SIGKILL)
        proc.wait(timeout=5)


def work_once(queue, *, code=CODE, python=sys.executable, expected_source=None):
    """One local Linux worker slot. No remote lease or live-runner lock."""
    queue = Path(queue)
    expected_source = expected_source or source_digest(code)
    for job in sorted((queue / "jobs").glob("*")):
        if not ID.fullmatch(job.name) or job.is_symlink():
            continue
        with _claim(job) as claimed:
            if not claimed:
                continue
            state = status(queue, job.name)
            if state["status"] == "running":
                # The old owner died. Do not automatically run a second attempt.
                state.update(status="interrupted", error="Worker stopped; inspect attempt before explicit retry", finished_at=time.time())
                _atomic_json(job / "status.json", state)
                return state
            if state["status"] != "queued":
                continue
            attempt = state["attempt"] + 1
            folder = job / "attempts" / f"{attempt:04d}"
            state.update(status="running", attempt=attempt, started_at=time.time(), worker_pid=os.getpid())
            for field in ("error", "finished_at"):
                state.pop(field, None)
            _atomic_json(job / "status.json", state)
            proc = None
            try:
                # Never reuse an abandoned attempt directory. Preserve its evidence.
                while folder.exists():
                    attempt += 1
                    folder = job / "attempts" / f"{attempt:04d}"
                state["attempt"] = attempt
                _atomic_json(job / "status.json", state)
                folder.mkdir(parents=True)
                manifest = json.loads((job / "input/manifest.json").read_text())
                _manifest(manifest)
                _verify_files(job / "input", manifest)
                compute_jobs.validate_job(manifest["job"], job / "input")
                output = folder / "outputs"
                command = compute_jobs.command(manifest["job"], job / "input", output, code, python)
                env = {**os.environ, "PYTHONPATH": str(code / "python"), "PYTHONNOUSERSITE": "1",
                       "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
                       "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1", "FDMR_DATA": str(folder / "scratch")}
                runtime = _child_runtime(code, python, env)
                recorded = json.loads((queue / "runtime.json").read_text())
                if (runtime != recorded or runtime["code_sha256"] != manifest["code_sha256"]
                        or runtime["code_sha256"] != expected_source):
                    raise ValueError("Worker source/native/runtime does not match recorded environment and job")
                with (folder / "log.txt").open("xb") as log:
                    proc = subprocess.Popen(command, cwd=job / "input", env=env, stdout=log,
                                            stderr=subprocess.STDOUT, start_new_session=True)
                    code_ = proc.wait(timeout=manifest["limits"]["timeout_s"])
                if code_:
                    raise RuntimeError(f"Research job exited {code_}; see attempt log")
                if _child_runtime(code, python, env) != runtime:
                    raise ValueError("Worker source/native/runtime changed during execution")
                _verify_files(job / "input", manifest)
                compute_jobs.validate_result(manifest["job"], output)
                result = {"format": "fdmr-compute-result", "version": 1, "job_id": job.name,
                          "attempt": attempt, "input_bundle_sha256": state["bundle_sha256"], "runtime": runtime,
                          "started_at": state["started_at"], "finished_at": time.time(), "files": _inventory(folder)}
                _manifest(result, result=True)
                _atomic_json(folder / "result.json", result)
                state.update(status="succeeded", finished_at=result["finished_at"])
            except BaseException as error:
                if proc is not None:
                    _stop(proc)
                state.update(status="interrupted" if isinstance(error, (KeyboardInterrupt, SystemExit)) else "failed",
                             error=f"{type(error).__name__}: {error}", finished_at=time.time())
                _atomic_json(job / "status.json", state)
                if isinstance(error, (KeyboardInterrupt, SystemExit)):
                    raise
            _atomic_json(job / "status.json", state)
            return state
    return None


def retry(queue, job_id):
    job = Path(queue) / "jobs" / _id(job_id)
    with _claim(job) as claimed:
        if not claimed:
            raise ValueError("Job is still owned by a worker")
        state = status(queue, job_id)
        if state["status"] not in ("failed", "interrupted"):
            raise ValueError("Only terminal failed/interrupted jobs can be explicitly retried")
        state.update(status="queued", retried_at=time.time())
        _atomic_json(job / "status.json", state)
        return state


def export_results(queue, job_id, stream):
    job = Path(queue) / "jobs" / _id(job_id)
    with _claim(job) as claimed:
        if not claimed:
            raise ValueError("Job is still running")
        state = status(queue, job_id)
        if state["status"] != "succeeded":
            raise ValueError("Only succeeded jobs can export results")
        folder = job / "attempts" / f"{state['attempt']:04d}"
        result = json.loads((folder / "result.json").read_text())
        _manifest(result, result=True)
        if result["job_id"] != job_id or result["attempt"] != state["attempt"]:
            raise ValueError("Result attempt identity mismatch")
        if _inventory(folder, exclude=("result.json",)) != result["files"]:
            raise ValueError("Result files changed after completion")
        exports = Path(queue) / "exports"
        exports.mkdir(parents=True, exist_ok=True)
        tmp = exports / (job_id + "-" + uuid.uuid4().hex + ".tar.gz")
        try:
            _write_archive(tmp, folder, result, result=True)
            with tmp.open("rb") as src:
                shutil.copyfileobj(src, stream, CHUNK)
        finally:
            tmp.unlink(missing_ok=True)


def import_results(archive, destination, expected_job_id):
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("kind")
    p.add_argument("bundle", type=Path)
    for name in ("region", "data", "run", "observations"):
        p.add_argument("--" + name, type=Path, required=name == "region")
    p.add_argument("--element-m", type=float, default=1000)
    p.add_argument("--solver-days", type=float, default=21)
    p.add_argument("--transit-plan", type=Path)
    p.add_argument("--timeout-s", type=int, default=3600)
    for name in ("receive", "record-runtime", "work", "status", "retry", "export"):
        p = sub.add_parser(name)
        p.add_argument("queue", type=Path)
        if name in ("status", "retry", "export"):
            p.add_argument("job_id")
        if name == "work":
            p.add_argument("--once", action="store_true")
    for name in ("submit", "remote-status", "collect"):
        p = sub.add_parser(name)
        p.add_argument("bundle" if name == "submit" else "job_id", type=Path if name == "submit" else str)
        if name == "collect":
            p.add_argument("destination", type=Path)
        p.add_argument("--host", required=True)
        p.add_argument("--queue", default="/srv/fdmr-compute")
        p.add_argument("--remote-python", default="/home/fdmr/venv/bin/python")
    args = ap.parse_args(argv)
    a = args.action
    if a == "prepare":
        value = prepare(args.kind, args.bundle, region=args.region, data=args.data, run=args.run,
                        observations=args.observations, element_m=args.element_m, solver_days=args.solver_days,
                        transit_plan=args.transit_plan, timeout_s=args.timeout_s)
    elif a == "record-runtime":
        value = record_runtime(args.queue)
    elif a == "receive":
        value = receive(args.queue, sys.stdin.buffer)
    elif a == "status":
        value = status(args.queue, args.job_id)
    elif a == "retry":
        value = retry(args.queue, args.job_id)
    elif a == "export":
        export_results(args.queue, args.job_id, sys.stdout.buffer)
        return 0
    elif a == "work":
        def stop(_signal, _frame):
            raise KeyboardInterrupt("Worker stopping")
        signal.signal(signal.SIGTERM, stop)
        startup_source = source_digest(CODE)
        while True:
            if source_digest(CODE) != startup_source:
                raise ValueError("Worker source changed; restart worker slots after runtime updates")
            value = work_once(args.queue, expected_source=startup_source)
            if value is not None:
                print(json.dumps(value), flush=True)
            if args.once:
                return 1 if value and value["status"] != "succeeded" else 0
            if value is None:
                time.sleep(5)
    else:
        from . import compute_remote
        kw = {"remote_python": args.remote_python, "queue": args.queue}
        if a == "submit":
            value = compute_remote.submit(args.host, args.bundle, **kw)
        elif a == "remote-status":
            value = compute_remote.status(args.host, args.job_id, **kw)
        else:
            value = compute_remote.collect(args.host, args.job_id, args.destination, **kw)
    print(json.dumps(value, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, tarfile.TarError) as error:
        print(f"compute: {error}", file=sys.stderr)
        sys.exit(1)
