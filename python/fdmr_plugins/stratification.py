"""Where a depth-averaged block's well-mixed assumption breaks (#181):
stratification, and salt reaching a seam. The block's declared vertical
profile (`laws.vertical`, docs/contract.md section 3) is checked against the
state the model itself computes, channel by channel and step by step, rather
than only listed.

**Stratified.** Fischer's estuarine Richardson number,

    Ri_E = (drho / rho) g Q_f / (W U_t^3)

(Fischer 1972, ref:fischer1972; Fischer et al. 1979, ch. 7, ref:fischer1979),
worked out for each channel over a lunar day (24.84 h, two of the main
lunar tide's periods, so the diurnal inequality is in it) centred on each
step:

- Q_f, the river's flow through the channel: the size of its mean flow over
  the window;
- W, the channel's width (its mean water-surface width, as published);
- U_t, the root-mean-square tidal velocity, as Fischer defines it: the
  standard deviation over the window of the channel's mean velocity, its
  flow over its area;
- drho, the difference between the saltier and the fresher water that meet
  in the channel: its saltiest water over the window less its freshest,
  as densities by the international equation of state of sea water
  (EOS-80 at the surface, ref:unesco1981) at the water's temperature, or
  15 C where none is published. Fischer's drho is the river's water against
  the sea's, the two that meet in an estuary; in a network, the water a
  channel meets is what the tide carries past it, and over a tide that
  is the salt difference across one tidal excursion (below). A difference
  below the Venice system's fresh-water limit (0.5 psu, ref:venice1958)
  counts as none.

  Before #181's Delta check (2 Dec 2026), drho was the channel's saltiest
  water less the network's freshest (its rivers'). A slough whose water is
  brackish all through, with no fresher water reaching it (a dead-end
  bypass holding a river's and the farms' salt, a marsh's gated
  distribution channels), then took the whole estuary's drho over a tidal
  velocity near nought, and Ri_E ran to millions: a channel flagged on its
  stillness, not on any water to layer it. Water of one density cannot
  stratify, however still.

Below 0.08 an estuary is well mixed; above 0.8 strongly stratified
(Fischer et al. 1979, ch. 7). A channel above 0.8 where its block assumes
`well-mixed` is flagged **stratified**: the depth-averaged block is smearing
a wedge there.

**Salt reaching a seam.** A block's port at a junction (`kind` node, or a
carved block's `cut`, #178) whose other side cannot carry salt (neither
salinity nor conductance among its quantities), or carries it in one layer
(`single`), is a seam a wedge would be chopped at. Salt above the fresh-water
limit (0.5 psu) in a channel within one tidal excursion of that junction
(the length the tide carries water to and fro, sqrt(2) U_t T / pi with T the
main lunar tide's period, along the channels) is flagged.

Not adopted: the outside review's thresholds (0.5 psu at the bed, a layer
Richardson number of 0.8): Ri_E and its thresholds have published sources.
Nor, for still water: a floor under U_t, which no source gives and which
would hide layering where still water does meet saltier (a basin behind
sluices that let the sea in, a marsh's gated outfalls);
or the tide's velocity amplitude for U_t, which is not Fischer's (sqrt 2
times the rms) and still goes as 1/U_t^3. Where still water does meet a
salt difference, Ri_E's size past 0.8 says only that nothing stirs it:
the quality file writes it up to 10.
"""

from __future__ import annotations

import heapq
import tomllib
from pathlib import Path

import numpy as np

G = 9.80665  # m/s2, standard gravity
WELL_MIXED_BELOW = 0.08  # Ri_E: well mixed below (Fischer et al. 1979, ch. 7; ref:fischer1979)
STRATIFIED_ABOVE = 0.8  # Ri_E: strongly stratified above (the same)
FRESH_PSU = 0.5  # the Venice system's fresh-water limit (ref:venice1958): a salt difference less than it counts as none
M2_S = 12.4206012 * 3600  # the main lunar semidiurnal tide's period, s (Doodson's M2)
WINDOW_S = 2 * M2_S  # a lunar day: two M2 periods
T_DEFAULT_C = 15.0  # the water's temperature where none is published (FDMR's choice: drho changes by about 10% from 5 to 25 C)
SALT = ("salinity", "conductance")  # what carries salt across a port
MAX_EPISODES = 200  # listed per kind of flag, the longest first (FDMR's choice: the page shows them all)
RI_CAP = 10.0  # Ri_E published up to this, more written as it (FDMR's choice: past 0.8 it is stratified however far; the file's 16-bit steps then resolve 0.0002)


