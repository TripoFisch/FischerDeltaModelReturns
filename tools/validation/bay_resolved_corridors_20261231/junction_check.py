"""Group pressure volumes once per network junction with branch checks."""

from pathlib import Path

import numpy as np
from acquire import ensure
from audit import save
from boundary_check import score
from boundary_map import catalogue, pressure
from check_bounds import projected
from corridor_flux import setup, simpson
from corridor_inputs import parser
from junction_shape import compounds, outline, registers, sweep
from regional_check import rms


def channel_rates(env, i):
    t = env.t
    j = t.next[i]
    width = 2 * np.linalg.norm(t.outward[i], axis=1)
    rows = []
    for item in env.cases:
        r = projected(item, env.c, env.z)
        h = env.data.fine.bed + r.z
        a, b = h[t.node[i]], h[t.node[j]]
        speed = -np.sum(r.velocity[t.cell[i]] * t.outward[i], axis=1) * 2 / width
        area = width * (a + b) * 0.5
        # Exact integral of sqrt(gh) on the original affine depth trace.
        wave = (
            width * np.sqrt(9.81) * (2 / 3) * (a + b + np.sqrt(a * b)) / (np.sqrt(a) + np.sqrt(b))
        )
        rows.append([area, speed, wave])
    return np.stack(rows).transpose(1, 0, 2)


def test(env, c, chains, item):
    faces = item.edges
    i = np.concatenate([chains[j] for j in faces])
    branch = np.concatenate([np.full(len(chains[j]), c.ids[j]) for j in faces])
    area, u, wave = channel_rates(env, i)
    original = area * u
    target = c.pair.target[:14, item.columns]

    def combine(q):
        return np.column_stack([q[:, branch == j].sum(1) for j in item.columns])

    reference = combine(original)
    controls = []
    outer = np.concatenate([np.full(len(chains[j]), j) for j in faces])
    for k in faces:
        Q = original[:, outer == k].sum(1)
        controls.append(
            {
                "face": int(c.index[k]),
                "channel": int(c.labels[c.ids[k]]),
                "average_m3_s": float(Q.mean()),
                "rms_m3_s": rms(Q),
                "min_m3_s": float(Q.min()),
                "max_m3_s": float(Q.max()),
            }
        )
    alternatives = {}
    for key, weight in [("uniform", area), ("long_wave", wave)]:
        for grouped in (False, True):
            row = original.copy()
            if grouped:
                delta = target.sum(1) - row.sum(1)
                row += weight * (delta / weight.sum(1))[:, None]
            else:
                for col, k in enumerate(item.columns):
                    use = branch == k
                    w = weight[:, use]
                    row[:, use] += w * ((target[:, col] - reference[:, col]) / w.sum(1))[:, None]
            residual = combine(row) - target
            speed = row / area
            closure = float(np.max(abs(residual.sum(1))))
            ensure(
                closure < 1e-6 and (grouped or np.max(abs(residual)) < 1e-6),
                "wrong signed terminal flow",
            )
            change = speed - u
            alternatives[key + ("_terminal" if grouped else "_branch")] = {
                "max_terminal_error_m3_s": closure,
                "max_route_error_m3_s": float(np.max(abs(residual))),
                "rms_route_error_m3_s": rms(residual),
                "max_change_m_s": float(np.max(abs(change))),
                "kinetic_norm_m_s": float(np.sqrt(np.average(change**2, weights=area))),
                "active_reversals": int(
                    np.sum((u * speed < 0) & (abs(u) > 0.1) & (abs(speed) > 0.1))
                ),
                "large_changes": int(np.sum(abs(change) > 0.1 + 0.1 * abs(u))),
                "contacts": int(change.size),
            }
    return {"raw": score(reference, target), "components": controls, "alternatives": alternatives}


def report(env):
    c = catalogue(env, env.a.delta.resolve())
    reg = registers(env, c)
    arcs, inventory = outline(env, c, reg)
    sets = compounds(env, c, reg, arcs)
    ts, local, storage = pressure(env, c, sets)
    selected = np.concatenate([group.edges for group in sets])
    scope, extra = sweep(env, selected, arcs)
    results = []
    for j, group in enumerate(sets):
        shift = extra[group.edges].sum(0)
        verified = bool(np.isfinite(shift).all())
        src = -simpson(local[:, j])
        supplied = c.pair.target[:14, group.columns].sum(1)
        requested = (supplied[:-1] + supplied[1:]) * 0.5
        samples = {}
        for method in ["linear", "element"]:
            ids = group.vertices
            needed = simpson(ts[method][:, ids].sum(1) - local[:, j]) + storage[:, ids].sum(1)
            samples[method] = {
                "source_implied": score(src, needed),
                "river_implied": score(requested, needed),
                "with_storage": score(requested, needed + shift) if verified else None,
                "mean_required_m3_s": float(needed.mean()),
            }
        results.append(
            {
                "junction": group.terminal,
                "channels": group.names,
                "shared": group.uncertain.tolist(),
                "supported_sweep": verified,
                "storage_rms_m3_s": rms(shift) if verified else None,
                "direct": score(requested, src),
                "intervals": samples,
                "instant": test(env, c, arcs, group),
            }
        )
    return {
        "stages": len(env.cases),
        "inventory": inventory,
        "registered": reg,
        "footprints": scope,
        "results": results,
    }


if __name__ == "__main__":
    p = parser()
    p.add_argument("--delta", required=True, type=Path)
    p.add_argument("--arcs", required=True, type=Path)
    a = p.parse_args()
    save(a.out, report(setup(a)))
