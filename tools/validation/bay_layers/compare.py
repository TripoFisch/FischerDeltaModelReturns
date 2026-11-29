"""The Bay's published layers against USGS's cruise profiles (issue #122).

For every USGS water-quality cruise cast (ref:usgs_sfbay_wq; CTD profiles in
1 m bins) inside NOAA's archive of SFBOFS nowcasts, at a station within
`--near-m` of a node of the Bay's coarse mesh: NOAA's nowcast for the nearest
hour, fetched as the Bay step fetches it and put through the same code
(fdmr_plugins.fvcom.fields.layers_of: NOAA's 20 sigma layers remapped to the
published layers, then averaged over the node's patch). The cast is put into
the same layers by the same law (fdmr_plugins.layers.remap): its bins, each
0.5 m either side of its depth, against the layers' depths at the station,
the scheme's fractions of the local depth (NOAA's still depth at its nearest
fine node plus its water level that hour, or the cast's own reach if deeper).
A cast reaches neither the surface nor the bed, so each layer takes the mean
of the part of it the cast covers.

This is NOAA's salinity before the Bay step's station correction: that adds
the same amount to every layer (fdmr_plugins.fvcom.correct), so it moves the
surface and the bed together and leaves the stratification (surface less
bed) as compared here, but for weakening it where a layer would otherwise go
below zero salinity. The same layers at NOAA's fine node nearest each
station (`fine` in the output) show what the coarse mesh's averaging over
each node's patch changes.

usage (on the runner, PYTHONPATH at a checkout's python/):
  compare.py WORK_DIR REGION_DIR CACHE_DIR [--near-m 1000] [--json OUT]

WORK_DIR is the Bay step's (layout.json, mesh.npz, template.nc; only read).
CACHE_DIR keeps the cruise data and each hour's layers, so a second run
fetches nothing again.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import tomllib
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

import fdmr_geo
from fdmr_adapters import noaa_ofs
from fdmr_adapters.http import USER_AGENT
from fdmr_plugins.fvcom import fields, mesh
from fdmr_plugins.fvcom.layout import Layout
from fdmr_plugins.layers import remap

HERE = Path(__file__).resolve().parent
CRUISES = "https://sfbay.wr.usgs.gov/water-quality-database/cruisedata.php?year={year}"
YEARS = (2024, 2025, 2026)
PACIFIC = ZoneInfo("America/Los_Angeles")  # USGS gives local time, PST or PDT
CYCLES = [3, 9, 15, 21]
HOUR = 3600
# Sub-embayments by station, for the table: Suisun Bay, Carquinez Strait and
# San Pablo Bay (649 to 15), Central Bay (16 to 22), South Bay (23 to 36).
PARTS = ("North (Suisun to San Pablo)", "Central", "South")


def part_of(station: float) -> str:
    if station >= 649 or station <= 15:
        return PARTS[0]
    return PARTS[1] if station <= 22 else PARTS[2]


def stations() -> dict[float, dict]:
    rows = [r for r in csv.reader(open(HERE / "stations.csv", encoding="utf-8")) if r and not r[0].startswith("#")]
    head = rows[0]
    return {float(r[0]): dict(zip(head, r)) for r in rows[1:]}


def cruise_rows(cache: Path) -> list[dict]:
    out = []
    for y in YEARS:
        f = cache / f"usgs_cruises_{y}.json"
        if not f.exists():
            req = urllib.request.Request(CRUISES.format(year=y), headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=300) as r:
                f.write_bytes(r.read())
        out += json.loads(f.read_text(encoding="utf-8"))["data"]
    return out


def casts(rows: list[dict]) -> list[dict]:
    """One profile per cast: its time (UTC), station and 1 m bins."""
    by: dict[tuple, list] = defaultdict(list)
    for r in rows:
        if r.get("salin") in (None, "") or r.get("depth") in (None, ""):
            continue
        by[(r["date"], r["time"], float(r["stat"]))].append(r)
    out = []
    for (date, hm, st), rs in by.items():
        h, m = (int(x) for x in hm.split(":"))
        local = datetime.strptime(date, "%Y-%m-%d").replace(hour=h, minute=m, tzinfo=PACIFIC)
        rs = sorted(rs, key=lambda r: float(r["depth"]))
        out.append({"t": int(local.timestamp()), "date": date, "station": st,
                    "depth": np.array([float(r["depth"]) for r in rs]),
                    "salinity": np.array([float(r["salin"]) for r in rs]),
                    "temperature": np.array([float(r["temp"]) if r.get("temp") not in (None, "") else np.nan for r in rs])})
    return out


def hour_layers(layout: Layout, coarse: mesh.Coarse, sigma: np.ndarray, bounds: np.ndarray, t: int, path: Path,
                fine_nodes: np.ndarray) -> bool:
    """NOAA's nowcast for hour t as the Bay step reads it: the published layers
    on the coarse mesh, and the water level at the fine nodes; also the same
    layers at `fine_nodes` (the stations' nearest) before the coarse mesh's
    averaging over each node's patch. False if the archive does not hold it."""
    if path.exists():
        with np.load(path) as h:
            if "fine_nodes" in h.files and np.array_equal(h["fine_nodes"], fine_nodes):
                return True
    url = noaa_ofs.file_url("sfbofs", *noaa_ofs.source_of(t, CYCLES, t + 10 * 86_400))
    if noaa_ofs.size(url) != layout.file_size:
        return False  # not in the archive, or not the layout read from the Bay step's own file
    lo, hi = layout.span(fields.QUALITY_VARS)
    block = noaa_ofs.fetch_range(url, lo, hi)
    if fields.when_of(layout, block, lo) != t:
        raise ValueError(f"{url} does not hold {t}")
    f = fields.layers_of(layout, block, lo, coarse, sigma, bounds)
    f["fine_nodes"] = fine_nodes
    for name, var in (("temperature", "temp"), ("salinity", "salinity")):
        f[f"fine_{name}_layers"] = remap(layout.decode(var, block, lo)[0][:, fine_nodes], sigma, bounds)
    zlo, zhi = layout.span(("zeta",))
    f["zeta"] = layout.decode("zeta", noaa_ofs.fetch_range(url, zlo, zhi), zlo)[0]
    np.savez(path.with_suffix(".tmp.npz"), **f)
    path.with_suffix(".tmp.npz").replace(path)
    return True


def summary(pairs: list[dict], model: str = "model") -> dict:
    """Over the pairs: per layer, the means and the misfit (measured less
    modelled): its mean and RMS; and the stratification (surface less bed).
    `model`: the published node's values ("model") or NOAA's at its nearest
    fine node before the coarse mesh's averaging ("fine")."""
    out: dict = {"casts": len(pairs)}
    for q in ("salinity", "temperature"):
        r: dict = {}
        for k, name in ((0, "surface"), (2, "bed"), ("mean", "depth_mean")):
            m = np.array([p[q]["measured"][k] if k != "mean" else p[q]["measured_mean"] for p in pairs])
            s = np.array([p[q][model][k] if k != "mean" else float(np.mean(p[q][model])) for p in pairs])
            ok = np.isfinite(m) & np.isfinite(s)
            if ok.sum():
                d = m[ok] - s[ok]
                r[name] = {"n": int(ok.sum()), "measured": round(float(m[ok].mean()), 2), "model": round(float(s[ok].mean()), 2),
                           "misfit_mean": round(float(d.mean()), 2), "misfit_rms": round(float(np.sqrt((d ** 2).mean())), 2)}
        ms = np.array([p[q]["measured"][0] - p[q]["measured"][2] for p in pairs])
        mm = np.array([p[q][model][0] - p[q][model][2] for p in pairs])
        ok = np.isfinite(ms) & np.isfinite(mm)
        if ok.sum() > 2:
            r["stratification"] = {"n": int(ok.sum()), "measured": round(float(ms[ok].mean()), 2), "model": round(float(mm[ok].mean()), 2),
                                   "misfit_rms": round(float(np.sqrt(((ms[ok] - mm[ok]) ** 2).mean())), 2),
                                   "correlation": round(float(np.corrcoef(ms[ok], mm[ok])[0, 1]), 2)}
        out[q] = r
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work", type=Path)
    ap.add_argument("region", type=Path)
    ap.add_argument("cache", type=Path)
    ap.add_argument("--near-m", type=float, default=1000.0)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    a.cache.mkdir(parents=True, exist_ok=True)
    (a.cache / "hours").mkdir(exist_ok=True)
    lc = tomllib.loads((a.region / "bay.toml").read_text(encoding="utf-8"))["layers"]
    bounds = np.asarray(lc["bounds"], dtype=float)
    layout = Layout.from_json((a.work / "layout.json").read_text(encoding="utf-8"))
    coarse = mesh.Coarse.load(a.work / "mesh.npz")
    fine = mesh.read_fine(a.work / "template.nc")
    sigma = fields.sigma_interfaces(a.work / "template.nc")

    st = stations()
    node_of, fine_of = {}, {}
    for s, row in st.items():
        lon, lat = float(row["lon"]), float(row["lat"])
        d = np.hypot((coarse.lon - lon) * np.cos(np.radians(lat)), coarse.lat - lat) * fdmr_geo.M_PER_DEG
        if d.min() <= a.near_m:
            node_of[s] = int(np.argmin(d))
            fine_of[s] = int(np.argmin(np.hypot((fine.lon - lon) * np.cos(np.radians(lat)), fine.lat - lat)))
    cs = [c for c in casts(cruise_rows(a.cache)) if c["station"] in node_of]
    hours = sorted({int(round(c["t"] / HOUR)) * HOUR for c in cs})
    path = {t: a.cache / "hours" / f"{datetime.fromtimestamp(t, timezone.utc):%Y%m%dT%H}Z.npz" for t in hours}
    fine_nodes = np.array(sorted(set(fine_of.values())))
    column = {s: int(np.searchsorted(fine_nodes, f)) for s, f in fine_of.items()}
    held = {}
    with ThreadPoolExecutor(4) as pool:
        futs = {t: pool.submit(hour_layers, layout, coarse, sigma, bounds, t, path[t], fine_nodes) for t in hours}
        for k, (t, fu) in enumerate(futs.items()):
            try:
                held[t] = fu.result()
            except Exception as e:  # a missing hour drops its casts, not the run
                print(f"{t} FAILED {e}", flush=True)
                held[t] = False
            if k % 50 == 49:
                print(f"hours: {k + 1} of {len(hours)}", flush=True)

    pairs = []
    for c in cs:
        t = int(round(c["t"] / HOUR)) * HOUR
        if not held.get(t):
            continue
        with np.load(path[t]) as h:
            k, fk = node_of[c["station"]], fine_of[c["station"]]
            depth = float(fine.depth[fk] + h["zeta"][fk])
            top, bottom = c["depth"] - 0.5, c["depth"] + 0.5
            depth = max(depth, float(bottom[-1]))
            src = np.concatenate([top[:1], bottom])
            if not np.allclose(top[1:], bottom[:-1]):
                continue  # bins not one metre apart all the way down: not a plain profile
            p = {"t": c["t"], "date": c["date"], "station": c["station"], "part": part_of(c["station"]), "depth_m": round(depth, 2),
                 "reach_m": [float(top[0]), float(bottom[-1])]}
            for q in ("salinity", "temperature"):
                meas = remap(c[q][:, None], src, bounds * depth, covered_only=True)[:, 0]
                model = h[f"{q}_layers"][:, k].astype(float)
                p[q] = {"measured": meas.tolist(), "model": model.tolist(),
                        "fine": h[f"fine_{q}_layers"][:, column[c["station"]]].astype(float).tolist(),
                        "measured_mean": float(remap(c[q][:, None], src, (0.0, depth), covered_only=True)[0, 0])}
            pairs.append(p)
    used_hours = sorted({int(round(p["t"] / HOUR)) * HOUR for p in pairs})
    out = {"layers": {"bounds": bounds.tolist(), "names": lc["names"]}, "near_m": a.near_m,
           "casts_at_stations": len(cs), "hours_wanted": len(hours), "hours_held": sum(1 for v in held.values() if v),
           "from": min(p["date"] for p in pairs) if pairs else None, "to": max(p["date"] for p in pairs) if pairs else None,
           "cruises": sorted({p["date"] for p in pairs}), "hours_used": len(used_hours),
           "all": summary(pairs), "parts": {name: summary([p for p in pairs if p["part"] == name]) for name in PARTS},
           "fine": {"all": summary(pairs, "fine"), "parts": {name: summary([p for p in pairs if p["part"] == name], "fine") for name in PARTS}}}
    print(json.dumps({k: v for k, v in out.items() if k != "cruises"}, indent=1))
    if a.json:
        a.json.write_text(json.dumps({**out, "pairs": pairs}, indent=1), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
