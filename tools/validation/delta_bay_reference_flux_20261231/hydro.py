"""Independent constraints for routing only the proposed change, without a shoreline leak."""

import numpy as np
from face import div
from native import require
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve


def pressure(g, rhs, k):
    """Potential on the wet cell graph with a zero exterior head increment."""
    require(np.isfinite(k).all() and (k >= 0).all(), "invalid conductance")
    A = g.B @ diags(k) @ g.B.T
    p = spsolve(A.tocsc(), rhs)
    require(np.isfinite(p).all(), "disconnected wet domain")
    return g.B.T @ p


def unconstrained(g, x, z, rhs):
    k = div(x.area, x.ds)
    resistance = x.ds[g.pair] * z.area + z.ds * x.area[g.pair]
    k[g.pair] = div(x.area[g.pair] * z.area, resistance)
    return k * pressure(g, rhs, k)


def reciprocal_factors(v, f):
    p, n = v.q.T
    q = v.net + f
    disc = np.hypot(q, 2 * np.sqrt(p * n))
    plus = np.where(q >= 0, div(q + disc, 2 * p, 1.0), div(2 * n, disc - q, 1.0))
    minus = np.where(q <= 0, div(-q + disc, 2 * n, 1.0), div(2 * p, disc + q, 1.0))
    bad = (
        ((plus <= 0) & (p > 0))
        | ((minus <= 0) & (n > 0))
        | ((p == 0) & (q > 0))
        | ((n == 0) & (q < 0))
    )
    bad &= abs(f) > 1e-14
    factors = np.column_stack((plus, minus))
    factors[bad] = 1.0
    return factors, bad


def uniform(v, f):
    du = div(f, v.area)
    new = v.n + du[:, None]
    high = np.hypot(new, v.tan).max(1)
    low = v.n.min(1)
    top = v.n.max(1)
    opposite = (
        ((top > 0) & (low + du < 0) & (du < 0)) | ((low < 0) & (top + du > 0) & (du > 0))
    ) & (abs(du) > 1.0e-12)
    return {
        "opposed": int(opposite.sum()),
        "unserved": int(((v.area == 0) & (abs(f) > 1e-10)).sum()),
        "peak": float(high.max()),
        "worst": float(abs(du).max()),
        "energy": float(np.sum(v.ds * (2 * v.net * du + v.area * du**2))),
        "critical": int(new_critical(v, high)),
    }


def new_critical(v, speed):
    limit = np.sqrt(9.81 * np.maximum(v.h.min(1), 0.0))
    return ((v.peak < limit) & (speed >= limit)).sum()


def scaled(v, ratio, bad=None):
    change = ratio - 1.0
    du = v.n * np.where(v.n >= 0, change[:, 0, None], change[:, 1, None])
    new = v.n + du
    hi = np.hypot(new, v.tan).max(1)
    return {
        "opposed": int(np.any((ratio <= 0) & (v.q > 0), axis=1).sum()),
        "unserved": 0 if bad is None else int(bad.sum()),
        "peak": float(hi.max()),
        "worst": float(abs(du).max()),
        "energy": float(np.sum(v.ds[:, None] * v.e * (ratio**2 - 1))),
        "critical": int(new_critical(v, hi)),
    }


def record(g, x, z, inlet, change, rhs, flow, checks):
    seam = flow[g.pair]
    error = g.B @ flow - rhs
    energy = sum(float(v.kinetic @ v.ds) for v in (x, z, inlet))
    actual = max(v.peak.max() for v in (x, z, inlet))
    inlet_ratio = 1.0 + div(change, inlet.q)
    rows = [*checks, scaled(inlet, inlet_ratio)]
    return {
        "cell_max": float(abs(error).max()),
        "inlet_m3_s": float(rhs.sum()),
        "missing_ocean_m3_s": float(flow[g.open].sum() - rhs.sum()),
        "missing_seam_m3_s": float(seam.sum() - rhs.sum()),
        "max_normal_displacement": max(d["worst"] for d in rows),
        "peak": max(d["peak"] for d in rows),
        "original_peak": float(actual),
        "relative_peak": max(d["peak"] for d in rows) / float(actual),
        "opposed": sum(d["opposed"] for d in rows),
        "unsupported": sum(d["unserved"] for d in rows),
        "critical": sum(d["critical"] for d in rows),
        "energy_input": energy,
        "energy_delta": sum(d["energy"] for d in rows),
        "inherited_seam_m3_s": float((x.net[g.pair] - z.net).sum()),
        "inherited_seam_rms_per_face": float(np.sqrt(np.mean((x.net[g.pair] - z.net) ** 2))),
    }


def trials(g, i):
    x, z, inlet, c, b = g.read(i)
    f = unconstrained(g, x, z, b)
    simple = record(g, x, z, inlet, c, b, f, [uniform(x, f), uniform(z, f[g.pair])])
    a, aa = reciprocal_factors(x, f)
    d, dd = reciprocal_factors(z, f[g.pair])
    primary = (a - 1.0) * x.q
    alternate = (d - 1.0) * z.q
    restored = primary[:, 0] - primary[:, 1]
    r = record(g, x, z, inlet, c, b, restored, [scaled(x, a, aa), scaled(z, d, dd)])
    r["seam_after_fallback"] = float(
        np.max(abs(restored[g.pair] - alternate[:, 0] + alternate[:, 1]))
    )
    return [simple, r]


def overview(rows):
    def column(k):
        return np.array([r[k] for r in rows])

    result = {"hours": len(rows)}
    for k in (
        "cell_max",
        "missing_ocean_m3_s",
        "missing_seam_m3_s",
        "max_normal_displacement",
        "peak",
        "relative_peak",
        "seam_after_fallback",
        "roundoff_m3_s",
        "iterations",
    ):
        if k in rows[0]:
            result[k] = float(np.max(abs(column(k))))
    for k in ("critical", "opposed", "unsupported"):
        col = column(k)
        result[k] = int(col.sum())
        result[k + "_hours"] = int((col > 0).sum())
    result["prior_seam_net_rms_m3_s"] = float(np.sqrt(np.mean(column("inherited_seam_m3_s") ** 2)))
    result["prior_seam_per_face_rms_m3_s"] = float(
        np.sqrt(np.mean(column("inherited_seam_rms_per_face") ** 2))
    )
    result["energy_ratio"] = float(
        1.0 + column("energy_delta").sum() / column("energy_input").sum()
    )
    result["maximum_hourly_energy_ratio"] = float(
        1.0 + np.max(column("energy_delta") / column("energy_input"))
    )
    result["peak_ratio"] = float(column("peak").max() / column("original_peak").max())
    result["pass"] = bool(
        result["peak_ratio"] <= 1.01
        and result["energy_ratio"] <= 1.01
        and max(
            result.get(k, 0.0)
            for k in ("cell_max", "missing_ocean_m3_s", "missing_seam_m3_s", "seam_after_fallback")
        )
        < 0.01
        and not any(result[k] for k in ("critical", "opposed", "unsupported"))
    )
    return result


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    from graph import WetGraph

    from audit import save

    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--steps", type=int, default=336)
    a = p.parse_args()
    g = WetGraph(a.source)
    runs = [trials(g, i) for i in range(a.steps)]
    result = {
        k: overview(rows)
        for k, rows in zip(("uniform", "reciprocal"), zip(*runs, strict=True), strict=True)
    }
    save(a.output, result)
    print(result)
