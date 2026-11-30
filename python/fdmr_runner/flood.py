"""The water against flood stage (issue #48): for each published flood stage
on a model reach's water, the model's level there, step by step, set against
the stage's categories, and the land beside it that lies lower than that
level while the level is over flood stage. Writes `flood.json` beside the
cycle's index (docs/format.md).

The stages are region data (regions/<id>/flood_stages.toml, each with its
source; built by fdmr_runner.flood_build). Each gauge stands on one or more
reaches, and its stages are compared there in the way the reach allows:

- a river-routing reach models flow, not level: the flow in each element is
  turned into the gauge's stage through the gauge's own published rating
  (the Weather Service's, the one its flood categories are read against),
  so no datum is involved;
- a network reach publishes its level on a stated datum (flood_stages.toml
  `[level_datums]`): the gauge's stages are put on that datum by the gauge's
  own stated datum, and used only where the gauge's observed stage, so put,
  agrees with the model's level (the gauge's `datum_check`);
- a mesh reach whose level's datum is not stated is not compared (a gap).

A gauge's stages stand for its stretch: the elements within STRETCH_M of it
along the water, each taking the nearest gauge's. Each element's category at
each step is the highest the stage reaches: 0 below them all (or below
flood stage where no action stage is published), 1 at action stage (close
to flood), 2 minor flood (over flood stage), 3 moderate and 4 major.

The land is a precomputed region overlay (regions/<id>/flood_land.json,
also from fdmr_runner.flood_build): 3DEP's ground (NAVD88) in cells beside
each stretch, each cell's ground rounded up to a band. A cell is drawn as
lower than the water at a step when its nearest stretch element is over
flood stage then and that element's level, on NAVD88, is above the cell's
ground. It is a map overlay, not a flood forecast: levees, the land's own
paths and how long water takes to spread are not modelled (#125).
"""

from __future__ import annotations

import json
import math
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import fdmr_geo

FT = 0.3048
CFS = FT**3
STRETCH_M = 5000.0  # m along the water a gauge's stages stand for, nearest gauge first (FDMR's choice, listed on the assumptions page)
DATUM_CHECK_M = 0.3  # m: a gauge's stated datum is used on a level reach only if its observed stage, so put, is within this of the model's mean level (FDMR's choice: three times the model's mean misses at gauges on its own datum, 0.1 m or less, 29 Nov 2026)
RATING_RATIO = 2.0  # a gauge's rating is used on a river reach only if its flow at the observed stage is within this factor of the model's flow there (FDMR's choice: a weir's or a bypass's rating gives a small share of the river, or none, and the model's own flow misses are far smaller)
MATCH_M = 1000.0  # m: a gauge stands on a reach whose water passes within this of it (as the overlays' MODEL_NEAR_KM)
CATEGORIES = ("action", "minor", "moderate", "major")  # category 1 to 4; 0 is below them all
OVER = 2  # minor flood: over flood stage


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "flood_stages.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def stages_m(g: dict) -> dict[str, float]:
    """A gauge's categories as stages in metres on its own datum."""
    if "stage_m" in g:
        return dict(g["stage_m"])
    return {k: v * FT for k, v in g.get("stage_ft", {}).items()}


def category(stage: np.ndarray, st: dict[str, float]) -> np.ndarray:
    """Each value's category (0 to 4); -1 where it is not known."""
    out = np.zeros(stage.shape, dtype=np.int8)
    for k, name in enumerate(CATEGORIES, start=1):
        if name in st:
            out = np.where(stage >= st[name], np.int8(k), out)
    return np.where(np.isfinite(stage), out, np.int8(-1))


def stage_from_flow(q_m3s: np.ndarray, rating: list[list[float]]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The gauge's stage (m, its own datum) at each flow through its rating
    (stage ft, flow cfs; linear between its points); where the flow is above
    the rating's top (the stage there is the top's: a least value); and where
    it is below the rating's bottom (no stage: the rating is kept only from
    below the gauge's lowest category, so it is below them all)."""
    r = np.asarray(rating, dtype=float)
    s, q = r[:, 0] * FT, np.maximum.accumulate(r[:, 1]) * CFS  # a rating never falls as the stage rises
    keep = np.concatenate([[True], np.diff(q) > 0])
    s, q = s[keep], q[keep]
    v = np.asarray(q_m3s, dtype=float)
    below = np.isfinite(v) & (v < q[0])
    return np.where(below, np.nan, np.interp(v, q, s)), np.isfinite(v) & (v > q[-1]), below


