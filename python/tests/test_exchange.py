"""Tidal exchange at an estuary's mouth (fdmr_runner.exchange, issue #110)."""

import json

import numpy as np
import pytest

fdmr_py = pytest.importorskip("fdmr_py")
if not hasattr(fdmr_py, "MeshParcels"):
    pytest.skip("fdmr_py built without the mesh tracer", allow_module_level=True)

from fdmr_runner import exchange  # noqa: E402

T = 12.4206 * 3600  # M2
T0 = 1_800_000_000 // 86_400 * 86_400


def channel_reach(tmp_path, amplitude: float, drift: float, days: int = 4):
    """A straight channel 2 km long and 400 m wide, its estuary west of x =
    1000 m and its open sea at the east end, the current east (out) at
    `drift` plus a tide of `amplitude` m/s; published as a mesh reach."""
    nx, ny, d = 21, 5, 100.0
    xs, ys = np.meshgrid(np.arange(nx) * d, np.arange(ny) * d)
    x, y = xs.ravel(), ys.ravel()
    tri = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, e = j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i
            tri += [[a, b, c], [a, c, e]]
    open_ = [[j * nx + nx - 1, (j + 1) * nx + nx - 1] for j in range(ny - 1)]
    lon, lat = -122.0 + x / 88_000.0, 38.0 + y / 111_000.0
    pub = tmp_path / "published" / "latest"
    (pub / "geometry").mkdir(parents=True)
    (pub / "bay").mkdir()
    geo = {"reach": "bay", "dims": 2, "lon": lon.tolist(), "lat": lat.tolist(), "x": x.tolist(), "y": y.tolist(),
           "depth_m": [10.0] * len(x), "triangles": tri, "edges": {"open": open_}, "diffusivity_m2s": [0.0] * len(x)}
    (pub / "geometry" / "bay.json").write_text(json.dumps(geo))
    names = []
    for k in range(days):
        t0 = T0 + k * 86_400
        t = t0 + 3600 * np.arange(24)
        u = drift + amplitude * np.sin(2 * np.pi * (t - T0) / T)
        n = len(x)
        name = f"2027-01-{k + 1:02d}"
        fdmr_py.write_field_file(str(pub / "bay" / f"{name}.fdf"), "bay", 2, n, 1, 24, t0, 3600,
                                 [("u", "m/s", False, np.repeat(u, n).tolist()), ("v", "m/s", False, [0.0] * (24 * n)),
                                  ("level", "m", False, [0.0] * (24 * n))])
        names.append(name)
    (pub / "reach.json").write_text(json.dumps({"id": "bay", "time": {"days": names}}))
    cfg = {"mouth": {"line": [[float(lon[10]), 37.99], [float(lon[10]), 38.01]], "inside": [float(lon[5]), float(lat[2 * nx])]},
           "return": {"parcels_per_ebb": 200, "floods": 2}, "catchment": {"lags_h": [3, 6], "parcels_per_flood": 100, "days": 4}}
    return pub, cfg, (lon, lat)


def test_an_estuary_splits_in_two_at_its_mouth(tmp_path):
    pub, cfg, (lon, lat) = channel_reach(tmp_path, 0.05, 0.0)
    m = exchange.Mesh(pub)
    a, b = m.lonlat_to_xy(*cfg["mouth"]["line"][0]), m.lonlat_to_xy(*cfg["mouth"]["line"][1])
    side = exchange.sides(m, a, b, m.lonlat_to_xy(*cfg["mouth"]["inside"]))
    cx = m.x[m.tri].mean(axis=1)
    assert side[cx < 950].all() and not side[cx > 1050].any()


