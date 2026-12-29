"""Exploratory tests of centerline representativeness at a single reference flow."""

import numpy as np

from rp_data import rows, subsets
from rp_physics import vector
from rp_scores import metrics
from rp_sills import estimate
from rp_sources import read, save


def weights(z, tol):
    equality = abs(z - 1) <= tol
    smooth = np.exp(-0.5 * ((z - 1) / tol) ** 2)
    lateral = np.clip((0.9 - z) / 0.2, 0.0, 1.0)
    return {
        "hard": (equality, (~equality) & (z < 0.8)),
        "smooth": (smooth, lateral * (1.0 - smooth)),
    }


def choose(g, high, line_ratio, tol):
    order = np.argsort(g.q)
    if high:
        order = order[::-1]
    g = g.take(order)
    preds, _ = estimate(g.q, g.h[0], g.bed[0], g.d[0])
    z = line_ratio * g.line[0] / g.bed[0]
    out = {"manning": preds["manning"], "obstacle": preds["obstacle"]}
    for kind, (a, b) in weights(z, tol).items():
        for method in ("crest", "hydrostatic"):
            out[kind + "_" + method] = (
                a * preds[method]
                + b * preds["obstacle"]
                + (1.0 - float(a) - float(b)) * preds["manning"]
            )
    return g.h[1:], {k: v[1:] for k, v in out.items()}


def one(v, high, scale=1.0, tol=0.05):
    truth = []
    methods = {}
    for setup in np.unique(v.group):
        h, f = choose(v.take(v.group == setup), high, scale, tol)
        truth.extend(h)
        for k, value in f.items():
            methods.setdefault(k, []).extend(value)
    return {
        k: metrics(1000.0 * np.asarray(y), 1000.0 * np.asarray(truth))
        for k, y in methods.items()
    }


def velocities(v, p):
    a = vector(v, p, "bed_fitted", width=None)
    b = vector(v, p, "center", width=None)
    out = {"bed": a, "center": b, "equal": 0.5 * (a + b)}
    for kind, (w, _) in weights(v.line / v.bed, 0.05).items():
        out[kind] = w * a + (1.0 - w) * b
        out[kind + "_reverse"] = w * b + (1.0 - w) * a
    return {k: metrics(y, v.u) for k, y in out.items()}


if __name__ == "__main__":
    d = rows()
    s = subsets(d)
    table = {}
    for mode in ("lowest", "highest"):
        high = mode == "highest"
        result = {key: one(t, high) for key, t in s.items()}
        cases = {str(f): one(s["test"], high, f) for f in (0.9, 0.98, 1.02, 1.10)}
        tolerance = {str(f): one(s["test"], high, 1.0, f) for f in (0.025, 0.10)}
        table[mode] = {"main": result, "line_scale": cases, "tolerance": tolerance}
        print(mode)
        for key in ("fit", "test", "block_A", "block_B", "block_C"):
            print(key, *[round(a["rmse"], 2) for a in result[key].values()])
        print("stress", *[round(v["hard_crest"]["rmse"], 2) for v in cases.values()])
    save("transects", table)
    p = read("calibration")
    x = {key: velocities(d[key].radius(), p) for key in ("steep", "mixed")}
    save("cross-stream", x)
    for k, row in x.items():
        print(k, {j: round(t["rmse"], 3) for j, t in row.items()})