def runs(c: np.ndarray) -> list[list[int]]:
    """A series as [step, value] at each change, from step 0."""
    if not len(c):
        return []
    at = np.flatnonzero(np.concatenate([[True], c[1:] != c[:-1]]))
    return [[int(i), int(c[i])] for i in at]


def intervals(b: np.ndarray) -> list[list[int]]:
    """The [first, last + 1) steps where a series is true."""
    d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]]))
    return [[int(a), int(z)] for a, z in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))]


# --- Where a gauge's stretch lies ------------------------------------------------------------


def river_stretch(geo: dict, lon: float, lat: float, reach_m: float = STRETCH_M) -> list[tuple[int, float]] | None:
    """A river reach's elements within `reach_m` of the gauge along it:
    (element, metres from the gauge); None if the gauge is not on it."""
    best = (math.inf, -1, 0.0)
    for k, line in enumerate(geo["lines"]):
        if not line:
            continue
        i, f, off, al = fdmr_geo.nearest_on_line([tuple(p) for p in line], (lon, lat))
        if off < best[0]:
            e = geo["elements"][k]
            length = fdmr_geo.along([tuple(p) for p in line])[-1] or 1.0
            best = (off, k, e["start_m"] + (e["end_m"] - e["start_m"]) * al / length)
    if best[0] > MATCH_M:
        return None
    x = best[2]
    out = []
    for k, e in enumerate(geo["elements"]):
        d = max(e["start_m"] - x, x - e["end_m"], 0.0)
        if d <= reach_m:
            out.append((k, d))
    return out


def network_stretch(geo: dict, lon: float, lat: float, skip: frozenset = frozenset(),
                    reach_m: float = STRETCH_M) -> list[tuple[int, float]] | None:
    """A network's channels within `reach_m` of the gauge along the water,
    through the junctions: (channel, metres from the gauge to its nearer
    end, 0 for the gauge's own); None if no channel passes near it."""
    best = (math.inf, -1, 0.0)
    for k, line in enumerate(geo["lines"]):
        if k in skip or not line:
            continue
        _, _, off, al = fdmr_geo.nearest_on_line([tuple(p) for p in line], (lon, lat))
        if off < best[0]:
            best = (off, k, al)
    if best[0] > MATCH_M:
        return None
    els = geo["elements"]
    at: dict[int, list[int]] = {}
    for k, e in enumerate(els):
        if k not in skip:
            at.setdefault(e["up"], []).append(k)
            at.setdefault(e["down"], []).append(k)
    k0 = best[1]
    length0 = els[k0]["end_m"]
    # Dijkstra over junctions, starting from both ends of the gauge's channel.
    import heapq

    dist_node = {els[k0]["up"]: best[2], els[k0]["down"]: max(length0 - best[2], 0.0)}
    heap = [(d, n) for n, d in dist_node.items()]
    heapq.heapify(heap)
    out = {k0: 0.0}
    while heap:
        d, n = heapq.heappop(heap)
        if d > dist_node.get(n, math.inf) or d > reach_m:
            continue
        for k in at.get(n, []):
            out[k] = min(out.get(k, math.inf), d)
            e = els[k]
            other = e["down"] if e["up"] == n else e["up"]
            nd = d + e["end_m"]
            if nd < dist_node.get(other, math.inf):
                dist_node[other] = nd
                heapq.heappush(heap, (nd, other))
    return sorted(out.items())


def owned_by_others(index: dict, reach: str) -> frozenset:
    """Channels of a network that another reach covers (a mesh's join)."""
    return frozenset(c for h in index.get("handoffs", []) if h.get("from") == reach for c in h.get("owned", []))


