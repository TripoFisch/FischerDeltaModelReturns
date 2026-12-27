"""Release packaging and the runner's single-viewer retention rule."""
import importlib.util
import json
from pathlib import Path
import tomllib
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]


def test_project_version_agrees():
    def toml(path):
        return tomllib.loads((ROOT / path).read_text(encoding="utf-8"))

    expected = toml("Cargo.toml")["workspace"]["package"]["version"]
    for path in ("python/pyproject.toml", "crates/fdmr-py/pyproject.toml"):
        assert toml(path)["project"]["version"] == expected
    assert {item["version"] for item in toml("Cargo.lock")["package"]
            if item["name"].startswith("fdmr-")} == {expected}
    assert json.loads((ROOT / "ui/package.json").read_bytes())["version"] == expected
    lock = json.loads((ROOT / "ui/package-lock.json").read_bytes())
    assert lock["version"] == lock["packages"][""]["version"] == expected


def test_retire_only_previous_viewers(tmp_path):
    spec = importlib.util.spec_from_file_location("retire", ROOT / "runner/web/retire_viewers.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    app = tmp_path.resolve()
    old, live, unrelated, partial = [app / name for name in
                                     ("20261226T154210Z", "20261227T155413Z",
                                      "2026-observations", "20261225T154210Z")]
    for folder in (old, live, unrelated, partial):
        folder.mkdir()
        (folder / "index.html").write_text("viewer")
        if folder != partial:
            (folder / ".release.json").write_text(json.dumps(
                {"schema": 1, "files": {"index.html": "hash"}}))
    # Windows contributors may lack permission to create directory links.
    try:
        (app / "current").symlink_to(live.name, target_is_directory=True)
        (app / "20261223T055020Z").symlink_to(unrelated.name, target_is_directory=True)
    except OSError as error:
        if getattr(error, "winerror", None) != 1314:
            raise
        pytest.skip("Directory symlinks need Windows Developer Mode")
    with patch.object(module.shutil, "rmtree") as remove:
        with pytest.raises(ValueError):
            module.retire(app, old.name)
        remove.assert_not_called()
        module.retire(app, live.name)
        remove.assert_called_once_with(old)
