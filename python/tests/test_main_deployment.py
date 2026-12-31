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
        return {"sha": COMMIT, "truncated": truncated, "tree": blobs if blobs is not None else [source_blob()]}
    return fetch, calls


def test_main_is_pinned_and_requests_are_bounded():
    fetch, calls = metadata()
    blobs, receipt = guard.release_tree(COMMIT, fetch)
    assert list(blobs) == ["tracked.txt"]
    assert receipt["source_commit"] == COMMIT and receipt["verified_main"] == MAIN
    assert calls == ["/git/ref/heads/main", f"/compare/{COMMIT}...{MAIN}?per_page=1",
                     f"/git/trees/{COMMIT}?recursive=1"]


def boundary_response(limit, extra):
    # Exercise the real read limits without allocating a large body per endpoint.
    class Body(bytes):
        def __len__(self):
            return limit + extra

    class Response(io.BytesIO):
        def read(self, count=-1):
            assert count == limit + 1
            return Body(super().read(count))

    return Response(b'{"ok": true}')


@pytest.mark.parametrize("endpoint,limit", [
    (f"/git/trees/{COMMIT}?recursive=1", 48 * 1024 * 1024),
    ("/git/ref/heads/main", 16_000_000),
    (f"/compare/{COMMIT}...{MAIN}?per_page=1", 16_000_000),
    (f"/git/trees/{COMMIT}", 16_000_000),
    ("/git/trees/main?recursive=1", 16_000_000),
    (f"/git/trees/{COMMIT[:7]}?recursive=1", 16_000_000),
    (f"/git/trees/{COMMIT}?recursive=1&extra=1", 16_000_000),
])
def test_github_response_bound_is_specific_to_the_pinned_recursive_tree(monkeypatch, endpoint, limit):
    monkeypatch.setattr(guard, "github_token", lambda: None)
    replies = iter([boundary_response(limit, 0), boundary_response(limit, 1)])
    monkeypatch.setattr(guard.urllib.request, "urlopen", lambda *_a, **_kw: next(replies))
    assert guard.get_json(endpoint) == {"ok": True}
    with pytest.raises(ValueError, match="bounded response size"):
        guard.get_json(endpoint)


