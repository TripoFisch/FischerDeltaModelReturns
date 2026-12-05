"""Flooded ground against the radar, February 2025 (#125).

McCormack-Williamson Tract's block (regions/sf-bay-delta/ground.toml, built
by fdmr_runner.ground_build from USGS 3DEP) is driven through the flood
of February 2025 by the level measured at its weir: the Mokelumne at
Benson's Ferry (CDEC BEN, river stage, feet on NAVD88 as CDEC states its
zero; ref:cdec), hourly, every bank face given that level. The block runs on
our own solver (fdmr_py.saint_venant_run), 5-minute steps, from still water
at the first level.

What it gives, hourly: the water the tract holds, and the ground under water,
read from that volume as a level surface over the block's beds (the tract is
small and its water slow: the surface is taken flat to read the extent).

What it is judged on: NASA JPL's OPERA DSWx-S1 radar water maps
(ref:opera_dswx_s1; fetch_water.py, run where the Earthdata token is), each
pass over the tract's cells:
- the tract's water area, seen against modelled, at each pass;
- per cell (a cell water where the radar saw water over half its seen
  pixels), hits, misses and false alarms, and the critical success index,
  hits / (hits + misses + false alarms).

The block is the ground as it stood on the run's first day: 3DEP's lidar
(flown January 2018) with the levee works in force then (ground.toml
`works`, #164): by January 2025 the tract was open to Dead Horse Cut through
the south-west levee lowered in 2024. The level at its banks is not Benson's
Ferry's: Dead Horse Cut lies about 6 km below the gauge, where a flood stands
lower. The network run (network.py) gives each face its own node's level.

    python check.py --fetch          read Benson's Ferry's stage into stage_ben.json
    python check.py [--water FILE]   run, score against the radar if given, print
    python check.py --write [--water FILE]   and write results.json
    python check.py --check          fail if results.json is not what the model gives now
    python check.py --negative       every other area on the same stage: write negative.json (#164)
    python check.py --area NAME [--water FILE]   another area on the same stage, scored against the radar
"""

from __future__ import annotations

import json
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))

from fdmr_adapters.cdec import BASE, to_utc  # noqa: E402
from fdmr_plugins.flooded import KY, metres_per_lon  # noqa: E402
from fdmr_plugins.flooded.ground import load  # noqa: E402

FT = 0.3048
AREA = "mccormack_williamson"
STATION = "BEN"
# CDEC's stage stations read here; both on a zero datum of 0.0 ft NAVD88 (CDEC station pages, read 30 Nov 2026).
NAMES = {"BEN": "Mokelumne River at Benson's Ferry", "MCC": "Cosumnes River at McConnell"}
START, END = "2025-01-20", "2025-03-16"  # the run; February's flood with a fortnight either side
DT = 300.0
STAGE = HERE / "stage_ben.json"
RESULTS = HERE / "results.json"


def utc(s: str) -> int:
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp())


def fetch(start: str = START, end: str = END, path: Path = STAGE, station: str = STATION) -> None:
    """A CDEC station's hourly stage over [start, end] into `path` (Benson's Ferry's by default)."""
    q = urlencode({"Stations": station, "SensorNums": 1, "dur_code": "H", "Start": start, "End": end})
    with urllib.request.urlopen(f"{BASE}?{q}", timeout=120) as r:
        rows = json.load(r)
    vals = [[to_utc(r["date"]), round(r["value"] * FT, 4)] for r in rows
            if r.get("value") is not None and r["value"] > -9000 and (r.get("units") or "").strip() == "FEET"]
    path.write_text(json.dumps({
        "about": f"{NAMES[station]} (CDEC {station}, sensor 1, river stage, hourly), m on NAVD88 "
                 "(CDEC: zero datum 0.0 ft NAVD 88), read " + datetime.now(timezone.utc).strftime("%d %b %Y") +
                 " from CDEC (ref:cdec). Times s since 1970 UTC.", "station": station, "values": vals}) + "\n", encoding="utf-8")
    print(f"{len(vals)} readings written to {path.name}")


def flooded_cells(bed: np.ndarray, dx: float, volume: float) -> tuple[float, np.ndarray]:
    """The level whose flat surface over the beds holds `volume` (bisection),
    and the cells under water at it."""
    wet = np.isfinite(bed)
    b = bed[wet]
    if volume <= 0:
        return float(b.min()), np.zeros(bed.shape, bool)
    lo, hi = float(b.min()), float(b.max()) + volume / (dx * dx * len(b)) + 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if np.clip(mid - b, 0, None).sum() * dx * dx < volume:
            lo = mid
        else:
            hi = mid
    level = 0.5 * (lo + hi)
    return level, wet & (np.nan_to_num(bed, nan=np.inf) < level)


