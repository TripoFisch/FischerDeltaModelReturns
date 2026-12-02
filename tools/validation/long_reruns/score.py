"""Score the long reruns (#132) against the gauges: results.json, which
tools/validation_doc.py reads into docs/validation/sf-bay-delta.md.

For each chunk rerun.py made (OUT/<chunk>/series.npz) and each station in
plan.toml, the model's 15-minute series against the gauge's (observed.py's
store), on the model's 15-minute steps (a reading off the steps, or an hourly
station, is drawn linearly between readings no more than 75 minutes apart):

- `measures.compare`: the standard measures raw and, apart, tidally filtered
  (Godin's filter, ref:godin1972), the timing (the lag of best
  cross-correlation, searched to 3 hours for flow and stage, 6 for EC) and,
  for flow and stage, the tidal phase (each constituent's amplitude ratio and
  phase error, by harmonic fit over the year);
- the spring-neap cycle: each day's tidal range (its highest less its lowest,
  a PST day with at least 22 hours of both), modelled against measured;
- daily means of the filtered series, with the model's skill against the
  gauge's own climatology (1 - RMSE / climatology's RMSE, measures.skill_vs):
  each calendar day's mean over the other years of the plan's record at that
  gauge, a week either side, the scored year left out;
- each event in plan.toml (floods, droughts), on its own days.

Stage: each series' own mean over the year is taken off before scoring (the
gauges' datums differ); the mean difference is kept as `datum_offset_m`,
not scored. Pooled: every year's pairs together, per station.

usage:
  python tools/validation/long_reruns/score.py OUT STORE.sqlite --json tools/validation/long_reruns/results.json [--plan FILE]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "python"))

from rerun import DAY, PLAN, load_plan, midnight, series_key  # noqa: E402

PST = 8 * 3600
MAX_GAP_S = 4500  # 75 minutes: an hourly station is drawn between its readings, a longer gap is not
MAX_LAG_S = {"flow": 3 * 3600, "stage": 3 * 3600, "ec": 6 * 3600}
TIDAL = ("flow", "stage")
MIN_DAY_STEPS = 88  # of 96: 22 hours
CLIM_HALF_WIDTH = 7  # days either side
UNITS = {"flow": "m3/s", "stage": "m", "ec": "uS/cm"}


def rounded(x, sig: int = 4):
    """Floats to `sig` significant figures, through dicts and lists, so the results stay small."""
    if isinstance(x, dict):
        return {k: rounded(v, sig) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v, sig) for v in x]
    if isinstance(x, float):
        if not math.isfinite(x):
            return None
        return float(f"{x:.{sig}g}")
    return x


def on_steps(times: np.ndarray, values: np.ndarray, t0: int, step: int, n: int, max_gap: int = MAX_GAP_S) -> np.ndarray:
    """Readings at any times put on n regular steps from t0: drawn linearly
    between the readings either side, NaN where they are more than max_gap apart
    or the step is outside them."""
    g = t0 + step * np.arange(n, dtype=np.int64)
    out = np.full(n, np.nan)
    keep = np.isfinite(values)
    t, v = np.asarray(times, dtype=np.int64)[keep], np.asarray(values, dtype=float)[keep]
    if t.size < 2:
        return out
    j = np.searchsorted(t, g, side="right")  # t[j-1] <= g < t[j]
    inside = (j > 0) & (j < t.size)
    exact = np.zeros(n, dtype=bool)
    jj = np.clip(j - 1, 0, t.size - 1)
    exact[(j > 0)] = t[jj[(j > 0)]] == g[(j > 0)]
    lo, hi = np.clip(j - 1, 0, t.size - 1), np.clip(j, 0, t.size - 1)
    near = inside & ((t[hi] - t[lo]) <= max_gap)
    out[near] = np.interp(g[near], t, v)
    out[exact] = v[jj[exact]]
    return out


def day_index(t0: int, step: int, n: int) -> np.ndarray:
    """Each step's PST day number."""
    return (t0 + step * np.arange(n, dtype=np.int64) - PST) // DAY


