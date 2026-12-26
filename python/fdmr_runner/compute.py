"""Offline research jobs on a dedicated compute host; SSH is the transport.

Inputs are content-addressed, verified snapshots. Each job has a local flock,
isolated attempts and an explicit terminal state. A stopped job is never
silently retried or promoted into the live forecast. See runner/compute/README.md.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid

from . import compute_jobs
from .compute_archive import (
    CHUNK, ID, MAX_BYTES, _id, _inventory, _manifest, _read_archive, _regular, _remove,
    _write_archive, canonical, digest, import_results as import_results, read_bundle_manifest as read_bundle_manifest,
)

CODE = Path(os.environ.get("FDMR_ROOT", Path(__file__).resolve().parents[2]))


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
