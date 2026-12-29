"""Distinguish finite precision at the snapshots from volume error between them."""

import itertools
from math import sqrt

import numpy as np
from fdmr_plugins.fvcom.flux import edge_normals

from crossing_input import SCENARIOS, case, mixture, residual, save

FRACTIONS = (0.25, 0.50, 0.75)
METHODS = ("held", "velocity", "face", "vertex")


def integral(y0, y1, bend):
    # p(x) = (1-x)y0 + x y1 - x(1-x)bend on a unit interval.
    a, b, c = bend, y1 - y0 - bend, y0

    def antiderivative(x):
        return x * (c + x * (0.5 * b + x * a / 3.0))

    cuts = [0.0, 1.0]
    if a:
        d = b * b - 4 * a * c
        if d >= 0:
            t = -0.5 * (b + np.copysign(sqrt(d), b))
            if t:
                cuts.extend(x for x in (t / a, c / t) if 0.0 < x < 1.0)
    elif b:
        x = -c / b
        if 0.0 < x < 1.0:
            cuts.append(x)
    values = [antiderivative(x) for x in sorted(cuts)]
    return values[-1], sum(abs(r - l) for l, r in itertools.pairwise(values))


def section_sums(q, dt):
    return {
        "signed_m3": float(q.sum(axis=0).sum()),
        "absolute_m3": float(abs(q).sum()),
        "by_contact_net_m3": q.sum(axis=0).tolist(),
        "by_contact_absolute_m3": abs(q).sum(axis=0).tolist(),
        "largest_interval_m3": float(abs(q).max(initial=0.0)),
    }


def check():
    for l, r, b, v, a in (
        (1.0, 1.0, 0.0, 1.0, 1.0),
        (-1.0, 1.0, 0.0, 0.0, 0.5),
        (0.0, 0.0, 6.0, -1.0, 1.0),
        (0.75, 0.75, 4.0, 1.0 / 12.0, 0.25),
    ):
        u, w = integral(l, r, b)
        assert abs(u - v) < 1.0e-10 and abs(w - a) < 1.0e-10, (l, r, b, u, w)
    return True


def run(name):
    z, _, c = case(name)
    idx = c.rows
    dt = np.diff(z.t[idx]).astype(float)
    assert len(dt) and min(dt) > 0
    q = z.q[idx]
    normal = -edge_normals(z, z.join.tolist())[:, 2:]
    heights = z.depth[z.join][None, :, :] + np.einsum(
        "ti,iej->tej", c.a, c.m[:, z.join]
    )
    speeds = np.einsum("tejd,ed->tej", c.ref[:, z.join, :].astype(float), normal)
    h = heights.mean(axis=2)
    u = speeds.mean(axis=2)
    owner = np.eye(q.shape[1])[z.owner]
    assert owner.shape == (len(z.join), 31) and np.all(owner.sum(axis=0) > 0)
    actual = (np.maximum(h, 0.0) * u) @ owner
    e = actual - q
    supported = np.minimum(h[:-1], h[1:]) > 0.0
    wet = ~((~supported).astype(int) @ owner > 0.0)
    cross = (np.diff(h, axis=0) * np.diff(u, axis=0)) @ owner
    delta = np.where(wet, -cross * dt[:, None] / 6.0, 0.0)
    true = np.zeros_like(delta)
    absolute = np.zeros_like(delta)
    for i, j in zip(*np.where(wet), strict=True):
        a, b = integral(e[i, j], e[i + 1, j], cross[i, j])
        true[i, j] = a * dt[i]
        absolute[i, j] = b * dt[i]
    assert np.max(abs((mixture(e, 0.5) * dt[:, None] + delta - true)[wet])) < 1.0e-6
    checks = {s: [] for s in METHODS}
    goals = []
    signs = []
    equality = []
    for fraction in FRACTIONS:
        active_h = mixture(h, fraction)
        water = np.maximum(0.0, active_h)
        face = mixture(np.maximum(h, 0.0) * u, fraction)
        # A dry target would be an unsupported face. Never hide its budget.
        face = np.where(water > 0.0, face, 0.0)
        high = mixture(heights, fraction)
        point = mixture(np.maximum(heights, 0.0) * speeds, fraction)
        vertex = np.divide(point, high, out=np.zeros_like(point), where=high > 0)
        surface = {
            "held": water * u[:-1],
            "velocity": water * mixture(u, fraction),
            "face": face,
            "vertex": water * vertex.mean(axis=2),
        }
        target = mixture(q, fraction)
        for mode, values in surface.items():
            checks[mode].append(values @ owner)
        expected = mixture(actual, fraction) - fraction * (1.0 - fraction) * cross
        equality.append(
            float(abs((checks["velocity"][-1] - expected)[wet]).max(initial=0.0))
        )
        goals.append(target)
        signs.append(mixture(actual, fraction))
    assert max(equality) < 1.0e-8
    result = {
        "name": name,
        "intervals": len(dt),
        "spacing_s": sorted(set(dt.tolist())),
        "endpoint": residual(actual, q),
        "dry_vertex_pairs": int((np.minimum(heights[:-1], heights[1:]) <= 0.0).sum()),
        "dry_face_pairs": int((~supported).sum()),
        "unsupported": int((~wet).sum()),
        "volume_basis": "Only intervals with positive depth on every edge of a contact.",
        "cross_term_identity_max_m3s": max(equality),
        "archive_q": residual(np.stack(signs), np.stack(goals)),
        "blend": {},
    }
    for group, region in [("old", slice(0, 25)), ("restored", slice(25, None))]:
        scope = {"methods": {}}
        desired = np.stack(goals)[:, :, region]
        for mode, series in checks.items():
            values = np.stack(series)[:, :, region]
            row = residual(values, desired)
            i, j, k = np.unravel_index(abs(values - desired).argmax(), values.shape)
            row["worst"] = {
                "index": int(k + region.start),
                "forcing_row": int(idx[j]),
                "fraction": FRACTIONS[i],
                "target": float(desired[i, j, k]),
                "calculated": float(values[i, j, k]),
            }
            scope["methods"][mode] = row
        scope["velocity_bend"] = section_sums(delta[:, region], dt)
        scope["absolute_with_endpoint_m3"] = float(absolute[:, region].sum())
        scope["signed_with_endpoint_m3"] = float(true[:, region].sum())
        scope["positive_pairs"] = int(wet[:, region].sum())
        result["blend"][group] = scope
    print(
        name,
        len(dt),
        result["spacing_s"],
        result["unsupported"],
        {
            k: (v["release"], v["max_m3s"])
            for k, v in result["blend"]["restored"]["methods"].items()
        },
        flush=True,
    )
    return result


if __name__ == "__main__":
    assert check()
    save("volume", {"scenarios": {k: run(k) for k in SCENARIOS}})