def test_a_pure_tide_brings_the_ebb_back_and_a_strong_drift_does_not(tmp_path, monkeypatch):
    monkeypatch.setattr(exchange.time, "time", lambda: T0 + 4 * 86_400)
    pub, cfg, _ = channel_reach(tmp_path / "tide", 0.05, 0.0)
    tide = exchange.run(cfg, pub)
    assert len(tide["tides"]) >= 3
    assert all(r["returned"][0] > 0.95 for r in tide["tides"])
    # Out at 4 cm/s besides: the ebb's water leaves by the open sea, 1 km off, before the flood can bring it back.
    pub, cfg, _ = channel_reach(tmp_path / "drift", 0.05, 0.04)
    gone = exchange.run(cfg, pub)
    assert gone["tides"] and all(r["returned"][-1] < 0.5 for r in gone["tides"])
    # Where the flood's water was before it crossed, in a pure tide u = U sin(wt): at x = 1000 + (U/w)(cos wt
    # - cos w(t - L)), weighted by the flow in. Three hours back (about a quarter cycle) its mean lies (U/w) pi/4,
    # about 280 m, seaward of the line; half a cycle back, on the line.
    c = tide["catchment"]
    m = exchange.Mesh(tmp_path / "tide" / "published" / "latest")
    uw = 0.05 * T / (2 * np.pi)
    for lag, want in (("3", 1000 + uw * np.pi / 4 * np.sin(2 * np.pi * 3 * 3600 / T)), ("6", 1000.0)):
        share = np.array([s for _, s in c["share"][lag]])
        x = np.array([m.x[k] for k, _ in c["share"][lag]])
        assert share.sum() + c["beyond_open_sea"][lag] == pytest.approx(1.0, abs=1e-3)
        assert abs((share * x).sum() / share.sum() - want) < 90, lag


def test_the_waters_age_is_how_long_since_it_left_the_sea(tmp_path, monkeypatch):
    monkeypatch.setattr(exchange.time, "time", lambda: T0 + 4 * 86_400)
    # A steady 2 cm/s in from the sea, no tide: water at x took (2000 - x) / 0.02 s to get there.
    pub, cfg, (lon, lat) = channel_reach(tmp_path, 0.0, -0.02)
    w, e = float(lon.min()) - 0.001, float(lon[10])
    cfg["bays"] = [{"name": "the estuary", "polygon": [[w, 37.99], [e, 37.99], [e, 38.01], [w, 38.01]]}]
    cfg["age"] = {"parcels_per_bay": 300}
    out = exchange.run(cfg, pub)
    a = out["age"][0]
    assert a["from_sea"] == pytest.approx(1.0) and a["older_than_record"] == 0
    # Seeded by volume over x = 0..1000 m: ages 1000/0.02 to 2000/0.02 s, 0.58 to 1.16 days, the median 0.87.
    assert a["age_from_sea_days"]["median"] == pytest.approx(1500 / 0.02 / 86_400, abs=0.05)
    assert out["salinity_check"] == []  # no quality files published here


def test_a_line_where_a_coastal_reach_takes_over_is_the_sea_for_these_runs(tmp_path, monkeypatch):
    # The Bay mesh cut where the coast carries on (#113): its sea edge is a handoff, named in exchange.toml `sea`.
    monkeypatch.setattr(exchange.time, "time", lambda: T0 + 4 * 86_400)
    pub, cfg, _ = channel_reach(tmp_path / "drift", 0.05, 0.04)
    gp = pub / "geometry" / "bay.json"
    g = json.loads(gp.read_text())
    g["edges"] = {"coast": g["edges"]["open"], "open": []}
    gp.write_text(json.dumps(g))
    gone = exchange.run({**cfg, "sea": ["open", "coast"]}, pub)
    as_open = exchange.run(cfg, channel_reach(tmp_path / "open", 0.05, 0.04)[0])
    assert gone["tides"] and all(r["returned"][-1] < 0.5 for r in gone["tides"])
    assert [r["returned"] for r in gone["tides"]] == [r["returned"] for r in as_open["tides"]]
    assert gone["catchment"]["beyond_open_sea"] == as_open["catchment"]["beyond_open_sea"]
    assert max(gone["catchment"]["from_other_reach"].values()) == 0  # not another reach's water
    m = exchange.Mesh(pub)
    m.as_sea(["open", "coast"])
    assert "coast" not in m.edges and len(m.edges["open"]) == len(g["edges"]["coast"])


