"""Overlay the actual branch topology on DWR elevations in projected metres."""

import hashlib
import json
import os
import zipfile
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from rasterio.windows import from_bounds
from shapely.geometry import LineString, Point

HERE = Path(__file__).resolve().parent
BASE = Path(os.environ["RESEARCH"]) / "input"
M = Transformer.from_crs(4326, 26910, always_xy=True).transform


def plot():
    for name, digest in [
        (
            "extract.zip",
            "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b",
        ),
        ("dem.zip", "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"),
    ]:
        assert hashlib.sha256((BASE / name).read_bytes()).hexdigest() == digest
    with zipfile.ZipFile(BASE / "extract.zip") as z:
        g = json.loads(z.read("geometry.json"))
    nodes = {p["id"]: M(p["lon"], p["lat"]) for p in g["nodes"]}
    geo = {}
    fig = Image.new("RGB", (1440, 765), "#132e40")
    for col, (title, lon, lat, ch, scale) in enumerate(
        [
            ("Dutch Slough", -121.671, 38.013, 274, 14),
            ("Emmaton", -121.738924, 38.084272, 495, 10),
        ]
    ):
        x, y = M(lon, lat)
        left, top = x - scale * 350, y + scale * 300
        with rasterio.open(f"zip://{BASE / 'dem.zip'}!dem_delta_10m_20250312.tif") as f:
            win = from_bounds(
                left, top - 600 * scale, left + 700 * scale, top, f.transform
            )
            z = f.read(1, window=win, out_shape=(600, 700), masked=True).filled(np.nan)
        b = np.clip((np.nan_to_num(z) + 10) / 12, 0, 1)[..., None]
        c = [8, 37, 76] + b * np.array([112, 136, 105])
        c[z > 0.6] = [178, 182, 145]
        c[z > 1.6] = [223, 214, 183]
        img = Image.fromarray(c.astype("uint8"))
        draw = ImageDraw.Draw(img)

        def pt(a, b, left=left, top=top, scale=scale):
            return (round((a - left) / scale), round((top - b) / scale))

        def label(i, j, s, n=17, draw=draw):
            draw.text(
                (i, j),
                s,
                font=ImageFont.load_default(n),
                fill="white",
                stroke_width=2,
                stroke_fill="#0a2134",
            )

        marks = {}
        for e, line in zip(g["elements"], g["lines"], strict=True):
            if len(line) < 2:
                continue
            xy = list(zip(*M(*np.array(line).T)))
            l = LineString(xy)
            if l.distance(Point(x, y)) > scale * 500:
                continue
            tag = e["id"]
            draw.line(
                [pt(*a) for a in xy],
                "#ffa448" if tag == ch else "#ffe786",
                width=4 if tag == ch else 2,
            )
            if l.length > 580:
                p = l.interpolate(0.5, normalized=True)
                marks[tag] = pt(p.x, p.y)
            if tag == ch:
                if Point(xy[-1]).distance(Point(nodes[e["up"]])) < Point(
                    xy[0]
                ).distance(Point(nodes[e["up"]])):
                    l = LineString(xy[::-1])
                point = Point(x, y)
                geo[str(ch)] = {
                    "gauge": [lon, lat],
                    "up": e["up"],
                    "down": e["down"],
                    "axis_length": l.length,
                    "from_up": l.project(point),
                    "distance": l.distance(point),
                }

        for tag, (i, j) in marks.items():
            if (
                tag != ch
                and 4 < i < 648
                and 8 < j < 562
                and abs(i - 350) + abs(j - 300) > 39
            ):
                label(i - 8, j - 22, str(tag))
        draw.ellipse((343, 293, 357, 307), fill="#ef325a", outline="white", width=2)
        label(364, 287, "Gauge", 18)
        draw.line((23, 556, 23 + round(1000 / scale), 556), fill="white", width=4)
        label(23, 564, "1 km", 16)
        fig.paste(img, (10 + 720 * col, 63))
        ImageDraw.Draw(fig).text(
            (17 + 720 * col, 18), title, font=ImageFont.load_default(27), fill="white"
        )
    d = ImageDraw.Draw(fig)
    d.text(
        (18, 678),
        "Yellow lines show model channels. Orange marks the sampled reach. Red marks the mapped sensor. North is up.",
        font=ImageFont.load_default(20),
        fill="white",
    )
    d.text(
        (18, 714),
        "DWR Delta elevation grid, March 2025, 10 m NAVD88. Darker blue means lower elevation. Land below sea level may be dry.",
        font=ImageFont.load_default(18),
        fill="white",
    )
    fig.save(HERE / "channels.png")
    (HERE / "locations.json").write_text(json.dumps(geo, indent=2) + "\n")
    print(geo)


if __name__ == "__main__":
    plot()
