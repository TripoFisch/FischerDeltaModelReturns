"""SSH compute transport: streamed I/O, identity checks and failed collection."""

import hashlib
import json
import shlex
import subprocess
import sys
import types

import pytest
from fdmr_runner import compute_remote as remote

JOB = "a" * 64


@pytest.fixture(autouse=True)
def no_real_ssh(monkeypatch):
    monkeypatch.setattr(remote.subprocess, "run", lambda *args, **kwargs: pytest.fail("Unexpected SSH invocation"))


@pytest.fixture
def bundle_api(monkeypatch):
    api = types.ModuleType("fdmr_runner.compute_archive")
    api.read_bundle_manifest = lambda path: {"id": JOB}
    api.import_results = lambda archive, destination, expected_job_id: {"id": expected_job_id}
    monkeypatch.setitem(sys.modules, "fdmr_runner.compute_archive", api)
    return api


def test_submit_streams_bundle_and_quotes_remote_arguments(tmp_path, monkeypatch, bundle_api):
    bundle = tmp_path / "inputs.tar.gz"
    bundle.write_bytes(b"frozen scientific inputs" * 10000)
    payload_digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
    python = "/opt/compute env/bin/python"
    queue = "/srv/research $(touch never)/queue"

    def run(command, *, stdin, stdout, stderr, timeout, check):
        assert command[:3] == ["ssh", "-T", "-o"]
        assert command[-3:-1] == ["--", "fdmr@compute-node"]
        assert "BatchMode=yes" in command and "StrictHostKeyChecking=yes" in command
        assert shlex.split(command[-1]) == [python, "-m", "fdmr_runner.compute", "receive", queue]
        assert isinstance(stdin.fileno(), int)  # file descriptor, not input=bytes held in RAM
        digest = hashlib.sha256()
        for block in iter(lambda: stdin.read(8192), b""):
            digest.update(block)
        assert digest.hexdigest() == payload_digest
        assert timeout == remote.TRANSFER_TIMEOUT_S and check is False
        stdout.write(json.dumps({"id": JOB, "status": "queued", "bundle_sha256": digest.hexdigest()}).encode())
        return types.SimpleNamespace(returncode=0)

    monkeypatch.setattr(remote.subprocess, "run", run)
    assert remote.submit("fdmr@compute-node", bundle, remote_python=python, queue=queue)["id"] == JOB


@pytest.mark.parametrize("host", ["-oProxyCommand=bad", "node;touch bad", "node\nother", "node name", "fdmr@-option", ""])
def test_host_injection_rejected_before_starting_ssh(host, monkeypatch):
    monkeypatch.setattr(remote.subprocess, "run", lambda *args, **kw: pytest.fail("SSH must not run"))
    with pytest.raises(ValueError, match="host"):
        remote.status(host, JOB)


@pytest.mark.parametrize("option,value", [("queue", "relative"), ("queue", "/srv/../etc"),
                                         ("remote_python", "python"), ("remote_python", "/bin/python\nfalse")])
def test_remote_paths_reject_controls_relative_paths_and_parent_traversal(option, value):
    with pytest.raises(ValueError, match=option):
        remote.status("compute", JOB, **{option: value})


@pytest.mark.parametrize("job", ["../escape", "A" * 64, "a" * 63, "a" * 64 + ";bad", None])
def test_job_id_rejected_before_starting_ssh(job):
    with pytest.raises(ValueError, match="job id"):
        remote.status("compute", job)


@pytest.mark.parametrize("reply,match", [(b"not json", "JSON"), (b"[]", "non-object"),
                                        (json.dumps({"id": "b" * 64, "status": "running"}).encode(), "different job"),
                                        (json.dumps({"id": JOB, "status": "unknown"}).encode(), "invalid job status"),
                                        (json.dumps({"id": JOB, "status": {}}).encode(), "invalid job status"),
                                        # Pytest exports the case name in an environment variable.
                                        pytest.param(b"x" * (remote.MAX_REPLY_BYTES + 1), "oversized",
                                                     id="over-reply-limit")])
