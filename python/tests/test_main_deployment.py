"""Deployment rejects off-main identities and changed source before live writes."""
import hashlib
import importlib.util
import io
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


guard = load("main_guard_tests", "runner/require_main.py")
deploy = load("notebook_deploy_tests", "runner/web/deploy_notebook.py")
COMMIT, MAIN = "1" * 40, "2" * 40


def source_blob(name="tracked.txt", data=b"committed\n", mode="100644"):
    return {"path": name, "mode": mode, "type": "blob", "sha": guard.blob_sha(data)}


def metadata(blobs=None, comparison=None, truncated=False):
    calls = []

    def fetch(endpoint):
        calls.append(endpoint)
        if endpoint == "/git/ref/heads/main":
            return {"ref": "refs/heads/main", "object": {"sha": MAIN, "type": "commit"}}
        if endpoint == f"/compare/{COMMIT}...{MAIN}?per_page=1":
            return comparison or {"status": "ahead", "base_commit": {"sha": COMMIT},
                                  "merge_base_commit": {"sha": COMMIT}}
        assert endpoint == f"/git/trees/{COMMIT}?recursive=1"
        return {"truncated": truncated, "tree": blobs if blobs is not None else [source_blob()]}
    return fetch, calls


def test_main_is_pinned_and_requests_are_bounded():
    fetch, calls = metadata()
    blobs, receipt = guard.release_tree(COMMIT, fetch)
    assert list(blobs) == ["tracked.txt"]
    assert receipt["source_commit"] == COMMIT and receipt["verified_main"] == MAIN
    assert calls == ["/git/ref/heads/main", f"/compare/{COMMIT}...{MAIN}?per_page=1",
                     f"/git/trees/{COMMIT}?recursive=1"]


@pytest.mark.parametrize("candidate", [None, "main", "1" * 7, "A" * 40, "../main"])
def test_explicit_exact_sha_required(candidate):
    with pytest.raises(ValueError, match="explicit full"):
        guard.release_tree(candidate, lambda _: pytest.fail("must not request an invalid ref"))


@pytest.mark.parametrize("status,base", [("diverged", "3" * 40), ("behind", "3" * 40), ("ahead", "3" * 40)])
def test_off_main_or_patch_equivalent_commit_is_rejected(status, base):
    fetch, calls = metadata(comparison={"status": status, "base_commit": {"sha": COMMIT},
                                       "merge_base_commit": {"sha": base}})
    with pytest.raises(ValueError, match="not an exact ancestor"):
        guard.release_tree(COMMIT, fetch)
    assert len(calls) == 2


def test_incomplete_tree_is_rejected():
    fetch, _ = metadata(truncated=True)
    with pytest.raises(ValueError, match="complete"):
        guard.release_tree(COMMIT, fetch)


@pytest.mark.parametrize("name", ["../outside", "/absolute", "a/../outside", "a\\outside", "C:outside"])
def test_unsafe_tracked_paths_are_rejected(name):
    fetch, _ = metadata([source_blob(name)])
    with pytest.raises(ValueError, match="Unsafe path"):
        guard.release_tree(COMMIT, fetch)


def test_archive_bytes_verified_without_git_and_build_outputs_allowed(tmp_path):
    (tmp_path / "tracked.txt").write_bytes(b"committed\n")
    (tmp_path / "ui/dist").mkdir(parents=True)
    (tmp_path / "ui/dist/generated.js").write_text("generated")
    fetch, _ = metadata()
    receipt = guard.verify_source(tmp_path, COMMIT, fetch)
    assert receipt["checked_files"] == 1 and receipt["checked_bytes"] == 10
    (tmp_path / "tracked.txt").write_bytes(b"changed\n")
    with pytest.raises(ValueError, match="differs from the main commit"):
        guard.verify_source(tmp_path, COMMIT, fetch)


@pytest.mark.parametrize("name", ["ui/public/injected.js", "ui/public/__pycache__/extra.js",
                                 "python/fdmr_runner/extra.py", "runner/extra.sh"])
def test_extra_deployable_source_is_rejected(tmp_path, name):
    (tmp_path / "tracked.txt").write_bytes(b"committed\n")
    path = tmp_path / name
    path.parent.mkdir(parents=True)
    path.write_bytes(b"uncommitted source")
    fetch, _ = metadata()
    with pytest.raises(ValueError, match="Untracked source file"):
        guard.verify_source(tmp_path, COMMIT, fetch)


@pytest.mark.parametrize("change", ["modify", "add", "remove", "wrong-commit"])
def test_viewer_manifest_binds_all_artifact_bytes(tmp_path, change):
    (tmp_path / "index.html").write_text("viewer")
    (tmp_path / "asset.js").write_text("compiled")
    guard.write_viewer_manifest(tmp_path, {"source_commit": COMMIT, "verified_main": MAIN})
    assert len(guard.verify_viewer_manifest(tmp_path, COMMIT)) == 64
    if change == "modify":
        (tmp_path / "asset.js").write_text("tampered")
    elif change == "add":
        (tmp_path / "extra.js").write_text("injected")
    elif change == "remove":
        (tmp_path / "asset.js").unlink()
    with pytest.raises(ValueError, match="artifact bytes"):
        guard.verify_viewer_manifest(tmp_path, MAIN if change == "wrong-commit" else COMMIT)


