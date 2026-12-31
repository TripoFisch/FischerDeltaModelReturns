"""A region's cycle built from its reaches (fdmr_runner.cycle, fdmr_runner.drivers, #180).

The live regions' plans are what runner/schedule/cycle.sh ran for them before
#180, when it chose its steps by the names of the region's files: the same
steps, in the same order, with the same arguments."""

from __future__ import annotations

from pathlib import Path

import pytest

from fdmr_runner import cycle, drivers

REGIONS = Path(__file__).resolve().parents[2] / "regions"
ASKED = 1_000_000
PY = "PY"


def _plan(mode: str, region: str, data: Path, rdir: Path | None = None, cmems: str = "", now: int = ASKED):
    rdir = rdir or REGIONS / region
    r = cycle.run(mode, rdir, data, PY, ASKED, cmems=cmems, plan=True, clock=lambda: now)
    return [(name, cmd) for name, cmd in r.planned]


def _m(module, *args):
    return [PY, "-m", module, *map(str, args)]


def _latest(*parts: Path) -> None:
    for p in parts:
        p.mkdir(parents=True)


def test_the_bay_deltas_full_cycle_is_as_before(tmp_path):
    rdir, d, store = REGIONS / "sf-bay-delta", tmp_path, tmp_path / "store" / "fdmr.sqlite"
    delta, bay, coast, canals = (d / x / "sf-bay-delta" for x in ("delta", "bay", "coast", "canals"))
    _latest(delta / "published" / "latest", delta / "versions" / "ours" / "latest")
    plan = _plan("full", "sf-bay-delta", d)
    assert plan == [
        ("fetch", _m("fdmr_runner.fetch", rdir, store, "--days", 16, "--no-measurements", "--pause", 1)),
        ("dsm2", _m("fdmr_runner.delta", rdir, store, delta / "runs", "--publish", delta / "published")),
        ("canals", _m("fdmr_runner.canals", "publish", rdir, delta / "published" / "latest", canals / "published")),
        ("coast-grid", ["timeout", "300", *_m("fdmr_runner.coast", rdir, coast, "--grid-only", "--stop-by", ASKED + 240)]),
        ("bay", _m("fdmr_runner.bay", rdir, bay, "--publish", bay / "published", "--archive", "--store", store,
                   "--delta", delta / "published" / "latest", "--coast-grid", coast / "grid.npz")),
        ("coast", ["timeout", "2100", *_m("fdmr_runner.coast", rdir, coast, "--publish", coast / "published", "--archive",
                                          "--archive-limit", 64, "--store", store, "--bay", bay / "published" / "latest",
                                          "--stop-by", ASKED + 28 * 60)]),
        ("shadow", ["timeout", "900", *_m("fdmr_runner.shadow", rdir, delta / "runs", delta / "published" / "latest",
                                          "--versions", delta / "versions", "--store", store)]),
        ("publish", _m("fdmr_runner.publish", rdir, store, d / "publish" / "sf-bay-delta", "--calibration",
                       d / "calibration" / "sf-bay-delta.json",
                       "--with-reach", delta / "published" / "latest", "--with-reach", bay / "published" / "latest",
                       "--with-reach", coast / "published" / "latest", "--with-reach", canals / "published" / "latest",
                       "--version", f"ours={delta / 'versions' / 'ours' / 'latest'}")),
    ]


def test_delta_is_read_as_full_and_steps_wait_on_what_they_need(tmp_path):
    """`delta`, the full cycle's old name, plans the same; with nothing yet
    published, the canals and the shadow are left out, as before; with less
    than 5 minutes of the first 35 left, the coast is not started."""
    plan = _plan("delta", "sf-bay-delta", tmp_path, now=ASKED + 31 * 60)
    names = [(n, c is not None) for n, c in plan]
    assert names == [("fetch", True), ("dsm2", True), ("canals", False), ("coast-grid", True), ("bay", True), ("coast", False), ("publish", True)]