def run_block(area: str = AREA) -> dict:
    """The area's block alone, every bank face on Benson's Ferry's measured stage."""
    import fdmr_py

    # the ground as it stood on the run's first day (its works in force then), the area itself even where a tidal pool carries it
    name, block = next((n, b) for n, b in load(ROOT / "regions/sf-bay-delta", None, date.fromisoformat(START)) if n == area)
    st = json.loads(STAGE.read_text(encoding="utf-8"))["values"]
    ts, zs = np.array([v[0] for v in st], float), np.array([v[1] for v in st], float)
    t0, t1 = utc(START) + 8 * 3600, utc(END)  # the gauge's first whole day, PST
    steps = int((t1 - t0) // DT)
    level = np.interp(t0 + DT * np.arange(1, steps + 1), ts, zs).tolist()
    spec = list(block.spec())
    spec[5] = [(0, faces, crest) for _, faces, crest in spec[5]]  # every bank on the gauge's level
    k = len(spec[5])
    start = float(np.interp(t0, ts, zs))
    every = int(3600 // DT)
    _, _, e, _ = fdmr_py.saint_venant_run(1, [], [], [], [tuple(spec)], ([start], [], [[start]]), DT, steps, every, 0.6, 1e-6,
                                          [(0, level)], [], [])
    bed = np.array(block.bed, float)
    hours = []
    for r, row in enumerate(e[1:], start=1):
        t = t0 + r * every * DT
        vol = row[k]
        lev, wet = flooded_cells(bed, block.dx, vol)
        hours.append({"t": int(t), "stage_m": round(float(np.interp(t, ts, zs)), 3), "inflow_m3s": round(sum(row[:k]), 2),
                      "volume_m3": round(vol), "level_m": round(lev, 3), "wet_km2": round(wet.sum() * block.dx ** 2 / 1e6, 3),
                      "wet": wet})
    return {"block": block, "hours": hours, "t0": t0}


def radar_cells(block, water_file: Path) -> list[dict]:
    """Each radar pass over the block's cells: per cell, the share of its seen
    pixels that were water (NaN where none was seen)."""
    from fdmr_geo import lonlat_from_utm
    from fdmr_adapters.opera import CLASSIFICATION_VERSION

    d = np.load(water_file)
    if "classification_version" not in d or int(d["classification_version"]) != CLASSIFICATION_VERSION:
        d.close()
        raise ValueError("Stale OPERA mosaic: refetch raw S1 WTR with fetch_water.py; legacy binary masks cannot recover inundated vegetation")
    rows, cols = d["water"].shape[1:]
    xs = float(d["x0"]) + (np.arange(cols) + 0.5) * float(d["dx"])
    ys = float(d["y0"]) - (np.arange(rows) + 0.5) * float(d["dx"])
    ee, nn = np.meshgrid(xs, ys)
    lon, lat = lonlat_from_utm(ee, nn, int(d["zone"]))
    kx = metres_per_lon(block.lat0 + block.ny * block.dx / KY / 2)
    ci = np.floor((lon - block.lon0) * kx / block.dx).astype(int)
    cj = np.floor((lat - block.lat0) * KY / block.dx).astype(int)
    inside = (ci >= 0) & (ci < block.nx) & (cj >= 0) & (cj < block.ny)
    cell = np.where(inside, cj * block.nx + ci, -1)
    bed = np.array(block.bed, float)
    on = inside.copy()
    on[inside] = np.isfinite(bed[cell[inside]])
    out = []
    n = block.nx * block.ny
    for t, g in zip(d["t"], d["water"]):
        seen = on & (g != 255)
        if seen.sum() < 0.5 * on.sum():
            continue
        sc = np.bincount(cell[seen], minlength=n).astype(float)
        wc = np.bincount(cell[seen & (g == 1)], minlength=n).astype(float)
        share = np.where(sc > 0, wc / np.maximum(sc, 1), np.nan)
        out.append({"t": int(t), "share": share, "seen": float(seen.sum() / on.sum())})
    return out


def score(model: dict, passes: list[dict]) -> list[dict]:
    block, hours = model["block"], model["hours"]
    bed = np.array(block.bed, float)
    land = np.isfinite(bed)
    ht = np.array([h["t"] for h in hours])
    out = []
    for p in passes:
        if p["t"] < ht[0] or p["t"] > ht[-1]:
            continue
        h = hours[int(np.argmin(np.abs(ht - p["t"])))]
        seen = land & np.isfinite(p["share"])
        obs = seen & (np.nan_to_num(p["share"]) >= 0.5)
        mod = seen & h["wet"]
        hits, misses, false = int((obs & mod).sum()), int((obs & ~mod).sum()), int((~obs & mod).sum())
        cell_km2 = block.dx ** 2 / 1e6
        out.append({"t": p["t"], "when": datetime.fromtimestamp(p["t"], timezone.utc).strftime("%Y-%m-%d %H:%M"),
                    "seen_share": round(p["seen"], 2), "radar_wet_km2": round(obs.sum() * cell_km2, 2),
                    "model_wet_km2": round(mod.sum() * cell_km2, 2), "hits": hits, "misses": misses, "false_alarms": false,
                    "csi": round(hits / (hits + misses + false), 3) if hits + misses + false else None,
                    "stage_m": h["stage_m"]})
    return out


def results(water: Path | None, area: str = AREA) -> dict:
    m = run_block(area)
    block = m["block"]
    daily = {}
    for h in m["hours"]:
        day = datetime.fromtimestamp(h["t"] - 8 * 3600, timezone.utc).strftime("%Y-%m-%d")
        d = daily.setdefault(day, {"stage_max_m": -1e9, "wet_km2_max": 0.0, "volume_m3_end": 0})
        d["stage_max_m"] = max(d["stage_max_m"], h["stage_m"])
        d["wet_km2_max"] = max(d["wet_km2_max"], h["wet_km2"])
        d["volume_m3_end"] = h["volume_m3"]
    out = {"area": area, "station": STATION, "run": [START, END], "step_s": DT,
           "block": {"cells": int(np.isfinite(np.array(block.bed, float)).sum()), "dx_m": round(block.dx, 1),
                     "assumptions": block.assumptions},
           "peak": max(({"when": datetime.fromtimestamp(h["t"], timezone.utc).strftime("%Y-%m-%d %H:%M"), "stage_m": h["stage_m"],
                         "wet_km2": h["wet_km2"], "volume_m3": h["volume_m3"]} for h in m["hours"]), key=lambda x: x["volume_m3"]),
           "daily": daily}
    if water:
        out["passes"] = score(m, radar_cells(block, water))
    return out


def table(res: dict) -> str:
    lines = [f"Block: {res['block']['cells']} cells of {res['block']['dx_m']} m. Peak held {res['peak']['volume_m3']:,} m³, "
             f"{res['peak']['wet_km2']} km² under water, {res['peak']['when']} UTC (stage {res['peak']['stage_m']} m)."]
    if "passes" in res:
        lines += ["", "| Pass (UTC) | Seen | Radar water km² | Model water km² | Hits | Misses | False alarms | CSI |",
                  "|---|---|---|---|---|---|---|---|"]
        for p in res["passes"]:
            lines.append(f"| {p['when']} | {p['seen_share']:.0%} | {p['radar_wet_km2']} | {p['model_wet_km2']} | {p['hits']} | "
                         f"{p['misses']} | {p['false_alarms']} | {p['csi'] if p['csi'] is not None else ''} |")
    return "\n".join(lines)


def negative() -> list[dict]:
    """The negative check (#164): every area but McCormack-Williamson Tract,
    each bank face on Benson's Ferry's stage, February 2025. The radar saw
    none of them flood over a bank, so none should take water. Benson's
    Ferry stands at the head of these tracts: their nodes downstream stood
    lower, so this is the harder test."""
    out = []
    for name, _ in load(ROOT / "regions/sf-bay-delta", None, date.fromisoformat(START)):
        if name == AREA:
            continue
        hours = run_block(name)["hours"]
        peak = max(hours, key=lambda h: h["volume_m3"])
        out.append({"area": name, "peak_m3": peak["volume_m3"], "peak_wet_km2": peak["wet_km2"],
                    "peak_on": datetime.fromtimestamp(peak["t"], timezone.utc).isoformat()})
        print(out[-1], flush=True)
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["--fetch"]:
        fetch()
        return 0
    if argv[:1] == ["--negative"]:
        res = negative()
        (HERE / "negative.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
        return 0
    water = Path(argv[argv.index("--water") + 1]) if "--water" in argv else None
    if "--area" in argv:  # another area, scored against the radar: printed, results.json left as it is
        print(table(json.loads(json.dumps(results(water, argv[argv.index("--area") + 1])))))
        return 0
    if "--check" in argv:
        old = json.loads(RESULTS.read_text(encoding="utf-8"))
        res = json.loads(json.dumps(results(None)))
        old.pop("passes", None)  # the radar's passes are judged where the file is (not in CI)
        if old != res:
            sys.exit(f"{RESULTS.name} is not what the model gives now: run check.py --write --water <file>")
        print("results.json matches the model")
        return 0
    res = json.loads(json.dumps(results(water)))
    print(table(res))
    if "--write" in argv:
        RESULTS.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