def daily(x: np.ndarray, days: np.ndarray, min_n: int = MIN_DAY_STEPS) -> dict[int, float]:
    """Each day's mean, for days with at least min_n values."""
    out = {}
    for d in np.unique(days):
        v = x[days == d]
        v = v[np.isfinite(v)]
        if v.size >= min_n:
            out[int(d)] = float(v.mean())
    return out


def tidal_range(o: np.ndarray, m: np.ndarray, days: np.ndarray) -> tuple[list[float], list[float]]:
    """Each day's highest less its lowest, measured and modelled, on days both have 22 hours of."""
    ro, rm = [], []
    for d in np.unique(days):
        sel = (days == d) & np.isfinite(o) & np.isfinite(m)
        if sel.sum() >= MIN_DAY_STEPS:
            ro.append(float(np.ptp(o[sel])))
            rm.append(float(np.ptp(m[sel])))
    return ro, rm


def day_of_year(d: int) -> int:
    return datetime.fromtimestamp(d * DAY, timezone.utc).timetuple().tm_yday


def climatology(by_year: dict[str, dict[int, float]], leave_out: str) -> dict[int, float]:
    """Each day of the year's mean over the other years' daily means, a week either side."""
    acc: dict[int, list[float]] = defaultdict(list)
    for year, days in by_year.items():
        if year == leave_out:
            continue
        for d, v in days.items():
            acc[day_of_year(d)].append(v)
    out = {}
    for doy in range(1, 367):
        vals = [v for k in range(doy - CLIM_HALF_WIDTH, doy + CLIM_HALF_WIDTH + 1) for v in acc.get((k - 1) % 366 + 1, [])]
        if vals:
            out[doy] = float(np.mean(vals))
    return out


def observed_series(store, st: dict, t0: int, step: int, n: int) -> np.ndarray:
    vals = store.values(st["source"], st["site"], st["parameter"], t0 - 2 * 3600, t0 + step * n + 2 * 3600, present=True)
    if not vals:
        return np.full(n, np.nan)
    return on_steps(np.array([v.t for v in vals]), np.array([v.value for v in vals], dtype=float), t0, step, n)


def tide_summary(tides: dict | None) -> dict | None:
    if not tides:
        return None
    return {c: {"amplitude_observed": v["amplitude_observed"], "amplitude_ratio": v["amplitude_ratio"],
                "phase_error_min": v["phase_error_min"]} for c, v in tides.items()}


def score_pair(o: np.ndarray, m: np.ndarray, t0: int, step: int, quantity: str) -> dict:
    """One station's year: measures.compare, the tidal range and the daily means."""
    from fdmr_plugins import measures

    n = len(o)
    t = t0 + step * np.arange(n, dtype=np.int64)
    out: dict = {}
    if quantity == "stage":  # the datums differ: each series' own mean off
        both = np.isfinite(o) & np.isfinite(m)
        if both.sum() < 3:
            return {"raw": measures.standard([], [])}
        out["datum_offset_m"] = float(m[both].mean() - o[both].mean())
        o, m = o - o[both].mean(), m - m[both].mean()
    c = measures.compare(list(o), list(m), per_hour=3600 / step, t_s=list(t), max_lag_s=MAX_LAG_S[quantity],
                         tides=quantity in TIDAL and (np.isfinite(o) & np.isfinite(m)).sum() >= 15 * 96)
    out["raw"], out["filtered"] = c["raw"], c.get("filtered")
    if c.get("timing"):
        out["timing_min"] = c["timing"]["lag_s"] / 60
    out["tides"] = tide_summary(c.get("tides"))
    days = day_index(t0, step, n)
    if quantity in TIDAL:
        ro, rm = tidal_range(o, m, days)
        out["tidal_range"] = measures.standard(ro, rm)
    fo, fm = measures.tidally_filtered(list(o), 3600 / step), measures.tidally_filtered(list(m), 3600 / step)
    return {**out, "_daily": (daily(fo, days), daily(fm, days)), "_filtered": (fo, fm)}


