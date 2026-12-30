import numpy as np
import pytest
from arrival_cases import (
    BEYOND,
    END,
    HORIZON,
    Missing,
    close,
    controls,
    paired,
    prepare,
    routed,
    verify,
)


def case(scale=1.0, offset=0.0, lag=3600.0):
    q = np.arange(1, END + 1, dtype=float)
    route = {"target": "y", "dist_m": {"x": lag}}
    return route, {"x": q, "y": np.r_[1.0, q[:-1] * scale + offset]}


def test_future_cannot_leak():
    route, data = case()
    p = prepare("toy", route, data)
    a = controls(p)
    for v in data.values():
        v[BEYOND - 1 :] = 1.0e10
    b = controls(prepare("toy", route, data))
    for k in a:
        assert np.array_equal(a[k].forecast, b[k].forecast)
        assert a[k].balance == b[k].balance


def test_perfect_gain_and_ratio():
    for scale, offset, key in (
        (0.7, 0.0, "ratio"),
        (1.0, -5.0, "add"),
        (1.0, -5.0, "anchor"),
    ):
        r, d = case(scale, offset)
        p = prepare("toy", r, d)
        result = controls(p)[key]
        assert np.allclose(result.forecast, d["x"][p.cutoff] * scale + offset)
        assert result.balance["loss"] > 0


def test_pulse_time_and_queue():
    r, d = case(lag=3.5 * 3600.0)
    d["x"][:] = 0.0
    d["x"][BEYOND - 3] = 4.0
    y = controls(prepare("toy", r, d))["route"]
    assert y.forecast[:3].tolist() == [2.0, 2.0, 0.0]
    assert y.balance["error"] < 1.0e-12


def test_stale_skips_and_no_backfill():
    r, d = case()
    d["x"][166:168] = np.nan
    assert prepare("toy", r, d).u["x"][167] == d["x"][165]
    d["x"][164:168] = np.nan
    with pytest.raises(Missing):
        prepare("toy", r, d)


def test_unobserved_volume_and_short_history():
    r, d = case(lag=12.0 * 3600)
    d["x"][155:161] = np.nan
    with pytest.raises(Missing):
        routed(prepare("toy", r, d))
    r, d = case()
    d["y"][95:150] = np.nan
    p = prepare("toy", r, d)
    with pytest.raises(Missing):
        paired(p, routed(p))


def test_wrong_volume_detected():
    with pytest.raises(ValueError):
        close(np.zeros(END), np.ones(END), np.zeros(END + 1))


def test_target_missing_common_pairs():
    r, d = case()
    fore = controls(prepare("toy", r, d))
    d["y"][BEYOND : BEYOND + 7] = np.nan
    result = verify(d["y"], fore)
    for item in result.values():
        assert item["six"]["n"] == 0
        assert item["full"]["n"] == HORIZON - 7
        assert item["daily_n"][0] == 17
