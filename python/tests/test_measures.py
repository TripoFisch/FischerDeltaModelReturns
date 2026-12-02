"""The standard measures (fdmr_plugins.measures, #103), each against a case
worked by hand or a known property."""
import math

import numpy as np
import pytest

from fdmr_plugins import measures as ms


def test_perfect_agreement():
    o = [1.0, 2.0, 3.0, 4.0, 5.0]
    s = ms.standard(o, o)
    assert s["n"] == 5 and s["bias"] == 0 and s["rmse"] == 0 and s["crmse"] == 0
    assert s["correlation"] == pytest.approx(1) and s["nse"] == 1 and s["kge"] == pytest.approx(1)
    assert s["willmott"] == 1
    assert list(s)[:8] == list(ms.STANDARD)


def test_hand_worked_values():
    o = np.array([1.0, 2.0, 3.0, 4.0])
    m = np.array([2.0, 2.0, 4.0, 4.0])  # errors 1, 0, 1, 0
    assert ms.bias(o, m) == pytest.approx(0.5)
    assert ms.rmse(o, m) == pytest.approx(math.sqrt(0.5))
    # rmse^2 = bias^2 + crmse^2
    assert ms.rmse(o, m) ** 2 == pytest.approx(ms.bias(o, m) ** 2 + ms.crmse(o, m) ** 2)
    # NSE: 1 - 2 / 5 (observed sum of squares about 2.5 is 5)
    assert ms.nse(o, m) == pytest.approx(0.6)
    # Willmott: obar 2.5; |m-obar| 0.5,0.5,1.5,1.5 ; |o-obar| 1.5,0.5,0.5,1.5 -> sums 2,1,2,3
    assert ms.willmott(o, m) == pytest.approx(1 - 2 / (4 + 1 + 4 + 9))
    # Central frequency within 0.5: two of the four errors.
    assert ms.central_frequency(o, m, 0.5) == pytest.approx(0.5)


def test_kge_parts():
    o = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    m = 2 * o  # r 1, alpha 2, beta 2: KGE = 1 - sqrt(2)
    p = ms.kge_parts(o, m)
    assert p["r"] == pytest.approx(1) and p["alpha"] == pytest.approx(2) and p["beta"] == pytest.approx(2)
    assert p["kge"] == pytest.approx(1 - math.sqrt(2))
    # A mean of zero against its spread (a tidal flow): beta means nothing.
    assert ms.kge([-1.0, 1.0, -1.0, 1.0], [-1.0, 1.0, -1.0, 1.1]) is None


def test_the_observed_mean_scores_zero_nse():
    o = np.array([1.0, 3.0, 2.0, 5.0, 4.0])
    assert ms.nse(o, np.full(5, o.mean())) == pytest.approx(0)


def test_missing_pairs_are_dropped_and_undefined_is_none():
    o = [1.0, None, 3.0, float("nan"), 5.0]
    m = [1.0, 2.0, None, 4.0, 6.0]
    s = ms.standard(o, m)
    assert s["n"] == 2 and s["bias"] == pytest.approx(0.5)
    assert s["correlation"] is None  # fewer than 3 pairs
    empty = ms.standard([], [])
    assert empty["n"] == 0 and all(empty[k] is None for k in ms.STANDARD[1:])
    assert ms.nse([2.0, 2.0, 2.0], [1.0, 2.0, 3.0]) is None  # no observed variance
    with pytest.raises(ValueError):
        ms.pairs([1.0], [1.0, 2.0])


def test_skill_against_a_baseline():
    o = np.array([1.0, 2.0, 3.0, 4.0])
    model = o + 0.1
    persistence = o + 1.0
    assert ms.skill_vs(o, model, persistence) == pytest.approx(0.9)
    assert ms.skill_vs(o, persistence, persistence) == pytest.approx(0)
    assert ms.skill_vs(o, o, o) is None  # a perfect baseline: no skill to measure


def test_timing_finds_a_late_model():
    step = 900.0
    t = np.arange(0, 3 * 86400, step)
    w = 2 * math.pi / (12.42 * 3600)
    o = np.cos(w * t)
    m = np.cos(w * (t - 2700))  # 45 minutes late
    got = ms.timing(o, m, step, 3 * 3600)
    assert got["lag_s"] == pytest.approx(2700) and got["correlation"] == pytest.approx(1, abs=1e-3)
    assert ms.timing(o, np.cos(w * (t + 1800)), step, 3 * 3600)["lag_s"] == pytest.approx(-1800)


