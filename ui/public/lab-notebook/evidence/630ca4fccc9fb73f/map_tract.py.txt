"""Map the seven pool connections using frozen projected coordinates and terrain."""

import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from rasterio.windows import from_bounds

HERE = Path(__file__).resolve().parent
NODES = (102, 103, 216, 219, 224, 225, 232)
UTM = Transformer.from_crs(4326, 26910, always_xy=True).transform


def verified(name, sha):
    path = Path("input") / name
    with path.open("rb") as fp:
        assert hashlib.file_digest(fp, "sha256").hexdigest() == sha
    return path


def xy(data):
    return np.column_stack(UTM(*np.asarray(data).T))


def build():
    arc = verified(
        "extract.zip",
        "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b",
    )
    mask = verified(
        "pool_water.json",
        "e8bfd0cf42b193a1f410a5d8e17aa2651b46753b30a0e53e0435da86ac384f6e",
    )
    dem = verified(
        "dem.zip", "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
    )
    with zipfile.ZipFile(arc) as z:
        g = json.loads(z.read("geometry.json"))
    nodes = {r["id"]: UTM(r["lon"], r["lat"]) for r in g["nodes"]}
    pool = json.loads(mask.read_bytes())["pools"]["franks_tract"]
    points = xy(pool["points"])
    split = float(np.median(points[:, 0]))
    west = points[:, 0] < split
    with rasterio.open(f"zip://{dem}!dem_delta_10m_20250312.tif") as grid:
        assert grid.crs.to_epsg() == 26910
        left, top = points[:, 0].min() - 1150, points[:, 1].max() + 900
        bounds = [left, top - 8400, left + 8400, top]
        window = from_bounds(*bounds, grid.transform).round_offsets().round_lengths()
        terrain = grid.read(1, window=window, masked=True).filled(np.nan)
        cols, rows = (~grid.window_transform(window)) * tuple(points.T)
        z = terrain[rows.astype(int), cols.astype(int)]
    assert np.isfinite(z).mean() >= 0.95
    sides = [int(nodes[j][0] >= split) for j in NODES]
    out = {
        "nodes": NODES,
        "xy_m": [nodes[j] for j in NODES],
        "east": sides,
        "split_m": split,
        "source": pool["source"],
        "points": len(points),
        "valid": int(np.isfinite(z).sum()),
        "area_m2": pool["area_m2"],
        "west_area_share": float(west.mean()),
    }
    for level in (0, 1):
        v = np.maximum(level - z, 0)
        out[f"west_share_{level}"] = float(np.nansum(v[west]) / np.nansum(v))
    (HERE / "sectors.json").write_text(json.dumps(out, indent=2) + "\n")
    np.savez_compressed(
        HERE / "terrain.npz", z=terrain, bounds=bounds, points=points, elevation=z
    )
    print(out)
    plot(g, terrain, nodes, left, top, points, split)


def plot(g, z, nodes, left, top, points, split):
    def pt(x, y):
        return round((x - left) / 10), round((top - y) / 10) + 65

    canvas = Image.new("RGB", (840, 1000), "#122636")
    a = np.clip((np.nan_to_num(z) + 8) / 11, 0, 1)[..., None]
    tint = [8, 45, 75] + a * np.array([110, 123, 107])
    tint[z > 0.5] = [170, 172, 147]
    tint[z > 1.5] = [221, 214, 181]
    canvas.paste(Image.fromarray(tint.astype("uint8")), (0, 65))
    d = ImageDraw.Draw(canvas)

    def label(x, y, text, s=15):
        d.text(
            (x, y),
            text,
            font=ImageFont.load_default(s),
            fill="white",
            stroke_width=2,
            stroke_fill="#122636",
        )

    for x, y in points:
        i, j = pt(x, y)
        d.rectangle(
            (i - 1, j - 1, i + 1, j + 1), fill="#ffaf86" if x < split else "#98ffe3"
        )
    for r, line in zip(g["elements"], g["lines"], strict=True):
        if len(line) < 2:
            continue
        v = xy(line)
        if np.any(
            (v[:, 0] > left)
            & (v[:, 0] < left + 8400)
            & (v[:, 1] > top - 8400)
            & (v[:, 1] < top)
        ):
            pts = [pt(*t) for t in v]
            d.line(pts, "#fbe686", width=2)
    for n in NODES + (97, 98, 99, 94):
        i, j = pt(*nodes[n])
        if 66 < j < 896:
            d.ellipse(
                (i - 5, j - 5, i + 5, j + 5), fill="white", outline="#122636", width=2
            )
            label(i + 8, j - 10, str(n), 17)
    d.rectangle((0, 0, 840, 64), "#122636")
    label(18, 8, "Franks Tract   /   Where the model exchanges water", 22)
    label(
        18,
        37,
        "West and east storage samples   |   Yellow lines show modeled channels   |   North up",
    )
    label(22, 211, "False River", 17)
    i, j = pt(*nodes[102])
    label(i + 20, j - 259, "Old River", 18)
    label(i - 120, j + 104, "Holland Cut", 17)
    d.line([(25, 867), (125, 867)], "white", width=4)
    label(50, 841, "1 km")
    d.rectangle((0, 905, 840, 999), "#122636")
    label(
        18,
        917,
        "Dark blue marks lower land or riverbed. Elevation alone cannot tell us what is flooded.",
    )
    label(
        18,
        944,
        "Terrain from DWR, March 2025, 10 m NAVD88. Numbered points are model junctions.",
    )
    label(
        18,
        968,
        "Pool sample locations © OpenStreetMap contributors, ODbL. www.openstreetmap.org/copyright",
    )
    canvas.save(HERE / "connections.png")


if __name__ == "__main__":
    build()
