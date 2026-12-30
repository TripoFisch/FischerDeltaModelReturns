"""Check relative spacing only. Never turn an apparent mapped contact into a pipe."""

from itertools import combinations, permutations
from pathlib import Path
from math import dist
import json, sys
import numpy as np
from pyproj import Geod
from pypdf import PdfReader
import rasterio
from scipy import ndimage
from shapely.geometry import LineString, Point, shape

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "new_hope_outlet_20261230"
sys.path.insert(0, str(OUT))
from address import query, digest, save
from receivers import load
from route import active, key, receiver


def contacts(event, prior, cache):
    # Reconstruct exactly the loose bound of the prior contact test from its
    # frozen files. These exterior points need not even serve the study area.
    lines, q = query(prior, cache)
    polygons, p = load(cache)
    assert q == json.loads((OUT / "source.json").read_bytes())
    assert p == json.loads((OUT / "water.json").read_bytes())
    assert (
        digest(OUT / "contacts.json")
        == "d09d28eab02d53c5d7ad880adce58fff0438487d7f8c8aca2a7dc53ee76b463a"
    )
    water = [
        LineString(r["geom"]["coordinates"])
        for r in lines.values()
        if r["ftype"] != 336 and receiver(r["gnis_name"])
    ]
    possible = [
        shape(g)
        for g in polygons["unnamed"]
        if any(shape(g).intersects(ln) for ln in water)
    ]
    mask = ~ndimage.binary_fill_holes(active)
    ends = {}
    with rasterio.open(event / "terrain.tif") as src:
        for r in lines.values():
            if r["ftype"] != 336:
                continue
            coords = r["geom"]["coordinates"]
            for xy in (coords[0], coords[-1]):
                i, j = src.index(*xy)
                if 0 <= i < src.height and 0 <= j < src.width and mask[i, j]:
                    ends[key(xy)] = Point(xy)
    loose = [(v.x, v.y) for v in ends.values() if any(g.covers(v) for g in possible)]
    assert len(ends) == 803 and len(loose) == 4
    return sorted(loose)


def compare(pix, coords):
    geod = Geod(ellps="WGS84")
    ids = range(4)
    bar = 6000 * 0.3048 / 74
    # Triangle inequality. A radial picking error <=4 px gives <=8 px
    # pairwise error. Relax shared scale in the finite stress test.
    delta = 8.0
    pairs = list(combinations(ids, 2))
    xy = {pair: dist(pix[pair[0]], pix[pair[1]]) for pair in pairs}
    d = {pair: geod.inv(*coords[pair[0]], *coords[pair[1]])[2] for pair in pairs}
    answer = dict(
        scale_m_px=bar,
        contact_pairs_m=sorted(d.values()),
        plate_pairs_m=sorted(px * bar for px in xy.values()),
    )
    for count in (2, 3, 4):
        trials = []
        for marks in combinations(ids, count):
            for points in permutations(ids, count):
                order = dict(zip(marks, points))
                geom = [
                    (xy[a, b], d[tuple(sorted((order[a], order[b])))])
                    for a, b in combinations(marks, 2)
                ]
                raw = max(abs(px * bar - m) for px, m in geom)
                gap = max(
                    max(0.0, (px - delta) * 0.9 * bar - m, m - (px + delta) * 1.1 * bar)
                    for px, m in geom
                )
                lower = max(m / (px + delta) for px, m in geom)
                upper = min(m / (px - delta) for px, m in geom)
                # None of these necessary conditions can prove a match.
                trials.append((raw, gap, lower <= upper, lower / upper))
        answer[str(count)] = dict(
            assignments=len(trials),
            minimum_maximum_gap_m=min(t[0] for t in trials),
            relaxed_minimum_maximum_gap_m=min(t[1] for t in trials),
            relaxed_compatible=sum(t[1] == 0 for t in trials),
            arbitrary_shared_scale_compatible=sum(t[2] for t in trials),
            best_required_scale_ratio=min(t[3] for t in trials),
        )
    assert answer["2"]["arbitrary_shared_scale_compatible"] == 72
    assert answer["4"]["assignments"] == 24
    return answer


def trial(event, prior, cache, docs):
    path = docs / "display.pdf"
    assert (
        digest(path)
        == "2fc71d23fc1be8a099c16b1ffd50821142a32e3bac4255b6eb9bc35494660a01"
    )
    plate = PdfReader(path).pages[101].images[1]
    assert plate.name == "Im16.jpg" and plate.image.size == (630, 408)
    gray = np.asarray(plate.image.convert("L"))
    # Manual windows around discharge leader ends on exhibit 6-3.
    centers = []
    for i, j in ((104, 80), (59, 181), (100, 288), (182, 289)):
        patch = gray[j - 3 : j + 4, i - 3 : i + 4]
        assert patch[3, 3] == np.min(patch) < 15
        centers.append((i, j))
    assert (gray[109, 512:529] < 50).all() and (gray[109, 551:585] < 50).all()
    assert (gray[112, 531:547] < 50).all()
    return compare(centers, contacts(event, prior, cache))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("Give the event, partition, prior outlet and history caches")
    answer = trial(*map(Path, sys.argv[1:]))
    print(answer)
    save(HERE / "spacing.json", answer)
