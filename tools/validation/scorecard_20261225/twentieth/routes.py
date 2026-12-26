"""Rebuild and screen ten looped network walks without fitting to any gauge."""

import itertools
import json
import subprocess
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import fdmr_geo
import numpy as np
from fdmr_plugins import open_network as op
from shapely.geometry import LineString
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[4]
MS = "mississippi-atchafalaya"
REGIONS = {
    MS: [
        "ms-nola-bc",
        "ms-bc-hop",
        "pass-a-loutre",
        "atch-basin-cyp",
        "wax-lake-outlet",
        "lower-atch-mc",
    ],
    "ny-harbor": ["harlem-river-north"],
    "puget-sound": ["skagit-north-fork", "hood-canal-south"],
    "venice-lagoon": ["canale-dei-petroli-upper"],
}
# A segment-intersection check revealed three additional simple crossings
# without repeated vertices. Only their tracks are under review.
EXTRA = {
    "puget-sound": ["saratoga-north"],
    "venice-lagoon": ["malamocco-pellestrina", "chioggia-pellestrina"],
}
ACCEPTED = {"atch-basin-cyp", "wax-lake-outlet"}
BASE = "b37cc6736c9c600f3498281227b0dc157f488081"


def original(region):
    raw = subprocess.check_output(
        ["git", "show", f"{BASE}:regions/{region}/tidal.json"], cwd=ROOT
    )
    return json.loads(raw)


FLOWS = {"07374525", "07381590", "07381600"}
DAY = 86400


def rebuild(line):
    xy = list(map(tuple, line))
    # Only intersections of the original segments may create new links.
    # Integer microdegrees also detect an exact mid-segment touch at Wax
    # Lake that binary floating-point longitudes put just off the segment.
    units = [(round(x * 1e6), round(y * 1e6)) for x, y in xy]
    network = unary_union(LineString(units))
    edges = defaultdict(list)
    for seg in getattr(network, "geoms", [network]):
        for a, b in itertools.pairwise((x / 1e6, y / 1e6) for x, y in seg.coords):
            w = fdmr_geo.distance_m(a, b)
            edges[a].append((b, w, None))
            edges[b].append((a, w, None))
    walk = fdmr_geo.shortest_path(edges, xy[0], xy[-1])
    if not walk or len(walk) < 2:
        raise ValueError("missing connected walk")
    pts = [(round(x, 6), round(y, 6)) for (x, y), _ in walk]
    pts = [p for p, _ in itertools.groupby(pts)]
    if (
        pts[0] != xy[0]
        or pts[-1] != xy[-1]
        or len(set(pts)) != len(pts)
        or not LineString(pts).is_simple
    ):
        raise ValueError("invalid route")
    return list(map(list, pts))


def apply(cfg, network, selection, hydraulic=True):
    channels = network["channels"]

    def places():
        return {s["site"]: op.place(channels, s) for s in cfg.get("stations", [])}

    before = places()
    report = {}
    for c in channels:
        cid = c["id"]
        if cid not in selection:
            continue
        old, coords = c["length_m"], c["coords"]
        c["coords"] = rebuild(coords)
        length = round(fdmr_geo.along(list(map(tuple, c["coords"])))[-1], 1)
        report[cid] = [old, length, len(coords), len(c["coords"])]
        if hydraulic:
            c["length_m"] = length
            n = len(c["sections"]) - 1
            for i, sec in enumerate(c["sections"]):
                sec["at_m"] = round(length * i / n, 3)
            # Older Harlem metadata describes the seven unsurveyed interior
            # indices in a shorter build. Retain those indices at their new positions.
            if cid == "harlem-river-north":
                if len(c["unsurveyed_m"]) != 7:
                    raise ValueError("check survey metadata")
                c["unsurveyed_m"] = [round(s["at_m"]) for s in c["sections"][1:8]]
    if set(report) != set(selection) or places() != before:
        raise ValueError((report, places(), before))
    return report


