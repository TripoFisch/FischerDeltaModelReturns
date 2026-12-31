import pytest
from salt_tail import classify, describe


def test_runs():
    assert classify([0, 1, 2, 3, 4], [1, 1, 1, -1, 0], 1) == ["sustained"] * 3 + [
        "short_or_edge",
        "inside",
    ]
    assert classify([0, 1, 2], [0, -1, 0], 1)[1] == "isolated"
    assert classify([0, 1, 6], [0, -1, 0], 3)[1] == "short_or_edge"
    assert classify([0, 1, 6], [1, 1, 1], 3) == ["short_or_edge"] * 3
    with pytest.raises(ValueError):
        classify([1, 1], [1, -1], 1)


def test_one_reading():
    rows = [(0, 1, 1, 0, 3, 2, "isolated"), (1, 1, 0, 1, 6, 1, "sustained")]
    x = describe(rows, "d01", "TEST", 3, "low", "reading", {0: 2, 1: 1})
    assert x["mass"] == 1.5 and x["controls_agree"] == pytest.approx(1 / 3)
    assert x["sustained"] == pytest.approx(2 / 3)
