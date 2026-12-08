from calendar import timegm

import numpy as np
import pytest

from fdmr_adapters import noaa_ofs

h5py = pytest.importorskip("h5py")
pytest.importorskip("scipy")

from fdmr_plugins.fvcom import mesh  # noqa: E402
from fdmr_plugins.fvcom.layout import read_layout  # noqa: E402

CYCLES = [3, 9, 15, 21]
DAY = timegm((2026, 11, 24, 0, 0, 0))


def test_each_hour_comes_from_one_file():
    latest = DAY + 15 * 3600
    assert noaa_ofs.source_of(DAY + 15 * 3600, CYCLES, latest) == (DAY + 15 * 3600, "n", 6)
    assert noaa_ofs.source_of(DAY + 10 * 3600, CYCLES, latest) == (DAY + 15 * 3600, "n", 1)
    assert noaa_ofs.source_of(DAY + 18 * 3600, CYCLES, latest) == (latest, "f", 3)
    # Late in the day: the next day's first cycle.
    assert noaa_ofs.source_of(DAY - 2 * 3600, CYCLES, latest) == (DAY + 3 * 3600, "n", 1)
    url = noaa_ofs.file_url("sfbofs", DAY + 3 * 3600, "f", 7)
    assert url.endswith("sfbofs/netcdf/2026/11/24/sfbofs.t03z.20261124.fields.f007.nc")


def test_variables_are_cut_exactly_from_a_byte_range(tmp_path):
    p = tmp_path / "f.nc"
    rng = np.random.default_rng(1)
    u = rng.normal(size=(1, 4, 10)).astype("<f4")
    zeta = rng.normal(size=(1, 7)).astype("<f4")
    with h5py.File(p, "w") as f:
        f.create_dataset("time", data=np.array([4.3e8]))
        f.create_dataset("zeta", data=zeta)
        f.create_dataset("u", data=u, chunks=(1, 3, 4))  # chunks that do not divide the shape
    layout = read_layout(p, ("time", "zeta", "u"))
    lo, hi = layout.span(("time", "zeta", "u"))
    block = p.read_bytes()[lo:hi]
    assert np.array_equal(layout.decode("u", block, lo), u)
    assert np.array_equal(layout.decode("zeta", block, lo), zeta)
    assert layout.decode("time", block, lo)[0] == 4.3e8
    from fdmr_plugins.fvcom.layout import Layout

    assert Layout.from_json(layout.to_json()) == layout


def grid_mesh(nx: int = 30, ny: int = 12, d: float = 100.0) -> mesh.Fine:
    xs, ys = np.meshgrid(np.arange(nx) * d, np.arange(ny) * d)
    x, y = xs.ravel(), ys.ravel()
    tri = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, e = j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i
            tri += [[a, b, c], [a, c, e]]
    tri = np.array(tri)
    return mesh.Fine(x=x, y=y, lon=-122 + x / 1e5, lat=38 + y / 1e5, tri=tri, depth=5 + y / 100, node_area=np.full(len(x), d * d))


def test_a_coarse_mesh_covers_the_water_and_averages_exactly():
    fine = grid_mesh()
    c = mesh.coarsen(fine, np.ones(len(fine.tri), bool), k=2.0, min_m=150.0, max_m=1000.0)
    assert 20 < len(c.x) < len(fine.x)
    a = mesh.tri_area(c.x, c.y, c.tri)
    assert a.sum() > 0.9 * mesh.tri_area(fine.x, fine.y, fine.tri).sum()
    # Counter-clockwise, every one.
    cross = (c.x[c.tri[:, 1]] - c.x[c.tri[:, 0]]) * (c.y[c.tri[:, 2]] - c.y[c.tri[:, 0]]) - (c.x[c.tri[:, 2]] - c.x[c.tri[:, 0]]) * (c.y[c.tri[:, 1]] - c.y[c.tri[:, 0]])
    assert (cross > 0).all()
    # Means of a constant are that constant; every coarse node gets a value.
    assert np.allclose(mesh.node_mean(c, np.full(len(fine.x), 2.5)), 2.5)
    assert np.allclose(mesh.element_mean(c, np.full(len(fine.tri), -0.4)), -0.4)
    assert not np.isnan(c.depth).any()
    # Depth follows the fine depth (5 m plus 1 m per 100 m north).
    assert np.allclose(c.depth, 5 + c.y / 100, atol=1.5)


def test_boundary_edges_are_classified_by_the_region():
    fine = grid_mesh()
    c = mesh.coarsen(fine, np.ones(len(fine.tri), bool), k=2.0, min_m=150.0, max_m=1000.0)
    lon0, lon1 = c.lon.min(), c.lon.max()
    edges = mesh.classify(c, {"west_of": lon0 + 1e-6, "deeper_than_m": 0.0}, [{"id": "up", "east_of": lon1 - 1e-6}])
    assert edges["open"] and edges["up"]
    assert all(c.lon[a] <= lon0 + 1e-6 and c.lon[b] <= lon0 + 1e-6 for a, b in edges["open"])
    assert all(c.lon[a] >= lon1 - 1e-6 for e in edges["up"] for a in e)


