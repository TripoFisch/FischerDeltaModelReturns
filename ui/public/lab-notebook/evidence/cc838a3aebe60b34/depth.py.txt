"""A depth-aware local polynomial for the model boundary flux discrepancy.

The divergence-free part is the curl of an edge bubble. A separate affine
field carries precisely the difference between the prescribed section
discharge and the integral of the original depth times velocity.
"""

import numpy as np

from mouth_grid import MESHES, freeze, read, save
from normal import model
from pin import contacts, samples, speed
from stream import EDGES, geometry

KINDS = ("transport", "velocity", "balanced")
VERTICES = np.eye(3)
EDGE_TEST = np.vstack([np.linspace(VERTICES[a], VERTICES[b], 11) for a, b in EDGES])
INSIDE = (
    np.array(
        [[i, j, 20 - i - j] for i in range(1, 20) for j in range(1, 20 - i)], float
    )
    / 20.0
)


def coeff(normal, h, field, edge, kind):
    """Coefficients (A,B,mean) of the correction on one aperture."""
    assert kind in KINDS
    a, b = EDGES[edge]
    h0 = h[a]
    dh = h[b] - h0
    u0 = field[:, a] @ normal
    du = (field[:, b] - field[:, a]) @ normal
    umean = u0 + 0.5 * du
    slope = umean * dh if kind == "velocity" else 0.0
    target = umean * (h0 + 0.5 * dh) - 0.5 * slope
    c0 = target - u0 * h0
    c1 = slope - (u0 * dh + du * h0)
    c2 = -du * dh
    mean = c0 + 0.5 * c1 + c2 / 3.0
    return np.column_stack(
        (c0 - mean, -c2 / 3.0, mean if kind != "balanced" else mean * 0.0)
    )


def terms(xy, g, unit, edge, w):
    a, b = EDGES[edge]
    opposite = 3 - a - b
    sa = w[:, a, None]
    sb = w[:, b, None]
    scale = g[b] @ unit
    height = (xy[a] - xy[opposite]) @ unit
    assert height > 0.0 and abs(scale) > 0.0
    ca = (sa * g[b] + sb * g[a]) / scale
    cb = (2 * sa * sb * g[b] + sb * sb * g[a]) / scale
    radial = (sa * (xy[a] - xy[opposite]) + sb * (xy[b] - xy[opposite])) / height
    return np.stack((ca, cb, radial))


def evaluate(xy, h, u, sites, kind, w, single):
    normals, width, gradient = geometry(xy)
    depth = w @ h
    assert np.min(depth) > 0
    before = np.einsum("nk,tkj->tnj", w, u)
    change = np.zeros_like(before)
    ledger = np.zeros(len(u))
    params = {}
    for edge in sites:
        c = coeff(normals[edge], h, u, edge, kind)
        if single:
            c = c.astype(np.float32).astype(float)
        basis = terms(xy, gradient, normals[edge], edge, w)
        change += np.einsum("tj,jki->tki", c, basis)
        ledger += c[:, 2] * width[edge]
        params[edge] = c
    new = before + change / depth[None, :, None]
    if single:
        new = new.astype(np.float32).astype(float)
    return before, new, ledger, params


def cell(xy, h, u, sites, q, kind, single):
    normals, width, _ = geometry(xy)
    locations = np.asarray([p["mesh"]["weights"] for p in sites.values()])
    w = np.vstack((EDGE_TEST, locations, INSIDE))
    start, new, ledger, _ = evaluate(xy, h, u, sites, kind, w, single)
    wt = np.array([1.0, 4.0, 1.0]) / 6.0
    jump = np.zeros(len(u))
    net = np.zeros(len(u))
    lateral_miss = np.zeros(len(u))
    flow_error = 0.0
    missed = 0
    details = {}
    for edge in range(3):
        side = slice(11 * edge, 11 * (edge + 1))
        n = normals[edge]
        depth = w[side] @ h
        previous = start[:, side] @ n
        now = new[:, side] @ n
        increase = (now - previous) * depth
        # Simpson is exact for the degree-two transport profile on each edge.
        physical = (now * depth)[:, [0, 5, 10]] @ wt * width[edge]
        delta = increase[:, [0, 5, 10]] @ wt * width[edge]
        net += delta
        if edge not in sites:
            jump = np.maximum(jump, np.max(abs(increase), axis=1))
            lateral_miss = np.maximum(lateral_miss, abs(delta))
            continue
        site = sites[edge]
        target = -q[:, site["index"]]
        needed = abs(target) > 1.0e-6
        sign = np.sign(target)
        sampled = new[:, len(EDGE_TEST) + list(sites).index(edge)] @ n
        face = np.min(now * sign[:, None], axis=1)
        off = np.maximum(
            abs(physical - target), abs(now[:, 5] * depth[5] * width[edge] - target)
        )
        tol = 0.0001 + 1.0e-5 * abs(target)
        details[edge] = {
            "count": int(needed.sum()),
            "wrong_launch": int(np.sum((sign * sampled <= 0) & needed)),
            "wrong_profile": int(np.sum((face <= 0) & needed)),
            "flux_miss": int(np.sum(off > tol)),
            "worst_m3s": float(np.max(off)),
        }
        flow_error = max(flow_error, float(np.max(off)))
        missed += int(np.sum(off > tol))
    audit = {
        "terms": details,
        "max_peak": speed(new),
        "max_change": speed(new - start),
        "mean_change": float(np.linalg.norm(new - start, axis=2).mean()),
        "max_target_error_m3s": flow_error,
        "flux_failures": missed,
        "adjacent_transport_error_m2s": float(max(jump)),
        "adjacent_integral_error_m3s": float(max(lateral_miss)),
        "max_closure_error_m3s": float(max(abs(net - ledger))),
        "attributable_m3s": float(max(abs(ledger))),
    }
    return audit


