"""Check local volume, direction, smoothness and historical contact assignment."""

import sys
from collections import defaultdict

import numpy as np

from velocities import POINTS, E, Field, S, Triangle, U, W
from wave_fields import load, lock, read, save

OPTIONS = ("axis", "mean", "dynamic", "center")


def maximum(v):
    return float(np.max(v, initial=0.0))


def scalar_norm(v):
    return np.sqrt(np.sum(v * v, axis=(-2, -1)))


def audit(f, method):
    cells = sorted(f.cells) if method == "local" else sorted(f.incident)
    old = np.zeros(f.size)
    gradient = np.zeros(f.size)
    peak = f.norm.copy()
    records = []
    details = {}
    sides = defaultdict(dict)
    flow_error = 0.0
    old_miss = 0
    new_miss = 0
    index = 3 + 171
    for tid in cells:
        t = Triangle(f, tid, method)
        a = t.usable
        before, after, g, slope = t.sample(POINTS, True)
        for direction in (0, 1):
            step = 1.0e-4
            plus = t.sample(U + step * t.grad[:, direction])
            minus = t.sample(U - step * t.grad[:, direction])
            finite = (plus - minus) / (2.0 * step)
            error = maximum(abs(finite[a] - slope[a, :3, :, direction]))
            assert error < 1.0e-6, error
        n = scalar_norm(g)
        norm = scalar_norm(slope)
        old[a] = np.maximum(old[a], n[a])
        gradient[a] = np.maximum(gradient[a], norm[a].max(1))
        peak[a] = np.maximum(peak[a], np.linalg.norm(after[a], axis=2).max(1))
        mean_change = np.zeros(f.size)
        exact = midpoint = 0.0
        for j, (i, k) in enumerate(E):
            ss = slice(index + j * len(S), index + (j + 1) * len(S))
            nrm = t.normals[j]
            layer = t.h @ POINTS[ss].T
            original = before[:, ss, :]
            velocity = after[:, ss, :]
            correction = velocity - original
            delta = (correction @ nrm) * layer * t.width[j]
            integral = delta[:, 3:] @ W
            mean_change += integral
            # Compare values on the same physical edge, from smaller to larger node id.
            if t.vertices[i] > t.vertices[k]:
                order = np.r_[2, 1, 0, np.arange(len(S) - 1, 2, -1)]
                correction = correction[:, order, :]
                height = layer[:, order]
            else:
                height = layer
            sides[t.keys[j]][tid] = (correction, height, a)
            site = t.hash[j]
            if site is None:
                exact = max(exact, maximum(abs(integral[a])))
                midpoint = max(midpoint, maximum(abs(delta[a, 1])))
                old_miss += int(
                    ((abs(integral) > 1.0e-6) | (abs(delta[:, 1]) > 1.0e-6))[a].sum()
                )
                continue
            idx = site["index"]
            target = -f.targets[:, idx]
            now = velocity @ nrm
            total = (now * layer * t.width[j])[:, 3:] @ W
            mid = now[:, 1] * layer[:, 1] * t.width[j]
            mismatch = np.maximum(abs(mid - target), abs(total - target))
            active = a & (abs(target) > 1.0e-6)
            wrong_profile = active & ((now * target[:, None]).min(1) <= 0)
            failures = mismatch > 0.0001 + 0.00001 * abs(target)
            new_miss += int(failures[a].sum())
            flow_error = max(flow_error, maximum(mismatch[a]))
            turns = details[str(idx)] = {
                "support": int(a.sum()),
                "active": int(active.sum()),
                "profile_wrong": int(wrong_profile.sum()),
                "target_misses": int(failures[a].sum()),
            }
            for option in OPTIONS:
                velocity, valid = t.launch(j, option)
                wrong = active & valid & (target * velocity <= 0)
                turns[option] = {
                    "wrong": int(wrong.sum()),
                    "invalid": int((a & ~valid).sum()),
                    "first_rows": f.rows[wrong][:8].tolist(),
                }
        records.append(
            {
                "id": int(tid),
                "tested": int(a.sum()),
                "old_gradient_mean": float(scalar_norm(g)[a].mean())
                if a.any()
                else None,
                "gradient_mean": float(norm[a].mean()) if a.any() else None,
                "worst_vertex_check": error,
                "speed": maximum(np.linalg.norm(after[a], axis=2)),
                "old_integral": exact,
                "old_midpoint": midpoint,
                "assigned": maximum(abs(t.ledger[a])),
                "closure": maximum(abs(mean_change[a] - t.ledger[a])),
            }
        )
    # The existing shared nodal interpolant has zero normal and tangent jumps.
    normal = tangent = jump_velocity = 0.0
    shear = 0.0
    total_length = 0.0
    seen = 0
    for (a, b), images in sides.items():
        if len(f.filled[(a, b)]) < 2:
            continue
        assert len(f.filled[(a, b)]) == 2
        p, q = f.filled[(a, b)]
        if p not in images:
            p, q = q, p
        u, h, ok = images[p]
        if q in images:
            v, hh, active = images[q]
            ok = ok & active
            assert np.max(abs(h[ok] - hh[ok]), initial=0.0) < 1.0e-10
        else:
            v = 0.0
        diff = (u - v)[ok]
        jump_velocity = max(jump_velocity, maximum(np.linalg.norm(diff, axis=2)))
        along = f.xy[b] - f.xy[a]
        distance = np.linalg.norm(along)
        along /= distance
        across = np.array([along[1], -along[0]])
        jump = diff @ along
        normal = max(normal, maximum(abs((diff @ across) * h[ok])))
        tangent = max(tangent, maximum(abs(jump)))
        shear += float(distance * (jump[:, 3:] ** 2 @ W).sum())
        total_length += distance * len(diff)
        seen += 1
    locations = {
        k: {
            code: sum(v[k][code] for v in details.values())
            for code in ("wrong", "invalid")
        }
        for k in OPTIONS
    }
    checks = {
        "new_flux": new_miss == 0,
        "earlier": old_miss == 0,
        "sign": sum(v["profile_wrong"] for v in details.values()) == 0,
        "direction": locations["dynamic"]["wrong"]
        == locations["dynamic"]["invalid"]
        == 0,
        "normal": normal < 1.0e-6,
        "shear": tangent < 1.0e-6,
        "speed": maximum(peak / f.norm) <= 1.1,
        "gradient": maximum(gradient / np.maximum(old, 1.0e-15)) <= 2.0,
        "closure": max(v["closure"] for v in records) < 1.0e-6,
        "coverage": min(v["tested"] for v in records) == f.size,
    }
    return {
        "nodes": len(f.nodes),
        "edges": len(sides),
        "interior": seen,
        "cells": records,
        "mouths": details,
        "locations": locations,
        "old_misses": old_miss,
        "new_misses": new_miss,
        "flow_error": flow_error,
        "max_normal_transport_jump": normal,
        "max_tangent_jump": tangent,
        "max_velocity_jump": jump_velocity,
        "length_time_rms_tangent": float(np.sqrt(shear / total_length)),
        "integrated_squared_jump": shear,
        "max_speed_ratio": maximum(peak / f.norm),
        "old_peak_gradient": maximum(old),
        "peak_gradient": maximum(gradient),
        "max_gradient_ratio": maximum(gradient / np.maximum(old, 1.0e-15)),
        "checks": checks,
        "passes": all(checks.values()),
    }


def main(mode):
    assert mode in ("trial", "challenge")
    key = lock(mode)
    if mode == "trial":
        cases = {"original": read("wave")["trial"]}
        methods = ["local", "quadratic", "quartic"]
    else:
        first = read("trial")
        methods = ["local"] + [
            k
            for k in ("quadratic", "quartic")
            if first["cases"]["original"][k]["passes"]
        ]
        cases = {
            name: read("reserve-" + name)["reference"]
            for name in ("original", "sleeve", "full")
        }
    result = {"identity": key, "cases": {}}
    for name, meta in cases.items():
        z, m, c = load(meta, name)
        f = Field(z, m, c)
        table = result["cases"][name] = {}
        for design in methods:
            row = table[design] = audit(f, design)
            print(
                name,
                design,
                len(row["cells"]),
                row["locations"]["dynamic"],
                row["max_gradient_ratio"],
                row["max_tangent_jump"],
                row["checks"],
                flush=True,
            )
    save(mode, result)


if __name__ == "__main__":
    main(sys.argv[1])
