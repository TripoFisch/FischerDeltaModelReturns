"""Numerical launch along a mapped axis with a polynomial direction certificate."""

from math import comb

import numpy as np

from inner_control import Interior
from turn_control import solve
from velocities import GAUSS, E, Field, W
from wave_fields import load, lock, read, save

P = np.linspace(0.0, 1.0, 7)
Q = np.unique(np.r_[np.linspace(0.0, 1.0, 65), 0.5 * (P[1:] + P[:-1])])


def bernstein(x):
    return np.stack(
        [comb(6, j) * x**j * (1.0 - x) ** (6 - j) for j in range(7)], axis=1
    )


T = np.linalg.inv(bernstein(P)).T


def evaluate(t, j, ratio, method):
    f = t.f
    normal = t.normals[j]
    a, b = E[j]
    site = t.hash[j]
    i = site["index"]
    q = -f.targets[:, i]
    old = site["mesh"]["setback"]
    axis = np.array(site["point"]) + old * normal
    start = axis if ratio is None else t.xy[a] * (1 - ratio) + t.xy[b] * ratio
    depth = t.h[:, [a, b]].mean(axis=1)
    speed = q / (depth * t.width[j])
    trial = np.clip(7.5 * abs(speed), 0.001, old)
    d = trial.copy()
    if method == "fixed":
        d[:] = old
    if method == "micro":
        d = np.clip(7.5 * abs(speed), 1.0e-6, old)
    steps = 20 if method == "certificate" else 0
    edge = np.linalg.solve(np.vstack((t.xy.T, np.ones(3))), np.r_[start, 1.0])
    assert abs(edge[3 - a - b]) < 1.0e-8
    slope = t.grad @ normal

    def value(x):
        w = (
            edge[None, None, :]
            - d[:, None, None] * x[None, :, None] * slope[None, None, :]
        )
        return t.sample(w) @ normal

    active = t.usable & (abs(q) > 1.0e-6)
    for iteration in range(steps + 1):
        v = value(P)
        c = v @ T
        allowed = np.sign(speed) * v[:, 0]
        margin = np.min(c * np.sign(speed)[:, None], axis=1) - 0.5 * allowed
        shorten = active & (margin < 0)
        if not shorten.any() or iteration == steps:
            break
        d[shorten] *= 0.5
    fine = value(Q)
    error = np.max(abs(fine - c @ bernstein(Q).T))
    assert error < 1.0e-9
    w = edge[None, :] - d[:, None] * slope
    end = start - d[:, None] * normal
    assigned = np.argmin(
        np.linalg.norm(end[:, None, :] - f.z.cc[None, :, :], axis=2), axis=1
    )
    assert abs(w @ t.xy - end).max() < 1.0e-8
    mis = assigned != i
    outside = w.min(axis=1) <= 1.0e-10
    wrong = active & (q * v[:, -1] <= 0.0)
    interrupted = active & ((q[:, None] * fine).min(axis=1) <= 0)
    blocked = active & (outside | mis)
    lacks = active & ((allowed <= 0.0) | (margin < 0.0))
    ok = not (blocked | wrong).any() and np.all(active)
    if steps:
        ok = (
            ok
            and not lacks.any()
            and not interrupted.any()
            and float(d.min()) >= 1.0e-6
        )
    failures = [
        {
            "row": int(f.rows[n]),
            "q_m3s": float(-q[n]),
            "d_m": float(d[n]),
            "face_ms": float(v[n, 0]),
            "local_ms": float(v[n, -1]),
            "target_ms": float(speed[n]),
        }
        for n in np.flatnonzero(wrong)
    ]
    return {
        "valid": bool(ok),
        "id": i,
        "ratio": ratio,
        "axis_m": float(np.linalg.norm(start - axis)),
        "count": len(q),
        "inactive": int((~active).sum()),
        "wrong": int(wrong.sum()),
        "outside": int(outside.sum()),
        "displaced": int(mis.sum()),
        "interrupted": int(interrupted.sum()),
        "uncertain": int(lacks.sum()),
        "shortened": int((d < trial).sum()),
        "min_m": float(d.min()),
        "below_mm": int((d < 0.001).sum()),
        "below_micron": int((d < 1.0e-6).sum()),
        "difference": float(error),
        "max_iterations": iteration,
        "failures": failures,
    }


def run(meta, name):
    f = Field(*load(meta, name))
    shift, _, _ = solve(f, ["joint"])
    f.correction = shift["joint"]
    groups = {
        k: []
        for k in ("fixed", "reference", "center", "micro", "certificate", "quadrature")
    }
    for cell in sorted(f.cells):
        t = Interior(f, cell, "joint")
        for j, site in enumerate(t.hash):
            if not site:
                continue
            for mode in ("fixed", "reference", "micro", "certificate", "center"):
                groups[mode].append(
                    evaluate(t, j, 0.5 if mode == "center" else None, mode)
                )
            a, b = E[j]
            x = 0.5 * (1.0 + GAUSS)
            weights = (
                (t.h[:, a, None] * (1.0 - x) + t.h[:, b, None] * x)
                * W
                / t.h[:, [a, b]].mean(1)[:, None]
            )
            assert abs(weights.sum(axis=1) - 1.0).max() < 1.0e-10
            for index, point in enumerate(x):
                entry = evaluate(t, j, float(point), "certificate")
                entry["fraction_range"] = [
                    float(weights[:, index].min()),
                    float(weights[:, index].max()),
                ]
                groups["quadrature"].append(entry)
    out = {}
    for mode, rows in groups.items():
        keys = (
            "count",
            "inactive",
            "wrong",
            "outside",
            "displaced",
            "interrupted",
            "uncertain",
            "shortened",
            "below_mm",
            "below_micron",
        )
        totals = {k: sum(v[k] for v in rows) for k in keys}
        totals["max_movement"] = max(v["axis_m"] for v in rows)
        totals["min_m"] = min(v["min_m"] for v in rows)
        totals["valid"] = all(v["valid"] for v in rows)
        totals["faces"] = rows
        out[mode] = totals
    print(
        name,
        [
            (k, v["valid"], v["wrong"], v["below_mm"], v["displaced"])
            for k, v in out.items()
        ],
        flush=True,
    )
    return out


def main():
    result = {
        "identity": lock("launch"),
        "condition": float(np.linalg.cond(bernstein(P))),
    }
    for key in ("trial", "original", "sleeve", "full"):
        if key == "trial":
            meta, name = read("wave")["trial"], "original"
        else:
            meta, name = read("reserve-" + key)["reference"], key
        result[key] = run(meta, name)
        for mode, label in (
            ("reference", "dynamic"),
            ("center", "center"),
            ("fixed", "axis"),
        ):
            v = read("tangent")[key]["joint"]["common"]["locations"][label]
            assert result[key][mode]["wrong"] == v["wrong"]
    save("launch", result)


if __name__ == "__main__":
    main()
