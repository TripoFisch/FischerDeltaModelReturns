"""Regression checks against known calculations. No station archive required."""
from pathlib import Path
import sqlite3
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/validation/delta_ssc_checks_20261230"))
from check import ORIGIN, flat_runs, score, station
from finite import exchange, stress_excess
from ocean import construct
from prior import support


def test_exact_times_units_and_last_observation():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE series (id, source, site, parameter, unit);
        CREATE TABLE obs (series_id, t, value, qualifier, fetched_at);
        INSERT INTO series VALUES(1,'sample','X','turbidity_fnu','FNU');
    """)
    db.executemany("INSERT INTO obs VALUES(1,?,?,?,?)",
                   [(ORIGIN + t, v, "provisional", ORIGIN + 86400)
                    for t, v in [(-900, 10), (0, 2), (600, 9), (900, 3), (1800, -1), (2700, None)]])
    spec = dict(site="X", source="sample", channel=17, parameter="turbidity_fnu", name="Example",
                relation={"a": 2., "b": 1.})
    available = {ORIGIN + t: i for i, t in enumerate((0, 900, 1800, 2700))}
    data = np.arange(8.).reshape(4, 2)
    receipt, rows = station(db, spec, [10, 17], available, data)
    assert len(rows) == 1
    assert rows[0]["t"] == ORIGIN + 900 and rows[0]["baseline"] == 3
    assert rows[0]["held"] == pytest.approx(40.)
    assert rows[0]["observed"] == pytest.approx(90.)
    assert receipt["preissue_records_retrieved_in_time"] == 0
    assert receipt["off_grid"] == 1 and receipt["invalid_count"] == 2
    db.execute("UPDATE series SET unit='NTU'")
    with pytest.raises(ValueError, match="unit"):
        station(db, spec, [10, 17], available, data)
    db.close()


def test_repeated_values_require_consecutive_quarters():
    t = np.arange(48) * 900
    raw = np.ones(48)
    raw[23] = 5.
    mask = flat_runs(t, raw)
    assert mask.sum() == 24
    t[-1] += 900
    assert not flat_runs(t, raw).any()
    assert score(1., [3., 4.])["rmse"] == pytest.approx(np.sqrt(6.5))


def test_finite_exchange_is_conservative_and_respects_exhaustion():
    mass = np.array([100., 100., 100., 10.])
    bed = np.array([0., 500., .1, 1.])
    capacity = np.array([0., 20., 50., 2.])
    kdt = np.array([.1, .1, .1, 0.])
    end, stored = exchange(mass, bed, capacity, kdt)
    assert end[0] == pytest.approx(mass[0] * np.exp(-kdt[0]))
    assert end[1] == pytest.approx(200. - 100. * np.exp(-.1))
    assert end[2] == pytest.approx(100.1)
    assert end[3] == 11.
    np.testing.assert_allclose(end + stored, mass + bed)
    pieces, rest = mass.copy(), bed.copy()
    for _ in range(10):
        pieces, rest = exchange(pieces, rest, capacity / 10, kdt / 10)
    np.testing.assert_allclose(pieces, end)
    assert np.all(rest >= 0.)


def test_spatial_shear_includes_opposite_end_currents():
    assert stress_excess(0., 3., 1.) == pytest.approx(2.)
    assert stress_excess(.2, 3., 1.) == pytest.approx(stress_excess(-.2, -3., 1.))
    assert stress_excess(.2, .1, 1.) == 0.


def test_ocean_analogue_is_causal_and_a_constant_survives():
    n = 2017
    flow = np.sin(np.arange(n + 900) / 22.)
    concentration = np.full(n, 5.)
    full = construct(concentration, flow, 300)
    for series in full.values():
        np.testing.assert_allclose(series, 5.)
    signal = np.arange(n) % 25 + 1.
    short = construct(signal, flow[:n+100], 300)
    long = construct(signal, flow, 300)
    np.testing.assert_array_equal(long["anomaly"][:100], short["anomaly"])
    with pytest.raises(ValueError):
        construct(signal, np.zeros_like(flow), 300)


def test_coverage_disallows_filled_predeployment_values_and_long_gaps():
    t = np.arange(-672, 1345)*900
    assert support(t, t, 0)[0]["available"]
    assert not support(t[1:], t, 0)[0]["available"]
    assert not support(np.delete(t, np.arange(400, 430)), t, 0)[0]["available"]
    assert not support(t[:-500], t, 0)[0]["available"]


def test_isolation_needs_consistent_cadence_and_keeps_the_main_score():
    from pulse import impact, isolated

    t = np.arange(24) * 900
    y = np.ones(24)
    y[8] = 200.
    assert np.flatnonzero(isolated(t, y, 6)).tolist() == [8]
    info = impact(t, y, np.ones(24), np.ones(24))
    assert info["original"]["count"] == 24
    assert info["without_peak"]["count"] == 23
    assert info["peak_share"] == 1.
    assert info["other"]["6"]["sensitivity"]["model"]["rmse"] == 0
    t[9:] += 900
    assert not isolated(t, y, 6).any()
