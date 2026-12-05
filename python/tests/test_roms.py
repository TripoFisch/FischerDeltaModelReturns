"""The coastal ROMS reach (issue #113): the adapter's OPeNDAP reader, the ROMS
plug-in (grid, s-levels, mesh, fields, the hours between outputs) and the
join of two meshes along a line."""

import struct
from calendar import timegm

import numpy as np
import pytest

from fdmr_adapters import noaa_ofs

pytest.importorskip("scipy")

from fdmr_plugins import meshjoin  # noqa: E402
from fdmr_plugins.fvcom import extend  # noqa: E402
from fdmr_plugins.roms import fields, grid, mesh  # noqa: E402

DAY = timegm((2026, 11, 24, 0, 0, 0))


def test_a_daily_cycle_takes_its_past_from_the_next_days_nowcast():
    latest = DAY + 3 * 3600
    assert noaa_ofs.source_of(DAY + 3 * 3600, [3], latest, 24) == (DAY + 3 * 3600, "n", 24)
    assert noaa_ofs.source_of(DAY + 6 * 3600 - 86_400, [3], latest, 24) == (DAY + 3 * 3600, "n", 3)
    assert noaa_ofs.source_of(DAY + 9 * 3600, [3], latest, 24) == (latest, "f", 6)
    assert noaa_ofs.dap_url("wcofs", latest, "n", 3).endswith("NOAA/WCOFS/MODELS/2026/11/24/wcofs.t03z.20261124.fields.n003.nc")


def test_an_opendap_answer_is_read_in_its_shapes():
    a = np.arange(6, dtype=">f4").reshape(1, 2, 3)
    t = np.array([4.3e8], dtype=">f8")
    head = b"Dataset {\n    Float64 ocean_time[ocean_time = 1];\n    Float32 zeta[ocean_time = 1][eta_rho = 2][xi_rho = 3];\n} x.nc;\nData:\n"
    body = struct.pack(">II", 1, 1) + t.tobytes() + struct.pack(">II", 6, 6) + a.tobytes()
    out = noaa_ofs.parse_dods(head + body)
    assert out["ocean_time"].tolist() == [4.3e8]
    assert out["zeta"].shape == (1, 2, 3) and out["zeta"].ravel().tolist() == list(range(6))
    assert noaa_ofs.dap_constraint({"zeta": [(0, 0), (4, 5), (7, 9)]}) == "zeta[0:0][4:5][7:9]"
    with pytest.raises(ValueError):
        noaa_ofs.parse_dods(head + body[:-4])


def box_grid(ne: int = 6, nx: int = 7, h: float = 50.0, angle: float = 0.0, cell_deg: float = 0.04) -> grid.Grid:
    """A small regular grid near 37.5 N, all water, linear stretching."""
    lat, lon = np.meshgrid(37.5 + cell_deg * np.arange(ne), -123.0 + cell_deg * np.arange(nx), indexing="ij")
    s_w = np.linspace(-1.0, 0.0, 11)
    return grid.Grid(eta=(10, 10 + ne), xi=(20, 20 + nx), lon=lon, lat=lat, h=np.full((ne, nx), h), mask=np.ones((ne, nx), bool),
                     angle=np.full((ne, nx), angle), mask_u=np.ones((ne, nx + 1), bool), mask_v=np.ones((ne + 1, nx), bool),
                     s_w=s_w, cs_w=s_w.copy(), hc=10.0, vtransform=2)


