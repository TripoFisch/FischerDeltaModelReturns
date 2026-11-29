"""Build a region's flood stages and the land beside them (issue #48), once,
from a published cycle's geometry. Writes region data; run again when the
stages, the ratings or a reach's geometry change.

    python -m fdmr_runner.flood_build stages REGION_DIR CYCLE_DIR --bbox W S E N
    python -m fdmr_runner.flood_build land REGION_DIR CYCLE_DIR WORK_DIR

`stages` asks the Weather Service (NWPS, ref:nwps) for every gauge in the box,
keeps those that define a flood category and stand on a model reach's water
(within flood.MATCH_M), and rewrites the part of regions/<id>/flood_stages.toml
below its BUILT line with each one's categories, datum, highest crest and,
on a river reach, its rating. A gauge stated on NGVD29 is put on NAVD88 by
NOAA's NCAT (VERTCON; ref:ngs_ncat). On a network reach, the gauge's
observed stage of the last weeks, so put, is set against the cycle's level in
its channel (`datum_check`): flood.py uses the gauge there only if they agree.
What is above the BUILT line (the level datums, the gaps, stages from other
agencies) is written by hand and kept.

`land` fetches 3DEP's ground (ref:usgs3dep_image) round each stretch whose
gauge's stage can be put on NAVD88 into WORK_DIR (large: keep it out of the
repository), and writes regions/<id>/flood_land.json: cells beside the
stretch (within LAND_M of its water, outside the channel's own width), of
ground no higher than the gauge's highest stage of any kind (its major flood
stage, its highest crest, its rating's top), each with its ground rounded up
to BAND_M and the stretch element nearest it, merged into boxes.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import warnings
from datetime import date
from pathlib import Path

import numpy as np

import fdmr_geo
from fdmr_adapters import ncat, nwps, usgs3dep

from . import flood

BUILT = "# ---- Built by fdmr_runner.flood_build stages: everything below this line is rewritten."
RATING_BELOW_FT = 2.0  # ft: a rating is kept from this far below the gauge's lowest category (below it, every flow is below them all)
RATING_EVERY_FT = 0.5  # ft between the rating points kept: the ratings are smooth, so linear between them misses by far less than a stage is read to
LAND_M = 2000.0  # m: the land beside a stretch that is shown (FDMR's choice, listed on the assumptions page)
BAND_M = 0.5  # m: each cell's ground is rounded up to this, so a cell is drawn only when its whole band is below the water (FDMR's choice)
CELL_DEG = 1 / 3600  # degrees of latitude per 3DEP cell fetched, one arc-second (about 31 m), the 3DEP layer nationally seamless at that size
COARSEN = 6  # fetched cells per side of a cell drawn (about 185 m), its ground their mean: small enough to keep in the repository (FDMR's choice)
TODAY = date.today().isoformat()


def thin(rating: list[tuple[float, float]], lowest_ft: float) -> list[list[float]]:
    """The rating from RATING_BELOW_FT below the lowest category, a point every RATING_EVERY_FT and its last."""
    keep: list[list[float]] = []
    pts = [p for p in rating if p[0] >= lowest_ft - RATING_BELOW_FT]
    below = [p for p in rating if p[0] < lowest_ft - RATING_BELOW_FT]
    if below:
        pts = [below[-1], *pts]
    for i, (s, q) in enumerate(pts):
        if not keep or s >= keep[-1][0] + RATING_EVERY_FT - 1e-9 or i == len(pts) - 1:
            keep.append([round(s, 2), round(q, 1)])
    return keep


def reach_geometry(cdir: Path, index: dict) -> dict[str, dict]:
    return {r["id"]: json.loads((cdir / "geometry" / f"{r['id']}.json").read_text(encoding="utf-8")) for r in index["reaches"]}


def in_mesh(g: dict, lon: float, lat: float) -> bool:
    """Whether a point lies inside one of a mesh's triangles."""
    t = np.asarray(g["triangles"])
    x, y = np.asarray(g["lon"])[t], np.asarray(g["lat"])[t]
    d = lambda i, j: (x[:, j] - x[:, i]) * (lat - y[:, i]) - (y[:, j] - y[:, i]) * (lon - x[:, i])  # noqa: E731
    a, b, c = d(0, 1), d(1, 2), d(2, 0)
    return bool((((a >= 0) & (b >= 0) & (c >= 0)) | ((a <= 0) & (b <= 0) & (c <= 0))).any())


