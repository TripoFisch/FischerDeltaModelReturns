"""Estimate persistence from the local position on a moving front."""

import numpy as np

from admittance import astronomy, response
from memory import half
from partition import H, freeze, previous
from propagation import links


def clocks(t, y, groups, values):
    _shift, ratio, _shared, ok, _level, _amp, _slope = values
    inward = groups["saline"]
    outward = groups["reverse"]
    inside = sorted(set(inward) & set(outward))
    end = np.array([ok[j] and j in outward and j not in inward for j in range(43)])
    labels = ["water", "internal", "day", "none", "coherence"]
    W = np.exp(-H[:, None] / 120.0) * np.ones((1, 43))
    fades = {tag: W.copy() for tag in labels}
    info = []
    for j in inside:
        donors = inward[j], outward[j]
        times = {}
        for name in ("internal", "water"):
            duration = sum(d["delays"][name] for d in donors)
            fades[name][:, j] = np.exp(-H / duration)
            times[name] = duration

        def tide(i, t=t, y=y):
            return (astronomy(t) @ response(t[1:], y[1:, i])).real

        g = tide(j)
        weights = []
        for d in donors:
            h = tide(d["donor"])
            if np.std(g) > 0 and np.std(h) > 0:
                weights.append(max(0.0, float(np.corrcoef(g, h)[0, 1])))
            else:
                weights.append(0.0)
        rho = float(np.mean(weights))
        fades["coherence"][:, j] *= rho
        fades["day"][:, j] = np.exp(-H / 24.841202)
        fades["none"][:, j] = 0.0
        info.append({"index": j, "coherence": rho, "delays": times})
    return W, fades, ratio * end, info


def apply(t, y, eligible, base, retain=True):
    groups, values = links(t, y, base, eligible)
    W, fades, fraction, info = clocks(t, y, groups, values)
    correction = values[0]
    change = half(t, t[-1] + H * 3600.0, y, base, eligible)
    end = (1.0 - W) * fraction if retain else 0.0
    fields = {}
    for tag, weight in {"control": W, **fades}.items():
        for label, x in [(tag, weight), (tag + "_head", weight + end)]:
            field = np.maximum(0.0, base + correction * x)
            fields[label] = np.maximum(0.0, field + change)
    return fields, {"inside": info, "edge": np.flatnonzero(fraction).tolist()}


def run(c, t, y, names, base, eligible):
    a, info = apply(t, y, eligible, base)
    b = previous("propagation", c)
    np.testing.assert_allclose(a["control"], b["half"], atol=1.0e-5)
    info["changed_from_double_clip"] = float(
        abs(a["control_head"] - b["head_weighted"]).max()
    )
    return a, info


if __name__ == "__main__":
    freeze("flushing", run)
