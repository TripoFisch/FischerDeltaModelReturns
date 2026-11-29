"""A river channel's width and water-surface slope, measured, where no field
measurements of its shape are published (issue #23): the inputs of the
wide-channel shape (`fdmr_plugins.river_routing.channel.wide_channel`).

- **Width:** across the river's mapped water. Every `every_m` along the
  reach's line, a transect square to the line is cut through the open-water
  polygons of a topographic map (`water`, such as Kadaster's TOP10NL); the
  water's width there is the run of water the transect crosses that holds
  the line's own point, the touching polygons joined (a river is mapped in
  many pieces). Where the line's point is not on water (under a bridge, where
  the map breaks the water), the run nearest within SNAP_M serves; a run
  reaching the transect's end (a lake, not a river) is dropped. A gauge's
  width is the median of the widths within `within_m` of it along the line.
  The map shows the water at the photograph's water level, so the width is
  the water's at an ordinary flow: the main channel's below bankfull, the
  groyne fields' water included.
- **Slope:** the water surface's fall between two level stations on either
  side of the gauge with no weir between, over their distance along the
  line: the median of the paired readings over `period` (the agency's
  measured levels; for the Netherlands, Rijkswaterstaat's, fdmr_adapters.rws).

The measured values are written to the reach's geometry file (`<reach>.json`,
`channel_measured`), and region.toml's gauges quote them; the test
`test_channel_measure.py::test_region_quotes_measured` keeps the two equal.

    python -m fdmr_runner.channel_measure ../regions/rhine-meuse maas
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import fdmr_geo

from .region import load_region

SNAP_M = 30.0  # a transect's run of water is taken this far from the line's point at most, m (FDMR's choice: a bridge's width)
TOUCH_M = 1.0  # runs of water from neighbouring polygons this close are one run, m (the map's pieces share edges)
TILE_KM = 5.0  # the water polygons are read in boxes this long along the line, km


def _local(coords, lat0):
    a = np.asarray(coords, dtype=float)
    x, y = fdmr_geo.xy(a[:, 0], a[:, 1], lat0)
    return np.column_stack([x, y])


def _point_in(rings: list[np.ndarray], p: np.ndarray) -> bool:
    inside = False
    for r in rings:
        x0, y0, x1, y1 = r[:-1, 0], r[:-1, 1], r[1:, 0], r[1:, 1]
        crosses = (y0 > p[1]) != (y1 > p[1])
        with np.errstate(divide="ignore", invalid="ignore"):
            xs = x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0)
        inside ^= bool(np.count_nonzero(crosses & (xs > p[0])) % 2)
    return inside


def _runs(rings: list[np.ndarray], a: np.ndarray, b: np.ndarray) -> list[tuple[float, float]]:
    """The parts of segment a-b inside one polygon (outer ring and holes), as
    (from, to) distances from a, m."""
    d = b - a
    length = float(np.hypot(*d))
    ts = []
    for r in rings:
        p0, p1 = r[:-1], r[1:]
        e = p1 - p0
        den = d[0] * e[:, 1] - d[1] * e[:, 0]
        ok = np.abs(den) > 1e-12
        w = p0 - a
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den
            u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
        hit = ok & (t >= 0) & (t <= 1) & (u >= 0) & (u < 1)
        ts += list(t[hit] * length)
    ts.sort()
    if _point_in(rings, a):
        ts.insert(0, 0.0)
    if len(ts) % 2:
        ts.append(length)
    return [(ts[i], ts[i + 1]) for i in range(0, len(ts), 2) if ts[i + 1] > ts[i]]


def widths(coords: list[tuple[float, float]], polygons: list[dict], every_m: float = 250.0,
           half_m: float = 600.0) -> list[tuple[float, float | None]]:
    """The water's width across the line every `every_m` along it: (distance
    along the line m, width m or None where no run of water holds the line's
    point or the run fills the transect)."""
    lat0 = float(np.mean([c[1] for c in coords]))
    line = _local(coords, lat0)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    polys = []
    for p in polygons:
        rings = [_local(r, lat0) for r in p["rings"] if len(r) >= 4]
        if rings:
            polys.append((rings, rings[0].min(axis=0), rings[0].max(axis=0)))
    out = []
    for at in np.arange(0.0, s[-1], every_m):
        pt = np.array([np.interp(at, s, line[:, 0]), np.interp(at, s, line[:, 1])])
        ahead = np.array([np.interp(min(at + 50, s[-1]), s, line[:, 0]), np.interp(min(at + 50, s[-1]), s, line[:, 1])])
        back = np.array([np.interp(max(at - 50, 0), s, line[:, 0]), np.interp(max(at - 50, 0), s, line[:, 1])])
        t = ahead - back
        t /= np.hypot(*t)
        n = np.array([-t[1], t[0]])
        a, b = pt - half_m * n, pt + half_m * n
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        runs = []
        for rings, pmin, pmax in polys:
            if (pmax < lo).any() or (pmin > hi).any():
                continue
            runs += _runs(rings, a, b)
        runs.sort()
        merged: list[list[float]] = []
        for r0, r1 in runs:
            if merged and r0 <= merged[-1][1] + TOUCH_M:
                merged[-1][1] = max(merged[-1][1], r1)
            else:
                merged.append([r0, r1])
        mid = half_m
        best = min(merged, key=lambda r: 0.0 if r[0] <= mid <= r[1] else min(abs(r[0] - mid), abs(r[1] - mid)), default=None)
        w = None
        if best is not None and (best[0] <= mid <= best[1] or min(abs(best[0] - mid), abs(best[1] - mid)) <= SNAP_M):
            if best[0] > 0.5 and best[1] < 2 * half_m - 0.5:
                w = best[1] - best[0]
        out.append((float(at), w))
    return out


def width_near(ws: list[tuple[float, float | None]], at_m: float, within_m: float) -> dict:
    """The median width within `within_m` of `at_m` along the line, with its
    quartiles and how many transects gave it."""
    v = np.array([w for s, w in ws if w is not None and abs(s - at_m) <= within_m])
    if not len(v):
        raise ValueError(f"no width measured within {within_m} m of {at_m:.0f} m")
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    return {"width_m": round(float(med)), "q1_m": round(float(q1)), "q3_m": round(float(q3)), "transects": int(len(v))}


def level_slope(up: list[tuple[int, float]], down: list[tuple[int, float]], dx_m: float,
                flow: list[tuple[int, float]] | None = None, flow_range: tuple[float, float] | None = None) -> dict:
    """The water surface's slope between two level stations dx_m apart along
    the river: the median of their paired readings' fall over the distance,
    with its quartiles and how many pairs gave it. With `flow` and
    `flow_range`, only the readings taken while the flow was in that range."""
    d = dict(down)
    keep = None
    if flow is not None and flow_range is not None:
        keep = {t for t, q in flow if flow_range[0] <= q <= flow_range[1]}
    falls = np.array([h - d[t] for t, h in up if t in d and (keep is None or t in keep)])
    if not len(falls):
        raise ValueError("the two stations share no reading times")
    q1, med, q3 = np.percentile(falls / dx_m, [25, 50, 75])
    return {"slope": float(f"{med:.3g}"), "q1": float(f"{q1:.3g}"), "q3": float(f"{q3:.3g}"), "pairs": int(len(falls)),
            "fall_m": round(float(np.median(falls)), 3), "dx_m": round(dx_m)}


def _chain_at(coords, chain, lon, lat) -> tuple[float, float]:
    i, f, off, s = fdmr_geo.nearest_on_line([tuple(c[:2]) for c in coords], (lon, lat))
    return s, off


def _stamp(day: str) -> int:
    return int(datetime.fromisoformat(day).replace(tzinfo=timezone.utc).timestamp())


def levels_rws(site: str, start: int, end: int, quantity: str = "water_level") -> list[tuple[int, float]]:
    """A Rijkswaterstaat station's measured water level (m above NAP), or
    another quantity, over [start, end], read a month at a time."""
    from fdmr_adapters import rws

    meta, _, factor = rws.QUANTITIES[quantity]
    out: dict[int, float] = {}
    t = start
    while t < end:
        t1 = min(t + 30 * 86400, end)
        body = {"Locatie": {"Code": site},
                "AquoPlusWaarnemingMetadata": {"AquoMetadata": {**meta, "ProcesType": "meting"}},
                "Periode": {"Begindatumtijd": rws.stamp(t), "Einddatumtijd": rws.stamp(t1)}}
        for v in rws.parse(rws.post(f"{rws.BASE}/ONLINEWAARNEMINGENSERVICES/OphalenWaarnemingen", body), factor):
            out[v.t] = v.value
        t = t1
    return sorted(out.items())


def measure(region_dir: Path, reach: str, water=None, levels=levels_rws, widths_from: dict | None = None) -> dict:
    """The reach's `channel_measure` (region.toml): each listed gauge's width
    and slope, as written to its geometry file's `channel_measured`. With
    `widths_from` (an earlier `channel_measured`), its widths are kept and
    only the slopes measured again."""
    region = load_region(region_dir)
    cfg = next(r for r in region.reaches if r["id"] == reach)["channel_measure"]
    geo = json.loads((Path(region_dir) / f"{reach}.json").read_text(encoding="utf-8"))
    coords = [tuple(c[:2]) for c in geo["coords"]]
    chain = fdmr_geo.along(coords)
    if widths_from is not None:
        out = {k: v for k, v in widths_from.items() if k != "gauges"}
        out["gauges"] = {}
        for g in cfg["gauges"]:
            w = {k: widths_from["gauges"][g["site"]][k] for k in ("width_m", "q1_m", "q3_m", "transects")}
            out["gauges"][g["site"]] = w | _slope(cfg, g, coords, chain, levels)
        out["period"], out["flow_range"] = cfg["period"], cfg.get("flow_range")
        out["built"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return out
    if water is None:
        from fdmr_adapters import top10nl

        def water(bbox):
            return top10nl.water(bbox)
    # The water polygons, in boxes along the line (each with a margin of the transect's half length).
    half = cfg.get("half_m", 600.0)
    pad = (half + 200) / fdmr_geo.M_PER_DEG
    polys, seen = [], set()
    i0 = 0
    while i0 < len(coords) - 1:
        i1 = i0
        while i1 < len(coords) - 1 and chain[i1] - chain[i0] < TILE_KM * 1000:
            i1 += 1
        xs, ys = [c[0] for c in coords[i0:i1 + 1]], [c[1] for c in coords[i0:i1 + 1]]
        k = 1 / math.cos(math.radians(ys[0]))
        for p in water((min(xs) - pad * k, min(ys) - pad, max(xs) + pad * k, max(ys) + pad)):
            key = (len(p["rings"][0]), p["rings"][0][0])
            if key not in seen:
                seen.add(key)
                polys.append(p)
        i0 = i1
    ws = widths(coords, polys, cfg.get("every_m", 250.0), half)
    out = {"source": cfg.get("source", ""), "period": cfg["period"], "flow_range": cfg.get("flow_range"),
           "every_m": cfg.get("every_m", 250.0), "within_m": cfg["within_m"], "polygons": len(polys),
           "transects": len(ws), "measured": sum(w is not None for _, w in ws), "gauges": {}}
    for g in cfg["gauges"]:
        at = geo["gauges_m"][g["site"]]
        out["gauges"][g["site"]] = width_near(ws, at, cfg["within_m"]) | _slope(cfg, g, coords, chain, levels)
    out["built"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return out


def _slope(cfg: dict, g: dict, coords, chain, levels) -> dict:
    """A gauge's slope between its two level stations, over the period and,
    with `flow_range`, only while its own discharge was in that range."""
    lv = g.get("levels")
    if not lv:
        return {}
    start, end = (_stamp(d) for d in cfg["period"])
    (su, ou), (sd, od) = (_chain_at(coords, chain, s["lon"], s["lat"]) for s in lv)
    if max(ou, od) > 1000:
        raise ValueError(f"a level station for {g['site']} is {max(ou, od):.0f} m off the line")
    rng = cfg.get("flow_range")
    flow = levels(g["site"], start, end, "discharge") if rng else None
    return {"levels": [s["site"] for s in lv],
            **level_slope(levels(lv[0]["site"], start, end), levels(lv[1]["site"], start, end), sd - su,
                          flow, tuple(rng) if rng else None)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("reach")
    ap.add_argument("--slopes-only", action="store_true", help="keep the widths measured before; measure the slopes again")
    args = ap.parse_args(argv)
    path = Path(args.region) / f"{args.reach}.json"
    geo = json.loads(path.read_text(encoding="utf-8"))
    out = measure(Path(args.region), args.reach, widths_from=geo["channel_measured"] if args.slopes_only else None)
    geo["channel_measured"] = out
    path.write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")
    print(f"{path}: {out['measured']} of {out['transects']} transects measured from {out['polygons']} polygons")
    for site, r in out["gauges"].items():
        print(f"  {site}: width {r['width_m']} m (quartiles {r['q1_m']}-{r['q3_m']}, {r['transects']} transects)"
              + (f", slope {r['slope']:.3g} ({r['q1']:.3g}-{r['q3']:.3g}; {r['fall_m']} m over {r['dx_m']} m, {r['pairs']} pairs)" if "slope" in r else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
