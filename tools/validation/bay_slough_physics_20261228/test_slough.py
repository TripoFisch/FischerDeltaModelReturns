"""Regression tests for the independent hydraulic, tracer and sensing checks."""

from hashlib import sha256

import numpy as np

from cache_hypothesis import _paths, volume
from depth_score import linear
from gauge_stress import interval
from pocket import mix
from ramp import effective_storage
from resistance_hypothesis import area_at, friction_table
from score_slough import CASES, HERE, PREVIOUS, RESISTANCE, STORAGE, read
from slough_exchange import split


def test_section():
    s = ([0, 2, 3], [10, 14, 14], [10, 16, 18])
    out = friction_table(s, 0.025, np.array([0, 0.001, 0.002]))
    np.testing.assert_allclose(area_at(out, [0, 1, 3]), [0, 11, 38])
    assert np.all(np.asarray(out[2])[1:] > np.asarray(s[2])[1:])
    assert out[:2] == s[:2]


def test_sill():
    z = np.array([[-2.0, 3.0, -1.0], [np.inf, 1.0, -0.5], [np.inf, np.inf, -1.0]])
    assert _paths(z, [(0, 0)], False)[2, 2] == 3.0
    assert np.isinf(_paths(z, [(0, 0)], True)[2, 2])


def test_prism():
    z = np.array([-2.0, 0.0, 0.5, 1.0, 2.0])
    a = np.array([1.0, 10.0, 20.0, 30.0, 40.0])
    x, y, _ = effective_storage(z, a, 1.0, 31.0, -5.0)
    np.testing.assert_allclose(volume(x, y, 1.0), 31.0)
    np.testing.assert_allclose(
        volume(x, y, 2.0) - volume(x, y, 0.5), volume(z, a, 2.0) - volume(z, a, 0.5)
    )


def test_mixing():
    for rate in (0, 1, 1000):
        a, b = mix(2, 10, 40, 30, rate)
        assert 2 - 1e-13 <= a <= b <= 10 + 1.0e-13
        np.testing.assert_allclose(a * 40 + b * 30, 380.0, rtol=1e-12)


def test_linear():
    t = np.array([100.0, 0.0, 100.0])
    b = np.array([120.0, 5.0, 10.0])
    l, c = linear(t, b, 0)
    r, _ = linear(t, b, 1)
    np.testing.assert_allclose(l + r, t + b)
    assert c.tolist() == [False, True, True]
    assert np.all(l >= 0) and np.all(r >= 0)


def test_mask_and_tail():
    obs = np.zeros(101)
    obs[1] = np.nan
    x = np.ones_like(obs)
    x[-1] = 3
    d = split(obs, x)
    assert d["n"] == 100 and d["background"] == 108 and d["swings"] == 0


def test_impulse():
    x = np.full(80, 10.0)
    y = x + 1
    z = x + 0.5
    z[-1] = 22.0
    r = interval(y, z, x)
    assert r[0] > 0 and r[-1] < 0


def test_hydraulic_replay():
    for c in CASES:
        with np.load(PREVIOUS / (c + "-margin.npz")) as z:
            times = z["t"]
        for a in (*RESISTANCE, *STORAGE):
            f = c + "-" + a
            d = read(HERE / (f + ".json"))
            assert d["minimum"] >= 0 and d["residual"] < 1e-6
            assert d["water_continuity"] < 1.0e-6 and d["start_relative"] < 1.0e-6
            if a in STORAGE:
                assert d["minimum_above_anchor_m3"] > 0
            with np.load(HERE / (f + ".npz")) as p:
                assert p["y"].shape == (len(times), 43)
                assert np.isfinite(p["y"]).all()
                np.testing.assert_array_equal(p["t"], times)


def test_stores():
    for c in CASES:
        for a in ("remote", "near", "pulse"):
            d = read(HERE / (c + "-" + a + ".json"))
            assert d["step_residual"] < 1e-12 and d["minimum_mobile"] > 0
            assert d["minimum"] >= 0 and d["residual"] < 1e-6
            assert d["changed"]


def test_controls():
    for c in CASES:
        assert read(HERE / (c + "-partition.json"))["change"] < 1e-5
        assert read(HERE / (c + "-positions.json"))["change"] == 0.0
        assert read(HERE / (c + "-memory.json"))["lateral_residual"] < 1.0e-10
    d = read(HERE / "depth-summary.json")
    assert d["original"]["float"]["changes"] == d["original"]["fixed"]["changes"]
    assert d["agency"]["fixed"]["supported"] == 0


def test_comparisons():
    d = read(HERE / "qual-pairs.json")
    assert len(d["proof"]) == 53
    assert set(d["metrics"]) == {"oct03", "oct18", "nov02"}
    assert d["summary"]["whole"]["interior"]["prior"]["qual"] == [14, 21]
    for group in ("threemile", "liberty", "residence"):
        for item in read(HERE / (group + "-effects.json")).values():
            b = item["bands"]
            assert len(b) == 14 and b["whole-all"]["pairs"] == 233
            assert b["whole-held"]["pairs"] == 48 and b["whole-all"]["control"] == 96
            if not item["safe"] or not item["safe_q"]:
                assert not item["passed"]


def test_receipts():
    proof = read(HERE / "receipts.json")
    assert all(
        sha256((HERE / k).read_bytes()).hexdigest() == v
        for k, v in proof["files"].items()
    )