def test_the_fit_recovers_tides_and_drift_from_two_hourly_samples():
    from fdmr_plugins.fvcom import extend

    t = np.arange(0, 365 * 86_400, 7200) + 1_760_000_000
    q = 300 + 200 * np.sin(2 * np.pi * (t - t[0]) / (365 * 86_400))  # a season of outflow
    h = (t - extend.EPOCH) / 3600
    w = lambda n: np.radians(extend.SPEEDS[n]) * h  # noqa: E731
    truth = 0.1 + 0.0004 * q + 0.8 * np.cos(w("M2") - 1.0) + 0.3 * np.cos(w("K1") + 0.5) + 0.05 * np.cos(w("M4"))
    y = np.column_stack([truth, -truth]) + np.random.default_rng(3).normal(0, 0.02, (len(t), 2))
    f = extend.fit(t, q, {"u": y})
    assert f.skill["u"].min() > 0.99
    # The drift per m3/s, and the forecast two weeks on.
    assert f.coef["u"][1, 0] / extend.Q_SCALE == pytest.approx(0.0004, rel=0.02)
    t2 = t[-1] + np.arange(1, 14 * 12) * 7200
    q2 = np.full(len(t2), 250.0)
    h2 = (t2 - extend.EPOCH) / 3600
    w2 = lambda n: np.radians(extend.SPEEDS[n]) * h2  # noqa: E731
    want = 0.1 + 0.0004 * 250 + 0.8 * np.cos(w2("M2") - 1.0) + 0.3 * np.cos(w2("K1") + 0.5) + 0.05 * np.cos(w2("M4"))
    got = f.predict(t2, q2)["u"][:, 0]
    assert np.abs(got - want).max() < 0.01


def test_the_extension_joins_the_forecast_without_a_jump():
    from fdmr_plugins.fvcom import extend

    pred = {"u": np.full((10, 2), 1.0)}
    out = extend.join({"u": np.array([1.5, 0.5])}, {"u": np.array([1.0, 1.0])}, pred, np.arange(10) * 1.0, blend_h=6)
    assert out["u"][0].tolist() == [1.5, 0.5] and out["u"][6].tolist() == [1.0, 1.0] and out["u"][9].tolist() == [1.0, 1.0]
    assert out["u"][3].tolist() == pytest.approx([1.25, 0.75])


def test_a_saved_fit_predicts_the_same(tmp_path):
    from fdmr_plugins.fvcom import extend

    t = np.arange(0, 60 * 86_400, 7200) + 1_760_000_000
    f = extend.fit(t, np.full(len(t), 100.0) + (t % 86_400) / 1000, {"u": np.cos(t / 9000.0)[:, None], "level": np.sin(t / 7000.0)[:, None]})
    f.save(tmp_path / "fit.npz")
    g = extend.Fit.load(tmp_path / "fit.npz")
    assert g.names == f.names and g.t1 == f.t1
    tt, qq = t[:5] + 1e6, np.full(5, 120.0)
    assert np.allclose(g.predict(tt, qq)["u"], f.predict(tt, qq)["u"])


def test_the_recent_offset_is_the_fits_mean_miss():
    from fdmr_plugins.fvcom import extend

    t = np.arange(0, 60 * 86_400, 7200) + 1_760_000_000
    h = (t - extend.EPOCH) / 3600
    y = 0.5 * np.cos(np.radians(extend.SPEEDS["M2"]) * h)
    f = extend.fit(t, np.zeros(len(t)), {"level": y[:, None]})
    recent = t[-36:]
    obs = y[-36:, None] + 0.3  # the sea has risen 0.3 m since
    off = extend.anomaly(f, recent, np.zeros(36), {"level": obs})
    assert off["level"][0] == pytest.approx(0.3, abs=0.01)


def test_the_outflow_correction_in_a_channel_is_q_over_the_cross_section():
    from fdmr_plugins.fvcom import correct

    fine = grid_mesh(nx=40, ny=6, d=50.0)  # 1950 m long, 250 m wide; depth 5 m + 1 m per 100 m north
    fine.depth = np.full(len(fine.x), 4.0)
    c = mesh.Coarse(fine_node=np.arange(len(fine.x)), lon=fine.lon, lat=fine.lat, x=fine.x, y=fine.y, tri=fine.tri.copy(),
                    depth=fine.depth, el_owner=np.zeros(0, int), node_owner=np.zeros(0, int), el_area=np.zeros(0), node_area=np.zeros(0))
    nx = 40
    join = [[j * nx + nx - 1, (j + 1) * nx + nx - 1] for j in range(5)]  # the east end: water comes in here
    sea = [[j * nx, (j + 1) * nx] for j in range(5)]  # the west end: out to sea
    u, v = correct.unit_outflow(c, join, sea)
    inner = (fine.x > 200) & (fine.x < 1700)
    # 1 m3/s through 250 m x 4 m, westward.
    assert np.allclose(u[inner], -1 / (250 * 4), rtol=0.02)
    assert np.abs(v[inner]).max() < 1e-6


def test_a_running_mean_holds_its_last_full_window_at_the_ends():
    from fdmr_plugins.fvcom.correct import running_mean

    x = np.r_[np.full(50, 1.0), np.full(5, 100.0)]  # a spike in the last few samples
    m = running_mean(x, 20)
    assert m[0] == pytest.approx(1.0) and m[-1] == m[-11]  # held from the last full window
    assert running_mean(np.arange(5.0), 20).tolist() == [2.0] * 5


def test_the_tidal_mean_removes_the_tides():
    from fdmr_plugins.fvcom import extend
    from fdmr_plugins.fvcom.correct import tidal_mean

    t = np.arange(0, 30 * 86_400, 3600)
    h = t / 3600
    tide = 7000 * np.cos(np.radians(extend.SPEEDS["M2"]) * h) + 3000 * np.cos(np.radians(extend.SPEEDS["K1"]) * h)
    net = 250 + 100 * np.sin(2 * np.pi * t / (14.77 * 86_400))  # spring-neap filling and draining
    m = tidal_mean(net + tide, 1.0)
    inner = slice(80, -80)
    assert np.abs(m[inner] - net[inner]).max() < 25


