"""A channel network for our own solver built from open data, where no
model of the network can be had (issue #23): the network a region input
driver (`fdmr_plugins.open_network`) runs.

From the region's network file (`regions/<id>/<network>.toml`), whose
`[network]` names where its lines and bed levels come from (#180: nothing
here assumes one country's data):

- **Channels.** Each channel's line is its waterway in a waterway network
  (`lines`, one of LINES: Rijkswaterstaat's NWB Vaarwegen, `pdok`; the USGS's
  NHD flowlines by name, `nhd`; OpenStreetMap's waterways, `osm`), walked from
  the junction it starts at to the one it ends at; computational points at
  most `dx_m` apart along it. `nhd` and `osm` look inside the network's
  `bbox` (west, south, east, north).
- **Cross-sections.** At each point, a transect square to the line is
  sampled every `step_m` for the bed level (`bed`, one of BEDS:
  Rijkswaterstaat's 1 m bed levels, `rws_bathymetry`; NOAA NCEI's
  topobathymetric elevation models, `ncei_dem`). Where the banks are depends
  on what the bed source covers (`banks`):
  - `survey` (a survey of the water only, as Rijkswaterstaat's): the run of
    sampled bed holding the line's point is the channel, from bank to bank
    (gaps up to GAP_M inside it, where a cell was not surveyed, are filled
    between their ends);
  - `land` (a topobathymetric model, land and water alike): walking out from
    the line's point on each side, the channel ends where the ground stands
    above the section's `top` for `bank_m` on end. Ground above `top` for
    less than that (an island, a sand) stays in the profile, dry until the
    water reaches it.
  A channel may set its own `top` and `bank_m` (a river whose water stands
  higher upstream), as it may its own `dx_m`, `half_m` and `step_m`, and
  its own `gap_m` (a channel surveyed in strips, with a hole wider than
  GAP_M down its middle).
  From that profile the section's table: at each level, the width of bed
  below it and the wetted perimeter along the bed. Above the profile's banks
  the section rises as walls (`fdmr_plugins.tidal_network`). A transect with
  no bed level near the line takes its channel's nearest one; a channel with
  none at all may name a channel built before it, sharing a junction with it
  (`sections_from`), whose section at that junction it takes throughout.

- **Pools** (#153): water beside the channels that stores the tide but
  carries little through it (harbour basins, a marsh's creeks, a dead-end
  side river), each joined to one junction (`fdmr_plugins.open_network`
  runs it as the solver's pool). Its surface is the area of the open-water
  polygons (`basins`, one of BASINS: Kadaster's TOP10NL, `top10nl`) with
  their centre in the pool's `bbox`, of the uses and tide named in its
  `water` (TOP10NL's harbour basins, "haven", reached by the tide, by
  default). A polygon named as one of the network's channels' waterways
  (but a harbour basin of the same name, as the Botlek's), or whose centre
  lies in a channel's own water (within its section's banks there), is the
  channel's, and not counted again. Its
  bed, for the water it holds: the hydraulic depth at the datum's zero of
  the sections where its junction's channels end (FDMR's choice: no
  soundings of harbours are open), unless the pool states its own `bed`.

The result, `regions/<id>/<network>.json`, holds each junction's place and
each channel's line and sections, levels on the stated datum; each section
with its width from bank to bank and its banks' offsets from the line
(`banks_m`, left negative), which say where its water reaches; and each
pool's junction, area, bed and the polygons counted, summed by name.

    python -m fdmr_runner.network_build ../regions/rhine-meuse tidal
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import fdmr_geo

GAP_M = 80.0  # unsurveyed cells inside a channel up to this wide are filled between their ends, m (FDMR's choice: a few grid cells' worth of a 1 m survey's holes)
SNAP_M = 100.0  # the run of bed nearest the line's point, if the point itself is unsurveyed, this far at most, m (FDMR's choice)
LEVELS = 24  # rows in a section's table (FDMR's choice: rows every 0.5-1.5 m over a channel's depth)
OVERBANK_MAX_M = 12.0  # maximum elevation band above bankfull `top` sampled for canyon/floodplain `Profile(z)`, m (#295)
OVERBANK_LEVELS = 13  # rows in an overbank `Profile(z)` table from `top` to `top + OVERBANK_MAX_M` (#295)


def _pdok_lines(names, a, b, join_m, bbox):
    from fdmr_adapters import pdok
    from fdmr_adapters.lines import line_between

    return line_between(pdok.sections(names), a, b, join_m=join_m)


def _nhd_lines(names, a, b, join_m, bbox):
    from fdmr_adapters import nhd
    from fdmr_adapters.lines import line_between

    return line_between(nhd.flowlines(names, tuple(bbox)), a, b, join_m=join_m)


def _osm_lines(names, a, b, join_m, bbox):
    from fdmr_adapters import osm
    from fdmr_adapters.lines import line_between

    return line_between(osm.ways(names, tuple(bbox)), a, b, join_m=join_m)


def _rws_bed(points):
    from fdmr_adapters import rws_bathymetry

    return rws_bathymetry.bed_levels(points)


def _ncei_bed(points):
    from fdmr_adapters import ncei_dem

    return ncei_dem.bed_levels(points)


def _top10nl_basins(bbox, functions, tidal, names):
    from fdmr_adapters import top10nl

    return top10nl.basins(tuple(bbox), functions=functions, tidal=tidal, names=names)


# Where a network's lines, bed levels and pools' water can come from (its
# `lines`, `bed` and `basins`): each a national adapter's, named by its source,
# never by a place (#180).
LINES = {"pdok": _pdok_lines, "nhd": _nhd_lines, "osm": _osm_lines}
BEDS = {"rws_bathymetry": _rws_bed, "ncei_dem": _ncei_bed, "corila_bathymetry": _ncei_bed}
BASINS = {"top10nl": _top10nl_basins}
BANKS = ("survey", "land")


def sources(net: dict) -> tuple[str, str, str]:
    """The network's line source, bed source and banks rule, checked: each must
    be named (no country's data is assumed)."""
    lines, bed, banks = net.get("lines"), net.get("bed"), net.get("banks", "survey")
    if lines not in LINES:
        raise ValueError(f"[network] lines {lines!r}: one of {sorted(LINES)}")
    if bed not in BEDS:
        raise ValueError(f"[network] bed {bed!r}: one of {sorted(BEDS)}")
    if banks not in BANKS:
        raise ValueError(f"[network] banks {banks!r}: one of {list(BANKS)}")
    if lines != "pdok" and "bbox" not in net:
        raise ValueError(f"[network] lines {lines!r} needs the network's bbox (west, south, east, north)")
    if banks == "land" and "bank_m" not in net:
        raise ValueError('[network] banks "land" needs bank_m, how far the ground stays above top to be a bank')
    return lines, bed, banks


def transect(coords: list[tuple[float, float]], at_m: float, half_m: float, step_m: float) -> tuple[list[tuple[float, float]], np.ndarray]:
    """The points across the line at `at_m` along it, every `step_m` from
    -half_m to +half_m (left to right looking downstream), and their offsets."""
    lat0 = float(np.mean([c[1] for c in coords]))
    a = np.asarray(coords, dtype=float)
    x, y = fdmr_geo.xy(a[:, 0], a[:, 1], lat0)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    at = min(max(at_m, 0.0), s[-1])
    p = np.array([np.interp(at, s, x), np.interp(at, s, y)])
    f, b = min(at + 50, s[-1]), max(at - 50, 0.0)
    t = np.array([np.interp(f, s, x) - np.interp(b, s, x), np.interp(f, s, y) - np.interp(b, s, y)])
    t /= np.hypot(*t)
    n = np.array([-t[1], t[0]])
    off = np.arange(-half_m, half_m + 1e-9, step_m)
    k = fdmr_geo.M_PER_DEG * math.cos(math.radians(lat0))
    pts = [((p[0] + o * n[0]) / k, (p[1] + o * n[1]) / fdmr_geo.M_PER_DEG) for o in off]
    return pts, off


def channel_run(off: np.ndarray, z: list[float | None], banks: str = "survey", top: float | None = None,
                bank_m: float | None = None, gap_m: float = GAP_M) -> tuple[np.ndarray, np.ndarray] | None:
    """The run of bed holding the line's point (offset 0), its small holes
    filled: (offsets, bed levels), or None with no bed level near. `banks`
    (module docstring): "survey", the surveyed run; "land", out from the line's
    point to where the ground stands above `top` for `bank_m` on end. `gap_m`:
    the widest hole joined, GAP_M unless the channel states its own."""
    if banks == "land":
        return _land_run(off, z, float(top), float(bank_m))
    have = np.array([v is not None for v in z])
    if not have.any():
        return None
    zz = np.array([v if v is not None else np.nan for v in z], dtype=float)
    idx = np.where(have)[0]
    # Runs of surveyed cells, joined across holes up to GAP_M.
    runs, start = [], idx[0]
    for a, b in zip(idx, idx[1:]):
        if off[b] - off[a] > gap_m:
            runs.append((start, a))
            start = b
    runs.append((start, idx[-1]))

    def gap(r):
        lo, hi = off[r[0]], off[r[1]]
        return 0.0 if lo <= 0 <= hi else min(abs(lo), abs(hi))
    best = min(runs, key=gap)
    if gap(best) > SNAP_M:
        return None
    i0, i1 = best
    o, v = off[i0:i1 + 1], zz[i0:i1 + 1]
    ok = ~np.isnan(v)
    return o, np.interp(o, o[ok], v[ok])


def _land_run(off: np.ndarray, z: list[float | None], top: float, bank_m: float) -> tuple[np.ndarray, np.ndarray] | None:
    """A topobathymetric transect's channel: from the water nearest the line's
    point out on each side to the first stretch of ground above `top` at least
    `bank_m` long (or the transect's end); holes in the model (None) inside are
    filled between their ends, and a hole longer than GAP_M ends the channel.
    None if there is no ground below `top` within SNAP_M of the line."""
    zz = np.array([v if v is not None else np.nan for v in z], dtype=float)
    step = float(np.median(np.diff(off))) if len(off) > 1 else 1.0
    wet = np.where(~np.isnan(zz) & (zz <= top))[0]
    if not len(wet) or np.min(np.abs(off[wet])) > SNAP_M:
        return None
    centre = int(wet[np.argmin(np.abs(off[wet]))])

    def edge(direction: int) -> int:
        k, last_wet, high, hole = centre, centre, 0.0, 0.0
        while 0 <= k + direction < len(off):
            k += direction
            v = zz[k]
            if np.isnan(v):
                hole += step
                if hole > GAP_M:
                    break
                continue
            hole = 0.0
            if v > top:
                high += step
                if high >= bank_m:
                    break
            else:
                high, last_wet = 0.0, k
        return last_wet

    i0, i1 = edge(-1), edge(+1)
    o, v = off[i0:i1 + 1], zz[i0:i1 + 1]
    ok = ~np.isnan(v)
    return o, np.interp(o, o[ok], v[ok])


def apply_bed_max(secs: list[dict], notes: list[int], bed_max: float, top: float) -> list[dict]:
    """Reject bridge-deck / intertidal-sandflat DEM outlier transects (`z[0] > bed_max`)
    when neighboring sonar sections on the channel are deeper, or depress an unpenetrated
    subaerial LiDAR water-surface floor to `bed_max` while preserving bank widths."""
    good = [j for j, s in enumerate(secs) if s is not None and s["z"][0] <= bed_max]
    out = []
    if good:
        for k, s in enumerate(secs):
            if s["z"][0] <= bed_max:
                out.append(s)
            else:
                near = min(good, key=lambda j: abs(j - k))
                at_val = s["at_m"]
                if round(at_val) not in notes:
                    notes.append(round(at_val))
                out.append({**secs[near], "at_m": at_val, "from_m": secs[near]["at_m"]})
        return out
    for s in secs:
        zs = list(s["z"])
        z0, ztop = zs[0], max(float(top), zs[-1], bed_max + 0.5)
        span_old = max(ztop - z0, 1e-6)
        new_z = [round(bed_max + (zv - z0) * (ztop - bed_max) / span_old, 3) for zv in zs]
        new_z[0] = round(float(bed_max), 3)
        for idx in range(1, len(new_z)):
            if new_z[idx] <= new_z[idx - 1]:
                new_z[idx] = round(new_z[idx - 1] + 0.05, 3)
        out.append({**s, "z": new_z})
    return out


def table(o: np.ndarray, z: np.ndarray, top: float, levels: int = LEVELS) -> tuple[list[float], list[float], list[float]]:
    """A section's table from its bed profile: at each level from its deepest
    point to `top` (or its banks, if higher), the width of bed below the level
    and the wetted perimeter along the bed. Each sample stands for the strip
    of its spacing; a strip partly under water counts in part."""
    step = float(np.median(np.diff(o))) if len(o) > 1 else 1.0
    zmin, ztop = float(z.min()), max(float(top), float(z.max()), float(z.min()) + 0.5)
    zs = np.linspace(zmin, ztop, levels)
    dz = np.abs(np.gradient(z, step)) if len(z) > 1 else np.zeros_like(z)
    slant = np.sqrt(1.0 + dz**2)  # bed length per unit width
    w_out, p_out = [], []
    for lv in zs:
        wet = np.clip((lv - z) / np.maximum(dz * step, 1e-6) + 0.5, 0.0, 1.0) if lv > zmin else (z <= zmin + 1e-9) * 0.5
        w = float(np.sum(wet) * step)
        p = float(np.sum(wet * slant) * step)
        w_out.append(max(w, 0.5 * step))
        p_out.append(max(p, w_out[-1]))
    return [round(float(v), 3) for v in zs], [round(v, 2) for v in w_out], [round(v, 2) for v in p_out]


def overbank_profile(
    off_full: np.ndarray,
    z_full: list[float | None] | np.ndarray,
    banks_m: tuple[float, float] | list[float],
    top: float,
    *,
    land_cover: list[str] | None = None,
    max_above_m: float = OVERBANK_MAX_M,
    levels: int = OVERBANK_LEVELS,
) -> dict[str, list[float] | str] | None:
    """Extract elevation-zoned adjacent terrain & land-cover `Profile(z)` up to
    `+max_above_m` (`+12 m`) above bankfull `top` (`#295`, `ref:arcement1989`, `ref:chow1959`).

    Distinguishes steep canyon/gorge hillsides (scoured rock -> boulder talus -> hillside
    conifers/downed logs: minimal conveyance growth, steep wall-vortex lateral dispersion)
    from overbank riparian/floodplain benches (fast core + vegetative edge `Knight-Shiono`
    momentum split, decoupled `w_conveyance(z)` vs `w_storage(z)`).
    """
    zz = np.array([np.nan if v is None else float(v) for v in z_full], dtype=float)
    ok = np.isfinite(zz)
    if ok.sum() < 4:
        return None
    off = np.asarray(off_full, dtype=float)
    step = float(np.median(np.diff(off))) if len(off) > 1 else 1.0
    left_bank, right_bank = float(banks_m[0]), float(banks_m[1])
    w_bankfull = max(right_bank - left_bank, step)

    outside = ok & ((off < left_bank) | (off > right_bank))
    if not outside.any():
        return None

    # Measure lateral hillside slope outside channel banks to classify gorge vs floodplain bench.
    dist_out = np.where(off < left_bank, left_bank - off, np.maximum(off - right_bank, 0.0))
    near_hill = outside & (dist_out > 0.0) & (dist_out <= 150.0)
    if near_hill.any():
        mean_slope = float(np.nanmedian(np.maximum(zz[near_hill] - float(top), 0.0) / np.maximum(dist_out[near_hill], step)))
    else:
        mean_slope = 0.05
    terrain_archetype = "steep_gorge" if mean_slope >= 0.14 else "overbank_floodplain"

    # Land-cover lookup table (Arcement & Schneider 1989 Tables 1-2, ref:arcement1989; Nepf canopy C_D*a).
    cover_lut = {
        "rock": (0.038, 0.000),
        "talus": (0.058, 0.008),
        "conifer": (0.095, 0.045),
        "riparian": (0.090, 0.042),
        "forest": (0.110, 0.055),
        "orchard": (0.075, 0.030),
        "marsh": (0.104, 0.038),
        "crop": (0.042, 0.006),
        "mudflat": (0.029, 0.000),
    }

    zs = np.linspace(float(top), float(top) + float(max_above_m), max(int(levels), 2))
    z_col, w_conv_col, w_stor_col, n_edge_col, cda_col, k_lat_col = [], [], [], [], [], []

    for lv in zs:
        dz_above = float(lv) - float(top)
        inund_out = outside & (zz <= lv)
        w_overbank = float(np.sum(inund_out) * step)
        w_storage = w_bankfull + w_overbank

        if not inund_out.any():
            n_edge = 0.035 if terrain_archetype == "steep_gorge" else 0.032
            cda = 0.0
        elif land_cover is not None and len(land_cover) == len(off):
            idxs = np.flatnonzero(inund_out)
            ns, cdas = [], []
            for idx in idxs:
                key = str(land_cover[idx]).lower()
                n_v, c_v = cover_lut.get(key, (0.050, 0.015))
                ns.append(n_v)
                cdas.append(c_v)
            n_edge = float(np.mean(ns))
            cda = float(np.mean(cdas))
        elif terrain_archetype == "steep_gorge":
            # Elevation-zoned canyon wall (#295): 0..3 m bare scoured rock, 3..6 m boulder talus, 6..12 m conifers/logs.
            h_band = lv - zz[inund_out]
            if dz_above <= 3.0:
                n_edge, cda = 0.038, 0.001
            elif dz_above <= 6.0:
                n_edge, cda = 0.058, 0.010
            else:
                wood_frac = float(np.clip((dz_above - 6.0) / 6.0, 0.0, 1.0))
                n_edge = 0.058 + 0.042 * wood_frac
                cda = 0.010 + 0.038 * wood_frac * float(np.clip(np.mean(h_band) / 3.0, 0.2, 1.0))
        else:
            # Overbank floodplain bench: grass/levee toe -> riparian willow/cottonwood/orchard canopy.
            veg_frac = float(np.clip(dz_above / 4.0, 0.0, 1.0))
            n_edge = 0.040 + 0.062 * veg_frac
            cda = 0.005 + 0.040 * veg_frac

        # Knight-Shiono compound-channel conveyance efficiency on overbank strip:
        # high edge roughness & stem drag throttle active conveyance width relative to storage width.
        n_core = 0.026
        convey_eff = ((n_core / max(n_edge, n_core)) ** 1.5) / (1.0 + 18.0 * cda)
        if terrain_archetype == "steep_gorge":
            convey_eff *= 0.55  # steep wall separation stalls top-side margins
        w_conveyance = w_bankfull + convey_eff * w_overbank

        # Lateral core-edge vortex shear exchange rate (1/s): captures 8x-12x canyon vortex dispersion
        # and compound-channel floodplain shear tailing.
        if dz_above <= 0.0 or w_overbank <= 0.0:
            k_lat = 0.0
        elif terrain_archetype == "steep_gorge":
            k_lat = 1.2e-4 * (1.0 + 0.65 * dz_above)
        else:
            k_lat = 4.5e-5 * (1.0 + 12.0 * cda) * min(w_overbank / w_bankfull, 4.0)

        z_col.append(round(float(lv), 3))
        w_conv_col.append(round(float(w_conveyance), 2))
        w_stor_col.append(round(float(w_storage), 2))
        n_edge_col.append(round(float(n_edge), 4))
        cda_col.append(round(float(cda), 4))
        k_lat_col.append(round(float(k_lat), 7))

    return {
        "archetype": terrain_archetype,
        "z": z_col,
        "w_conveyance": w_conv_col,
        "w_storage": w_stor_col,
        "edge_roughness_n": n_edge_col,
        "stem_drag_cd_a": cda_col,
        "lateral_exchange_rate": k_lat_col,
    }


def in_channel(channels: list[dict], lon: float, lat: float) -> str | None:
    """The channel whose water holds the point (inside its section's banks
    at the nearest point along its line), or None."""
    for c in channels:
        line = [tuple(p) for p in c["coords"]]
        _, _, off, along_m = fdmr_geo.nearest_on_line(line, (lon, lat))
        m = len(c["sections"])
        k = int(round(along_m / max(fdmr_geo.along(line)[-1], 1e-9) * (m - 1)))
        sec = c["sections"][k]
        half = sec.get("bank_to_bank_m", 0.0) / 2.0
        if off <= max(abs(b) for b in sec.get("banks_m", [-half, half])):
            return c["id"]
    return None


def hydraulic_depth(section: dict, level: float = 0.0) -> float:
    """A section's area over its top width at `level`, m (its table's)."""
    z, w = np.asarray(section["z"], dtype=float), np.asarray(section["w"], dtype=float)
    if level <= z[0]:
        return 0.0
    zs = np.append(z[z < level], level)
    ws = np.interp(zs, z, w)
    area = float(np.sum(0.5 * (ws[1:] + ws[:-1]) * np.diff(zs)))
    return area / float(np.interp(level, z, w))


def pools(cfg: dict, channels: list[dict], basins=None) -> list[dict]:
    """Each of the network's `[[pools]]` measured (module docstring)."""
    if not cfg.get("pools"):
        return []
    src = cfg["network"].get("basins")
    need_basins = any("area_m2" not in p for p in cfg["pools"])
    if basins is None and need_basins:
        if src not in BASINS:
            raise ValueError(f"[network] basins {src!r}: one of {sorted(BASINS)} (the network has pools)")
        basins = BASINS[src]
    junctions = {j["id"] for j in cfg["junctions"]}
    named = {n for c in cfg["channels"] for n in c["names"]}
    out = []
    for p in cfg["pools"]:
        if p["junction"] not in junctions:
            raise ValueError(f"pool {p['id']}: no junction {p['junction']!r}")
        if "area_m2" in p:
            kept = float(p["area_m2"])
            pieces, left, by_name = 1, 0, {p.get("name", p["id"]): round(kept)}
        else:
            water = p.get("water", {})
            tidal, functions = water.get("tidal", True), water.get("functions", ["haven"])
            found = basins(p["bbox"], None if functions == "any" else tuple(functions),
                           None if tidal == "any" else bool(tidal), tuple(water["names"]) if "names" in water else None)
            kept, by_name, left = 0.0, {}, 0
            for b in found:
                if (b["name"] in named and b["function"] != "haven") or in_channel(channels, b["lon"], b["lat"]):
                    left += 1
                    continue
                kept += b["area_m2"]
                key = b["name"] or "(unnamed)"
                by_name[key] = by_name.get(key, 0.0) + b["area_m2"]
            pieces = len(found) - left
        if kept <= 0:
            raise ValueError(f"pool {p['id']}: no water found in its bbox")
        if "bed" in p:
            bed = float(p["bed"])
        else:
            ends = [c["sections"][0] if c["from"] == p["junction"] else c["sections"][-1]
                    for c in channels if p["junction"] in (c["from"], c["to"])]
            if not ends:
                raise ValueError(f"pool {p['id']}: no channel ends at {p['junction']!r} and no bed is stated")
            bed = -float(np.mean([hydraulic_depth(e) for e in ends]))
        out.append({"id": p["id"], "junction": p["junction"], "area_m2": round(kept), "bed": round(bed, 2),
                    "pieces": pieces, "left_in_channels": left,
                    "names": {k: round(v) for k, v in sorted(by_name.items(), key=lambda kv: -kv[1])}})
    return out


def check_route(channel: str, line) -> None:
    """Reject backtracks and crossings before measuring a channel or reusing a cache.

    Integer microdegrees match the saved precision. Sweep the segments west
    to east and test only those whose bounding boxes can overlap.
    """
    pts = [(round(round(x, 6) * 1e6), round(round(y, 6) * 1e6)) for x, y in line]
    if len(pts) < 2 or len(set(pts)) != len(pts):
        raise ValueError(f"channel {channel}: repeated or missing point, check endpoints and waypoints")

    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    segments = []
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        left, right = sorted((a[0], b[0]))
        low, high = sorted((a[1], b[1]))
        segments.append((left, right, low, high, i, a, b))
    active = []
    for left, right, low, high, i, a, b in sorted(segments):
        active = [s for s in active if s[0] >= left]
        for _, bottom, top, j, c, d in active:
            if top < low or bottom > high:
                continue
            if abs(i - j) == 1:
                # Neighbours share one endpoint, but cannot double back.
                if side(a, b, c) or side(a, b, d) or (b[0]-a[0])*(d[0]-c[0]) + (b[1]-a[1])*(d[1]-c[1]) > 0:
                    continue
            elif side(a, b, c) * side(a, b, d) > 0 or side(c, d, a) * side(c, d, b) > 0:
                continue
            raise ValueError(f"channel {channel}: segments {i} and {j} overlap or cross, check waypoints")
        active.append((right, low, high, i, a, b))


def build(region_dir: Path, name: str, sections=None, waterways=None, only: list[str] | None = None, log=None,
          cache: Path | None = None, basins=None) -> dict:
    """The network described in `<name>.toml`: junctions, and each channel's
    line and sections. With `cache`, each channel built is kept there as it is
    done, and a channel already there (built from the same description) is
    not built again."""
    cfg = tomllib.loads((Path(region_dir) / f"{name}.toml").read_text(encoding="utf-8"))
    net = cfg["network"]
    junctions = {j["id"]: (j["lon"], j["lat"]) for j in cfg["junctions"]}
    line_src, bed_src, banks = sources(net)
    if waterways is None:
        def waterways(names, a, b, join_m=25.0):
            full_box = net.get("bbox")
            if full_box and line_src in ("nhd", "osm"):
                tight = [
                    max(full_box[0], min(a[0], b[0]) - 0.18),
                    max(full_box[1], min(a[1], b[1]) - 0.18),
                    min(full_box[2], max(a[0], b[0]) + 0.18),
                    min(full_box[3], max(a[1], b[1]) + 0.18),
                ]
                try:
                    return LINES[line_src](names, a, b, join_m, tight)
                except ValueError:
                    pass
            return LINES[line_src](names, a, b, join_m, full_box)
    sections = sections or BEDS[bed_src]
    out = {"network": name, "datum": net["datum"], "source": net.get("source", ""),
           "junctions": {k: [round(v[0], 6), round(v[1], 6)] for k, v in junctions.items()}, "channels": []}
    done = json.loads(cache.read_text(encoding="utf-8")) if cache is not None and cache.exists() else {}
    for ch in cfg["channels"]:
        if only and ch["id"] not in only:
            continue
        a, b = junctions[ch["from"]], junctions[ch["to"]]
        top, bank_m = ch.get("top", net["top"]), ch.get("bank_m", net.get("bank_m"))
        key = json.dumps([ch, a, b, net["dx_m"], net.get("half_m"), net.get("step_m"), net["top"], line_src, bed_src, banks,
                          net.get("bank_m"), "banks_m"], sort_keys=True)
        if ch["id"] in done and done[ch["id"]]["key"] == key:
            check_route(ch["id"], done[ch["id"]]["channel"]["coords"])
            out["channels"].append(done[ch["id"]]["channel"])
            continue
        if "coords" in ch:
            line = [a, *[tuple(p[:2]) for p in ch["coords"]], b]
        else:
            join_m = ch.get("join_m", net.get("join_m", 25.0))
            waypoints = [a, *[tuple(p[:2]) for p in ch.get("via", [])], b]
            line = []
            for wa, wb in zip(waypoints[:-1], waypoints[1:]):
                piece = [tuple(p[:2]) for p in waterways(ch["names"], wa, wb, join_m)]
                line.extend(piece if not line else piece[1:])
            # The channel runs from junction to junction: its line's ends are moved onto them.
            line = [a, *line[1:-1], b] if len(line) > 2 else [a, b]
        check_route(ch["id"], line)
        length = fdmr_geo.along(line)[-1]
        dx = ch.get("dx_m", net["dx_m"])
        m = max(2, int(math.ceil(length / dx)) + 1)
        half, step = ch.get("half_m", net.get("half_m", 600.0)), ch.get("step_m", net.get("step_m", 10.0))
        secs, notes = [], []
        transects, all_pts = [], []
        for k in range(m):
            at = length * k / (m - 1)
            # A junction's own point is a blend of its channels: the section is taken a little inside.
            at_s = min(max(at, min(dx / 4, 300.0)), length - min(dx / 4, 300.0))
            pts, off = transect(line, at_s, half, step)
            transects.append((at, off, len(pts)))
            all_pts.extend(pts)
        all_z = sections(all_pts) if all_pts else []
        pos = 0
        for at, off, n_pts in transects:
            raw_z = all_z[pos:pos + n_pts]
            pos += n_pts
            run = channel_run(off, raw_z, banks, top, bank_m, ch.get("gap_m", GAP_M))
            if run is None:
                secs.append(None)
                notes.append(round(at))
                continue
            z, w, p = table(run[0], run[1], top)
            banks_pair = [round(float(run[0][0]), 1), round(float(run[0][-1]), 1)]
            sec_entry = {"at_m": round(at, 1), "z": z, "w": w, "p": p, "bank_to_bank_m": round(float(run[0][-1] - run[0][0]), 1),
                         "banks_m": banks_pair}
            ob = overbank_profile(off, raw_z, banks_pair, top)
            if ob is not None:
                sec_entry["overbank_profile"] = ob
            secs.append(sec_entry)
        if all(s is None for s in secs) and ch.get("sections_from"):
            # No bed level anywhere along it (off the bed model's coverage): the
            # section of the named channel nearest the junction the two share, said
            # in `sections_from` and every point listed as unsurveyed.
            donor = next((c for c in out["channels"] if c["id"] == ch["sections_from"]), None)
            if donor is None:
                raise ValueError(f"channel {ch['id']}: sections_from {ch['sections_from']!r} is not a channel built before it")
            shared = {ch["from"], ch["to"]} & {donor["from"], donor["to"]}
            if shared:
                s0 = donor["sections"][0 if donor["from"] in shared else -1]
            else:
                d_up = min(fdmr_geo.distance_m(a, tuple(donor["coords"][0])), fdmr_geo.distance_m(b, tuple(donor["coords"][0])))
                d_dn = min(fdmr_geo.distance_m(a, tuple(donor["coords"][-1])), fdmr_geo.distance_m(b, tuple(donor["coords"][-1])))
                s0 = donor["sections"][0 if d_up <= d_dn else -1]
            secs = [{**s0, "at_m": round(length * k / (m - 1), 1), "from_channel": donor["id"], "from_m": s0["at_m"]}
                    for k in range(m)]
        if all(s is None for s in secs):
            raise ValueError(f"channel {ch['id']}: no bed level near the line on any transect")
        for k, s in enumerate(secs):
            if s is None:
                near = min((j for j in range(m) if secs[j] is not None), key=lambda j: abs(j - k))
                secs[k] = {**secs[near], "at_m": round(length * k / (m - 1), 1), "from_m": secs[near]["at_m"]}
        bed_max = ch.get("bed_max", net.get("bed_max"))
        if bed_max is not None:
            secs = apply_bed_max(secs, notes, float(bed_max), float(top))
            notes.sort()
        out["channels"].append({"id": ch["id"], "from": ch["from"], "to": ch["to"], "length_m": round(length, 1),
                                "coords": [[round(x, 6), round(y, 6)] for x, y in line], "sections": secs,
                                "unsurveyed_m": notes})
        if cache is not None:
            done[ch["id"]] = {"key": key, "channel": out["channels"][-1]}
            cache.write_text(json.dumps(done, separators=(",", ":")), encoding="utf-8")
        if log:
            log(f"{ch['id']}: {length / 1000:.1f} km, {m} sections, {len(notes)} unsurveyed")
    if not only:
        out["pools"] = pools(cfg, out["channels"], basins)
        for p in out["pools"]:
            if log:
                log(f"pool {p['id']} at {p['junction']}: {p['area_m2'] / 1e6:.2f} km2 from {p['pieces']} pieces, bed {p['bed']}")
    out["built"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("network")
    ap.add_argument("--only", nargs="*", help="build these channels only (a trial; not written)")
    args = ap.parse_args(argv)
    cache = Path(args.region) / f"{args.network}.partial.json"
    out = build(Path(args.region), args.network, only=args.only, log=lambda m: print(m, flush=True), cache=cache)
    path = Path(args.region) / f"{args.network}.json"
    if args.only:
        path = path.with_suffix(".trial.json")
    path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"{path}: {len(out['channels'])} channels")
    for c in out["channels"]:
        deep = min(s["z"][0] for s in c["sections"])
        widths = [s["bank_to_bank_m"] for s in c["sections"]]
        print(f"  {c['id']:22s} {c['length_m'] / 1000:6.1f} km  {len(c['sections']):3d} sections  deepest {deep:6.1f} m"
              f"  bank to bank {min(widths):5.0f}-{max(widths):5.0f} m  unsurveyed at {c['unsurveyed_m']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
