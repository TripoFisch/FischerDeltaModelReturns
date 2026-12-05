"""Missing EC must remain missing at publication and scoring boundaries.

Use the actual native conversion: a mock that preserves NaN would hide this
regression, because the native helper's legacy NaN contract returns zero.
"""
from types import SimpleNamespace

import numpy as np
import pytest

native = pytest.importorskip("fdmr_py")

from fdmr_plugins.dsm2.fields import Constituents, _Junctions, _Quality  # noqa: E402
from fdmr_plugins.salinity import from_conductance  # noqa: E402
from fdmr_runner.experiment import as_quantity  # noqa: E402


def test_finite_conversion_is_native_exact_and_missing_does_not_become_freshwater():
    assert native.practical_salinity([float("nan")]) == [0.0]  # existing native contract
    finite = np.array([-1., 0., 100., 800., 2000., 10_000., 53_000.])
    np.testing.assert_array_equal(from_conductance(finite), native.practical_salinity(finite.tolist()))
    unknown = from_conductance([[np.nan, np.inf], [-np.inf, 800.]])
    assert np.isnan(unknown[0]).all() and np.isnan(unknown[1, 0])
    assert unknown[1, 1] == native.practical_salinity([800.])[0]
    assert from_conductance([]).shape == (0,)


def test_qual_gap_and_unavailable_final_time_stay_missing_in_salinity():
    ec = Constituents(["ec"], np.array([[[800., np.nan]], [[0., 2000.]]]), 0, 900)
    out = {name: np.asarray(values).reshape(3, 2) for name, _, _, values in _Quality(ec=ec).fields(0, 3, 900, 2)}
    np.testing.assert_array_equal(np.isfinite(out["salinity"]), np.isfinite(out["ec"]))
    assert np.isnan(out["salinity"][0, 1]) and np.isnan(out["salinity"][2]).all()
    assert out["salinity"][1, 0] == 0.0  # true freshwater remains distinct from no reading
    finite = np.isfinite(out["ec"])
    np.testing.assert_array_equal(out["salinity"][finite], native.practical_salinity(out["ec"][finite].tolist()))


def test_plain_junctions_and_missing_pool_ec_stay_unknown():
    extras = SimpleNamespace(pools=[{"id": "pool", "bottom_m": 0., "area_m2": 100.}],
                             external=[{"name": "river", "node": 1}])
    junctions = _Junctions.of([1, 2], extras, set())
    out = {name: np.asarray(values).reshape(2, 3) for name, _, _, values in
           junctions.fields(np.zeros((2, 1)), np.ones((2, 1)), np.array([[np.nan], [1400.]]))}
    assert np.isnan(out["salinity"][:, :2]).all()
    assert np.isnan(out["salinity"][0, 2])
    assert out["salinity"][1, 2] == native.practical_salinity([1400.])[0]


def test_experiment_conversion_does_not_invent_a_finite_score_pair():
    values = [800., np.nan, 0., np.inf]
    actual = np.asarray(as_quantity(values, "salinity", {}))
    np.testing.assert_array_equal(np.isfinite(actual), [True, False, True, False])
    np.testing.assert_array_equal(actual[[0, 2]], native.practical_salinity([800., 0.]))