def test_misfits_spread_through_the_water_not_across_land():
    from fdmr_plugins.fvcom import correct

    # A U of water: two arms joined at the east end, land between them.
    fine = grid_mesh(nx=20, ny=11, d=100.0)
    keep = ~((fine.x[fine.tri].mean(axis=1) < 1500) & (np.abs(fine.y[fine.tri].mean(axis=1) - 500) < 300))
    tri = fine.tri[keep]
    c = mesh.Coarse(fine_node=np.arange(len(fine.x)), lon=fine.lon, lat=fine.lat, x=fine.x, y=fine.y, tri=tri,
                    depth=np.full(len(fine.x), 4.0), el_owner=np.zeros(0, int), node_owner=np.zeros(0, int), el_area=np.zeros(0), node_area=np.zeros(0))
    south, north = 0, 10 * 20  # the west ends of the two arms, 1000 m apart across the land
    d = correct.water_distances(c, [south, north])
    # Through the water the way round is far longer than the 1000 m across.
    assert d[0, north] > 2500 and d[0, south] == 0
    corr = correct.spread(d, np.array([2.0, -1.0]))
    # Each arm's west end follows its own station.
    # (the station round the U still counts a little: 5% here)
    assert corr[south] == pytest.approx(2.0, abs=0.15) and corr[north] == pytest.approx(-1.0, abs=0.15)
    # A station with no misfit that day is left out.
    assert np.allclose(correct.spread(d, np.array([2.0, np.nan]))[[south, north]], 2.0)


def test_the_flow_across_a_meshs_edges_is_velocity_times_length_times_depth():
    """fdmr_plugins.fvcom.flux (#58): 0.5 m/s westward through the 250 m west end,
    4 m deep, is 500 m3/s out of the mesh; the sum over the edges is the old
    edge-by-edge loop's, exactly."""
    from fdmr_plugins.fvcom import flux

    fine = grid_mesh(nx=40, ny=6, d=50.0)
    fine.depth = np.full(len(fine.x), 4.0)
    c = mesh.Coarse(fine_node=np.arange(len(fine.x)), lon=fine.lon, lat=fine.lat, x=fine.x, y=fine.y, tri=fine.tri.copy(),
                    depth=fine.depth, el_owner=np.zeros(0, int), node_owner=np.zeros(0, int), el_area=np.zeros(0), node_area=np.zeros(0))
    nx = 40
    west = [[j * nx, (j + 1) * nx] for j in range(5)]
    n = len(fine.x)
    rng = np.random.default_rng(3)
    hours = {0: {"u": np.full(n, -0.5), "v": np.zeros(n), "level": np.zeros(n)},
             3600: {"u": rng.normal(size=n), "v": rng.normal(size=n), "level": rng.normal(scale=0.3, size=n)}}
    ts, q = flux.mesh_outflow(c, west, hours)
    assert list(ts) == [0, 3600] and q[0] == pytest.approx(0.5 * 250 * 4)
    en = flux.edge_normals(c, west)
    old = 0.0
    d = hours[3600]
    for a, b, nxx, nyy in en:  # the loop bay.mesh_outflow used to run
        a, b = int(a), int(b)
        u, v = (d["u"][a] + d["u"][b]) / 2, (d["v"][a] + d["v"][b]) / 2
        h = (c.depth[a] + d["level"][a] + c.depth[b] + d["level"][b]) / 2
        old += (u * nxx + v * nyy) * max(h, 0.0)
    assert q[1] == old


def test_a_tidal_mean_compared_as_one_has_no_held_ends():
    # #71: within 36.5 h of either end no full tidal window fits; there the
    # values are missing, not the nearest full-window value held.
    import fdmr_py

    from fdmr_plugins.fvcom.correct import tidal_mean

    t = np.arange(24 * 4 * 10) / 4.0  # ten days at four an hour
    x = 50 + 20 * np.sin(2 * np.pi * t / 12.42) + t / 10
    held, missing = tidal_mean(x, 4.0), tidal_mean(x, 4.0, edges="missing")
    e = fdmr_py.godin_edge(4.0)
    assert e == 146  # 36.5 hours
    assert np.isnan(missing[:e]).all() and np.isnan(missing[-e:]).all()
    assert np.isfinite(missing[e:-e]).all()
    assert np.array_equal(missing[e:-e], held[e:-e])
    with pytest.raises(ValueError):
        tidal_mean(x, 4.0, edges="trimmed")


def layered_file(tmp_path, n_nodes: int, rng) -> tuple:
    """A small FVCOM-like field file: 20 even sigma layers of temperature and salinity."""
    p = tmp_path / "layers.nc"
    sal = rng.uniform(5, 32, size=(1, 20, n_nodes)).astype("<f4")
    temp = rng.uniform(8, 20, size=(1, 20, n_nodes)).astype("<f4")
    siglev = -np.repeat(np.linspace(0, 1, 21)[:, None], n_nodes, axis=1).astype("<f4")
    with h5py.File(p, "w") as f:
        f.create_dataset("time", data=np.array([4.3e8]))
        f.create_dataset("temp", data=temp, chunks=(1, 10, n_nodes))
        f.create_dataset("salinity", data=sal, chunks=(1, 10, n_nodes))
        f.create_dataset("siglev", data=siglev)
    return p, temp, sal


