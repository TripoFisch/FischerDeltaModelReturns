from collections import defaultdict
from types import SimpleNamespace

import numpy as np
import pytest

from traces import H, compare, eligible, splice


def test_no_leak_and_offset():
    control = np.full(336, 5.)
    raw = np.tile(np.array([15., 10., 20.]), (252, 1))
    raw[228:, 0] += 3.
    raw[228:, 1] += 1.
    raw[228:, 2] -= 20.
    tracks, stats = splice(control, 228, raw)
    for z in tracks.values():
        assert z[:228] == [5.]*228
        assert len(z) == 336 and z[252:] == [z[251]]*84
    assert tracks["shift_median"][-1] == 6
    assert tracks["shift_mean"][-1] == pytest.approx(14./3)
    assert tracks["rejoin"][-1] == 11
    assert len(stats["shifted"]["low"]) == 24
    with pytest.raises(ValueError):
        splice(control, 228, raw[:-1])


def test_support():
    raw = [(i, 2) for i in range(265)]
    times = tuple(range(-12*H, 253*H, H))
    f = SimpleNamespace(members=[0, 1], targets=times, flows={"A":raw})

    def status():
        return eligible({"A":[f]}, "A", 0, 228)
    data, _ = status()
    assert (data[0, 0], data[-1, 0]) == (13, 264)
    assert eligible({"A":[f, f]}, "A", 0, 228)[1] == "ambiguous"
    raw[-1] = (None, 2)
    assert status()[0] is None
    f.targets = times[:40]+times[41:]
    assert status()[1] == "missing time"
    f.targets = times[:-1]
    assert status()[1] == "too short"


def test_no_credit_beyond_agency_or_for_missing_gauge():
    raw = np.ones((252, 2))
    tracks, ens = splice(np.ones(336), 228, raw)
    row = dict(cohort="monthly", site="A", start=0, end=228, tracks=tracks, ensemble=ens,
               cnrfc=[1.]*228)
    groups, intervals = defaultdict(list), []
    obs = np.ones(336)
    obs[228] = np.nan
    obs[252:] = 5000
    compare(row, obs, groups, intervals)
    assert [r["inside"] for r in intervals] == [228, 23, 23]
    assert all(r["inside"] == r["pairs"] for r in intervals)
    assert ("monthly", "agency_late", "A", "deterministic") not in groups
    assert not np.any(groups["monthly", "agency_late", "A", "native_mean"][0])
