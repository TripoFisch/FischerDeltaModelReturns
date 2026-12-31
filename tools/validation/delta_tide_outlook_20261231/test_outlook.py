import numpy as np
import pytest
from score_outlook import calculate, gates, match
from seal_outlook import NOON, STOP, freeze


def test_no_evening_relock(tmp_path, monkeypatch):
    monkeypatch.setattr("time.time", lambda: NOON)
    with pytest.raises(ValueError, match="closed"):
        freeze(tmp_path / "absent", tmp_path / "attempt")
    assert not (tmp_path / "attempt").exists()


def test_clock_edges_and_closest_pair_only():
    t = NOON
    axis = [t - 1, t, t + 1, t + 1200, t + 1800, t + 3300, t + 6900]
    obs = np.array([t - 20, t, t + 1500, t + 4200, t + 5100, t + 6950])
    pairs = match(axis, obs, np.arange(6.0), t + 6900)
    assert pairs == {
        t + 1500: (300, t + 1200, 3, 2.0),
        t + 4200: (900, t + 3300, 5, 3.0),
        t + 5100: (1800, t + 6900, 6, 4.0),
    }
    assert not match([t + 1], obs[:2], np.arange(2.0), t + 7200)


def test_no_reused_measurement_outside_tolerance():
    assert not match([NOON + 1], np.array([NOON + 1802]), np.ones(1), NOON + 2000)
    assert not match([STOP], np.array([STOP + 1]), np.ones(1), STOP + 43200)
    with pytest.raises(ValueError, match="ambiguous"):
        match([NOON + 1], np.array([NOON + 1, NOON + 1]), np.ones(2), NOON + 43200)


def test_both_marsh_sites_and_13_complete_days():
    checks = [
        {"quantity": "salinity", "gauge": s, "days": list(range(2, 15))}
        for s in ("A", "B")
    ]
    errors = {
        ("salinity", w, r["gauge"], m): ([0.1] if m == "combined" else [0.2])
        for w in ("later", "d14", "exact")
        for r in checks
        for m in ("combined", "DSM2", "issued", "damped", "hold")
    }
    _, _, a, b = calculate(errors)

    def score(coverage, cutoff):
        return gates("salinity", coverage, cutoff, a, b)["qualifies"]

    assert score(checks, STOP)
    assert not score(checks, STOP - 1)
    assert not score(checks[1:], STOP)
    checks[0]["days"].remove(8)
    assert not score(checks, STOP)
    assert not gates("specific_conductance", [], STOP, {}, {})["qualifies"]
