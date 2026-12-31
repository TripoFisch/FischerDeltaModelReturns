"""Independent per-cut quadrature and scalar accounting for accepted and failed results."""

import argparse
from pathlib import Path

import numpy as np
from face import candidates, controls, total, zeros
from graph import WetGraph
from native import issued, require, utc
from reach_storage import transient_plan
from reversal import switch
from trial import inspect

from audit import Edition, save, stat


def affine(t, f):
    return (1 - t) * f[..., 0] + t * f[..., 1]


def compare(case, method):
    case.validate()
    # Three-point integration on each sign interval. The 04:45 whole reversal
    # uses the same root as its original profile and exchanges the directions.
    cut = zeros(case.normal)
    p = np.zeros_like(cut)
    n = np.zeros_like(cut)
    area = np.zeros_like(cut)
    salt = np.zeros_like(cut)
    heat = np.zeros_like(cut)
    for a, b in ((np.zeros_like(cut), cut), (cut, np.ones_like(cut))):
        for z, w in ((0.0, 8 / 9.0), (-np.sqrt(0.6), 5 / 9.0), (np.sqrt(0.6), 5 / 9.0)):
            t = 0.5 * ((1 - z) * a + (1 + z) * b)
            surface = 0.5 * w * (b - a) * case.length * affine(t, case.depth)
            area += surface
            velocity = affine(t, case.normal)
            ratio = np.where(velocity > 0, method.up[:, case.ids], method.down[:, case.ids])
            amt = velocity * ratio * surface
            p += np.maximum(amt, 0.0)
            n += np.minimum(amt, 0.0)
            for k, res in enumerate((salt, heat)):
                left = case.delta[:, case.ids, k]
                right = affine(t, case.quality[..., k])
                res += amt * np.where(amt >= 0, left, right)
    oldp, oldn, _, _, wet, mid = controls(case)
    require(np.max(abs(wet - total(case, area))) < 1.0e-8, "inconsistent wet area")
    q = total(case, p + n)
    after = q - case.target
    prior = oldp - oldn - case.target
    center = case.normal.mean(2)
    gain = np.where(center > 0, method.up[:, case.ids], method.down[:, case.ids])
    new_mid = total(case, area * center * gain) - case.target
    output = []
    for k, l in enumerate(case.labels):
        output.append(
            {
                "channel": l,
                "edges": int((case.ids == k).sum()),
                "before_m3_s": stat(prior[:, k]),
                "after_m3_s": stat(after[:, k]),
                "salt_proxy": stat(total(case, salt)[:, k]),
                "heat_proxy": stat(total(case, heat)[:, k]),
            }
        )
    return {
        "start": utc(case.clock[0]),
        "end": utc(case.clock[-1]),
        "hours": len(case.clock),
        "before": stat(prior.sum(1)),
        "after": stat(after.sum(1)),
        "max_mouth_residual_m3_s": float(abs(after).max()),
        "maximum_inlet_error_signed_m3_s": float(after.ravel()[abs(after).argmax()]),
        "legacy_unchanged": stat((mid - case.target).sum(1)),
        "wrong_if_midpoint_reused": stat(new_mid.sum(1)),
        "salt_donor_proxy": stat(salt.sum(1)),
        "heat_donor_proxy": stat(heat.sum(1)),
        "by_channel": output,
    }


def main(source, data, mesh, delta):
    g = WetGraph(source)
    transient_plan(g)
    current = g.case
    accepted = inspect(current, g.inflow)
    later, noaa = issued(Edition(source), data, mesh, delta)
    corrected, phase = switch(later, "reverse")
    require(phase.sum() == 1, "unexpected phase")
    unchanged = next(candidates(noaa))
    return {
        "primary": compare(current, g.inflow),
        "later": compare(later, corrected),
        "raw": compare(noaa, unchanged),
        "final_inlet_controls": accepted,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("source", "pair", "mesh", "delta", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    save(a.output, main(a.source, a.pair, a.mesh, a.delta))
