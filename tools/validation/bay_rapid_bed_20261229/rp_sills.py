"""One-point tests of a subcritical energy control and relative-submergence transitions."""

import numpy as np

from rp_data import WIDTH, G, rows, subsets
from rp_physics import section
from rp_scores import metrics
from rp_sources import save


def barrier(flow, h0):
    # At critical flow minimum specific energy equals 3/2 of critical depth.
    critical = (flow**2 / G) ** (1.0 / 3.0)
    z = h0 + flow[0] ** 2 / (2 * G * h0**2) - 1.5 * critical[0]
    assert z > 0 and h0 > critical[0]
    head = z + 1.5 * critical
    lo = critical.copy()
    hi = head.copy()
    for _ in range(60):
        h = (lo + hi) / 2.0
        less = h + flow**2 / (2 * G * h**2) < head
        lo = np.where(less, h, lo)
        hi = np.where(less, hi, h)
    h = (lo + hi) / 2.0
    residual = (h + flow**2 / (2 * G * h**2)) / head - 1.0
    fr = flow / np.sqrt(G * h**3)
    assert np.max(fr) < 1 and max(abs(residual)) < 1.0e-6
    assert abs(h[0] / h0 - 1) < 1.0e-9
    return (
        h,
        z,
        critical,
        {
            "effective_barrier_m": z,
            "max_energy_error": max(abs(residual)),
            "max_Fr": max(fr),
        },
    )


def estimate(q, h0, rough, diameter):
    unit = q / WIDTH
    barrier_depth, z, critical, checks = barrier(unit, h0)
    relative = q / q[0]
    base = h0 * relative**0.6
    x = {
        "manning": base,
        "obstacle": h0 * relative**0.4,
        "crest": barrier_depth,
        "hydrostatic": h0 + 1.5 * (critical - critical[0]),
        "partial": 0.5 * (base + barrier_depth),
    }
    weights = {
        "bed": np.clip((6.0 - section(h0) / rough) / 5.0, 0.0, 1.0),
        "grain": np.clip((6.0 - h0 / diameter) / 5.0, 0.0, 1.0),
        "head": np.clip(z / h0, 0.0, 1.0),
    }
    for name, alpha in weights.items():
        x[name] = h0 * relative ** (0.6 - 0.2 * alpha)
    for value in x.values():
        assert np.all(value > 0) and np.min(np.diff(value[np.argsort(q)])) > 0
    checks["weights"] = weights
    return x, checks


def score(v, mode):
    forecasts = {}
    truth = []
    checks = {}
    for group in np.unique(v.group):
        g = v.take(v.group == group)
        order = np.argsort(g.q)
        if mode == "highest":
            order = order[::-1]
        g = g.take(order)
        out, checks[str(group)] = estimate(g.q, g.h[0], g.bed[0], g.d[0])
        for method, h in out.items():
            forecasts.setdefault(method, []).extend(h[1:])
        truth.extend(g.h[1:])
    results = {
        k: metrics(np.array(v) * 1000.0, np.array(truth) * 1000.0)
        for k, v in forecasts.items()
    }
    return {"scores": results, "diagnostics": checks}


if __name__ == "__main__":
    options = {}
    sets = subsets(rows())
    for mode in ("lowest", "highest"):
        options[mode] = {k: score(v, mode) for k, v in sets.items()}
        print(
            mode,
            {
                k: round(v["rmse"], 2)
                for k, v in options[mode]["test"]["scores"].items()
            },
        )
    save("sills", options)