def test_s_levels_follow_roms_transforms():
    g = box_grid()
    zeta = np.full(g.shape, 0.5)
    # Linear stretching (Cs = s): transform 2 puts the levels evenly through the water.
    f = grid.interfaces(g, zeta)
    assert np.allclose(f[:, 0, 0], np.linspace(0, 1, 11))
    # Transform 1 with hc = h: z0 = hc s, z = z0 + zeta (1 + z0 / h), also even.
    g1 = box_grid()
    g1.vtransform, g1.hc = 1, 50.0
    assert np.allclose(grid.interfaces(g1, zeta)[:, 0, 0], np.linspace(0, 1, 11))
    # Uneven stretching: the share of each level follows ROMS's own formula.
    g2 = box_grid()
    g2.cs_w = -(1 - np.cos(np.pi * (g2.s_w + 1) / 2))  # crowded toward the surface? any monotone curve will do
    g2.cs_w = np.sort(g2.cs_w)
    g2.cs_w[0], g2.cs_w[-1] = -1.0, 0.0
    h, z_ = 50.0, 0.5
    z = z_ + (z_ + h) * (g2.hc * g2.s_w + h * g2.cs_w) / (g2.hc + h)
    want = ((z_ - z) / (h + z_))[::-1]
    assert np.allclose(grid.interfaces(g2, zeta)[:, 2, 3], want)


def test_the_water_carried_is_the_depth_mean_where_shallow():
    g = box_grid(h=50.0)
    g.h[:, 3:] = 400.0  # deep to the east
    zeta = np.zeros(g.shape)
    levels = len(g.s_w) - 1
    # A current that is 1 m/s in the top 10% of the water and still below (bed first, as ROMS stores it).
    u = np.zeros((levels, *g.shape))
    u[-1] = 1.0
    full = grid.depth_mean(u, grid.interfaces(g, zeta))
    top = grid.depth_mean(u, grid.interfaces(g, zeta, upper_m=100.0))
    assert np.allclose(full, 0.1)
    assert np.allclose(top[:, :3], 0.1)  # shallower than 100 m: the depth mean
    assert np.allclose(top[:, 3:], 0.4)  # 400 m deep: the top 40 m of the top 100 m
    assert np.allclose(grid.carried_depth(g, zeta, 100.0)[:, 3:], 100.0)
    # Layers of the water carried average back to its mean.
    lay = grid.in_layers(u, grid.interfaces(g, zeta, 100.0), np.array([0.0, 1 / 3, 2 / 3, 1.0]))
    assert np.allclose(lay.mean(axis=0), top)


def test_a_current_on_the_faces_is_turned_east_and_north():
    g = box_grid(angle=np.pi / 2)  # the grid's xi axis points north
    u = np.full((g.shape[0], g.shape[1] + 1), 0.3)  # along xi
    v = np.zeros((g.shape[0] + 1, g.shape[1]))
    east, north = grid.to_rho(g, u, v)
    assert np.allclose(east, 0.0, atol=1e-12) and np.allclose(north, 0.3)
    # A face on land carries nothing: its cell takes the other face's value.
    g.mask_u[:, 0] = False
    u[:, 0] = 99.0
    east, north = grid.to_rho(g, u, v)
    assert np.allclose(north[:, 0], 0.3)


@pytest.mark.parametrize("missing", [np.nan, np.inf, -np.inf])
def test_missing_wet_face_is_unknown_but_land_face_does_not_erase_water(missing):
    g = box_grid(ne=2, nx=3)
    u = np.full((2, 4), 0.4)
    v = np.full((3, 3), 0.2)
    u[0, 1] = missing  # a wet face belongs to both adjoining cells
    east, north = grid.to_rho(g, u, v)
    assert np.isnan(east[0, :2]).all() and np.isnan(north[0, :2]).all()
    np.testing.assert_array_equal(east[1], [0.4] * 3)
    np.testing.assert_array_equal(north[1], [0.2] * 3)
    g.mask_u[0, 1] = False
    east, north = grid.to_rho(g, u, v)
    np.testing.assert_array_equal(east, np.full((2, 3), 0.4))
    np.testing.assert_array_equal(north, np.full((2, 3), 0.2))


def test_missing_wet_level_does_not_become_datum_or_known_depth_average():
    g = box_grid(ne=2, nx=3)
    zeta = np.full((1, 2, 3), 0.5)
    zeta[0, 0, 1] = 1e37  # ROMS missing-value encoding
    raw = {"zeta": zeta, "u": np.full((1, 10, 2, 4), 0.4), "v": np.full((1, 10, 3, 3), 0.2),
           "temp": np.full((1, 10, 2, 3), 12.0), "salt": np.full((1, 10, 2, 3), 30.0)}
    result = fields.box(g, raw, bounds=np.array([0., 0.5, 1.]), upper_m=20)
    for name in ["level", "u", "v", "temperature", "salinity"]:
        assert np.isnan(result[name][0, 1]), name
        assert np.isfinite(result[name][1]).all(), name
    assert np.isnan(result["salinity_layers"][:, 0, 1]).all()
    # A native top-level current needs no assumed water depth and stays valid.
    assert result["u_top"][0, 1] == np.float32(0.4)
    np.testing.assert_array_equal(result["level"][1], np.full(3, 0.5, dtype=np.float32))


