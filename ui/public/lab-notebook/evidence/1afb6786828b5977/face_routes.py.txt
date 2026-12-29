"""Separate face-midpoint discharge accounting from a parcel's nearest return."""

import itertools
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh

import region_inputs as geo
from read_gate_plot import lock, read, write

TINY = 1.0e-9
TIE = 1.0e-6


def envelope(a, b, centres):
    """Exact point-nearest ownership over edge a+t(b-a), with ties by index."""
    d = b - a
    base = a - centres
    c = np.einsum("ij,ij->i", base, base)
    m = 2.0 * (base @ d)
    intervals = []
    for i in range(len(c)):
        # i owns t where (m_i-m_j) t <= c_j-c_i for all j.
        jump = m[i] - m
        end = c - c[i]
        same = jump == 0.0
        if (same & ((end < 0.0) | ((end == 0.0) & (np.arange(len(c)) < i)))).any():
            continue
        greater = jump > 0.0
        lo = max(0.0, (end[jump < 0.0] / jump[jump < 0.0]).max(initial=0.0))
        hi = min(1.0, (end[greater] / jump[greater]).min(initial=1.0))
        if hi > lo + 1.0e-12:
            intervals.append((float(lo), float(hi), i))
    intervals.sort()
    assert abs(sum(v - u for u, v, _ in intervals) - 1.0) < TINY
    # Independent dense assignment checks, including identical centres.
    t = (np.arange(513) + 0.5) / 513
    x = (a + t[:, None] * d)[:, None, :] - centres
    dist = (x * x).sum(2)
    nearest = dist.argmin(1)
    for lo, hi, i in intervals:
        active = (t > lo + TINY) & (t < hi - TINY)
        if active.any():
            assert (nearest[active] == i).all()
    return intervals


def discrete(a, b, centres, contacts, divide):
    """Projected distinct contacts split an edge. Coincidences remain unresolved."""
    d = b - a
    L = np.linalg.norm(d)
    if not divide or len(contacts) < 2:
        if len(contacts) == 1:
            owner = contacts[0]
        else:
            options = contacts or list(range(len(centres)))
            owner = min(
                options, key=lambda k: (np.linalg.norm(centres[k] - (a + b) / 2), k)
            )
        return [(0.0, 1.0, owner)]
    pos = sorted(
        (np.clip((centres[i] - a) @ d / (L * L), 0.0, 1.0), i) for i in contacts
    )
    kept = []
    for value, i in pos:
        if not kept or (value - kept[-1][0]) * L > TIE:
            kept.append((value, i))
    steps = (
        [0.0]
        + [float((r + s) / 2) for (r, _), (s, _) in itertools.pairwise(kept)]
        + [1.0]
    )
    return [(steps[j], steps[j + 1], k) for j, (_, k) in enumerate(kept)]


def check():
    a = np.array([0.0, 0.0])
    b = np.array([3.0, 0.0])
    centres = np.array([[0.5, 0.0], [1.5, 0.0], [2.5, 0.0]])
    expected = [(0.0, 1.0 / 3, 0), (1.0 / 3, 2.0 / 3, 1), (2.0 / 3, 1.0, 2)]
    np.testing.assert_allclose(
        envelope(a, b, centres), expected, atol=1.0e-12, rtol=0.0
    )
    np.testing.assert_allclose(
        discrete(a, b, centres, [0, 1, 2], True), expected, atol=1.0e-12, rtol=0.0
    )
    degenerate = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, -2.0]])
    assert envelope(a, b, degenerate) == [(0.0, 1.0, 0)]
    assert discrete(a, b, degenerate, [0, 1], True) == [(0.0, 1.0, 0)]
    near = np.array([[0.0, 1.0], [2.0, 0.0], [3.0, -0.10]])
    f = envelope(a, b, near)
    r = envelope(b, a, near)
    np.testing.assert_allclose(
        [(1.0 - v, 1.0 - u, i) for u, v, i in f[::-1]], r, atol=1.0e-12, rtol=0.0
    )
    assert len(f) == 3
    return {
        "equal_thirds": expected,
        "near_corner": f,
        "reversed": r,
        "coincident": "first only",
    }


