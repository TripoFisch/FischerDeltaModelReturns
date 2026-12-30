"""Locate candidate thermometer series in archived surface-water polygons."""

import json
import os
import runpy
import tomllib
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

import shapely as sh
from chainage import UTM
from density import ARCHIVE, connect, digest

ROOT = Path(__file__).resolve().parent
REGION = ROOT.parents[2] / "regions/sf-bay-delta"
saved = runpy.run_path(
    str(
        ROOT.parents[2]
        / "docs/lab-notebook/snapshots/heat216-pondsites-20261230/python/fdmr_runner/pool_water.py"
    )
)
OUTLINE_TOLERANCE_M = saved["OUTLINE_TOLERANCE_M"]
inside = saved["inside"]
SOURCES = ("pool_water.json", "region.toml", "overlays.toml")


def stations():
    regional = tomllib.loads((REGION / "region.toml").read_text())
    overlay = tomllib.loads((REGION / "overlays.toml").read_text())
    direct = defaultdict(set)
    for config in (regional, overlay):
        for row in config["stations"]:
            key = (row.get("source", config.get("default_source")), row["site"])
            if key[0] and "lat" in row and "lon" in row:
                direct[key].add((row["lon"], row["lat"]))
    structures = {
        (row.get("source", overlay["default_source"]), row["site"])
        for row in overlay["structures"]
        if "site" in row
    }
    return direct, structures


def usable(db, key, lo, hi):
    total = Counter()
    for t, value, flag in db.execute(
        """SELECT o.t,o.value,o.qualifier FROM series s JOIN obs o ON o.series_id=s.id
        WHERE s.source=? AND s.site=? AND s.parameter='water_temperature' AND s.unit='degC'
        AND o.t>? AND o.t<=? ORDER BY o.t""",
        (*key, lo, hi),
    ):
        if not flag and value is not None and -2.0 <= value <= 45.0:
            total[t] += 1
    return sum(v == 1 for v in total.values())


def unmatched(edges):
    tips = Counter(tuple(point) for line in edges for point in (line[0], line[-1]))
    return sum(x % 2 for x in tips.values())


def placement(xy, edges, projected):
    lon, lat = xy
    point = sh.Point(*UTM(lon, lat))
    dist = min(shape.distance(point) for shape in projected)
    return bool(inside(lon, lat, edges)), float(dist)


def run():
    dbfile = Path(os.environ["REF"])
    assert digest(dbfile) == ARCHIVE
    direct, structures = stations()
    polys = json.loads(
        (
            ROOT.parents[2]
            / "docs/lab-notebook/snapshots/heat216-pondsites-20261230/regions/sf-bay-delta/pool_water.json"
        ).read_bytes()
    )["pools"]
    prior = json.loads((ROOT / "ponds.json").read_bytes())
    mask = {k: q["outline"] for k, q in polys.items() if k in prior["curves"]}
    projected = {
        k: [sh.transform(sh.LineString(ring), UTM, interleaved=False) for ring in rows]
        for k, rows in mask.items()
    }
    located = []
    metadata = Counter()
    with closing(connect(dbfile)) as db:
        keys = db.execute(
            "SELECT DISTINCT source,site FROM series WHERE parameter='water_temperature' AND unit='degC' ORDER BY source,site"
        ).fetchall()
        for key in keys:
            if key not in direct:
                metadata["structure_only" if key in structures else "no_location"] += 1
                continue
            metadata["located"] += 1
            found = []
            open_candidates = []
            distances = []
            for pond, edges in mask.items():
                match = [
                    placement(x, edges, projected[pond]) for x in sorted(direct[key])
                ]
                distances.append((min(r[1] for r in match), pond))
                if all(flag and d > OUTLINE_TOLERANCE_M for flag, d in match):
                    if unmatched(edges):
                        open_candidates.append(pond)
                    else:
                        found.append(pond)
            gap, nearest = min(distances)
            accepted = {
                d: usable(db, key, case["issue"], case["issue"] + case["steps"] * 300)
                for d, case in prior["issues"].items()
            }
            located.append(
                {
                    "source": key[0],
                    "site": key[1],
                    "positions": len(direct[key]),
                    "inside": found,
                    "rejected_open": open_candidates,
                    "nearest": nearest,
                    "outline_m": gap,
                    "quality": accepted,
                }
            )
    result = {
        "archive": ARCHIVE,
        "sources": {
            f: digest(
                ROOT.parents[2]
                / "docs/lab-notebook/snapshots/heat216-pondsites-20261230/regions/sf-bay-delta"
                / f
                if f == "pool_water.json"
                else REGION / f
            )
            for f in SOURCES
        },
        "instruments": len(keys),
        "mapped_pools": sorted(mask),
        "odd_endpoints": {k: unmatched(v) for k, v in mask.items()},
        "no_polygon": sorted(set(prior["curves"]) - mask.keys()),
        "location": dict(metadata),
        "sites": located,
    }
    (Path(os.environ["U"]) / "pondsites.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(len(keys), metadata, result["mapped_pools"])
    for row in sorted(located, key=lambda x: x["outline_m"])[:8]:
        print(
            row["site"],
            row["inside"],
            row["nearest"],
            round(row["outline_m"]),
            sum(row["quality"].values()),
        )


if __name__ == "__main__":
    run()
