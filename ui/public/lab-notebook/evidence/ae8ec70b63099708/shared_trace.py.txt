"""Inspect section budgets, face timing, shared traces and residual lifting."""

import numpy as np

from crossing_input import SCENARIOS, mixture, read, residual, save, velocities
from local_lift import INT, E, N
from trace_data import FRACTIONS, axes, fields, row

POLY = ("quadratic", "continuous", "macro")
MODES = ("velocity", "transport", "weighted", "normal", *POLY)
# Include all four Gauss points and a separate 17-point uniform sampling.
X = np.r_[0.5 * (1.0 + velocities.GAUSS), np.linspace(0.0, 1.0, 17)]
W = velocities.W


def strength(openings, fraction):
    return np.column_stack(
        [
            fraction
            * (1.0 - fraction)
            * openings[j][4]
            / mixture(openings[j][2], fraction)
            for j in range(N)
        ]
    )


def coefficients(t, ops, fraction):
    j = row(t)
    if j is None:
        return fraction, None
    k = t.hash[j]["index"] - 25
    _, _, depth, velocity, _ = ops[k]
    new = fraction * depth[1:] / mixture(depth, fraction)
    change = (new - fraction) * np.diff(velocity)
    return new[:, None, None], change[:, None, None] * t.normals[j]


def edge(lift, pair):
    t = lift.t
    a, b = [list(t.vertices).index(k) for k in pair]
    e = t.keys.index(pair)
    w = (1 - X[:, None]) * INT[a] + X[:, None] * INT[b]
    if t.hash[e] is not None:
        w = np.vstack([w, axes(t, e)[0]])
    unit = t.sample(w)
    depth = t.h @ w.T
    extra = {m: lift.sample(w, m) for m in POLY}
    return w, e, depth, unit, extra


def sample(t, faces, fraction, scale, record):
    _w, _j, h, u, extra = record
    d = mixture(h, fraction)
    v = mixture(u, fraction)
    p = mixture(h[:, :, None] * u, fraction) / d[:, :, None]
    alpha, correct = coefficients(t, faces, fraction)
    out = {
        "velocity": v,
        "transport": p,
        "weighted": u[:-1] + alpha * np.diff(u, axis=0),
        "normal": v if correct is None else v + correct,
    }
    for mode, add in extra.items():
        out[mode] = p + np.einsum("jk,pkd->jpd", scale, add) / d[:, :, None]
    return d, out


def slack(t, j, w, h, u):
    n = t.normals[j]
    i = t.hash[j]["index"]
    reach = -t.f.targets[:, i]
    speed = u[:, -1] @ n
    target = reach[:-1] * reach[1:] < 0
    seconds = np.diff(t.f.z.t[t.f.rows]).astype(float)[target]

    def crossing(v):
        a, b = v[:-1][target], v[1:][target]
        assert np.all(a * b < 0.0)
        return seconds * a / (a - b)

    expected = crossing(reach)
    level = t.h[:, E[j]].mean(axis=1)
    result = {"count": int(target.sum()), "methods": {}}
    for mode, value in (
        ("velocity", speed),
        ("transport", speed * h[:, -1]),
        ("common", speed * level),
    ):
        diff = abs(crossing(value) - expected)
        idx = int(np.argmax(diff)) if len(diff) else 0
        result["methods"][mode] = {
            "worst_s": float(diff.max(initial=0.0)),
            "total_s": float(diff.sum()),
            "over_s": int((diff > 1.0).sum()),
            "over_min": int((diff > 60.0).sum()),
            "row": int(t.f.rows[:-1][target][idx]) if len(diff) else None,
        }
    return result