def strip_reach(pub, reach: str, x0: float, nx: int, edges: dict, amplitude: float, drift: float, days: int = 4):
    """A straight channel from x0, `nx` nodes 100 m apart and 400 m wide,
    published as mesh reach `reach` in `pub` with edge sets `edges` (names:
    "west" or "east" for an end); the current as `channel_reach`'s."""
    d, ny = 100.0, 5
    xs, ys = np.meshgrid(x0 + np.arange(nx) * d, np.arange(ny) * d)
    x, y = xs.ravel(), ys.ravel()
    tri = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a, b, c, e = j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i
            tri += [[a, b, c], [a, c, e]]
    end = {"west": [[j * nx, (j + 1) * nx] for j in range(ny - 1)],
           "east": [[j * nx + nx - 1, (j + 1) * nx + nx - 1] for j in range(ny - 1)]}
    lon, lat = -122.0 + x / 88_000.0, 38.0 + y / 111_000.0
    (pub / "geometry").mkdir(parents=True, exist_ok=True)
    (pub / reach).mkdir()
    geo = {"reach": reach, "dims": 2, "lon": lon.tolist(), "lat": lat.tolist(), "x": x.tolist(), "y": y.tolist(),
           "depth_m": [10.0] * len(x), "triangles": tri, "edges": {k: end[v] for k, v in edges.items()},
           "diffusivity_m2s": [0.0] * len(x)}
    (pub / "geometry" / f"{reach}.json").write_text(json.dumps(geo))
    names = []
    for k in range(days):
        t0 = T0 + k * 86_400
        t = t0 + 3600 * np.arange(24)
        u = drift + amplitude * np.sin(2 * np.pi * (t - T0) / T)
        n = len(x)
        name = f"2027-01-{k + 1:02d}"
        fdmr_py.write_field_file(str(pub / reach / f"{name}.fdf"), reach, 2, n, 1, 24, t0, 3600,
                                 [("u", "m/s", False, np.repeat(u, n).tolist()), ("v", "m/s", False, [0.0] * (24 * n)),
                                  ("level", "m", False, [0.0] * (24 * n))])
        names.append(name)
    (pub / "reach.json").write_text(json.dumps({"id": reach, "time": {"days": names}}))
    return lon, lat


def test_water_past_the_join_comes_back_when_the_coast_is_run_too(tmp_path, monkeypatch):
    # #161: a bay 2 km long (its mouth at x = 1000 m) cut where a coast 4 km long takes over. The tide carries
    # each ebb's water about 2.8 km out, past the cut: on the bay alone it has left for good, joined it comes back.
    monkeypatch.setattr(exchange.time, "time", lambda: T0 + 4 * 86_400)
    bay, coast = tmp_path / "bay", tmp_path / "coast"
    lon, lat = strip_reach(bay, "bay", 0.0, 21, {"coast": "east"}, 0.2, 0.0)
    strip_reach(coast, "coast", 2000.0, 41, {"bay": "west", "open": "east"}, 0.2, 0.0)
    cfg = {"mouth": {"line": [[float(lon[10]), 37.99], [float(lon[10]), 38.01]], "inside": [float(lon[5]), float(lat[2 * 21])]},
           "sea": ["open", "coast"], "join": ["coast"], "return": {"parcels_per_ebb": 200, "floods": 2},
           "catchment": {"lags_h": [3], "parcels_per_flood": 50, "days": 4},
           "bays": [{"name": "the inner half", "polygon": [[-122.001, 37.99], [float(lon[5]), 37.99], [float(lon[5]), 38.01],
                                                          [-122.001, 38.01]]}],
           "timescales": {"spacing_m": 200.0, "per_point": 4, "min_days": 1.5}}
    out = exchange.run(cfg, bay, joined={"coast": coast})
    assert out["joined"] == ["coast"]
    tides = [r for r in out["tides"] if "returned_alone" in r]
    assert len(tides) >= 3
    for r in tides:
        assert r["returned"][0] > r["returned_alone"][0] + 0.2, r
    # The same water's time in the bay: it leaves on each ebb and comes back on the flood, so its exposure time
    # (all its time inside) is several times its residence time (until it first leaves).
    ts = out["timescales"]
    assert [t["tide"] for t in ts["tides"]] == ["spring", "neap"]
    est = ts["tides"][0]["estuary"]
    assert est["parcels"] == ts["tides"][0]["parcels"] and est["returned"] > 0.5, est
    assert est["return_coefficient"] > 0.3, est
    assert est["exposure_days"]["median"] > est["residence_days"]["median"], est
    pts = ts["tides"][0]["points"]
    assert pts and all(len(p) == len(ts["point_fields"]) for p in pts)
    assert ts["tides"][0]["bays"][0]["bay"] == "the inner half"
    # On the bay alone the same release cannot come back past the cut: no exposure after it first leaves.
    alone = exchange.run({**cfg, "join": []}, bay, joined={"coast": coast})
    assert alone["joined"] == []
    assert alone["timescales"]["tides"][0]["estuary"]["return_coefficient"] < est["return_coefficient"]