def boundary(case):
    grid = case["grid"]
    edges = geo.mesh.boundary_edges(grid.tri)
    ids = [tuple(sorted(e.tolist())) for e in edges]
    assert len(set(ids)) == len(ids)
    look = {e: i for i, e in enumerate(ids)}
    labelled = {
        k: [look[tuple(sorted(e))] for e in x]
        for k, x in case["serialized"]["edges"].items()
    }
    occupied = {i for k, group in labelled.items() for i in group if k != "delta"}
    configured = [look[tuple(sorted(e))] for e in case["base"]["delta"]]
    assert not occupied.intersection(labelled["delta"])
    p = case["points"]
    spans = p[edges]
    xy = np.column_stack((grid.x, grid.y))
    arb = sh.STRtree(sh.linestrings(spans))
    return {
        "ends": xy[edges],
        "utm": spans,
        "edges": ids,
        "tree": arb,
        "locked": occupied,
        "control": labelled["delta"],
        "initial": configured,
    }


def nearest_face(state, pos):
    point = sh.Point(*pos)
    found = state["tree"].query(point, predicate="dwithin", distance=0.001)
    match = [int(k) for k in found if k not in state["locked"]]
    if len(match) != 1:
        return None, None
    k = match[0]
    a, b = state["utm"][k]
    t = float(np.clip((pos - a) @ (b - a) / ((b - a) @ (b - a)), 0.0, 1.0))
    u, v = state["ends"][k]
    return k, u + (v - u) * t


def claims(trace, case, state, model):
    channels = {v["index"]: int(k) for k, v in trace["channels"].items()}
    cuts = []
    for k, row in trace["channels"].items():
        length = row["length_m"]
        previous = [
            (i, s) for i, s in enumerate(case["cuts"]) if s["element"] == row["index"]
        ]
        links = {}
        for i, s in previous:
            options = [
                (abs(a["chain_m"] - length * s["at"]), j)
                for j, a in enumerate(row["exact"])
                if (a["after"] == "bay") == (s["inside"] == "down")
            ]
            if options:
                _, j = min(options)
                links[row["exact"][j]["chain_m"]] = i
        requested = []
        if model in ("base", "precise"):
            for path in row["exact"]:
                if path["chain_m"] in links:
                    requested.append(path)
        else:
            requested = row[model]
        for change in requested:
            old = links.get(change["chain_m"])
            pos = np.asarray(change["utm_m"])
            edge, center = nearest_face(state, pos)
            # An ambiguous face stays unsupported, even when another
            # configured edge is close to the branch in Euclidean distance.
            if center is None:
                j = state["tree"].nearest(sh.Point(pos))
                center = state["ends"][j].mean(0)
            if model == "base":
                center = np.array([case["cuts"][old][k] for k in ("x", "y")])
            candidates = [
                np.linalg.norm(np.asarray(item["utm_m"]) - pos)
                for item in trace["dwr"].get(k, {}).get("exact", [])
                if item["after"] == change["after"]
            ]
            cuts.append(
                {
                    "old": old,
                    "id": int(k),
                    "chain": change["chain_m"],
                    "after": change["after"],
                    "boundary": edge,
                    "centre": center.tolist(),
                    "nearest_native_m": min(candidates, default=None),
                }
            )
    if model in ("base", "precise"):
        assert {s["old"] for s in cuts} == set(range(len(case["cuts"])))
        cuts.sort(key=lambda u: u["old"])
        assert all(
            s["id"] == channels[c["element"]]
            for s, c in zip(cuts, case["cuts"], strict=True)
        )
    return cuts


def closure(W):
    # Each independent interface starts once in either direction. One
    # fraction of an edge is one port even if several ports share a face.
    E = np.array(W, dtype=float)
    assert min(E.ravel()) >= 0.0
    used = np.flatnonzero(E.sum(1) > 0.0)
    matrix = E[used, :]
    allocation = matrix / matrix.sum(axis=1, keepdims=True)
    check = allocation.sum(1)
    signed = np.stack((check - 1.0, 1.0 - check))
    imbalance = float(np.max(abs(signed)))
    assert imbalance < TINY
    return {
        "supported": len(used),
        "residual": imbalance,
        "tested": 2 * len(used),
        "units": "one per contact and direction",
    }


