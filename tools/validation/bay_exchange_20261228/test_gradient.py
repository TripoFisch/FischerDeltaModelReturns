"""Cross-check time offsets, archived controls and storage transfer."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent


@pytest.mark.parametrize("program", ["exchange", "gradient", "sources", "storage"])
def test_replay(program):
    subprocess.run(
        [sys.executable, "-B", HERE / (program + ".py"), "--check"],
        cwd=HERE,
        check=True,
    )


def test_lag_does_not_wrap_or_fill(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    from gradient import compare

    a = np.arange(100, dtype=float)
    b = a + 2
    b[25] = np.nan
    row = compare(a + 1, a + 4, a, b, 30.0, 40.0, 6)
    assert row["count"] == 75
    assert row["hol"]["bias"] == 1 and row["bacon"]["bias"] == 2
    assert row["change"]["bias"] == 1 and row["larger"] == "tie"
    assert row["observed"] == 26
    assert not compare(a, a, a, np.full_like(a, np.nan), 0, 0, 0)["support"]


def test_unassigned_inflow_is_separate(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    from sources import contribution

    ports = np.array([[[0.0, 0, 5, 70, 0, 0], [3.0, 30, 0, 0, 3, 30]]])
    total = np.array([[5.0, 70, 5, 70]])
    donors, net = contribution(ports, total, [117, 121], 117, 12)
    np.testing.assert_array_equal(donors["other"], [2.0, 40])
    assert net["excess"] == 10
    ports[0, 1, 5] = 80
    with pytest.raises(AssertionError):
        contribution(ports, total, [117, 121], 117, 12)
