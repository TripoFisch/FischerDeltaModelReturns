"""The National Water Model's 18-hour forecast (short range, ref:nwm), as the
virtual gauges take it (#151), judged on archived storms.

    python -I tools/validation/virtual_gauges/forecast.py [--cache DIR] [--since 2024-10-01] [--every 3]

For every storm of holdout.py's catchments since `--since` (the model's
version 3.0 runs throughout), the short-range forecasts issued at 00:00 and
12:00 UTC on each of the storm's days, read from NOAA's archive on Google
Cloud a range at a time (operational.py), at leads of `--every` hours to 18.
For each catchment and issue, over the 18 hours that follow:

- the forecast's storm water: each lead's flow above the least of the model's
  analysis over the 72 hours before the issue and its forecast since
  (runoff.storm_part, as fdmr_runner.virtual takes it);
- the measured storm water: the gauge's 15-minute flow (ref:usgs_waterdata)
  above its own least of the 72 hours before the issue;
- two others the virtual gauges might carry instead: the analysis's storm
  part at the issue, held for the 18 hours ("held"), and nothing ("left out").

The forecasts begin from the analysis, which is nudged toward the gauges the
model assimilates; these test creeks are gauged, so their forecasts start
nearer the truth than an ungauged creek's would. Dry Creek near Galt, which
the model does not assimilate, is the clean case and is shown on its own.
The tables come twice: with the analysis as published, and less its nudge
(as at an ungauged creek), in the 72-hour floor and the held flow.

Each comes for five ways of joining the forecast to the analysis at the
issue (#166, runoff.join_forecast, VARIANTS): as it is (as the virtual gauges
take it), shifted or scaled by the analysis against the forecast's first hour
(f001, read for this), each whole or faded out over the 18 hours; first side
by side, then each in full.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import sys
import tomllib
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import holdout  # noqa: E402
import operational  # noqa: E402
from fdmr_plugins.river_routing import runoff  # noqa: E402
from holdout import NWM_BASE_H, USGS, cached_json, row, storms, usgs_daily  # noqa: E402

CFS = 0.028316846592
SHORT = "https://storage.googleapis.com/national-water-model/nwm.{d:%Y%m%d}/short_range/nwm.t{h:02d}z.short_range.channel_rt.f{f:03d}.conus.nc"
ISSUES = (0, 12)
LEADS_H = 18


def short_at(issue: dt.datetime, lead: int, comids: list[int]) -> dict[int, float] | None:
    """A short-range forecast's flow (m3/s) at each flowline, cached."""
    f = holdout.CACHE / "nwm_sr" / f"{issue:%Y%m%d%H}_f{lead:03d}.json"
    if f.exists():
        got = json.loads(f.read_text(encoding="utf-8"))
        if got.get("missing"):
            return None
        if all(str(c) in got for c in comids):
            return {int(k): v for k, v in got.items()}
    import h5py

    try:
        rf = operational.RangeFile(SHORT.format(d=issue, h=issue.hour, f=lead))
    except Exception as e:  # noqa: BLE001
        print(f"  {issue} f{lead:03d}: {e}", file=sys.stderr)
        if getattr(e, "code", None) == 404:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"missing": True}), encoding="utf-8")
        return None
    with h5py.File(rf, "r") as h:
        ids = h["feature_id"][:]
        sf = h["streamflow"]
        scale = float(sf.attrs.get("scale_factor", [0.01])[0])
        flow = sf[:]
    rf.close()
    want = set(comids)
    where = {int(v): i for i, v in enumerate(ids) if int(v) in want}
    got = {str(c): (float(flow[where[c]]) * scale if c in where and flow[where[c]] > -999000 else None) for c in comids}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(got), encoding="utf-8")
    return {int(k): v for k, v in got.items()}


def usgs_hourly(site: str, t0: dt.datetime, t1: dt.datetime) -> dict[dt.datetime, float]:
    """The gauge's 15-minute flow as hourly means (UTC hours), m3/s."""
    url = f"{USGS}/continuous/items?" + urllib.parse.urlencode({
        "monitoring_location_id": f"USGS-{site}", "parameter_code": "00060",
        "time": f"{t0:%Y-%m-%dT%H:%M:%SZ}/{t1:%Y-%m-%dT%H:%M:%SZ}", "f": "json", "limit": 10000})
    sums: dict[dt.datetime, list[float]] = {}
    while url:
        d = cached_json(url)
        for f in d.get("features", []):
            p = f["properties"]
            if p.get("value") in (None, ""):
                continue
            t = dt.datetime.fromisoformat(p["time"]).astimezone(dt.timezone.utc).replace(tzinfo=None)
            sums.setdefault(t.replace(minute=0, second=0, microsecond=0), []).append(float(p["value"]) * CFS)
        url = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None)
    return {t: sum(v) / len(v) for t, v in sums.items()}