def density(s, t=T_DEFAULT_C):
    """Sea water's density at the surface, kg/m3, from practical salinity (psu)
    and temperature (degC): EOS-80's one-atmosphere equation (Millero and
    Poisson 1981, in UNESCO 1981, ref:unesco1981)."""
    s, t = np.asarray(s, dtype=float), np.asarray(t, dtype=float)
    s = np.clip(s, 0.0, None)
    rw = 999.842594 + t * (6.793952e-2 + t * (-9.095290e-3 + t * (1.001685e-4 + t * (-1.120083e-6 + t * 6.536332e-9))))
    a = 0.824493 + t * (-4.0899e-3 + t * (7.6438e-5 + t * (-8.2467e-7 + t * 5.3875e-9)))
    b = -5.72466e-3 + t * (1.0227e-4 - t * 1.6546e-6)
    return rw + a * s + b * s**1.5 + 4.8314e-4 * s * s


def _windows(times: np.ndarray, half_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Each step's window, [a, b) of the records within half_s of it."""
    t = np.asarray(times, dtype=float)
    return np.searchsorted(t, t - half_s, "left"), np.searchsorted(t, t + half_s, "right")


def _rolling(x: np.ndarray, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean and standard deviation over each window (rows), NaNs left out."""
    ok = np.isfinite(x)
    z = np.where(ok, x, 0.0)
    c1 = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(z, axis=0)])
    c2 = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(z * z, axis=0)])
    cn = np.vstack([np.zeros((1, x.shape[1])), np.cumsum(ok, axis=0)])
    n = cn[b] - cn[a]
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (c1[b] - c1[a]) / n
        v = (c2[b] - c2[a]) / n - m * m
    return m, np.sqrt(np.clip(v, 0.0, None))


def _rolling_max(x: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    out = np.full(x.shape, np.nan)
    for i in range(len(a)):
        w = x[a[i]:b[i]]
        if np.isfinite(w).any():
            out[i] = np.nanmax(w, axis=0)
    return out


def richardson(times, q, area, width, salinity, temperature=None) -> tuple[np.ndarray, np.ndarray]:
    """Ri_E and U_t (m/s) for each step and channel (module docstring).
    `q` and `area` (records, channels): each channel's mean flow (m3/s) and
    water area (m2); `width` (channels), m; `salinity` (records, channels),
    psu; `temperature` likewise, degC, or None."""
    t = np.asarray(times, dtype=float)
    q, area, sal = (np.asarray(x, dtype=float) for x in (q, area, salinity))
    w = np.asarray(width, dtype=float)[None, :]
    a, b = _windows(t, WINDOW_S / 2)
    with np.errstate(invalid="ignore", divide="ignore"):
        u = np.where(area > 1.0, q / area, np.nan)
    qf, _ = _rolling(q, a, b)
    _, ut = _rolling(u, a, b)
    smax = _rolling_max(sal, a, b)
    fresh = -_rolling_max(-sal, a, b)  # the freshest water the tide brings past the channel over the window
    ds = smax - fresh
    ds = np.where(ds >= FRESH_PSU, ds, 0.0)
    temp = T_DEFAULT_C if temperature is None else np.where(np.isfinite(temperature), temperature, T_DEFAULT_C)
    r_salt, r_fresh = density(fresh + ds, temp), density(fresh, temp)
    with np.errstate(invalid="ignore", divide="ignore"):
        ri = (r_salt - r_fresh) / r_salt * G * np.abs(qf) / (w * ut**3)
    ri = np.where(ds > 0, ri, 0.0)
    ri = np.where(np.isfinite(ri) | (ds > 0), ri, np.nan)
    ri = np.where((ds > 0) & ~np.isfinite(ri), np.inf, ri)  # salt and no tide to stir it: stratified past measure
    return ri, ut


def episodes(times, on: np.ndarray, value: np.ndarray, names: list[str], key: str) -> list[dict]:
    """Each channel's runs of steps where `on`: from, to, its steps, and the most of `value` in it."""
    from datetime import datetime, timezone

    def utc(x):
        return datetime.fromtimestamp(int(x), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")

    out = []
    for c in range(on.shape[1]):
        col = np.concatenate([[False], on[:, c], [False]])
        edges = np.flatnonzero(col[1:] != col[:-1])
        for s, e in zip(edges[::2], edges[1::2]):
            v = value[s:e, c]
            top = float(np.nanmax(np.where(np.isfinite(v), v, 1e9))) if len(v) else float("nan")
            out.append({"channel": names[c], "from": utc(times[s]), "to": utc(times[e - 1]), "steps": int(e - s),
                        key: round(top, 3) if top < 1e9 else None})
    out.sort(key=lambda x: -x["steps"])
    return out[:MAX_EPISODES]


def distances(nodes: list, ups: list, downs: list, lengths: list, start) -> dict:
    """Along the channels from `start`, m, to every junction it reaches (Dijkstra)."""
    adj: dict = {}
    for u, d, length in zip(ups, downs, lengths):
        adj.setdefault(u, []).append((d, float(length)))
        adj.setdefault(d, []).append((u, float(length)))
    best = {start: 0.0}
    heap = [(0.0, start)]
    while heap:
        x, n = heapq.heappop(heap)
        if x > best.get(n, np.inf):
            continue
        for m, length in adj.get(n, []):
            if x + length < best.get(m, np.inf):
                best[m] = x + length
                heapq.heappush(heap, (x + length, m))
    return best


# --- Which ports are seams --------------------------------------------------------------------------

def _blocks(region_dir: Path) -> dict[str, dict]:
    out = {}
    for f in sorted((Path(region_dir) / "blocks").glob("*.toml")):
        b = tomllib.loads(f.read_text(encoding="utf-8")).get("block", {})
        out[b.get("id", f.stem)] = b
    return out


def vertical_of(region_dir: Path, block: str) -> str | None:
    return _blocks(region_dir).get(block, {}).get("laws", {}).get("vertical")


def seams(region_dir: Path, block: str) -> list[dict]:
    """The block's ports at a junction (and its carved blocks' cuts, #178)
    whose other side cannot carry salt or carries it in one layer: {port,
    node (its id: a junction's number or name), joins, why}."""
    blocks = _blocks(region_dir)
    mine = [(block, p) for p in blocks.get(block, {}).get("port", [])]
    mine += [(bid, p) for bid, b in blocks.items() if b.get("carved_from") == block for p in b.get("port", [])]
    out = []
    for bid, p in mine:
        parts = p.get("joins", "").split(":")
        if p.get("kind") not in ("node", "cut") or parts[0] == "boundary" or len(parts) != 3:
            continue
        other = blocks.get(parts[0], {})
        if p.get("kind") == "cut" and bid == block and other.get("carved_from") != block:
            continue  # a cut that is not a carve's (the channels' ends in the sea's water, #148): not a seam between our blocks
        q = next((o for o in other.get("port", []) if o.get("id") == parts[2] and o.get("kind", "port") == parts[1]), None)
        if q is None:
            continue
        carries = [x for x in q.get("quantities", []) if x in SALT]
        if p.get("kind") == "cut" and bid != block:  # a carved block's cut: the node is its own port's id
            node = p["id"]
        elif p.get("kind") == "cut":
            node = p["id"].split("@", 1)[-1]
        else:
            node = p["id"]
        if not carries:
            why = f"{parts[0]} carries no salt"
        elif (q.get("layers") or {}).get("scheme", "single") == "single":
            why = f"{parts[0]} carries it in one layer"
        else:
            continue
        if not any(s["node"] == node and s["joins"] == p["joins"] for s in out):
            out.append({"port": f"{bid}:{p['id']}", "node": node, "joins": p["joins"], "why": why})
    return out


def check(times, q, area, width, salinity, names: list[str], ups: list, downs: list, lengths: list,
          seam_ports: list[dict], node_ids: dict, vertical: str | None, temperature=None) -> tuple[np.ndarray, dict]:
    """Ri_E for each step and channel, and the reach's `vertical_checks`
    (docs/format.md): the profile its block assumes, the thresholds, each
    stratified episode, and each seam salt reached. `node_ids` maps a
    port's node (a junction's number or name, as text) to the junction ids
    `ups` and `downs` use."""
    ri, ut = richardson(times, q, area, width, salinity, temperature)
    out = {"law": "estuarine-richardson", "assumed": vertical or "none declared",
           "thresholds": {"well_mixed_below": WELL_MIXED_BELOW, "stratified_above": STRATIFIED_ABOVE, "fresh_psu": FRESH_PSU},
           "window_h": round(WINDOW_S / 3600, 2)}
    finite = np.where(np.isfinite(ri), ri, np.where(np.isinf(ri), 1e9, np.nan))
    out["partly_mixed_steps"] = int(np.nansum((finite >= WELL_MIXED_BELOW) & (finite <= STRATIFIED_ABOVE)))
    strat = finite > STRATIFIED_ABOVE
    out["stratified_steps"] = int(strat.sum())
    out["stratified"] = episodes(times, strat, ri, names, "ri_e_max") if vertical == "well-mixed" else []
    sal = np.asarray(salinity, dtype=float)
    excursion = np.sqrt(2.0) * ut * M2_S / np.pi
    found = []
    for s in seam_ports:
        start = node_ids.get(str(s["node"]))
        if start is None:
            continue
        dist = distances([], ups, downs, lengths, start)
        near = np.array([min(dist.get(u, np.inf), dist.get(d, np.inf)) for u, d in zip(ups, downs)])
        on = (near[None, :] <= np.where(np.isfinite(excursion), excursion, 0.0)) & (sal > FRESH_PSU)
        hit = on.any(axis=1)
        if not hit.any():
            continue
        top = np.where(on, np.nan_to_num(sal, nan=-np.inf), -np.inf).max(axis=1)
        for e in episodes(times, hit[:, None], np.where(hit, top, np.nan)[:, None], [s["node"]], "salinity_max"):
            chans = sorted({names[c] for c in np.flatnonzero(on.any(axis=0))})
            found.append({**{k: s[k] for k in ("port", "joins", "why")}, "node": s["node"], "from": e["from"], "to": e["to"],
                          "steps": e["steps"], "salinity_max": e["salinity_max"], "channels": chans[:20]})
    found.sort(key=lambda x: -x["steps"])
    out["seams"] = found[:MAX_EPISODES]
    out["flagged"] = bool(out["stratified"] or out["seams"])
    return ri, out


def add_to_days(pub: Path, reach: str, days: list[str], ri: np.ndarray, times: np.ndarray,
                *, salinity_f32: bool = False, depth_f32: bool = False) -> None:
    """Ri_E written into each day's quality file as `ri_e` (up to RI_CAP), its records matched by time."""
    import fdmr_py

    t = np.asarray(times, dtype=np.int64)
    for day in days:
        p = Path(pub) / reach / f"{day}.quality.fdf"
        if not p.exists():
            continue
        r, dims, n, layers, steps, t0, step, flds = fdmr_py.read_field_file(str(p))
        flds = [f for f in flds if f[0] != "ri_e"]
        want = t0 + step * np.arange(steps, dtype=np.int64)
        k = np.searchsorted(t, want)
        ok = (k < len(t)) & (t[np.clip(k, 0, len(t) - 1)] == want)
        vals = np.full((steps, n), np.nan)
        vals[ok] = ri[k[ok]]
        vals = np.clip(np.where(np.isinf(vals), RI_CAP, vals), 0.0, RI_CAP)  # past RI_CAP (or past measure): written as RI_CAP
        fdmr_py.write_field_file(str(p), r, dims, n, layers, steps, t0, step,
                                 [(name, unit, not ((salinity_f32 and name == "salinity") or (depth_f32 and name == "depth")), list(v))
                                  for name, unit, v in flds]
                                 + [("ri_e", "1", True, vals.ravel().tolist())])
