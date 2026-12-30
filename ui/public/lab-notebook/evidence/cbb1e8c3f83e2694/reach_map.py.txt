"""Render actual public shoreline and registered centerlines, north up."""

import json
import sys
from pathlib import Path

import shapely as sh
from chainage import UTM, points
from clock_routes import VAL, digest
from shapely.geometry import shape


def draw(file):
    r = json.loads(Path(__file__).with_name("positions.json").read_bytes())
    p = VAL.parents[1] / "regions/sf-bay-delta/display_water.json"
    assert digest(p) == r["inputs"][p.name]
    wet = sh.transform(
        shape(json.loads(p.read_bytes())["geojson"]["features"][0]["geometry"]),
        UTM,
        interleaved=False,
    )
    axes, _ = points(file)

    def station(k):
        a = r["stations"][k]["metadata"]
        return UTM(a["longitude"], a["latitude"])

    x, y = station("SSI")
    rect = sh.box(x - 800, y - 650, x + 4800, y + 2750)
    parts = sh.get_parts(wet)
    polygon = sh.union_all(parts[sh.intersects(parts, rect)]).intersection(rect)

    def pt(u, v):
        return (160 + (u - x) / 5, 550 - (v - y) / 5)

    def path(s):
        return "M" + " L".join("{:.2f} {:.2f}".format(*pt(*p)) for p in s.coords)

    print(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 800" role="img" aria-labelledby="title desc">'
    )
    print(
        '<title id="title">Sherman Island and Emmaton</title><desc id="desc">Map showing a broad mapped waterway, two parallel channel axes and the bank location of Emmaton.</desc>'
    )
    print('<rect width="1120" height="800" fill="#f0ede1"/>')
    for part in sh.get_parts(polygon):
        if part.geom_type != "Polygon":
            continue
        d = " ".join(path(line) + " Z" for line in (part.exterior, *part.interiors))
        print(f'<path d="{d}" fill-rule="evenodd" fill="#acdbe4" stroke="#548794"/>')
    for ch in (433, 434, 494, 495):
        for a in sh.get_parts(axes[ch].intersection(rect)):
            print(
                f'<path d="{path(a)}" fill="none" stroke="#0a5364" stroke-width="3" stroke-dasharray="10 6"/>'
            )
    print('<g font-family="sans-serif" fill="#142d33" font-size="19">')
    for key, px, py in [("SSI", 187, 611), ("EMM", 592, 389)]:
        u, v = pt(*station(key))
        a = r["stations"][key]
        q, w = pt(
            *axes[a["channel"]]
            .interpolate(a["registered_fraction"], normalized=True)
            .coords[0]
        )
        print(
            f'<path d="M{u} {v} L{q} {w}" stroke="#af3828" stroke-width="2"/><rect x="{q - 6}" y="{w - 6}" width="12" height="12" fill="#0a5364"/>'
        )
        print(
            f'<circle cx="{u}" cy="{v}" r="9" fill="#bc3c26" stroke="white" stroke-width="2"/>'
        )
        name = "Sherman Island" if key == "SSI" else "Emmaton"
        print(
            f'<text x="{px}" y="{py}" font-weight="bold" stroke="white" stroke-width="5" paint-order="stroke">{name} ({key})</text>'
        )
    for ch, u, v in [
        (433, 677, 129),
        (434, 349, 335),
        (495, 694, 297),
        (494, 965, 296),
    ]:
        print(
            f'<text x="{u}" y="{v}" stroke="white" stroke-width="5" paint-order="stroke">{ch}</text>'
        )
    q, w = pt(*axes[434].coords[0])
    print(
        f'<circle cx="{q}" cy="{w}" r="6" fill="#0a5364"/><text x="{q - 144}" y="{w - 17}" stroke="white" stroke-width="5" paint-order="stroke">Junction 353</text>'
    )
    print(
        '<rect x="18" y="18" width="486" height="90" fill="#fff"/><text x="38" y="54" font-size="26" font-weight="bold">Where the salt gauges sit</text><text x="38" y="85">Sacramento River · North is up</text>'
    )
    print(
        '<rect x="0" y="680" width="1120" height="120" fill="white"/><circle cx="38" cy="719" r="8" fill="#bc3c26"/><text x="57" y="726">CDEC station</text><rect x="240" y="711" width="14" height="14" fill="#0a5364"/><text x="267" y="726">Model sample</text><path d="M460 718 h60" stroke="#0a5364" stroke-width="3" stroke-dasharray="10 6"/><text x="536" y="726">Channel axis</text><path d="M870 707 v10 h200 v-10" fill="none" stroke="#142d33" stroke-width="3"/><text x="962" y="744">1 km</text>'
    )
    print(
        '<text x="30" y="775" font-size="18">The blue area is mapped water. A station coordinate can differ from its underwater intake.</text></g></svg>'
    )


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