def above_least(series: list[float | None], before: list[float | None]) -> list[float | None]:
    """Each value above the least of `before` and the values up to it."""
    floor = min([v for v in before if v is not None], default=None)
    out = []
    for v in series:
        if v is None or floor is None:
            out.append(None)
            continue
        floor = min(floor, v)
        out.append(v - floor)
    return out


def errors(pairs: list[tuple[float, float]]) -> list[str]:
    pairs = [(a, b) for a, b in pairs if b > 0]
    if not pairs:
        return ["0", "-", "-", "-", "-"]
    ratio = [a / b for a, b in pairs]
    return [str(len(pairs)), f"{statistics.median(ratio):.2f}", f"{sum(1 for r in ratio if 0.5 <= r <= 2) / len(ratio):.0%}",
            f"{statistics.median(abs(a - b) / b for a, b in pairs):.0%}", f"{sum(1 for a, b in pairs if abs(a - b) < b) / len(pairs):.0%}"]


VARIANTS = {  # how the forecast is joined to the analysis (runoff.join_forecast, #166)
    "unmatched": ("none", None),
    "shifted": ("shift", None),
    "shifted, faded over 18 h": ("shift", float(LEADS_H)),
    "scaled": ("scale", None),
    "scaled, faded over 18 h": ("scale", float(LEADS_H)),
}


def judge(issues, built, cfg, fc, ana, leads, every, less_nudge):
    """Each catchment's (forecast, measured) storm water, m3, for each way of
    joining the forecast to the analysis, its (held, measured), and its first
    lead over the analysis at the issue."""
    results: dict[str, dict[str, list]] = {}
    for key, its in issues.items():
        comid, site = int(built[key]["outlet_comid"]), cfg[key]["usgs_site"]
        lo, hi = min(its) - dt.timedelta(hours=NWM_BASE_H), max(its) + dt.timedelta(hours=LEADS_H + 1)
        gauge = usgs_hourly(site, lo, hi)
        for i in sorted(its):
            before_m = [(ana.get(i - dt.timedelta(hours=k)) or {}).get(comid) for k in range(NWM_BASE_H, -1, -6)]
            before_m = [None if v is None else v[0] - (v[1] if less_nudge else 0.0) for v in before_m]
            f_vals = [(fc.get((i, f)) or {}).get(comid) for f in leads]
            first = (fc.get((i, 1)) or {}).get(comid)
            if (sum(v is not None for v in f_vals) < len(leads) or first is None or before_m[-1] is None
                    or sum(v is not None for v in before_m) < 0.8 * len(before_m)):
                continue
            g_before = [gauge.get(i - dt.timedelta(hours=k)) for k in range(NWM_BASE_H, -1, -1)]
            g_after = [gauge.get(i + dt.timedelta(hours=k)) for k in range(1, LEADS_H + 1)]
            if sum(v is not None for v in g_after) < 0.9 * LEADS_H or sum(v is not None for v in g_before) < 0.8 * len(g_before):
                continue
            meas = sum(v for v in above_least(g_after, g_before) if v is not None) * 3600
            if meas <= 0:
                continue
            r = results.setdefault(key, {"held": [], "first_over_last": [], **{v: [] for v in VARIANTS}})
            for name, (how, fade) in VARIANTS.items():
                joined = runoff.join_forecast(before_m[-1], first, f_vals, leads, how, fade)
                r[name].append((sum(above_least(joined, before_m)) * every * 3600, meas))
            now_part = above_least([before_m[-1]], before_m[:-1])[0] or 0.0
            r["held"].append((now_part * LEADS_H * 3600, meas))
            if before_m[-1] > 0:
                r["first_over_last"].append(first / before_m[-1])
    return results


def nearer(f, h):
    return f"{sum(1 for (a, m), (b, _) in zip(f, h) if abs(a - m) < abs(b - m)) / len(f):.0%}"