def test_the_waters_age_reaches_back_into_the_archive(tmp_path, monkeypatch):
    # #167: a steady 2 mm/s in from the sea takes 8.7 days to bring water 1.5 km in, more than the 4 days
    # published. The reach's runner keeps a nowcast every 2 hours on the whole mesh (archive/, mesh.npz):
    # with 10 days of it before the published days, the water's age is found.
    monkeypatch.setattr(exchange.time, "time", lambda: T0 + 4 * 86_400)
    pub, cfg, (lon, lat) = channel_reach(tmp_path, 0.0, -0.002)
    w, e = float(lon.min()) - 0.001, float(lon[10])
    cfg["bays"] = [{"name": "the estuary", "polygon": [[w, 37.99], [e, 37.99], [e, 38.01], [w, 38.01]]}]
    cfg["age"] = {"parcels_per_bay": 200}
    short = exchange.run(cfg, pub)["age"][0]
    assert short["older_than_record"] > 0.9
    m = exchange.Mesh(pub)
    # The runner's whole mesh: two more nodes than published, past its sea end, listed first.
    extra_x, extra_y = np.array([2100.0, 2100.0]), np.array([0.0, 400.0])
    np.savez(tmp_path / "mesh.npz", x=np.r_[extra_x, m.x], y=np.r_[extra_y, m.y], tri=m.tri + 2)
    (tmp_path / "archive").mkdir()
    n = len(m.x) + 2
    for t in range(T0 - 10 * 86_400, T0, 7200):
        if t == T0 - 5 * 86_400:
            continue  # one missing time: filled
        np.savez(tmp_path / "archive" / f"{exchange.utc(t)[:13].replace('-', '').replace(':', '')}00Z.npz",
                 u=np.full(n, -0.002, np.float32), v=np.zeros(n, np.float32), level=np.zeros(n, np.float32))
    cfg["age"] = {"parcels_per_bay": 200, "record_days": 10}
    long = exchange.run(cfg, pub, work=tmp_path)["age"][0]
    assert long["record_days"] == pytest.approx(14.0)
    assert long["from_sea"] == pytest.approx(1.0) and long["older_than_record"] == 0
    assert long["age_from_sea_days"]["median"] == pytest.approx(1500 / 0.002 / 86_400, rel=0.05)


def test_the_mouth_and_the_bays_are_published_for_each_triangle(tmp_path):
    # #197: the browser keeps each release's time in each bay, from the bay of each triangle the geometry gives.
    pub, cfg, (lon, lat) = channel_reach(tmp_path, 0.0, 0.0)
    m = exchange.Mesh(pub)
    w, mid, e = float(lon.min()) - 0.001, float(lon[5]), float(lon[10])
    (tmp_path / "exchange.toml").write_text(
        f'[mouth]\nname = "the narrows"\nline = {cfg["mouth"]["line"]}\ninside = {cfg["mouth"]["inside"]}\n'
        f'[[bays]]\nname = "inner"\npolygon = [[{w}, 37.99], [{mid}, 37.99], [{mid}, 38.01], [{w}, 38.01]]\n'
        f'[[bays]]\nname = "outer"\npolygon = [[{mid}, 37.99], [{e + 0.05}, 37.99], [{e + 0.05}, 38.01], [{mid}, 38.01]]\n')
    out = exchange.mouth_areas(tmp_path, m.lon, m.lat, m.x, m.y, m.tri)
    assert out["name"] == "the narrows" and out["bays"]["names"] == ["inner", "outer"]
    of = np.array([int(c) for c in out["bays"]["of"]])
    inside = np.array([c == "1" for c in out["inside"]])
    cx = m.x[m.tri].mean(axis=1)
    assert (of[cx < 450] == 1).all() and (of[(cx > 550) & (cx < 950)] == 2).all()
    assert (of[~inside] == 0).all()  # past the mouth: in no bay, though the box reaches there


