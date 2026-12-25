"""The sea's field from Copernicus Marine (#148): the toolbox called as a
program (a fake one here, writing netCDF-4 as its `subset` does), what is
fetched and when again, the water's means over its levels, and the reach
published as the coast's."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

h5py = pytest.importorskip("h5py")

from fdmr_adapters import cmems  # noqa: E402
from fdmr_runner import sea  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REGION = ROOT / "regions" / "rhine-meuse"


def test_voordelta_retains_offshore_water_but_excludes_inland_basins():
    cfg = sea.load(REGION)
    lon = np.array([3.79, 3.97, 3.85, 3.95, 4.12])
    lat = np.array([51.76, 51.85, 51.63, 51.75, 51.83])
    assert sea.excluded(cfg, lon, lat).tolist() == [False, False, True, True, True]


def test_rhine_mouths_cross_three_distinct_wet_edges_in_both_directions(tmp_path):
    from fdmr_plugins.roms import mesh
    from fdmr_runner import handoff, network_run, publish
    from fdmr_runner.region import load_region

    declaration = next(h for h in load_region(REGION).handoffs if h["to"] == "sea")
    expected = declaration["expected_channels"]
    paths = network_run._channel_paths(REGION, "tidal")
    net = {"nodes": [], "elements": [{"name": n, "up": 0, "down": 1} for n in expected],
           "lines": [paths["lines"][n] for n in expected]}
    src = ROOT / "tools/validation/regional_domain_repair/evidence/rhine-static-mask-20261206.nc"
    m = mesh.build(sea.make_grid(sea.load(REGION), cmems.read(src, ["deptho", "mask"])))
    geom = mesh.geometry(m, "sea", mesh.edges(m, None))
    join = handoff.network_to_mesh("tidal", net, "sea", geom, expected)
    base = tmp_path / "base.json"
    base.write_text(json.dumps(geom))
    path = tmp_path / "geometry/sea.json"
    path.parent.mkdir()
    path.hardlink_to(base)
    publish._return_crossings(tmp_path, declaration, net, geom, join)
    assert join["support"] == "supported" and not join["unsupported"]
    assert len(join["cuts"]) == len(expected) == 3
    edges = json.loads(path.read_text())["edges"]
    assert len(set(map(tuple, edges["tidal"]))) == 3
    assert "tidal" not in json.loads(base.read_text())["edges"]


T0 = 1_800_000_000 // 86_400 * 86_400
LON = np.linspace(3.0, 3.3, 11)
LAT = np.linspace(51.6, 51.8, 9)
DEPTHS = np.array([0.0, 3.0, 5.0, 10.0])


def bed() -> np.ndarray:
    b = np.full((len(LAT), len(LON)), 8.0)
    b[:, :2] = np.nan  # land along the west
    return b


def write(path: Path, names: dict, t: np.ndarray | None, depth: bool) -> None:
    with h5py.File(path, "w") as f:
        f["latitude"], f["longitude"] = LAT, LON
        if t is not None:
            f["time"] = (t - 946_684_800) / 3600.0
            f["time"].attrs["units"] = np.bytes_("hours since 2000-01-01 00:00:00")
        if depth:
            f["depth"] = DEPTHS
        for n, a in names.items():
            d = f.create_dataset(n, data=np.where(np.isnan(a), -999.0, a).astype(np.float32))
            d.attrs["_FillValue"] = np.float32(-999.0)


class Toolbox:
    """A fake `copernicusmarine`: `subset` writes what was asked, `describe` gives the forecast's end."""

    def __init__(self, end: int):
        self.end, self.calls = end, []

    def __call__(self, cmd, capture_output, text, timeout):
        self.calls.append(cmd)
        if cmd[1] == "describe":
            out = {"products": [{"datasets": [{"dataset_id": cmd[3], "versions": [{"parts": [{"services": [{"variables": [
                {"coordinates": [{"coordinate_id": "time", "minimum_value": 0, "maximum_value": self.end * 1000.0,
                                  "coordinate_unit": "milliseconds since 1970-01-01"}]}]}]}]}]}]}]}
            return type("R", (), {"returncode": 0, "stdout": json.dumps(out), "stderr": ""})()
        a = {cmd[i]: cmd[i + 1] for i in range(1, len(cmd) - 1) if cmd[i].startswith("--")}
        out = Path(a["--output-directory"]) / a["--output-filename"]
        vs = [cmd[i + 1] for i in range(len(cmd)) if cmd[i] == "--variable"]
        land = np.isnan(bed())
        if "deptho" in vs:
            write(out, {"deptho": np.where(land, 21.202, bed()), "mask": (~land).astype(float)}, None, False)
        else:
            from datetime import datetime

            t0 = int(datetime.fromisoformat(a["--start-datetime"] + "+00:00").timestamp())
            t1 = int(datetime.fromisoformat(a["--end-datetime"] + "+00:00").timestamp())
            t = np.arange(t0, t1 + 1, 3600)
            shape3 = (len(t), len(DEPTHS), len(LAT), len(LON))
            names = {}
            for v in vs:
                if v == "zos":
                    names[v] = np.where(land, np.nan, 0.5 * np.sin(2 * np.pi * t / 44_712.0)[:, None, None] + 0 * land)
                else:
                    val = {"uo": 1.0, "vo": -0.5, "so": 30.0, "thetao": 10.0}[v]
                    a3 = np.zeros(shape3) + val + DEPTHS[None, :, None, None] * (0.1 if v == "uo" else 0.0)
                    a3[:, 3] = np.nan  # below the bed (8 m): the 10 m level holds nothing
                    names[v] = np.where(land[None, None], np.nan, a3)
            write(out, names, t, "zos" not in vs)
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()