def table(results, cfg, variant="unmatched") -> None:
    print("| Catchment | Issues | Forecast over measured, median | Within ×2 | Median error | Nearer than leaving it out | Held: median error | Forecast nearer than held |")
    print("| " + " | ".join(["---"] * 8) + " |")
    pooled = {"forecast": [], "held": []}
    for key, r in results.items():
        f, h = r[variant], r["held"]
        print(row([cfg[key]["name"], *errors(f), errors(h)[3], nearer(f, h)]))
        pooled["forecast"] += f
        pooled["held"] += h
    f, h = pooled["forecast"], pooled["held"]
    if not f:
        return
    print(row(["All", *errors(f), errors(h)[3], nearer(f, h)]))
    big = sorted(range(len(f)), key=lambda k: -f[k][1])[: max(1, len(f) // 4)]
    fb, hb = [f[k] for k in big], [h[k] for k in big]
    print(row(["The quarter of issues with the most storm water to come", *errors(fb), errors(hb)[3], nearer(fb, hb)]))
    tot = sum(m for _, m in f)
    print()
    print(f"By volume, all issues: forecast {sum(a for a, _ in f) / tot:.2f} of the measured, "
          f"error {sum(abs(a - m) for a, m in f) / tot:.0%} of it; held {sum(abs(b - m) for b, m in h) / tot:.0%}; left out 100%.")


def compare(results, cfg, picks=("dry-creek-galt", "arcade", "cosumnes-michigan-bar")) -> None:
    """The ways of joining side by side: median forecast over measured and median error."""
    pooled = {v: [] for v in VARIANTS}
    for r in results.values():
        for v in VARIANTS:
            pooled[v] += r[v]
    unmatched = pooled["unmatched"]
    big = sorted(range(len(unmatched)), key=lambda k: -unmatched[k][1])[: max(1, len(unmatched) // 4)]
    cols = [("All", None, None), ("The quarter with the most water", None, big)] + [(cfg[k]["name"].split(" (")[0], k, None) for k in picks if k in results]
    print("| Join | " + " | ".join(f"{c}: median ratio, error" for c, _, _ in cols) + " | All: volume error | Nearer than unmatched |")
    print("| " + " | ".join(["---"] * (len(cols) + 3)) + " |")
    for v in VARIANTS:
        cells = []
        for _, key, sub in cols:
            pairs = results[key][v] if key else pooled[v]
            if sub is not None:
                pairs = [pairs[k] for k in sub]
            e = errors(pairs)
            cells.append(f"{e[1]}, {e[3]}")
        tot = sum(m for _, m in pooled[v])
        vol = f"{sum(abs(a - m) for a, m in pooled[v]) / tot:.0%}"
        better = sum(1 for (a, m), (b, _) in zip(pooled[v], unmatched) if abs(a - m) < abs(b - m))
        worse = sum(1 for (a, m), (b, _) in zip(pooled[v], unmatched) if abs(a - m) > abs(b - m))
        print(row([v, *cells, vol, f"{better} better, {worse} worse"]))
    print()
    print("The forecast's first lead (f001) over the analysis at the issue, median: "
          + "; ".join(f"{cfg[k]['name'].split(' (')[0]} {statistics.median(r['first_over_last']):.2f}" for k, r in results.items() if r["first_over_last"]) + ".")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=holdout.CACHE)
    ap.add_argument("--since", default="2024-10-01")
    ap.add_argument("--every", type=int, default=3)
    args = ap.parse_args()
    holdout.CACHE = args.cache
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = {g["id"]: g for g in tomllib.loads((HERE / "catchments.toml").read_text(encoding="utf-8"))["gauge"]}
    built = json.loads((HERE / "catchments.json").read_text(encoding="utf-8"))["catchments"]
    comids = sorted(int(c["outlet_comid"]) for c in built.values())
    since = dt.date.fromisoformat(args.since)
    issues: dict[str, set[dt.datetime]] = {}
    for key in built:
        for e in storms(usgs_daily(cfg[key]["usgs_site"])):
            if e[0] >= since:
                issues.setdefault(key, set()).update(dt.datetime(d.year, d.month, d.day, h) for d in e for h in ISSUES)
    every_issue = sorted(set().union(*issues.values()))
    leads = list(range(args.every, LEADS_H + 1, args.every))
    ana_hours = sorted({i - dt.timedelta(hours=k) for i in every_issue for k in range(0, NWM_BASE_H + 1, 6)})
    print(f"{len(every_issue)} issues x {len(leads)} leads, {len(ana_hours)} analysis hours", file=sys.stderr, flush=True)
    with ThreadPoolExecutor(8) as ex:
        wanted = [(i, f) for i in every_issue for f in sorted({1, *leads})]
        fc = dict(zip(wanted, ex.map(lambda x: short_at(x[0], x[1], comids), wanted)))
        ana = dict(zip(ana_hours, ex.map(lambda t: operational.flows_at(t, comids), ana_hours)))
    for less_nudge in (False, True):
        results = judge(issues, built, cfg, fc, ana, leads, args.every, less_nudge)
        print()
        print("### " + ("The analysis less its nudge, as at an ungauged creek" if less_nudge else "As published"))
        print()
        compare(results, cfg)
        for v in VARIANTS:
            print()
            print(f"#### {v[0].upper() + v[1:]}")
            print()
            table(results, cfg, v)
    return 0


if __name__ == "__main__":
    sys.exit(main())