@pytest.mark.parametrize("stage", [0., 1.25])
def test_the_archive_is_given_the_measured_outflow(tmp_path, stage):
    # #167: NOAA's net flow across the join upstream is not the river's (bay.toml). The archive of still
    # water, joined to the Delta at its west end, is given the measured 10 m3/s: 10 / (400 m x 10 m) =
    # 2.5 mm/s toward the sea at still depth. The openings must still carry 10 m3/s at higher water.
    pub, _, _ = channel_reach(tmp_path, 0.0, 0.0)
    gp = pub / "geometry" / "bay.json"
    g = json.loads(gp.read_text())
    nx = 21
    g["edges"]["delta"] = [[j * nx, (j + 1) * nx] for j in range(4)]
    gp.write_text(json.dumps(g))
    m = exchange.Mesh(pub)
    np.savez(tmp_path / "mesh.npz", x=m.x, y=m.y, tri=m.tri)
    (tmp_path / "archive").mkdir()
    n = len(m.x)
    for t in range(T0 - 6 * 86_400, T0, 7200):
        np.savez(tmp_path / "archive" / f"{exchange.utc(t)[:13].replace('-', '').replace(':', '')}00Z.npz",
                 u=np.zeros(n, np.float32), v=np.zeros(n, np.float32), level=np.full(n, stage, np.float32))
    days = np.arange(T0 - 8 * 86_400, T0 + 86_400, 86_400, dtype=float)
    paths = exchange.history(m, tmp_path, tmp_path / "h", 6.0, 2.0, 12.0, (days, np.full(len(days), 10.0)))
    assert len(paths) == 6
    _, _, _, _, steps, t0, step, flds = fdmr_py.read_field_file(str(paths[2]))
    assert (steps, step) == (12, 7200)
    u = np.asarray(dict((f[0], f[2]) for f in flds)["u"]).reshape(steps, n)
    assert float(np.median(u)) == pytest.approx(10 / (400 * (10 + stage)), rel=1e-5)
    from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

    v, z = (np.asarray(next(f[2] for f in flds if f[0] == key)).reshape(steps, n)
            for key in ("v", "level"))
    for side, discharge in (("delta", -10.), ("open", 10.)):
        en = edge_normals(m, m.edges[side])
        for j in range(steps):
            assert edge_flux(m, en, u[j], v[j], z[j]).sum() == pytest.approx(discharge, abs=1e-5)


def test_historical_flow_preserves_wet_boundary_flux_on_skew_mesh(tmp_path):
    from fdmr_plugins.fvcom.historical import HistoricalOutflow
    from fdmr_plugins.fvcom.flux import edge_flux, edge_normals
    from fdmr_plugins.fvcom.mesh import boundary_edges

    m = exchange.Mesh(channel_reach(tmp_path, 0., 0.)[0])
    m.x += .25 * m.y
    m.depth = 1. + m.y / 100. + m.x / 1000.
    join = [[0, 21], [21, 42]]
    sea = m.edges["open"]
    shore = [e for e in boundary_edges(m.tri).tolist() if e not in join + sea]
    mode = HistoricalOutflow(m, join, sea)
    normal = [edge_normals(m, side) for side in (join, sea, shore)]
    initial = None
    for stage, q in ((.5, 37.), (-.4, -9.), (.1, 0.), (.5, 37.)):
        level = stage + .0003 * m.x
        uv = mode.velocity(level, q)
        inland, ocean, land = [edge_flux(m, side, *uv, level) for side in normal]
        assert -inland.sum() == pytest.approx(q, abs=1e-7)
        assert ocean.sum() == pytest.approx(q, abs=1e-7)
        assert np.abs(land).max() < 1e-7
        if stage == .5:
            if initial is None:
                initial = uv.copy()
            else:
                np.testing.assert_allclose(uv, initial)


def test_historical_flow_cannot_cross_a_dry_bank(tmp_path):
    from fdmr_plugins.fvcom.historical import HistoricalOutflow

    m = exchange.Mesh(channel_reach(tmp_path, 0., 0.)[0])
    mode = HistoricalOutflow(m, [[0, 21]], m.edges["open"])
    blocked = np.where(m.x == 1000., -11., 0.)
    with pytest.raises(ValueError, match="no wet path"):
        mode.velocity(blocked, 20.)
    with pytest.raises(ValueError, match="dry crossing"):
        mode.velocity(-m.depth, 20.)
    assert not np.any(mode.velocity(-m.depth, 0.))


