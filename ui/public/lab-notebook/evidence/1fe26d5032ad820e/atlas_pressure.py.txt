"""Draw the actual solved cells, terrain and hydraulic connectivity. North is up."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
INK = "#113047"
MUTE = "#405972"
BG = "#f5f8f9"
TEAL = "#096c72"
WHITE = "white"
DARK = "#16344a"


def label(draw, x, y, s, size=22, color=INK, anchor="lt"):
    draw.text(
        (x, y), s, fill=color, font=ImageFont.load_default(size=size), anchor=anchor
    )


def colors(z, keys, rgb):
    v = np.array([np.interp(z, keys, channel) for channel in zip(*rgb, strict=True)])
    return np.moveaxis(v, 0, -1).astype(np.uint8)


def pressure(z):
    return colors(
        z,
        [-12, -6, 0, 6, 12],
        [
            (39, 87, 146),
            (104, 172, 208),
            (231, 240, 231),
            (246, 183, 89),
            (208, 80, 48),
        ],
    )


def arrows(draw, x, y, v, scale):
    v = np.array([v[0], -v[1]])
    speed = np.linalg.norm(v)
    if speed < 0.035:
        return
    start = np.array([x, y])
    end = start + scale * v
    unit = v / speed
    side = np.array([-unit[1], unit[0]])
    length = min(7.0, scale * speed * 0.45)
    draw.line([tuple(start), tuple(end)], fill=DARK, width=2)
    head = end - length * unit
    draw.polygon(
        [
            tuple(end),
            tuple(head + 0.6 * length * side),
            tuple(head - 0.6 * length * side),
        ],
        fill=DARK,
    )


def local(site):
    with np.load(HERE / f"{site}-6-plan.npz") as f:
        act = f["active"]
        mask = f["probes"]
        vel = f["u"]
        surface = f["surface"]
        z = 1000 * (surface - surface[mask[0]].mean())
        x = 320 + f["X"][act] * 640 / 768
        y = 320 - f["Y"][act] * 640 / 768
    grid = np.full((*act.shape, 3), [228, 233, 236], np.uint8)
    grid[act] = pressure(z)
    img = Image.fromarray(grid[::-1]).resize((640, 640), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(img)
    rows, cols = np.nonzero(act)
    for k in np.flatnonzero((rows % 6 == 2) & (cols % 6 == 2)):
        arrows(draw, x[k], y[k], vel[:, k], 44)
    for i, name in [(0, "J"), (1, "B")]:
        cx = x[mask[i]].mean()
        cy = y[mask[i]].mean()
        draw.ellipse(
            (cx - 13, cy - 13, cx + 13, cy + 13), fill=INK, outline=WHITE, width=2
        )
        label(draw, cx, cy, name, 16, WHITE, "mm")
    draw.line((19, 596, 102, 596), fill=INK, width=3)
    label(draw, 19, 606, "100 m", 17)
    label(draw, 606, 16, "N", 19)
    draw.line([612, 43, 612, 79], fill=INK, width=2)
    draw.polygon([(612, 38), (605, 53), (619, 53)], fill=INK)
    return img


def sheet():
    table = json.loads((HERE / "planar.json").read_bytes())
    img = Image.new("RGB", (1432, 1090), BG)
    d = ImageDraw.Draw(img)
    label(d, 51, 30, "SACRAMENTO RIVER    /    NOVEMBER 2026 REPLAY", 21, TEAL)
    label(d, 49, 70, "Does the passing current pull water out of the sloughs?", 42)
    label(
        d,
        51,
        131,
        "The maps show the modeled currents with both sloughs flowing. J marks the junction. B is 85 m along the branch.",
        22,
        MUTE,
    )
    for x, s, site in [(50, "Sutter Slough", "SUT"), (742, "Steamboat Slough", "SSS")]:
        qa = table[f"{site}-6-plan"][1]
        label(d, x, 189, s, 30)
        label(
            d,
            x,
            233,
            f"Approach {qa['speed']:.2f} m/s     |     Into the slough {qa['branch']:.0f} m³/s",
            21,
            MUTE,
        )
        img.paste(local(site), (x, 268))
        a, b = [table[f"{site}-6-{k}-cross"][0]["mean_mm"][0] for k in (0, 1)]
        label(
            d,
            x,
            930,
            f"B minus J     {a:+.2f} mm with flow      {b:+.2f} mm with no net draw",
            21,
            TEAL,
        )
    bar = np.tile(np.linspace(-12, 12, 370), (18, 1))
    img.paste(Image.fromarray(pressure(bar)), (51, 989))
    for x, txt in [(51, "-12 mm"), (235, "0"), (421, "+12 mm")]:
        label(d, x, 1016, txt, 16, MUTE, "mt" if x > 51 else "lt")
    arrows(d, 525, 998, [0.5, 0], 44)
    label(d, 558, 988, "0.5 m/s", 19, MUTE)
    label(d, 733, 988, "Water surface relative to J. Colors stop at ±12 mm.", 20)
    label(
        d,
        733,
        1021,
        "6 m cells over the DWR bed. The flow split is prescribed.",
        20,
        MUTE,
    )
    img.save(HERE / "fork-current.png")
    return img


def bed_map(cx, cy, width, height, step, zone):
    from terrain import terrain

    x, y = np.meshgrid(
        cx + step * (np.arange(width) - width / 2),
        cy - step * (np.arange(height) - height / 2),
    )
    z, fine = terrain(x, y, zone)
    rgb = colors(
        np.nan_to_num(z),
        [-7, -1, 0.5, 1.7, 3.5],
        [
            (13, 55, 95),
            (21, 117, 145),
            (99, 181, 179),
            (231, 230, 193),
            (180, 151, 115),
        ],
    )
    rgb[~fine] = [220, 224, 225]
    return Image.fromarray(rgb)


def terrain_sheet():
    from marsh_banks import axes, profiles

    db = axes()
    image = Image.new("RGB", (1440, 1190), BG)
    d = ImageDraw.Draw(image)
    label(d, 42, 31, "DELTA    /    TWO TESTS OF MAPPED WATERWAYS", 20, TEAL)
    label(d, 40, 70, "Where the tide can carry salt", 44)
    label(d, 42, 145, "Holland Cut and junctions", 28)
    label(d, 528, 145, "First and Second Mallard", 28)
    left = bed_map(624920, 4208380, 445, 940, 4.8, 20)
    draw = ImageDraw.Draw(left)

    def xy(x, y):
        return (222.5 + (x - 624920) / 4.8, 470 - (y - 4208380) / 4.8)

    # Sampled trough traces only. The dividing crest is not always dry.
    z = json.loads((HERE / "paths.json").read_bytes())
    for a in (1, 2):
        pts = [xy(624000 + r[a], 4200000 + r[0]) for r in z["anchors"]]
        draw.line(pts, fill="#ffda55", width=3)

    def tag(x, y, txt, w):
        draw.rounded_rectangle((x, y, x + w, y + 32), radius=6, fill=DARK)
        label(draw, x + 9, y + 6, txt, 18, WHITE)

    for j, x, y in [(99, 624676, 4207441), (97, 624716, 4206435)]:
        a, b = xy(x, y)
        draw.ellipse((a - 8, b - 8, a + 8, b + 8), fill=WHITE, outline=DARK, width=2)
        tag(a - 65, b - 16, str(j), 45)
    for x, y, string, w in [
        (21, 43, "117", 50),
        (308, 477, "118", 50),
        (262, 626, "116", 50),
        (100, 737, "115", 50),
        (271, 790, "114", 50),
    ]:
        tag(x, y, string, w)
    draw.line((287, 890, 391, 890), fill=WHITE, width=4)
    tag(308, 894, "500 m", 85)
    image.paste(left, (42, 194))
    label(d, 42, 1150, "Yellow lines follow the two sampled troughs.", 18, MUTE)
    label(
        d,
        528,
        194,
        "The bright areas show ground connected to the channel at each test level.",
        21,
        MUTE,
    )
    # Display the exact one-metre flood masks used in the area tables.
    frames = {}
    mb = json.loads((HERE / "marsh-geometry.json").read_bytes())
    for j in (489, 490):
        assert profiles(j, db, frames) == mb[str(j)]
    w, h = 2800, 1600
    base = bed_map(585400, 4227230, w, h, 1, 19)
    rgb = np.array(base).astype(float) * 0.27 + np.array([219, 224, 224]) * 0.73
    for x, y, core, low, high in frames.values():
        i = (4228030 - y).astype(int)
        k = (x - 584000).astype(int)
        for mask, color in [
            (high, [221, 103, 44]),
            (low, [255, 195, 62]),
            (core, [10, 84, 125]),
        ]:
            rgb[i[mask], k[mask]] = color
    right = Image.fromarray(rgb.astype(np.uint8)).resize(
        (862, 493), Image.Resampling.LANCZOS
    )

    draw = ImageDraw.Draw(right)
    tag(55, 7, "489   First Mallard", 183)
    tag(532, 144, "490   Second Mallard", 195)
    draw.line((24, 442, 178, 442), fill=DARK, width=3)
    label(draw, 24, 455, "500 m", 18)
    image.paste(right, (528, 241))
    for x, c, s in [
        (528, "#0a547d", "Channel core"),
        (743, "#ffc33e", "Flooded by 1.5 m"),
        (1014, "#dd672c", "Additional area by 2.0 m"),
    ]:
        d.rectangle((x, 760, x + 23, 783), fill=c)
        label(d, x + 35, 762, s, 20)
    label(d, 528, 828, "Connected bank area", 26)
    for i, (a, b, c) in enumerate(
        [
            ("Test elevation", "First Mallard", "Second Mallard"),
            ("1.5 m", "11,431 sq m", "26,148 sq m"),
            ("2.0 m", "25,036 sq m", "54,616 sq m"),
        ]
    ):
        for x, txt in [(528, a), (850, b), (1115, c)]:
            label(d, x, 883 + 45 * i, txt, 22, TEAL if not i else INK)
    label(
        d,
        528,
        1039,
        "Test levels share the terrain reference. Local tide offsets remain uncertain.",
        21,
        MUTE,
    )
    label(
        d,
        528,
        1080,
        "North is up. Grey on the left marks missing fine terrain.",
        20,
        MUTE,
    )
    label(
        d,
        528,
        1121,
        "Sources    California DWR 2 m terrain and USGS 1 m Solano County lidar.",
        20,
        MUTE,
    )
    image.save(HERE / "salt-paths.png")
    return image


if __name__ == "__main__":
    sheet()
    terrain_sheet()