def test_published_layers_average_to_the_depth_mean_exactly(tmp_path):
    from fdmr_plugins.fvcom import fields

    fine = grid_mesh()
    c = mesh.coarsen(fine, np.ones(len(fine.tri), bool), k=2.0, min_m=150.0, max_m=1000.0)
    p, temp, sal = layered_file(tmp_path, len(fine.x), np.random.default_rng(5))
    sigma = fields.sigma_interfaces(p)
    assert np.allclose(sigma, np.linspace(0, 1, 21))
    layout = read_layout(p, ("time", "temp", "salinity"))
    lo, hi = layout.span(fields.QUALITY_VARS)
    block = p.read_bytes()[lo:hi]
    thirds = np.array([0.0, 1 / 3, 2 / 3, 1.0])
    out = fields.layers_of(layout, block, lo, c, sigma, thirds)
    assert out["salinity_layers"].shape == (3, len(c.x))
    assert np.allclose(out["layer_bounds"], thirds)
    for name, raw in (("salinity", sal), ("temperature", temp)):
        depth_mean = mesh.node_mean(c, raw[0].mean(axis=0))  # as fields.hour makes the depth-averaged field
        assert np.allclose(out[f"{name}_layers"].mean(axis=0), depth_mean, atol=1e-4)
    # The surface layer is the mean of NOAA's top six layers and a third of the seventh.
    top = (sal[0, :6].sum(axis=0) * 0.05 + sal[0, 6] * (1 / 3 - 0.3)) / (1 / 3)
    assert np.allclose(out["salinity_layers"][0], mesh.node_mean(c, top), atol=1e-4)


def test_the_corrections_move_every_layer_and_keep_the_depth_mean():
    from fdmr_plugins.fvcom import correct

    fine = grid_mesh(nx=10, ny=5, d=100.0)
    n = len(fine.x)
    c = mesh.Coarse(fine_node=np.arange(n), lon=fine.lon, lat=fine.lat, x=fine.x, y=fine.y, tri=fine.tri,
                    depth=np.full(n, 4.0), el_owner=np.zeros(0, int), node_owner=np.zeros(0, int), el_area=np.zeros(0), node_area=np.zeros(0))
    bounds = np.array([0.0, 1 / 3, 2 / 3, 1.0], dtype=np.float32)
    layered = np.stack([np.full(n, 10.0), np.full(n, 14.0), np.full(n, 18.0)]).astype(np.float32)  # salty at the bed
    hours = {DAY + h * 3600: {"salinity": layered.mean(axis=0), "salinity_layers": layered.copy(), "layer_bounds": bounds}
             for h in range(24)}
    # A station says the water is 2 psu saltier: every layer moves by 2, the stratification stays.
    dist = correct.water_distances(c, [0])
    out, _ = correct.station_correction(dict(hours), sorted(hours), [DAY], "salinity", [0], dist, [{"site": "s", "name": "s"}],
                                        np.array([[16.0]]))
    for h in out.values():
        assert np.allclose(h["salinity"], 16.0, atol=1e-4)
        assert np.allclose(h["salinity_layers"], layered + 2.0, atol=1e-4)
    # A station saying the water is fresh (0.5 psu): the mean goes there, and no layer below zero.
    fresh, _ = correct.station_correction(dict(hours), sorted(hours), [DAY], "salinity", [0], dist, [{"site": "s", "name": "s"}],
                                          np.array([[0.5]]))
    for h in fresh.values():
        assert h["salinity_layers"].min() >= 0.0
        assert np.allclose(h["salinity_layers"].mean(axis=0), h["salinity"], atol=1e-4)
    # The network (one layer) meets the layers at the join: at the crossing's node every layer
    # takes the network's value (the well-mixed profile); further off, NOAA's stratification stays.
    series = {"salinity": (np.array([DAY, DAY + 86_400.0]), np.array([[5.0], [5.0]]))}
    correct.seam(out, c, [0], series, 450.0)
    h = out[DAY]
    assert np.allclose(h["salinity_layers"][:, 0], 5.0, atol=1e-4)
    assert np.allclose(h["salinity_layers"].mean(axis=0), h["salinity"], atol=1e-4)
    far = n - 1
    assert np.allclose(h["salinity_layers"][:, far], layered[:, far] + 2.0, atol=1e-4)


def test_an_island_stays_out_of_the_coarse_water():
    fine = grid_mesh(30, 30)
    # A hole in the water, 3 x 3 cells in the middle: an island in NOAA's mesh.
    cx, cy = fine.x[fine.tri].mean(axis=1), fine.y[fine.tri].mean(axis=1)
    island = (cx > 1300) & (cx < 1600) & (cy > 1300) & (cy < 1600)
    fine = mesh.Fine(fine.x, fine.y, fine.lon, fine.lat, fine.tri[~island], fine.depth, fine.node_area)
    c = mesh.coarsen(fine, np.ones(len(fine.tri), bool), k=4.0, min_m=300.0, max_m=1000.0)
    inside = mesh.Locator(c.x, c.y, c.tri).find(np.array([1450.0]), np.array([1450.0]))
    assert inside[0] < 0
    # The island's shore keeps nodes all round it.
    assert len(mesh.boundary_pieces(c.tri, c.x, c.y)) == 2


