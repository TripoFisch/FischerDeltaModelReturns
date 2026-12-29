"""Operational chainages and projections. No mutation or fallback alignment."""

from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
from fdmr_plugins.river_routing.centreline import Centreline, distance_m, nearest
from fdmr_runner.publish import centreline_join
from fdmr_runner.region import load_region
from id_closure import info
from id_location import signed
from id_sources import archive, groups
from sv_routes import routes

from im_sources import REGION, SITE, point, read, save

ALSO = {"11273400": "newman"}
CASES = {s: k for k, (s, _, _) in SITE.items()} | ALSO


@lru_cache
def geometry(reach):
    return json.loads((REGION / (reach + ".json")).read_bytes())


@lru_cache
def line(reach):
    x = geometry(reach)
    return Centreline(x["coords"], x["chainage_m"])


@lru_cache
def axes():
    return routes()


@lru_cache
def length(k):
    return geometry(k).get("model_length_m", max(axes()[k][1].values()))


def anchors():
    result = {}
    missing = []
    for reach, (gs, dist, method) in axes().items():
        axis = line(reach)
        for g in gs:
            key = g.place_site
            name = reach + "/" + g.site
            if not archive().get(key):
                missing.append(name)
                continue
            pin = point(key)
            at = dist[g.site]
            position = axis.point_at(at)
            along, off = nearest(axis, *pin)
            err = distance_m(pin, position)
            row = {
                "field": key,
                "reach": reach,
                "gauge": g.site,
                "role": g.role,
                "law": method,
                "length_m": length(reach),
                "axis_first_m": axis.chainage[0],
                "axis_last_m": axis.length,
                "registered_m": at,
                "drawn_coordinate": position,
                "closest_m": along,
                "transverse_m": off,
                "along_delta_m": along - at,
                "map_error_m": err,
                "below_start": at < axis.chainage[0],
                "past_axis": at > axis.length,
                "past_route": at > length(reach),
                "over_100": err > 100,
                "over_300": err > 300,
            }
            result[name] = row
    summary = {
        "n": len(result),
        "markers": len({v["field"] for v in result.values()}),
        "unsupported": missing,
        "missing_axes": sorted(set(CASES) - {v["field"] for v in result.values()}),
    }
    for k in ("below_start", "past_axis", "past_route", "over_100", "over_300"):
        summary[k] = [name for name, v in result.items() if v[k]]
    return {"summary": summary, "records": result}


def handoffs():
    region = load_region(REGION)
    bridges = {t["id"]: t.get("mouth_bridge_m") for t in region.reaches}
    pairs = {}
    unsupported = []
    for h in region.handoffs:
        a, b = h["from"], h["to"]
        name = a + "/" + b
        if a not in axes() or b not in axes() or "node" in h:
            unsupported.append(name)
            continue
        last = max(axes()[b][1].values())
        receiver = centreline_join(REGION, a, b)
        p = line(a).coords[-1]
        q = line(b).point_at(receiver)
        left, d = nearest(line(b), *p)
        dist = distance_m(p, q)
        pairs[name] = {
            "from": a,
            "to": b,
            "outlet": p,
            "inlet": q,
            "donor_length_m": length(a),
            "end_m": line(a).length,
            "receiver_length_m": length(b),
            "receiver_last_gauge_m": last,
            "inlet_m": receiver,
            "receiver_nearest_m": left,
            "separation_m": dist,
            "minimum_m": d,
            "difference_m": receiver - left,
            "drawn_past_route_m": line(a).length - length(a),
            "past_downstream_extent": receiver > length(b),
            "explicit_bridge_limit_m": bridges.get(a),
            "over_100": dist > 100,
            "over_300": dist > 300,
            "mode": "share"
            if "share" in h
            else "explicit"
            if receiver > last
            else "within_gauged_path",
        }
    return {"records": pairs, "other_interfaces": unsupported}


@lru_cache
def mapping():
    rows = read("anchors")["records"]
    d = {}
    for r in rows.values():
        if r["field"] in CASES:
            assert r["field"] not in d
            d[r["field"]] = r
    return d


def register(key, base="registered_m"):
    section = mapping().get(key)
    if not section:
        return None
    return section["reach"], section[base]


def classification(key, r, base="registered_m"):
    rx = signed(r.v)
    if rx is None:
        return "direction_unknown", None
    station = register(key, base)
    if station is None:
        return "no_local_axis", None
    k, origin = station
    along = origin + rx
    if along < 0:
        return "above_model", None
    if along > length(k):
        return "below_model", None
    if along < line(k).chainage[0]:
        return "before_first_vertex", along
    if along > line(k).length:
        return "past_last_vertex", None
    return "interior", along


def crossings(key, r, base="registered_m"):
    rx = signed(r.v)
    if rx is None:
        return {}
    station = register(key, base)
    if station is None:
        return {}
    k, origin = station
    along = origin + rx
    geo = geometry(k)
    result = {}
    for label, codes in (
        ("gauge", axes()[k][1]),
        ("registered_junction", geo["tributary_joins_m"]),
        (
            "routed_handoff",
            {
                u["from"]: u["inlet_m"]
                for u in read("handoffs")["records"].values()
                if u["to"] == k
            },
        ),
    ):
        for name, x in codes.items():
            if name == mapping()[key]["gauge"]:
                continue
            if origin < x <= along or along <= x < origin:
                result[label + "/" + name] = x
    return result


def offsets(key, base="registered_m"):
    from collections import Counter
    from datetime import UTC, datetime

    classes = Counter()
    passed = Counter()
    distances = []
    cases = []
    rows = archive()[key]
    simultaneous = [v for v in groups(rows, "measurement").values() if len(v) > 1]
    for r in rows:
        label, _ = classification(key, r, base)
        classes[label] += 1
        passed.update(crossings(key, r, base).keys())
        offset = signed(r.v)
        if offset is not None:
            distances.append(offset)
    for group in sorted(simultaneous, key=lambda g: g[0].t):
        offsets = [signed(v.v) for v in group]
        cases.append(
            {
                "day": datetime.fromtimestamp(group[0].t, UTC).date().isoformat(),
                "n": len(group),
                "offset_m": offsets,
                "negative": sum(v.m.flow < 0 for v in group),
                "forward": sum(v.m.flow > 0 for v in group),
                "distinct_positions": len({s for s in offsets if s is not None}),
                "over_5_and_unresolved": sum(unexplained(v) for v in group),
            }
        )
    d = sorted(distances, key=abs)
    return {
        "n": len(rows),
        "visits": len(groups(rows, "visit")),
        "classes": classes,
        "crossed": passed,
        "signed": len(d),
        "min_signed_m": min(d),
        "max_signed_m": max(d),
        "p50_abs_m": float(np.median(abs(np.asarray(d)))),
        "largest_abs_signed_m": d[-1],
        "next_abs_signed_m": d[-2],
        "distinct": len(set(d)),
        "multi": cases,
        "over_5_and_unresolved": sum(unexplained(v) for v in rows),
    }


def unexplained(r):
    result = info(r)
    return result.get("signed_error", 0.0) > 0.05 and not result["roundable"]


def run():
    from im_lock import selected

    selected()
    save("anchors", anchors())
    save("handoffs", handoffs())
    save(
        "offsets",
        {
            key: {base: offsets(key, base) for base in ("registered_m", "closest_m")}
            for key in CASES
        },
    )


if __name__ == "__main__":
    run()
