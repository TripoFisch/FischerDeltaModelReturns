"""Residence time, exposure time and the return coefficient on a network
reach (issue #197): maps by spring and neap tide, as fdmr_runner.exchange
makes the Bay's (`timescales`), after each night's cycle.

    python -m fdmr_runner.network_timescales REGION_DIR WORK_DIR

Reads REGION_DIR/network_timescales.toml and the network reach published in
WORK_DIR/published/latest; writes WORK_DIR/timescales.json, which the reach's
next publish carries (`carry`; docs/format.md, `timescales`). Parcels are
moved by the browser's own engine (fdmr_py.NetworkParcels, the compute
engine's network tracer), with the viewer's dispersion.

The areas are polygons (`[[areas]]`): a channel lies in an area when the
middle of its drawn line does, a pool when its published place does. Water
released at high water is seeded along every channel in an area, a point
every `spacing_m` along it with `per_point` parcels at each, and run on to
the end of the published past. Each parcel keeps its visits to each area
(fdmr_math::visits, the definition the mass balance's "come into the Bay"
shares, #162): its residence time (from first coming in to first leaving;
Monsen et al. 2002, ref:monsen2002), its exposure time (all the time inside,
counting each return; de Brye et al. 2012, ref:debrye2012) and, over many
parcels, the return coefficient, (exposure - residence) / exposure (de
Brauwere et al. 2011, ref:debrauwere2011). A parcel
that leaves the area downstream on the ebb and comes back on the flood is
counted as returning, so the area must leave water room to go and come back:
it should end some way inside the network, not at its sea boundary (the
region's file says where each region's ends).

The tides are the high waters at `tide_at` (the channel nearest it; else the
channel at the network's first sea junction) whose tidal day (a lunar day,
24.84 h, centred on the high water) has the largest and the smallest range
of the level there, among those that leave at least `min_days` of record
after them: spring and neap tide, as the Bay's are chosen. Both run for the
same time, as long as the later one's record allows, so their maps compare.
Where most of a point's water has not left by then, its median residence
time is not known (null): longer than the run.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .backtrace import DISPERSION, Reach, engine, load_reach, locate
from .exchange import AREAS, DAY, HOUR, LUNAR_DAY_H, inside_polygon, scales, utc

FILE = "timescales.json"


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "network_timescales.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def line_point(line: list, fraction: float) -> tuple[float, float]:
    """The point `fraction` of the way along a drawn line (lon, lat)."""
    p = np.asarray(line, dtype=float)
    if len(p) == 1:
        return float(p[0, 0]), float(p[0, 1])
    k = math.cos(math.radians(float(p[:, 1].mean())))
    seg = np.hypot(np.diff(p[:, 0]) * k, np.diff(p[:, 1]))
    total = float(seg.sum())
    if total <= 0:
        return float(p[0, 0]), float(p[0, 1])
    at = fraction * total
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    i = int(np.clip(np.searchsorted(cum, at, side="right") - 1, 0, len(seg) - 1))
    s = (at - cum[i]) / seg[i] if seg[i] > 0 else 0.0
    q = p[i] + s * (p[i + 1] - p[i])
    return float(q[0]), float(q[1])


def place_areas(reach: Reach, areas: list[dict]) -> np.ndarray:
    """Each channel's, then each pool's, areas as a bit mask (bit k + 1 for
    area k; bit 0 is left for the whole network, unused here)."""
    g = reach.geometry
    mid = np.array([line_point(line, 0.5) if line else (np.nan, np.nan) for line in g["lines"]], dtype=float).reshape(-1, 2)
    pools = g.get("pools") or []
    pp = np.array([(p.get("lon", np.nan), p.get("lat", np.nan)) for p in pools], dtype=float).reshape(-1, 2)
    where = np.concatenate([mid, pp])
    masks = np.zeros(len(where), dtype=np.uint8)
    ok = np.isfinite(where).all(axis=1)
    for k, a in enumerate(areas[: AREAS - 1]):
        hit = np.zeros(len(where), dtype=bool)
        hit[ok] = inside_polygon(where[ok, 0], where[ok, 1], a["polygon"])
        masks[hit] |= np.uint8(1 << (k + 1))
    return masks


def seed_points(reach: Reach, masks: np.ndarray, spacing: float) -> list[tuple[int, float, float, float, int]]:
    """Points along every channel in an area, `spacing` m apart and at least
    one a channel, at the middle of equal stretches: (channel, fraction
    along, lon, lat, areas)."""
    out = []
    for c in range(reach.channels):
        if not masks[c]:
            continue
        n = max(1, round(reach.length[c] / spacing))
        line = reach.geometry["lines"][c]
        for i in range(n):
            f = (i + 0.5) / n
            lon, lat = line_point(line, f) if line else (math.nan, math.nan)
            out.append((c, f, lon, lat, int(masks[c])))
    return out


def tide_channel(reach: Reach, cfg: dict) -> int:
    """The channel whose level gives the tide: the one nearest `tide_at`,
    else the first channel at the network's first sea junction."""
    if cfg.get("tide_at"):
        return locate(reach, *cfg["tide_at"])[0]
    for c in range(reach.channels):
        if reach.sea and (reach.up[c] == reach.sea[0] or reach.down[c] == reach.sea[0]):
            return c
    raise ValueError("no tide_at and no sea junction: no tide to choose by")