def stands_on(geos: dict[str, dict], index: dict, lon: float, lat: float) -> list[str]:
    """The reaches whose water passes within flood.MATCH_M of a point (a mesh: a node within it)."""
    out = []
    for r in index["reaches"]:
        g = geos[r["id"]]
        if r.get("kind") == "canal-network":
            continue
        if g.get("dims") == 2:
            d = 0.0 if in_mesh(g, lon, lat) else math.inf  # a mesh: only a gauge in its water (a creek at its shore is not)
        else:
            skip = flood.owned_by_others(index, r["id"]) if r.get("network") else frozenset()
            d = min((fdmr_geo.nearest_on_line([tuple(p) for p in line], (lon, lat))[2] for k, line in enumerate(g["lines"])
                     if line and k not in skip), default=math.inf)
        if d <= flood.MATCH_M:
            out.append(r["id"])
    return out


def datum_check(cdir: Path, index: dict, geo: dict, rid: str, g: dict, observed: list[tuple[str, float]]) -> dict | None:
    """The gauge's observed stage on NAVD88 against the model's level in its channel, over the times both have."""
    from .ledger import series

    r = next(x for x in index["reaches"] if x["id"] == rid)
    near = flood.network_stretch(geo, g["lon"], g["lat"], flood.owned_by_others(index, rid), reach_m=0.0)
    if not near:
        return None
    k = near[0][0]
    got = series(cdir, r, r.get("time", index["time"]), "level", [k], -(1 << 62))
    if got is None:
        return None
    t0, step, v = got
    diffs = []
    for t, s in observed:
        ts = flood.stamp(t[:16] + "Z")
        i = (ts - t0) / step
        if i == int(i) and 0 <= i < len(v) and np.isfinite(v[int(i), 0]):
            diffs.append(g["navd88_m"] + s * flood.FT - float(v[int(i), 0]))
    if len(diffs) < 96:  # a day of 15-minute steps at least
        return None
    d = np.array(diffs)
    return {"mean_m": round(float(d.mean()), 3), "rms_m": round(float(np.sqrt((d**2).mean())), 3),
            "steps": len(d), "cycle": index["cycle"], "read": TODAY}


def rating_check(cdir: Path, index: dict, geo: dict, rid: str, g: dict, rating: list[tuple[float, float]],
                 observed: list[tuple[str, float]]) -> dict | None:
    """The flow the gauge's rating gives at its observed stage against the
    model's flow at the gauge, over the times both have: a rating is the
    river's only if they are alike (a weir's gauge rates the flow over the
    weir, a bypass's its own share)."""
    from .ledger import series

    r = next(x for x in index["reaches"] if x["id"] == rid)
    near = flood.river_stretch(geo, g["lon"], g["lat"], reach_m=0.0)
    if not near:
        return None
    got = series(cdir, r, r.get("time", index["time"]), "flow", [near[0][0]], -(1 << 62))
    if got is None:
        return None
    t0, step, v = got
    rt = np.asarray(rating, dtype=float)  # the whole rating: the river is seldom near flood stage
    rated, model = [], []
    for t, s in observed:
        i = (flood.stamp(t[:16] + "Z") - t0) / step
        if i == int(i) and 0 <= i < len(v) and np.isfinite(v[int(i), 0]) and rt[0, 0] <= s <= rt[-1, 0]:
            rated.append(float(np.interp(s, rt[:, 0], rt[:, 1])) * flood.CFS)
            model.append(float(v[int(i), 0]))
    if len(rated) < 96:  # a day of 15-minute steps at least (below the rating's bottom, nothing is said)
        return {"steps": len(rated), "cycle": index["cycle"], "read": TODAY}
    return {"rated_mean_m3s": round(float(np.mean(rated)), 1), "model_mean_m3s": round(float(np.mean(model)), 1),
            "ratio": round(float(np.mean(rated) / max(np.mean(model), 1e-6)), 3), "steps": len(rated),
            "cycle": index["cycle"], "read": TODAY}


