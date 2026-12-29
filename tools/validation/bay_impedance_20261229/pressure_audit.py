"""Independent face, velocity and pressure-equation audits of the moving shoreline."""

from __future__ import annotations

import gc
from collections import Counter
from time import perf_counter

import numpy as np
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

from pressure_space import Core, Reduced
from wave_fields import WET, load, lock, read, save, tide

METHODS = (
    "direct",
    "stale",
    "scale",
    "boundary",
    "scaled",
    "iterate",
    "degree0",
    "degree1",
    "degree2",
)


def pulse(meta):
    return [site for row in meta["routes"].values() for site in row["ends"]]


def local_speed(z, sites, velocity):
    out = []
    for event in sites:
        face = event["mesh"]
        vector = face["weights"] @ velocity[z.tri[face["cell"]]]
        out.append(vector @ face["normal"])
    return np.array(out)


def flow_error(core, level, candidate, target):
    q = core.ambient(candidate, level)
    miss = abs(q - target)
    strict = miss > (0.0001 + 0.00001 * abs(target))
    actual = miss > (0.01 + 0.000002 * abs(target))
    return {
        "strict": int(strict.sum()),
        "released": int(actual.sum()),
        "flow": float(miss.max()),
        "new_flow": float(miss[-6:].max()),
        "sum_squared": float(miss @ miss),
    }


def speed(z, sites, reference, v, q, strong):
    norm = np.linalg.norm(v, axis=1)
    peak = np.linalg.norm(reference, axis=1).max()
    vu = local_speed(z, sites, v)
    ref = local_speed(z, sites, reference)
    diff = np.linalg.norm(reference - v, axis=1)
    wrong = (vu * q >= 0.0) & (abs(q) > 1.0e-6)
    baseline = (ref * q >= 0.0) & (abs(q) > 1.0e-6)
    return {
        "rms": float(np.sqrt(np.mean(diff**2))),
        "max": float(diff.max()),
        "peak": float(norm.max()),
        "ratio": float(norm.max() / max(1.0e-12, peak)),
        "wrong": int(wrong.sum()),
        "strong_wrong": int((wrong & (abs(q) > strong)).sum()),
        "introduced": int((wrong & ~baseline).sum()),
        "strong_introduced": int((wrong & ~baseline & (abs(q) > strong)).sum()),
    }


def volume(z, boundary, correction, level):
    face = edge_flux(z, boundary, correction[:, 0], correction[:, 1], level)
    return float(abs(face.sum()))


def totals(samples, code):
    sums = (
        "strict",
        "released",
        "wrong",
        "strong_wrong",
        "introduced",
        "strong_introduced",
    )
    worst = (
        "rms",
        "max",
        "peak",
        "ratio",
        "flow",
        "new_flow",
        "volume",
        "residual",
        "iterations",
    )
    if not samples:
        return {}
    a = [v for _, v in samples]
    counts = {k: int(sum(v[k] for v in a)) for k in sums}
    peak = {k: max(v[k] for v in a) for k in worst}
    peak_at = {
        k: int(samples[max(range(len(a)), key=lambda i: a[i][k])][0]) for k in worst
    }
    controls = {
        "published": not counts["released"],
        "strict": not counts["strict"],
        "domain": peak["volume"] < 0.01,
        "speed": peak["ratio"] <= 1.1 and peak["rms"] < 0.001 and peak["max"] < 0.01,
        "residual": peak["residual"] <= (1.0e-7 if code == "iterate" else 0.001),
        "potential": code not in ("scale", "scaled"),
    }
    return {
        "samples": len(a),
        "counts": counts,
        "maxima": peak,
        "row": peak_at,
        "flow_rmse": float(np.sqrt(sum(v["sum_squared"] for v in a) / (len(a) * 31))),
        "criteria": controls,
        "pass": all(controls.values()),
    }