def level_series(reach: Reach, c: int) -> tuple[np.ndarray, np.ndarray]:
    """The level in channel `c` at every step of the day files: (times, m)."""
    import fdmr_py

    ts, lv = [], []
    for d in reach.days:
        _, _, n, _, steps, t0, step, flds = fdmr_py.read_field_file(str(reach.folder / f"{d}.fdf"))
        got = {name: v for name, _, v in flds}
        if "level" not in got:
            continue
        ts.append(t0 + step * np.arange(steps))
        lv.append(np.asarray(got["level"], dtype=float).reshape(steps, n)[:, c])
    if not ts:
        return np.zeros(0), np.zeros(0)
    return np.concatenate(ts).astype(float), np.concatenate(lv)


def high_waters(ts: np.ndarray, level: np.ndarray, apart_h: float = 8.0) -> list[float]:
    """The times of the high waters: each the highest level within
    `apart_h` hours either side of it (the tide's two highs a day are more
    than 8 hours apart; FDMR's)."""
    out = []
    w = apart_h * HOUR
    for i in range(len(ts)):
        if not math.isfinite(level[i]):
            continue
        near = (ts >= ts[i] - w) & (ts <= ts[i] + w)
        if level[i] >= np.nanmax(level[near]) and (not out or ts[i] - out[-1] > w):
            out.append(float(ts[i]))
    return out


def pick_tides(ts: np.ndarray, level: np.ndarray, t_end: float, min_days: float) -> list[tuple[str, float, float]]:
    """Spring and neap tide: the high waters whose tidal day has the largest
    and the smallest range of `level`, among those with at least `min_days`
    of record after them and a whole tidal day of level about them:
    [(name, time, tidal day range m)]."""
    step = float(np.median(np.diff(ts))) if len(ts) > 1 else HOUR
    half = 0.5 * LUNAR_DAY_H * HOUR
    ranges = {}
    for t in high_waters(ts, level):
        if t > t_end - min_days * DAY:
            continue
        span = level[(ts >= t - half) & (ts <= t + half)]
        span = span[np.isfinite(span)]
        if len(span) >= (2 * half / step) - 1:
            ranges[t] = round(float(span.max() - span.min()), 2)
    if not ranges:
        return []
    spring = max(ranges, key=lambda t: ranges[t])
    neap = min(ranges, key=lambda t: ranges[t])
    return [("spring", spring, ranges[spring]), ("neap", neap, ranges[neap])]


def visits(e, k: int) -> dict[str, np.ndarray]:
    """Every parcel's visits to area `k` that came into it (as
    fdmr_runner.exchange's `Run.visits`)."""
    a = np.array(e.visits(k), dtype=float).reshape(-1, 7)
    return {"tag": a[:, 0].astype(np.int64), "first_in": a[:, 1], "first_out": a[:, 2], "inside_s": a[:, 3],
            "returns": a[:, 4], "now": a[:, 5] > 0, "open": a[:, 6] > 0}