def test_each_water_cell_is_two_triangles():
    g = box_grid(ne=6, nx=7)
    m = mesh.build(g)
    assert len(m.x) == 42 and len(m.tri) == 2 * 5 * 6
    assert len(m.open) == 2 * (5 + 6)  # the box's rim
    g.mask[2, 3] = False  # one land point: no triangle covers it, and it is no node
    m = mesh.build(g)
    assert len(m.x) == 41 and len(m.tri) < 2 * 5 * 6
    import fdmr_geo

    lx, ly = fdmr_geo.xy(g.lon[2, 3], g.lat[2, 3], float(np.mean(g.lat[g.mask])))
    assert not meshjoin.inside(m.x, m.y, m.tri, np.array([lx]), np.array([ly])).any()
    assert np.all(m.rho >= 0) and np.allclose(m.weight[:, 0], 1.0)
    far = (m.x - m.x.min() > 4.5 * 3500)  # the cells two or more columns east of the land point stay two triangles each
    assert (far[m.tri].all(axis=1)).sum() == 2 * 5 * 1


def test_hours_between_outputs_follow_a_tide():
    t = DAY + np.arange(0, 3 * 86_400 + 1, 3 * 3600)
    w = np.radians(extend.SPEEDS["M2"]) / 3600
    at = {int(x): {"level": np.array([np.cos(w * x)], dtype=np.float32), "temperature": np.array([x / 1e9], dtype=np.float32)} for x in t}
    hours = np.arange(t[0], t[-1] + 1, 3600)
    out = fields.between(t, at, hours)
    inner = [h for h in hours if t[1] <= h <= t[-2]]
    miss = max(abs(float(out[int(h)]["level"][0]) - np.cos(w * h)) for h in inner)
    lin = max(abs(np.interp(h, t, np.cos(w * t)) - np.cos(w * h)) for h in inner)
    assert miss < 0.06 and lin > 0.2  # within 5% of the tide; a straight line cuts the crests by a quarter
    assert out[int(t[2])]["level"][0] == pytest.approx(np.cos(w * t[2]))
    assert out[int(t[0] + 3600)]["temperature"][0] == pytest.approx((t[0] + 3600) / 1e9, rel=1e-6)


def test_a_short_record_fits_only_the_tides_it_can_tell_apart():
    month = extend.resolvable(30 * 24, 3)
    assert {"M2", "K1", "S2", "O1", "N2", "Q1"} <= set(month)
    assert "P1" not in month and "K2" not in month  # half a year from K1 and S2
    assert not {"M4", "MS4", "MN4"} & set(month)  # too near a 3-hourly record's Nyquist period
    year = extend.resolvable(365 * 24, 2)
    assert set(year) == set(extend.SPEEDS)


def inner_mesh():
    """A bay mesh: a 20 x 10 km rectangle of 1 km triangles, its open sea along x = 0."""
    nx, ny = 21, 11
    x, y = np.meshgrid(np.arange(nx) * 1000.0, np.arange(ny) * 1000.0)
    x, y = x.ravel(), y.ravel()
    idx = lambda i, j: j * nx + i  # noqa: E731
    tri = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            tri += [[idx(i, j), idx(i + 1, j), idx(i + 1, j + 1)], [idx(i, j), idx(i + 1, j + 1), idx(i, j + 1)]]
    tri = np.array(tri)
    open_edges = [[idx(0, j), idx(0, j + 1)] for j in range(ny - 1)]
    return x, y, tri, open_edges


