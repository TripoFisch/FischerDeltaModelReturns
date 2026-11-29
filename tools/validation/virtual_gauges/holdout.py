"""Held-out test of the virtual gauges' runoff method (issue #116;
fdmr_plugins.river_routing.runoff), and NOAA's National Water Model beside it.

    python -I tools/validation/virtual_gauges/holdout.py [--cache DIR] [--smap CSV] > tables.md

For each catchment in catchments.json beside this file (built by
tools/catchments.py, the same way as the region's), over water years 2017 to
2026:

- its storms: runs of days with the gauge's daily flow above its 98th
  percentile, merged across gaps of up to 3 days, from a day before to three
  days after (as tools/validation/storm_inflow);
- the storm water measured: the gauge's daily mean (ref:usgs_waterdata) above
  its base, the least flow of the three days before, summed over the storm;
- the method's estimate of the same, from the Weather Service's daily rain
  analysis over the catchment (ref:nws_precip; the national file for each
  day, its cells within 1.5 km of the catchment's 2 km points, as the runner's
  adapter averages them), each storm's curve number set by the root zone's
  wetness percentile at its start where `--smap` gives one (a CSV of
  catchment id, date, percentile from SMAP Level 4, ref:smap_l4), the average
  condition where not;
- the National Water Model's (v3.0 retrospective, ref:nwm_retro3, to January
  2023) at the catchment's outlet flowline, treated the same as the gauge.

Nothing in the method was set from any of these storms: all are held out.
Prints the tables of results.md.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import statistics
import sys
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
from fdmr_adapters import nws_precip  # noqa: E402
from fdmr_adapters.areas import members  # noqa: E402
from fdmr_plugins.river_routing import runoff  # noqa: E402

CFS = 0.028316846592
START, END = "2016-10-01", "2026-11-27"
PCT = 98
SPIN_UP_DAYS = 10
USGS = "https://api.waterdata.usgs.gov/ogcapi/v0/collections"
NWM = "https://noaa-nwm-retrospective-3-0-pds.s3.amazonaws.com/CONUS/zarr/chrtout.zarr"
NWM_T0 = dt.datetime(1979, 2, 1, 1)  # its hours count from here
NWM_END = dt.date(2023, 1, 31)
CACHE = Path(tempfile.gettempdir()) / "fdmr-virtual-holdout"


def fetch(url: str) -> bytes:
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "fdmr-validation"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or attempt == 4:  # not there: no use asking again
                raise
            time.sleep(5 * (attempt + 1))
        except Exception:
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError


def cached_json(url: str):
    f = CACHE / "json" / (hashlib.sha1(url.encode()).hexdigest() + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    d = json.loads(fetch(url).decode("utf-8"))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d), encoding="utf-8")
    return d


def usgs_daily(site: str) -> dict[dt.date, float]:
    out, url = {}, f"{USGS}/daily/items?" + urllib.parse.urlencode({
        "monitoring_location_id": f"USGS-{site}", "parameter_code": "00060", "statistic_id": "00003",
        "time": f"{START}/{END}", "f": "json", "limit": 10000})
    while url:
        d = cached_json(url)
        for f in d.get("features", []):
            p = f["properties"]
            if p.get("value") not in (None, ""):
                out[dt.date.fromisoformat(p["time"][:10])] = float(p["value"]) * CFS
        url = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None)
    return out


def storms(q: dict[dt.date, float]) -> list[list[dt.date]]:
    vals = sorted(q.values())
    thr = vals[int(len(vals) * PCT / 100)]
    days = sorted(d for d, v in q.items() if v >= thr)
    ev: list[list[dt.date]] = []
    for d in days:
        if ev and (d - ev[-1][-1]).days <= 4:
            ev[-1].append(d)
        else:
            ev.append([d])
    return [[e[0] + dt.timedelta(days=k) for k in range(-1, (e[-1] - e[0]).days + 4)] for e in ev]


class Rain:
    """Daily rain (mm, the 24 hours to 12:00 UTC of the date) over each catchment, from the national files."""

    def __init__(self, catchments: dict) -> None:
        self.areas = {k: {"site": k, "points": c["points"], "radius_m": 1500.0, "nearest": True} for k, c in catchments.items()}
        self.masks = None

    def day(self, d: dt.date) -> dict[str, float] | None:
        """None where the day's file is not posted (the archive has none before 2017)."""
        f = CACHE / "stageiv" / f"{d:%Y%m%d}.json"
        if f.exists():
            got = json.loads(f.read_text(encoding="utf-8"))
            if got.get("missing"):
                return None
            if set(self.areas) <= set(got):
                return got
        try:
            g = nws_precip.read(fetch(nws_precip.URL.format(y=d.year, m=d.month, d=d.day)))
        except Exception as e:  # noqa: BLE001
            print(f"  stage IV {d}: {e}", file=sys.stderr)
            if isinstance(e, urllib.error.HTTPError) and e.code == 404:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(json.dumps({"missing": True}), encoding="utf-8")
            return None
        if self.masks is None:
            xx, yy = np.meshgrid(g["x"], g["y"])
            lon, lat = nws_precip.lonlat(xx, yy)
            self.masks = {k: members(lat, lon, a) for k, a in self.areas.items()}
        got = {}
        for k, m in self.masks.items():
            v = g["observation"][m]
            v = v[np.isfinite(v)]
            got[k] = float(v.mean()) * nws_precip.INCH_MM if v.size else 0.0
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(got), encoding="utf-8")
        return got


