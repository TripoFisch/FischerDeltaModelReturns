import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import threading
import time

import pytest

from fdmr_runner import compute as c


@pytest.fixture
def case(tmp_path, monkeypatch):
    code = tmp_path / "code"
    (code / "python").mkdir(parents=True)
    (code / "Cargo.toml").write_text("[workspace]\n")
    (code / "Cargo.lock").write_text("version = 4\n")
    payload = tmp_path / "payload"
    (payload / "inputs").mkdir(parents=True)
    (payload / "inputs/data.txt").write_text("frozen measurements\n")
    manifest = {"format": "fdmr-compute-input", "version": 1, "job": {"kind": "test"},
                "code_sha256": c.source_digest(code), "limits": {"threads": 1, "timeout_s": 30},
                "files": c._inventory(payload)}
    manifest["id"] = hashlib.sha256(c.canonical(manifest)).hexdigest()
    archive = tmp_path / "input.tar.gz"
    c._write_archive(archive, payload, manifest)
    monkeypatch.setattr(c.compute_jobs, "validate_job", lambda job, root: None)
    monkeypatch.setattr(c.compute_jobs, "validate_result", lambda job, output: json.loads((output / "result.json").read_text()))
    runtime = {"code_sha256": manifest["code_sha256"], "native_sha256": {"test.so": "a" * 64}}
    monkeypatch.setattr(c, "runtime_identity", lambda code: runtime.copy())
    monkeypatch.setattr(c, "_child_runtime", lambda code, python, env: runtime.copy())
    queue = tmp_path / "queue"
    c._atomic_json(queue / "runtime.json", runtime)
    def command(job, root, output, code, python):
        return [python, "-c", "import pathlib,json,sys; p=pathlib.Path(sys.argv[1]); p.mkdir(); "
                "(p/'result.json').write_text(json.dumps({'answer':42})); print('finished')", str(output)]
    monkeypatch.setattr(c.compute_jobs, "command", command)
    return code, queue, archive, manifest


def enqueue(case):
    _, queue, archive, _ = case
    with archive.open("rb") as stream:
        return c.receive(queue, stream)


def rewrite(archive, change):
    with tarfile.open(archive, "r:gz") as src:
        members = [(i, src.extractfile(i).read()) for i in src]
    change(members)
    archive.unlink()
    with tarfile.open(archive, "w:gz") as dest:
        for member, data in members:
            member.size = len(data)
            dest.addfile(member, io.BytesIO(data))


def test_bundle_roundtrip_and_duplicate_submission(case):
    _, queue, archive, manifest = case
    assert c.read_bundle_manifest(archive) == manifest
    first, again = enqueue(case), enqueue(case)
    assert first == again
    assert first["id"] == manifest["id"]
    assert first["status"] == "queued"
    assert list((queue / "incoming").iterdir()) == []


@pytest.mark.parametrize("name", ["../outside", "/absolute", "C:/escape", "a/../b", "a\\b", "./a"])
def test_reject_archive_traversal(case, name):
    _, queue, archive, _ = case
    rewrite(archive, lambda members: setattr(members[1][0], "name", name))
    with archive.open("rb") as stream, pytest.raises(ValueError):
        c.receive(queue, stream)
    assert not list((queue / "jobs").iterdir())


def test_reject_corrupt_or_extra_archive_content(case):
    _, _, archive, _ = case
    rewrite(archive, lambda members: members.__setitem__(1, (members[1][0], b"different contents")))
    with pytest.raises(ValueError):
        c.read_bundle_manifest(archive)


def test_reject_link_archive_member(case):
    _, _, archive, _ = case
    rewrite(archive, lambda members: setattr(members[1][0], "type", tarfile.SYMTYPE))
    with pytest.raises(ValueError):
        c.read_bundle_manifest(archive)


def test_reject_duplicate_archive_member(case):
    _, _, archive, _ = case
    rewrite(archive, lambda members: members.append(members[1]))
    with pytest.raises(ValueError):
        c.read_bundle_manifest(archive)


def test_reject_metadata_extensions_before_reading_their_payload(case):
    _, _, archive, _ = case
    rewrite(archive, lambda members: setattr(members[0][0], "type", tarfile.XHDTYPE))
    with pytest.raises(ValueError, match="regular USTAR"):
        c.read_bundle_manifest(archive)


def test_source_identity_normalizes_checkout_newlines_but_catches_code_change(case):
    code, _, _, _ = case
    p = code / "python/engine.py"
    p.write_bytes(b"answer = 42\r\n")
    first = c.source_digest(code)
    p.write_bytes(b"answer = 42\n")
    assert c.source_digest(code) == first
    p.write_bytes(b"answer = 43\n")
    assert c.source_digest(code) != first


linux = pytest.mark.skipif(sys.platform != "linux", reason="Compute worker execution and flock require Linux")


@linux
def test_worker_execution_export_import_and_no_duplicate(case, tmp_path):
    code, queue, _, manifest = case
    enqueue(case)
    result = c.work_once(queue, code=code)
    assert result["status"] == "succeeded"
    assert c.work_once(queue, code=code) is None
    archive = tmp_path / "results.tar.gz"
    with archive.open("wb") as out:
        c.export_results(queue, manifest["id"], out)
    destination = tmp_path / "received"
    imported = c.import_results(archive, destination, manifest["id"])
    assert imported["attempt"] == 1
    assert json.loads((destination / "outputs/result.json").read_text()) == {"answer": 42}
    assert "finished" in (destination / "log.txt").read_text()
    with pytest.raises(FileExistsError):
        c.import_results(archive, destination, manifest["id"])
    with pytest.raises(ValueError, match="different job"):
        c.import_results(archive, tmp_path / "wrong", "f" * 64)
    assert not (tmp_path / "wrong").exists()


