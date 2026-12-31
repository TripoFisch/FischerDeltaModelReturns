"""Explicitly distinguish a whole-section tide reversal from an opposed substream."""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from face import Candidate, candidates, controls, gauss, sample, zeros
from native import issued, reference, require, utc
from trial import inspect

from audit import save


@dataclass
class Reversal(Candidate):
    def evaluate(self, c, t):
        return super().evaluate(c, t) + self.add[:, c.ids, None]

    def endpoints(self, c):
        return super().endpoints(c) + self.add[:, c.ids, None]


def reciprocal(c):
    return next(m for m in candidates(c) if m.name == "reciprocal")


def offset(times, q):
    """An hourly linear interpolation illustrates proximity to reversal, not event timing."""
    require(q[0] * q[-1] < 0, "missing reversal")
    side = 0 if q[0] * q[1] <= 0 else 1
    alpha = -q[side] / (q[side + 1] - q[side])
    return float((times[side] - times[1]) + alpha * (times[side + 1] - times[side]))


def allow(c):
    p, n, _, _, a, _ = controls(c)
    bay = p - n
    q = c.target
    eligible = np.zeros(q.shape, dtype=bool)
    # Every adjacent sample is a prediction in this same issue.
    eligible[1:-1] = (
        (bay[1:-1] * q[1:-1] < 0)
        & ((p[1:-1] * n[1:-1]) == 0)
        & (q[:-2] * q[2:] < 0)
        & (bay[:-2] * bay[2:] < 0)
        & (q[:-2] * bay[:-2] > 0)
        & (q[2:] * bay[2:] > 0)
    )
    return eligible, bay, a


def switch(c, kind):
    c.validate()
    original = reciprocal(c)
    gate, bay, a = allow(c)
    active = original.rejected & gate
    up = original.up.copy()
    down = original.down.copy()
    extra = np.zeros_like(up)
    if kind == "uniform":
        up[active] = down[active] = 0.0
        extra[active] = c.target[active] / a[active]
    elif kind == "reverse":
        up[active] = down[active] = c.target[active] / bay[active]
    else:
        raise ValueError(kind)
    return Reversal(kind, up, down, extra, original.rejected & ~gate), active


def detail(c, kind):
    m, active = switch(c, kind)
    report = inspect(c, m)
    _, bay, a = allow(c)
    t, w = gauss(zeros(c.normal)[..., None])
    v0 = sample(c.normal, t)
    v1 = m.evaluate(c, t)
    flux = sample(c.depth, t) * c.length[None, :, None] * w
    opposed = (v0 * v1 < 0) & (w > 0)
    report["unexplained_reversals"] = int((opposed & ~active[:, c.ids, None]).any(2).sum())
    reports = []
    for i, k in np.argwhere(active):
        around = slice(i - 1, i + 2)
        select = c.ids == k
        a0, a1 = c.normal[i, select], m.endpoints(c)[i, select]
        require(np.all(a0 * a1 <= 0) and np.all(a1 * c.target[i, k] >= 0), "ambiguous branch")
        item = {
            "id": c.labels[k],
            "at": utc(c.clock[i]),
            "network_m3_s": c.target[around, k].tolist(),
            "before_m3_s": bay[around, k].tolist(),
            "area_m2": float(a[i, k]),
            "normal_before_m_s": a0.tolist(),
            "normal_after_m_s": a1.tolist(),
            "network_crossing_offset_s": offset(c.clock[around], c.target[around, k]),
            "bay_crossing_offset_s": offset(c.clock[around], bay[around, k]),
        }
        for field, scalar in (("bay", c.quality), ("raw", c.source)):
            if scalar is None:
                continue
            for j, name in enumerate(("salinity", "temperature")):
                y = sample(scalar[..., j], t)[i, select]
                old = flux[i, select] * v0[i, select]
                new = flux[i, select] * v1[i, select]
                x0 = float((y * old).sum() / old.sum())
                x1 = float((y * new).sum() / new.sum())
                xD = float(c.delta[i, k, j])
                donor0 = float(xD if bay[i, k] > 0 else x0)
                donor1 = float(xD if c.target[i, k] > 0 else x1)
                item[field + "_" + name] = {
                    "shape_shift": x1 - x0,
                    "original_conditional": x0,
                    "corrected_conditional": x1,
                    "earlier_upwind": donor0,
                    "corrected_upwind": donor1,
                    "upwind_change": float(donor1 * c.target[i, k] - donor0 * bay[i, k]),
                }
        reports.append(item)
    report["exceptions"] = reports
    ok = all(
        abs(v["shape_shift"]) < 1e-4 for x in reports for v in x.values() if isinstance(v, dict)
    )
    report["conditional_face_pass"] = bool(
        ok
        and report["scalar_shape_pass"]
        and report["max_speed_ratio"] <= 1.01
        and report["energy_ratio"] <= 1.01
        and not any(
            report[k]
            for k in (
                "failed_mouth_hours",
                "failed_net_hours",
                "wrong_way",
                "unexplained_reversals",
                "suspected_new_critical",
                "unserved",
            )
        )
    )
    return report


def main(root, data, geo, extra):
    ed, c = reference(root)
    a, b = issued(ed, data, geo, extra)
    out = {}
    for case in (c, a, b):
        case.lock()
        old = case.seal()
        out[case.name] = {kind: detail(case, kind) for kind in ("uniform", "reverse")}
        require(case.seal() == old, "original changed")
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("source", "pair", "geometry", "delta", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    save(a.output, main(a.source, a.pair, a.geometry, a.delta))
