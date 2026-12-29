"""Join RWS survey tiles on their encoded RD New grid. No elevation imputation."""

import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from pyproj import Transformer
from scipy import ndimage as ndi
from zeenetwork import component

from harness import DUTCH, SITES, save
from metadata import BASE_DIR
from raster import parse

PROJ = Transformer.from_crs(4326, 28992, always_xy=True)
REV = Transformer.from_crs(28992, 4326, always_xy=True)
SOURCE = "_20190101_osch19biTT20.asc"
X0 = 30000
Y0 = 375000
STEP = 20


def load(name):
    return json.loads(Path(name + ".json").read_bytes())


def positions():
    obj = json.loads((DUTCH / "replay-inputs.json").read_bytes())["measurements"]["pia"]
    return {
        site: PROJ.transform(row["positions"]["Lon"], row["positions"]["Lat"])
        for site, row in obj.items()
    }


def axes():
    return np.arange(X0 + 10, 80000, 20), np.arange(Y0 + 10, 412500, 20)


def locate(x, y):
    return int((y - Y0) // STEP), int((x - X0) // STEP)


def bed():
    x, y = axes()
    image = np.full((len(y), len(x)), np.nan)
    receipts = {}
    for name, t in load("elevations").items():
        xx, yy, z = parse(t)
        info = load("tile-times")[name]
        assert SOURCE in info["labels"]
        if "ids" in t:
            xs, ys, identity = parse(t["ids"], ids=True)
            assert np.array_equal(xx, xs) and np.array_equal(yy, ys)
            assert np.isfinite(identity[np.isfinite(z)]).all()
            meta = (BASE_DIR / f"index-{name}.das").read_text()
            [entries] = re.findall('String flag_meanings "([^"]+)"', meta)
            names = entries.split()
            assert 'String definition "zero based index of source file"' in meta
            index = names.index(SOURCE)
            observed = {names[int(i)] for i in np.unique(identity[np.isfinite(z)])}
            assert observed == set(info["labels"]), (name, observed, info["labels"])
            z[identity != index] = np.nan
        else:
            assert info["labels"] == [SOURCE]
        row, col = locate(xx[0], yy[0])
        assert np.array_equal(x[col : col + len(xx)], xx)
        assert np.array_equal(y[row : row + len(yy)], yy)
        slot = image[row : row + len(yy), col : col + len(xx)]
        assert not np.isfinite(slot).any()
        slot[:, :] = z
        receipts[name] = {
            "nominal_year": 2019,
            "min_m": np.nanmin(z),
            "max_m": np.nanmax(z),
            "finite": int(np.isfinite(z).sum()),
            "wet": int((z < 0).sum()),
        }
    return image, receipts


def component_wet(z, level=0):
    labels, count = ndi.label(z < level)
    pixel = np.bincount(labels.ravel())[1:]
    i = pixel.argmax() + 1
    assert count >= 1
    return labels == i


def regions(z):
    result = {}
    for h in [-2.0, -1.5, -1.0, 0.0, 1.0, 1.5, 2.0]:
        wet = component_wet(z, h)
        result[str(h)] = {
            "area_m2": int(wet.sum()) * 400,
            "stored_m3": 400 * np.sum(h - z[wet]),
            "detached_m2": int(((z < h) & ~wet).sum()) * 400,
            "boundary_pixels": {
                "north": int(wet[-1, :].sum()),
                "south": int(wet[0, :].sum()),
                "east": int(wet[:, -1].sum()),
                "west": int(wet[:, 0].sum()),
            },
        }
    return result


def path_coordinates(c):
    xy = np.array(c["coords"])
    return np.column_stack(PROJ.transform(xy[:, 0], xy[:, 1]))


def channel(z, c, wet):
    xy = path_coordinates(c)
    a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]

    # Use the nominal stationing along the current centerline, interpolated
    # by fraction. Intersect a 1000 m tangent at each actual section.
    def at(d):
        return np.array([np.interp(d, a, v) for v in xy.T])

    results = []
    half = {
        "os-roompot-zierikzee": 3200,
        "os-zierikzee-stavenisse": 2800,
        "os-stavenisse-marollegat": 2600,
    }[c["id"]]
    for s in c["sections"]:
        d = a[-1] * s["at_m"] / c["length_m"]
        center = at(d)
        delta = at(d + 500) - at(d - 500)
        normal = np.array([-delta[1], delta[0]]) / np.linalg.norm(delta)
        offset = np.arange(-half + 10, half, 20)
        profile = center + offset[:, None] * normal
        jj, ii = np.floor((profile - [X0, Y0]) / 20).astype(int).T
        valid = (ii >= 0) & (jj >= 0) & (ii < z.shape[0]) & (jj < z.shape[1])
        values = np.full(len(ii), np.nan)
        values[valid] = z[ii[valid], jj[valid]]
        ok = valid.copy()
        ok[valid] = wet[ii[valid], jj[valid]]
        mask = ok & (values < 0.0)
        labels, count = ndi.label(mask)
        # Consecutive submerged segments separated by a dry or unobserved pixel.
        slots = [
            {
                "first_offset_m": offset[labels == k][0],
                "last_offset_m": offset[labels == k][-1],
                "deepest_m": -values[labels == k].min(),
                "wet_m2": -values[labels == k].sum() * 20,
            }
            for k in range(1, count + 1)
        ]
        val = z[locate(*center)]
        results.append(
            {
                "distance_m": s["at_m"],
                "x_m": center[0],
                "y_m": center[1],
                "on_axis_bed_m": float(val) if np.isfinite(val) else None,
                "original_width_m": s["bank_to_bank_m"],
                "original_unsurveyed": ("from_m" in s),
                "capped_both_sides": bool(mask[0] and mask[-1]),
                "capped_one_side": bool(mask[0] or mask[-1]),
                "half_width_m": half,
                "finite_samples": int(np.isfinite(values).sum()),
                "wet_width_m": int(mask.sum()) * 20,
                "wet_area_m2": -values[mask].sum() * 20,
                "submerged_segments": slots,
            }
        )
    return results


