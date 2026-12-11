"""Every region with a network built from open data (#23, #194): what the
network reads is what the region fetches, its sources are named, and its
handoffs name its junctions by their place in the list."""

import tomllib
from pathlib import Path

import pytest

from fdmr_plugins import open_network
from fdmr_runner import network_build
from fdmr_runner.region import load_region

ROOT = Path(__file__).resolve().parents[2] / "regions"
NETWORKS = [(d, r["network"]) for d in sorted(p.parent for p in ROOT.glob("*/region.toml"))
            for r in load_region(d).reaches if r.get("network")]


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
