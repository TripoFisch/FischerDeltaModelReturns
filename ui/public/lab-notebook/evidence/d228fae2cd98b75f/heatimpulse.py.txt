"""Recover and transfer the heat impulse behind each donor temperature step."""

import numpy as np
from campaign import LAYOUT, TARGETS, report
from fdmr_plugins.river_routing import heat
from networklag import latest, regular, setup, transferred
from thermfront import centre

CASES = ("inverse", "surface", "tendency")
METHODS = ("channel", "routine", "damped", *CASES)


def response(g, h):
    """Exact 15-minute response to a uniform atmospheric heat flux in W/m²."""
    if np.any(h <= 0.0) or np.any(g < 0.0):
        raise ValueError("Unsupported wet depth or coefficient")
    x = 900 / (heat.RHO_CP * h)
    return np.exp(-x * g), np.divide(-np.expm1(-x * g), g, out=x.copy(), where=g != 0.0)


def evolve(steps, A, B):
    result = np.zeros(len(A))
    assert len(steps) + 1 == len(A) == len(B)
    for i, value in enumerate(steps, 1):
        result[i] = A[i] * result[i - 1] + B[i] * value
    return result


def recover(trace, g, h):
    a, b = response(g, h)
    assert trace[0] == 0
    impulse = (trace[1:] - a[1:] * trace[:-1]) / b[1:]
    error = float(np.max(abs(evolve(impulse, a, b) - trace)))
    if error > 1.0e-10:
        raise ValueError("Input heat trajectory not recoverable")
    return impulse, error


def infer(x, donors, columns):
    q = {}
    for code, y in donors.items():
        idx = columns[code]
        depth = x["depth"][:, idx]
        coefficient = x["derivative"][:, idx]
        slow = centre(y)
        z = slow - slow[0]
        full, e1 = recover(z, coefficient, depth)
        top, e2 = recover(z, coefficient, np.minimum(depth, 1.0))
        q[code] = {
            "slow": z,
            "inverse": full,
            "surface": top,
            "tendency": np.diff(z),
            "closure": max(e1, e2),
        }
    return q


def predict(k, forcing, g, h, fast, y0, temperature, f):
    terms = np.median([v[k] for v in forcing], axis=0)
    depth = np.minimum(h, 1.0) if k == "surface" else h
    a, b = response(g, depth)
    if k == "tendency":
        b = np.ones_like(b)
    profile = evolve(terms, a, b)
    proposed = y0 + fast + profile
    return temperature + f * (proposed - temperature), terms


def compute(d):
    info, x, data = setup(d)
    donors = regular(data, x["observed"])
    columns = {LAYOUT[s]["channel"]: j for j, s in enumerate(TARGETS)}
    q = infer(x, donors, columns)
    info["max_inverse_error"] = max(v["closure"] for v in q.values())
    info["donors"] = sorted(donors)
    info["targets"] = {}
    predictions = {}
    for j, s in enumerate(TARGETS):
        t, y0 = latest(x["history"], x["observed"][:, j], info["issue"])
        if t is None:
            continue
        codes = sorted(set(donors) - {LAYOUT[s]["channel"]})
        g = x["derivative"][:, j]
        depth = x["depth"][:, j]
        f = x["remaining"][:, j]
        base = x["temperature"][:, j]
        item = {"channel": base}
        local, item["damped"] = transferred(base, y0, f, [donors[c] for c in codes])
        fast = base - centre(base)
        fast -= fast[0]
        offsets = [q[c] for c in codes]
        item["routine"] = (
            y0 + fast + np.median([v["slow"] for v in offsets], axis=0)
            if len(codes) >= 3
            else local
        )
        log = {"last": t, "peers": codes, "rejected": [], "magnitude": {}}
        info["targets"][s] = log
        for method in CASES:
            if len(codes) < 3:
                item[method] = local
                log["rejected"].append(method)
                continue
            y, force = predict(method, offsets, g, depth, fast, y0, base, f)
            log["magnitude"][method] = [
                float(np.quantile(abs(force), 0.95)),
                float(np.max(abs(force))),
            ]
            if not (np.isfinite(y).all() and -2 <= np.min(y) <= np.max(y) <= 45):
                item[method] = local
                log["rejected"].append(method)
            else:
                item[method] = y
        predictions[s] = {k: item[k] for k in METHODS}
    return predictions, x["times"], info


if __name__ == "__main__":
    report("heatimpulse", METHODS, compute)