def compare(trace, case, choice):
    state = boundary(case)
    model = (
        "base"
        if choice in ("bare", "control")
        else ("precise" if choice in ("face", "split") else choice)
    )
    items = claims(trace, case, state, model)
    posts = np.array([v["centre"] for v in items])
    slots = defaultdict(list)
    for i, p in enumerate(items):
        if p["boundary"] is not None:
            slots[p["boundary"]].append(i)
    if choice == "bare":
        used = state["initial"]
    elif choice == "control":
        used = state["control"]
    else:
        used = sorted(set(state["initial"]) | set(slots))
    assert len(set(used)) == len(used) and not state["locked"].intersection(used)
    parts = []
    matrix = np.zeros((len(items), len(used)))
    returning = matrix.copy()
    face_widths = []
    for j, edge in enumerate(used):
        a, b = state["ends"][edge]
        length = np.linalg.norm(b - a)
        face_widths.append(float(length))
        routes = envelope(a, b, posts)
        claim = [] if model == "base" else slots[edge]
        hydraulic = discrete(
            a, b, posts, claim, choice not in ("face", "bare", "control")
        )
        mid = int(np.linalg.norm(posts - (a + b) / 2, axis=1).argmin())
        distance = float(np.linalg.norm(posts[mid] - (a + b) / 2))
        if choice == "control":
            assert hydraulic[0][2] == mid
        shares = 0.0
        for lo, hi, i in hydraulic:
            assert hi > lo
            matrix[i, j] += (hi - lo) * length
            for start, stop, k in routes:
                if i != k:
                    shares += max(0.0, min(hi, stop) - max(lo, start))
        for lo, hi, k in routes:
            returning[k, j] += (hi - lo) * length
        assert 0.0 <= shares <= 1.0 + TINY
        parts.append(
            {
                "edge": state["edges"][edge],
                "boundary": edge,
                "length_m": float(length),
                "nearby": slots[edge],
                "mid": mid,
                "distance_m": distance,
                "distribution": hydraulic,
                "nearest_return": routes,
                "shared_m": float(length * shares),
            }
        )
    for table in (matrix, returning):
        np.testing.assert_allclose(table.sum(0), face_widths, rtol=TINY, atol=1.0e-10)
    supported = []
    for i, v in enumerate(items):
        direct = 0.0
        if v["boundary"] in used:
            direct = float(matrix[i, used.index(v["boundary"])])
        v.update(
            receives_m=float(matrix[i].sum()),
            reentry_m=float(returning[i].sum()),
            actual_face_m=direct,
            coowners=len(slots[v["boundary"]]) if v["boundary"] is not None else 0,
        )
        if v["old"] is not None and v["receives_m"] > 0.0 and v["reentry_m"] > 0.0:
            supported.append(v["old"])

    def which(f):
        return [i for i, v in enumerate(items) if f(v)]

    return {
        "supply": closure(matrix),
        "return": closure(returning),
        "faces": parts,
        "claims": items,
        "edge_length_m": sum(face_widths),
        "misaligned_m": sum(q["shared_m"] for q in parts),
        "split_faces": sum(len(q["nearest_return"]) > 1 for q in parts),
        "old_represented": sorted(supported),
        "no_return": which(lambda v: v["reentry_m"] == 0.0),
        "no_supply": which(lambda v: v["receives_m"] == 0.0),
        "not_on_correct_face": which(lambda v: v["actual_face_m"] == 0.0),
        "unsupported_new": which(
            lambda v: (
                v["old"] is None
                and (
                    v["nearest_native_m"] is None
                    or v["nearest_native_m"] > 60.0
                    or v["actual_face_m"] == 0.0
                )
            )
        ),
        "max_mid_m": max(v["distance_m"] for v in parts),
    }


def main():
    assert not Path("face_stats.json").exists()
    token = lock("edge")
    checks = check()
    net = geo.network()[0]
    runs = read("intervals")
    assert runs["lock"] == lock("intervals")
    result = {"lock": token, "tests": checks, "cases": {}}
    for name in geo.CASES:
        case = geo.joint(name, net)
        trace = runs["cases"][name]
        comparison = {}
        for tag in ("bare", "control", "face", "split", "exact", "guarded"):
            answer = compare(trace, case, tag)
            comparison[tag] = answer
            print(
                name,
                tag,
                len(answer["claims"]),
                [
                    len(answer[k])
                    for k in (
                        "no_supply",
                        "no_return",
                        "not_on_correct_face",
                        "unsupported_new",
                    )
                ],
                answer["split_faces"],
                round(answer["misaligned_m"], 2),
                len(answer["old_represented"]),
                flush=True,
            )
        result["cases"][name] = comparison
    write("face_stats", result)


if __name__ == "__main__":
    main()