def test_the_meshes_meet_node_for_node_along_the_join():
    x, y, tri, open_edges = inner_mesh()
    keep = meshjoin.cut_inside(x, y, tri, open_edges, 5000.0)
    line = meshjoin.join_edges(tri, keep)
    assert len(line) == 10 and np.allclose(x[np.unique(line)], 5000.0)  # the cut runs north-south 5 km in
    used, t2 = meshjoin.subset(len(x), tri[keep])
    remap = np.full(len(x), -1)
    remap[used] = np.arange(len(used))
    # An outer grid of 2.5 km points over the whole box and beyond, west to -30 km.
    ox, oy = np.meshgrid(np.arange(-30_000.0, 25_001, 2500), np.arange(-5000.0, 15_001, 2500))
    ox, oy = ox.ravel(), oy.ravel()
    jn = np.unique(line)
    jmap = {int(v): i for i, v in enumerate(jn)}
    jed = np.vectorize(jmap.get)(line)
    kept, otri, holds = meshjoin.stitch(ox, oy, x[jn], y[jn], jed, x[used], y[used], t2, 1250.0)
    px, py = np.concatenate([ox[kept], x[jn]]), np.concatenate([oy[kept], y[jn]])
    have = {tuple(e) for e in meshjoin.edges_of(otri).tolist()}
    nk = int(kept.sum())
    assert all(tuple(sorted((a + nk, b + nk))) in have for a, b in jed)  # every join edge is an edge of the outer mesh
    assert holds.sum() == len(line)
    # Nothing of the outer mesh lies in the inner's water, and together they cover it with no gap at the line.
    cx, cy = px[otri].mean(axis=1), py[otri].mean(axis=1)
    assert not meshjoin.inside(x[used], y[used], t2, cx, cy).any()
    probe_x, probe_y = np.full(9, 4990.0), np.linspace(500, 9500, 9)  # just west of the line: the outer's
    assert meshjoin.inside(px, py, otri, probe_x, probe_y).all()
    assert meshjoin.inside(x[used], y[used], t2, probe_x + 20, probe_y).all()  # just east: the inner's


def test_a_plane_fit_carries_longitude_and_latitude_into_a_meshs_own_plane():
    lon, lat = np.meshgrid(np.linspace(-123.5, -122.0, 20), np.linspace(37.2, 38.3, 20))
    lon, lat = lon.ravel(), lat.ravel()
    # A Lambert-like plane: not linear in either.
    x = 6.371e6 * np.radians(lon + 120) * np.cos(np.radians(lat)) + 0.3 * (lat - 37) ** 2 * 1e3
    y = 6.371e6 * np.radians(lat - 37) + 50.0 * (lon + 123) ** 2
    f, miss = meshjoin.plane_fit(lon, lat, x, y)
    assert miss < 0.5
    px, py = f(np.array([-122.7]), np.array([37.77]))
    assert abs(px[0] - (6.371e6 * np.radians(-2.7) * np.cos(np.radians(37.77)) + 0.3 * 0.77 ** 2 * 1e3)) < 0.5


def test_the_outer_mesh_carries_the_inner_meshs_flow_across_the_join():
    from fdmr_plugins.fvcom.correct import match_crossings

    # The outer mesh: a 10 x 4 km strip west of the line at x = 0, its open sea along x = -10 km.
    nx, ny = 11, 5
    gx, gy = np.meshgrid(np.arange(-10_000.0, 1, 1000), np.arange(ny) * 1000.0)
    x, y = gx.ravel(), gy.ravel()
    idx = lambda i, j: j * nx + i  # noqa: E731
    tri = np.array([t for j in range(ny - 1) for i in range(nx - 1)
                    for t in ([idx(i, j), idx(i + 1, j), idx(i + 1, j + 1)], [idx(i, j), idx(i + 1, j + 1), idx(i, j + 1)])])

    class M:
        pass

    m = M()
    m.x, m.y, m.tri, m.depth = x, y, tri, np.full(len(x), 20.0)
    join = [[idx(nx - 1, j), idx(nx - 1, j + 1)] for j in range(ny - 1)]
    sea = [[idx(0, j), idx(0, j + 1)] for j in range(ny - 1)]
    cxy = np.array([[0.0, 1000.0], [0.0, 3000.0]])  # two parts of the line
    ts = DAY + 3600 * np.arange(6)
    data = {int(t): {"u": np.zeros(len(x), np.float32), "v": np.zeros(len(x), np.float32), "level": np.zeros(len(x), np.float32)} for t in ts}
    target = np.c_[np.linspace(1000, -500, 6), np.full(6, 300.0)]  # the inner mesh's flow out into this one, by part
    mc = match_crossings(m, join, sea, cxy, data, ts, ts, target)
    assert np.allclose(mc["after"], target, atol=1e-6)