def test_the_toolbox_is_asked_for_the_box_window_and_depths_and_its_files_read(tmp_path):
    args = cmems.subset_args("ds", ["uo", "vo"], (2.9, 51.2, 4.6, 52.4), tmp_path / "f.nc", T0, T0 + 3600, (0.0, 60.0))
    for want in (["--dataset-id", "ds"], ["--variable", "uo"], ["--minimum-depth", "0.0"], ["--maximum-latitude", "52.4"],
                 ["--overwrite"], ["--output-filename", "f.nc"]):
        assert any(args[i:i + len(want)] == want for i in range(len(args)))
    assert not any("password" in a or "username" in a for a in args)  # the toolbox reads its own credentials
    tb = Toolbox(T0 + DAY)
    cmems.subset("cm", "ds", ["uo", "vo"], (3.0, 51.6, 3.3, 51.8), tmp_path / "f.nc", T0, T0 + 3 * 3600, (0, 60), run=tb)
    f = cmems.read(tmp_path / "f.nc", ["uo"])
    assert list(f["time"]) == [T0, T0 + 3600, T0 + 7200, T0 + 10_800]
    assert np.isnan(f["uo"][0, 0, 0, 0]) and f["uo"][0, 1, 0, 5] == pytest.approx(1.3)  # filled land, 3 m down
    assert cmems.time_range("cm", "ds", run=tb) == (0, T0 + DAY)


DAY = 86_400


def test_the_water_carried_is_weighted_by_the_depth_each_level_stands_for():
    w = sea.level_weights(DEPTHS, np.array([[8.0, 4.0]]), 100.0)
    assert w[:, 0, 0].tolist() == [1.5, 2.5, 3.5, 0.5]  # 0-1.5, 1.5-4, 4-7.5, 7.5 to the bed at 8
    assert w[:, 0, 1].tolist() == [1.5, 2.5, 0.0, 0.0]
    a = np.array([10.0, 20.0, np.nan, 99.0])[:, None, None] * np.ones((1, 1, 2))
    m = sea.column_mean(a, w)
    assert m[0, 0] == pytest.approx((1.5 * 10 + 2.5 * 20 + 0.5 * 99) / 4.5)  # a level with no value is left out


