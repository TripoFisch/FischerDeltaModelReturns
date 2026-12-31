import pytest
from first_support import aggregate, unique


def row(slot, count):
    return {"study": "current", "key": "station", "pairs": count, "slot": slot}


def test_same_clock():
    x = row("0715", 0)
    with pytest.raises(ValueError):
        aggregate([x])
    with pytest.raises(ValueError):
        aggregate([x, x, row("1215", 2)])
    assert aggregate([x, row("1215", 2)])[0]["increased"] == 1
    assert aggregate([row("0715", 3), row("1215", 0)])[0]["decreased"] == 1


def test_reject_repeated_capture(tmp_path):
    with pytest.raises(ValueError):
        unique(tmp_path, "sample-*")
    p = tmp_path / "sample-a"
    p.touch()
    assert unique(tmp_path, "sample-*") == p
    (tmp_path / "sample-b").touch()
    with pytest.raises(ValueError):
        unique(tmp_path, "sample-*")
