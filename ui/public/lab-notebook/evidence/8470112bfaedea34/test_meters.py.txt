"""Check signed clocks, data pairing, stage accounting and tidal response."""
import numpy as np
import pytest

from head_budget import parts
from meter_audit import clocks, parse, times
from meter_phase import PERIOD, response
from velocity_rating import calibrate, check


def test_exact_clocks_and_semantics():
    t = times("sep03")
    assert t[0] % 86400 == 8 * 3600 + 900 and t[-1] - t[0] == 1343 * 900
    template = dict(stationId="SUT", SENSOR_NUM=20, units="CFS", durCode="E")
    rows = []
    for i, v in enumerate([100, -108, -9999, -9997]):
        label = f"2026-09-03 0:{i * 15:02d}"
        rows.append(dict(template, date=label, obsDate=label, value=v))
    result, flags = parse(rows, t)
    assert flags == {"outside": 1, "used": 1, "unavailable": 2}
    assert np.isclose(result["SUT", 20][0], -108 * .3048**3)
    assert np.isnan(result["SUT", 20][1:]).all()
    with pytest.raises(AssertionError):
        parse(rows + [rows[1]], t)
    with pytest.raises(AssertionError):
        parse([dict(rows[1], units="KCFS")], t)
    result, _ = parse([dict(rows[1], dataFlag="P")], t)
    assert np.isnan(result["SUT", 20]).all()


def test_clock_stress_intersects_and_never_wraps():
    a = np.arange(32, dtype=float)
    b = a.copy()
    b[12] = np.nan
    e = clocks(a, b)
    assert set(v["n"] for v in e.values()) == {21}
    assert e["0"]["rms"] == 0. and e["1"]["signed"] == -4.
    assert e["-1"]["signed"] == 4.


def test_joint_fit_respects_gaps_and_datum():
    t = np.delete(times("nov02"), np.arange(210, 254))
    p = (t - t[0]) / 3600
    a = 2 * np.pi / PERIOD
    result = response(t, 40 + p * .2 + 2 * np.cos(a * p), 3 * np.cos(a * (p - 2.)))
    assert np.isclose(result["gain"], 1.5)
    assert np.isclose(result["peak_after_height_h"], 2.)


def test_head_limits_and_residual():
    out = parts(8j, 10j, .4, .5)
    assert np.isclose(out["remaining"], 0.)
    assert out["half"] and out["parts"]["model"]["transfer"] == [0., 0.]
    x = parts(8j, -8j, .4, .4)
    assert x["remaining"] == x["vector_error"] and not x["half"]
    assert parts(3., 8j, .001, .5)["weak"]


def test_interaction_with_unknown_datum_and_offset():
    z = np.sin(np.arange(700) / 10.) + 9
    v = np.cos(np.arange(700) / 9.)
    q = 5 + 2 * z + v * (4 + z)
    fit = calibrate(z[:510], v[:510], q[:510])
    result = check(z[510:], v[510:], q[510:], fit)
    assert result["all"]["combined"]["rms"] < 1.e-10
    assert result["all"]["velocity"]["rms"] > 1.
    assert result["inside"]["n"] + result["outside"]["n"] == 190
