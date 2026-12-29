"""Physical, clock, cutoff and archive invariants of the gauge study."""

import json
from pathlib import Path

import numpy as np
import pytest
from utide import reconstruct as ut_reconstruct
from utide import solve as ut_solve

from collect_strait import LEVELS, safe
from cycle import available, handoff, read_cycle, separated
from forecast_strait import H, calendar, launch, training
from meter import columns, solve
from orbit import fit_variant, harmonic, select
from score_strait import evaluate
from support_strait import timestamp, vector


def test_private_calendars_are_rejected():
    for a, b in (
        ("20230101", "20230110"),
        ("20221228", "20221231"),
        ("20250101", "20250101"),
        ("20231123", "20231124"),
        ("20210404", "20210404"),
    ):
        with pytest.raises(AssertionError):
            safe(a, b)
    safe("20221001", "20221228")


def test_components_and_units():
    np.testing.assert_allclose(vector(100, 90), [1, 0], atol=1e-12)
    np.testing.assert_allclose(vector(50, 180), [0, -0.5], atol=1e-12)
    assert np.isnan(vector("", "")).all()
    assert np.isnan(vector(25, 999)).all()


def test_historical_launches():
    a = np.load("develop-inputs.npz")
    t = a["t"]
    now = calendar("develop")[0]
    k = np.searchsorted(t, now)
    y = a["obs"].copy()
    coef = training()
    s = slice(k - H, k)
    h = launch(now, t[s], y[s], coef)
    y[k:] = 1e6
    other = launch(now, t[s], y[s], coef)
    for name in h:
        np.testing.assert_array_equal(h[name], other[name])
    assert np.array_equal(h["volume"][:, 0], h["grouped"][:, 0])
    with pytest.raises(ValueError):
        launch(now, t[s] + 3600, y[s], coef)


def test_fits_match_utide():
    x = np.load("fit-inputs.npz")
    y = x["obs"][:, 0]
    t = x["t"]
    ok = np.isfinite(y)
    data = select(t)
    lat = 37.994167
    m = data["subsets"]["long"]
    z = harmonic(t, data, lat)[:, m]
    (mu, c), _ = fit_variant(z, ok, y)
    ref = ut_solve(
        t[ok].astype("datetime64[s]"),
        y[ok],
        lat=lat,
        trend=False,
        method="ols",
        nodal=True,
        conf_int="none",
        constit=data["names"][m].tolist(),
        order_constit="frequency",
        verbose=False,
    )
    check = np.load("develop-inputs.npz")["t"][::20]
    y0 = ut_reconstruct(
        check.astype("datetime64[s]"), ref, min_SNR=0, min_PE=0, verbose=False
    ).h
    y1 = mu + (harmonic(check, data, lat)[:, m] @ c).real
    np.testing.assert_allclose(y0, y1, atol=1e-8, rtol=1e-8)


def test_issue_clock_and_meter_causality():
    rng = np.random.default_rng(6)
    t = timestamp("2023-08-01 00:03") + 3600 * np.arange(1700)
    direct, nodal, broad, _ = columns(t, 37.8)
    issue = t[1100] - 180
    case = {
        "t": t,
        "direct": direct,
        "nodal": nodal,
        "broad": broad,
        "rate": rng.normal(size=(len(t), 7)),
        "observed": rng.normal(size=(len(t), 2)),
        "published": rng.normal(size=(len(t), 2)),
    }
    out, record, idx = solve(case, issue, 1)
    assert t[idx[0]] == issue + 180
    assert timestamp(record["last"]) <= issue - 3600
    case["observed"][t >= issue - 3600] *= 1e7
    case["published"] *= 1e7
    after, _, _ = solve(case, issue, 1)
    for k, v in out.items():
        if k not in ("observed", "published"):
            np.testing.assert_array_equal(after[k], v)


def test_datum_only_changes_absolute_error():
    y = np.arange(96.0).reshape(2, 24, 2)
    model = {"control": y + 0.5, "exact": y}
    out = evaluate(y, model, 20, ("x", "y"))
    assert out["models"]["control"]["equal_rmse"] == 0.5
    assert out["models"]["control"]["equal_shape"] == 0
    assert out["models"]["exact"]["equal_rmse"] == 0


def test_one_bad_hour_removes_all_predictions():
    y = np.arange(96.0).reshape(2, 24, 2)
    bad = y.copy()
    bad[0, 0, 0] = np.nan
    out = evaluate(y, {"control": bad, "exact": y}, 20, ("x", "y"))
    assert out["pairs"] == [47, 48]


def test_station_cycles():
    p = json.loads(Path("shore.json").read_bytes())
    assert all(p[s]["within_500m"] for s in LEVELS)
    assert not p["9414750"]["fully_wet"]
    day = available()[0]["day"]
    issue, field = read_cycle(day, p)
    assert issue == timestamp(day) + 9 * 3600
    assert field.shape == (49, 7)


def test_handoff_invariant_to_vertical_datum():
    rng = np.random.default_rng(0)
    a, b = rng.normal(size=(2, 3, 49, 7))
    x = handoff(a, b)
    y = handoff(a + 5, b - 3)
    for k, row in x.items():
        np.testing.assert_allclose(row, y[k], atol=1e-12)
    for row in handoff(a + 2, a).values():
        np.testing.assert_allclose(row, 0, atol=1e-12)


def test_spacing():
    hours = np.array([0, 24, 48, 72, 120])
    assert separated(hours * 3600, 48).tolist() == [0, 2, 4]