def test_land_the_region_names_is_cut_out():
    fine = grid_mesh(30, 30)
    ring = [[fine.lon.min() + 0.013, fine.lat.min() + 0.013], [fine.lon.min() + 0.016, fine.lat.min() + 0.013],
            [fine.lon.min() + 0.016, fine.lat.min() + 0.016], [fine.lon.min() + 0.013, fine.lat.min() + 0.016]]
    land = mesh.on_land(fine, [ring])
    assert 0 < land.sum() < 30
    c = mesh.coarsen(fine, ~land, k=4.0, min_m=300.0, max_m=1000.0)
    assert mesh.Locator(c.x, c.y, c.tri).find(np.array([1450.0]), np.array([1450.0]))[0] < 0


def test_narrow_water_keeps_noaas_own_nodes():
    # A wide basin with a channel two cells wide winding off it: coarse
    # spacing far wider than the channel would break it off.
    fine = grid_mesh(40, 40, 50.0)
    cx, cy = fine.x[fine.tri].mean(axis=1), fine.y[fine.tri].mean(axis=1)
    basin = cy < 800
    channel = (np.abs(cx - (1000 + 300 * np.sin(cy / 300))) < 50) & (cy >= 800)
    keep = basin | channel
    c0 = mesh.coarsen(fine, keep, k=8.0, min_m=300.0, max_m=1000.0)
    lost0 = sum(a for _, a in mesh.missed_pieces(fine, keep, c0.x, c0.y, c0.tri))
    report: list = []
    c = mesh.coarsen(fine, keep, k=8.0, min_m=300.0, max_m=1000.0, native_m2=10_000.0, report=report)
    lost = sum(a for _, a in mesh.missed_pieces(fine, keep, c.x, c.y, c.tri))
    assert lost0 > 50_000 and lost < 0.2 * lost0
    assert report and c.lat.max() > fine.lat[fine.tri[channel]].max() - 0.002  # it reaches the channel's head
    # Every node gets a current, those on NOAA's own nodes too.
    assert not np.isnan(mesh.element_mean(c, np.ones(len(fine.tri)))).any()


def wind_record(days: int = 365, memory_h: float = 12.0, seed: int = 5):
    """Two-hourly synthetic record: a tide plus a current that follows the
    wind's pseudo-stress remembered over memory_h, and the wind itself."""
    from fdmr_plugins.fvcom import extend

    rng = np.random.default_rng(seed)
    t = np.arange(0, days * 86_400, 7200) + 1_760_000_000
    # A wind that turns and changes over days: alongshore (north-south) mostly.
    slow = np.cumsum(rng.normal(0, 0.6, len(t)))
    slow -= np.convolve(slow, np.ones(60) / 60, mode="same")
    wind_u, wind_v = 0.3 * slow, -4.0 + slow
    s = extend.remembered(t, extend.pseudo_stress(wind_u, wind_v), memory_h)
    h = (t - extend.EPOCH) / 3600
    tide = 0.6 * np.cos(np.radians(extend.SPEEDS["M2"]) * h)
    u = tide + 0.002 * s[:, 1] + rng.normal(0, 0.01, len(t))  # 0.2 m/s for a 10 m/s wind
    return t, np.column_stack([wind_u, wind_v]), u, s


def test_the_remembered_stress_follows_a_slab_with_friction():
    from fdmr_plugins.fvcom import extend

    t = np.arange(0, 200) * 3600.0
    s = np.zeros((200, 2))
    s[10:, 0] = 1.0  # the wind comes on at hour 10
    r = extend.remembered(t, s, 12.0)
    assert r[9, 0] == 0
    # One memory after it starts, 1 - 1/e of the way; long after, all the way.
    assert r[22, 0] == pytest.approx(1 - np.exp(-1), abs=0.03)
    assert r[-1, 0] == pytest.approx(1.0, abs=1e-4)


def test_the_fit_finds_the_winds_drift_and_the_held_out_weeks_show_it():
    from fdmr_plugins.fvcom import extend

    t, wind, u, s = wind_record()
    stress = extend.pseudo_stress(wind[:, 0], wind[:, 1])
    f = extend.fit(t, np.zeros(len(t)), {"u": u[:, None]}, wind=stress, memory_h=12.0)
    assert f.has_wind and f.coef["u"][3, 0] / extend.S_SCALE == pytest.approx(0.002, rel=0.05)
    assert f.skill["u"][0] > 0.98
    check = extend.held_out(t, np.zeros(len(t)), {"u": u[:, None]}, stress, 12.0, test_days=28)
    assert check["u"]["with_wind"] > check["u"]["without_wind"] + 0.05


def test_a_fit_with_the_wind_saves_and_predicts_its_mean_without_one(tmp_path):
    from fdmr_plugins.fvcom import extend

    t, wind, u, s = wind_record(days=60)
    f = extend.fit(t, np.zeros(len(t)), {"u": u[:, None]}, wind=extend.pseudo_stress(wind[:, 0], wind[:, 1]), memory_h=12.0)
    f.save(tmp_path / "fit.npz")
    g = extend.Fit.load(tmp_path / "fit.npz")
    assert g.memory_h == 12.0 and np.allclose(g.wind_mean, f.wind_mean)
    tt, qq = t[:5] + 1e6, np.zeros(5)
    assert np.allclose(g.predict(tt, qq)["u"], f.predict(tt, qq, np.tile(f.wind_mean, (5, 1)))["u"])
    assert np.allclose(g.predict(tt, qq, s[:5])["u"], f.predict(tt, qq, s[:5])["u"])


