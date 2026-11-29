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