def test_status_refuses_invalid_or_wrong_job_response(reply, match, monkeypatch):
    def run(command, **kwargs):
        assert kwargs["stdin"] == subprocess.DEVNULL
        kwargs["stdout"].write(reply)
        return types.SimpleNamespace(returncode=0)

    monkeypatch.setattr(remote.subprocess, "run", run)
    with pytest.raises(remote.RemoteError, match=match):
        remote.status("compute", JOB)


def test_status_accepts_the_requested_job_state(monkeypatch):
    expected = {"id": JOB, "status": "running", "attempt": 2}

    def run(command, **kwargs):
        assert shlex.split(command[-1])[-3:] == ["status", remote.DEFAULT_QUEUE, JOB]
        assert kwargs["timeout"] == remote.STATUS_TIMEOUT_S
        kwargs["stdout"].write(json.dumps(expected).encode())
        return types.SimpleNamespace(returncode=0)

    monkeypatch.setattr(remote.subprocess, "run", run)
    assert remote.status("compute", JOB) == expected


def test_submit_refuses_a_different_bundle_acknowledgement(tmp_path, monkeypatch, bundle_api):
    bundle = tmp_path / "bundle.tar.gz"
    bundle.write_bytes(b"test")

    def run(command, **kwargs):
        kwargs["stdout"].write(json.dumps({"id": JOB, "status": "queued", "bundle_sha256": "b" * 64}).encode())
        return types.SimpleNamespace(returncode=0)

    monkeypatch.setattr(remote.subprocess, "run", run)
    with pytest.raises(remote.RemoteError, match="different bundle"):
        remote.submit("compute", bundle)


def test_collect_verifies_complete_temporary_archive_before_import(tmp_path, monkeypatch, bundle_api):
    destination = tmp_path / "results"
    imported = []

    def run(command, **kwargs):
        assert shlex.split(command[-1])[-2:] == [remote.DEFAULT_QUEUE, JOB]
        assert "export" in shlex.split(command[-1])
        assert not destination.exists()
        kwargs["stdout"].write(b"complete verified archive")
        return types.SimpleNamespace(returncode=0)

    def import_results(archive, target, expected_job_id):
        assert expected_job_id == JOB and target == destination
        assert archive.suffix == ".part"
        assert archive.parent == destination.parent
        assert archive.read_bytes() == b"complete verified archive"
        assert not destination.exists()
        destination.mkdir()
        (destination / "result.json").write_text("{}")
        imported.append(archive)
        return {"id": JOB, "status": "succeeded"}

    bundle_api.import_results = import_results
    monkeypatch.setattr(remote.subprocess, "run", run)
    assert remote.collect("compute", JOB, destination)["status"] == "succeeded"
    assert (destination / "result.json").exists()
    assert imported and not imported[0].exists()


@pytest.mark.parametrize("failure", ["ssh", "timeout", "verify"])
def test_failed_collection_removes_partial_archive_and_never_imports_failed_transfer(tmp_path, monkeypatch, bundle_api, failure):
    destination = tmp_path / "result"
    imports = []

    def run(command, **kwargs):
        kwargs["stdout"].write(b"partial or corrupted result")
        if failure == "timeout":
            raise subprocess.TimeoutExpired(command, kwargs["timeout"])
        if failure == "ssh":
            kwargs["stderr"].write(b"connection lost")
            return types.SimpleNamespace(returncode=255)
        return types.SimpleNamespace(returncode=0)

    def import_results(*args, **kwargs):
        imports.append(args)
        raise ValueError("result hash mismatch")

    bundle_api.import_results = import_results
    monkeypatch.setattr(remote.subprocess, "run", run)
    with pytest.raises((remote.RemoteError, ValueError)):
        remote.collect("compute", JOB, destination)
    assert not destination.exists()
    assert list(tmp_path.iterdir()) == []
    assert bool(imports) == (failure == "verify")


def test_collect_does_not_replace_existing_results(tmp_path, monkeypatch, bundle_api):
    destination = tmp_path / "result"
    destination.mkdir()
    kept = destination / "result.json"
    kept.write_text("keep this result")
    monkeypatch.setattr(remote.subprocess, "run", lambda *args, **kwargs: pytest.fail("SSH must not run"))
    with pytest.raises(FileExistsError):
        remote.collect("compute", JOB, destination)
    assert kept.read_text() == "keep this result"