def synthetic():
    xy = np.array([[0.0, 0.0], [8.0, 0.0], [4.0, 3.0]])
    case = {
        "constant": np.array([[[0.0, 1.0], [0.0, 1.0], [0.0, 1.0]]]),
        "skew": np.array([[[0.0, 4.0], [0.0, -2.0], [0.1, 1.0]]]),
    }
    result = {}
    f = {0: {"index": 0, "mesh": {"weights": [0.5, 0.4, 0.1]}}}
    for tag, h in (("flat", np.full(3, 2.0)), ("slope", np.array([1.0, 3.0, 4.0]))):
        for name, u in case.items():
            for kind in KINDS:
                r = cell(xy, h, u, f, np.array([[16.0]]), kind, False)
                assert r["max_closure_error_m3s"] < 1.0e-9
                assert r["adjacent_integral_error_m3s"] < 1.0e-9
                expected = 8.0 if tag == "slope" and name == "skew" else 0.0
                assert (
                    abs(
                        r["attributable_m3s"]
                        - (0.0 if kind == "balanced" else expected)
                    )
                    < 1.0e-9
                )
                assert (
                    abs(
                        r["max_target_error_m3s"]
                        - (expected if kind == "balanced" else 0.0)
                    )
                    < 1.0e-9
                )
                result[f"{tag}-{name}-{kind}"] = r
    return result


def tagged(z, meta):
    inds = {}
    for site in contacts(meta).values():
        face = site["mesh"]
        tri = z.tri[face["cell"]]
        (edge,) = np.flatnonzero(np.isin(tri[EDGES], face["nodes"]).all(1))
        inds.setdefault(face["cell"], {})[int(edge)] = site
    return inds


def evaluate_mesh(z, meta, u, q, kind, single):
    xy = np.column_stack((z.x, z.y))
    rows = {}
    details = {}
    for tid, sites in tagged(z, meta).items():
        tri = z.tri[tid]
        r = cell(xy[tri], z.depth[tri], u[:, tri], sites, q, kind, single)
        rows[str(tid)] = r
        for edge, item in r.pop("terms").items():
            details[str(sites[edge]["index"])] = item
    peaks = {k: max(row[k] for row in rows.values()) for k in next(iter(rows.values()))}
    score = {
        k: sum(c[k] for c in details.values())
        for k in ("count", "wrong_launch", "wrong_profile", "flux_miss")
    }
    score.update(
        peaks=peaks,
        contacts=details,
        max_speed_ratio=max(1.0, peaks["max_peak"] / speed(u)),
        average_change=float(np.mean([r["mean_change"] for r in rows.values()])),
    )
    bound = 1.0e-4 if single else 1.0e-8
    score["passes"] = bool(
        not score["wrong_launch"]
        and not score["wrong_profile"]
        and not score["flux_miss"]
        and score["max_speed_ratio"] <= 1.1
        and peaks["max_closure_error_m3s"] < bound
        and peaks["adjacent_integral_error_m3s"] < bound
        and peaks["adjacent_transport_error_m2s"] < bound
    )
    return score


def main():
    key = freeze("depth")
    source = read("normal")
    inventory = read("interfaces")
    report = {
        "identity": key,
        "interior": len(INSIDE),
        "synthetic": synthetic(),
        "meshes": {},
    }
    for name in MESHES:
        meta = inventory["meshes"][name]
        z = model(meta, name)
        u, q = samples(z, name, source)
        results = report["meshes"][name] = {}
        for kind in KINDS:
            x = results[kind] = {}
            for single, label in ((False, "exact"), (True, "single")):
                c = evaluate_mesh(z, meta, u, q, kind, single)
                x[label] = c
                print(
                    name,
                    kind,
                    label,
                    c["passes"],
                    c["wrong_launch"],
                    c["wrong_profile"],
                    c["flux_miss"],
                    round(c["max_speed_ratio"], 3),
                    round(c["average_change"], 4),
                    flush=True,
                )
    qualified = [
        k
        for k in KINDS
        if all(
            s[k][v]["passes"]
            for s in report["meshes"].values()
            for v in ("exact", "single")
        )
    ]
    score = {
        k: float(
            np.mean(
                [w[k]["exact"]["average_change"] for w in report["meshes"].values()]
            )
        )
        for k in qualified
    }
    report.update(
        eligible=qualified,
        selected=min(qualified, key=score.__getitem__) if qualified else None,
        mean=score,
    )
    save("depth", report)


if __name__ == "__main__":
    main()
