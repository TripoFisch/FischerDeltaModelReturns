"""The coastal grid shared by the bay preflight and the coast driver.

Both sides of the join must use the same source and spatial window.
Only the coast driver fetches or writes a missing grid.
"""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

from fdmr_plugins.roms import grid


def load(region_dir: Path) -> dict | None:
    """Read the optional coastal configuration from this region."""
    p = region_dir / "coast.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def grid_settings(cfg: dict) -> str:
    """Stable cache key stored alongside grid.npz."""
    return json.dumps({"ofs": cfg["ofs"], "box": cfg["box"]}, sort_keys=True)


def cached_grid(cfg: dict, work: Path) -> grid.Grid | None:
    """Read a grid only when its recorded source and window match this region."""
    path, made_with = work / "grid.npz", work / "grid.settings.json"
    settings = grid_settings(cfg)
    if path.exists() and made_with.exists() and made_with.read_text(encoding="utf-8") == settings:
        return grid.Grid.load(path)
    return None