def test_past_the_wind_forecast_the_regressor_relaxes_to_the_mean():
    from fdmr_plugins.fvcom import extend
    from fdmr_runner import bay

    t, wind, u, s = wind_record(days=60)
    f = extend.fit(t, np.zeros(len(t)), {"u": u[:, None]}, wind=extend.pseudo_stress(wind[:, 0], wind[:, 1]), memory_h=12.0)
    held_t = np.arange(48) * 3600.0 + 1_800_000_000
    ahead_t = held_t[-1] + np.arange(1, 300) * 3600.0
    held = np.tile([0.0, -12.0], (48, 1))  # a strong northerly in NOAA's hours
    ahead = np.full((len(ahead_t), 2), np.nan)
    ahead[:24] = [0.0, -12.0]  # the forecast holds it a day more, then has nothing
    r = bay.wind_series(f, held, ahead, held_t, ahead_t)
    assert r[47 + 24, 1] < -100  # still the northerly's stress
    assert r[-1] == pytest.approx(f.wind_mean, abs=1.0)  # long after: the mean


def test_levels_are_compared_about_their_own_means():
    from fdmr_runner.bay import compare_levels

    h = np.arange(200)
    tide = 0.8 * np.sin(2 * np.pi * h / 12.42)
    r = compare_levels(tide + 0.9, 1.1 * tide + 2.4)  # another datum, a tide 10% larger
    assert r["hours"] == 200 and r["correlation"] == pytest.approx(1.0, abs=1e-6)
    assert r["measured_sd"] == pytest.approx(1.1 * r["model_sd"], rel=1e-3)
    assert r["mean_difference"] == pytest.approx(-1.5, abs=0.01)
    assert compare_levels(tide[:10], tide[:10]) == {"hours": 10}


def test_the_radar_check_scores_each_region_apart():
    from fdmr_adapters.hfradar import Currents
    from fdmr_runner.bay import currents_check

    fine = grid_mesh(30, 30)
    c = mesh.coarsen(fine, np.ones(len(fine.tri), bool), k=2.0, min_m=150.0, max_m=1000.0)
    t0 = 1_800_000_000
    ts = t0 + 3600 * np.arange(48)
    lat = np.array([c.lat.min() + 0.005, c.lat.max() - 0.005])
    lon = np.array([c.lon.min() + 0.005, c.lon.max() - 0.005])
    rng = np.random.default_rng(2)
    u = rng.normal(0, 0.3, (48, 2, 2))
    v = rng.normal(0, 0.3, (48, 2, 2))
    hours = {}
    for i, tt in enumerate(ts):
        uu, vv = np.zeros(len(c.x)), np.zeros(len(c.x))
        for iy in range(2):
            for ix in range(2):
                k = int(np.argmin(np.hypot(c.lon - lon[ix], c.lat - lat[iy])))
                # The west cells' currents are the radar's; the east cells' turned a quarter turn.
                uu[k], vv[k] = (u[i, iy, ix], v[i, iy, ix]) if ix == 0 else (-v[i, iy, ix], u[i, iy, ix])
        hours[int(tt)] = {"u": uu, "v": vv}
    radar = Currents(ts.astype(float), lat, lon, u, v)
    mid = float(c.lon.mean())
    cc = {"name": "test", "server": "s", "dataset": "d", "box": [0, 90, -180, 180], "near_m": 400.0,
          "regions": [{"name": "west", "box": [-90, 90, -180, mid]}, {"name": "east", "box": [-90, 90, mid, 180]}]}
    r = currents_check({}, c, hours, int(ts[-1]), radar=radar, cc=cc)
    west, east = r["regions"]
    assert r["name"] == "test" and west["cells"] == 2 and east["cells"] == 2
    assert west["correlation"] == pytest.approx(1.0) and west["veering_deg"] == pytest.approx(0.0, abs=1e-6)
    assert east["veering_deg"] == pytest.approx(90.0, abs=1e-6)


def test_the_source_values_before_a_correction_go_in_the_quality_file(tmp_path):
    # NOAA's own salinity and temperature beside ours, for the ledger (#103).
    fdmr_py = pytest.importorskip("fdmr_py")
    from fdmr_plugins.fvcom import fields as ff

    t0, n = 86_400 * 20_000, 3
    one = lambda v: np.full(n, v, dtype=np.float32)  # noqa: E731
    hours = {t0 + h * 3600: {"u": one(0.1), "v": one(0.0), "level": one(1.0), "temperature": one(15.0), "salinity": one(20.0),
                             "temperature_source": one(16.0), "salinity_source": one(22.0)} for h in range(3)}
    days, _ = ff.write_days(hours, "bay", tmp_path, t0, t0 + 3 * 3600)
    got = {name: vals for name, _, vals in fdmr_py.read_field_file(str(tmp_path / f"{days[0]}.quality.fdf"))[7]}
    assert set(got) == {"temperature", "salinity", "temperature_source", "salinity_source"}
    assert abs(got["salinity_source"][0] - 22.0) < 0.01 and abs(got["temperature"][0] - 15.0) < 0.01


def test_the_surface_view_is_the_top_two_metres_or_the_top_layer():
    from fdmr_plugins.fvcom import fields as ff

    sigma = np.linspace(0, 1, 21)  # NOAA's 20 even layers
    w = ff.view_weights(sigma, np.array([10.0, 100.0, 1.0]), 2.0)
    assert np.allclose(w[0, :4], 0.25) and np.allclose(w[0, 4:], 0)  # 10 m deep: the top 4 half-metre layers
    assert w[1, 0] == pytest.approx(1.0) and np.allclose(w[1, 1:], 0)  # 100 m: the top layer (5 m) alone
    assert np.allclose(w[2], 1 / 20)  # 1 m deep: the whole column
    w = ff.view_weights(sigma, np.array([16.0]), 2.0)  # the top 2 m of 16: layers of 0.8 m, two and a quarter of them
    assert np.allclose(w[0, :3], np.array([0.8, 0.8, 0.4]) / 2.0) and w.sum() == pytest.approx(1.0)