def test_tidal_phase_and_amplitude():
    t = np.arange(0, 30 * 86400, 1800.0)
    sp = {n: math.radians(ms.CONSTITUENTS[n]) / 3600 for n in ("M2", "K1")}
    o = 1.0 * np.cos(sp["M2"] * t - 0.3) + 0.4 * np.cos(sp["K1"] * t - 1.0) + 2.0
    late = 20 * 60  # 20 minutes
    m = 0.9 * np.cos(sp["M2"] * (t - late) - 0.3) + 0.4 * np.cos(sp["K1"] * (t - late) - 1.0) + 2.1
    h = ms.harmonics(t, o)
    assert h["mean"] == pytest.approx(2.0, abs=1e-6)
    assert h["M2"]["amplitude"] == pytest.approx(1.0, abs=1e-6)
    assert h["M2"]["phase_deg"] == pytest.approx(math.degrees(0.3), abs=1e-4)
    p = ms.tidal_phase(t, o, m)
    assert p["M2"]["amplitude_ratio"] == pytest.approx(0.9, abs=1e-6)
    assert p["M2"]["phase_error_min"] == pytest.approx(20, abs=1e-3)
    assert p["K1"]["phase_error_min"] == pytest.approx(20, abs=1e-3)


def test_compare_reports_raw_and_filtered_apart():
    pytest.importorskip("fdmr_py")
    per_hour = 4.0
    t = np.arange(0, 20 * 86400, 3600 / per_hour)
    w = 2 * math.pi / (12.42 * 3600)
    slow = np.sin(2 * math.pi * t / (10 * 86400))
    o = slow + np.cos(w * t)
    m = slow + 0.2 + np.cos(w * (t - 1800))  # a bias, and a tide 30 minutes late
    c = ms.compare(o, m, per_hour=per_hour, t_s=t, baseline=np.zeros_like(o), max_lag_s=3 * 3600, tides=True)
    assert set(c) == {"raw", "filtered", "skill_vs_baseline", "timing", "tides"}
    # Filtered: the tide is gone, the bias remains, the subtidal signal agrees.
    assert c["filtered"]["bias"] == pytest.approx(0.2, abs=0.01)
    assert c["filtered"]["crmse"] < 0.02 < c["raw"]["crmse"]
    assert c["timing"]["lag_s"] == pytest.approx(1800, abs=900)
    assert c["tides"]["M2"]["phase_error_min"] == pytest.approx(30, abs=2)


def test_ledger_misfits_turned_round():
    observed = [10.0, 12.0, 11.0]
    misfit = [1.0, -1.0, 0.0]  # measured less predicted
    s = ms.ledger_measures(misfit, observed)
    assert s["bias"] == pytest.approx(0.0)
    assert ms.ledger_measures([2.0, 2.0, 2.0], observed)["bias"] == pytest.approx(-2.0)  # the model 2 low


def test_readings_at_their_own_times_are_put_on_steps_and_filtered_apart():
    # #132: a station's readings every 15 minutes, one missing, the model 0.1 high with the same tide.
    t = [i * 900.0 for i in range(4 * 24 * 6) if i != 50]
    obs = [math.cos(2 * math.pi * x / (12.42 * 3600)) + 1 for x in t]
    mod = [v + 0.1 for v in obs]
    c = ms.compare_readings(t, obs, mod, max_lag_s=3 * 3600)
    assert c["step_s"] == 900
    assert c["raw"]["n"] == len(t) and abs(c["raw"]["bias"] - 0.1) < 1e-9
    assert c["filtered"]["n"] > 0 and abs(c["filtered"]["bias"] - 0.1) < 1e-6
    assert c["timing"]["lag_s"] == 0
    hourly = ms.compare_readings(t[::4], obs[::4], mod[::4])
    assert hourly["step_s"] == 3600 and hourly["filtered"]["n"] > 0
    assert ms.compare_readings([0, 1], [1, 2], [1, 2]) == {"raw": ms.standard([1, 2], [1, 2])}
    assert ms.rounded({"a": [1.23456789, float("nan")], "b": 2}) == {"a": [1.235, None], "b": 2}
