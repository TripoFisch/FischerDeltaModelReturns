"""Three Maryland streams' dye clouds through the engine's own parcel steps
(#31): the Monocacy River, Conococheague Creek and Antietam Creek, each with
three releases at the same sampling sites, 1967-1970 (Nordin and Sabol 1974,
ref:nordin1974; curves.json, hydraulics.toml).

What is tested is how a cloud spreads, not how fast it travels. For each
release the measured curve at the first site is sent down to each later site
by fdmr_math::parcel::reach_arrivals (through fdmr_py): the shear across the
channel with lateral mixing (#29) and dead-zone storage (#27), in the order the
river tracer takes them. The lateral mixing is the engine's law, Deng et al.'s
(fdmr_math::dispersion::transverse_mixing, ref:deng2001; #145), and beside it
Elder's 0.23 d u* (ref:fischer1966), the law before #145, so every release is
scored before and after. Each segment between two sites is a
uniform reach:
- its speed is the dye's own, the distance over the difference of the
  printed centroid times (with storage ratio beta, the water moves at that
  times 1 + beta, so the cloud keeps the measured speed);
- its width and depth are the means of the release's own current-meter
  measurements (Table 2), u* = sqrt(g d S) from the sites' slopes.

Storage is the one thing fitted (with the engine's law): a storage ratio beta per stream (a place
property; the exchange rate is the engine's DEAD_ZONE_EXCHANGE), chosen from
a grid on two releases and judged on the third, each release held out in
turn, against no storage. A curve is judged by its shape: the RMSE of the
unit-area curve, over the measured curve's peak (relative shape RMSE), with
the centroid, spread, skew and peak time beside it.

Usage:
  python simulate.py             print the tables
  python simulate.py --write     and write results.json
  python simulate.py --check     fail if results.json is not what the engine gives now
"""
import json
import sys
import tomllib
from pathlib import Path

import numpy as np

import fdmr_py

HERE = Path(__file__).resolve().parent
FT, MILE = 0.3048, 1609.344
PARCELS, DT, SEED = 4000, 300.0, 31
BETAS = [round(0.1 * k, 1) for k in range(11)]  # the grid beta is fitted on
# Each stream's three releases at the same sites (cases, ref:nordin1974
# Appendix A), and the sites they share.
STREAMS = {
    "Monocacy River, subreach D": {"cases": [6, 8, 9], "sites": [1, 2, 3, 4]},
    "Conococheague Creek": {"cases": [10, 11, 12], "sites": [1, 2, 3, 4]},
    "Antietam Creek": {"cases": [1, 2, 3], "sites": [1, 2, 3, 4]},
}
RESULTS = HERE / "results.json"
LAWS = ("Elder 0.23 d u* (before #145)", "Deng et al. 2001")  # the lateral mixing, before and after; the engine's is the last


def lateral(law, u, width, depth, ustar):
    """The lateral mixing, m2/s, by one of LAWS."""
    if law == LAWS[0]:
        return fdmr_py.ELDER_LATERAL * depth * ustar
    return fdmr_py.transverse_mixings([u], [width], [depth], [ustar])[0]


def load():
    curves = {c["case"]: c for c in json.loads((HERE / "curves.json").read_text(encoding="utf-8"))["cases"]}
    hyd = tomllib.loads((HERE / "hydraulics.toml").read_text(encoding="utf-8"))["site"]
    return curves, hyd


def site(case, k):
    return next(s for s in case["sites"] if s["site"] == k)


def unit_curve(t, c):
    t, c = np.asarray(t, float), np.clip(np.asarray(c, float), 0, None)
    return t, c / np.trapezoid(c, t)


def moments(t, c):
    m0 = np.trapezoid(c, t)
    mean = np.trapezoid(t * c, t) / m0
    var = np.trapezoid((t - mean) ** 2 * c, t) / m0
    return mean, var ** 0.5, np.trapezoid((t - mean) ** 3 * c, t) / m0 / var ** 1.5, float(t[np.argmax(c)])


def geometry(hyd, case):
    """The release's own measured width and depth, m (their means), and each site's slope."""
    rows = [h for h in hyd if h["case"] == case]
    meas = [h["measured"] for h in rows if "measured" in h]
    return (np.mean([m["B"] for m in meas]) * FT, np.mean([m["D"] for m in meas]) * FT,
            {h["site"]: h.get("slope") for h in rows})


def route(case, hyd, sites, beta, law=LAWS[-1]):
    """Predicted unit-area curves at each later site, from the first site's measured curve."""
    width, depth, slopes = geometry(hyd, case["case"])
    first = site(case, sites[0])
    t, c = unit_curve(first["time_hours"], first["conservative_ppb"])
    rng = np.random.default_rng(SEED)
    grid = np.linspace(t[0], t[-1], 2001)
    w = np.interp(grid, t, c)
    times = rng.choice(grid, size=PARCELS, p=w / w.sum()) * 3600.0
    out = {}
    for a, b in zip(sites, sites[1:]):
        sa, sb = site(case, a), site(case, b)
        length = (sb["distance_miles"] - sa["distance_miles"]) * MILE
        u = length / ((sb["centroid_hours"] - sa["centroid_hours"]) * 3600.0) * (1 + beta)
        s = np.mean([slopes[x] for x in (a, b) if slopes.get(x) is not None]) / 1000.0  # case 10 site 1 has none
        eps = lateral(law, u, width, depth, fdmr_py.shear_velocity(depth, s))
        arr = np.array(fdmr_py.reach_arrivals(times.tolist(), length, u, width, eps, beta, DT, times.max() + 50 * 86400.0, SEED + b))
        times = arr[np.isfinite(arr)]
        tb = np.asarray(sb["time_hours"], float)
        step = float(np.median(np.diff(tb)))
        edges = np.arange(tb[0] - step / 2, tb[-1] + step, step)
        h, _ = np.histogram(times / 3600.0, bins=edges)
        out[b] = ((edges[:-1] + edges[1:]) / 2, h / (h.sum() * step))
    return out


