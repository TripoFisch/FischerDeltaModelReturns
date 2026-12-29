"""Read the archived terrain tiles by their original codec and compare to DWR."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

from support_strait import ROOT, dump

sys.path.insert(0, str(ROOT / "tools"))
import seabed

ST = Path(os.environ["ST"])
DWR = Path(os.environ["RESEARCH"]) / "input/dem.zip"
SURVEY = ST / "survey.pmtiles"
GRID = Transformer.from_crs("EPSG:4326", "EPSG:26910", always_xy=True)
GEO = Transformer.from_crs("EPSG:26910", "EPSG:4326", always_xy=True)
SFMSL = 0.969


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def survey():
    ref = ROOT / "tools/validation/scorecard_20261225/second/inputs.json"
    expected = json.loads(ref.read_bytes())["additional"]["checks-data/survey.pmtiles"]
    assert checksum(SURVEY) == expected
    return seabed.Built(SURVEY)


def image(points=None):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.colors import BoundaryNorm

    b = survey()
    x = np.linspace(-122.545, -121.885, 1150)
    y = np.linspace(37.773, 38.197, 955)
    bed = np.array([[SFMSL - b.at(a, c, 14) for a in x] for c in y])
    ticks = [0, 1, 2, 3, 4, 5, 7, 10, 12, 15, 20, 30, 50, 80, 120]
    f, ax = plt.subplots(figsize=(14, 10))
    shown = ax.pcolormesh(
        x, y, bed, cmap="viridis", norm=BoundaryNorm(ticks, 256), rasterized=True
    )
    ax.set_facecolor("#f5f0e9")
    ax.set_xticks(np.arange(-122.5, -121.89, 0.05))
    ax.set_yticks(np.arange(37.8, 38.2, 0.025))
    ax.set_aspect(1.26)
    ax.tick_params(labelsize=9)
    ax.grid(alpha=0.25)
    ax.set_title(
        "San Francisco Bay to Suisun Bay    |    Depth below Golden Gate MSL in metres",
        loc="left",
    )
    f.colorbar(shown, ax=ax, shrink=0.75, ticks=ticks)
    if points is not None:
        for k, v in points.items():
            x0, y0 = GEO.transform(*v.T)
            ax.plot(
                x0,
                y0,
                color="firebrick" if k < 6 else "indianred",
                lw=1.3,
                ls="-" if k < 6 else "--",
            )
            j = len(x0) // 2
            ax.annotate(
                str(k + 1),
                (x0[j], y0[j]),
                xytext=(5, -6),
                textcoords="offset points",
                bbox={"boxstyle": "round", "fc": "white", "ec": "none", "alpha": 0.9},
            )
        ax.text(
            0.99,
            0.012,
            "Depth from the Sturgeon survey atlas  •  NOAA, USGS and DWR  •  Simplified routes for testing",
            transform=ax.transAxes,
            fontsize=9,
            ha="right",
        )
    f.tight_layout()
    f.savefig(ST / "survey.png", dpi=95)


# Chosen on the archived survey. Red line follows the eastern side of
# Angel Island, then through the central strait to the southern ship channel.
LINES = [
    [
        (-122.474, 37.82),
        (-122.455, 37.825),
        (-122.435, 37.829),
        (-122.420, 37.837),
        (-122.410, 37.847),
        (-122.407, 37.857),
        (-122.416, 37.877),
        (-122.423, 37.893),
        (-122.427, 37.915),
    ],
    [
        (-122.427, 37.915),
        (-122.436, 37.937),
        (-122.442, 37.958),
        (-122.436, 37.978),
        (-122.424, 37.996),
        (-122.404, 38.014),
        (-122.376, 38.03),
        (-122.342, 38.046),
        (-122.31, 38.054),
        (-122.275, 38.06),
        (-122.248, 38.066),
    ],
    [
        (-122.248, 38.066),
        (-122.230, 38.061),
        (-122.208, 38.059),
        (-122.188, 38.055),
        (-122.176, 38.046),
    ],
    [
        (-122.176, 38.046),
        (-122.159, 38.031),
        (-122.150, 38.031),
        (-122.14, 38.034),
        (-122.1266, 38.0449),
    ],
    [
        (-122.1266, 38.0449),
        (-122.107, 38.046),
        (-122.085, 38.051),
        (-122.065, 38.058),
        (-122.047, 38.064),
        (-122.0395, 38.064),
    ],
    [
        (-122.0395, 38.064),
        (-122.02, 38.063),
        (-121.998, 38.061),
        (-121.978, 38.059),
        (-121.954, 38.057),
        (-121.935, 38.052),
        (-121.918, 38.047),
    ],
    [
        (-122.1266, 38.0449),
        (-122.114, 38.061),
        (-122.096, 38.079),
        (-122.074, 38.095),
        (-122.06, 38.099),
        (-122.04, 38.10),
        (-122.026, 38.098),
        (-122.009, 38.09),
        (-121.99, 38.083),
        (-121.975, 38.069),
        (-121.96, 38.063),
        (-121.935, 38.052),
        (-121.918, 38.047),
    ],
]


def sample_path(points, step=25.0):
    x, y = np.array(GRID.transform(*np.array(points).T))
    d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    t = np.linspace(0, d[-1], int(np.ceil(d[-1] / step)) + 1)
    return np.column_stack((np.interp(t, d, x), np.interp(t, d, y))), t


def central(mask):
    start = len(mask) // 2
    if not mask[start]:
        return np.zeros_like(mask)
    left = start - np.sum(np.cumprod(mask[:start][::-1]))
    right = start + np.sum(np.cumprod(mask[start:]))
    return (np.arange(len(mask)) >= left) & (np.arange(len(mask)) < right)


def diagnose(bed):
    import rasterio
    import shapely
    from scipy.spatial import cKDTree

    from corridor import BANK
    from shore import PROJ, geodata

    with rasterio.open("zip://" + str(DWR) + "!dem_delta_10m_20250312.tif") as d:
        raster = d.read(1, masked=True).filled(np.nan)
        origin = d.transform
    water, _ = geodata()
    shapely.prepare(water)
    paths = {}
    table = {}
    for k, line in enumerate(LINES):
        xy, t = sample_path(line)
        paths[k] = xy
        p = np.array(GEO.transform(*xy.T))
        depths = SFMSL - np.array([bed.at(x, y, 14) for x, y in p.T])
        valid = np.isfinite(depths) & (depths > 0)
        x, y = PROJ.transform(*p)
        wet = shapely.contains_xy(water, x, y)
        table[k] = {
            "length": float(t[-1]),
            "valid": int(valid.sum()),
            "mapped": int(wet.sum()),
            "n": len(xy),
            "min_depth": float(depths[valid].min()),
            "missing": np.round(p[:, ~valid].T, 6).tolist(),
            "offmap": np.round(p[:, ~wet].T, 6).tolist(),
            "sections": [],
        }
        if k < 6:
            _, _, length, b, low, high, _, _ = BANK[k]
            z = [b, -1.6, -0.4, 1.2]
            width = [0, low, (low + high) * 0.5, high]
            total = np.interp(0, z, width)
            area = np.trapezoid([*width[:3], total], [*z[:3], 0])
            table[k]["schematic"] = {
                "length": length,
                "width": total,
                "area": area,
                "depth": area / total,
            }
    main = cKDTree(np.concatenate([paths[i] for i in (4, 5)]))
    branch = cKDTree(paths[6])
    cross = np.arange(-14000.0, 14001.0, 10.0)
    profiles = {}
    for k, line in enumerate(LINES):
        xy, t = sample_path(line)

        def at(d, t=t, xy=xy):
            return np.array([np.interp(d, t, col) for col in xy.T])

        for j, d in enumerate((np.arange(7) + 0.5) * t[-1] / 7):
            tangent = at(d + 800) - at(d - 800)
            normal = np.array([-tangent[1], tangent[0]]) / np.linalg.norm(tangent)
            pos = at(d) + cross[:, None] * normal
            lon, lat = GEO.transform(*pos.T)
            height = np.array([bed.at(x, y, 14) for x, y in zip(lon, lat)]) - SFMSL
            col, row = (~origin) * tuple(pos.T)
            inside = (
                (col >= 0)
                & (col < raster.shape[1])
                & (row >= 0)
                & (row < raster.shape[0])
            )
            second = np.full_like(height, np.nan)
            second[inside] = (
                raster[row[inside].astype(int), col[inside].astype(int)] - SFMSL
            )
            wet = shapely.contains_xy(water, *PROJ.transform(lon, lat))
            central_wet = central(wet)
            valid = height < 0
            connected = central(valid)
            if k >= 4:
                own = (main.query(pos)[0] <= branch.query(pos)[0]) == (k < 6)
            else:
                own = np.ones(len(height), dtype=bool)
            own = central(own)
            channel = central(connected & own)
            shared = np.isfinite(second) & connected
            error = second[shared] - height[shared]

            def geom(mask, height=height):
                h = -height[mask]
                if not len(h):
                    return {"width": 0, "area": 0, "depth": None, "deep": None}
                return {
                    "width": 10 * len(h),
                    "area": 10 * h.sum(),
                    "depth": h.mean(),
                    "deep": h.max(),
                    "edge": bool(mask[0] or mask[-1]),
                }

            r = {
                "along": d,
                "lon": lon[len(lon) // 2],
                "lat": lat[len(lat) // 2],
                "depth_center": -height[len(height) // 2]
                if valid[len(height) // 2]
                else None,
                "connected": geom(connected),
                "split": geom(channel),
                "all_wet": geom(valid),
                "mapped_width": 10 * central_wet.sum(),
                "mapped_depth_absent": int((central_wet & ~np.isfinite(height)).sum()),
                "dwr_pair": int(shared.sum()),
                "dwr_median_error": float(np.median(error)) if len(error) else None,
                "dwr_median_absolute_error": float(np.median(abs(error)))
                if len(error)
                else None,
            }
            table[k]["sections"].append(r)
            profiles[f"profile_{k}_{j}"] = np.column_stack(
                [height, second, connected, channel, wet]
            )
        print(
            k,
            round(t[-1]),
            table[k]["valid"],
            table[k]["mapped"],
            table[k]["n"],
            [
                (
                    u["connected"]["width"],
                    u["split"]["width"],
                    round(u["connected"]["depth"] or 0, 1),
                )
                for u in table[k]["sections"]
            ],
            flush=True,
        )
    np.savez_compressed("transects.npz", cross_m=cross, **profiles)
    dump(
        "sections",
        {
            "atlas_sha256": checksum(SURVEY),
            "dwr_sha256": checksum(DWR),
            "equivalent_msl_navd88": SFMSL,
            "coordinates": LINES,
            "profiles": table,
        },
    )
    return paths


if __name__ == "__main__":
    b = survey()
    paths = diagnose(b)
    image(paths)
