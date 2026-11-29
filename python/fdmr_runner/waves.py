"""The waves' surface Stokes drift for what floats on a mesh reach (issue
#114), published with the reach as `waves.json` (docs/format.md).

Hour by hour: the buoy's measured significant height, mean period and
direction (bay.toml [waves] buoy) while it has them, then the wave forecast
at the nearest grid point (WaveWatch III, [waves] forecast). The surface
Stokes drift of a narrow-banded sea in deep water is

    u_s = 2 w^3 m0 / g = pi^3 Hs^2 / (g T^3)

(Kenyon 1969, ref:kenyon1969: u_s = (2/g) integral of w^3 S(w) dw, the
spectrum S taken at one frequency w = 2 pi / T, its variance m0 = Hs^2 / 16),
toward where the waves go. The forecast gives the peak period, longer than
the mean: there the drift is the smaller, and is said so. It is applied
where the swell is: the mesh's nodes on the sea's side of the mouth
(exchange.toml [mouth]).
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

G = 9.81  # m/s2


def stokes_drift(hs: np.ndarray, period: np.ndarray, from_deg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Surface Stokes drift (m/s, east and north) of waves of significant
    height `hs` (m) and period (s) coming from `from_deg` (degrees true)."""
    hs, period = np.asarray(hs, dtype=float), np.asarray(period, dtype=float)
    s = np.where(period > 0, math.pi**3 * hs**2 / (G * np.maximum(period, 1e-6) ** 3), np.nan)
    to = np.radians(np.asarray(from_deg, dtype=float) + 180.0)
    return s * np.sin(to), s * np.cos(to)


def series(store_path: str, cfg: dict, t0: int, t1: int) -> dict | None:
    """The waves and their drift hourly over [t0, t1): measured, then forecast."""
    from fdmr_adapters.ww3 import SOURCE as WW3
    from fdmr_store import Store

    b, fc = cfg.get("buoy"), cfg.get("forecast")
    hours = np.arange(t0 // 3600 * 3600, t1, 3600)
    hs, per, dr = (np.full(len(hours), np.nan) for _ in range(3))
    src = np.array([""] * len(hours), dtype=object)
    s = Store(store_path)

    def hourly(source, site, p):
        out = {}
        for v in s.values(source, site, p, int(hours[0]) - 3600, int(hours[-1]) + 3600, present=True):
            out[int(round(v.t / 3600)) * 3600] = v.value
        return out

    if b:
        h, pm, d = (hourly(b["source"], b["site"], p) for p in ("wave_height", "wave_period_mean", "wave_direction"))
        for i, t in enumerate(hours.tolist()):
            if t in h and t in pm and t in d:
                hs[i], per[i], dr[i], src[i] = h[t], pm[t], d[t], "buoy"
    if fc:
        site = f"{fc['lat']},{fc['lon']}"
        h, pp, d = (hourly(WW3, site, p) for p in ("wave_height", "wave_period_peak", "wave_direction"))
        last = max((i for i in range(len(hours)) if src[i] == "buoy"), default=-1)
        for i, t in enumerate(hours.tolist()):
            if i > last and t in h and t in pp and t in d:
                hs[i], per[i], dr[i], src[i] = h[t], pp[t], d[t], "forecast"
    s.close()
    if not (src != "").any():
        return None
    su, sv = stokes_drift(hs, per, dr)
    r = lambda a, k=3: [None if not np.isfinite(x) else round(float(x), k) for x in a]  # noqa: E731
    return {"t0": int(hours[0]), "step_s": 3600, "hs_m": r(hs, 2), "period_s": r(per, 1), "from_deg": r(dr, 0),
            "stokes_u": r(su, 4), "stokes_v": r(sv, 4), "source": [str(x) for x in src]}


def mouth_sides(region_dir: Path, lon: np.ndarray, lat: np.ndarray, x: np.ndarray, y: np.ndarray, tri: np.ndarray) -> tuple[str, np.ndarray] | None:
    """The mouth's name and each triangle's side of it (True inside: the
    estuary's), from exchange.toml [mouth], or None without one."""
    from . import exchange

    cfg = exchange.load(region_dir)
    if not cfg or "mouth" not in cfg:
        return None
    m = exchange.Mesh.from_arrays(x, y, lon, lat, tri)
    mo = cfg["mouth"]
    side = exchange.sides(m, m.lonlat_to_xy(*mo["line"][0]), m.lonlat_to_xy(*mo["line"][1]), m.lonlat_to_xy(*mo["inside"]))
    return mo.get("name", "the mouth"), side


def sea_nodes(region_dir: Path, lon: np.ndarray, lat: np.ndarray, x: np.ndarray, y: np.ndarray, tri: np.ndarray) -> list[int]:
    """The nodes on the sea's side of the mouth (exchange.toml [mouth]), where the swell is."""
    from . import exchange

    cfg = exchange.load(region_dir)
    if not cfg or "mouth" not in cfg:
        return []
    m = exchange.Mesh.from_arrays(x, y, lon, lat, tri)
    mo = cfg["mouth"]
    side = exchange.sides(m, m.lonlat_to_xy(*mo["line"][0]), m.lonlat_to_xy(*mo["line"][1]), m.lonlat_to_xy(*mo["inside"]))
    return sorted(set(np.unique(tri[~side]).tolist()))
