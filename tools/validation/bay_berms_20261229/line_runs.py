"""Walk each physical polyline, preserving even a second or third mesh entry."""

import itertools
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.ops import substring

import region_inputs as geo

DISTANCE = 60.0
TOL = 1.0e-6
EMPTY = sh.LineString()


def index(surface, edges=None):
    pieces = sh.get_parts(surface)
    if edges is None:
        segments = []
        for piece in pieces:
            for ring in [piece.exterior, *piece.interiors]:
                q = np.asarray(ring.coords)
                segments.extend(itertools.pairwise(q))
        edges = np.asarray(segments)
    lines = sh.linestrings(edges)
    return sh.STRtree(lines)


def as_intervals(total, who):
    if who == "delta":
        return [(0.0, total, False)]
    if who == "bay":
        return [(0.0, total, True)]
    p = who["at"] * total
    upstream = who["inside"] == "up"
    return [(0.0, p, upstream), (p, total, not upstream)]


def simplify(runs):
    result = []
    for a, b, v in runs:
        if b - a <= TOL:
            continue
        assert b > a
        if result:
            i, j, state = result[-1]
            assert abs(j - a) < TOL * 2
            if v == state:
                result[-1] = (i, b, v)
                continue
        result.append((a, b, v))
    return result


def split(line, polygon, tree):
    # Chainage from each original segment avoids projecting two traversals
    # of the same point to a single first visit.
    xy = np.asarray(line.coords)
    length = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    stations = np.r_[0.0, np.cumsum(length)]
    total = float(stations[-1])
    assert total > TOL and abs(total - line.length) < max(0.001, 1.0e-6 * total)
    key = np.flatnonzero(length > TOL)
    parts = sh.linestrings(np.stack([xy[key], xy[key + 1]], axis=1))
    hit, edge = tree.query(parts, predicate="intersects")
    contacts = []
    for m, j in zip(hit, edge, strict=True):
        segment = parts[m]
        crossing = segment.intersection(tree.geometries[j])
        for p in sh.get_coordinates(crossing):
            contacts.append(float(stations[key[m]] + segment.project(sh.Point(p))))
    cuts = [0.0]
    for s in sorted(contacts):
        if s > cuts[-1] + TOL and s < total - TOL:
            cuts.append(s)
    cuts.append(total)
    loc = sh.line_interpolate_point(
        line, 0.5 * (np.array(cuts[1:]) + np.array(cuts[:-1]))
    )
    states = sh.covers(polygon, loc)
    runs = simplify(
        [(a, b, bool(v)) for a, b, v in zip(cuts[:-1], cuts[1:], states, strict=True)]
    )
    check(sum(b - a for a, b, _ in runs), total)
    return runs


def check(value, reference):
    err = abs(value - reference)
    assert err <= max(0.001, 1.0e-6 * reference), (value, reference)
    return err


def trial(line, runs, wet):
    kept = []
    for i, (a, b, z) in enumerate(runs):
        if i > 0 and i < len(runs) - 1:
            section = substring(line, a, b)
            if b - a < DISTANCE or section.intersection(wet).length <= TOL:
                z = not z
        kept.append((a, b, z))
    return simplify(kept)


def contacts(line, runs):
    return [
        {
            "chain_m": a,
            "after": "bay" if state else "delta",
            "utm_m": list(line.interpolate(a).coords[0]),
        }
        for a, _, state in runs[1:]
    ]


def difference(line, actual, proposal, water):
    lengths = {"missing": 0.0, "overlap": 0.0, "correct_bay": 0.0, "correct_delta": 0.0}
    traces = {"missing": [], "overlap": []}
    for a, b, wet in actual:
        for lo, hi, owns in proposal:
            start = max(a, lo)
            stop = min(b, hi)
            if stop - start <= 0.0:
                continue
            k = (
                ("correct_bay" if wet else "correct_delta")
                if wet == owns
                else ("overlap" if wet else "missing")
            )
            lengths[k] += stop - start
            if wet != owns and stop - start > TOL:
                segment = substring(line, start, stop)
                clipped = segment.intersection(water)
                if clipped.length > TOL:
                    traces[k].append(clipped)
    lengths["partition_error"] = check(sum(lengths.values()), line.length)
    fields = {k: sh.GeometryCollection(v) for k, v in traces.items()}
    for k, t in fields.items():
        assert t.length <= lengths[k] + 0.001
        lengths[k + "_wet"] = t.length
    return lengths, fields


