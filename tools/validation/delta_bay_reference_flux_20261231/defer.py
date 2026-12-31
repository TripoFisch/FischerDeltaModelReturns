"""Compare physically forced reversals with short, conservative volume deferral."""

import argparse
from pathlib import Path

import numpy as np
from bridges import inventory
from graph import WetGraph
from native import require, utc

from audit import save


def geometry(g):
    xy = g.bay.xy[g.bay.mesh.tri]
    a, b, c = xy.transpose(1, 0, 2)
    u, v = b - a, c - a
    return abs(0.5 * (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]))


def deferred(g, cuts):
    """Deferral changes only the required storage rate on the two sides of a bridge."""
    n = len(g.case.clock)
    weights = np.full(n, 3600.0)
    weights[[0, -1]] = 1800.0
    change = np.zeros((n, g.count))
    volumes = {}
    events = []
    denied = []
    for edge, c in sorted(cuts.items()):
        if not c.sign.any():
            continue
        x = c.water
        prior = x.net + c.forcing
        routed = prior.copy()
        for i in np.flatnonzero(c.sign):
            # The limiting operation preserves a nonzero flow in its original direction.
            delayed = prior[i] - x.net[i] * 1.0e-6
            t = None
            for j in range(i + 1, min(n, i + 4)):
                q = routed[j] + delayed * weights[i] / weights[j]
                ratio = q / x.net[j] if x.net[j] != 0 else -1.0
                if ratio <= 0 or c.sign[j]:
                    continue
                # Whole-branch rescaling would keep the original conditional shape.
                active = x.q[j] > 0
                if (ratio > x.cap[j, active]).any():
                    continue
                t = j
                break
            if t is None:
                denied.append({"at": int(i), "edge": edge})
                continue
            routed[i] -= delayed
            routed[t] += delayed * weights[i] / weights[t]
            events.append(
                {
                    "at": int(i),
                    "resume": t,
                    "edge": edge,
                    "delay_h": int(t - i),
                    "volume_m3": float(delayed * weights[i]),
                    "original_m3_s": float(prior[i]),
                    "clamped_m3_s": float(routed[i]),
                    "restored_m3_s": float(routed[t]),
                }
            )
        residual = prior - routed
        left, right = g.owners[edge], g.neighbors[edge]
        change[:, left] += residual
        change[:, right] -= residual
        require(np.max(abs(weights @ residual)) < 1.0e-6, "lossy bridge storage")
        volumes[edge] = residual
    volume = np.cumsum(change * weights[:, None], axis=0)
    active = np.flatnonzero(abs(volume).max(0) > 1.0e-6)
    require(np.all(active < g.bay.count), "unexpected release outside Bay")
    area = geometry(g)[active]
    stage = g.bay.state[:, 2, g.bay.mesh.tri[active]].mean(2)
    bed = g.bay.mesh.depth[g.bay.mesh.tri[active]].mean(1)
    extra = volume[:, active] / area
    current = bed + stage + extra
    swing = np.abs(stage[1:] - stage[:-1])
    exceed = np.argwhere(abs(extra[:-1]) > swing + 1.0e-10)
    ok = bool(
        not denied and len(exceed) == 0 and current.min() > 0 and abs(volume[-1]).max() < 1e-6
    )
    summary = {
        "events": events,
        "withheld": denied,
        "affected_cells": len(active),
        "peak_volume_m3": float(abs(volume).max()),
        "peak_total_storage_m3": float(abs(volume).sum(1).max() * 0.5),
        "final_m3": float(abs(volume[-1]).max()),
        "minimum_depth_m": float(current.min()),
        "peak_head_m": float(abs(extra).max()),
        "over_excursion": len(exceed),
        "capacity_pass": ok,
    }
    return volumes, summary


def phase(g, cuts):
    affected = []
    for edge, c in sorted(cuts.items()):
        for i in np.flatnonzero(c.sign):
            require(c.phase[i], "wrong-way reversal without tidal support")
            q = c.water.net[i]
            gain = (q + c.forcing[i]) / q
            require(gain < 0, "unneeded reversal")
            original = c.water.n[i]
            peak = float(abs((gain - 1.0) * original).max())
            turn = float(abs(gain * original).max())
            affected.append(
                {
                    "edge": edge,
                    "at": int(i),
                    "utc": utc(g.case.clock[i]),
                    "peak_addition_m_s": peak,
                    "reversed_peak_m_s": turn,
                    "whole_section_ratio": float(gain),
                    "before_m3_s": c.water.net[i - 1 : i + 2].tolist(),
                    "after_m3_s": (c.water.net + c.forcing)[i - 1 : i + 2].tolist(),
                }
            )
    return affected


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    graph = WetGraph(a.source)
    _, sections = inventory(graph)
    save(a.output, {"reversal": phase(graph, sections), "storage": deferred(graph, sections)[1]})