def stretches(cfg: dict, index: dict, geo_of) -> tuple[list[dict], list[dict]]:
    """Each gauge's stretch on each reach it stands on, nearest gauge first
    where two reach the same element: ({gauge, reach, element, distance_m,
    how}, ...), and the gaps (a gauge on a reach it cannot be compared on)."""
    datums = cfg.get("level_datums", {})
    entries = {r["id"]: r for r in index["reaches"]}
    claimed: dict[tuple[str, int], dict] = {}
    gaps = []
    for g in cfg.get("gauges", []):
        for rid in g.get("reaches", []):
            r = entries.get(rid)
            if r is None:
                continue
            geo = geo_of(rid)
            if r.get("network"):
                if datums.get(rid, {}).get("datum") != "NAVD88" or "navd88_m" not in g:
                    gaps.append({"gauge": g["id"], "reach": rid, "why": "the gauge's stage cannot be put on the reach's level datum"})
                    continue
                chk = g.get("datum_check", {}).get(rid)
                if not chk or abs(chk["mean_m"]) > DATUM_CHECK_M:
                    gaps.append({"gauge": g["id"], "reach": rid, "why": "the gauge's stated datum does not agree with the model's level"
                                 + (f" (observed less model {chk['mean_m']:+.2f} m)" if chk else " (not checked)")})
                    continue
                got, how = network_stretch(geo, g["lon"], g["lat"], owned_by_others(index, rid)), "level"
            elif r.get("kind") == "river-routing":
                if not g.get("rating"):
                    gaps.append({"gauge": g["id"], "reach": rid, "why": "no published rating to turn the model's flow into stage"})
                    continue
                chk = g.get("rating_check", {}).get(rid, {})
                if "ratio" not in chk or not 1 / RATING_RATIO <= chk["ratio"] <= RATING_RATIO:
                    gaps.append({"gauge": g["id"], "reach": rid, "why": "the gauge's rating is not the river's flow there"
                                 + (f" (its flow at the observed stage is {chk['ratio']:.2f} times the model's)" if "ratio" in chk
                                    else " (not checked: no observed stage inside its rating)")})
                    continue
                got, how = river_stretch(geo, g["lon"], g["lat"]), "rating"
            else:
                gaps.append({"gauge": g["id"], "reach": rid, "why": "the reach's level datum is not stated"})
                continue
            if not got:
                continue
            for k, d in got:
                key = (rid, k)
                if key not in claimed or d < claimed[key]["distance_m"]:
                    claimed[key] = {"gauge": g["id"], "reach": rid, "element": k, "distance_m": round(d, 1), "how": how}
    return sorted(claimed.values(), key=lambda s: (s["reach"], s["element"])), gaps


# --- The cycle's water against its stages ----------------------------------------------------