def test():
    outline = sh.box(1, 0, 3, 2)
    paired = sh.MultiPolygon([outline, sh.box(5, 0, 7, 2)])
    tests = [
        ("once", outline, [(0, 1), (2, 1)], [False, True]),
        ("twice", outline, [(0, 1), (4, 1)], [False, True, False]),
        ("outside", paired, [(2, 1), (6, 1)], [True, False, True]),
        ("reentry", paired, [(0, 1), (8, 1)], [False, True, False, True, False]),
        ("corner", outline, [(0, 1), (2, 3)], [False]),
        ("tangent", outline, [(0, 0), (4, 0)], [False, True, False]),
        ("partial", outline, [(1, 0), (2, 0)], [True]),
        (
            "repeat",
            outline,
            [(0, 1), (4, 1), (0, 1)],
            [False, True, False, True, False],
        ),
    ]
    result = {}
    for label, poly, q, expected in tests:
        tree = index(poly)
        current = sh.LineString(q)
        forward = split(current, poly, tree)
        back = split(sh.reverse(current), poly, tree)
        assert [v for _, _, v in forward] == expected
        assert [v for _, _, v in back] == expected[::-1]
        swap = sh.box(-1, -1, 10, 5)
        a, _ = difference(current, forward, forward, swap)
        assert a["missing"] == a["overlap"] == 0.0
        np.testing.assert_allclose(
            [b - a for a, b, _ in forward],
            [b - a for a, b, _ in back][::-1],
            atol=0.001,
            rtol=0.0,
        )
        result[label] = len(forward)
    return result


def examine(line, owner, polygon, tree, wet):
    exact = split(line, polygon, tree)
    regular = trial(line, exact, wet)
    base = as_intervals(line.length, owner)
    item = {
        "length_m": line.length,
        "simple": bool(line.is_simple),
        "exact": contacts(line, exact),
        "guarded": contacts(line, regular),
        "first_bay": exact[0][2],
        "inside_m": sum(b - a for a, b, v in exact if v),
    }
    pieces = {}
    for name, runs in [("current", base), ("guard", regular), ("all", exact)]:
        item[name], pieces[name] = difference(line, exact, runs, wet)
    if item["simple"] and len(exact) > 1:
        independent = line.intersection(polygon).length
        item["independent_error_m"] = check(independent, item["inside_m"])
    return item, pieces


def row(geo_case, net, raw, verified, water):
    grid = geo_case["grid"]
    surface = geo_case["full"]
    vertices = geo_case["points"]
    boundary = geo.mesh.boundary_edges(grid.tri)
    tree = index(surface, vertices[boundary])
    base = geo.owners(geo_case["spec"], len(net["elements"]))
    ledger = {}
    summary = {k: defaultdict(float) for k in ("current", "guard", "all")}
    largest = 0.0
    detached = []
    dwr = {}
    for j, (source, vertices) in enumerate(
        zip(net["elements"], net["lines"], strict=True)
    ):
        channel = source["id"]
        labelled = geo.tx(sh.LineString(vertices))
        result, pieces = examine(labelled, base[j], surface, tree, water)
        if channel in raw:
            checked, other = examine(raw[channel], base[j], surface, tree, water)
            dwr[str(channel)] = checked
            for kind in ("current", "guard"):
                for key in ("missing", "overlap"):
                    near = other[kind][key].buffer(DISTANCE)
                    metres = pieces[kind][key].intersection(near).length
                    result[kind][key + "_near_dwr"] = metres
        else:
            detached.append(channel)
        for k, values in summary.items():
            for name, v in result[k].items():
                if name == "partition_error":
                    largest = max(largest, v)
                elif name.endswith("_near_dwr"):
                    if channel in verified:
                        values[name] += v
                else:
                    values[name] += v
        if (
            base[j] != "delta"
            or result["inside_m"] > 0.0
            or dwr.get(str(channel), {}).get("inside_m", 0.0) > 0.0
        ):
            result.update(index=j, owner=base[j], verified=channel in verified)
            ledger[str(channel)] = result
    assert len(dwr) + len(detached) == len(net["lines"])
    return {
        "channels": ledger,
        "dwr": {k: dwr[k] for k in ledger if k in dwr},
        "total": summary,
        "count": len(base),
        "omitted_all_delta": len(base) - len(ledger),
        "dwr_unrepresented": detached,
        "max_error_m": largest,
    }


def main():
    assert not Path("intervals.json").exists()
    lock = geo.lock("intervals")
    earlier = geo.read("ownership")
    assert earlier["lock"] == geo.lock("map") and earlier["bounds_lock"] == geo.lock(
        "bounds"
    )
    checks = test()
    net, raw, identity, verified = geo.network()
    assert identity == earlier["verification"]
    water = geo.bank()
    report = {
        "tests": checks,
        "lock": lock,
        "units": "metres, measured along each archived channel line",
        "cases": {},
    }
    for name in geo.CASES:
        case = geo.joint(name, net)
        assert case["spec"] == earlier["cases"][name]["allocated"]
        result = row(case, net, raw, verified, water)
        report["cases"][name] = result
        print(
            name,
            len(result["channels"]),
            result["total"]["current"],
            result["total"]["guard"],
            flush=True,
        )
    eligible = {}
    for k in map(str, sorted(verified)):
        cases = [r["channels"].get(k) for r in report["cases"].values()]
        for field in ("missing_near_dwr", "overlap_near_dwr"):
            measured = [s["current"].get(field, 0.0) if s else 0.0 for s in cases]
            if sum(x > DISTANCE for x in measured) >= 2:
                eligible.setdefault(k, {})[field] = dict(
                    zip(geo.CASES, measured, strict=True)
                )
    report["broad_support"] = eligible
    geo.write("intervals", report)
    print("supported", list(eligible))


if __name__ == "__main__":
    main()
