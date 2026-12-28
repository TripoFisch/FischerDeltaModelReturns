"""Render scientific maps from the same coordinate transforms used for the survey."""

import numpy as np
import shapely as sh
from PIL import Image, ImageDraw, ImageFont
from survey import HERE, SITES, ll, sample, sources

W, H = 694, 364
col = "#113441"


def label(draw, x, y, text, size=17, color=col):
    draw.text((x, y), text, fill=color, font=ImageFont.load_default(size=size))


def pane(site, db):
    water, xy, axes, dem = db
    ch, _name = SITES[site]
    _rec, axis = axes[ch]
    p = xy[site]
    lo, hi = np.array(axis.bounds).reshape(2, 2)
    lo, hi = np.minimum(lo, p), np.maximum(hi, p)
    scale = max(*((hi - lo) / [W - 112, H - 98]), 1.9)
    cx, cy = (lo + hi) / 2

    def pixels(a):
        return [
            tuple(t)
            for t in (np.asarray(a) - [cx, cy]) / [scale, -scale] + [W / 2, H / 2]
        ]

    x, y = np.meshgrid(
        cx + (np.arange(W) - W / 2) * scale, cy - (np.arange(H) - H / 2) * scale
    )
    z = sample(dem, x, y)
    wet = sh.contains_xy(water, *ll(x, y))
    # Elevation ramp without coastline clipping. Low fields behind levees
    # can be below zero. The green tint only indicates mapped surface water.
    b = np.clip(np.nan_to_num(z, nan=2), -11, 2)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)
    for i, values in enumerate(
        ([8, 36, 126, 215, 244], [49, 115, 195, 227, 239], [78, 139, 204, 210, 219])
    ):
        rgb[:, :, i] = np.interp(b, [-11, -5, -1, 0.6, 2], values)
    rgb[~np.isfinite(z)] = [208, 208, 208]
    if site == "GRL":
        rgb[~wet] = [244, 239, 219]
        rgb[wet] = [102, 185, 206]
    edge = (wet != np.roll(wet, 1, 0)) | (wet != np.roll(wet, 1, 1))
    rgb[edge] = [9, 96, 68]
    pic = Image.fromarray(rgb)
    d = ImageDraw.Draw(pic)
    for k, (r, line) in axes.items():
        if k == ch or not line.intersects(sh.box(x.min(), y.min(), x.max(), y.max())):
            continue
        d.line(pixels(line.coords), fill="#637486", width=2)
    line = pixels(axis.coords)
    d.line(line, fill="#532807", width=5, joint="curve")
    d.line(line, fill="#ffbd37", width=3, joint="curve")
    for u, v in line:
        d.ellipse((u - 3, v - 3, u + 3, v + 3), fill="#ffbd37", outline="#623b12")
    u, v = pixels([p])[0]
    d.ellipse((u - 8, v - 8, u + 8, v + 8), fill="#c71956", outline="white", width=3)
    m = max(i for i in (50, 100, 200, 500, 1000, 2000) if i / scale < 110)
    d.rectangle((10, H - 42, 40 + m / scale, H - 7), fill="white")
    label(d, 21, H - 42, str(m) + " m", 15)
    d.line((21, H - 17, 21 + m / scale, H - 17), fill=col, width=4)
    return pic


if __name__ == "__main__":
    db = sources()
    sheet = Image.new("RGB", (2 * W + 68, 5 * (H + 64) + 178), "#f9faf8")
    d = ImageDraw.Draw(sheet)
    label(d, 23, 13, "Inside ten Delta reaches", 34)
    label(
        d,
        23,
        60,
        "DWR bed and terrain in metres NAVD88. Darker blue is lower. Low land behind levees can also appear blue. North is up.",
        19,
    )
    label(
        d,
        23,
        89,
        "Gold  /  model trace        Red  /  station listing        Green  /  mapped water edge        Grey lines  /  other reaches",
        18,
    )
    for j, site in enumerate(SITES):
        k, name = SITES[site]
        x = 23 + (W + 22) * (j % 2)
        y = 120 + (H + 64) * (j // 2)
        label(d, x, y + 5, f"{name}     {site}   /   {k}", 22)
        sheet.paste(pane(site, db), (x, y + 40))
    label(
        d,
        23,
        sheet.height - 45,
        "DWR Bay-Delta DEM 4.3, 10 m (2025)  |  DSM2 geometry  |  © OpenStreetMap contributors, Protomaps  |  Sturgeon research",
        17,
    )
    sheet.save(HERE / "channel-atlas.png")
