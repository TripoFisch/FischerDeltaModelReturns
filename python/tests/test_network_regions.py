"""Every region with a network built from open data (#23, #194): what the
network reads is what the region fetches, its sources are named, and its
handoffs name its junctions by their place in the list."""

import json
import tomllib
from pathlib import Path

import pytest

from fdmr_plugins import open_network
from fdmr_runner import network_build
from fdmr_runner.region import load_region

ROOT = Path(__file__).resolve().parents[2] / "regions"
NETWORKS = [(d, r["network"]) for d in sorted(p.parent for p in ROOT.glob("*/region.toml"))
            for r in load_region(d).reaches if r.get("network")]


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/tidal_paths.json")), ids=lambda p: p.parent.name)
def test_published_tidal_paths_preserve_hydraulics_and_meet_routed_rivers(path):
    import numpy as np
    from fdmr_runner import network_run

    folder = path.parent
    cfg, built = open_network.load(folder, "tidal")
    channels = built["channels"]
    no_pools = {**built, "pools": []}
    geo, _ = network_run.geometry("tidal", cfg, no_pools, np.zeros(len(channels)), folder)
    for c, e in zip(channels, geo["elements"]):
        assert c["id"] == e["name"] and c["length_m"] == e["end_m"]
    for h in load_region(folder).handoffs:
        if h["to"] != "tidal" or "junction" not in h:
            continue
        mouth = json.loads((folder / (h["from"] + ".json")).read_bytes())["coords"][-1]
        node = next(n for n in geo["nodes"] if n["id"] == h["node"])
        assert [node["lon"], node["lat"]] == mouth
        assert any((e["up"] == node["id"] and line[0] == mouth)
                   or (e["down"] == node["id"] and line[-1] == mouth)
                   for e, line in zip(geo["elements"], geo["lines"]))


def test_mad_river_has_its_own_ocean_outlet():
    region = load_region(ROOT / "humboldt-bay")
    assert all(h["from"] != "mad" for h in region.handoffs)
    cfg, _ = open_network.load(ROOT / "humboldt-bay", "tidal")
    assert not open_network.inflows(next(j for j in cfg["junctions"] if j["id"] == "mad-slough-head"))


@pytest.mark.parametrize("region_dir,name", NETWORKS, ids=lambda x: getattr(x, "name", x))
def test_a_network_reads_only_what_its_region_fetches(region_dir, name):
    region = load_region(region_dir)
    cfg = tomllib.loads((region_dir / f"{name}.toml").read_text(encoding="utf-8"))
    network_build.sources(cfg["network"])  # its lines and bed named
    fetched = {(s["source"], s["site"]) for s in region.stations} | {(g.source, g.site) for g in region.gauges}
    read = []
    for j in cfg["junctions"]:
        if "stage" in j:
            read.append(j["stage"])
            if "forecast_from" in j["stage"]:
                read.append(j["stage"]["forecast_from"])
        read += open_network.inflows(j)
    read += [b for b in (cfg.get("salt") or {}).get("boundary", {}).values() if "site" in b]
    read += [r for r in (cfg.get("salt") or {}).get("rivers", {}).values() if "site" in r]
    read += [b for st in cfg.get("stations", []) for b in st.get("beside", [])]  # another model beside ours (#194)
    missing = sorted({(s["source"], s["site"]) for s in read} - fetched)
    assert not missing, f"{region.id}: the network reads series its region does not fetch: {missing}"
    # Each tide station a network sets its level from is asked on one datum.
    sea = {(s["source"], s["site"]) for s in read if s["source"] == "noaa-tides"}
    for s in region.stations:
        if (s["source"], s["site"]) in sea:
            assert s.get("datum") == "NAVD" or cfg["network"]["datum"] == "MLLW", (s["site"], cfg["network"]["datum"])


@pytest.mark.parametrize("region_dir,name", NETWORKS, ids=lambda x: getattr(x, "name", x))
def test_a_handoff_names_its_junction_by_its_place(region_dir, name):
    region = load_region(region_dir)
    cfg = tomllib.loads((region_dir / f"{name}.toml").read_text(encoding="utf-8"))
    ids = [j["id"] for j in cfg["junctions"]]
    reach = next(r["id"] for r in region.reaches if r.get("network") == name)
    for h in region.handoffs:
        if h["to"] == reach and "junction" in h:
            assert ids.index(h["junction"]) + 1 == h["node"], (region.id, h)
    for c in cfg["channels"]:
        assert c["from"] in ids and c["to"] in ids, (region.id, c["id"])


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/tidal.json")), ids=lambda p: p.parent.name)
def test_tidal_routes_have_no_loops(path):
    import fdmr_geo

    for c in json.loads(path.read_bytes())["channels"]:
        network_build.check_route(c["id"], c["coords"])
        if "route_length_m" in c:
            distance = round(fdmr_geo.along(list(map(tuple, c["coords"])))[-1], 1)
            assert c["route_length_m"] == distance
            assert (c["length_m"] == distance) == (c["length_basis"] == "corrected route")


@pytest.mark.parametrize("line", [
    [(0, 0), (1, 1), (0, 0.0000001)],  # repeated after rounding
    [(0, 0), (2, 2), (1, 1)],  # partial backtrack
    [(0, 0), (2, 2), (0, 2), (2, 0)],  # crossing without a shared vertex
    [(0, 2), (2, 2), (2, 1), (1, 2)],  # touches the middle of an earlier leg
])
def test_loop_guard(line):
    with pytest.raises(ValueError, match="channel example"):
        network_build.check_route("example", line)
    network_build.check_route("simple", [(2, 2), (1, 2), (0, 2), (0, 0), (1, 1)])
