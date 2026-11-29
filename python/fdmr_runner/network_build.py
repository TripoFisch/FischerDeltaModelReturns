"""A channel network for our own solver built from open data, where no
model of the network can be had (issue #23): the network a region input
driver (`fdmr_plugins.open_network`) runs.

From the region's network file (`regions/<id>/<network>.toml`):

- **Channels.** Each channel's line is its waterway's sections in a national
  waterway network (Rijkswaterstaat's NWB Vaarwegen for the Netherlands,
  `fdmr_adapters.pdok`), walked from the junction it starts at to the one it
  ends at; computational points at most `dx_m` apart along it.
- **Cross-sections.** At each point, a transect square to the line is
  sampled every `step_m` for the measured bed level (Rijkswaterstaat's 1 m
  bed levels, `fdmr_adapters.rws_bathymetry`). The survey covers the water
  only, so the run of sampled bed holding the line's point is the channel,
  from bank to bank (gaps up to GAP_M inside it, where a cell was not
  surveyed, are filled between their ends). From that profile the section's
  table: at each level, the width of bed below it and the wetted perimeter
  along the bed. Above the profile's banks the section rises as walls
  (`fdmr_plugins.tidal_network`). A transect with no survey takes its
  channel's nearest surveyed section.

The result, `regions/<id>/<network>.json`, holds each junction's place and
each channel's line and sections, levels on the stated datum.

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


def channel_run(off: np.ndarray, z: list[float | None]) -> tuple[np.ndarray, np.ndarray] | None:
    """The surveyed run of bed holding the line's point (offset 0), its
    small holes filled: (offsets, bed levels), or None with no survey near."""
    have = np.array([v is not None for v in z])
    if not have.any():
        return None
    zz = np.array([v if v is not None else np.nan for v in z], dtype=float)
    idx = np.where(have)[0]
    # Runs of surveyed cells, joined across holes up to GAP_M.
    runs, start = [], idx[0]
    for a, b in zip(idx, idx[1:]):
        if off[b] - off[a] > GAP_M:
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


def table(o: np.ndarray, z: np.ndarray, top: float, levels: int = LEVELS) -> tuple[list[float], list[float], list[float]]:
    """A section's table from its bed profile: at each level from its deepest
    point to `top` (or its banks, if higher), the width of bed below the level
    and the wetted perimeter along the bed. Each sample stands for the strip
    of its spacing; a strip partly under water counts in part."""
    step = float(np.median(np.diff(o))) if len(o) > 1 else 1.0
    zmin, ztop = float(z.min()), max(float(top), float(z.max()))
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


def build(region_dir: Path, name: str, sections=None, waterways=None, only: list[str] | None = None, log=None,
          cache: Path | None = None) -> dict:
    """The network described in `<name>.toml`: junctions, and each channel's
    line and sections. With `cache`, each channel built is kept there as it is
    done, and a channel already there (built from the same description) is
    not built again."""
    cfg = tomllib.loads((Path(region_dir) / f"{name}.toml").read_text(encoding="utf-8"))
    net = cfg["network"]
    junctions = {j["id"]: (j["lon"], j["lat"]) for j in cfg["junctions"]}
    if waterways is None:
        from fdmr_adapters import pdok, rws_bathymetry
        from fdmr_adapters.lines import line_between

        sections = sections or rws_bathymetry.bed_levels

        def waterways(names, a, b, join_m=25.0):
            return line_between(pdok.sections(names), a, b, join_m=join_m)
    elif sections is None:
        from fdmr_adapters import rws_bathymetry

        sections = rws_bathymetry.bed_levels
    out = {"network": name, "datum": net["datum"], "source": net.get("source", ""),
           "junctions": {k: [round(v[0], 6), round(v[1], 6)] for k, v in junctions.items()}, "channels": []}
    done = json.loads(cache.read_text(encoding="utf-8")) if cache is not None and cache.exists() else {}
    for ch in cfg["channels"]:
        if only and ch["id"] not in only:
            continue
        a, b = junctions[ch["from"]], junctions[ch["to"]]
        key = json.dumps([ch, a, b, net["dx_m"], net.get("half_m"), net.get("step_m"), net["top"]], sort_keys=True)
        if ch["id"] in done and done[ch["id"]]["key"] == key:
            out["channels"].append(done[ch["id"]]["channel"])
            continue
        line = [tuple(p[:2]) for p in waterways(ch["names"], a, b, ch.get("join_m", net.get("join_m", 25.0)))]
        # The channel runs from junction to junction: its line's ends are moved onto them.
        line = [a, *line[1:-1], b] if len(line) > 2 else [a, b]
        length = fdmr_geo.along(line)[-1]
        dx = ch.get("dx_m", net["dx_m"])
        m = max(2, int(math.ceil(length / dx)) + 1)
        half, step = ch.get("half_m", net.get("half_m", 600.0)), ch.get("step_m", net.get("step_m", 10.0))
        secs, notes = [], []
        for k in range(m):
            at = length * k / (m - 1)
            # A junction's own point is a blend of its channels: the section is taken a little inside.
            at_s = min(max(at, min(dx / 4, 300.0)), length - min(dx / 4, 300.0))
            pts, off = transect(line, at_s, half, step)
            run = channel_run(off, sections(pts))
            if run is None:
                secs.append(None)
                notes.append(round(at))
                continue
            z, w, p = table(run[0], run[1], net["top"])
            secs.append({"at_m": round(at, 1), "z": z, "w": w, "p": p, "bank_to_bank_m": round(float(run[0][-1] - run[0][0]), 1)})
        if all(s is None for s in secs):
            raise ValueError(f"channel {ch['id']}: no surveyed bed on any transect")
        for k, s in enumerate(secs):
            if s is None:
                near = min((j for j in range(m) if secs[j] is not None), key=lambda j: abs(j - k))
                secs[k] = {**secs[near], "at_m": round(length * k / (m - 1), 1), "from_m": secs[near]["at_m"]}
        out["channels"].append({"id": ch["id"], "from": ch["from"], "to": ch["to"], "length_m": round(length, 1),
                                "coords": [[round(x, 6), round(y, 6)] for x, y in line], "sections": secs,
                                "unsurveyed_m": notes})
        if cache is not None:
            done[ch["id"]] = {"key": key, "channel": out["channels"][-1]}
            cache.write_text(json.dumps(done, separators=(",", ":")), encoding="utf-8")
        if log:
            log(f"{ch['id']}: {length / 1000:.1f} km, {m} sections, {len(notes)} unsurveyed")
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