def check_method(core, meta, c, code, seconds, baseline, reduced=None):
    z = core.z
    sites = pulse(meta)
    assert [x["index"] for x in sites] == list(range(25, 31))
    stronger = np.max(abs(z.q[:97:4, -6:]), axis=0) * 0.1
    edges = edge_normals(z, core.trace.edges)
    fallback = Counter()
    valid = []
    costs = 0.0
    for j, row in enumerate(c.rows):
        reference = c.ref[j]
        if not np.isfinite(reference).all():
            fallback["unsupported"] += 1
            continue
        level, u = tide(c, j)
        h = z.depth + level
        target = z.q[row]
        start = perf_counter()
        if code == "direct":
            value = reference
            iters = 0
            res = 0.0
        elif h.min() < WET:
            fallback["carrier depth below 0.1 m"] += 1
            continue
        else:
            flow = target - core.ambient(u, level)
            try:
                p, corrected, rate, iters = core.lift(code, c.a[j], h, flow, reduced)
            except (ArithmeticError, ValueError, np.linalg.LinAlgError) as exc:
                fallback[type(exc).__name__ + " " + str(exc)] += 1
                continue
            value = np.asarray(u + corrected.T, dtype=np.float32)
            costs += perf_counter() - start
            b = core.B @ rate
            free = core.instant(c.a[j]) @ p - b
            res = float(np.linalg.norm(free) / max(np.linalg.norm(b), 1.0e-12))
        v = value.astype(float)
        support = flow_error(core, level, v, target)
        state = speed(z, sites, reference.astype(float), v, target[-6:], stronger)
        extra = {
            "iterations": iters,
            "volume": volume(z, edges, v - u, level),
            "residual": res,
        }
        valid.append((row, {**support, **state, **extra}))
    result = totals(valid, code)
    result["fallback"] = dict(fallback)
    if code != "direct":
        row = {"loop": costs, "setup": seconds}
        # Fallback work uses the reference mean cost, explicitly a projection.
        if valid:
            per = costs / len(valid)
            available = baseline["matched"]
            dt = baseline["native_seconds"] / max(1, available)
            projected = costs + seconds + (available - len(valid)) * dt
            row.update(
                per=per,
                projected_s=projected,
                projected_s603=seconds
                + 603 * (projected - seconds) / max(1, available),
                speedup=baseline["native_seconds"] / projected,
            )
        result["seconds"] = row
    return result


def compare(meta, name, codes, verify):
    z, source, c = load(meta, name)
    t = perf_counter()
    core = Core(z, c)
    start = perf_counter() - t
    summary = {"core_seconds": start, "algorithms": {}}
    if verify:
        summary["unit_impulse_error"] = core.impulse_check()
        assert summary["unit_impulse_error"] < 1.0e-6
    for code in codes:
        reduced = None
        setup = start
        if code.startswith("degree"):
            t = perf_counter()
            reduced = Reduced(core, int(code[-1]))
            setup += perf_counter() - t
        result = check_method(core, source, c, code, setup, meta["direct"], reduced)
        if reduced:
            result["basis"] = reduced.meta
        summary["algorithms"][code] = result
        print(
            name,
            code,
            result.get("samples"),
            result.get("pass"),
            result["fallback"],
            f"{result.get('maxima', {}).get('residual', -1):.3g}",
            f"{result.get('seconds', {}).get('speedup', 0.0):.3g}",
            flush=True,
        )
        del reduced
        gc.collect()
    return summary


def main():
    key = lock("development")
    meta = read("wave")["trial"]
    result = compare(meta, "original", METHODS, True)
    ready = [
        name
        for name, v in result["algorithms"].items()
        if name.startswith("degree") and v.get("pass") and not v["fallback"]
    ]
    save(
        "development",
        {
            "identity": key,
            "result": result,
            "eligible": ready,
            "transfer": ready[0] if ready else "degree2",
        },
    )


if __name__ == "__main__":
    main()
