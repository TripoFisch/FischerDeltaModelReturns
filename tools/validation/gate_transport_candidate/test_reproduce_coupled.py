"""Download-only audit refuses unsafe support and altered evidence."""
import hashlib
import importlib.util
import io
from pathlib import Path
import tarfile

import pytest

SPEC = importlib.util.spec_from_file_location("download_coupled", Path(__file__).with_name("reproduce_coupled.py"))
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def archive(path, names):
    with tarfile.open(path, "w:gz") as tf:
        for name in names:
            info = tarfile.TarInfo(name)
            info.size = 2
            tf.addfile(info, io.BytesIO(b"ok"))


def test_archive_member_hash_and_complete_support(tmp_path):
    path = tmp_path / "raw.tar.gz"
    archive(path, ["results/one.txt"])
    expected = {"results/one.txt": {"sha256": hashlib.sha256(b"ok").hexdigest(), "bytes": 2}}
    assert R.checked_extract(path, tmp_path / "good", expected) == 1
    expected["results/one.txt"]["sha256"] = "wrong"
    with pytest.raises(ValueError, match="hash mismatch"):
        R.checked_extract(path, tmp_path / "bad", expected)


@pytest.mark.parametrize("name", ["../escape", "/absolute", "C:/absolute", "back\\slash"])
def test_unsafe_archive_paths_refused(tmp_path, name):
    path = tmp_path / "raw.tar.gz"
    archive(path, [name])
    with pytest.raises(ValueError, match="unsafe"):
        R.checked_extract(path, tmp_path / "target", {})


def test_duplicate_and_missing_support_refused(tmp_path):
    path = tmp_path / "raw.tar.gz"
    archive(path, ["one", "one"])
    expected = {"one": {"sha256": hashlib.sha256(b"ok").hexdigest()}}
    with pytest.raises(ValueError, match="duplicate"):
        R.checked_extract(path, tmp_path / "target", expected)
    archive(path, [])
    with pytest.raises(ValueError, match="missing"):
        R.checked_extract(path, tmp_path / "empty", expected)


def test_report_support_finite_values_and_integer_counts_remain_strict():
    assert R.compare_values({"n": 7, "x": 1.}, {"n": 7, "x": 1.})["values"] == 3
    for actual in ({"n": 7., "x": 1.}, {"n": 7, "x": float("nan")}, {"n": 7}):
        with pytest.raises(ValueError):
            R.compare_values(actual, {"n": 7, "x": 1.})