def event_scores(o, m, fo, fm, t0: int, step: int, a: int, b: int) -> dict | None:
    from fdmr_plugins import measures

    t = t0 + step * np.arange(len(o), dtype=np.int64)
    sel = (t >= a) & (t < b)
    if not sel.any():
        return None
    raw = measures.standard(o[sel], m[sel])
    if raw["n"] < 96:
        return None
    return {"raw": raw, "filtered": measures.standard(fo[sel], fm[sel])}


def score(out_dir: Path, store, plan: dict) -> dict:
    from fdmr_plugins import measures

    step = int(plan["step_s"])
    runs, chunks = [], []
    for c in plan["chunk"]:
        f = out_dir / c["name"] / "run.json"
        if f.exists():
            runs.append(json.loads(f.read_text(encoding="utf-8")))
            chunks.append(c)
    rows, events = [], []
    pooled: dict[str, dict] = {}
    daily_obs: dict[str, dict[str, dict[int, float]]] = defaultdict(dict)
    daily_mod: dict[str, dict[str, dict[int, float]]] = defaultdict(dict)
    for c in chunks:
        z = np.load(out_dir / c["name"] / "series.npz")
        t0, zstep = int(z["t0"]), int(z["step_s"])
        if zstep != step:
            raise ValueError(f"{c['name']}: series every {zstep} s, the plan says {step}")
        for st in plan["station"]:
            k = series_key(st)
            if k not in z.files:
                continue
            m = z[k].astype(float)
            o = observed_series(store, st, t0, step, len(m))
            if (np.isfinite(o) & np.isfinite(m)).sum() < 96:
                rows.append({"station": st["name"], "quantity": st["quantity"], "chunk": c["name"], "class": c.get("class"),
                             "n": int((np.isfinite(o) & np.isfinite(m)).sum()), "note": "no gauge record to speak of"})
                continue
            s = score_pair(o, m, t0, step, st["quantity"])
            do, dm = s.pop("_daily")
            fo, fm = s.pop("_filtered")
            daily_obs[k][c["name"]], daily_mod[k][c["name"]] = do, dm
            rows.append({"station": st["name"], "quantity": st["quantity"], "site": f"{st['source']}:{st['site']}",
                         "chunk": c["name"], "class": c.get("class"), **s})
            p = pooled.setdefault(k, {"st": st, "o": [], "m": [], "fo": [], "fm": []})
            both = np.isfinite(o) & np.isfinite(m)
            oo, mm = (o, m) if st["quantity"] != "stage" else (o - o[both].mean(), m - m[both].mean())
            p["o"].append(oo), p["m"].append(mm), p["fo"].append(fo), p["fm"].append(fm)
            for ev in plan.get("event", []):
                e = event_scores(oo, mm, fo, fm, t0, step, midnight(ev["from"]), midnight(ev["to"]))
                if e:
                    events.append({"event": ev["name"], "kind": ev["kind"], "station": st["name"], "quantity": st["quantity"], **e})
    # Daily means against the gauge's own climatology, the scored year left out.
    for r in rows:
        if "raw" not in r:
            continue
        k = next(series_key(st) for st in plan["station"] if st["name"] == r["station"] and st["quantity"] == r["quantity"])
        do, dm = daily_obs[k][r["chunk"]], daily_mod[k][r["chunk"]]
        clim = climatology(daily_obs[k], r["chunk"])
        ds = sorted(set(do) & set(dm))
        if r["quantity"] != "stage":
            o_ = [do[d] for d in ds]
            m_ = [dm[d] for d in ds]
            c_ = [clim.get(day_of_year(d), math.nan) for d in ds]
            r["daily"] = {**measures.standard(o_, m_), "skill_vs_climatology": measures.skill_vs(o_, m_, c_),
                          "climatology_years": len(daily_obs[k]) - 1}
    pool = []
    for k, p in pooled.items():
        st = p["st"]
        o, m = np.concatenate(p["o"]), np.concatenate(p["m"])
        fo, fm = np.concatenate(p["fo"]), np.concatenate(p["fm"])
        mine = [r for r in rows if r["station"] == st["name"] and r["quantity"] == st["quantity"] and "raw" in r]
        m2 = [r["tides"]["M2"] for r in mine if r.get("tides")]
        pool.append({"station": st["name"], "quantity": st["quantity"], "site": f"{st['source']}:{st['site']}",
                     "years": len(mine), "raw": measures.standard(o, m), "filtered": measures.standard(fo, fm),
                     "timing_min_median": _median([r.get("timing_min") for r in mine]),
                     "m2_amplitude_ratio_median": _median([x["amplitude_ratio"] for x in m2]),
                     "m2_phase_error_min_median": _median([x["phase_error_min"] for x in m2]),
                     "tidal_range_r_median": _median([(r.get("tidal_range") or {}).get("correlation") for r in mine]),
                     "skill_vs_climatology_median": _median([(r.get("daily") or {}).get("skill_vs_climatology") for r in mine])})
    by_class = []
    for q in ("flow", "stage", "ec"):
        for cls in ("W", "AN", "BN", "D", "C"):
            mine = [r for r in rows if r["quantity"] == q and "raw" in r and (r.get("class") or "").split("/")[0] == cls]
            if not mine:
                continue
            by_class.append({"quantity": q, "class": cls, "years": sorted({r["chunk"] for r in mine}), "station_years": len(mine),
                             "raw_willmott_median": _median([r["raw"].get("willmott") for r in mine]),
                             "filtered_nse_median": _median([(r.get("filtered") or {}).get("nse") for r in mine]),
                             "filtered_willmott_median": _median([(r.get("filtered") or {}).get("willmott") for r in mine]),
                             "filtered_bias_over_mean_median": None if q == "stage" else _median([_rel((r.get("filtered") or {})) for r in mine]),
                             "m2_amplitude_ratio_median": _median([(r.get("tides") or {}).get("M2", {}).get("amplitude_ratio") for r in mine]),
                             "skill_vs_climatology_median": _median([(r.get("daily") or {}).get("skill_vs_climatology") for r in mine])})
    skipped = [{"chunk": c["name"], "class": c.get("class"), "why": "not run yet" + (" (on DWR's older set, not yet installed)" if c.get("inputs") == "older" else "")}
               for c in plan["chunk"] if c not in chunks]
    return rounded({"made": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "by": "tools/validation/long_reruns/score.py",
                    "units": UNITS, "step_s": step,
                    "chunks": [{"chunk": c["name"], "from": c["from"], "to": c["to"], "class": c.get("class"), "why": c.get("why"),
                                "inputs": r["inputs"], "spin_up_days": r["spin_up_days"], "hydro_s": r["hydro_s"],
                                "qual_s": r["qual_s"], "total_s": r["total_s"], "stations_missing": r["stations_missing"],
                                "forebay": {k: (r.get("forebay_guard") or {}).get(k) for k in ("lowest_ft", "hours_below_open")}}
                               for c, r in zip(chunks, runs)],
                    "not_run": skipped, "pooled": pool, "by_class": by_class, "events": events, "by_year": rows})


def _rel(s: dict) -> float | None:
    b, mo = s.get("bias"), s.get("observed_mean")
    return None if b is None or not mo else b / abs(mo)


def _median(xs) -> float | None:
    v = [x for x in xs if isinstance(x, (int, float)) and math.isfinite(x)]
    return float(np.median(v)) if v else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("store")
    ap.add_argument("--json", required=True)
    ap.add_argument("--plan", default=str(PLAN))
    ap.add_argument("--note", help="a line for the report: what was looked at in the results, such as a gauge's fault")
    a = ap.parse_args(argv)
    from fdmr_store import Store

    res = score(Path(a.out), Store(a.store), load_plan(Path(a.plan)))
    if a.note:
        res["note"] = a.note
    Path(a.json).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(f"{len(res['chunks'])} chunks scored, {len(res['by_year'])} station-years, {len(res['events'])} event scores -> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
