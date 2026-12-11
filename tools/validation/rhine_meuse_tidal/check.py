"""The Rhine-Meuse tidal network (#23) against Rijkswaterstaat's measured water
levels and chloride: our own solver on the network built from open data
(fdmr_runner.network_build), driven by the measured levels at the sea and the
measured river discharges (fdmr_plugins.open_network).

One number is fitted, the network's Manning's n, on one or more training
fortnights, to the tide: the median over the stations of the RMSE with each
station's mean error removed (friction shapes the tide; a station's mean
level also carries wind set-up and other things the network does not hold,
so fitting the raw RMSE trades the tide's range for the mean: a first fit so
chose n = 0.038, damping the range at Rotterdam to 0.82, and did worse held
out), the mean of that over the fortnights. The network is then judged on
other fortnights, held out. With --chloride, chloride is carried on the
water (fdmr_plugins.transport) with one dispersion length fitted on the
training fortnights, and judged on the held-out ones. A station marked
`held_out` in the network's file is never used in a fit, only judged (a
water added to the network after the fit was first made, #195).

Measures at each station, on the 10-minute readings after the spin-up:
RMSE and mean error (bias) of the level, the ratio of the modelled to the
measured tidal range (the mean of each day's high less low), the high
waters' mean time lag (modelled minus measured, from the lag of the best
cross-correlation within +-2 h) and Willmott's skill. The fortnights' series
are read from Rijkswaterstaat's API (ref:rws_ddapi) and kept in --cache.

    python tools/validation/rhine_meuse_tidal/check.py --train 2026-02-21 2026-05-16 2026-10-30         --test 2026-03-07 2026-08-08 2026-11-13 --days 14 --chloride
"""

from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

from fdmr_plugins import open_network  # noqa: E402

REGION = ROOT / "regions" / "rhine-meuse"
NETWORK = "tidal"
OUT = Path(__file__).resolve().parent / "results.json"
MANNING = [0.018, 0.020, 0.022, 0.024, 0.026, 0.028, 0.030]


def stamp(day: str) -> int:
    return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())


class Series:
    """Rijkswaterstaat's measured series, read once and kept."""

    def __init__(self, cache: Path):
        self.cache = cache
        self.data = pickle.loads(cache.read_bytes()) if cache.exists() else {}

    def __call__(self, source, site, quantity, t0, t1):
        if quantity.endswith("_forecast") or quantity == "precipitation":
            return []  # a hindcast: measured RWS water readings only; catchment baseflow handles dry/missing rain
        key = (site, quantity)
        have = self.data.get(key)
        if not have or have[0] > t0 or have[1] < t1:
            from fdmr_runner.channel_measure import levels_rws

            rows = chloride_rws(site, t0, t1) if quantity == "chloride" else levels_rws(site, t0, t1, quantity)
            self.data[key] = (t0, t1, rows)
            self.cache.write_bytes(pickle.dumps(self.data))
        return [r for r in self.data[key][2] if t0 <= r[0] <= t1]


CL_FILL = 40_000.0  # mg/L: readings above this are fill values (99999 at Hoek van Holland's middle sensor), not water


def chloride_rws(site: str, t0: int, t1: int) -> list[tuple[int, float]]:
    """A station's measured chloride (mg/L), the mean over the depths it
    measures at each time: what a one-dimensional model's well-mixed water is
    compared with. Readings flagged unusable, or fill values, are dropped."""
    from fdmr_adapters import rws
    from fdmr_adapters.units import iso_utc

    meta, _, _ = rws.QUANTITIES["chloride"]
    by: dict[int, list[float]] = {}
    t = t0
    while t < t1:
        t2 = min(t + 30 * 86_400, t1)
        body = {"Locatie": {"Code": site}, "AquoPlusWaarnemingMetadata": {"AquoMetadata": {**meta, "ProcesType": "meting"}},
                "Periode": {"Begindatumtijd": rws.stamp(t), "Einddatumtijd": rws.stamp(t2)}}
        reply = rws.post(f"{rws.BASE}/ONLINEWAARNEMINGENSERVICES/OphalenWaarnemingen", body) or {}
        for w in reply.get("WaarnemingenLijst", []):
            if (w.get("AquoMetadata", {}).get("WaardeBewerkingsMethode") or {}).get("Code", "NVT") != "NVT":
                continue
            for m in w.get("MetingenLijst", []):
                code = str(m.get("WaarnemingMetadata", {}).get("Kwaliteitswaardecode", "00"))
                v = (m.get("Meetwaarde") or {}).get("Waarde_Numeriek")
                if v is None or v > CL_FILL or (code.isdigit() and int(code) > rws.BAD_QUALITY):
                    continue
                by.setdefault(iso_utc(m["Tijdstip"]), []).append(float(v))
        t = t2
    return [(k, sum(v) / len(v)) for k, v in sorted(by.items())]