def test_the_current_near_the_surface_and_the_bed_is_kept_for_what_floats():
    # Levels of 1 m in 10 m of water, the current k m/s in level k (bed first, as ROMS stores them).
    for h, surface in ((10.0, 8.5), (50.0, 9.0)):  # the top 2 m; the top level alone where it is thicker (5 m)
        g = box_grid(h=h)
        ne, nx = g.shape
        lev = np.arange(10, dtype=float)[:, None, None]
        raw = {"zeta": np.zeros((1, ne, nx)), "u": (lev + np.zeros((10, ne, nx + 1)))[None], "v": np.zeros((1, 10, ne + 1, nx))}
        b = fields.box(g, raw, surface_m=2.0)
        assert np.allclose(b["u"], 4.5)  # the depth mean is as before
        assert b["u_views"].shape == (2, ne, nx)
        assert np.allclose(b["u_views"][0], surface) and np.allclose(b["u_views"][1], 0.0)
        assert "u_views" not in fields.box(g, raw)  # no views unless asked for


def test_views_kept_from_only_the_newer_outputs_are_filled_over_them():
    t = DAY + np.arange(0, 2 * 86_400 + 1, 3 * 3600)
    at = {int(x): {"u": np.array([1.0], dtype=np.float32), "v": np.zeros(1, np.float32), "level": np.zeros(1, np.float32)} for x in t}
    for x in t[6:]:  # the outputs fetched since the views were asked for
        at[int(x)].update(u_views=np.array([[2.0], [0.5]], dtype=np.float32), v_views=np.zeros((2, 1), np.float32))
    out = fields.between(t, at, np.arange(t[0], t[-1] + 1, 3600))
    assert all("u_views" not in out[int(h)] for h in range(int(t[0]), int(t[6]), 3600))
    assert all(np.allclose(out[int(h)]["u_views"][:, 0], [2.0, 0.5]) for h in range(int(t[6]), int(t[-1]) + 1, 3600))
    assert all(np.allclose(out[int(h)]["u"], 1.0) for h in out)


def test_the_top_level_current_is_kept_for_the_radar_check():
    # The current k m/s in level k (bed first, as ROMS stores them): the top level is the last.
    g = box_grid()
    ne, nx = g.shape
    lev = np.arange(10, dtype=float)[:, None, None]
    raw = {"zeta": np.zeros((1, ne, nx)), "u": (lev + np.zeros((10, ne, nx + 1)))[None], "v": (-lev + np.zeros((10, ne + 1, nx)))[None]}
    g.mask[0, 0] = False
    b = fields.box(g, raw)
    assert np.allclose(b["u_top"][g.mask], 9.0) and np.allclose(b["v_top"][g.mask], -9.0)
    assert np.isnan(b["u_top"][0, 0])  # land
    assert "u_top" not in fields.box(g, {"zeta": raw["zeta"], "ubar": raw["u"][:, 0], "vbar": raw["v"][:, 0]})  # the archive's depth means


def test_the_top_level_kept_from_only_the_newer_outputs_is_filled_over_them():
    t = DAY + np.arange(0, 2 * 86_400 + 1, 3 * 3600)
    at = {int(x): {"u": np.array([1.0], dtype=np.float32), "v": np.zeros(1, np.float32), "level": np.zeros(1, np.float32)} for x in t}
    for x in t[4:]:
        at[int(x)].update(u_top=np.array([0.3], dtype=np.float32), v_top=np.array([-0.2], dtype=np.float32))
    out = fields.between(t, at, np.arange(t[0], t[-1] + 1, 3600))
    assert all("u_top" not in out[int(h)] for h in range(int(t[0]), int(t[4]), 3600))
    assert all(np.allclose([out[int(h)]["u_top"][0], out[int(h)]["v_top"][0]], [0.3, -0.2]) for h in range(int(t[4]), int(t[-1]) + 1, 3600))