def audit(name):
    _data, lifts, ops, meta = fields(name)
    prior = read("currents")["records"][name]
    assert all(meta[k] == prior[k] for k in meta)
    f = next(iter(lifts.values())).t.f
    jumps = {m: 0.0 for m in MODES}
    added = {m: 0.0 for m in POLY}
    edge_integral = {m: 0.0 for m in POLY}
    coast = {m: 0.0 for m in POLY}
    faces = {m: [] for m in MODES}
    intended = []
    speed = {m: [] for m in MODES}
    impact = {m: 0.0 for m in MODES}
    turns = {}
    volume = []
    strengths = {s: strength(ops, s) for s in FRACTIONS}
    frequency = 0
    for pair, adjacent in sorted(f.filled.items()):
        inside = [int(i) for i in adjacent if i in lifts]
        assert inside
        traces = [edge(lifts[cell], pair) for cell in inside]
        for number, (cell, test) in enumerate(zip(inside, traces, strict=True)):
            w, j, h, u, _extra = test
            t = lifts[cell].t
            info = t.hash[j]
            if info is not None:
                turns[str(info["index"])] = slack(t, j, w, h, u)
                assert len(adjacent) == 1
            for fraction, scale in strengths.items():
                d, v = sample(t, ops, fraction, scale, test)
                n = t.normals[j]
                for m in POLY:
                    increment = v[m] - v["transport"]
                    q = (increment @ n) * d
                    err = abs(q[:, :4] @ W) * t.width[j]
                    edge_integral[m] = max(edge_integral[m], float(err.max()))
                    added[m] = max(
                        added[m], float(np.linalg.norm(increment, axis=-1).max())
                    )
                    if len(adjacent) == 1 and info is None:
                        coast[m] = max(coast[m], float(abs(increment @ n).max()))
                if info is not None:
                    index = info["index"] - 25
                    target = mixture(-f.targets[:, index + 25], fraction)
                    intended.append(target)
                    _, _, dep, vel, _ = ops[index]
                    exact = mixture(dep * vel, fraction) / mixture(dep, fraction)
                    volume.append(float(np.max(abs((v["macro"] @ n) - exact[:, None]))))
                    for m in MODES:
                        flux = ((v[m][:, :4] @ n) * d[:, :4]) @ W * t.width[j]
                        faces[m].append(flux)
                        speed[m].append(v[m][:, -1] @ n)
                        impact[m] = max(
                            impact[m], float(abs(v[m] @ n - exact[:, None]).max())
                        )
                if number or len(adjacent) != 2:
                    continue
                if len(inside) == 2:
                    other = lifts[inside[1]].t
                    d1, v1 = sample(other, ops, fraction, scale, traces[1])
                    assert abs(d1 - d).max() < 1.0e-10
                else:
                    # The omitted triangle has neither an adjusted node nor
                    # an interior term. Its shared trace is the native field.
                    left, right = pair
                    natural = (
                        f.u[left][:, None, :] * (1 - X[:, None])
                        + f.u[right][:, None, :] * X[:, None]
                    )
                    assert abs(natural - u).max() < 1.0e-9
                    linear = mixture(natural, fraction)
                    moment = mixture(natural * h[:, :, None], fraction) / d[:, :, None]
                    v1 = {
                        m: linear if m in ("velocity", "weighted", "normal") else moment
                        for m in MODES
                    }
                for m in MODES:
                    jumps[m] = max(
                        jumps[m], float(np.linalg.norm(v[m] - v1[m], axis=-1).max())
                    )
                frequency += d.shape[0]
    all_q = np.concatenate(intended)
    scale = max(abs(v).sum(axis=1).max() for v in strengths.values())
    output = {
        "methods": {},
        "shared_edge_samples": frequency,
        "amplitude_L1_m2s": float(scale),
        "macro_identity_error": max(volume),
        "turns": turns,
        "turn_count": sum(q["count"] for q in turns.values()),
    }
    for m in MODES:
        flux = np.concatenate(faces[m])
        point = np.concatenate(speed[m])
        stats = residual(flux, all_q)
        stats.update(
            max_jump_ms=jumps[m],
            max_off_axis_ms=impact[m],
            axis_wrong=int(((abs(all_q) > 1.0e-6) & (all_q * point <= 0.0)).sum()),
        )
        if m in POLY:
            stats.update(
                max_change_ms=added[m],
                max_edge_m3s=edge_integral[m],
                max_shore_normal_ms=coast[m],
                divergence_bound_ms=float(meta["divergence_per_unit"][m] * scale),
            )
        output["methods"][m] = stats
    print(
        name,
        "reversals",
        output["turn_count"],
        {
            m: (v["release"], v["max_jump_ms"], v["max_off_axis_ms"])
            for m, v in output["methods"].items()
        },
        flush=True,
    )
    return output


if __name__ == "__main__":
    save("traces", {"cases": {k: audit(k) for k in SCENARIOS}})