def test_optional_github_token_sets_bearer_header_without_bypass(tmp_path, monkeypatch):
    seen_headers = []

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def fake_urlopen(req, timeout=20):
        seen_headers.append(dict(req.header_items()))
        return FakeResp(b'{"ok": true}')

    monkeypatch.delenv("FDMR_GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setattr(guard.Path, "home", staticmethod(lambda: tmp_path))
    monkeypatch.setattr(guard.urllib.request, "urlopen", fake_urlopen)

    assert guard.get_json("/git/ref/heads/main") == {"ok": True}
    assert "Authorization" not in seen_headers[-1]

    tok_file = tmp_path / ".config/fdmr/github-token"
    tok_file.parent.mkdir(parents=True)
    tok_file.write_text("file-token-placeholder\n", encoding="utf-8")
    assert guard.get_json("/git/ref/heads/main") == {"ok": True}
    assert seen_headers[-1].get("Authorization") == "Bearer file-token-placeholder"

    monkeypatch.setenv("FDMR_GITHUB_TOKEN", "env-token-placeholder")
    assert guard.get_json("/git/ref/heads/main") == {"ok": True}
    assert seen_headers[-1].get("Authorization") == "Bearer env-token-placeholder"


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


@pytest.mark.parametrize("truncated", [None, 0, 1])
def test_incomplete_tree_is_rejected(truncated):
    fetch, calls = metadata(truncated=truncated)
    with pytest.raises(ValueError, match="complete"):
        guard.release_tree(COMMIT, fetch)
    assert len(calls) == 3


def test_truncated_listing_is_discarded_and_each_subtree_is_pinned(monkeypatch):
    original, calls = metadata(truncated=True)
    branch = "a" * 40
    leaf = "b" * 40

    def directory(name, sha):
        return {"type": "tree", "mode": "040000", "path": name, "sha": sha}

    listing = {
        f"/git/trees/{COMMIT}": {"sha": COMMIT, "truncated": False,
                                "tree": [source_blob("root"), directory("ui", branch)]},
        f"/git/trees/{branch}?recursive=1": {"sha": branch, "truncated": True, "tree": [source_blob("bad")]},
        f"/git/trees/{branch}": {"sha": branch, "truncated": False, "tree": [directory("public", leaf)]},
        f"/git/trees/{leaf}?recursive=1": {"sha": leaf, "truncated": False, "tree": [source_blob("a/b.md")]},
    }

    def fetch(path):
        if path in listing:
            calls.append(path)
            return listing[path]
        return original(path)

    blobs, _ = guard.release_tree(COMMIT, fetch)
    assert set(blobs) == {"root", "ui/public/a/b.md"}
    assert len(calls) == 7
    with monkeypatch.context() as patch:
        patch.setattr(guard, "MAX_TREE_REQUESTS", 4)
        with pytest.raises(ValueError, match="request budget"):
            guard.release_tree(COMMIT, fetch)
        patch.setattr(guard, "MAX_TREE_REQUESTS", 5)
        patch.setattr(guard, "MAX_TREE_ENTRIES", 3)
        with pytest.raises(ValueError, match="entry budget"):
            guard.release_tree(COMMIT, fetch)
    listing[f"/git/trees/{leaf}?recursive=1"]["sha"] = COMMIT
    with pytest.raises(ValueError, match="identity"):
        guard.release_tree(COMMIT, fetch)
    listing[f"/git/trees/{branch}"]["truncated"] = True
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


@pytest.mark.parametrize("limit,expected", [
    (deploy.MAX_MANIFEST_BYTES, 32 * 1024 * 1024),
    (deploy.MAX_ASSET_BYTES, 8_000_000),
])
def test_notebook_manifest_and_asset_boundaries(limit, expected):
    assert len(deploy.read_bounded(boundary_response(expected, 0), limit)) == expected
    with pytest.raises(ValueError, match=f"exceeds {expected} bytes"):
        deploy.read_bounded(boundary_response(expected, 1), limit)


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



def test_verified_reusable_file_checks_sha256_and_hardlinks(tmp_path):
    import os

    prev = tmp_path / 'releases/20261208T000000Z'
    (prev / 'evidence/abcd').mkdir(parents=True)
    good_bytes = b'immutable verified science payload\n'
    good_sha = hashlib.sha256(good_bytes).hexdigest()
    src = prev / 'evidence/abcd/summary.json'
    src.write_bytes(good_bytes)
    bad = prev / 'index.html'
    bad.write_bytes(b'tampered bytes')

    hit = deploy.verified_reusable_file(prev, 'evidence/abcd/summary.json', good_sha)
    assert hit == (src, len(good_bytes))
    assert deploy.verified_reusable_file(prev, 'index.html', good_sha) is None
    with pytest.raises(ValueError, match='Unsafe manifest path'):
        deploy.verified_reusable_file(prev, '../outside.txt', good_sha)

    dst = tmp_path / 'linked.json'
    os.link(hit[0], dst)
    assert os.stat(dst).st_ino == os.stat(src).st_ino


@pytest.mark.skipif(sys.platform != 'linux', reason='production edge uses POSIX symlinks for atomic current switch')
def test_notebook_hardlink_reuses_verified_assets_and_rejects_corrupt_or_symlink(tmp_path, monkeypatch):
    import json
    import os

    nb_root = tmp_path / 'notebook'
    prev = nb_root / 'releases/20261208T000000Z'
    (prev / 'evidence/abcd').mkdir(parents=True)
    good_bytes = b'immutable verified science payload\n'
    good_sha = hashlib.sha256(good_bytes).hexdigest()
    (prev / 'evidence/abcd/summary.json').write_bytes(good_bytes)
    (prev / 'index.html').write_bytes(b'corrupted old index')
    idx_bytes = b'<html>Lab notebook</html>\n'
    idx_sha = hashlib.sha256(idx_bytes).hexdigest()
    cur = nb_root / 'current'
    cur.symlink_to('releases/20261208T000000Z')

    manifest_obj = {
        'files': {
            'index.html': idx_sha,
            'evidence/abcd/summary.json': good_sha,
        }
    }
    manifest_bytes = (json.dumps(manifest_obj) + '\n').encode()
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()

    caddy = tmp_path / 'Caddyfile'
    caddy.write_text(deploy.ROUTE)
    orig_path = deploy.Path

    def patched_path(arg):
        if arg == '/etc/caddy/Caddyfile':
            return caddy
        return orig_path(arg)

    class Resp(io.BytesIO):
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    def fake_urlopen(req, timeout=30):
        url = req.full_url if hasattr(req, 'full_url') else req
        if url.endswith('manifest.json'):
            return Resp(manifest_bytes)
        if url.endswith('index.html'):
            return Resp(idx_bytes)
        pytest.fail(f'should have reused verified hardlink instead of fetching {url}')

    monkeypatch.setattr(deploy, 'Path', patched_path)
    monkeypatch.setattr(deploy, 'MIN_FREE_BYTES', 1024)
    monkeypatch.setattr(deploy.urllib.request, 'urlopen', fake_urlopen)
    monkeypatch.setattr(deploy, 'verify_notebook', lambda *_a: {'source_commit': COMMIT})

    deploy.edge('20261209T010000Z', manifest_sha, COMMIT, content_only=True, notebook_root=nb_root)
    new_rel = nb_root / 'releases/20261209T010000Z'
    assert os.stat(new_rel / 'evidence/abcd/summary.json').st_ino == os.stat(prev / 'evidence/abcd/summary.json').st_ino
    assert (new_rel / 'index.html').read_bytes() == idx_bytes
    receipt = json.loads((nb_root / '20261209T010000Z.receipt.json').read_text())
    assert receipt['storage']['reused_files'] == 1
    assert receipt['storage']['copied_files'] == 1


@pytest.mark.skipif(sys.platform != 'linux', reason='production edge uses POSIX symlinks for atomic current switch')
def test_notebook_interrupted_or_low_space_cleans_staging_and_preserves_current(tmp_path, monkeypatch):
    import json
    from collections import namedtuple

    nb_root = tmp_path / 'notebook'
    prev = nb_root / 'releases/20261208T000000Z'
    prev.mkdir(parents=True)
    (prev / 'index.html').write_bytes(b'ok')
    cur = nb_root / 'current'
    cur.symlink_to('releases/20261208T000000Z')

    idx_bytes = b'<html>new</html>'
    manifest_bytes = json.dumps({'files': {'index.html': hashlib.sha256(idx_bytes).hexdigest()}}).encode()
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()

    class Resp(io.BytesIO):
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    Usage = namedtuple('Usage', ['total', 'used', 'free'])
    calls = {'n': 0}

    def low_midway(_p):
        calls['n'] += 1
        return Usage(10_000, 1_000, 5_000 if calls['n'] == 1 else 100)

    monkeypatch.setattr(deploy, 'MIN_FREE_BYTES', 1024)
    monkeypatch.setattr(deploy.shutil, 'disk_usage', low_midway)
    monkeypatch.setattr(deploy, 'verify_notebook', lambda *_a: {'source_commit': COMMIT})
    monkeypatch.setattr(
        deploy.urllib.request,
        'urlopen',
        lambda req, timeout=30: Resp(manifest_bytes if str(getattr(req, 'full_url', req)).endswith('manifest.json') else idx_bytes),
    )

    with pytest.raises(ValueError, match='Insufficient edge disk space'):
        deploy.edge('20261209T020000Z', manifest_sha, COMMIT, content_only=True, notebook_root=nb_root)
    assert not (nb_root / 'releases/20261209T020000Z').exists()
    assert cur.resolve() == prev.resolve()


@pytest.mark.parametrize("size", [0, 1, 2**20 - 1, 2**20, 2**20 + 1, 2**21 + 33])
def test_main_blob_stream_matches_git_and_rejects_changed_tail(tmp_path, size):
    """The last byte and the Git length prefix count at every read boundary."""
    name = "some/nested/evidence.bin"
    path = tmp_path / name
    path.parent.mkdir(parents=True)
    data = b"z" * size
    path.write_bytes(data)
    fetch, _ = metadata([source_blob(name, data)])
    receipt = guard.verify_source(tmp_path, COMMIT, fetch)
    assert receipt["checked_bytes"] == size
    path.write_bytes(data[:-1] + b"x")
    with pytest.raises(ValueError, match="differs from the main commit"):
        guard.verify_source(tmp_path, COMMIT, fetch)


@pytest.mark.skipif(sys.platform == "win32", reason="requires POSIX symlinks and executable bit")
def test_source_rejects_parent_links_and_mode_changes(tmp_path):
    root = tmp_path / "staging"
    root.mkdir()
    actual = tmp_path / "other"
    actual.mkdir()
    (actual / "tracked.py").write_bytes(b"committed\n")
    parent = root / "first/second"
    parent.parent.mkdir()
    parent.symlink_to(actual, target_is_directory=True)
    fetch, _ = metadata([source_blob("first/second/tracked.py")])
    with pytest.raises(ValueError, match="Symlinked source directory"):
        guard.verify_source(root, COMMIT, fetch)
    parent.unlink()
    parent.mkdir()
    target = parent / "tracked.py"
    target.symlink_to(actual / "tracked.py")
    with pytest.raises(ValueError, match="substituted tracked"):
        guard.verify_source(root, COMMIT, fetch)
    target.unlink()
    target.write_bytes(b"committed\n")
    target.chmod(0o755)
    with pytest.raises(ValueError, match="executable mode"):
        guard.verify_source(root, COMMIT, fetch)
    fetch, _ = metadata([source_blob("first/second/tracked.py", mode="100755")])
    assert guard.verify_source(root, COMMIT, fetch)["checked_files"] == 1


@pytest.mark.skipif(sys.platform != "linux", reason="production uses GNU cp and POSIX links")
@pytest.mark.parametrize("case", ["fresh", "standalone", "source", "modified", "copy", "live", "first-failure"])
def test_deploy_checks_artifacts_before_switch_and_rolls_back(tmp_path, monkeypatch, case):
    module = load("activation_test", "runner/web/activate_viewer.py")
    root = tmp_path / "root"
    dist = root / "ui/dist"
    app = tmp_path / "app"
    old = app / "20261201T000000Z"
    current = app / "current"
    dist.mkdir(parents=True)
    (dist / "index.html").write_bytes(b"new")
    app.mkdir()
    if case != "first-failure":
        old.mkdir()
        (old / "index.html").write_bytes(b"old")
        guard.write_viewer_manifest(old, {"source_commit": MAIN})
        current.symlink_to(old.name)
    if case in ("standalone", "modified"):
        guard.write_viewer_manifest(dist, {"source_commit": COMMIT})
        if case == "modified":
            (dist / "index.html").write_bytes(b"changed")

    checks = []

    def verify_source(path, commit):
        checks.append((path, commit))
        if case == "source":
            raise ValueError("source changed")
        return {"source_commit": commit}

    def verify_artifact(path, commit):
        if path == current and case in ("live", "first-failure"):
            (path / "index.html").write_bytes(b"damaged")
        if case == "copy" and path.parent == app and path != current:
            assert current.resolve() == old
            (path / "index.html").write_bytes(b"damaged")
        return guard.verify_viewer_manifest(path, commit)

    monkeypatch.setattr(module.guard, "verify_source", verify_source)
    monkeypatch.setattr(module.guard, "verify_viewer_manifest", verify_artifact)
    built = case not in ("standalone", "modified")
    if case in ("fresh", "standalone"):
        module.activate(root, app, COMMIT, built=built)
        assert not old.exists() and (current / "index.html").read_bytes() == b"new"
        guard.verify_viewer_manifest(current, COMMIT)
    else:
        with pytest.raises(ValueError):
            module.activate(root, app, COMMIT, built=built)
        if case == "first-failure":
            assert not list(app.iterdir())
        else:
            assert set(app.iterdir()) == {old, current}
            assert current.resolve() == old and (current / "index.html").read_bytes() == b"old"
    assert checks == [(root, COMMIT)]