def test_hours_are_fetched_once_and_the_newest_days_again_when_stale():
    cfg = {"days_back": 1, "refresh_h": 20, "window_days": 8}
    now = T0 + 12 * 3600
    hours = sea.wanted(cfg, now, now + 2 * DAY)
    todo = sea.to_fetch(cfg, [], hours, now)
    assert {k for k, _, _ in todo} == set(sea.KINDS) and all(a == hours[0] and b == hours[-1] for _, a, b in todo)
    done = [{"kind": k, "t0": int(hours[0]), "t1": int(hours[-1]), "fetched": now - 25 * 3600} for k in sea.KINDS]
    stale = sea.to_fetch(cfg, done, hours, now)
    assert all(a == now - DAY for _, a, _ in stale)  # the old days stand; yesterday on is fetched again
    done2 = done + [{"kind": k, "t0": now - DAY, "t1": int(hours[-1]), "fetched": now - 3600} for k in sea.KINDS]
    assert sea.to_fetch(cfg, done2, hours, now) == []


def test_a_run_fetches_and_publishes_the_sea_as_a_coastal_reach(tmp_path, monkeypatch):
    cfg = sea.load(REGION)
    cfg = {**cfg, "box": [3.0, 51.6, 3.3, 51.8], "days_back": 0, "exclude": [{"box": [3.25, 51.75, 3.3, 51.8]}]}
    monkeypatch.setattr(sea, "load", lambda r: cfg)
    now = T0 + 6 * 3600
    tb = Toolbox(T0 + DAY)
    pub = sea.run_once(REGION, tmp_path / "work", tmp_path / "out", "cm", None, now=now, run=tb)
    entry = json.loads((pub / "reach.json").read_text(encoding="utf-8"))
    assert entry["id"] == "sea" and entry["kind"] == "coastal-field" and entry["dims"] == 2
    assert entry["time"]["start"].startswith(cmems.iso(T0)[:13])
    geo = json.loads((pub / "geometry" / "sea.json").read_text(encoding="utf-8"))
    lon, lat = np.array(geo["lon"]), np.array(geo["lat"])
    assert lon.min() >= LON[2] - 1e-6  # the land columns are not water
    assert not ((lon >= 3.25) & (lat >= 51.75)).any()  # nor the excluded box
    assert geo["edges"]["open"]  # the box's edge is open sea
    n_calls = len(tb.calls)
    # A second run an hour later fetches nothing again: everything is fresh.
    sea.run_once(REGION, tmp_path / "work", None, "cm", None, now=now + 3600, run=tb)
    assert len([c for c in tb.calls[n_calls:] if c[1] == "subset"]) == 0
    # The hour's means: u is 1 + 0.1 times the depth-weighted mean depth of the levels that hold a value.
    g = sea.prepare_grid(cfg, tmp_path / "work", "cm")
    m = sea.mesh.build(g)
    got = sea.assemble(cfg, tmp_path / "work", g, m, np.array([T0 + 3600]), now)
    u = got[T0 + 3600]["u"]
    assert np.allclose(u, 1.0 + 0.1 * (1.5 * 0 + 2.5 * 3 + 3.5 * 5) / 7.5, atol=1e-5)  # the 10 m level holds nothing
    assert np.allclose(got[T0 + 3600]["salinity"], 30.0) and np.allclose(got[T0 + 3600]["u_top"], 1.0)


def test_positive_land_bathymetry_is_not_water_and_surface_mask_is_used():
    cfg = sea.load(REGION)
    land = np.isnan(bed())
    raw = {"lon": LON, "lat": LAT, "deptho": np.full(land.shape, 21.202),
           "mask": np.stack([~land, np.zeros_like(land)]), "depth": np.array([0., 30.])}
    g = sea.make_grid(cfg, raw)
    assert np.array_equal(g.mask, ~land)
    m = sea.mesh.build(g)
    assert np.all(g.mask.ravel()[m.rho])
    assert len(np.unique(m.tri)) == len(m.lon)
    for bad in [np.full(land.shape, 2.), np.full(land.shape, np.nan), np.ones((2, 2))]:
        with pytest.raises(ValueError):
            sea.make_grid(cfg, {**raw, "mask": bad})
    with pytest.raises(ValueError, match="surface"):
        sea.make_grid(cfg, {**raw, "depth": np.array([3., 30.])})
    with pytest.raises(KeyError):
        sea.make_grid(cfg, {k: v for k, v in raw.items() if k != "mask"})


