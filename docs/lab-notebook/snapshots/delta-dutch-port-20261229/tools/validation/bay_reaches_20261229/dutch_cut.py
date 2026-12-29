"""Identify support and potential leaks in a bounded flood fill from Dutch Slough."""

import numpy as np
from scipy.ndimage import label, binary_closing, generate_binary_structure
import shapely as sh
from dutch_storage import geometry, save, SEEDS
from sherman import SCR
from PIL import Image, ImageDraw, ImageFont
from matplotlib.font_manager import findfont

ANCHORS = {
    "section": (768, 173),
    "western_river": (541, 87),
    "west_ditch": (472, 121),
    "west_interior": (343, 324),
    "deep_mouth": (633, 222),
    "borrow_west": (562, 244),
    "borrow_arm": (697, 343),
    "marsh_creek": (711, 372),
    "gilbert_fork": (848, 173),
    "gilbert_entry": (1010, 431),
    "gilbert_interior": (897, 542),
    "road_control": (727, 389),
    "dry_field_control": (1172, 352),
}


def run():
    lines, tr, both, dem, widths, at, poly = geometry()
    # Include water all the way to the main channel, no artificial mask
    # at the edges of the areas used for surface-area integration.
    west, north = (~tr) * at(0, 0)
    east, south = (~tr) * at(1210, 912)
    sl = np.s_[int(north) - 7 : int(south) + 5, int(west) - 5 : int(east) + 8]
    row, col = np.indices(dem.shape)
    x, y = tr * (col[sl] + 0.5, row[sl] + 0.5)
    z = dem[sl]
    valid = np.isfinite(z) & (z > -30)
    wet = {k: v[sl] for k, v in both.items()}
    use = np.ones_like(z, dtype=bool)
    for k, p in lines.items():
        use &= ~sh.contains_xy(p[1].buffer(widths[k] / 2 + 10), x, y)
    bins = {name: sh.contains_xy(p, x, y) & use for name, p in poly.items()}
    centers = {}
    cross = {}
    for key, p in ANCHORS.items():
        e, n = at(*p)
        dist = np.hypot(x - e, y - n)
        r, c = np.unravel_index(np.argmin(dist), dist.shape)
        centers[key] = int(r), int(c)
        below = z[dist <= 25]
        cross[key] = dict(
            pixel=p,
            index=centers[key],
            e=e,
            n=n,
            bed_m=float(z[r, c]) if np.isfinite(z[r, c]) else None,
            local_m=float(np.nanmin(below)) if np.isfinite(below).any() else None,
            optical_m={name: float(dist[m].min()) for name, m in wet.items()},
        )
    rc = centers["section"]
    series = {}

    def mapfill(key, binary, axes, stage=None):
        components, num = label(binary, generate_binary_structure(2, axes))
        y = components[rc]
        flood = (components == y) & (y > 0)
        r = {"reference": int(y > 0), "occupied": int(flood.sum())}
        for name, b in bins.items():
            mask = b & flood
            r[name] = dict(area_m2=int(mask.sum()) * 100)
            if stage is not None:
                r[name]["volume_m3"] = float(np.maximum(0, stage - z[mask]).sum() * 100)
        r["access"] = [
            name
            for name, (u, v) in centers.items()
            if flood[max(0, u - 2) : u + 3, max(0, v - 2) : v + 3].any()
        ]
        series[key] = r
        return flood

    for n, wetmask in wet.items():
        mapfill(n, wetmask, 1)
        mapfill(n + "-diagonal", wetmask, 2)
        mapfill(n + "-bridge", binary_closing(wetmask), 1)
    for stage in np.arange(-1.0, 3.05, 0.1):
        for axes in (1, 2):
            mapfill(f"stage{stage:.1f}x{axes}", valid & (z <= stage), axes, stage)
    save("dutch-access.json", dict(marks=cross, fill=series))
    for k in (
        "positive",
        "water",
        "positive-diagonal",
        "positive-bridge",
        "water-bridge",
        "stage0.5x1",
        "stage1.0x1",
        "stage1.5x1",
        "stage2.0x1",
    ):
        a = series[k]
        print(k, a["reference"], [a[b]["area_m2"] for b in bins], ",".join(a["access"]))
    # Pixel classes for human review. Azure is open on both optical dates,
    # ice has positive optical support at >1.5 m bed height, rose is low
    # terrain without persistent optical water.
    image = np.full((*z.shape, 3), [53, 57, 65], dtype=np.uint8)
    image[z < 1.5] = [129, 92, 101]
    image[z < 0.0] = [189, 109, 91]
    image[wet["positive"]] = [15, 173, 203]
    image[wet["positive"] & (z > 1.5)] = [226, 251, 255]
    k = 4
    pic = Image.fromarray(image).resize(
        (k * z.shape[1], k * z.shape[0]), Image.Resampling.NEAREST
    )
    art = ImageDraw.Draw(pic)
    font = ImageFont.truetype(findfont("DejaVu Sans"), 17)
    for key, (r, c) in centers.items():
        col, row = (c + 0.5) * k, (r + 0.5) * k
        art.ellipse((col - 6, row - 6, col + 6, row + 6), outline="#ffeeaa", width=2)
        art.text(
            (col, row - 9),
            key,
            anchor="ms",
            font=font,
            fill="#ffffff",
            stroke_fill="black",
            stroke_width=2,
        )
    pic.save(SCR / "marsh-classes.png")


if __name__ == "__main__":
    run()
