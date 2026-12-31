"""Continuous-time water closure and positive rational spatial engineering checks."""

from collections import Counter
from types import SimpleNamespace

import numpy as np
from hourly import populations
from lifting import Lifting, bern2, controls, samples
from receipts import parser, require, sources
from temporal import (
    bilinear,
    bound,
    bubble,
    endpoint,
    joined,
    product_time,
    temporal_terms,
)

from audit import save


def mesh(block, a, b, solution):
    v, d = solution
    speed = max(a.speed, b.speed)
    shear = max(a.shear, b.shear)
    changed = (
        (np.max(abs(a.motion), axis=(1, 2)) > 0)
        | (np.max(abs(b.motion), axis=(1, 2)) > 0)
        | (np.max(abs(v), axis=(1, 2)) > 0)
    )
    require(not np.any(changed & (a.dry | b.dry)), "partly dry altered cell")
    raw = temporal_terms(a.motion, b.motion, v)
    move = [q[changed] for q in raw]
    gradient = temporal_terms(a.slope[changed], b.slope[changed], d[changed])
    height = [samples(x.h[changed]) for x in (a, b)]
    velocity = [samples(x.vel[changed]) for x in (a, b)]
    mass = bilinear([z[..., None] for z in height], velocity)
    p = np.stack([controls(u + w) for u, w in zip(mass, move, strict=True)])
    z = [height[0], 0.5 * (height[0] + height[1]), height[1]]
    amp = bound(p, np.stack(z), 2 * speed) / speed

    # Numerator H^2 grad U + H grad D - D outer grad H.
    H2 = bilinear(height, height)
    grad = product_time([q[..., None, None] for q in H2], [x.grad[changed, None] for x in (a, b)])
    first = product_time(gradient, [h[..., None, None] for h in height])
    second = product_time(
        [m[..., None] for m in move], [x.dh[changed, None, None, :] for x in (a, b)]
    )
    coeff = np.stack(
        [
            controls(g + t - y).reshape((len(g), 6, 4))
            for g, t, y in zip(grad, first, second, strict=True)
        ]
    )
    coef_h = np.stack([controls(y) for y in product_time(H2, (1.0, 1.0))])
    slope = bound(coeff, coef_h, 2 * shear) / shear

    # Internal jumps on fixed physical faces.
    edges = changed[block.first] | changed[block.second]
    first_side = (block.first[edges, None], block.left[edges])
    second_side = (block.second[edges, None], block.right[edges])
    coeff = np.stack([bern2(m[first_side] - m[second_side]) for m in raw])
    depth = [samples(x.h)[first_side] for x in (a, b)]
    same = np.stack([depth[0], 0.5 * (depth[0] + depth[1]), depth[1]])
    jump = bound(coeff, same, speed) / speed

    side = block.cells[:, None], block.seam_slots
    end = [samples(x.h)[side] for x in (a, b)]
    uv = [samples(x.vel)[side] for x in (a, b)]
    base = bilinear([n[..., None] for n in end], uv)
    contact = [q + m[side] for q, m in zip(base, raw, strict=True)]
    info = SimpleNamespace(p=contact, z=end, h=[n[:, :2] for n in end])
    return info, {
        "speed": amp,
        "slope": slope,
        "jump": jump,
        "pass_screen": bool(amp <= 2 and slope <= 2 and jump <= 1),
    }


def segment(g, grids, a, b):
    pulses, record = bubble(g, grids, a, b)
    contacts = []
    limit = 0.0
    for block, x, y, solution in zip(grids, a.grids, b.grids, pulses, strict=True):
        info, scores = mesh(block, x, y, solution)
        record[block.reach.key] = scores
        contacts.append(info)
        limit = max(limit, x.speed, y.speed)
    record["jump"] = joined(*contacts, grids[0].normal, limit)
    record["screen"] = bool(
        record["closure"]
        and record["jump"] <= 1
        and record["bay"]["pass_screen"]
        and record["coast"]["pass_screen"]
    )
    return record


def report(rows):
    result = {
        "intervals": len(rows),
        "closure": sum(r["closure"] for r in rows),
        "screen": sum(r["screen"] for r in rows),
        "rejected": [r["at"] for r in rows if not r["screen"]],
    }
    result.update(
        {
            key + "_max": max(r[key] for r in rows)
            for key in (
                "cell",
                "ocean",
                "boundary",
                "independent",
                "stable",
                "dynamic",
                "gate",
                "pulse",
                "jump",
            )
        }
    )
    result.update({key: sum(r[key] for r in rows) for key in ("stable_count", "changing_count")})
    for name in ("bay", "coast"):
        result[name] = {
            key + "_max": max(r[name][key] for r in rows) for key in ("speed", "slope", "jump")
        }
        result[name]["pass"] = sum(r[name]["pass_screen"] for r in rows)
    return result


def run(g, limit=None):
    grids = Lifting(g, False), Lifting(g, True)
    rows = []
    prev = endpoint(g, grids, 0)
    status = Counter([prev.route])
    hourly = [prev.report | {"at": 0}]
    for i in range(1, len(g.clock[:limit])):
        current = endpoint(g, grids, i)
        status[current.route] += 1
        hourly.append(current.report | {"at": i})
        score = segment(g, grids, prev, current)
        rows.append(score | {"at": i})
        if i % 24 == 1 or not score["screen"]:
            print(
                i,
                score["screen"],
                score["cell"],
                score["coast"]["slope"],
                score["coast"]["jump"],
                flush=True,
            )
        prev = current
    from cones import summarize

    out = {
        "hours": len(hourly),
        "routes": dict(status),
        "active": {k: summarize(q) for k, q in populations(hourly, g).items()},
    }
    # Each interval belongs to the native group only where both endpoints did.
    mask = g.nsource[1 : len(hourly)]
    out["intervals"] = {"all": report(rows)}
    for name, keep in (("native", mask), ("continued", ~mask)):
        if keep.any():
            out["intervals"][name] = report([q for q, j in zip(rows, keep, strict=True) if j])
    return out


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