class Nwm:
    """The National Water Model v3.0 retrospective's hourly flow at a flowline, by chunk."""

    def __init__(self) -> None:
        self.index: dict[int, int] | None = None

    def _ids(self) -> np.ndarray:
        f = CACHE / "nwm" / "feature_id.npy"
        if f.exists():
            return np.load(f)
        from compression import zstd

        a = np.frombuffer(zstd.decompress(fetch(f"{NWM}/feature_id/0")), dtype="<i8")
        f.parent.mkdir(parents=True, exist_ok=True)
        np.save(f, a)
        return a

    def hourly(self, comid: int, t0: dt.datetime, t1: dt.datetime) -> dict[dt.datetime, float]:
        from compression import zstd

        if self.index is None:
            ids = self._ids()
            self.index = {int(v): i for i, v in enumerate(ids)}
        j = self.index.get(comid)
        if j is None:
            return {}
        h0, h1 = int((t0 - NWM_T0).total_seconds() // 3600), int((t1 - NWM_T0).total_seconds() // 3600)
        out = {}
        for c in range(max(0, h0) // 672, h1 // 672 + 1):
            f = CACHE / "nwm" / f"{comid}_{c}.npy"
            if f.exists():
                col = np.load(f)
            else:
                raw = np.frombuffer(zstd.decompress(fetch(f"{NWM}/streamflow/{c}.{j // 30000}")), dtype="<i4").reshape(-1, 30000)
                col = raw[:, j % 30000].astype(float)
                np.save(f, col)
            for k, v in enumerate(col):
                if v != -999900:
                    out[NWM_T0 + dt.timedelta(hours=c * 672 + k)] = v * 0.009999999776482582
        return out

    def daily(self, comid: int, d0: dt.date, d1: dt.date) -> dict[dt.date, float]:
        h = self.hourly(comid, dt.datetime(d0.year, d0.month, d0.day) + dt.timedelta(hours=8),
                        dt.datetime(d1.year, d1.month, d1.day) + dt.timedelta(hours=32))
        days: dict[dt.date, list[float]] = {}
        for t, v in h.items():  # Pacific Standard Time days, as USGS's daily means
            days.setdefault((t - dt.timedelta(hours=8)).date(), []).append(v)
        return {d: sum(v) / len(v) for d, v in days.items() if len(v) >= 20}


NWM_BASE_H = 72  # the storm part's base: the least of the hours before (fdmr_runner.virtual NWM_BASE_H)


def nwm_rule(nwm: Nwm, comid: int, e: list[dt.date]) -> float | None:
    """The National Water Model's storm water over the storm's days as the
    virtual gauges take it: each hour's flow above its own least of the
    NWM_BASE_H hours before (runoff.storm_part), m3."""
    t0 = dt.datetime(e[0].year, e[0].month, e[0].day) + dt.timedelta(hours=8)  # Pacific Standard Time days
    t1 = dt.datetime(e[-1].year, e[-1].month, e[-1].day) + dt.timedelta(hours=32)
    h = nwm.hourly(comid, t0 - dt.timedelta(hours=NWM_BASE_H), t1)
    hours = [t0 - dt.timedelta(hours=NWM_BASE_H) + dt.timedelta(hours=k) for k in range(int((t1 - t0).total_seconds() // 3600) + NWM_BASE_H)]
    if sum(1 for t in hours if t in h) < 0.9 * len(hours):
        return None
    part = runoff.storm_part([h.get(t) for t in hours], NWM_BASE_H)
    return sum(v for v in part[NWM_BASE_H:] if v is not None) * 3600


def storm_water(q: dict[dt.date, float], e: list[dt.date]) -> float | None:
    """Water above the base (the least of the three days before), m3."""
    before = [q.get(e[0] - dt.timedelta(days=k)) for k in (1, 2, 3)]
    if any(v is None for v in before) or any(q.get(d) is None for d in e):
        return None
    base = min(before)
    return sum(max(0.0, q[d] - base) for d in e) * 86_400


def estimate(c: dict, rain: Rain, e: list[dt.date], wet: dict | None, key: str) -> tuple[float | None, float | None]:
    """The method's storm water (m3) over the storm's days, and the wetness
    used; None where a day of rain is missing (never taken as none)."""
    days = [e[0] - dt.timedelta(days=SPIN_UP_DAYS - k) for k in range(SPIN_UP_DAYS)] + e
    hourly = []
    for d in days:
        got = rain.day(d)
        if got is None or key not in got:
            return None, None
        hourly += [got[key] / 24.0] * 24  # the 24 hours to 12:00 UTC: close enough to the day, at a day's resolution
    used = []

    def retention_at(i: int) -> float:
        d = days[i // 24]
        p = None
        if wet:
            for back in range(0, 11):
                p = wet.get((key, d - dt.timedelta(days=back)))
                if p is not None:
                    break
        used.append(p)
        return runoff.retention_mm(runoff.cn_for_wetness(c["cn"]["dry"], c["cn"]["average"], c["cn"]["wet"], p))

    q = runoff.flow_m3s(runoff.storm_runoff(hourly, retention_at), c["area_km2"], c["lag_h"])
    return sum(q[SPIN_UP_DAYS * 24:]) * 3600, (used[-1] if used else None)


def summary(pairs: list[tuple[float, float]]) -> list[str]:
    """Storms, median ratio estimated over measured, the share within a factor of two, median error as a share of the measured."""
    pairs = [(a, b) for a, b in pairs if b > 0]
    if not pairs:
        return ["0", "-", "-", "-"]
    ratio = [a / b for a, b in pairs]
    within = sum(1 for r in ratio if 0.5 <= r <= 2) / len(ratio)
    err = [abs(a - b) / b for a, b in pairs]
    return [str(len(pairs)), f"{statistics.median(ratio):.2f}", f"{within:.0%}", f"{statistics.median(err):.0%}"]


def row(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def prefetch(cfg: dict, built: dict, rain: Rain, nwm: Nwm, workers: int = 8) -> None:
    """Every storm's rain days and National Water Model chunks, fetched in parallel into the cache."""
    from concurrent.futures import ThreadPoolExecutor

    days, chunks = set(), set()
    for key, c in built.items():
        for e in storms(usgs_daily(cfg[key]["usgs_site"])):
            days |= {e[0] - dt.timedelta(days=SPIN_UP_DAYS - k) for k in range(SPIN_UP_DAYS)} | set(e)
            if e[-1] <= NWM_END:
                chunks.add((c["outlet_comid"], e[0] - dt.timedelta(days=3), e[-1]))
    todo = sorted(d for d in days if not (CACHE / "stageiv" / f"{d:%Y%m%d}.json").exists())
    print(f"prefetch: {len(todo)} rain days, {len(chunks)} model windows", file=sys.stderr, flush=True)
    if todo:
        rain.day(todo[0])  # the cells' masks, once
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(rain.day, todo[1:]))
    nwm._ids()
    if nwm.index is None:
        nwm.index = {int(v): i for i, v in enumerate(nwm._ids())}
    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(lambda w: nwm.daily(*w), sorted(chunks)))


def main() -> int:
    global CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=CACHE)
    ap.add_argument("--smap", type=Path, help="CSV: catchment, date (YYYY-MM-DD), root-zone wetness percentile")
    args = ap.parse_args()
    CACHE = args.cache
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = {g["id"]: g for g in tomllib.loads((HERE / "catchments.toml").read_text(encoding="utf-8"))["gauge"]}
    built = json.loads((HERE / "catchments.json").read_text(encoding="utf-8"))["catchments"]
    wet = None
    if args.smap:
        wet = {(r[0], dt.date.fromisoformat(r[1])): float(r[2]) for r in csv.reader(args.smap.open(encoding="utf-8")) if r and r[0] != "catchment"}
    rain, nwm = Rain(built), Nwm()
    prefetch(cfg, built, rain, nwm)
    rows, pooled, pooled_nwm, pooled_avg = [], [], [], []
    rule: dict[str, list[tuple[float, float]]] = {}  # the National Water Model's storm part, as the virtual gauges take it (#151)
    storm_rows = []
    for key, c in built.items():
        g = cfg[key]
        q = usgs_daily(g["usgs_site"])
        if len(q) < 300:
            print(f"{key}: {len(q)} days of record", file=sys.stderr)
        ev = storms(q) if len(q) >= 60 else []
        mine, theirs, mine_n, avg = [], [], [], []
        for e in ev:
            meas = storm_water(q, e)
            if meas is None or meas <= 0:
                continue
            est, p = estimate(c, rain, e, wet, key)
            if est is None:
                continue
            est_avg, _ = estimate(c, rain, e, None, key) if wet else (est, None)
            mine.append((est, meas))
            avg.append((est_avg, meas))
            n_w = None
            if e[-1] <= NWM_END:
                nq = nwm.daily(c["outlet_comid"], e[0] - dt.timedelta(days=3), e[-1])
                n_w = storm_water(nq, e)
                if n_w is not None:
                    theirs.append((n_w, meas))
                    mine_n.append((est, meas))
                    r_w = nwm_rule(nwm, c["outlet_comid"], e)
                    if r_w is not None:
                        rule.setdefault(key, []).append((r_w, meas))
            storm_rows.append(f"| {g['name'].split(' (')[0]} | {e[1]:%d %b %Y} | {len(e)} | {meas / 1e6:.2f} | {est / 1e6:.2f} | "
                              f"{'-' if n_w is None else f'{n_w / 1e6:.2f}'} | {'-' if p is None else f'{p:.0f}'} |")
            print(f"{key} {e[1]} measured {meas / 1e6:.2f} hm3, estimated {est / 1e6:.2f}, NWM {n_w and n_w / 1e6}", file=sys.stderr)
        pooled += mine
        pooled_nwm += theirs
        pooled_avg += avg
        rows.append((g["name"], c, mine, theirs, mine_n, avg))
    print("| Catchment | Area (km²) | CN dry / average / wet | Lag (h) | Storms | Estimated over measured, median | Within a factor of two | Median error "
          "| NWM: storms | over measured | within ×2 | median error | Ours on those storms: storms | over measured | within ×2 | median error |")
    print("| " + " | ".join(["---"] * 16) + " |")
    for name, c, mine, theirs, mine_n, _ in rows:
        cn = c["cn"]
        print(row([name, f"{c['area_km2']:.0f}", f"{cn['dry']:.0f} / {cn['average']:.0f} / {cn['wet']:.0f}", f"{c['lag_h']:.1f}",
                   *summary(mine), *summary(theirs), *summary(mine_n)]))
    print(row(["All", "", "", "", *summary(pooled), *summary(pooled_nwm), *summary([p for *_, mn, _ in rows for p in mn])]))
    both = [(e, n, m) for *_, theirs, mine_n, _ in rows for (n, m), (e, _) in zip(theirs, mine_n) if m > 0]

    def closer(pairs) -> str:  # nearer the measured than leaving the water out (a 100% error)
        pairs = [(a, b) for a, b in pairs if b > 0]
        return f"{sum(1 for a, b in pairs if abs(a - b) < b) / len(pairs):.0%} of {len(pairs)}" if pairs else "-"

    print(f"\nCloser to the measured storm water than leaving it out: the estimate in {closer(pooled)} storms; "
          f"the National Water Model in {closer(pooled_nwm)}; the estimate on the same storms in {closer([(e, m) for e, _, m in both])}. "
          f"The estimate is nearer than the National Water Model in "
          f"{sum(1 for e, n, m in both if abs(e - m) < abs(n - m)) / len(both):.0%} of those.")
    if wet:
        print("\nWith the average condition only (no SMAP): " + row(summary(pooled_avg)) + f" closer than leaving it out in {closer(pooled_avg)} storms.")
    print(f"\n## The National Water Model's storm part: its flow above its own least of the {NWM_BASE_H} hours before (#151)\n")
    print("| Catchment | Storms | Over measured, median | Within ×2 | Median error | Nearer than leaving it out |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name, key in [(cfg[k]["name"], k) for k in built]:
        if rule.get(key):
            print(row([name, *summary(rule[key]), closer(rule[key])]))
    allr = [p for v in rule.values() for p in v]
    print(row(["All", *summary(allr), closer(allr)]))
    print("\n| Catchment | Storm (its first day over the percentile) | Days | Measured (hm³) | Estimated (hm³) | NWM (hm³) | Wetness percentile at its start |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    print("\n".join(storm_rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
