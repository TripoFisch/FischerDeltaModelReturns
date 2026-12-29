"""Allow a shared tangential endpoint displacement, alone or with interior freedom."""

from collections import Counter
from copy import copy
from unittest.mock import patch

import numpy as np

import profile_audit as audit
from inner_control import Interior, basis, grid
from shape_controls import Smooth
from velocities import POINTS, Field
from wave_fields import load, lock, read, save


def subrange(f, index):
    out = copy(f)
    for attr in ("h", "u", "correction"):
        setattr(out, attr, {i: v[index].copy() for i, v in getattr(f, attr).items()})
    out.rows = f.rows[index]
    out.size = len(out.rows)
    return out


def tangent_basis(f):
    axes = {}
    for edge, info in f.apertures.items():
        normal = info["mesh"]["normal"]
        tangent = np.array([-normal[1], normal[0]])
        for node in edge:
            axes[node] = None if node in axes else tangent
    return {k: v for k, v in axes.items() if v is not None}


def entries(f, axes):
    pts = np.vstack((POINTS, grid(40)))
    ref = np.zeros(f.size)
    fields = {}
    for cell in f.incident:
        t = Smooth(f, cell, "round")
        _, _, g, slopes = t.sample(pts, True)
        ref[t.usable] = np.maximum(ref[t.usable], audit.scalar_norm(g[t.usable]))
        offsets = {}
        for node in t.vertices:
            if node in axes:
                prev = f.correction[node]
                f.correction[node] = prev + axes[node]
                turn = Smooth(f, cell, "round").sample(pts, True)[3] - slopes
                offsets[node] = turn
                f.correction[node] = prev
        fields[cell] = (t.usable, slopes, offsets, basis(pts, t.grad))
    assert np.min(ref) > 0
    return fields, ref


def optimize(f, axes, fields, r, cap, variant):
    visible = [k for k, v in fields.items() if v[0][r]]
    values = {k: fields[k][1][r].copy() for k in visible}

    def peak(k):
        a = values[k].reshape(len(values[k]), 4)
        norms = np.einsum("ij,ij->i", a, a)
        p = int(norms.argmax())
        return np.sqrt(norms[p]), k, p

    def result():
        return dict(shift), {k: v.copy() for k, v in inside.items() if v.any()}

    peaks = {k: peak(k) for k in visible}
    shift = {k: 0.0 for k in axes}
    bound = {k: np.linalg.norm(f.correction[k][r]) for k in axes}
    inside = {k: np.zeros((6, 2)) for k in visible}
    regular = variant != "free"
    joint = variant == "joint"
    best = np.inf
    for step in range(201):
        magnitude, k, j = max(peaks.values())
        if magnitude < best:
            best = magnitude
            answer = result()
        if magnitude <= cap * (1 + 1.0e-10) or step == 200:
            break
        v = values[k][j] / magnitude
        _, _, offsets, c = fields[k]
        force = {n: np.sum(v * change[r, j]) for n, change in offsets.items()}
        extra = c[j] @ v.T if joint else np.zeros((6, 2))
        scale = np.sum(extra * extra) + sum(q * q for q in force.values())
        if scale < 1.0e-25:
            break
        alpha = (cap - magnitude) / scale
        updates = {}
        for node, q in force.items():
            x = shift[node] + alpha * q
            if regular:
                x = np.clip(x, -bound[node], bound[node])
            if x != shift[node]:
                updates[node] = x - shift[node]
            shift[node] = x
        changed = set()
        if joint:
            inside[k] += alpha * extra
            values[k] += np.einsum("kd,nkl->ndl", alpha * extra, c)
            changed.add(k)
        for other in visible:
            for node, d in updates.items():
                if node in fields[other][2]:
                    values[other] += d * fields[other][2][node][r]
                    changed.add(other)
        if not changed:
            break
        for other in changed:
            peaks[other] = peak(other)
    return best, step, answer


def solve(f, names):
    axes = tangent_basis(f)
    f.trial = {
        k: {int(cell): np.zeros((f.size, 6, 2)) for cell in f.incident} for k in names
    }
    shift = {k: {i: v.copy() for i, v in f.correction.items()} for k in names}
    reference = np.empty(f.size)
    count = {k: Counter() for k in names}
    for start in range(0, f.size, 36):
        sub = subrange(f, slice(start, start + 36))
        fields, ref = entries(sub, axes)
        reference[start : start + 36] = ref
        for index, old in enumerate(ref):
            ratio = (
                max(
                    audit.scalar_norm(v[1][index]).max()
                    for v in fields.values()
                    if v[0][index]
                )
                / old
            )
            if ratio <= 1.90:
                continue
            at = start + index
            for k in names:
                best, steps, (tangents, bubbles) = optimize(
                    sub, axes, fields, index, 1.90 * old, k
                )
                count[k]["active"] += 1
                count[k]["steps"] += int(steps)
                count[k]["reached"] += int(best <= 1.90 * old * (1 + 1.0e-10))
                for node, x in tangents.items():
                    shift[k][node][at] += x * axes[node]
                for cell, v in bubbles.items():
                    f.trial[k][int(cell)][at] = v
        del fields
    return shift, reference, count


def verify(f, name, ref, n):
    peak = np.zeros(f.size)
    speed = f.norm.copy()
    for cell in f.incident:
        t = Interior(f, cell, name)
        mask = t.usable
        for points in np.array_split(grid(n), max(1, n * n // 350)):
            _, v, _, grad = t.sample(points, True)
            peak[mask] = np.maximum(
                peak[mask], audit.scalar_norm(grad[mask]).max(axis=1)
            )
            speed[mask] = np.maximum(
                speed[mask], np.linalg.norm(v[mask], axis=2).max(axis=1)
            )
    return {
        "gradient": float((peak / ref).max()),
        "speed": float((speed / f.norm).max()),
        "failures": np.flatnonzero(peak > 2.0 * ref).tolist(),
    }


def run(meta, gridname, names):
    f = Field(*load(meta, gridname))
    base = f.correction
    shift, ref, counters = solve(f, names)
    out = {}
    for k in names:
        f.correction = shift[k]
        largest = max(
            np.linalg.norm(f.correction[n] - base[n], axis=1).max() for n in f.nodes
        )
        with patch.object(audit, "Triangle", Interior):
            result = audit.audit(f, k)
        answer = out[k] = {
            "max_change": float(largest),
            "counts": dict(counters[k]),
            "common": result,
            "passes": result["passes"],
        }
        for n in (40, 80):
            if n == 80 and not answer["passes"]:
                break
            fine = answer[str(n)] = verify(f, k, ref, n)
            answer["passes"] = bool(
                answer["passes"] and fine["gradient"] <= 2 and fine["speed"] <= 1.1
            )
        print(
            gridname,
            k,
            result["checks"],
            answer["40"]["gradient"],
            answer.get("80"),
            flush=True,
        )
    return out


def main():
    result = {"identity": lock("tangent")}
    keys = ["bounded", "free", "joint"]
    test = result["trial"] = run(read("wave")["trial"], "original", keys)
    carry = [k for k in keys if test[k]["passes"]]
    if carry:
        for name in ("original", "sleeve", "full"):
            result[name] = run(read("reserve-" + name)["reference"], name, carry)
    save("tangent", result)


if __name__ == "__main__":
    main()