def test_a_packed_field_is_within_half_a_step_of_its_range():
    rng = np.random.default_rng(1)
    a = 4.0 + 12.0 * rng.random((40, 6, 7))  # a temperature over 12 degC
    a[:, 0, 0] = np.nan  # land
    q, scale, offset = fields.pack(a)
    assert q.dtype == np.int16 and scale == pytest.approx((np.nanmax(a) - np.nanmin(a)) / 65_534)
    back = fields.unpack(q, scale, offset)
    assert np.isnan(back[:, 0, 0]).all() and (q[:, 0, 0] == fields.FILL).all()
    assert np.nanmax(np.abs(back - a)) <= scale / 2 + 1e-6 * 16  # half a step, and float32's own rounding
    assert np.nanmax(np.abs(back - a)) < 1e-4
    q, scale, offset = fields.pack(np.full((2, 3), 33.5))  # one value: kept exactly
    assert np.allclose(fields.unpack(q, scale, offset), 33.5)
    q, _, _ = fields.pack(np.full(4, np.nan))
    assert (q == fields.FILL).all()


def test_the_models_own_levels_are_kept_as_it_wrote_them():
    g = box_grid()
    ne, nx = g.shape
    n = len(g.s_w) - 1
    req = fields.request(g, True, {"w": n + 1, "u": 99})
    assert req["w"] == [(0, 0), (0, n), (10, 15), (20, 26)]  # its interfaces, on the rho points
    assert req["u"] == fields.request(g)["u"]  # the current's faces are not moved
    assert "w" not in fields.request(g)
    rng = np.random.default_rng(2)
    raw = {"zeta": rng.random((1, ne, nx)), "u": rng.random((1, n, ne, nx + 1)) - 0.5, "v": rng.random((1, n, ne + 1, nx)) - 0.5,
           "w": 1e-4 * (rng.random((1, n + 1, ne, nx)) - 0.5), "temp": 8 + rng.random((1, n, ne, nx)), "salt": 33 + rng.random((1, n, ne, nx))}
    raw["temp"][0, :, 1, 1] = 1e37  # ROMS's fill on land
    kept = fields.levels(raw, ("u", "v", "w", "temp", "salt", "AKt"), DAY)
    assert "AKt" not in kept and int(kept["time"]) == DAY
    assert kept["u"].shape == (n, ne, nx + 1) and kept["v"].shape == (n, ne + 1, nx) and kept["w"].shape == (n + 1, ne, nx)
    assert all(kept[k].dtype == np.int16 for k in ("u", "v", "w", "temp", "salt"))
    back = fields.read_levels(kept)
    for k in ("u", "v", "w", "temp", "salt"):
        a = np.where(np.abs(raw[k][0]) > 1e30, np.nan, raw[k][0])
        assert np.nanmax(np.abs(back[k] - a)) <= (np.nanmax(a) - np.nanmin(a)) / 65_534 / 2 + 2e-7 * np.nanmax(np.abs(a))  # and float32's rounding
    assert np.isnan(back["temp"][:, 1, 1]).all()
    assert np.allclose(back["zeta"], raw["zeta"][0], atol=1e-6)
    gl = fields.levels_grid(g, {"s_rho": np.linspace(-0.95, -0.05, n), "Cs_r": np.linspace(-0.95, -0.05, n), "theta_s": np.asarray(8.0),
                                "other": np.zeros(3)}, {"u": n, "w": n + 1})
    assert gl["names"].tolist() == ["u", "w"] and gl["levels"].tolist() == [n, n + 1]
    assert "other" not in gl and float(gl["theta_s"]) == 8.0 and int(gl["Vtransform"]) == 2 and gl["h"].shape == (ne, nx)
