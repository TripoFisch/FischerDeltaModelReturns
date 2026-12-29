"""Independent logical checks and backtests of the archived decisions."""

import json
from types import SimpleNamespace

import numpy as np

from current_drag import adjust
from drivers import events
from field_check import flags, sensitivity
from morgan_front import front
from replay_tide import CASES, HERE, PRIOR, WEST


def test_quality_filters_leave_a_sustained_shift_and_respect_gaps():
    v = np.arange(100, dtype=float) % 2 + 100.0
    v[20:] += 100
    v[35] += 250
    v[49] = np.nan
    v[50] += 500
    v[60:77] = 101
    spike, flat, _ = flags(v)
    assert spike[35] and not spike[19:21].any() and not spike[49:51].any()
    assert flat[60:77].all()
    assert not flags(np.full(24, np.nan))[0].any()


def test_extreme_errors_are_tight():
    import itertools

    x = np.array([77.0, 88.0, 72.0])
    p = np.array([76.0, 90.0, 80.0])
    y = np.array([80.0, 90.0, 70.0])
    for n in (3, 10):
        bounds = sensitivity(y, p, x)[str(n)]
        values = []
        for sign in itertools.product([-1, 1], repeat=3):
            obs = y * (1 + np.asarray(sign) * n / 100)
            values.append(np.mean((x - obs) ** 2 - (p - obs) ** 2))
        np.testing.assert_allclose([min(values), max(values)], bounds["bounded"])
        np.testing.assert_allclose(sorted([values[0], values[-1]]), bounds["offset"])


def test_trend_estimate_removes_tide_but_keeps_recent_level():
    hours = np.arange(-71, 1)
    wave = 10 * np.sin(2 * np.pi * hours / 24) + 6 * np.cos(2 * np.pi * hours / 12.4206)
    obs = dict(zip(hours * 3600, 30 + hours * 0.1 + wave, strict=True))
    clock = {"last": 0, "anomaly": 43.0}
    assert abs(front(clock, 0, obs, SimpleNamespace(H=3600))["amplitude"] - 30) < 1.0e-9
    assert front(clock, 0, {}, SimpleNamespace(H=3600))["amplitude"] == 43.0


def test_no_crossing_through_missing_steps():
    t = 900 * np.arange(5)
    q = np.array([-2.0, -1.0, 1.0, 2.0, 3.0])
    assert events(t, q) == [(1350, 1)]
    q[2] = np.nan
    assert events(t, q) == []


def test_current_sign_transport_and_support():
    raw = np.tile([7.0, 3.0, 0.0, -4.0, -3.0, -1.0], 32)
    x, r = adjust(raw * 0.7, raw, raw)
    assert r["applied"] and np.array_equal(np.sign(raw), np.sign(x))
    assert abs(raw.sum() - x.sum()) < 1e-8 and abs(x).max() < 7.0
    y, r = adjust(np.full_like(raw, np.nan), raw, raw)
    assert not r["applied"]
    np.testing.assert_array_equal(raw, y)


def test_station_and_period_pairing_is_unchanged():
    from tidal_scores import BANDS

    scores = json.loads((HERE / "safestart-scores.json").read_text())
    assert tuple(scores) == CASES
    for c in CASES:
        with (
            np.load(PRIOR / (c + "-observed.npz")) as z,
            np.load(WEST / (c + "-bounded.npz")) as p,
        ):
            np.testing.assert_array_equal(z["t"], p["t"])
            assert len(z["names"]) == 43
            for period in BANDS:
                block = scores[c][period]
                assert list(block) == z["names"].tolist()
                assert sum(x["withheld"] for x in block.values()) == 8


def test_small_or_disputed_gauge_signal_is_ignored():
    from guard import persistent
    from research_start import beyond, common

    assert beyond(300, -9) == beyond(120, 5) == 0
    assert beyond(300, 12) == 3 and beyond(300, -12) == -3
    assert common([2.0, -3.0]) == common([1.0, 0.0]) == common([np.nan, 2]) == 0.0
    assert common([-12.0, -10.0]) == -10
    obs = np.ones(865)
    assert persistent(obs)["amplitude"] == 1
    obs[-288:] = -1
    assert persistent(obs)["amplitude"] == 0
    obs[:100] = np.nan
    assert persistent(obs)["amplitude"] == 0


def test_only_missing_pair_starts_change():
    for c in CASES:
        changed = c in ("oct03", "oct18", "nov02")
        r = json.loads((HERE / (c + "-margin.json")).read_text())
        assert r["active"] == changed
        if changed:
            assert len(r["reports"]) == 2 and r["delta"] < 0
        with (
            np.load(HERE / (c + "-margin.npz")) as p,
            np.load(HERE / (c + "-confirm.npz")) as z,
            np.load(WEST / (c + "-bounded.npz")) as f,
        ):
            np.testing.assert_array_equal(p["y"], z["y"])
            assert changed != np.array_equal(p["y"], f["y"])


def test_budget_and_numerical_control():
    lane = json.loads((HERE / "lane-control.json").read_text())
    for c in CASES:
        assert lane[c]["group-partition"]["bulk_difference"] < 1.0e-5
        for fn in HERE.glob(c + "-*.json"):
            r = json.loads(fn.read_text())
            if "residual" in r:
                assert r["residual"] < 1.0e-6 and r["minimum"] >= 0


def test_input_stress_and_omission():
    d = json.loads((HERE / "robustness.json").read_text())
    for key in ("margin", "marginlow3", "marginhigh3"):
        assert d[key]["safe"] and max(d[key]["leave_one_out"]) < 0
    assert not d["low3"]["safe"] and not d["trendlow3"]["safe"]
    assert d["margin"]["106"]["wins"] == d["margin"]["144"]["wins"] == 3


def test_station_flow_corrects_no_direction_and_changes_no_net():
    from drivers import model_flows

    for c in CASES:
        _, qs, _ = model_flows(c)
        with np.load(HERE / (c + "-drag.npz")) as data:
            for k in ("106", "144", "310", "430"):
                for h in ("five", "full"):
                    x = data[k + h]
                    p = qs[int(k)][: len(x)]
                    np.testing.assert_array_equal(np.sign(x), np.sign(p))
                    assert abs(x.mean() - p.mean()) < 1e-7
                    check, _ = adjust(data[k + "obs"], data[k + "model"], p)
                    np.testing.assert_allclose(check, x, rtol=0, atol=1e-7)


def test_paired_bank_never_alters_other_stations():
    from replay_tide import EMM
    from tidal_scores import get

    for c in CASES:
        with (
            np.load(PRIOR / (c + "-observed.npz")) as z,
            get(c, "margin") as p,
            get(c, "joint") as x,
        ):
            j = z["names"].tolist().index(EMM)
            assert not np.delete(p["y"] - x["y"], j, axis=1).any()
            assert np.any(p["y"][:, j] != x["y"][:, j])