def test_historical_pressure_reuse_is_local_and_starts_with_a_direct_solve(tmp_path, monkeypatch):
    from fdmr_plugins.fvcom.historical import HistoricalOutflow

    m = exchange.Mesh(channel_reach(tmp_path, 0., 0.)[0])
    join = [[j * 21, (j + 1) * 21] for j in range(4)]
    q = 100.

    def history(tail):
        mode = HistoricalOutflow(m, join, m.edges["open"])
        solved = []
        direct = mode.potential.solve_with_pressure

        def count(*args):
            solved.append(True)
            return direct(*args)

        monkeypatch.setattr(mode.potential, "solve_with_pressure", count)
        out = []
        for stage in (0., 1., -2., tail):
            uv = mode.velocity(np.full(len(m.x), stage), q)
            np.testing.assert_allclose(uv[0], q / (400 * (10 + stage)), atol=1e-9)
            out.append(uv)
        return np.array(out), len(solved)

    a, calls = history(0.5)
    assert calls == 1  # all depths scale uniformly, so one profile spans the solution
    b, calls = history(35.)
    assert calls == 2  # depth above four times the reference forces the direct solve
    np.testing.assert_array_equal(a[:3], b[:3])

    # A new mesh at the same coordinates must use its own hydraulic operator.
    m.depth[:] = 4.
    mode = HistoricalOutflow(m, join, m.edges["open"])
    uv = mode.velocity(np.zeros(len(m.x)), q)
    np.testing.assert_allclose(uv[0], q / (400 * 4), atol=1e-9)


def test_historical_pressure_rejects_an_inadequate_approximation(tmp_path):
    from fdmr_plugins.fvcom.historical import HistoricalOutflow

    m = exchange.Mesh(channel_reach(tmp_path, 0., 0.)[0])
    join = [[j * 21, (j + 1) * 21] for j in range(4)]
    mode = HistoricalOutflow(m, join, m.edges["open"])
    mode.velocity(np.zeros(len(m.x)), 100.)
    level = 3. * np.cos(np.pi * m.y / 400) * np.exp(-((m.x - 900.) / 350.)**2)
    fresh = HistoricalOutflow(m, join, m.edges["open"]).velocity(level, 100.)
    # The new cross-channel gradient cannot be represented by a single
    # uniform profile. A direct solve supplies a second independent profile.
    np.testing.assert_allclose(mode.velocity(level, 100.), fresh, atol=1e-9)
    assert mode.library.basis.shape[1] == 2
    np.testing.assert_allclose(mode.velocity(level, -100.), -fresh, atol=1e-9)
    # A singular reduced matrix must fall back to the physical solution.
    mode.library.energy.fill(0.)
    np.testing.assert_allclose(mode.velocity(level, 100.), fresh, atol=1e-9)


def test_the_archive_is_taken_at_the_published_nodes_from_another_mesh(tmp_path):
    # #167 on the runner: the archive is held at the runner's whole mesh, whose x and y the published geometry
    # rounds to 0.1 m, and a published mesh need not keep its nodes at all. A field linear in x and y is taken
    # at the published nodes exactly, from an archive on a grid of other nodes (offset 37 m and 23 m, 150 m
    # apart); the archive's own nodes, 0.04 m off, are copied; a point past the archive's mesh takes the
    # nearest node's value.
    gx, gy = np.meshgrid(np.arange(-113.0, 2200.0, 150.0), np.arange(-127.0, 600.0, 150.0))
    ax, ay = gx.ravel(), gy.ravel()
    nx = gx.shape[1]
    q = [(j * nx + i) for j in range(gx.shape[0] - 1) for i in range(nx - 1)]
    atri = np.array([t for k in q for t in ([k, k + 1, k + nx + 1], [k, k + nx + 1, k + nx])])
    px, py = np.array([ax[7] + 0.04, 512.3, 1999.9, 3000.0]), np.array([ay[7] - 0.03, 101.1, 433.3, 0.0])
    nodes, w, how = exchange.archive_weights(ax, ay, atri, px, py)
    assert how == {"same": 1, "inside": 2, "outside": 1, "outside_max_m": pytest.approx(np.hypot(3000 - ax.max(), 23.0))}
    assert w.sum(axis=1) == pytest.approx(np.ones(4)) and (w >= -1e-12).all()
    f = 0.3 + 1e-4 * ax - 2e-4 * ay
    got = (f[nodes] * w).sum(axis=1)
    assert got[:3] == pytest.approx([f[7], 0.3 + 1e-4 * 512.3 - 2e-4 * 101.1, 0.3 + 1e-4 * 1999.9 - 2e-4 * 433.3])
    assert got[3] == pytest.approx(f[np.argmin(np.hypot(ax - 3000, ay))])
    # Through the history the age runs over: the published channel's level, from that archive.
    pub, _, _ = channel_reach(tmp_path, 0.0, 0.0)
    m = exchange.Mesh(pub)
    np.savez(tmp_path / "mesh.npz", x=ax, y=ay, tri=atri)
    (tmp_path / "archive").mkdir()
    for t in range(T0 - 2 * 86_400, T0, 7200):
        np.savez(tmp_path / "archive" / f"{exchange.utc(t)[:13].replace('-', '').replace(':', '')}00Z.npz",
                 u=np.zeros(len(ax), np.float32), v=np.zeros(len(ax), np.float32), level=f.astype(np.float32))
    paths = exchange.history(m, tmp_path, tmp_path / "h", 2.0, 2.0, 12.0)
    assert len(paths) == 2
    _, _, _, _, steps, _, _, flds = fdmr_py.read_field_file(str(paths[0]))
    n = len(m.x)
    level = np.asarray(dict((f_[0], f_[2]) for f_ in flds)["level"]).reshape(steps, n)
    assert level[0] == pytest.approx(0.3 + 1e-4 * m.x - 2e-4 * m.y, abs=1e-5)