def test_the_views_follow_the_layers_and_keep_the_bed_layer():
    from fdmr_plugins.fvcom import fields as ff

    fine = grid_mesh(4, 4, 100.0)
    nt = len(fine.tri)
    c = mesh.Coarse(fine_node=np.arange(len(fine.x)), lon=fine.lon, lat=fine.lat, x=fine.x, y=fine.y, tri=fine.tri.copy(),
                    depth=fine.depth, el_owner=np.arange(nt) % len(fine.x), node_owner=np.arange(len(fine.x)),
                    el_area=mesh.tri_area(fine.x, fine.y, fine.tri), node_area=fine.node_area)
    sigma = np.linspace(0, 1, 21)
    # A current falling linearly from 1 m/s at the top layer to 0.05 at the bottom one, the same everywhere.
    prof = np.linspace(1.0, 0.05, 20)[:, None] * np.ones((1, nt))
    v = ff.views_of(prof, -prof, np.full(nt, 10.0), c, sigma, 2.0)
    owned = np.bincount(c.el_owner, minlength=len(c.x)) > 0
    assert np.allclose(v["u_views"][0][owned], prof[:4, 0].mean(), atol=1e-5)
    assert np.allclose(v["u_views"][1][owned], 0.05, atol=1e-5) and np.allclose(v["v_views"][1][owned], -0.05, atol=1e-5)


def test_salinity_near_the_bed_is_checked_against_bottom_sensors():
    import fdmr_py
    from fdmr_store import Store, Value
    from fdmr_runner import bay
    from fdmr_runner.delta import pst_midnight

    fine = grid_mesh(4, 4, 100.0)
    c = mesh.Coarse(fine_node=np.arange(len(fine.x)), lon=fine.lon, lat=fine.lat, x=fine.x, y=fine.y, tri=fine.tri.copy(),
                    depth=fine.depth, el_owner=np.zeros(len(fine.tri), int), node_owner=np.arange(len(fine.x)),
                    el_area=np.ones(len(fine.tri)), node_area=fine.node_area)
    n = len(c.x)
    now = pst_midnight(1_800_000_000) + 5 * 86_400
    t0 = now - 4 * 86_400
    hours = {t: {"salinity": np.full(n, 10.0, np.float32), "salinity_layers": np.stack([np.full(n, 8.0), np.full(n, 10.0), np.full(n, 12.0)])}
             for t in range(t0, now, 3600)}
    ec15 = fdmr_py.practical_salinity([1000.0 * k for k in range(1, 40)])
    ec = 1000.0 * (1 + int(np.argmin(np.abs(np.array(ec15) - 13.0))))  # a conductance of about 13 psu
    store = Store()
    store.put_values("cdec", "X", "specific_conductance_bottom", "uS/cm", [Value(t, ec) for t in range(t0, now, 3600)])
    st = {"source": "cdec", "site": "X", "name": "X", "lon": float(c.lon[5]), "lat": float(c.lat[5]),
          "conductance": ["specific_conductance", "specific_conductance_bottom"]}
    cfg = {"quality": {"stations": [st], "near_m": 2000.0}}
    import fdmr_store

    orig = fdmr_store.Store
    fdmr_store.Store = lambda _p: store  # the check opens the store by path
    store.close = lambda: None
    try:
        r = bay.bed_checks(cfg, c, hours, now, "mem")
    finally:
        fdmr_store.Store = orig
    assert r[0]["days"] >= 2 and r[0]["model_bed"] == pytest.approx(12.0)
    assert r[0]["bed_difference"] == pytest.approx(12.0 - r[0]["measured_bed"], abs=0.01) and abs(r[0]["measured_bed"] - 13.0) < 0.6
    assert r[0]["model_mean"] == pytest.approx(10.0)


def test_a_slough_cut_opens_only_the_near_bank_and_keeps_the_configured_mouth():
    from fdmr_runner.bay import add_cut_edges

    c = grid_mesh(nx=8, ny=3, d=50.0)
    mouth = [[7, 15], [15, 23]]
    edges = {"open": [[0, 8], [8, 16]], "delta": mouth}
    join = {"from": "delta", "cuts": [{"x": 165.0, "y": 99.0}, {"x": 350.0, "y": 45.0}]}
    result = add_cut_edges(c, edges, join, 150.0)
    assert result["delta"] == mouth + [[19, 20]]
    assert edges["delta"] == mouth


