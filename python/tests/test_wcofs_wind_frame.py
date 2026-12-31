"""Keep ROMS cache, geographical forecast winds and ocean currents distinct."""
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.fvcom import extend
from fdmr_plugins.roms import fields
from fdmr_runner import bay, coast


def geometry():
    return SimpleNamespace(
        angle=np.array([[np.pi/2, 0.]]),
        lon=np.array([[0., 1.]]),
        lat=np.zeros((1, 2)),
        mask=np.ones((1, 2), bool),
    )


def settings():
    return {"ofs": "wcofs", "output_every_h": 3,
            "extension": {"min_days": 0, "wind": {"lon": 0., "lat": 0., "memory_h": 12.}}}


def write(path, scale):
    np.savez(path, u=np.array([[3., 4.]]), v=np.array([[5., 6.]]), level=np.zeros((1, 2)),
             wind_u=np.full((1, 2), 2.*scale), wind_v=np.full((1, 2), -scale))


def test_coordinate_rotation_preserves_magnitude_and_missing_mask():
    u = np.array([3., np.nan, 4.])
    v = np.array([4., 3., np.nan])
    east, north = fields.earth_wind(u, v, np.array([np.pi/2, 0., 0.]))
    np.testing.assert_allclose(east, [-4., np.nan, np.nan])
    np.testing.assert_allclose(north, [3., np.nan, np.nan])
    np.testing.assert_allclose(np.hypot(east, north)[0], 5.)


def test_mesh_rotates_each_vector_before_averaging_and_preserves_cache(tmp_path):
    path = tmp_path / "raw.npz"
    write(path, 1.)
    original = path.read_bytes()
    m = SimpleNamespace(at_nodes=lambda a: a.mean(axis=1))
    for _ in range(2):
        result = coast.mesh_box(settings(), geometry(), m, path)
        np.testing.assert_allclose(result["wind_u"], [1.5])
        np.testing.assert_allclose(result["wind_v"], [.5])
        np.testing.assert_array_equal(result["u"], [3.5])
        np.testing.assert_array_equal(result["v"], [5.5])
        assert path.read_bytes() == original
    other = coast.mesh_box({"ofs": "other"}, geometry(), m, path)
    np.testing.assert_array_equal(other["wind_u"], [2.])
    np.testing.assert_array_equal(other["wind_v"], [-1.])


def test_partial_box_is_not_a_complete_vector(tmp_path):
    path = tmp_path / "partial.npz"
    np.savez(path, wind_u=[1.])
    with pytest.raises(ValueError, match="incomplete"):
        coast.mesh_box(settings(), geometry(), None, path)


def test_archive_fit_and_forecast_share_one_rotation(tmp_path, monkeypatch):
    archive = tmp_path / "archive"
    archive.mkdir()
    t = 1798599600
    a = archive / (coast.stamp(t)+".npz")
    b, c = tmp_path / "held.npz", tmp_path / "new.npz"
    for i, path in enumerate([a, b, c], 1):
        write(path, i)
    files = {t+10800: b, t+21600: c}
    times, held = coast.held_wind(settings(), geometry(), files)
    np.testing.assert_array_equal(times, [t+10800, t+21600])
    np.testing.assert_allclose(held, [[2., 4.], [3., 6.]])
    expected = np.array([[1., 2.], [2., 4.]])

    def fit(*args, wind, memory_h):
        np.testing.assert_allclose(wind, extend.pseudo_stress(*expected.T))
        return SimpleNamespace(has_wind=True, skill={})

    monkeypatch.setattr(extend, "fit", fit)
    monkeypatch.setattr(extend, "held_out", lambda *a: {})
    m = SimpleNamespace(at_nodes=lambda x: x.ravel())
    _, trained, samples, _ = coast.fit(settings(), tmp_path, geometry(), m, files, times[0])
    np.testing.assert_array_equal(trained, [t, times[0]])
    np.testing.assert_allclose(samples, expected)

    # A Weather Service forecast arrives in earth coordinates. It is not an
    # additional grid sample even though its timestamp follows those samples.
    future = np.array([[4., -7.]])
    mix = bay.wind_series(SimpleNamespace(memory_h=12., wind_mean=np.zeros(2)),
                          held, future, times, np.array([t+32400]))
    full = np.vstack((held, future))
    expected_mix = extend.remembered(np.array([*times, t+32400]), extend.pseudo_stress(*full.T), 12.)
    np.testing.assert_allclose(mix, expected_mix)