def run(cfg: dict, pub: Path, seed: int = 197) -> dict:
    """The time scales (the module's docstring) on the network reach
    published in `pub`."""
    meta = json.loads((pub / "reach.json").read_text(encoding="utf-8")) if (pub / "reach.json").exists() else {}
    rid = cfg.get("reach") or meta.get("id")
    reach = load_reach(pub / "geometry" / f"{rid}.json", pub / rid)
    areas = cfg["areas"][: AREAS - 1]
    spacing, per = float(cfg.get("spacing_m", 2000.0)), int(cfg.get("per_point", 8))
    masks = place_areas(reach, areas)
    pts = seed_points(reach, masks, spacing)
    tc = tide_channel(reach, cfg)
    ts, level = level_series(reach, tc)
    now = meta.get("now")
    t_now = datetime.strptime(now, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp() if now else math.inf
    past = ts <= t_now
    ts, level = ts[past], level[past]
    out = {"built": utc(time.time()), "reach": rid, "areas": [a["name"] for a in areas], "spacing_m": spacing, "per_point": per,
           "tide_at": [round(v, 5) for v in line_point(reach.geometry["lines"][tc], 0.5)],
           "point_fields": ["lon", "lat", "residence_median_days", "exposure_median_days", "return_coefficient", "still_inside"],
           "tides": []}
    if not len(ts) or not pts:
        out["why"] = "no record" if not len(ts) else "no channel in an area"
        return out
    t_end = float(ts[-1])
    tides = pick_tides(ts, level, t_end, float(cfg.get("min_days", 5.0)))
    if not tides:
        out["why"] = "no high water leaves enough record after it"
        return out
    # Both tides run for the same time, the later one's record, so their maps compare.
    span = min(t_end - t0 for _, t0, _ in tides)
    rng = np.random.default_rng(seed)
    for name, t0, rng_m in tides:
        t_start = time.time()
        t_stop = t0 + span
        e = engine(reach, t0, int(rng.integers(1 << 30)), float(cfg.get("dispersion_m2s", DISPERSION)))
        e.set_place_areas(masks.tolist())
        for k, (c, f, *_rest) in enumerate(pts):
            e.add_release(c, f, t0, 1.0, per, tag=k)
        e.step_to(t_stop)
        by_area = []
        per_area = {}
        for a, area in enumerate(areas):
            v = visits(e, a + 1)
            per_area[a] = v
            mine = [k for k, p in enumerate(pts) if p[4] & (1 << (a + 1))]
            keep = np.isin(v["tag"], mine)
            by_area.append({"area": area["name"], "points": len(mine),
                            "scales": scales({key: x[keep] for key, x in v.items()}, t_stop)})
        points = []
        for k, (_, _, lon, lat, m) in enumerate(pts):
            a = next(a for a in range(len(areas)) if m & (1 << (a + 1)))
            v = per_area[a]
            mine = {key: x[v["tag"] == k] for key, x in v.items()}
            if not len(mine["tag"]):
                continue
            s = scales(mine, t_stop)
            points.append([round(lon, 5), round(lat, 5), s["residence_days"]["median"], s["exposure_days"]["median"],
                           s.get("return_coefficient"), s["still_inside"]])
        out["tides"].append({"tide": name, "release": utc(t0), "tidal_day_range_m": rng_m, "run_days": round(span / DAY, 2),
                             "parcels": per * len(pts), "areas": by_area, "points": points})
        print(f"network_timescales: {name} tide ({len(points)} points, {per * len(pts)} parcels) in "
              f"{time.time() - t_start:.0f} s", flush=True)
    return out


def carry(out_root: Path, folder: Path, entry: dict) -> None:
    """A publish's share: the time scales worked out each night into the
    reach's work dir (`out_root`'s parent), copied into its published
    folder and named in its entry (docs/format.md, `timescales`)."""
    f = Path(out_root).parent / FILE
    if f.exists():
        shutil.copyfile(f, Path(folder) / FILE)
        entry["timescales"] = FILE


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work", help="the network reach's work dir: its published/latest is read, timescales.json written")
    args = ap.parse_args(argv)
    cfg = load(Path(args.region))
    if cfg is None:
        print("no network_timescales.toml in this region")
        return 0
    work = Path(args.work)
    pub = work / "published" / "latest"
    if not (pub / "reach.json").exists():
        print(f"nothing published in {pub}")
        return 1
    t0 = time.time()
    out = run(cfg, pub)
    tmp = work / f"{FILE}.tmp"
    tmp.write_text(json.dumps(out, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    tmp.replace(work / FILE)
    print(f"wrote {work / FILE}: {len(out['tides'])} tides in {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