def test_side_inlets_carry_the_requested_flow_through_the_channel_and_out_to_sea():
    from fdmr_plugins.fvcom import correct, flux

    nx = 18
    c = grid_mesh(nx=nx, ny=3, d=50.0)
    c.depth[:] = 4.0
    sea = [[0, nx], [nx, 2 * nx]]
    # Two slough ports on opposite banks. A projected nodal velocity on a side
    # face need not reproduce the normal discharge that drove the FEM solve.
    join = [[15, 16], [2 * nx + 15, 2 * nx + 16]]
    raw = np.zeros(len(c.x), dtype=np.float32)
    level = np.ones_like(raw)
    d = {"u": raw, "v": raw, "level": level, "u_views": np.array([raw, raw + 0.25]),
         "v_views": np.array([raw, raw])}
    q = np.array([[140.0, 60.0]])
    times = np.array([0])
    out = correct.match_crossings(c, join, sea, np.array([[775., 0.], [775., 100.]]), {0: d}, times, times, q)
    u, v = out["data"][0]["u"], out["data"][0]["v"]
    # 200 m3/s through a 100 m wide channel under 5 m of water.
    assert np.allclose(u[c.x == 250.0], -0.4, atol=0.002)
    assert np.allclose(out["after"], q, atol=1e-4)
    assert flux.edge_flux(c, flux.edge_normals(c, sea), u, v, level).sum() == pytest.approx(200., abs=1e-4)
    land = [e for e in mesh.boundary_edges(c.tri).tolist() if e not in sea + join]
    assert np.allclose(flux.edge_flux(c, flux.edge_normals(c, land), u, v, level), 0., atol=1e-4)
    assert np.allclose(out["data"][0]["u_views"][1], u + 0.25)


def test_dry_crossing_cannot_silently_accept_nonzero_discharge():
    from fdmr_plugins.fvcom.correct import match_crossings

    c = grid_mesh(nx=4, ny=2)
    zero = np.zeros(len(c.x))
    d = {"u": zero, "v": zero, "level": zero - 10.0}
    with pytest.raises(ValueError, match="dry crossing"):
        match_crossings(c, [[3, 7]], [[0, 4]], np.array([[300., 50.]]), {0: d},
                        np.array([0]), np.array([0]), np.array([[1.]]))


def test_nonzero_network_flow_requires_a_mesh_face_for_that_crossing():
    from fdmr_plugins.fvcom.correct import match_crossings

    c = grid_mesh(nx=4, ny=2)
    zero = np.zeros(len(c.x))
    data = {0: {"u": zero, "v": zero, "level": zero}}
    points = np.array([[300., 50.], [150., 0.]])
    with pytest.raises(ValueError, match="no handoff edge"):
        match_crossings(c, [[3, 7]], [[0, 4]], points, data, np.array([0]), np.array([0]), np.array([[0., 2.]]))


@pytest.mark.parametrize("wet_bypass", [False, True])
def test_a_dry_barrier_cannot_carry_a_correction(wet_bypass):
    from fdmr_plugins.fvcom import correct, flux

    nx, ny = 9, 4
    c = grid_mesh(nx=nx, ny=ny, d=50.0)
    c.depth[:] = 1.0
    dry = (c.x >= 150) & (c.x <= 250)
    if wet_bypass:
        dry &= c.y <= 50  # two wet rows remain connected around the dry bank
    level = np.where(dry, -2., 0.)
    join = [[(j + 1) * nx - 1, (j + 2) * nx - 1] for j in range(ny - 1)]
    sea = [[j * nx, (j + 1) * nx] for j in range(ny - 1)]
    zero = np.zeros_like(level)
    args = (c, join, sea, np.array([[400., 75.]]), {0: {"u": zero, "v": zero, "level": level}},
            np.array([0]), np.array([0]), np.array([[100.]]))
    if not wet_bypass:
        with pytest.raises(ValueError, match="wet path to the open sea"):
            correct.match_crossings(*args)
        return
    result = correct.match_crossings(*args)
    u, v = result["data"][0]["u"], result["data"][0]["v"]
    assert np.all(u[dry] == 0) and np.all(v[dry] == 0)
    assert np.all(u[(c.x == 200) & ~dry] < 0)
    assert result["after"][0, 0] == pytest.approx(100., abs=1e-4)
    assert flux.edge_flux(c, flux.edge_normals(c, sea), u, v, level).sum() == pytest.approx(100., abs=1e-4)


def test_carry_anomaly_keeps_steric_level_and_spins_down_velocity_residuals():
    from fdmr_plugins.fvcom import extend

    hours_after = np.array([0.0, 12.0, 24.0, 120.0])
    pred = {"u": np.ones((4, 2), dtype=np.float32), "v": np.zeros((4, 2), dtype=np.float32), "level": np.full((4, 2), 0.5, dtype=np.float32)}
    off = {"u": np.array([0.4, -0.2], dtype=np.float32), "v": np.array([-0.3, 0.1], dtype=np.float32), "level": np.array([0.3, 0.25], dtype=np.float32)}

    got = extend.carry_anomaly(pred, off, hours_after, velocity_decay_h=12.0)
    # Level keeps its full steric offset across the entire 14-day window
    assert np.allclose(got["level"], np.array([[0.8, 0.75]] * 4))
    # At hours_after == 0, velocity offset is unattenuated for a continuous join; at 12 h it decays by 1/e
    assert np.allclose(got["u"][0], [1.4, 0.8], atol=1e-6)
    assert np.allclose(got["u"][1], [1.0 + 0.4 * np.exp(-1.0), 1.0 - 0.2 * np.exp(-1.0)], atol=1e-6)
    assert np.allclose(got["u"][3], [1.0 + 0.4 * np.exp(-10.0), 1.0 - 0.2 * np.exp(-10.0)], atol=1e-5)
    # None preserves legacy static offset
    static = extend.carry_anomaly(pred, off, hours_after, velocity_decay_h=None)
    assert np.allclose(static["u"], np.array([[1.4, 0.8]] * 4))
    with pytest.raises(ValueError, match="velocity_decay_h"):
        extend.carry_anomaly(pred, off, hours_after, velocity_decay_h=-1.0)