def preview(z, b):
    breaks = [-80, -35, -25, -15, -10, -5, -2, 0, 2, 12]
    colors = [
        "#072a4b",
        "#0d4068",
        "#12618d",
        "#2382a6",
        "#43aac6",
        "#80c7d8",
        "#bbe2da",
        "#f0dea7",
        "#a9b17c",
    ]
    palette = ListedColormap(colors)
    norm = BoundaryNorm(breaks, ncolors=len(colors))
    x, y = axes()
    fig, ax = plt.subplots(figsize=(11.7, 7.4))
    ax.set_facecolor("#eeede9")
    image = ax.imshow(
        z,
        extent=[x[0] - 10, x[-1] + 10, y[0] - 10, y[-1] + 10],
        origin="lower",
        norm=norm,
        cmap=palette,
        interpolation="nearest",
    )
    for c in b["channels"]:
        if c["id"].startswith("os-"):
            points = path_coordinates(c)
            ax.plot(points[:, 0], points[:, 1], color="#e93b4d", lw=1.8, zorder=4)
    notes = ["Exterior", "Roompot inside", "Stavenisse", "Marollegat"]
    offsets = [(-8, 23), (-8, -22), (8, 14), (-60, 13)]
    for key, label, (dx, dy) in zip(SITES, notes, offsets, strict=True):
        point = positions()[key]
        ax.plot(*point, marker="o", markersize=6, mec="#142c43", mfc="white", zorder=5)
        ax.annotate(
            label,
            point,
            xytext=(dx, dy),
            textcoords="offset points",
            color="#142c43",
            bbox={"fc": "#ffffff", "ec": "none", "alpha": 0.93, "pad": 2},
            arrowprops={"arrowstyle": "-", "color": "#344964", "lw": 0.75},
        )
    ax.set(
        xlim=(34000, 76900),
        ylim=(381500, 413200),
        xlabel="RD New easting (m)",
        ylabel="RD New northing (m)",
    )
    ax.set_title(
        "Eastern Scheldt  |  Rijkswaterstaat 2019 bed and current model axis",
        loc="left",
        fontweight="bold",
        pad=13,
    )
    key = fig.colorbar(
        image,
        ax=ax,
        shrink=0.72,
        extend="neither",
        ticks=[-35, -25, -15, -10, -5, -2, 0, 2],
    )
    key.set_label("Surveyed bed elevation (m)")
    fig.text(
        0.08,
        0.015,
        "Red shows the existing hydraulic axis. Grey indicates no included survey. RWS Vaklodingen, osch19biTT20, via Deltares. Research only.",
        fontsize=9,
    )
    fig.tight_layout(rect=(0.02, 0.045, 1.0, 1.0))
    fig.savefig("terrain.png", dpi=145)
    plt.close(fig)


def main():
    z, receipt = bed()
    stats = regions(z)
    _cfg, b = component(300)
    common = component_wet(z)
    sites = {
        s: {"x": u, "y": v, "on_connected_water": bool(common[locate(u, v)])}
        for s, (u, v) in positions().items()
    }
    crossings = {
        c["id"]: channel(z, c, common)
        for c in b["channels"]
        if c["id"].startswith("os-")
    }
    save(
        "terrain",
        {"tiles": receipt, "surfaces": stats, "sites": sites, "axis": crossings},
    )
    print("Area and volume at nominal zero", stats["0.0"])
    for k, profiles in crossings.items():
        print(
            k,
            [
                (
                    p["wet_width_m"],
                    round(p["wet_area_m2"]),
                    len(p["submerged_segments"]),
                )
                for p in profiles
            ],
        )
    preview(z, b)


if __name__ == "__main__":
    main()