def toml_value(v) -> str:
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(round(v, 4)) if isinstance(v, float) else str(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {toml_value(x)}" for k, x in v.items()) + " }"
    raise TypeError(type(v))


def gauge_toml(g: dict) -> str:
    """One gauge's entry, with the note that says where it came from."""
    note = (f"# {g['name']}: the Weather Service's flood categories (ft, on its stated datum) and highest crest"
            + (", and its rating (stage ft, flow cfs)" if "rating" in g else "") + f", from NWPS (ref:nwps; `url`), read {g['read']}."
            + (" The checks against the model: flood_build's datum_check and rating_check." if "datum_check" in g or "rating_check" in g else ""))
    return note + "\n[[gauges]]\n" + "".join(f"{k} = {toml_value(v)}\n" for k, v in g.items()) + "\n"


def build_stages(region_dir: Path, cdir: Path, bbox: tuple[float, float, float, float], get=nwps.get_json) -> list[dict]:
    index = json.loads((cdir / "index.json").read_text(encoding="utf-8"))
    geos = reach_geometry(cdir, index)
    kinds = {r["id"]: r for r in index["reaches"]}
    out = []
    for p in nwps.gauges_in(bbox, get=get):
        on = stands_on(geos, index, p["lon"], p["lat"])
        if not on:
            continue
        meta = nwps.gauge(p["lid"], get=get)
        st = nwps.stages(meta)
        if not st:
            continue
        g: dict = {"id": p["lid"], "source": nwps.SOURCE, "name": p["name"], "lon": round(p["lon"], 6), "lat": round(p["lat"], 6),
                   "reaches": on, "stage_ft": st}
        d = nwps.datum(meta)
        if d:
            g["datum"], g["zero_ft"] = d[0], d[1]
            if d[0] == "NAVD88":
                g["navd88_m"] = round(d[1] * flood.FT, 3)
            elif d[0] == "NGVD29":
                g["navd88_m"] = round(d[1] * flood.FT + ncat.ngvd29_to_navd88_m(p["lon"], p["lat"]), 3)
        crest = nwps.highest_crest(meta)
        if crest is not None:
            g["highest_crest_ft"] = crest
        rating = nwps.rating(p["lid"], get=get) if any(kinds[r].get("kind") == "river-routing" for r in on) else []
        if rating:
            g["rating"] = thin(rating, min(st.values()))
        checks, rchecks = {}, {}
        obs = nwps.observed(p["lid"], get=get)
        for r in on:
            if kinds[r].get("network") and "navd88_m" in g:
                c = datum_check(cdir, index, geos[r], r, g, obs)
                if c:
                    checks[r] = c
            if kinds[r].get("kind") == "river-routing" and g.get("rating"):
                c = rating_check(cdir, index, geos[r], r, g, rating, obs)
                if c:
                    rchecks[r] = c
        if checks:
            g["datum_check"] = checks
        if rchecks:
            g["rating_check"] = rchecks
        g["url"] = nwps.gauge_url(p["lid"])
        g["read"] = TODAY
        out.append(g)
        print(f"{p['lid']}: {p['name']} on {on}", flush=True)
    return out


def write_stages(region_dir: Path, gauges: list[dict]) -> Path:
    path = Path(region_dir) / "flood_stages.toml"
    head = path.read_text(encoding="utf-8").split(BUILT)[0].rstrip() + "\n\n" if path.exists() else ""
    body = "".join(gauge_toml(g) for g in gauges)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(head + BUILT + "\n# Read from the Weather Service's NWPS API (ref:nwps) on " + TODAY + "; each gauge's `url` is where.\n\n" + body)
    return path