def test_legacy_grid_and_changed_exclusions_are_rebuilt_with_source_receipt(tmp_path):
    cfg = sea.load(REGION)
    tb = Toolbox(T0 + DAY)
    # The old cache admitted positive bathymetry everywhere, including filled land.
    old = sea.make_grid(cfg, {"lon": LON, "lat": LAT, "deptho": np.full(bed().shape, 21.202), "mask": np.ones(bed().shape)})
    old.save(tmp_path / "grid.npz")
    g = sea.prepare_grid(cfg, tmp_path, "cm", tb)
    assert not g.mask[:, :2].any()
    receipt = json.loads((tmp_path / "grid.settings.json").read_text())
    assert receipt["settings"]["schema"] == 2
    assert len(receipt["static_sha256"]) == len(receipt["grid_sha256"]) == 64
    n = len(tb.calls)
    assert np.array_equal(sea.prepare_grid(cfg, tmp_path, "cm", tb).mask, g.mask)
    assert len(tb.calls) == n
    cfg = {**cfg, "exclude": [{"box": [3.1, 51.6, 3.2, 51.8]}]}
    changed = sea.prepare_grid(cfg, tmp_path, "cm", tb)
    assert changed.mask.sum() < g.mask.sum()
    assert len(tb.calls) == n + 1
    before = {name: (tmp_path / name).read_bytes() for name in ["grid.npz", "grid.settings.json", "static-wet-v2.nc"]}
    def failed(*args, **kwargs):
        raise sea.cmems.Failed("retained provider failure")
    with pytest.raises(sea.cmems.Failed):
        sea.prepare_grid({**cfg, "box": [3., 51.6, 3.4, 51.8]}, tmp_path, "cm", failed)
    assert all((tmp_path / name).read_bytes() == data for name, data in before.items())
    # An interrupted promotion leaves a mismatched source/grid receipt: rebuild.
    (tmp_path / "grid.npz").write_bytes(b"interrupted write")
    assert np.array_equal(sea.prepare_grid(cfg, tmp_path, "cm", tb).mask, changed.mask)
    # A corrupt receipt is a clear refusal, never permission to reuse a stale grid.
    (tmp_path / "grid.settings.json").write_text("{broken")
    with pytest.raises(json.JSONDecodeError):
        sea.prepare_grid(cfg, tmp_path, "cm", tb)


@pytest.mark.parametrize("corruption", ["coordinates", "missing", "salinity_depth", "temperature_depth", "current_depth"])
def test_dynamic_fields_cannot_misindex_or_fill_missing_water_with_zero(tmp_path, corruption):
    cfg = sea.load(REGION)
    tb = Toolbox(T0)
    g = sea.prepare_grid(cfg, tmp_path, "cm", tb)
    m = sea.mesh.build(g)
    sea.fetch(cfg, tmp_path, "cm", [(k, T0, T0) for k in sea.KINDS], None, tb, T0)
    kind = "salinity" if corruption == "salinity_depth" else "temperature" if corruption == "temperature_depth" else "currents"
    f = next((tmp_path / "files").glob(kind+"*"))
    with h5py.File(f, "r+") as h:
        if corruption == "coordinates":
            h["longitude"][3] += .001
        elif corruption == "missing":
            h["uo"][:, :, 4, 5] = -999.
        else:
            h["depth"][1] = -1. if corruption == "current_depth" else 3.1
    with pytest.raises(ValueError, match="coordinates differ|missing fields|depth coordinates"):
        sea.assemble(cfg, tmp_path, g, m, np.array([T0]), T0)


def test_successive_file_depth_change_cannot_reuse_cached_column_weights(tmp_path):
    cfg = sea.load(REGION)
    tb = Toolbox(T0 + 3600)
    g = sea.prepare_grid(cfg, tmp_path, "cm", tb)
    m = sea.mesh.build(g)
    for t in (T0, T0 + 3600):
        sea.fetch(cfg, tmp_path, "cm", [(k, t, t) for k in sea.KINDS], None, tb, T0)
    for entry in sea.ledger(tmp_path):
        if entry['t0'] == T0 + 3600 and entry['kind'] != 'level':
            with h5py.File(tmp_path / 'files' / entry['file'], 'r+') as h:
                h['depth'][1] = 3.1
    with pytest.raises(ValueError, match="changed between sea hours"):
        sea.assemble(cfg, tmp_path, g, m, np.array([T0, T0 + 3600]), T0)
