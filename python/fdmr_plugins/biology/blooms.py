"""Cyanobacteria / phytoplankton bloom niche gate evaluation inside the biology
side-car (issues #28, #276).

Applies a region's published-evidence temperature and salinity thresholds
(`regions/<id>/blooms.toml`, every number with its source) to each listed
reach's daily mean fields via `fdmr_py.biology_bloom_classes`.
"""

from __future__ import annotations

import tomllib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None

from .fields import daily, element_places


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "blooms.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def classes(t: np.ndarray, s: np.ndarray, gate: float, strong: float, salinity_below: float) -> np.ndarray:
    """Each element's class: 0 unlikely, 1 possible, 2 likely; -1 where unknown."""
    ta, sa = np.broadcast_arrays(np.asarray(t, dtype=float), np.asarray(s, dtype=float))
    if _native is not None and hasattr(_native, "biology_bloom_classes"):
        flat = _native.biology_bloom_classes(
            ta.ravel().tolist(),
            sa.ravel().tolist(),
            float(gate),
            float(strong),
            float(salinity_below),
        )
        return np.asarray(flat, dtype=int).reshape(ta.shape)
    out = np.full(ta.shape, -1, dtype=int)
    fin = np.isfinite(ta) & np.isfinite(sa)
    out[fin] = 0
    pos = fin & (sa < float(salinity_below)) & (ta >= float(gate))
    out[pos] = 1
    out[pos & (ta >= float(strong))] = 2
    return out


def forecast(region_dir: Path, cdir: Path, index: dict) -> dict | None:
    cfg = load(region_dir)
    if not cfg:
        return None
    now = datetime.strptime(index["now"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    reaches = {r["id"] for r in index["reaches"]}
    days = sorted({d for r in index["reaches"] for d in r.get("time", {}).get("days", []) if d >= now.strftime("%Y-%m-%d")})
    gate, strong = cfg["temperature_c"]
    out: dict = {"generated_for_cycle": index["cycle"], "now": index["now"], "days": [], "rules": cfg}
    for day in days:
        entry: dict = {"date": day, "reaches": {}, "counts": {}, "warmest": []}
        warm = []
        for reach in cfg["reaches"]:
            if reach not in reaches:
                continue
            t, s = daily(cdir, reach, day, "temperature"), daily(cdir, reach, day, "salinity")
            if t is None or s is None:
                continue
            c = classes(t, s, gate, strong, cfg["salinity_below_psu"])
            entry["reaches"][reach] = [int(v) for v in c]
            entry["counts"][reach] = {"unlikely": int((c == 0).sum()), "possible": int((c == 1).sum()), "likely": int((c == 2).sum())}
            pl = element_places(cdir, reach)
            for i in np.flatnonzero(c > 0):
                warm.append({"reach": reach, "element": int(i), "class": int(c[i]), "temperature": round(float(t[i]), 1),
                             "salinity": round(float(s[i]), 2), **({"lon": pl[i][0], "lat": pl[i][1]} if pl and i < len(pl) else {})})
        entry["warmest"] = sorted(warm, key=lambda w: -w["temperature"])[:10]
        out["days"].append(entry)
    return out
