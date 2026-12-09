"""Runner integration fusing DEM hypsometry + tide stage with cached surface-water
and thermal-infrared satellite passes (#296).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from fdmr_plugins.mudflat import MudflatExposureTracker, fuse_remote_sensing_exposure

from . import satellite, water_extent


def evaluate_points_exposure(
    lons: np.ndarray,
    lats: np.ndarray,
    z_flat_m: np.ndarray,
    z_water_m: np.ndarray,
    *,
    ecostress_cache: Path | None = None,
    opera_tiles: list[dict] | None = None,
    box: tuple[float, float, float, float] | None = None,
    zone: int | None = None,
    dx_m: float = 30.0,
    is_daytime_sunlit: bool = True,
) -> dict[str, np.ndarray | float]:
    """Evaluate 3-regime mudflat exposure at `(lons, lats)`, fusing any available
    `satellite.water_tiles` thermal pass and `water_extent.mosaics` surface-water mask (#296).
    """
    lons = np.asarray(lons, dtype=float)
    lats = np.asarray(lats, dtype=float)
    skin_temp = None
    adj_water_temp = None

    if ecostress_cache is not None and Path(ecostress_cache).exists():
        tiles = satellite.water_tiles(Path(ecostress_cache))
        if tiles:
            latest = tiles[-1]
            skin_temp = latest.pure(lons, lats)
            deep_submerged = (np.asarray(z_water_m, dtype=float) - np.asarray(z_flat_m, dtype=float)) > 1.0
            valid_deep = deep_submerged & np.isfinite(skin_temp)
            if valid_deep.any():
                adj_water_temp = float(np.nanmedian(skin_temp[valid_deep]))

    radar_mask = None
    if opera_tiles and box is not None and zone is not None:
        mos = water_extent.mosaics(opera_tiles, box, zone, dx_m)
        if mos:
            _, grid = mos[-1]
            from fdmr_geo import utm

            x0, y0, rows, cols = water_extent._grid(box, zone, dx_m)
            e, n = utm(lons, lats, zone)
            cc = np.clip(np.floor((e - x0) / dx_m).astype(int), 0, cols - 1)
            rr = np.clip(np.floor((y0 - n) / dx_m).astype(int), 0, rows - 1)
            raw = grid[rr, cc]
            radar_mask = np.where(raw <= 1, raw.astype(float), np.nan)

    return fuse_remote_sensing_exposure(
        np.asarray(z_water_m, dtype=float),
        np.asarray(z_flat_m, dtype=float),
        radar_wet_mask=radar_mask,
        skin_temp_c=skin_temp,
        adjacent_water_temp_c=adj_water_temp,
        is_daytime_sunlit=is_daytime_sunlit,
    )


__all__ = ["MudflatExposureTracker", "evaluate_points_exposure", "fuse_remote_sensing_exposure"]
