"""A two-sided pressure response that admits changes at opposing contacts only."""

import numpy as np
from hourly import populations
from lifting import Lifting, lift, trace
from operators import diagnose, face_data, forcing
from project import Rejected, model, project
from receipts import parser, require, sources
from vector import vector_summary

from audit import save


def shear(block, i):
    c = block.reach
    vel = c.state[i, :2].T[c.mesh.tri]
    gradient = np.einsum("tni,tnj->tij", vel, block.grad)
    return float(np.linalg.norm(gradient, axis=(1, 2)).max())


def model_turn(g, f, ratio, relax=False):
    m = model(g, f, False)
    b = g.pair
    # Restore the prior absolute bounds before changing the preferred contact.
    low = m.lo[b] + m.F0
    high = m.hi[b] + m.F0
    opposing = (f.bay * f.coast < 0) if not relax else np.ones_like(f.bay, dtype=bool)
    cap = 1.01 * max(abs(f.speed).max(), abs(f.coast_speed).max())
    area = np.minimum(f.x.area[b], f.z.area)
    low[opposing] = -cap * area[opposing]
    high[opposing] = cap * area[opposing]
    if ratio != 1:
        rb = f.x.ds[b] / f.x.area[b]
        rc = f.z.ds / f.z.area * ratio
        m.k[f.a : f.a + f.d] /= ratio
        m.k[g.open] /= ratio
        m.k[b] = 1 / (rb + rc)
        m.F0 = (rb * f.bay + rc * f.coast) / (rb + rc)
        m.b = forcing(g, f, m.F0)
    m.lo[b] = low - m.F0
    m.hi[b] = high - m.F0
    return m


def turn(g, f, ratio):
    m = model_turn(g, f, ratio)
    step, status = project(g, m)
    F = m.F0 + step[g.pair]
    F[abs(F) < 1e-8] = 0.0
    step[g.pair] = F - f.bay
    return F, step, status


def diagnostics(g, f, F, delta):
    a = diagnose(g, f, F, delta)
    ratio = F / f.x.area[g.pair]
    reverse = ((f.speed[g.pair] * ratio < 0) & (abs(f.speed[g.pair]) > 0.1)) | (
        (f.coast_speed * F < 0) & (abs(f.coast_speed) > 0.1)
    )
    stopped = (abs(ratio) < 1e-8) & ((abs(f.speed[g.pair]) > 0.1) | (abs(f.coast_speed) > 0.1))
    forbidden = int((reverse & (f.bay * f.coast >= 0)).sum())
    active = abs(f.speed) > 0.1
    active[g.pair] = False
    prohibited = active & ((f.x.net + delta) * np.sign(f.speed) < -1e-7)
    return {
        "water": bool(a["closure"] and a["velocity"]),
        "turn": int(reverse.sum()),
        "stopped": int(stopped.sum()),
        "forbidden": forbidden + int(prohibited.sum()),
        "ocean": a["ocean"],
        "cell": a["cell"],
        "fast": a["fast"],
        "gate": a["gate"],
        "peak": a["peak"],
    }


def target(g, f, i, F, ratio, uniform):
    b, c, y, z, _ = trace(g, f, i, F)
    if uniform:
        return z + ((F - f.coast) / b.L)[:, None]
    rb = b.ds / f.x.area[g.pair]
    rc = ratio * c.ds / f.z.area
    mean = (rb[:, None] * y + rc[:, None] * z) / (rb + rc)[:, None]
    Q = (rb * f.bay + rc * f.coast) / (rb + rc)
    h = (b.h + c.h) * 0.5
    return mean + ((F - Q) / np.mean(h, axis=1) / b.L)[:, None] * np.column_stack((h, h.mean(1)))


def combine_turn(rows):
    v = vector_summary(rows)
    solved = [r for r in rows if "error" not in r]
    v.update({k + "_sum": sum(r[k] for r in solved) for k in ("turn", "stopped", "forbidden")})
    v.update(
        {
            k + "_max": max((r[k] for r in solved), default=0.0)
            for k in ("cell", "ocean", "gate", "fast", "peak")
        }
    )
    return v


def run(g, limit=None):
    grids = Lifting(g, False), Lifting(g, True)
    data = {key: [] for key in ("contact", "offset", "shear")}
    for i in range(len(g.clock[:limit])):
        f = face_data(g, i)
        ratio = (shear(grids[0], i) / shear(grids[1], i)) ** 2
        require(0 < ratio < np.inf, "unsupported shear")
        for modes, resistance in ((("contact", "offset"), 1.0), (("shear",), ratio)):
            try:
                F, delta, _ = turn(g, f, resistance)
                details = diagnostics(g, f, F, delta)
                for mode in modes:
                    q = target(g, f, i, F, resistance, mode == "offset")
                    result = lift(g, f, i, F, delta, grids, target_override=q) | details
                    result["screen"] &= bool(details["water"] and not details["forbidden"])
                    data[mode].append(result)
            except Rejected as e:
                for mode in modes:
                    data[mode].append({"error": str(e)})
        if i % 24 == 0:
            print(i, [r[-1].get("screen", r[-1].get("error")) for r in data.values()], flush=True)
    return {
        k: {mask: combine_turn(items) for mask, items in populations(values, g).items()}
        for k, values in data.items()
    }


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
