"""Bimmen -> downstream: the measured Bimmen curve sent down a reach by the
engine's own parcel physics, through the Python bindings (crates/fdmr-py,
#127): fdmr_math::parcel::reach_arrivals, which takes each parcel through
storage_step (dead_zone_switch, DEAD_ZONE_EXCHANGE) and step_shear
(shear_profile_c, lateral mixing by Deng et al.'s law, transverse_mixing,
ref:deng2001, #145; reflected at the banks) in the
order the river tracer does (crates/fdmr-compute river.rs). A parcel in the
flow enters groyne-field storage at DEAD_ZONE_EXCHANGE (1/s) and leaves at
that rate over beta, the dead-zone ratio, coming back anywhere across the
flow. Prints the arrival curve's moments and peak, with and without storage,
to compare with the measured downstream curve.

Only the release times (drawn from the measured Bimmen curve) and the
moments of the curves are worked out here; the physics is the engine's.

Usage:
  python simulate.py                 both June 1991 reaches, as the README's table
  python simulate.py --write         and write them to results.json
  python simulate.py --check         fail if results.json is not what the engine gives now
  python simulate.py FIG.json BETA L U W DEPTH USTAR
"""
import json
import sys
from pathlib import Path

import numpy as np

import fdmr_py

HERE = Path(__file__).resolve().parent
G = 9.81

# The June 1991 reaches (van Mazijk 1996, ref:vanmazijk1996). Distances from
# Rhine km: Bimmen 865.02, Vuren (Waal) 951.8, Hagestein (Lek) 946.5. Flow
# velocities: Table 4.4.10, 1.082 m/s on the Waal and 0.70 m/s on the Lek.
# Dead-zone ratios: Table 4.4.10, 0.2756 and 0.1715. Widths, slopes and
# Chezy coefficients: the sourced channels in regions/rhine-meuse/region.toml
# (Waal 260 m, 1.1e-4, C 45; Nederrijn-Lek 130 m, 1.26e-4, C 42); the depth is
# the one Chezy gives at that velocity, d = (U/C)^2 / S, and u* = sqrt(g d S).
REACHES = {
    "Waal, fit": ("fig_4_4_20_bimmen_vuren.json", 0.2756, 86_780.0, 1.082, 260.0, 45.0, 1.1e-4),
    "Lek, held out": ("fig_4_4_21_bimmen_hagestein.json", 0.1715, 81_480.0, 0.70, 130.0, 42.0, 1.26e-4),
}


def curve(pts):
    pts = sorted(pts)
    ts, ps = [], []
    for t, p in pts:
        if ts and t - ts[-1] < 0.02:
            ps[-1] = max(ps[-1], p)
        else:
            ts.append(t)
            ps.append(max(p, 0.0))
    return np.array(ts), np.array(ps)


def moments(g, c):
    m0 = np.trapezoid(c, g)
    mean = np.trapezoid(g * c, g) / m0
    var = np.trapezoid((g - mean) ** 2 * c, g) / m0
    sk = np.trapezoid((g - mean) ** 3 * c, g) / m0 / var**1.5
    return m0, mean, var**0.5, sk, float(c.max()), float(g[c.argmax()])


def run(t_in, p_in, L, U, W, d, ustar, beta, n=40_000, dt=60.0, seed=7):
    """The arrival curve at L, days: (bin centres, counts)."""
    # Release times drawn from the Bimmen curve (flux-weighted: concentration x constant flow).
    rng = np.random.default_rng(seed)
    g = np.arange(t_in[0], t_in[-1], 0.001)
    w = np.interp(g, t_in, p_in)
    t0 = rng.choice(g, size=n, p=w / w.sum()) * 86400
    eps = fdmr_py.transverse_mixings([U], [W], [d], [ustar])[0]
    arrive = np.array(fdmr_py.reach_arrivals(t0.tolist(), L, U, W, eps, beta, dt, 13 * 86400.0, seed))
    days = arrive[np.isfinite(arrive)] / 86400
    h, e = np.histogram(days, bins=np.arange(5, 13, 0.02))
    return (e[:-1] + e[1:]) / 2, h.astype(float)


