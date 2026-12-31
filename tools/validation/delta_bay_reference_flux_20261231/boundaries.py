"""Velocity lower bound forced by one-edge wet components, regardless of optimizer."""

import argparse
from pathlib import Path

import numpy as np
from bridges import inventory
from face import div
from graph import WetGraph
from native import read, require, utc

from audit import save


def lower(g, cuts):
    prior = g.case.normal
    delta = g.inflow.endpoints(g.case) - prior
    cap = abs(delta).max((1, 2))
    amplitudes = []
    edges = []
    mean = []
    area = []
    for k, c in cuts.items():
        x = c.water
        demand = abs(c.forcing)
        rising = c.forcing >= 0
        vmax = np.column_stack((np.maximum(0.0, x.n.max(1)), np.maximum(0.0, -x.n.min(1))))
        radius = div(x.q, vmax)
        increase = np.column_stack((rising, ~rising))
        maxq = x.q * np.where(increase, x.cap - 1.0, 1.0 - 1e-6)
        low = div(demand, radius.sum(1))
        for i in (0, 1):
            residual = np.maximum(demand - maxq[:, i], 0.0)
            low = np.maximum(low, div(residual, radius[:, 1 - i]))
        low[c.sign] = demand[c.sign] / abs(x.net[c.sign]) * vmax.max(1)[c.sign]
        require(np.all(c.phase[c.sign]), "unsupported phase")
        require((c.sign | (maxq.sum(1) + 1e-10 >= demand)).all(), "unsupported bridge")
        amplitudes.append(low)
        edges.append(int(k))
        mean.append(demand / x.area)
        area.append(x.area)
    v = np.stack(amplitudes, axis=1)
    e = np.array(edges)
    top = np.argmax(v, axis=1)
    critical = v.max(1)
    return (
        cap,
        critical,
        e[top],
        np.stack(mean, axis=1).max(1),
        np.stack(area, axis=1)[np.arange(len(top)), top],
    )


def evidence(g, geom):
    _, cuts = inventory(g)
    cap, bound, links, free, area = lower(g, cuts)
    records = []
    for i in np.flatnonzero(bound > cap + 1e-9):
        k = links[i]
        a, b = g.parts[0].nodes[k]
        current = cuts[k].water
        records.append(
            {
                "at": int(i),
                "utc": utc(g.case.clock[i]),
                "edge": int(k),
                "min_change_m_s": float(bound[i]),
                "inlet_peak_m_s": float(cap[i]),
                "unrestricted_area_lower_bound_m_s": float(free[i]),
                "length_m": float(g.parts[0].L[k]),
                "area_m2": float(area[i]),
                "lon": 0.5 * (geom["lon"][a] + geom["lon"][b]),
                "lat": 0.5 * (geom["lat"][a] + geom["lat"][b]),
                "original_normal_m_s": current.n[i].tolist(),
                "q_needed_m3_s": float(cuts[k].forcing[i]),
                "prior_m3_s": float(current.net[i]),
            }
        )
    return {
        "above_inlet_amplitude": len(records),
        "greater_even_with_unbounded_shape": int((free > cap + 1e-9).sum()),
        "highest_ratio": float(np.max(bound / cap)),
        "highest_amplitude_m_s": float(bound.max()),
        "maximum_unrestricted_lower_bound_m_s": float(free.max()),
        "records": records,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    save(a.output, evidence(WetGraph(a.source), read(a.source / "geometry/bay.json")))
