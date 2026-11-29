"""What floats needs besides the current (#114): the waves' Stokes drift, the forecast, the shores' types."""

import math

import numpy as np
import pytest

from fdmr_adapters import ww3
from fdmr_runner import waves


def test_the_surface_stokes_drift_of_a_narrow_banded_sea():
    # Kenyon 1969 at one frequency: 2 w^3 m0 / g, m0 = Hs^2 / 16; waves from the west drift east.
    u, v = waves.stokes_drift(np.array([2.0]), np.array([10.0]), np.array([270.0]))
    w = 2 * math.pi / 10.0
    assert u[0] == pytest.approx(2 * w**3 * (2.0**2 / 16) / 9.81) and abs(v[0]) < 1e-12
    assert u[0] == pytest.approx(0.0126, abs=2e-4)
    u, v = waves.stokes_drift(np.array([1.0]), np.array([8.0]), np.array([0.0]))  # from the north: south
    assert v[0] < 0 and abs(u[0]) < 1e-12


def test_the_wave_forecast_is_read_from_erddap_csv():
    text = ("time,depth,latitude,longitude,Thgt,Tper,Tdir\nUTC,m,degrees_north,degrees_east,meters,second,degrees\n"
            "2026-11-29T18:00:00Z,0.0,37.5,237.0,1.79,12.499999,293.0\n2026-11-29T19:00:00Z,0.0,37.5,237.0,NaN,12.5,290.0\n")
    d = ww3.parse(text)
    assert [v.value for v in d["wave_height"]] == [1.79] and len(d["wave_period_peak"]) == 2 and d["wave_direction"][1].value == 290.0
    q = ww3.query("https://x/erddap", "ww3_global", 37.5, 237.0, 1_800_000_000)
    assert q.startswith("https://x/erddap/griddap/ww3_global.csv?Thgt") and "(37.5)" in q and "%5B" in q


def test_a_land_edge_takes_the_class_of_the_shoreline_nearest_it():
    from fdmr_plugins.fvcom import mesh

    # Two triangles, a square 0.01 degrees a side; its south edge is sand, its north edge a seawall (no bank type).
    lon = np.array([-122.0, -121.99, -121.99, -122.0])
    lat = np.array([38.0, 38.0, 38.01, 38.01])
    c = mesh.Coarse(fine_node=np.arange(4), lon=lon, lat=lat, x=lon * 88_000, y=lat * 111_000, tri=np.array([[0, 1, 2], [0, 2, 3]]),
                    depth=np.ones(4), el_owner=np.zeros(2, int), node_owner=np.arange(4), el_area=np.ones(2), node_area=np.ones(4))
    lines = [{"esi": "3A", "line": [[-122.0, 37.9999], [-121.99, 37.9999]]}, {"esi": "1B", "line": [[-122.0, 38.0101], [-121.99, 38.0101]]}]
    s = mesh.shore_types(c, {"open": [[1, 2]]}, lines, {"3A": "sand-beach", "4": "sand-beach"}, 300.0)
    assert s["edges"] == [[0, 1]] and s["types"] == ["sand-beach"]


def test_the_mouth_splits_the_mesh_for_whats_inside(tmp_path):
    # A strip 2 km long east to west, the mouth a line across it at x = 1 km, the estuary west of it.
    nx, ny, d = 21, 3, 100.0
    xs, ys = np.meshgrid(np.arange(nx) * d, np.arange(ny) * d)
    x, y = xs.ravel(), ys.ravel()
    tri = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, e = j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i
            tri += [[a, b, c], [a, c, e]]
    tri = np.array(tri)
    lon, lat = -122.0 + x / 88_000.0, 38.0 + y / 111_000.0
    (tmp_path / "exchange.toml").write_text(f'[mouth]\nname = "the mouth"\nline = [[{lon[10]}, 37.99], [{lon[10]}, 38.01]]\n'
                                            f'inside = [{lon[3]}, {lat[nx]}]\n')
    name, side = waves.mouth_sides(tmp_path, lon, lat, x, y, tri)
    cx = x[tri].mean(axis=1)
    assert name == "the mouth" and side[cx < 950].all() and not side[cx > 1050].any()