def stamp(t: str) -> int:
    return int(datetime.strptime(t, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())


def reach_values(cdir: Path, entry: dict, time_axis: dict, field: str, elements: list[int]) -> tuple[int, int, np.ndarray] | None:
    from .ledger import series

    return series(cdir, entry, time_axis, field, elements, -(1 << 62))


def build(region_dir: Path, cdir: Path, index: dict, store=None, now: int | None = None) -> dict | None:
    """flood.json for a published cycle, or None where the region has no stages."""
    cfg = load(region_dir)
    if not cfg:
        return None
    cdir = Path(cdir)
    geos: dict[str, dict] = {}

    def geo_of(rid: str) -> dict:
        if rid not in geos:
            geos[rid] = json.loads((cdir / "geometry" / f"{rid}.json").read_text(encoding="utf-8"))
        return geos[rid]

    t_now = stamp(index["now"])
    gauges = {g["id"]: g for g in cfg.get("gauges", [])}
    st, gaps = stretches(cfg, index, geo_of)
    entries = {r["id"]: r for r in index["reaches"]}
    # Each stretch element's stage (the gauge's own datum, m) and level on NAVD88 (m), step by step.
    out_st = []
    navd: dict[tuple[str, int], tuple[int, int, np.ndarray, np.ndarray]] = {}
    for rid in sorted({s["reach"] for s in st}):
        mine = [s for s in st if s["reach"] == rid]
        r = entries[rid]
        tax = r.get("time", index["time"])
        els = [s["element"] for s in mine]
        field = "level" if r.get("network") else "flow"
        got = reach_values(cdir, r, tax, field, els)
        if got is None:
            gaps.append({"reach": rid, "why": f"no {field} published this cycle"})
            continue
        t0, step, v = got
        for j, s in enumerate(mine):
            g = gauges[s["gauge"]]
            sm = stages_m(g)
            beyond = below = np.zeros(len(v), dtype=bool)
            if field == "flow":
                stage, beyond, below = stage_from_flow(v[:, j], g["rating"])
                stage = np.where(np.isfinite(v[:, j]), stage, np.nan)
                level = stage + g["navd88_m"] if "navd88_m" in g else None
            else:  # a network on NAVD88 (stretches() checked it)
                level = v[:, j].astype(float)
                stage = level - g["navd88_m"]
            cat = np.where(below, np.int8(0), category(stage, sm))
            if level is not None:
                navd[(rid, s["element"])] = (t0, step, level, cat)
            ahead = np.arange(len(v)) * step + t0 > t_now
            i_now = int(np.clip((t_now - t0) // step, 0, len(v) - 1))
            peak = None
            if ahead.any() and np.isfinite(stage[ahead]).any():
                k = int(np.flatnonzero(ahead)[np.nanargmax(stage[ahead])])
                peak = {"t": t0 + k * step, "stage_m": round(float(stage[k]), 2), "category": int(cat[k]),
                        **({"beyond_rating": True} if beyond[k] else {})}
            out_st.append({**s, "t0": t0, "step_s": step, "category": runs(cat),
                           "now": {"stage_m": None if not np.isfinite(stage[i_now]) else round(float(stage[i_now]), 2), "category": int(cat[i_now])},
                           **({"peak": peak} if peak else {}),
                           **({"beyond_rating_steps": int(beyond.sum())} if beyond.any() else {})})
    land = land_flooded(region_dir, navd, geo_of, gaps)
    out = {
        "generated_for_cycle": index["cycle"], "now": index["now"],
        "categories": ["below", *CATEGORIES],
        "stretch_m": STRETCH_M,
        "gauges": [gauge_entry(g, out_st) for g in cfg.get("gauges", [])],
        "stretches": out_st,
        **({"land": land} if land else {}),
        "gaps": gaps + [{"reach": rid, "why": why} for rid, why in cfg.get("gaps", {}).items() if rid in entries],
    }
    if store is not None:
        measured_now(cfg, store, out, now if now is not None else t_now)
    return out


def gauge_entry(g: dict, out_st: list[dict]) -> dict:
    """What the map says of a gauge: where, its stages and their source, and the model there now."""
    mine = [s for s in out_st if s["gauge"] == g["id"] and s["distance_m"] == 0]
    keep = ("id", "source", "name", "lon", "lat", "reaches", "datum", "url", "read", "meaning")
    return {**{k: g[k] for k in keep if k in g}, "stages_m": {k: round(v, 3) for k, v in stages_m(g).items()},
            **({"stages_ft": g["stage_ft"]} if "stage_ft" in g else {}),
            "model": [{"reach": s["reach"], "element": s["element"], "how": s["how"], "now": s["now"], **({"peak": s["peak"]} if "peak" in s else {})}
                      for s in mine]}


def measured_now(cfg: dict, store, out: dict, now: int) -> None:
    """A gauge that names a measuring `station` on its stages' datum: its latest reading against them."""
    for g, e in zip(cfg.get("gauges", []), out["gauges"]):
        s = g.get("station")
        if not s:
            continue
        vals = store.values(s["source"], s["site"], s["parameter"], now - 6 * 3600, now + 1, present=True)
        if vals:
            v = vals[-1]
            e["measured"] = {"t": v.t, "level_m": round(v.value, 3), "category": int(category(np.array([v.value]), stages_m(g))[0])}


# --- The land lower than the water ------------------------------------------------------------


def load_land(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "flood_land.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def land_flooded(region_dir: Path, navd: dict, geo_of, gaps: list[dict]) -> dict | None:
    """Each land cell, by its index in flood_land.json, and the steps it is
    lower than the water beside a stretch over flood stage. Each cell names
    the stretch element it lies beside (its nearest, when the overlay was
    built), so the overlay holds only for the geometry it was built on: a
    reach whose geometry has changed since has none of its cells shown, the
    rest are (until the overlay is built again, fdmr_runner.flood_build land)."""
    land = load_land(region_dir)
    if not land or not navd:
        return None
    stale = set()
    for rid, n in land.get("elements", {}).items():
        if len(geo_of(rid)["lines"]) != n:
            gaps.append({"reach": rid, "why": "the land overlay was built on another geometry of this reach: not shown"})
            stale.add(rid)
    shown = []
    for i, (_, ri, k, z, *_box) in enumerate(land["cells"]):
        if land["reaches"][ri] in stale:
            continue
        got = navd.get((land["reaches"][ri], k))
        if got is None:
            continue
        t0, step, level, cat = got
        wet = (cat >= OVER) & np.isfinite(level) & (level > z)
        if wet.any():
            shown.append({"cell": i, "t0": t0, "step_s": step, "steps": intervals(wet)})
    return {"file": "flood_land.json", "cells": shown}