# --- The land ----------------------------------------------------------------------------------


def ceiling_m(g: dict) -> float:
    """The gauge's highest stage of any kind, on NAVD88, m: land above it is never shown."""
    ft = [*g.get("stage_ft", {}).values(), g.get("highest_crest_ft", -math.inf), *(r[0] for r in g.get("rating", []))]
    return g["navd88_m"] + max(ft) * flood.FT


def segment_distances(lon: np.ndarray, lat: np.ndarray, line: list[tuple[float, float]], lat0: float) -> np.ndarray:
    """Each point's distance to a polyline, m, on the plane about lat0."""
    x, y = fdmr_geo.xy(lon, lat, lat0)
    best = np.full(lon.shape, np.inf)
    pts = [fdmr_geo.xy(a, b, lat0) for a, b in line]
    if len(pts) == 1:
        pts = pts * 2
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        f = np.zeros_like(x) if L2 == 0 else np.clip(((x - ax) * dx + (y - ay) * dy) / L2, 0, 1)
        best = np.minimum(best, np.hypot(ax + f * dx - x, ay + f * dy - y))
    return best


def boxes(label: np.ndarray) -> list[tuple[int, int, int, int, int]]:
    """Runs of one label merged into boxes: (label, row0, row1, col0, col1), ends exclusive; label -1 is empty."""
    open_: dict[tuple[int, int, int], int] = {}  # (col0, col1, label) -> first row
    out = []
    for i in range(label.shape[0] + 1):
        row = label[i] if i < label.shape[0] else np.full(label.shape[1], -1)
        now = set()
        j = 0
        while j < len(row):
            if row[j] < 0:
                j += 1
                continue
            k = j
            while k < len(row) and row[k] == row[j]:
                k += 1
            now.add((j, k, int(row[j])))
            j = k
        for key in list(open_):
            if key not in now:
                out.append((key[2], open_.pop(key), i, key[0], key[1]))
        for key in now:
            open_.setdefault(key, i)
    return out