def test_missing_source_and_old_deployed_marker_do_not_prove_identity(tmp_path):
    (tmp_path / ".deployed").write_text(COMMIT)
    fetch, _ = metadata()
    with pytest.raises(ValueError, match="Missing or substituted"):
        guard.verify_source(tmp_path, COMMIT, fetch)


def test_network_failure_does_not_fall_back_to_deployed_marker(tmp_path):
    (tmp_path / ".deployed").write_text(COMMIT)

    def unavailable(_):
        raise OSError("public GitHub unavailable")

    with pytest.raises(OSError, match="unavailable"):
        guard.verify_source(tmp_path, COMMIT, unavailable)


def test_notebook_bound_to_exact_committed_manifest():
    data = b'{"files": {}}\n'
    fetch, _ = metadata([source_blob("ui/public/lab-notebook/manifest.json", data)])
    receipt = guard.verify_notebook(COMMIT, data, fetch)
    assert receipt["manifest_sha256"] == hashlib.sha256(data).hexdigest()
    with pytest.raises(ValueError, match="not the exact tracked blob"):
        guard.verify_notebook(COMMIT, data + b" ", fetch)


def test_notebook_app_is_disabled_before_reads_or_writes(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, "verify_notebook", lambda *_: pytest.fail("disabled app must not make requests"))
    monkeypatch.setattr(Path, "mkdir", lambda *_a, **_kw: pytest.fail("disabled app must not write"))
    with pytest.raises(ValueError, match="Notebook-only app publication is disabled"):
        deploy.app(tmp_path / "absent.tar", "unused", "stamp", COMMIT)


def test_notebook_edge_refusal_precedes_directory_creation(monkeypatch):
    data = b"{}"
    monkeypatch.setattr(deploy.urllib.request, "urlopen", lambda *_a, **_kw: io.BytesIO(data))

    def refuse(*_):
        raise ValueError("not on main")

    monkeypatch.setattr(deploy, "verify_notebook", refuse)
    monkeypatch.setattr(Path, "mkdir", lambda *_a, **_kw: pytest.fail("wrote before identity gate"))
    with pytest.raises(ValueError, match="not on main"):
        deploy.edge("stamp", hashlib.sha256(data).hexdigest(), COMMIT, content_only=True)


@pytest.mark.parametrize("oversize", [False, True])
def test_notebook_response_limit_bounds_the_read_and_accepts_exact_limit(oversize):
    class Response(io.BytesIO):
        def read(self, count=-1):
            assert count == 33, "must not request an unbounded body"
            return super().read(count)

    response = Response(b"x" * (33 if oversize else 32))
    if oversize:
        with pytest.raises(ValueError, match="exceeds 32 bytes"):
            deploy.read_bounded(response, 32)
    else:
        assert deploy.read_bounded(response, 32) == b"x" * 32


def test_oversized_notebook_manifest_is_rejected_before_identity_or_live_writes(monkeypatch):
    monkeypatch.setattr(deploy, "MAX_MANIFEST_BYTES", 32)
    monkeypatch.setattr(deploy.urllib.request, "urlopen", lambda *_a, **_kw: io.BytesIO(b"x" * 33))
    monkeypatch.setattr(deploy, "verify_notebook", lambda *_: pytest.fail("oversized manifest must be rejected first"))
    monkeypatch.setattr(Path, "mkdir", lambda *_a, **_kw: pytest.fail("must not write an oversized manifest"))
    with pytest.raises(ValueError, match="exceeds 32 bytes"):
        deploy.edge("stamp", "unused", COMMIT, content_only=True)


@pytest.mark.skipif(sys.platform != "linux", reason="production lock uses Linux /proc descriptor identity")
@pytest.mark.parametrize("case", ["same", "other", "none"])
def test_update_inherited_lock_reaches_guard_without_releasing_parent(tmp_path, case):
    import os

    data = tmp_path / "data"
    data.mkdir()
    fake_python = tmp_path / "fake-python"
    fake_python.write_text("#!/bin/sh\nexit 7\n")
    fake_python.chmod(0o755)
    lock = data / ".cycle.lock"
    held = lock if case == "same" else tmp_path / "other.lock"
    prefix = 'exec 9>"$HELD"; flock -n 9; ' if case != "none" else ""
    check = 'if flock -n "$HELD" true; then exit 91; fi; ' if case != "none" else ""
    command = prefix + 'sh "$UPDATE"; status=$?; [ "$status" = 7 ] || exit 90; ' + check
    result = subprocess.run(["sh", "-c", command], timeout=3, capture_output=True, text=True,
        env={**os.environ, "FDMR_ROOT": str(tmp_path), "FDMR_DATA": str(data),
             "FDMR_PYTHON": str(fake_python), "FDMR_DEPLOY_COMMIT": COMMIT,
             "HELD": str(held), "UPDATE": str(ROOT / "runner/update.sh")})
    assert result.returncode == 0, result.stderr
