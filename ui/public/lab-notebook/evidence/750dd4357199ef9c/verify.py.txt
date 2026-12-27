"""Check paired evidence and emit the reproducible audit with input digests."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from routes import ACCEPTED, BASE, FLOWS, MS, REGIONS, ROOT, candidate, original
from fdmr_plugins import open_network
from fdmr_runner.network_build import check_route


def require(test, message):
    if not test:
        raise ValueError(message)


def compare(reference, runs, name):
    require(len(reference) == len(runs) == 3, name)
    for before, after in zip(reference, runs):
        require(before["scores"].keys() == after["scores"].keys(), name)
        for site, a in before["scores"].items():
            b = after["scores"][site]
            require(a["n"] == b["n"] > 0, site)
            if name == "selection":
                limit = a["rmse"] * 1.01 if site in FLOWS else a["rmse"] + 0.01
                require(b["rmse"] <= limit, site)
                if site in ("07381590", "07381600"):
                    require(b["rmse"] < a["rmse"], site)


def audit(inputs, results):
    def read(name):
        return json.loads((results / (name + ".json")).read_bytes())

    routes = {}
    for region in REGIONS:
        cfg, current = open_network.load(ROOT / "regions" / region, "tidal")
        expected, changes = candidate(region)
        require(current == expected, region)
        routes.update(changes)
        old = original(region)["channels"]
        for s in cfg.get("stations", []):
            idx = open_network.place(old, s)
            require(idx == open_network.place(current["channels"], s), s["site"])
            if old[idx[0]]["id"] not in ACCEPTED:
                require(
                    open_network.place_along(old, s)
                    == open_network.place_along(current["channels"], s),
                    s["site"],
                )
    count = 0
    for p in (ROOT / "regions").glob("*/tidal.json"):
        for ch in json.loads(p.read_bytes())["channels"]:
            check_route(ch["id"], ch["coords"])
            count += 1
    runs = {region: read(region) for region in REGIONS}
    runs[MS].update(read("selected"))
    for region, tests in runs.items():
        for name, rows in tests.items():
            compare(tests["control"], rows, name)
    require(
        set(runs[MS]["selection"][0]["geometry"]) == ACCEPTED, "mismatched selection"
    )
    flood = read("flood")
    flood.update(read("selected-flood"))
    require(flood["selection"] == flood["control"], "flood regression")
    clocks = read("clock")
    require(
        len(clocks) == 8 and all(v["full_days"] >= 15 for v in clocks.values()),
        "incomplete clocks",
    )
    reports = [read(p.stem) for p in sorted(results.glob("*-scores.json"))]
    require(len(reports) == 4, "missing score file")
    for report in reports:
        for station in report["stations"]:
            bands = station["scores"]
            require(
                bool(bands["short"] or bands["recovered"])
                == (station["site"] != "ista"),
                station["site"],
            )
            for b in filter(None, bands.values()):
                x = b["latest"]
                require(
                    x["published"] < x["target"] <= report["generated"], station["site"]
                )
    names = ["gauge.zip", "capture.zip", "clocks.zip"] + [
        f"fore-{code}.json" for code in ("ista", "sile", "yalo", "ve19")
    ]
    return {
        "base": BASE,
        "inputs": {n: sha256((inputs / n).read_bytes()).hexdigest() for n in names},
        "channels": count,
        "routes": routes,
        "hydraulics": sorted(ACCEPTED),
        "december": runs,
        "flood": flood,
        "clock": clocks,
        "issued": reports,
    }


if __name__ == "__main__":
    result = audit(Path(sys.argv[1]), Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
        newline="\n",
    )
    print(
        result["channels"],
        "channels,",
        len(result["routes"]),
        "routes,",
        result["hydraulics"],
    )
