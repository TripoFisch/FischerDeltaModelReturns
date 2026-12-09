"""Shared slow-clock daily field and element-position readers for the biology
side-car (`fdmr_plugins.biology`, issues #19, #28, #276)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None


def daily(cdir: Path, reach: str, day: str, field: str, quality: bool = True) -> np.ndarray | None:
    """The day's mean of one field, per element, or None if the cycle has none."""
    f = cdir / reach / f"{day}.{'quality.' if quality else ''}fdf"
    if not f.exists():
        if (cdir / reach / f"{day}.json").exists():
            raw = json.loads((cdir / reach / f"{day}.json").read_text(encoding="utf-8"))
            if field in raw:
                return np.asarray(raw[field], dtype=float)
        return None
    if _native is None:
        raise RuntimeError("reading binary .fdf field files requires compiled fdmr_py")
    _, _, n, _, steps, _, _, flds = _native.read_field_file(str(f))
    for name, _, vals in flds:
        if name == field:
            a = np.asarray(vals, dtype=float).reshape(steps, n)
            with np.errstate(invalid="ignore"):
                return np.nanmean(a, axis=0) if np.isfinite(a).any() else None
    return None


def element_places(cdir: Path, reach: str) -> list[tuple[float, float]] | None:
    """A point for each element, to name where it is: a channel's middle vertex, a node."""
    g = cdir / "geometry" / f"{reach}.json"
    if not g.exists():
        return None
    d = json.loads(g.read_text(encoding="utf-8"))
    if "lon" in d and "lat" in d:
        return list(zip(d["lon"], d["lat"]))
    if "lines" in d and d.get("network"):
        return [tuple(line[len(line) // 2]) for line in d["lines"]]
    return None
