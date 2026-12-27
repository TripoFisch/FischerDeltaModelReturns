"""Verify the junction, basin areas and original gauge metadata without scoring a trial."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

from tributaries import HERE, IDS, PRIOR, read, save

SITES = {"01379500", "01381900", "01389500", "01389000", "01389005", *IDS.values()}


def check_files(folder):
    rows = {}
    for item in map(json.loads, (folder / "fetch.jsonl").read_bytes().splitlines()):
        name = item["name"]
        assert name == Path(name).name and name not in rows
        assert item["sha256"] == hashlib.sha256((folder / name).read_bytes()).hexdigest()
        rows[name] = item
    return rows


def collect(areas, topology):
    us = check_files(areas)
    nw = check_files(topology)
    gauges = {}
    for gauge in sorted(SITES):
        name = f"{gauge}.json"
        x = read(areas / name)["properties"]
        assert us[name]["url"].endswith(f"/items/USGS-{gauge}?f=json")
        assert x["monitoring_location_number"] == gauge and x["agency_code"] == "USGS"
        assert x["state_code"] == "34" and x["site_type_code"] == "ST"
        gauges[gauge] = dict(name=x["monitoring_location_name"], square_miles=x["drainage_area"])
    order = {}
    for lid in ("PPPN4", "PINN4", "LTFN4"):
        name = lid + ".json"
        info = read(topology / name)
        assert nw[name]["url"].endswith(f"/gauges/{lid}/riverflow")
        assert info["startingPoint"]["LID"] == lid
        order[lid] = info
    other = {}
    for lid in ("MWLN4", "SIGN4"):
        name = lid + ".json"
        info = read(topology / name)
        assert nw[name]["url"].endswith("/gauges/" + lid)
        assert info["lid"] == lid
        other[lid] = {k: info[k] for k in ("usgsId", "name", "latitude", "longitude")}
    counts = Counter()
    with (topology / "junction.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            assert r["station"] in other
            counts[r["station"], r["primaryname"], r["primaryunits"], r["secondaryname"], r["secondaryunits"]] += 1
    return dict(usgs=us, noaa=nw, gauges=gauges, order=order, nearby=other,
                fields=[[*k, v] for k, v in counts.items()])


def verify(basin, upstream, groups):
    def sequence(lid, key):
        return [g["LID"] for g in basin["order"][lid][key]]

    order = sequence("LTFN4", "upstream")
    assert order.index("PINN4") < order.index("SIGN4")
    assert "LTFN4" in sequence("PINN4", "downstream")
    assert "MWLN4" in sequence("PPPN4", "downstream")
    assert basin["nearby"]["MWLN4"]["usgsId"] == ""
    assert all(row[0] != "MWLN4" for row in basin["fields"])
    for lid, code in IDS.items():
        assert upstream["stations"][lid]["usgsId"] == code and code in basin["gauges"]
    observed = read(PRIOR / "later-pairs.json")["LTFN4"]["aligned"]
    assert [s["origin"] for s in groups["december"]["starts"]] == [s["official_issue"] for s in observed]
    areas = {k: row["square_miles"] for k, row in basin["gauges"].items()}
    return dict(unrepresented_square_miles=areas["01389500"] - areas["01381900"] - areas["01388500"],
                fraction=round(areas["01388500"] / areas["01389500"], 6))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--raw", nargs=2, type=Path)
    args = p.parse_args()
    if args.raw:
        save("gauges.json", collect(*args.raw))
    print(verify(read(HERE / "gauges.json"), read(HERE / "upstream.json"), read(HERE / "support.json")))