def measured(path):
    d = json.load(open(path))
    bim = curve([(t, p) for t, p in d["squares"] if t < 8.4])
    down = curve([(t, p) for t, p in d["crosses"] if t > 6.7])
    return bim, down


def compare(path, beta, L, U, W, depth, ustar):
    """Rows (run, centroid d, spread d, skew, peak d, shape RMSE 1/d): measured, no storage, storage."""
    bim, down = measured(path)
    grid = np.arange(down[0][0], down[0][-1], 0.002)
    md = moments(grid, np.interp(grid, *down))
    rows = [("measured", md[1], md[2], md[3], md[5], None)]
    for label, b in (("no storage", 0.0), (f"storage, a = {fdmr_py.DEAD_ZONE_EXCHANGE:.0e}", beta)):
        g, h = run(*bim, L, U, W, depth, ustar, b)
        m = moments(g, h)
        meas = np.interp(g, down[0], down[1], left=0.0, right=0.0)
        rmse = float(np.sqrt(np.mean((h / np.trapezoid(h, g) - meas / np.trapezoid(meas, g)) ** 2)))
        rows.append((label, m[1], m[2], m[3], m[5], rmse))
    return rows


def hydraulics(U, C, S):
    depth = (U / C) ** 2 / S
    return depth, (G * depth * S) ** 0.5


RESULTS = HERE / "results.json"
KEYS = ("run", "centroid_d", "spread_d", "skew", "peak_d", "shape_rmse_per_d")


def results():
    """Every reach's rows, rounded as the README prints them: what results.json holds."""
    out = {}
    for reach, (fig, beta, L, U, W, C, S) in REACHES.items():
        depth, ustar = hydraulics(U, C, S)
        rows = compare(HERE / fig, beta, L, U, W, depth, ustar)
        out[reach] = [dict(zip(KEYS, (label, round(c, 3), round(sd, 3), round(sk, 2), round(pk, 2),
                                      None if r is None else round(r, 3))))
                      for label, c, sd, sk, pk, r in rows]
    return {"engine": "fdmr_math::parcel::reach_arrivals (fdmr_py), 40,000 parcels, dt 60 s, seed 7",
            "reaches": out}


def table(res):
    out = ["| Reach | Run | Centroid (d) | Spread (d) | Skew | Peak (d) | Shape RMSE (1/d) |",
           "|---|---|---|---|---|---|---|"]
    for reach, rows in res["reaches"].items():
        for i, r in enumerate(rows):
            e = "" if r["shape_rmse_per_d"] is None else f"{r['shape_rmse_per_d']:.3f}"
            out.append(f"| {reach if i == 0 else ''} | {r['run']} | {r['centroid_d']:.3f} | {r['spread_d']:.3f} "
                       f"| {r['skew']:+.2f} | {r['peak_d']:.2f} | {e} |")
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) == 1 or sys.argv[1] in ("--write", "--check"):
        res = results()
        print(table(res))
        text = json.dumps(res, indent=1) + "\n"
        if sys.argv[1:] == ["--write"]:
            RESULTS.write_text(text, encoding="utf-8")
        elif sys.argv[1:] == ["--check"]:
            old = RESULTS.read_text(encoding="utf-8") if RESULTS.exists() else ""
            if old != text:
                print(text)
                sys.exit(f"{RESULTS.name} is not what the engine gives now: run simulate.py --write")
    else:
        beta = float(sys.argv[2])
        L, U, W, depth, ustar = (float(v) for v in sys.argv[3:8])
        for label, c, sd, sk, pk, rmse in compare(sys.argv[1], beta, L, U, W, depth, ustar):
            tail = "" if rmse is None else f", shape RMSE {rmse:.3f} /d"
            print(f"{label}: centroid {c:.3f} d, sd {sd:.3f}, skew {sk:+.2f}, peak at {pk:.2f} d{tail}")