def window(region, archive, start, changes):
    path = ROOT / "regions" / region
    cfg, _ = op.load(path, "tidal")
    built = original(region)
    geom = apply(cfg, built, changes)
    end = start + 7 * DAY
    raw = {
        (src, site, quantity): [(t, v) for t, v, _ in series]
        for src, site, quantity, unit, series in archive
    }

    def read(src, site, quantity, a, b):
        return [(t, v) for t, v in raw.get((src, site, quantity), []) if a <= t <= b]

    step = int(cfg["network"]["dt_s"])
    with patch.object(op, "load", return_value=(cfg, built)):
        driven = op.drive(path, "tidal", read, start - 2 * DAY, 9 * DAY // step)
    result = op.simulate(driven)
    for name in ("node_z", "end_q"):
        if not np.isfinite(result[name]).all():
            raise ValueError(name)
    times = result["times"]
    scores = {}
    for station in cfg.get("stations", []):
        site = station["site"]
        if not station.get("held_out") or site in {
            j["stage"]["site"] for j in cfg["junctions"] if "stage" in j
        }:
            continue
        if site in FLOWS:
            ci, si = driven.stations[site]
            if si != len(built["channels"][ci]["sections"]) - 1:
                raise ValueError("gauge no longer at end")
            pred = result["end_q"][:, ci, 1]
            obs = read("usgs", site, "discharge", start, end - 1)
        else:
            pred = result["stations"][site]
            obs = read(
                station.get("source", "noaa-tides"), site, "water_level", start, end - 1
            )
        if not obs:
            continue
        t, v = np.array(obs).T
        error = np.interp(t, times, pred) - v
        scores[site] = {
            "n": len(t),
            "rmse": float(np.mean(error**2) ** 0.5),
            "bias": float(np.mean(error)),
        }
    return {
        "geometry": geom,
        "scores": scores,
        "level_range_m": [float(result["node_z"].min()), float(result["node_z"].max())],
    }


def candidate(region):
    path = ROOT / "regions" / region
    cfg, _ = op.load(path, "tidal")
    built = original(region)
    names = REGIONS[region] + EXTRA.get(region, [])
    promoted = [n for n in names if n in ACCEPTED]
    held = [n for n in names if n not in ACCEPTED]
    report = apply(cfg, built, held, hydraulic=False)
    report.update(apply(cfg, built, promoted))
    for c in built["channels"]:
        if c["id"] in report:
            c["route_length_m"] = report[c["id"]][1]
            c["length_basis"] = (
                "corrected route"
                if c["id"] in ACCEPTED
                else "prior hydraulic length retained pending validation"
            )
        if not LineString(c["coords"]).is_simple:
            raise ValueError(c["id"])
    return built, report


def write_candidates():
    for reg in REGIONS:
        built, changes = candidate(reg)
        path = ROOT / "regions" / reg / "tidal.json"
        if json.loads(path.read_bytes()) not in [original(reg), built]:
            raise ValueError(f"unexpected edits to {path}")
        path.write_text(
            json.dumps(built, separators=(",", ":")) + "\n",
            encoding="utf8",
            newline="\n",
        )
        print(reg, changes)


def main():
    if sys.argv[1:] == ["--write-candidates"]:
        write_candidates()
        return
    bundle, output, region = sys.argv[1:4]
    with zipfile.ZipFile(bundle) as z:
        archive = json.loads(z.read(region + ".json"))
    names = REGIONS[region]
    tests = {"control": [], **{k: [k] for k in names}, "combined": names}
    if len(sys.argv) > 4:
        tests = {"selection": sys.argv[4:]}
    results = {}
    for label, changes in tests.items():
        rows = results[label] = []
        for day in [5, 12, 19]:
            start = int(datetime(2026, 12, day, tzinfo=timezone.utc).timestamp())
            row = window(region, archive, start, changes)
            rows.append(row)
            print(
                region,
                label,
                day,
                {k: round(v["rmse"], 4) for k, v in row["scores"].items()},
                flush=True,
            )
    Path(output).write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