def joined_region(tmp_path, drift: float):
    """A bay 2 km long handing on east to a coast 4 km long that ends at the open sea, a steady current
    `drift` m/s east, no mixing: the two as fdmr_py.RegionParcels joins them, the bay mesh 0."""
    bay, coast = tmp_path / "bay", tmp_path / "coast"
    strip_reach(bay, "bay", 0.0, 21, {"coast": "east"}, 0.0, drift)
    strip_reach(coast, "coast", 2000.0, 41, {"bay": "west", "open": "east"}, 0.0, drift)
    r = fdmr_py.RegionParcels()
    meshes = [exchange.Mesh(bay), exchange.Mesh(coast)]
    index = {m.reach: r.add_mesh(*m.topology(m.edges_all, T0, 3 + k)) for k, m in enumerate(meshes)}
    for m in meshes:
        i = index[m.reach]
        for edge, name in enumerate(m.handoff_names(m.edges_all)):
            if name in index:
                r.set_mesh_edge(i, edge, index[name])
        r.set_node_diffusivity(i, [0.0] * len(m.x))
        for f in sorted(m.days):
            r.load_day(i, str(f))
    return r


def test_water_on_the_coast_is_traced_back_across_the_join_into_the_bay(tmp_path):
    # #196: the water at x = 3000 m on the coast, in a current of 0.1 m/s out of the bay, was 1,440 m up
    # current four hours before: back across the join, at x = 1560 m in the bay. Every parcel is still in
    # the water, so nothing is booked to a source, and the shares add up to the whole.
    r = joined_region(tmp_path, 0.1)
    t = T0 + 2 * 86_400
    r.set_time(t)
    assert all(r.add_parcel(1, 3000.0, 200.0, t, 0, k) for k in range(100))
    r.step_back_to(t - 4 * 3600)
    bay = [s for s in r.states(0) if s[3] == -1]
    assert len(bay) == 100 and not [s for s in r.states(1) if s[3] == -1]
    assert abs(np.mean([s[1] for s in bay]) - 1560.0) < 60.0
    assert r.mass_in_water() + sum(c[3] for c in r.came_from()) + r.lost_at_join() == pytest.approx(100.0)
    assert r.unsupported_at_join() == 0.0
    assert r.transport_complete()


def test_water_in_the_bay_is_traced_back_out_to_the_sea(tmp_path):
    # The current into the bay at 0.1 m/s: the water at x = 1500 m came in by the coast's open end,
    # 4,500 m away, 45,000 s before. All of it is booked to the sea, by the coast, about then.
    r = joined_region(tmp_path, -0.1)
    t = T0 + 2 * 86_400
    r.set_time(t)
    for k in range(50):
        r.add_parcel(0, 1500.0, 200.0, t, 0, k)
    r.step_back_to(t - 15 * 3600)
    came = r.came_from()
    assert len(came) == 50 and {c[0] for c in came} == {1}
    assert abs(np.mean([c[2] for c in came]) - (t - 45_000)) < 400
    assert r.mass_in_water() == 0 and sum(c[3] for c in came) == pytest.approx(50.0)
