"""Separate true external contacts, unsupported spans and pressure-only diagnostics."""

from pathlib import Path

import numpy as np
from acquire import ensure
from audit import save
from boundary_map import catalogue, groups, match, pressure
from corridor_flux import setup, simpson
from corridor_inputs import parser
from dual_geometry import allocate, exact_area, overlap
from dual_geometry import groups as owners
from regional_check import rate, rms


def score(values, ref):
    err = values - ref
    q = err.sum(1) if err.ndim == 2 else err
    return {
        "mean_m3_s": float(np.mean(q)),
        "rms_m3_s": rms(q),
        "local_rms_m3_s": rms(err),
        "peak_m3_s": float(abs(q).max()),
    }


def paired(env, c):
    q = match(env, c)
    regions = {}
    for tag, selected in {
        "all": np.ones(len(c.labels), bool),
        "complete": c.complete,
        "exact": c.full,
    }.items():
        current = {}
        if not selected.any():
            continue
        for name, val in q.items():
            if tag == "all" and name not in ("archive", "projected"):
                continue
            current[name] = score(val[:, selected], c.pair.target[:14, selected])
        regions[tag] = {
            "crossings": [int(k) for k, yes in zip(c.labels, selected, strict=True) if yes],
            "tests": current,
        }
    return regions


def identified(env, c, sets, ts, local, storage):
    tests = []
    for j, item in enumerate(sets):
        take = item.vertices
        sign = simpson(local[:, j])
        target = c.pair.target[:14, item.columns].sum(1)
        imposed = 0.5 * (target[:-1] + target[1:])
        out = {}
        for mode in ("linear", "element"):
            volume = storage[:, take].sum(1)
            implied = simpson(ts[mode][:, take].sum(1) - local[:, j]) + volume
            out[mode] = {
                "required_rms_m3_s": rms(implied),
                "source": score(-sign, implied),
                "network": score(imposed, implied),
                "mean_implied_in_m3_s": float(implied.mean()),
            }
        tests.append(
            {
                "contacts": item.names,
                "vertices": item.vertices.tolist(),
                "shared": item.uncertain.tolist(),
                "source_vs_network": score(-sign, imposed),
                "budget": out,
            }
        )
    return tests


def implicit(env, ts, storage):
    t = env.t
    out = {}
    for name in ("upstream", "bank"):
        pick = getattr(env.shore, name)
        subset = np.unique(np.r_[t.node[pick], t.node[t.next[pick]]])
        q = ts[name][:, subset]
        other = ts["element"][:, subset] - q
        volume = storage[:, subset]
        target = simpson(other) + volume
        keep = target[1:]
        subset_tests = {
            "current_projection": -q[2:-1:2],
            "interior_only": other[2:-1:2],
            "previous_storage": other[2:-1:2] + volume[:-1],
        }
        checks = {}
        for key, v in subset_tests.items():
            ensure(v.shape == keep.shape, "different forecast horizons")
            checks[key] = dict(**score(v, keep), area_rms_m_h=rate(v - keep, t.dual_area[subset]))
        out[name] = {
            "contacts": int(pick.sum()),
            "vertices": len(subset),
            "intervals": len(keep),
            "required_net_rms_m3_s": rms(keep.sum(1)),
            "tests": checks,
        }
    return out


def support(env, c, ts, storage):
    t = env.t
    G, _ = owners(env, "original")
    g = allocate(env, G, overlap(env), exact_area(env))
    mouth = np.zeros(len(t.degree), bool)
    mouth[np.unique(c.nodes[c.exact])] = True
    provisional = np.zeros_like(mouth)
    i = env.shore.upstream
    provisional[t.node[i]] = True
    provisional[t.node[t.next[i]]] = True
    labels = np.select(
        [~g.boundary, mouth, c.incident, provisional],
        ["interior", "exact_delta", "other_delta", "provisional"],
        default="other_outer",
    )
    result = {}
    for name in ("basin_pablo", "basin_south", "basin_central", "basin_suisun", "bay_all"):
        use = g.masks[name] & g.complete
        panel = {}
        for mode in ("linear", "element"):
            mismatch = simpson(ts[mode]) + storage
            square = np.sum(mismatch**2, axis=0) / g.area
            total = float(np.sum(square[use]))
            row = {}
            for key in np.unique(labels[use]):
                m = use & (labels == key)
                row[str(key)] = {
                    "count": int(m.sum()),
                    "share": float(np.sum(square[m]) / total),
                    "area_km2": float(g.area[m].sum() / 1.0e6),
                    "rms_m_h": rate(mismatch[:, m], g.area[m]),
                    "rms_net_m3_s": rms(mismatch[:, m].sum(1)),
                }
            high = np.argsort(-square * use)[:10]
            panel[mode] = {
                "components": row,
                "peaks": [
                    {
                        "node": int(k),
                        "role": str(labels[k]),
                        "share": float(square[k] / total),
                        "area_m2": float(g.area[k]),
                        "contact": bool(c.incident[k]),
                        "provisional": bool(provisional[k]),
                    }
                    for k in high
                ],
            }
        result[name] = panel
    return result


def report(env, extra):
    c = catalogue(env, extra)
    compounds = groups(env, c)
    ts, local, vol = pressure(env, c, compounds)
    return {
        "edges": c.roles,
        "paired": paired(env, c),
        "groups": identified(env, c, compounds, ts, local, vol),
        "checks": implicit(env, ts, vol),
        "pressure": support(env, c, ts, vol),
    }


if __name__ == "__main__":
    p = parser()
    p.add_argument("--delta", required=True, type=Path)
    a = p.parse_args()
    save(a.out, report(setup(a), a.delta.resolve()))
