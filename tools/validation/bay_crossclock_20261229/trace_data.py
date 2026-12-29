"""Build a private polynomial archive from immutable endpoint solutions."""

import numpy as np

from crossing_input import (
    SCENARIOS,
    ST,
    corrected,
    digest,
    inner_control,
    launch,
    launch_record,
    save,
)
from local_lift import INT, E, Lift, N, nodes

FRACTIONS = (0.25, 0.5, 0.75)


def row(t):
    which = [j for j, q in enumerate(t.hash) if q]
    if not which:
        return None
    assert len(which) == 1
    return which[0]


def axes(t, j):
    site = t.hash[j]
    n = t.normals[j]
    assert np.linalg.norm(n - site["mesh"]["normal"]) < 1.0e-8
    old = site["mesh"]["setback"]
    x = np.array(site["point"]) + old * n
    a, b = E[j]
    delta = t.xy[b] - t.xy[a]
    frac = (x - t.xy[a]) @ delta / (delta @ delta)
    assert 0.0 < frac < 1.0
    w = (1 - frac) * INT[a] + frac * INT[b]
    assert np.linalg.norm(w @ t.xy - x) < 1.0e-7
    return w, old


def setback(t, j):
    q = t.hash[j]
    i = q["index"]
    w, old = axes(t, j)
    n = t.normals[j]
    depth = t.h[:, E[j]].mean(axis=1)
    signed = -t.f.targets[:, i]
    speed = signed / (depth * t.width[j])
    trial = np.clip(7.5 * abs(speed), 0.001, old)
    d = trial.copy()
    slope = t.grad @ n
    for _ in range(21):
        line = (
            w[None, None, :]
            - d[:, None, None] * launch.P[None, :, None] * slope[None, None, :]
        )
        v = t.sample(line) @ n
        c = v @ launch.T
        score = np.min(c * np.sign(speed[:, None]), axis=1) - 0.5 * abs(v[:, 0])
        if score.min() >= 0:
            break
        d[score < 0] *= 0.5
    assert d.min() >= 1.0e-6 and score.min() >= 0
    return w, trial, d


def aperture(t, j):
    a, b = E[j]
    if t.vertices[a] > t.vertices[b]:
        a, b = b, a
    q = t.hash[j]
    index = q["index"]
    edge = np.stack([INT[a], INT[b]])
    n = t.normals[j]
    projected = t.sample(edge) @ n
    assert np.max(abs(np.diff(projected, axis=1))) < 1.0e-10
    avg = t.h[:, [a, b]].mean(axis=1)
    velocity = projected.mean(axis=1)
    h = t.h[:, a]
    # Linear variation along the edge has opposite endpoint residuals.
    # Evaluate correction along the canonical small-node to large-node order.
    product = np.diff(velocity) * (h[:-1] * avg[1:] - h[1:] * avg[:-1])
    return index - 25, avg, velocity, product


def fields(name):
    f = corrected(name)
    triangles = {int(i): inner_control.Interior(f, i, "joint") for i in f.incident}
    assert all(t.usable.all() for t in triangles.values())
    vertex, note = nodes(f, True)
    lifts = {i: Lift(t, vertex) for i, t in triangles.items()}
    record = {
        "nodes": note,
        "incident": len(lifts),
        "max_condition": max(l.condition for l in lifts.values()),
        "max_linear_residual": max(l.error for l in lifts.values()),
        "max_internal_jump": max(l.internal_jump() for l in lifts.values()),
        "divergence_per_unit": {
            k: max(l.divergence(k) for l in lifts.values())
            for k in ("quadratic", "continuous", "macro")
        },
    }
    payload = {"rows": f.rows, "seconds": f.z.t[f.rows].astype(float)}
    openings = {}
    shortening = 0
    for i in sorted(f.cells):
        t = triangles[i]
        j = row(t)
        s, avg, velocity, product = aperture(t, j)
        assert s not in openings
        openings[s] = (i, j, avg, velocity, product)
        lift = lifts[i]
        axis, original, new = setback(t, j)
        shortening += int((new < original).sum())
        # If no other aperture shares the cell, a single cubic correction
        # scaled by the signed edge error suffices for that trajectory.
        assert abs(lift.coef[:, :, np.arange(N) != s]).max() < 1.0e-9
        topology = {
            "xy": t.xy,
            "width": t.width[j],
            "grad": t.grad,
            "normal": t.normals[j],
            "e": E[j],
            "j": j,
            "linear": t.u + t.linear,
            "two": t.two,
            "four": t.four,
            "six": t.six,
            "bubbles": t.extra,
            "neighbour": t.vertices,
            "axis": axis,
            "raw_d": original,
            "cert_d": new,
            "level": t.h,
            "target": -t.f.targets[:, s + 25],
            "cubic": lift.coef[:, :, s],
            "local": lift.local,
            "product": product,
            "U": velocity,
            "H": avg,
        }
        payload.update({f"j{s}_" + k: v for k, v in topology.items()})
    assert sorted(openings) == list(range(N))
    assert shortening == launch_record[name]["certificate"]["shortened"]
    record["shortened"] = shortening
    record["dt_s"] = np.unique(np.diff(payload["seconds"])).tolist()
    record["n_frames"] = f.size
    record["points"] = {
        str(s + 25): {
            "cell": int(i),
            "edge": int(j),
            "min_depth_m": float(v.min()),
            "max_depth_m": float(v.max()),
        }
        for s, (i, j, v, u, p) in openings.items()
    }
    return payload, lifts, openings, record


def main():
    result = {}
    for name in SCENARIOS:
        q, lifts, opening, record = fields(name)
        path = ST / "lab" / (name + "-current.npz")
        with path.open("xb") as out:
            np.savez_compressed(out, **q)
        record["archive"] = {
            "name": path.name,
            "sha256": digest(path),
            "bytes": path.stat().st_size,
        }
        print(
            name,
            record["nodes"],
            record["max_internal_jump"],
            record["divergence_per_unit"],
            flush=True,
        )
        result[name] = record
        del q, lifts, opening, record
    save("currents", {"records": result})


if __name__ == "__main__":
    main()
