"""Disagreement must not amplify the input, even with sparse hourly output."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_thermal_renewal_20261231 import renew


def test_never_exceed_smaller_change():
    track = {h*3600: float(h) for h in range(25)}
    for local in (-3., 0., 5.):
        for regional in (-2., 0., 2.):
            terms = dict(issued=0., local=local, distance=regional)
            result = renew.update(track, 3600, 0, terms)
            assert abs(result["shared"]) <= min(abs(local), abs(regional))
            if local*regional <= 0:
                assert result["shared"] == 0


def test_flat_track_and_memory():
    track = {h*3600: 12. for h in range(25)}
    terms = dict(issued=12., local=15., distance=13.)
    result = renew.update(track, 24*3600, 0, terms)
    assert result["renewal"] == result["agreement"] == 12.
    assert 12 < result["shared"] < result["clock"] < 15.


def test_horizon_and_renewal():
    track = {h*3600: float(h) for h in range(25)}
    track[30*3600] = 80.
    track[48*3600] = 1.
    assert renew.excursion(track, 24*3600) == 0.
    last = renew.excursion(track, 30*3600)
    assert 0 < last <= renew.excursion(track, 48*3600)
    track[48*3600] = 10000.
    np.testing.assert_allclose(renew.excursion(track, 30*3600), last)
