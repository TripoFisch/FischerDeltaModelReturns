"""Analytic tide checks. No archived readings needed."""

import sys
from pathlib import Path

import numpy as np
import pytest

for folder in ("delta_tidal_shape_20261231", "delta_width_transfer_20261231"):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / folder))

from tidal_shape import RESPONSE

from sparse_wave import (
    INDEX,
    PHASE,
    STEP,
    N,
    curvature,
    demean,
    fit,
    harmonic,
    response,
)


def test_pure_lunar_signal_and_nuisance_terms():
    signal = (4 + 3j) * PHASE
    nuisance = 200 + INDEX // 4 + 5 * (-1.0) ** INDEX + np.sin(0.5 * np.pi * INDEX)
    x = nuisance + signal.real
    for week in (True, False):
        np.testing.assert_allclose(harmonic(x, week), signal, atol=1e-10)
    for k, d in response(x, 0.25).items():
        if k == "smooth":
            continue
        expected = demean(
            ((0.75 * RESPONSE["delay"] + 0.25 * RESPONSE["storage"] - 1) * signal).real
        )
        np.testing.assert_allclose(d, expected, atol=1e-10)


def test_missing_quadrature_of_exact_twelve_hour_signal():
    # A minimum observability check. The two opposite waves have zero values
    # at all six-hour samples despite opposite excursions between them.
    hours = np.arange(336)
    wave = np.sin(hours * np.pi / 6)
    np.testing.assert_allclose(wave[::6], -wave[::6], atol=1e-12)
    assert abs(wave[3] - (-wave[3])) > 1.9
    for change in response(10 + wave[::6], 1).values():
        assert max(abs(change)) < 1e-10


def test_curvature_needs_both_neighbors_for_exact_lunar_amplitude():
    signal = (PHASE * (3 + 2j)).real
    np.testing.assert_allclose(curvature(signal)[1:-1], signal[1:-1], atol=1e-10)


def test_bounds_and_four_point_means():
    x = np.where(INDEX % 5, 0.0, 200.0)
    for d in response(x, 0.8).values():
        assert min(x + d) >= 0
        np.testing.assert_allclose(d.reshape(14, 4).sum(axis=1), 0, atol=1e-10)
    with pytest.raises(ValueError):
        response(x[:-1], 0.5)


def test_no_invented_hour_and_no_fit_to_validation_change():
    rows = [((i + 1) * STEP, 100 + float(z.real)) for i, z in enumerate(PHASE)]
    original = fit(rows, 0, 120, 0.4, {})
    assert len(original.changes) == N and not original.recovery
    reference = {t: 100 * x for t, x in rows}
    other = fit(rows, 0, 120, 0.4, reference)
    assert other.changes == original.changes and len(other.recovery) == 6
    for block in (rows[:-1], rows + [rows[0]], rows[1:] + [rows[-1]]):
        assert not fit(block, 0, 120, 0.4, reference).changes
    assert not fit(rows, 0, 120, None, reference).changes


def test_short_clock_used_only_by_supplement_and_only_complete_days():
    z = PHASE * (3 + 2j)
    rows = [((i + 1) * STEP, 100 + float(q.real)) for i, q in enumerate(z)]
    strict = fit(rows, 0, 100, 0.4, {})
    assert fit(rows, 0, 100, 0.4, {}, partial=True) == strict
    for week in (True, False):
        np.testing.assert_allclose(
            harmonic(100 + z[:52].real, week), z[:52], atol=1e-10
        )
    short = fit(rows[:52], 0, 100, 0.4, {}, partial=True)
    assert len(short.changes) == 52
    for end in range(52, 56):
        assert fit(rows[:end], 0, 100, 0.4, {}, partial=True) == short
        assert not fit(rows[:end], 0, 100, 0.4, {}).changes
    for broken in (rows[:51], rows[1:], rows[:10] + rows[11:], rows[:52] + [rows[51]]):
        assert not fit(broken, 0, 100, 0.4, {}, partial=True).changes