def test_the_bay_deltas_nightly_and_hourly_cycles_are_as_before(tmp_path):
    rdir, d, store = REGIONS / "sf-bay-delta", tmp_path, tmp_path / "store" / "fdmr.sqlite"
    bay, coast = d / "bay" / "sf-bay-delta", d / "coast" / "sf-bay-delta"
    _latest(bay / "published" / "latest")
    plan = dict(_plan("nightly", "sf-bay-delta", d, now=ASKED + 30 * 60))
    assert list(plan) == ["fetch", "calibrate", "exchange", "publish", "nightly", "levels"]
    assert plan["fetch"] == _m("fdmr_runner.fetch", rdir, store, "--days", 16, "--pause", 1)
    assert plan["exchange"] == _m("fdmr_runner.exchange", rdir, bay, "--store", store, "--with-reach", f"coast={coast}")
    assert plan["levels"] == ["timeout", "600", *_m("fdmr_runner.coast", rdir, coast, "--levels", "--stop-by", ASKED + 44 * 60)]
    assert plan["nightly"] == _m("fdmr_runner.nightly", rdir, store, d)
    delta = d / "delta" / "sf-bay-delta"
    _latest(delta / "published" / "latest")
    plan = dict(_plan("nightly", "sf-bay-delta", d, now=ASKED + 30 * 60))
    assert list(plan) == ["fetch", "calibrate", "exchange", "timescales", "publish", "nightly", "levels"]
    assert plan["timescales"] == ["timeout", "600", *_m("fdmr_runner.network_timescales", rdir, delta)]
    assert "timescales" not in dict(_plan("full", "sf-bay-delta", d))  # nightly only
    hourly = _plan("hourly", "sf-bay-delta", d)
    assert [n for n, _ in hourly] == ["fetch", "publish"]
    assert hourly[1][1].count("--with-reach") == 4  # a reach not run this hour is still published, its latest


def test_rhine_cycles_check_sea_age_before_publishing(tmp_path):
    rdir, d, store = REGIONS / "rhine-meuse", tmp_path, tmp_path / "store" / "fdmr.sqlite"
    network, sea = d / "network" / "rhine-meuse", d / "sea" / "rhine-meuse"
    tool = tmp_path / "copernicusmarine"
    tool.write_text("")
    hourly = _plan("hourly", "rhine-meuse", d, cmems=str(tool))
    assert hourly == [
        ("fetch", _m("fdmr_runner.fetch", rdir, store, "--days", 16, "--no-measurements", "--pause", 1)),
        ("network", ["timeout", "600", *_m("fdmr_runner.network_run", rdir, store, network / "published")]),
        ("sea", ["timeout", "2100", *_m("fdmr_runner.sea", rdir, sea, "--publish", sea / "published",
                                           "--cmems", str(tool), "--stop-by", ASKED + 30 * 60)]),
        ("publish", _m("fdmr_runner.publish", rdir, store, d / "publish" / "rhine-meuse", "--calibration",
                       d / "calibration" / "rhine-meuse.json", "--with-reach", network / "published" / "latest")),
        ("tidal-scores", _m("fdmr_runner.tidal_scores", d, rdir)),
    ]
    _latest(sea / "published" / "latest")
    nightly = dict(_plan("nightly", "rhine-meuse", d, cmems=str(tool)))
    assert list(nightly) == ["fetch", "calibrate", "network", "sea", "publish", "tidal-scores", "nightly"]
    assert nightly["sea"] == ["timeout", "2100", *_m("fdmr_runner.sea", rdir, sea, "--publish", sea / "published",
                                                     "--cmems", tool, "--stop-by", ASKED + 30 * 60)]
    assert nightly["publish"][-2:] == ["--with-reach", str(sea / "published" / "latest")]
    without = dict(_plan("nightly", "rhine-meuse", d, cmems=str(tmp_path / "none")))
    assert without["sea"] is None  # no toolbox: left out, said so


def test_a_river_only_region_fetches_and_publishes():
    plan = _plan("full", "test-colorado", Path("/data"))
    assert [n for n, _ in plan] == ["fetch", "publish"]
    assert "--with-reach" not in plan[1][1]


def test_every_regions_reaches_have_a_driver_and_the_handoffs_order_them():
    for t in REGIONS.glob("*/region.toml"):
        drivers.driven(t.parent)  # raises for a reach no driver runs
    order = [r["id"] for _, r in drivers.driven(REGIONS / "sf-bay-delta")]
    assert order == ["delta", "canals", "bay", "coast"]


def _region(tmp: Path, reaches: str, handoffs: str = "", files=()) -> Path:
    d = tmp / "elsewhere"
    d.mkdir()
    (d / "region.toml").write_text('id = "elsewhere"\nname = "x"\ntimezone = "UTC"\n' + reaches + handoffs, encoding="utf-8")
    for f in files:
        (d / f).write_text("")
    return d


def test_a_new_region_shaped_otherwise_needs_data_files_only(tmp_path):
    """A region whose field takes its water from an open network, with a
    coast past it, in a different order in its region.toml: its steps follow
    the handoffs, each given the reach upstream's publish."""
    rdir = _region(tmp_path, '''
[[reaches]]
id = "outer"
kind = "coastal-field"
flow_source = "noaa-ofs:other"
[[reaches]]
id = "harbour"
kind = "2d-field"
flow_source = "noaa-ofs:another"
[[reaches]]
id = "net"
kind = "1d-tidal-network"
network = "net"
''', '''
[[handoffs]]
from = "harbour"
to = "outer"
[[handoffs]]
from = "net"
to = "harbour"
''', files=("bay.toml", "coast.toml"))
    data = tmp_path / "data"
    plan = dict(_plan("full", "elsewhere", data, rdir=rdir))
    assert list(plan) == ["fetch", "network", "outer-grid", "harbour", "outer", "publish"]
    assert plan["outer-grid"] == ["timeout", "300", *_m("fdmr_runner.coast", rdir, data / "outer" / "elsewhere",
                                                        "--grid-only", "--stop-by", ASKED + 240)]
    assert plan["harbour"][plan["harbour"].index("--coast-grid") + 1] == str(data / "outer" / "elsewhere" / "grid.npz")
    assert plan["harbour"][plan["harbour"].index("--delta") + 1] == str(data / "network" / "elsewhere" / "published" / "latest")
    assert plan["outer"][plan["outer"].index("--bay") + 1] == str(data / "harbour" / "elsewhere" / "published" / "latest")