def build_land(region_dir: Path, cdir: Path, work: Path, get=None) -> dict:
    cfg = flood.load(region_dir)
    index = json.loads((cdir / "index.json").read_text(encoding="utf-8"))
    geos = reach_geometry(cdir, index)
    st, _ = flood.stretches(cfg, index, lambda r: geos[r])
    gauges = {g["id"]: g for g in cfg["gauges"]}
    work.mkdir(parents=True, exist_ok=True)
    cells: list[list] = []
    gids: list[str] = []
    rids: list[str] = []
    for gid in sorted({s["gauge"] for s in st}):
        g = gauges[gid]
        if "navd88_m" not in g:
            print(f"{gid}: no NAVD88 datum, no land", flush=True)
            continue
        mine = [s for s in st if s["gauge"] == gid]
        lines = [[tuple(p) for p in geos[s["reach"]]["lines"][s["element"]]] for s in mine]
        half = []
        for s in mine:
            w = geos[s["reach"]]["elements"][s["element"]].get("width_m")
            half.append(w / 2 if w else 0.0)
        lons = [p[0] for ln in lines for p in ln]
        lats = [p[1] for ln in lines for p in ln]
        lat0 = sum(lats) / len(lats)
        dlat = CELL_DEG
        dlon = round(CELL_DEG / math.cos(math.radians(lat0)), 8)
        pad_lat, pad_lon = LAND_M / fdmr_geo.M_PER_DEG, LAND_M / (fdmr_geo.M_PER_DEG * math.cos(math.radians(lat0)))
        w = math.floor((min(lons) - pad_lon) / dlon) * dlon
        n = math.ceil((max(lats) + pad_lat) / dlat) * dlat
        e = w + math.ceil((max(lons) + pad_lon - w) / dlon) * dlon
        s_ = n - math.ceil((n - (min(lats) - pad_lat)) / dlat) * dlat
        cache = work / f"{gid}.npy"
        if cache.exists():
            z = np.load(cache)
        else:
            z = usgs3dep.grid((w, s_, e, n), (dlon, dlat), **({"get": get} if get else {}))
            np.save(cache, z)
        # The drawn cells: blocks of COARSEN fetched cells, their ground the mean of those 3DEP has.
        ny, nx = z.shape[0] // COARSEN, z.shape[1] // COARSEN
        with warnings.catch_warnings():  # a block 3DEP has nothing for is NaN, said once here
            warnings.simplefilter("ignore", RuntimeWarning)
            z = np.nanmean(z[:ny * COARSEN, :nx * COARSEN].reshape(ny, COARSEN, nx, COARSEN), axis=(1, 3))
        dlon, dlat = dlon * COARSEN, dlat * COARSEN
        lon = w + (np.arange(nx) + 0.5) * dlon
        lat = n - (np.arange(ny) + 0.5) * dlat
        LON, LAT = np.meshgrid(lon, lat)
        dist = np.stack([segment_distances(LON, LAT, ln, lat0) for ln in lines])
        near = np.argmin(dist, axis=0)
        d = np.take_along_axis(dist, near[None], axis=0)[0]
        hw = np.asarray(half)[near]
        top = ceiling_m(g)
        band = np.ceil(z / BAND_M) * BAND_M
        keep = np.isfinite(z) & (d <= LAND_M) & (d > hw) & (band <= top)
        # A label per (nearest element, band), for merging into boxes.
        bands = np.round(band / BAND_M).astype(int)
        label = np.where(keep, near * 100_000 + (bands - bands[keep].min() if keep.any() else 0), -1)
        base = int(bands[keep].min()) if keep.any() else 0
        for lb, r0, r1, c0, c1 in boxes(label):
            k, b = divmod(lb, 100_000)
            sk = mine[k]
            if gid not in gids:
                gids.append(gid)
            if sk["reach"] not in rids:
                rids.append(sk["reach"])
            cells.append([gids.index(gid), rids.index(sk["reach"]), sk["element"], round((b + base) * BAND_M, 2),
                          round(w + c0 * dlon, 5), round(n - r1 * dlat, 5), round(w + c1 * dlon, 5), round(n - r0 * dlat, 5)])
        print(f"{gid}: {int(keep.sum())} cells of ground at or below {top:.2f} m NAVD88", flush=True)
    return {
        "about": "Land beside each stretch with a flood stage, from USGS 3DEP (ref:usgs3dep_image; m, NAVD88), built by "
                 "fdmr_runner.flood_build land on " + TODAY + " from cycle " + index["cycle"] + ". Each cell: its gauge and reach (by their place in `gauges` and `reaches`), the stretch "
                 f"element nearest it, its ground rounded up to {BAND_M} m, and its box (west, south, east, north). A map overlay, "
                 "not a flood forecast.",
        "band_m": BAND_M, "land_m": LAND_M,
        "gauges": gids, "reaches": rids,
        "elements": {r: len(geos[r]["lines"]) for r in rids},
        "cells": cells,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    a = sub.add_parser("stages")
    a.add_argument("region")
    a.add_argument("cycle")
    a.add_argument("--bbox", nargs=4, type=float, required=True)
    b = sub.add_parser("land")
    b.add_argument("region")
    b.add_argument("cycle")
    b.add_argument("work")
    args = ap.parse_args(argv)
    region, cycle = Path(args.region), Path(args.cycle)
    if args.what == "stages":
        print(write_stages(region, build_stages(region, cycle, tuple(args.bbox))))
    else:
        out = build_land(region, cycle, Path(args.work))
        with open(region / "flood_land.json", "w", encoding="utf-8", newline="") as f:
            json.dump(out, f, separators=(",", ":"))
        print(f"{len(out['cells'])} boxes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
