"""Internal geospatial inspection plots. Do not add image files to the notebook."""

from __future__ import annotations

import base64
import io
import sys

import numpy as np
from PIL import Image, ImageDraw

from im_geometry import length, line, register
from im_lock import selected
from im_masks import CASES, image_for
from im_sources import MAP, SITE, point


def plot(site, y, layer="map", side=560):
    selected()
    assert site in SITE and y in (2020, 2022)
    a, t = image_for(site, y)
    assert layer in ("map", "rgb", "nir")
    px = a[[3, 0, 1]] if layer == "nir" else a[:3]
    im = Image.fromarray(px.transpose(1, 2, 0)).resize(
        (side, side), Image.Resampling.BILINEAR
    )
    if layer == "map":

        def coord(pt):
            u, v = (~t) * MAP.transform(*pt)
            return side * u / a.shape[2], side * v / a.shape[1]

        def dot(o, d, color):
            x, y = o
            pen.ellipse([x - d, y - d, x + d, y + d], outline=color, width=2)

        pen = ImageDraw.Draw(im)
        done = set()
        for key, case in CASES.items():
            if site != case:
                continue
            s = register(key)
            if s:
                k, m = s
                if k not in done:
                    seq = np.arange(0.0, length(k), 15.0)
                    pts = [coord(line(k).point_at(q)) for q in seq]
                    pen.line(pts, fill=(20, 245, 250), width=1)
                    done.add(k)
                dot(coord(line(k).point_at(m)), 6, (255, 60, 140))
            dot(coord(point(key)), 4, (255, 235, 10))
        if site == "newman":
            pen.line(
                [coord(p) for p in line("merced").coords[-130:]],
                fill=(150, 245, 170),
                width=1,
            )
        bar = side * 100.0 / (a.shape[2] * t.a)
        pen.line(
            [(10, side - 12), (10 + bar, side - 12)], fill=(255, 255, 255), width=4
        )
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=83)
    print("!" + base64.b64encode(buf.getvalue()).decode("ascii") + "!")


if __name__ == "__main__":
    plot(sys.argv[1], int(sys.argv[2]), sys.argv[3])
