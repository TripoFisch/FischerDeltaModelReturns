"""Mapped support and water inventory needed by the already measured balances."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from overlap import (
    BASE,
    CHANGES,
    DIRECT,
    END,
    FOOT,
    HEAD,
    OPERATIONS,
    ORIGIN,
    archived,
    describe,
    gauge_copy,
    knots,
    mean_pair,
    net,
)
from pyproj import Transformer
from source_case import REGION, epoch, output

PREVIOUS = (
    Path(__file__).resolve().parents[1] / "budget216_bypass_20261230" / "results.json"
)
SHORE = REGION / "display_water.json"
PROJECT = Transformer.from_crs(4326, 32610, always_xy=True)
WIDTHS = (100, 250, 1000)
STEP = 900


def between(coords, arc, left, right):
    if not 0 <= left < right <= arc[-1] or np.any(np.diff(arc) < 0):
        raise ValueError("Unsupported river position")
    s = np.r_[left, arc[(arc > left) & (arc < right)], right]
    return np.column_stack([np.interp(s, arc, col) for col in coords.T])


def project(line):
    return sh.transform(line, PROJECT.transform, interleaved=False)


def lines(area):
    main = area == "middle"
    specs = {
        "river": ("11390500", "11425500" if main else "11447650"),
        "feather": ("FSB" if main else "GRL", None),
        "bear": (None, None),
    }
    if not main:
        specs.update(yuba=("11421000", None), american=("11446500", None))
    routes = {}
    info = {}
    for k, (start, end) in specs.items():
        path = REGION / (k + ".json")
        r = json.loads(path.read_bytes())
        left = r["gauges_m"][start] if start else 0.0
        right = r["gauges_m"][end] if end else r["length_m"]
        z = between(np.array(r["coords"]), np.array(r["chainage_m"]), left, right)
        line = project(sh.LineString(z))
        routes[k] = line
        info[k] = {
            "hash": hashlib.sha256(path.read_bytes()).hexdigest(),
            "from": start or "head",
            "to": end or "end",
            "distance_m": right - left,
            "projected_m": line.length,
        }
    for k in specs:
        if k == "river":
            continue
        parent = "feather" if k in ("bear", "yuba") else "river"
        info[k]["tail_to_parent_m"] = routes[parent].distance(
            sh.Point(routes[k].coords[-1])
        )
    return routes, info


def polygons(where):
    data = json.loads(SHORE.read_bytes())
    if data["scope"] != "display-only":
        raise ValueError("Different map source")
    extent = project(sh.box(*data["coverage_bbox"]))
    if not extent.covers(where):
        raise ValueError("Water map bounds")
    parts = []
    invalid = 0
    # Select adjacent pieces before union. Avoid projecting distant coastlines.
    for feature in data["geojson"]["features"]:
        multi = sh.geometry.shape(feature["geometry"])
        for p in multi.geoms if multi.geom_type == "MultiPolygon" else [multi]:
            if p.is_empty:
                continue
            local = project(p)
            if not where.envelope.intersects(local.envelope):
                continue
            if not local.is_valid:
                invalid += 1
                local = sh.make_valid(local, method="structure", keep_collapsed=False)
            if where.intersects(local):
                parts.append(local.intersection(where))
    if not parts:
        raise ValueError("No shoreline support")
    combined = sh.union_all(parts)
    if combined.is_empty or not combined.is_valid:
        raise ValueError("Invalid shoreline support")
    return combined, {
        "file_sha256": hashlib.sha256(SHORE.read_bytes()).hexdigest(),
        "source": data["provenance"]["source"],
        "input_sha256": data["provenance"]["sha256"],
        "attribution": data["provenance"]["attribution"],
        "invalid_in_envelope": invalid,
        "pieces": len(parts),
    }


def coverage(water, routes, width):
    area = sh.union_all([s.buffer(width, cap_style="flat") for s in routes.values()])
    covered = water.intersection(area).area
    if not 0 < covered <= area.area * (1 + 1.0e-9):
        raise ValueError("Invalid water share")
    return {"corridor_km2": area.area / 1e6, "mapped_km2": covered / 1e6}


def support(water, routes):
    return {k: r.intersection(water).length / r.length for k, r in routes.items()}


def longest(mask):
    d = np.diff(np.r_[0, mask.astype(int), 0])
    a, b = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    if not len(a):
        raise ValueError("No common measurements")
    i = np.argmax(b - a)
    out = np.zeros_like(mask, dtype=bool)
    out[a[i] : b[i]] = True
    return out, len(a)


def dashboard(path):
    a, vintage = gauge_copy(path)
    b, version = archived()
    previous = json.loads(PREVIOUS.read_bytes())
    for s, r in vintage.items():
        if r["sha256"] != previous["gauge_input"][s]["sha256"]:
            raise ValueError("Gauge revision")
    for s, r in version.items():
        if r["sha256"] != previous["other_input"][s]["sha256"]:
            raise ValueError("Bypass revision")
    observed = {**a, **{s: b[s] for s in OPERATIONS}}
    t = np.arange(ORIGIN, END + 1, STEP)
    q = {k: mean_pair(knots(seq, t)) for k, seq in observed.items()}
    mask = np.isfinite(
        np.array([*q.values(), *[mean_pair(knots(b[s], t)) for s in DIRECT]])
    ).all(axis=0)
    if mask.sum() != previous["quarter"]["common"]:
        raise ValueError("Inconsistent coverage")
    return q, mask


def storage(q, mask, missing, area, widths):
    s = {k: v[mask] for k, v in q.items()}
    direct = {**BASE, **CHANGES}
    if area == "middle":
        ext = direct
    else:
        ext = {
            k: v
            for k, v in {**HEAD, **direct, **FOOT}.items()
            if k not in ("FSB", "11425500")
        }
        if (
            np.max(abs(net(HEAD, s) + net(direct, s) + net(FOOT, s) - net(ext, s)))
            > 1.0e-9
        ):
            raise ArithmeticError("Incorrect exterior water")
    ledger = describe(ext, s, STEP)
    scale = mask.sum() * STEP / 1.0e6
    volumes = np.array([ledger["mean"], *ledger["opposed_5pct"]]) * scale
    if not np.isclose(volumes[0], ledger["volume_Mm3"]):
        raise ArithmeticError("Storage units")
    times = np.flatnonzero(mask)
    return {
        "ledger": ledger,
        "start": epoch(ORIGIN + int(times[0]) * STEP),
        "end": epoch(ORIGIN + int(times[-1] + 1) * STEP),
        "hours": mask.sum() * STEP / 3600.0,
        "gap_offset_m3s": (-volumes * 1.0e6 / (missing * STEP)).tolist()
        if missing
        else None,
        "area_for_1m_km2": volumes.tolist(),
        "area_for_half_m_km2": (2 * volumes).tolist(),
        "fall_m": {
            k: {m: (volumes / v).tolist() for m, v in z.items()}
            for k, z in widths.items()
        },
    }


def run(path):
    q, mask = dashboard(path)
    active, spans = longest(mask)
    areas = {k: lines(k) for k in ("middle", "exterior")}
    envelope = (
        sh.union_all(list(areas["exterior"][0].values())).envelope.buffer(1100).envelope
    )
    water, info = polygons(envelope)
    out = {"map": info, "spans": spans}
    for k, (routes, meta) in areas.items():
        widths = {str(w): coverage(water, routes, w) for w in WIDTHS}
        out[k] = {
            "legs": meta,
            "centerline_fraction": support(water, routes),
            "widths": widths,
            "covered": storage(q, mask, int((~mask).sum()), k, widths),
            "continuous": storage(q, active, 0, k, widths),
        }
    return out


if __name__ == "__main__":
    data = run(sys.argv[1])
    output(data, sys.argv[2])
    print(
        "spans",
        data["spans"],
        data["map"]["pieces"],
        data["map"]["invalid_in_envelope"],
    )
    for k in ("middle", "exterior"):
        v = data[k]
        print(
            k,
            v["centerline_fraction"],
            sum(i["distance_m"] for i in v["legs"].values()),
            [z.get("tail_to_parent_m") for z in v["legs"].values()],
        )
        print(v["widths"])
        for span in ("covered", "continuous"):
            r = v[span]
            print(
                span,
                r["hours"],
                r["start"],
                r["end"],
                r["area_for_1m_km2"],
                r["gap_offset_m3s"],
                r["fall_m"]["250"]["mapped_km2"],
            )
