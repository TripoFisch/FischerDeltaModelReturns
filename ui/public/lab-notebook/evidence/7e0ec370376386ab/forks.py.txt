"""Northern flow controls. Use the same terrain, projection and survey rules."""

import json
from pathlib import Path

import numpy as np
import shapely as sh
from atlas import H, Image, ImageDraw, W, label, pane
from survey import HERE, SITES, inspect, ll, sample, sha, shape_at, sources, utm

REGION = Path("src/regions/sf-bay-delta")
UPSTREAM = {
    "SUT": (379, "Sutter Slough", -121.579166666667, 38.329166666667),
    "SSS": (383, "Steamboat Slough", -121.586666666667, 38.2847222222222),
    "GES": (423, "Sacramento below Georgiana", -121.522730919099, 38.2388038518435),
}


def profile():
    db = sources()
    _water, xy, ax, _dem = db
    for code, (ch, title, x, y) in UPSTREAM.items():
        xy[code] = np.array(utm(x, y))
        SITES[code] = (ch, title)
    f = json.loads((REGION / "feather.json").read_bytes())
    main = sh.LineString(np.array(utm(*np.array(f["coords"]).T)).T)
    loc = main.project(sh.Point(xy["GRL"]))
    from shapely.ops import substring

    part = substring(main, loc - 1400, loc + 1400)
    ax[-1] = ({"id": -1, "up": -1, "down": -2, "end_m": part.length}, part)
    SITES["GRL"] = (-1, "Feather at Gridley")
    return db


def deflection(a, b, distance):
    u = np.array(a.coords[-1]) - np.array(
        a.interpolate(max(0.0, a.length - distance)).coords[0]
    )
    v = np.array(b.interpolate(distance).coords[0]) - np.array(b.coords[0])
    return float(np.rad2deg(np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v)))


def run():
    db = profile()
    water, xy, ax, dem = db
    table = {}
    pairs = {"SUT": (418, 419), "SSS": (419, 420), "GES": (422, 366)}
    image = Image.new("RGB", (2 * W + 68, 2 * (H + 62) + 181), "#f9faf8")
    d = ImageDraw.Draw(image)
    label(d, 23, 12, "River forks and flow gauges", 32)
    label(
        d,
        23,
        57,
        "Gold  /  tested reach       Red  /  station listing       Grey  /  other axes       Green  /  mapped water edge        North is up",
        18,
    )
    label(
        d,
        23,
        87,
        "Blue indicates lower terrain, including low land behind levees. At Gridley only, blue marks mapped surface water.",
        18,
    )
    for i, code in enumerate([*UPSTREAM, "GRL"]):
        ch, title = SITES[code]
        _r, l = ax[ch]
        p = sh.Point(xy[code])
        row = {
            "offset": l.distance(p),
            "projected_m": l.project(p),
            "length": l.length,
            "in_mapped_water": bool(sh.contains_xy(water, *ll(*xy[code]))),
            "wet_axis": float(
                np.mean(sh.contains_xy(water, *ll(*np.array(l.coords).T)))
            ),
        }
        if ch != -1:
            a, other = pairs[code]
            turns = {}
            for j in [ch, other]:
                assert ax[a][0]["down"] == ax[j][0]["up"]
                turns[str(j)] = [
                    deflection(ax[a][1], ax[j][1], s) for s in (100, 200, 400)
                ]
            row.update(shape_at(code, db))
            row.update(reach=inspect(db, code), deflection=turns, incoming=a)
            print(code, [(k, np.round(v).tolist()) for k, v in turns.items()])
        else:
            assert not np.isfinite(sample(dem, *xy[code]))
            row["source_sha256"] = sha(REGION / "feather.json")
        table[code] = row
        x = 23 + (W + 22) * (i % 2)
        y = 120 + (H + 62) * (i // 2)
        desc = str(ch) if ch != -1 else "NHDPlus"
        label(d, x, y + 4, f"{title}    {code}   /   {desc}", 21)
        image.paste(pane(code, db), (x, y + 40))
    label(
        d,
        23,
        image.height - 45,
        "DWR DEM 4.3 and DSM2  |  USGS and NHDPlus  |  © OpenStreetMap contributors, Protomaps  |  Sturgeon research",
        17,
    )
    image.save(HERE / "fork-atlas.png")
    (HERE / "forks.json").write_text(
        json.dumps(table, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
