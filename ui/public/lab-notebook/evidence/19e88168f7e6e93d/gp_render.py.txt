"""Internal georeferenced transfer review. Do not publish source imagery."""

from __future__ import annotations

import base64
import io
import sys

from ax_sources import grid_xy
from PIL import Image, ImageDraw

from gp_panel import image
from gp_sources import station
from gp_target import at, track


def plot(site, year):
    from gp_lock import complete

    complete()
    a, t = image(site, year)
    size = 560
    pic = Image.fromarray(a[:3].transpose(1, 2, 0)).resize(
        (size, size), Image.Resampling.BILINEAR
    )
    pen = ImageDraw.Draw(pic)

    def loc(p):
        u, v = (~t) * tuple(p)
        return size * u / a.shape[2], size * v / a.shape[1]

    def dot(p, r, color):
        x, y = loc(p)
        pen.ellipse((x - r, y - r, x + r, y + r), outline=color, width=2)

    lines = track(site)[1]
    for name, color in (("prior", (255, 70, 120)), ("center", (0, 255, 225))):
        pen.line([loc(x) for x in lines[name]], fill=color, width=1)
    row = station(site)
    dot(at(site, "prior", row["registered_m"]), 7, (255, 70, 120))
    dot(grid_xy(row["field"]), 5, (255, 245, 30))
    pen.line(
        [(10, size - 12), (10 + 100 * size / (t.a * a.shape[2]), size - 12)],
        fill="white",
        width=4,
    )
    buf = io.BytesIO()
    pic.save(buf, format="JPEG", quality=83)
    print("!" + base64.b64encode(buf.getvalue()).decode("ascii") + "!")


if __name__ == "__main__":
    plot(sys.argv[1], int(sys.argv[2]))