@linux
def test_changed_staged_input_is_not_run(case):
    code, queue, _, manifest = case
    enqueue(case)
    p = queue / "jobs" / manifest["id"] / "input/inputs/data.txt"
    p.chmod(0o600)
    p.write_text("tampered")
    result = c.work_once(queue, code=code)
    assert result["status"] == "failed"
    assert "changed" in result["error"]
    assert not (queue / "jobs" / manifest["id"] / "attempts/0001/log.txt").exists()


@linux
def test_changed_runtime_is_not_run(case):
    code, queue, _, _ = case
    enqueue(case)
    c._atomic_json(queue / "runtime.json", {"code_sha256": "f" * 64})
    result = c.work_once(queue, code=code)
    assert result["status"] == "failed"
    assert "runtime" in result["error"]


@linux
def test_worker_pinned_to_startup_source(case):
    code, queue, _, _ = case
    enqueue(case)
    result = c.work_once(queue, code=code, expected_source="f" * 64)
    assert result["status"] == "failed" and "runtime" in result["error"]


@linux
def test_abandoned_running_job_requires_explicit_retry(case):
    code, queue, _, manifest = case
    state = enqueue(case)
    state.update(status="running", attempt=1)
    job = queue / "jobs" / manifest["id"]
    (job / "attempts/0001").mkdir(parents=True)
    c._atomic_json(job / "status.json", state)
    assert c.work_once(queue, code=code)["status"] == "interrupted"
    assert c.work_once(queue, code=code) is None
    c.retry(queue, manifest["id"])
    result = c.work_once(queue, code=code)
    assert result["status"] == "succeeded" and result["attempt"] == 2


@linux
def test_orphan_attempt_directory_does_not_crash_queue(case):
    code, queue, _, manifest = case
    enqueue(case)
    folder = queue / "jobs" / manifest["id"] / "attempts/0001"
    folder.mkdir(parents=True)
    (folder / "log.txt").write_text("abandoned evidence")
    result = c.work_once(queue, code=code)
    assert result["status"] == "succeeded" and result["attempt"] == 2
    assert (folder / "log.txt").read_text() == "abandoned evidence"


@linux
def test_runtime_change_during_execution_rejects_result(case, monkeypatch):
    code, queue, _, _ = case
    enqueue(case)
    old, calls = c._child_runtime, []
    def changed(*args):
        calls.append(1)
        result = old(*args)
        if len(calls) > 1:
            result["native_sha256"] = {"test.so": "b" * 64}
        return result
    monkeypatch.setattr(c, "_child_runtime", changed)
    result = c.work_once(queue, code=code)
    assert result["status"] == "failed" and "changed during" in result["error"]


@linux
def test_two_workers_claim_once(case, monkeypatch):
    code, queue, _, _ = case
    enqueue(case)
    old = c.compute_jobs.command
    entered, release = threading.Event(), threading.Event()
    def blocking(*args):
        entered.set()
        assert release.wait(10)
        return old(*args)
    monkeypatch.setattr(c.compute_jobs, "command", blocking)
    results = []
    worker = threading.Thread(target=lambda: results.append(c.work_once(queue, code=code)))
    worker.start()
    assert entered.wait(10)
    try:
        assert c.work_once(queue, code=code) is None
    finally:
        release.set()
        worker.join(10)
    assert results[0]["status"] == "succeeded"


@linux
def test_timeout_stops_process_group_and_keeps_failure_log(case, monkeypatch):
    code, queue, archive, manifest = case
    manifest["limits"]["timeout_s"] = 1
    manifest["id"] = hashlib.sha256(c.canonical({k: v for k, v in manifest.items() if k != "id"})).hexdigest()
    archive.unlink()
    c._write_archive(archive, archive.parent / "payload", manifest)
    enqueue(case)
    def command(job, root, output, code, python):
        return [python, "-u", "-c", "import subprocess,sys,time; "
                "p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']); "
                "print(p.pid,flush=True);time.sleep(60)"]
    monkeypatch.setattr(c.compute_jobs, "command", command)
    result = c.work_once(queue, code=code)
    assert result["status"] == "failed" and "TimeoutExpired" in result["error"]
    log = queue / "jobs" / manifest["id"] / "attempts/0001/log.txt"
    child = int(log.read_text().strip())
    stat = Path(f"/proc/{child}/stat")
    for _ in range(30):
        if not stat.exists() or stat.read_text().split()[2] == "Z":
            break
        time.sleep(0.1)
    else:
        pytest.fail("Timed-out descendant is still running")
    with pytest.raises(ValueError, match="succeeded"):
        c.export_results(queue, manifest["id"], io.BytesIO())


@linux
def test_result_tamper_prevents_export(case):
    code, queue, _, manifest = case
    enqueue(case)
    c.work_once(queue, code=code)
    result = queue / "jobs" / manifest["id"] / "attempts/0001/outputs/result.json"
    result.write_text('{"answer": 99}')
    with pytest.raises(ValueError, match="changed"):
        c.export_results(queue, manifest["id"], io.BytesIO())