def test_an_open_networks_time_scales_run_nightly_for_the_reach_its_toml_names(tmp_path):
    """#197's step on our own solver's network: nightly, once, after every
    reach's steps, for the reach network_timescales.toml names (or the first
    network reach), once it has published."""
    reaches = '''
[[reaches]]
id = "net"
kind = "1d-tidal-network"
network = "net"
[[reaches]]
id = "net2"
kind = "1d-tidal-network"
network = "net2"
'''
    rdir = _region(tmp_path, reaches, "", files=("network_timescales.toml",))
    data = tmp_path / "data"
    net = data / "network" / "elsewhere"
    assert "timescales" not in dict(_plan("nightly", "elsewhere", data, rdir=rdir))  # nothing published yet
    _latest(net / "published" / "latest")
    plan = _plan("nightly", "elsewhere", data, rdir=rdir)
    assert [n for n, _ in plan] == ["fetch", "calibrate", "network", "timescales", "publish", "nightly"]
    assert dict(plan)["timescales"] == ["timeout", "600", *_m("fdmr_runner.network_timescales", rdir, net)]
    assert [n for n, _ in _plan("hourly", "elsewhere", data, rdir=rdir)] == ["fetch", "network", "publish"]
    (rdir / "network_timescales.toml").write_text('reach = "net2"' + chr(10), encoding="utf-8")
    assert [n for n, _ in _plan("nightly", "elsewhere", data, rdir=rdir)].count("timescales") == 1
    (rdir / "network_timescales.toml").write_text('reach = "nowhere"' + chr(10), encoding="utf-8")
    assert "timescales" not in dict(_plan("nightly", "elsewhere", data, rdir=rdir))


def test_a_reach_no_driver_runs_and_handoffs_in_a_circle_are_refused(tmp_path):
    with pytest.raises(ValueError, match="no driver"):
        drivers.driver_of({"id": "x", "kind": "2d-field", "flow_source": "someone-else"})
    with pytest.raises(ValueError, match="circle"):
        drivers.order([{"id": "a", "kind": "river-routing"}, {"id": "b", "kind": "river-routing"}],
                      [{"from": "a", "to": "b"}, {"from": "b", "to": "a"}])
    with pytest.raises(ValueError, match="kind of cycle"):
        drivers.mode_of("weekly")


def test_whose_flows_are_published_is_the_reachs_own_switch(tmp_path):
    """`flows` on the reach in region.toml (#180), not in its driver's file:
    the live Bay-Delta's is HYDRO's, as dsm2.toml said before."""
    from fdmr_runner import delta

    assert delta.load(REGIONS / "sf-bay-delta")["flows"] == "hydro"
    rdir = _region(tmp_path, '[[reaches]]\nid = "n"\nkind = "1d-tidal-network"\nflow_source = "dsm2"\nflows = "ours"\n')
    (rdir / "dsm2.toml").write_text("days_back = 1\n", encoding="utf-8")
    assert delta.load(rdir)["flows"] == "ours"
    (rdir / "dsm2.toml").write_text('flows = "ours"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="reach's own setting"):
        delta.load(rdir)
    with pytest.raises(ValueError, match="one of"):
        drivers.flows({"id": "n", "flow_source": "dsm2", "flows": "hydro"})
    with pytest.raises(ValueError, match="external flow_source"):
        drivers.flows({"id": "n", "network": "n", "flows": "ours"})


def test_ready_steps_compete_by_cost_then_file_order(monkeypatch):
    from types import SimpleNamespace

    reaches = [{"id": name} for name in ("first", "second", "third", "expensive")]
    costs = {"first": 2, "second": 2, "third": 1, "expensive": 8}
    monkeypatch.setattr(drivers, "driver_of", lambda r: SimpleNamespace(cost=costs[r["id"]]))
    links = [{"from": "first", "to": "third"}] * 2
    assert [r["id"] for r in drivers.order(reaches, links)] == ["first", "third", "second", "expensive"]
    with pytest.raises(ValueError, match="duplicate reach"):
        drivers.order(reaches + [reaches[0]], links)
