"""Distinguish survey orientation from observed current, and check critical flow."""

import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from checksources import BOUND, LIFT, SEC, load, save
from discharge import rows
from fetch import digest
from identity import verify
from pyproj import Transformer
from shapely import transform
from shapely.geometry import Point, shape

G = 9.80665


def anchor():
    station = load(LIFT, "sources.json")["2011"]["station"]
    tr = Transformer.from_crs(4326, 32610, always_xy=True)
    return tr, tr.transform(*station)


def field(cache):
    verify(cache)
    return load(SEC, "parallel.json")["paired"]["records"]


def axis(boundary, cache, out):
    observations = rows(cache, "sections")
    props = (
        "channel_location_direction",
        "horizontal_velocity_description",
        "longitudinal_velocity_description",
        "vertical_velocity_description",
    )
    frequencies = {k: dict(Counter(v[k] for v in observations)) for k in props}
    signs = {
        k: dict(Counter(str(int(np.sign(float(v[k])))) for v in observations))
        for k in ("channel_flow", "channel_velocity")
    }
    candidates = sorted(
        {
            k
            for v in observations
            for k in v
            if any(
                x in k.lower()
                for x in (
                    "direction",
                    "velocity",
                    "bearing",
                    "azimuth",
                    "heading",
                    "angle",
                )
            )
        }
    )
    tr, (x, y) = anchor()
    source = boundary / "flow.json"
    assert digest(source) == load(BOUND, "sources.json")["map"]["flow"]["sha256"]
    lines = json.loads(source.read_bytes())["features"]
    info = {}
    for dx, dy in (
        (0, 0),
        (-50, 0),
        (-110, 0),
        (-170, 0),
        (-356, -185),
        (-560, -178),
        (-1080, -166),
    ):
        r = Point(x + dx, y + dy)
        findings = []
        for item in lines:
            p = item["properties"]
            g = transform(
                shape(item["geometry"]),
                lambda xy: np.column_stack(tr.transform(xy[:, 0], xy[:, 1])),
            )
            for piece in getattr(g, "geoms", [g]):
                assert piece.geom_type == "LineString"
                center = piece.project(r)
                at = piece.interpolate(center)
                bearings = {}
                for scope in (25, 100, 250):
                    a, b = [
                        piece.interpolate(
                            min(piece.length, max(0, center + sign * scope))
                        )
                        for sign in (-1, 1)
                    ]
                    heading = math.degrees(math.atan2(b.x - a.x, b.y - a.y)) % 360
                    bearings[scope] = (heading, min(heading % 180, 180 - heading % 180))
                findings.append(
                    {
                        "distance": r.distance(at),
                        "dx": at.x - x,
                        "dy": at.y - y,
                        "name": p["gnis_name"],
                        "feature": p["OBJECTID"],
                        "kind": p["ftype"],
                        "direction": p["flowdir"],
                        "bearings": bearings,
                    }
                )
        findings.sort(key=lambda v: v["distance"])
        found = {
            "any": findings[0],
            "stream": next(f for f in findings if f["kind"] in (336, 460)),
            "named": next(f for f in findings if f["name"]),
        }
        print(
            dx,
            dy,
            [
                (
                    k,
                    v["name"],
                    v["feature"],
                    v["kind"],
                    v["direction"],
                    round(v["distance"], 1),
                    round(v["bearings"][100][0], 1),
                )
                for k, v in found.items()
            ],
        )
        info[f"{dx},{dy}"] = found
    save(
        out / "bearing.json",
        {
            "signs": signs,
            "fields": candidates,
            "frequencies": frequencies,
            "lines": info,
            "source_sha": digest(source),
            "map_codes": dict(Counter(v["properties"]["flowdir"] for v in lines)),
        },
    )


def energy(q, b, a):
    v = q / a
    depth = a / b
    crit = ((q / b) ** 2 / G) ** (1 / 3)
    head = v**2 / (2 * G)
    return {
        "depth": depth,
        "speed": v,
        "fr": v / math.sqrt(G * depth),
        "velocity_head": head,
        "energy": depth + head,
        "critical": crit,
        "minimum": 1.5 * crit,
    }


def hydrodynamics(cache, out):
    pairs = field(cache)
    opening = load(SEC, "opening.json")["plans"]
    reports = {}
    for n, r in pairs.items():
        fold = opening[r["fold"]]
        assert n not in fold["training"]
        observed = r["level"]
        h0 = fold["gates"]["linear_sparse"]["lower"]
        values = []
        for arm in r["parts"]:
            q, b, a = [arm[k] for k in ("flow", "width", "area")]
            v = energy(q, b, a)
            v.update(
                source_speed=arm["velocity"],
                low=energy(0.9 * q, b, 1.1 * a)["fr"],
                high=energy(1.1 * q, b, 0.9 * a)["fr"],
            )
            assert v["minimum"] <= v["energy"] + 1.0e-10
            values.append(v)
        delta = observed - h0
        actual = r["parts"][1]
        free = {}
        for label, extra in [
            ("simple", 0.0),
            ("main", values[0]["velocity_head"]),
            ("plus", 0.10),
            ("minus", -0.10),
            ("side", values[1]["velocity_head"]),
        ]:
            head = max(delta + extra, 0.0)
            estimate = actual["width"] * math.sqrt(G) * (head / 1.5) ** 1.5
            free[label] = {
                "available": head,
                "discharge": estimate,
                "observed": actual["flow"],
                "error": estimate - actual["flow"],
                "enough": head >= values[1]["minimum"],
            }
        reports[n] = {
            "year": r["fold"],
            "quality": r["rating"],
            "aligned": r["aligned"],
            "main": values[0],
            "side": values[1],
            "level": observed,
            "threshold": h0,
            "free": free,
        }
    summaries = {}
    for label, subset in [
        ("all", list(reports.values())),
        ("nonpoor", [r for r in reports.values() if r["quality"] != "Poor"]),
        ("poor", [r for r in reports.values() if r["quality"] == "Poor"]),
        ("aligned", [r for r in reports.values() if r["aligned"]]),
    ]:
        tests = {}
        for key in free:
            estimates = [r["free"][key] for r in subset]
            tests[key] = {
                "available": sum(v["enough"] for v in estimates),
                "mae": float(np.mean([abs(v["error"]) for v in estimates])),
                "bias": float(np.mean([v["error"] for v in estimates])),
            }
        summaries[label] = {"n": len(subset), "tests": tests}
    for key in ("main", "side"):
        print(
            key,
            [round(r[key]["fr"], 3) for r in reports.values()],
            max(r[key]["high"] for r in reports.values()),
        )
    print(summaries["all"])
    save(out / "critical.json", {"records": reports, "scores": summaries})


def run(source, target, boundary, cache, out):
    verify(cache)
    axis(boundary, cache, out)
    hydrodynamics(cache, out)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