def measures(t_model: np.ndarray, z_model: np.ndarray, measured: list[tuple[int, float]]) -> dict | None:
    """The level measures at one station."""
    if not measured:
        return None
    t = np.array([r[0] for r in measured], dtype=float)
    v = np.array([r[1] for r in measured])
    keep = (t >= t_model[0]) & (t <= t_model[-1])
    t, v = t[keep], v[keep]
    if len(t) < 100:
        return None
    m = np.interp(t, t_model, z_model)
    err = m - v
    # Daily range: high less low, each day.
    days = ((t - t[0]) // 86_400).astype(int)
    rng_m, rng_o = [], []
    for d in np.unique(days):
        k = days == d
        if k.sum() > 100:
            rng_m.append(np.ptp(m[k]))
            rng_o.append(np.ptp(v[k]))
    # Lag: the shift of the model (10-minute steps, +-2 h) best matching the measured.
    grid = np.arange(t[0], t[-1], 600.0)
    a = np.interp(grid, t, v) - v.mean()
    b = np.interp(grid, t_model, z_model) - m.mean()
    lags = range(-12, 13)
    cc = [np.dot(a[max(0, -k): len(a) - max(0, k)], b[max(0, k): len(b) - max(0, -k)]) for k in lags]
    lag_min = 10 * list(lags)[int(np.argmax(cc))]
    skill = 1 - np.sum(err**2) / np.sum((np.abs(m - v.mean()) + np.abs(v - v.mean())) ** 2)
    return {"rmse_m": round(float(np.sqrt(np.mean(err**2))), 3), "bias_m": round(float(err.mean()), 3),
            "rmse_tide_m": round(float(np.std(err)), 3),
            "range_ratio": round(float(np.mean(rng_m) / np.mean(rng_o)), 3) if rng_o else None,
            "measured_range_m": round(float(np.mean(rng_o)), 2) if rng_o else None,
            "lag_min": lag_min, "willmott": round(float(skill), 3), "readings": int(len(t))}


SALT_SPIN_UP_S = 7 * 86_400  # chloride's start (the rivers' water everywhere) settles in about a week (FDMR's choice)
DISPERSION = [300.0, 1000.0, 3000.0, 10_000.0]


def chloride_measures(t_model: np.ndarray, c_model: np.ndarray, measured: list[tuple[int, float]]) -> dict | None:
    """The chloride measures at one station: on the 10-minute readings, the
    medians, the mean error, the RMSE and Willmott's skill; and on the daily
    means, their correlation."""
    if not measured:
        return None
    t = np.array([r[0] for r in measured], dtype=float)
    v = np.array([r[1] for r in measured])
    keep = (t >= t_model[0]) & (t <= t_model[-1])
    t, v = t[keep], v[keep]
    if len(t) < 100:
        return None
    m = np.interp(t, t_model, c_model)
    err = m - v
    days = ((t - t[0]) // 86_400).astype(int)
    dm = np.array([m[days == k].mean() for k in np.unique(days)])
    dv = np.array([v[days == k].mean() for k in np.unique(days)])
    skill = 1 - np.sum(err**2) / np.sum((np.abs(m - v.mean()) + np.abs(v - v.mean())) ** 2)
    return {"median_measured": round(float(np.median(v))), "median_model": round(float(np.median(m))),
            "p95_measured": round(float(np.percentile(v, 95))), "p95_model": round(float(np.percentile(m, 95))),
            "bias": round(float(err.mean())), "rmse": round(float(np.sqrt(np.mean(err**2)))),
            "willmott": round(float(skill), 3), "daily_r": round(float(np.corrcoef(dm, dv)[0, 1]), 3) if len(dm) > 2 else None,
            "readings": int(len(t))}


def stations_cfg() -> list[dict]:
    import tomllib

    return tomllib.loads((REGION / f"{NETWORK}.toml").read_text(encoding="utf-8"))["stations"]


def fitted_sites() -> set[str]:
    """The stations a fit may use: all but those marked held_out."""
    return {x["site"] for x in stations_cfg() if not x.get("held_out")}


def run_window(series, start: int, days: float, manning: float, salt: dict | None = None) -> tuple[dict, dict, object]:
    spin = SALT_SPIN_UP_S if salt else open_network.SPIN_UP_S
    d0 = open_network.drive(REGION, NETWORK, series, start, 1, manning)
    steps = int((days * 86_400 + spin) / d0.run.dt)
    d = open_network.drive(REGION, NETWORK, series, start - spin, steps, manning)
    every = max(1, int(600 / d.run.dt))
    t_cpu = time.process_time()
    out = open_network.simulate(d, every=every, salt=salt, series=series)
    cpu = time.process_time() - t_cpu
    k = out["times"] >= start
    res = {}
    import tomllib

    levels = {x["site"] for x in tomllib.loads((REGION / f"{NETWORK}.toml").read_text(encoding="utf-8"))["stations"]
              if x.get("level", True)}
    for site in d.stations:
        if site not in levels:
            continue
        meas = series("rws", site, "water_level", start, start + int(days * 86_400))
        res[site] = measures(out["times"][k].astype(float), out["stations"][site][k], meas)
    if salt:
        import tomllib

        cl = [x["site"] for x in tomllib.loads((REGION / f"{NETWORK}.toml").read_text(encoding="utf-8"))["stations"] if x.get("chloride")]
        res = {"levels": res, "chloride": {
            site: chloride_measures(out["times"][k].astype(float), out["stations_c"][site][k],
                                    series("rws", site, "chloride", start, start + int(days * 86_400))) for site in cl}}
    return res, {"cpu_s": round(cpu, 1), "steps": steps, "days": days}, (d, out)


def summary(res: dict, sites: set[str] | None = None) -> dict:
    ok = [r for k, r in res.items() if r and (sites is None or k in sites)]
    return {"stations": len(ok), "median_rmse_m": round(float(np.median([r["rmse_m"] for r in ok])), 3),
            "median_rmse_tide_m": round(float(np.median([r["rmse_tide_m"] for r in ok])), 3),
            "mean_abs_bias_m": round(float(np.mean([abs(r["bias_m"]) for r in ok])), 3),
            "median_range_ratio": round(float(np.median([r["range_ratio"] for r in ok if r["range_ratio"]])), 3),
            "median_abs_lag_min": float(np.median([abs(r["lag_min"]) for r in ok])),
            "median_willmott": round(float(np.median([r["willmott"] for r in ok])), 3)}


def chloride_summary(res: dict, sites: set[str] | None = None) -> dict:
    ok = [x for k, x in res.items() if x and (sites is None or k in sites)]
    return {"stations": len(ok), "median_rmse": round(float(np.median([x["rmse"] for x in ok]))),
            "median_willmott": round(float(np.median([x["willmott"] for x in ok])), 3)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train", required=True, nargs="+", help="the training fortnights' first days (UTC)")
    ap.add_argument("--test", required=True, nargs="+", help="the held-out fortnights' first days (UTC)")
    ap.add_argument("--days", type=float, default=14)
    ap.add_argument("--cache", type=Path, default=Path("rhine_meuse_tidal_series.pkl"))
    ap.add_argument("--manning", type=float, nargs="*", default=MANNING)
    ap.add_argument("--chloride", action="store_true", help="also fit the dispersion length and judge chloride")
    ap.add_argument("--dispersion", type=float, nargs="*", default=DISPERSION)
    args = ap.parse_args(argv)
    series = Series(args.cache)
    fit = fitted_sites()
    fits = []
    for n in args.manning:
        per = []
        for day in args.train:
            res, cost, _ = run_window(series, stamp(day), args.days, n)
            per.append({"from": day, **summary(res, fit), "cpu_s": cost["cpu_s"]})
        f = {"manning": n, "mean_median_rmse_tide_m": round(float(np.mean([x["median_rmse_tide_m"] for x in per])), 4),
             "fortnights": per}
        fits.append(f)
        print(f"train n={n}: {f['mean_median_rmse_tide_m']} {[x['median_rmse_tide_m'] for x in per]}", flush=True)
    best = min(fits, key=lambda f: f["mean_median_rmse_tide_m"])["manning"]
    tests, pooled = {}, {}
    for day in args.test:
        res, cost, _ = run_window(series, stamp(day), args.days, best)
        tests[day] = {"summary": summary(res), "summary_fitted_stations": summary(res, fit), "stations": res, "cost": cost}
        for site, r in res.items():
            if r:
                pooled[f"{day} {site}"] = r
        print(f"test {day}: {tests[day]['summary']}", flush=True)
    out = {"network": NETWORK, "train": args.train, "test": args.test, "days": args.days, "fitted": "manning",
           "held_out_stations": sorted({x["site"] for x in stations_cfg() if x.get("held_out")}),
           "fits": fits, "manning": best, "test_summary": summary(pooled), "tests": tests,
           "run": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    if args.chloride:
        import tomllib

        salt_cfg = tomllib.loads((REGION / f"{NETWORK}.toml").read_text(encoding="utf-8"))["salt"]
        cfits = []
        for lam in args.dispersion:
            per = []
            for day in args.train:
                r, _, _ = run_window(series, stamp(day), args.days, best, {**salt_cfg, "dispersion_m": lam})
                per.append({"from": day, **chloride_summary(r["chloride"], fit)})
            cfits.append({"dispersion_m": lam, "mean_median_rmse": round(float(np.mean([x["median_rmse"] for x in per]))),
                          "fortnights": per})
            print(f"train dispersion {lam}: {cfits[-1]['mean_median_rmse']} {[x['median_rmse'] for x in per]}", flush=True)
        lam = min(cfits, key=lambda f: f["mean_median_rmse"])["dispersion_m"]
        ctests = {}
        for day in args.test:
            r, c_cost, _ = run_window(series, stamp(day), args.days, best, {**salt_cfg, "dispersion_m": lam})
            ctests[day] = {"summary": chloride_summary(r["chloride"]), "stations": r["chloride"], "cost": c_cost}
            for site, x in r["chloride"].items():
                print(f"  {day} chloride {site:30s} {x}")
        out["chloride"] = {"fits": cfits, "dispersion_m": lam, "tests": ctests}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out["test_summary"]))
    for day, t in tests.items():
        for site, r in t["stations"].items():
            print(f"  {day} {site:36s} {r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