def score(case, sites, pred):
    """Per later site: relative shape RMSE and the moments, predicted against measured."""
    rows = []
    for b in sites[1:]:
        sb = site(case, b)
        tm, cm = unit_curve(sb["time_hours"], sb["conservative_ppb"])
        tp, cp = pred[b]
        cp = np.interp(tm, tp, cp, left=0.0, right=0.0)
        mm, mp = moments(tm, cm), moments(tm, cp) if cp.sum() > 0 else (np.nan,) * 4
        rows.append({"site": b, "miles": sb["distance_miles"],
                     "rel_shape_rmse": round(float(np.sqrt(np.mean((cp - cm) ** 2)) / cm.max()), 4),
                     "centroid_h": [round(mm[0], 2), round(float(mp[0]), 2)], "spread_h": [round(mm[1], 2), round(float(mp[1]), 2)],
                     "skew": [round(mm[2], 2), round(float(mp[2]), 2)], "peak_h": [round(mm[3], 2), round(float(mp[3]), 2)]})
    return rows


def results():
    curves, hyd = load()
    out = {"engine": f"fdmr_math::parcel::reach_arrivals (fdmr_py), {PARCELS} parcels, dt {DT:.0f} s, seed {SEED}",
           "betas": BETAS, "laws": list(LAWS), "streams": {}}
    for name, st in STREAMS.items():
        runs = {c: {beta: score(curves[c], st["sites"], route(curves[c], hyd, st["sites"], beta)) for beta in BETAS} for c in st["cases"]}
        before = {c: score(curves[c], st["sites"], route(curves[c], hyd, st["sites"], 0.0, LAWS[0])) for c in st["cases"]}
        mean = lambda c, beta: float(np.mean([r["rel_shape_rmse"] for r in runs[c][beta]]))  # noqa: E731
        folds = []
        for held in st["cases"]:
            fit_on = [c for c in st["cases"] if c != held]
            beta = min(BETAS, key=lambda b_: np.mean([mean(c, b_) for c in fit_on]))
            folds.append({"held_out": held, "fitted_on": fit_on, "beta": beta,
                          "held_out_rel_shape_rmse": {"no storage": round(mean(held, 0.0), 4), "fitted beta": round(mean(held, beta), 4)},
                          "sites": {"no storage": runs[held][0.0], "fitted beta": runs[held][beta]}})
        out["streams"][name] = {"cases": st["cases"], "sites": st["sites"],
                                "dates": {c: f"{curves[c]['date']}, {site(curves[c], st['sites'][0])['discharge_cfs']:.0f} cfs" for c in st["cases"]},
                                "mean_rel_shape_rmse_by_beta": {c: [round(mean(c, b_), 4) for b_ in BETAS] for c in st["cases"]},
                                "no_storage_by_law": {c: {LAWS[0]: before[c], LAWS[1]: runs[c][0.0]} for c in st["cases"]},
                                "folds": folds}
    return out


def law_table(res):
    """Each release with no storage, before (Elder) and after (Deng): relative
    shape RMSE, and the spread and skew over the measured (medians over its sites)."""
    lines = ["| Stream | Release | Shape RMSE, Elder | Shape RMSE, Deng | Spread over measured, Elder | Deng | Skew, measured | Elder | Deng |",
             "|---|---|---|---|---|---|---|---|---|"]
    better = worse = 0
    for name, s in res["streams"].items():
        for c, by in s["no_storage_by_law"].items():
            e, d = by[LAWS[0]], by[LAWS[1]]
            re_, rd = (float(np.mean([r["rel_shape_rmse"] for r in x])) for x in (e, d))
            better, worse = better + (rd < re_), worse + (rd > re_)
            sp = lambda x: float(np.median([r["spread_h"][1] / r["spread_h"][0] for r in x]))  # noqa: E731
            sk = lambda x, i: float(np.median([r["skew"][i] for r in x]))  # noqa: E731
            lines.append(f"| {name} | {s['dates'][c]} | {re_:.3f} | {rd:.3f} | {sp(e):.2f} | {sp(d):.2f} | {sk(e, 0):.2f} | {sk(e, 1):.2f} | {sk(d, 1):.2f} |")
    lines.append(f"\nDeng's law against Elder's, no storage: {better} releases better, {worse} worse.")
    return "\n".join(lines)


def table(res):
    lines = ["| Stream | Held out | beta fitted on the other two | Relative shape RMSE, no storage | With the fitted beta |", "|---|---|---|---|---|"]
    for name, s in res["streams"].items():
        for f in s["folds"]:
            h = f["held_out_rel_shape_rmse"]
            lines.append(f"| {name} | {s['dates'][str(f['held_out'])]} | {f['beta']:.1f} | {h['no storage']:.3f} | {h['fitted beta']:.3f} |")
    return "\n".join(lines)


if __name__ == "__main__":
    res = json.loads(json.dumps(results()))  # keys as JSON has them
    print(law_table(res))
    print()
    print(table(res))
    text = json.dumps(res, indent=1) + "\n"
    if sys.argv[1:] == ["--write"]:
        RESULTS.write_text(text, encoding="utf-8")
    elif sys.argv[1:] == ["--check"]:
        old = RESULTS.read_text(encoding="utf-8") if RESULTS.exists() else ""
        if old != text:
            print(text)
            sys.exit(f"{RESULTS.name} is not what the engine gives now: run simulate.py --write")
