"""Scene selection before any surface-temperature pixel is opened."""

import re
import sys
from collections import Counter
from datetime import date, datetime
from itertools import pairwise
from urllib.parse import urlsplit

from lt_catalog import BOX, YEARS, check, items, save, seal

ASSETS = {"qa_pixel": "QA_PIXEL", "lwir11": "ST_B10", "qa": "ST_QA"}
HOST = "landsateuwest.blob.core.windows.net"


def inside(coords, x, y):
    # STAC image footprints for this box have one exterior ring.
    ok = False
    for (x1, y1), (x2, y2) in pairwise(coords):
        if (y1 > y) != (y2 > y) and x < x1 + (x2 - x1) * (y - y1) / (y2 - y1):
            ok = not ok
    return ok


def classify(item):
    p = item["properties"]
    v = item["id"]
    if not re.fullmatch(r"LC0[89]_L2SP_\d{6}_\d{8}_02_T1", v):
        return "sensor or processing"
    assert (
        p["landsat:collection_category"] == "T1" and p["landsat:correction"] == "L2SP"
    )
    if p["view:sun_elevation"] <= 0 or not 0 <= p["eo:cloud_cover"] <= 100:
        return "cloud or night"
    geo = item["geometry"]
    if geo["type"] != "Polygon" or len(geo["coordinates"]) != 1:
        return "ambiguous geometry"
    if not all(
        inside(geo["coordinates"][0], x, y) for x in BOX[::2] for y in BOX[1::2]
    ):
        return "outline"
    if not ASSETS.keys() <= item["assets"].keys():
        return "missing band"
    if p["proj:epsg"] != 32610:
        return "projection"
    return "supported"


def selection(item):
    p = item["properties"]
    bands = {}
    identifiers = set()
    for name, tag in ASSETS.items():
        a = item["assets"][name]
        u = urlsplit(a["href"])
        assert (
            u.scheme == "https" and u.netloc == HOST and not u.query and not u.fragment
        )
        assert u.path.startswith("/landsat-c2/level-2/standard/oli-tirs/")
        assert ".." not in u.path and u.path.endswith("_" + tag + ".TIF")
        stem = u.path.split("/")[-2]
        assert u.path.split("/")[-1] == stem + "_" + tag + ".TIF"
        assert re.fullmatch(r"LC0[89]_L2SP_\d{6}_\d{8}_\d{8}_02_T1", stem)
        assert re.sub(r"_(\d{8})_02_T1$", "_02_T1", stem) == item["id"]
        identifiers.add(stem)
        b = a["raster:bands"][0]
        bands[name] = {"path": u.path, "scale": b}
    assert len(identifiers) == 1
    stem = identifiers.pop()
    assert bands["lwir11"]["scale"]["scale"] == 0.00341802
    assert bands["lwir11"]["scale"]["offset"] == 149
    assert bands["qa"]["scale"]["scale"] == 0.01
    return {
        "id": item["id"],
        "product": stem,
        "processed": stem.split("_")[4],
        "stamp": p["datetime"],
        "created": p.get("created"),
        "cloud": p["eo:cloud_cover"],
        "epsg": p["proj:epsg"],
        "shape": p["proj:shape"],
        "transform": p["proj:transform"],
        "doi": p.get("sci:doi"),
        "bands": bands,
    }


def main():
    check("pre")
    report = {}
    selected = {}
    for y in YEARS:
        receipt, rows = items(y)
        why = Counter(classify(r) for r in rows)
        choices = [r for r in rows if classify(r) == "supported"]
        records = {}

        def offset(r, y=y):
            return (
                datetime.fromisoformat(r["properties"]["datetime"]).date()
                - date(y, 5, 15)
            ).days

        for i in range(3):
            eligible = [r for r in choices if offset(r) // 25 == i]
            key = f"{y}-{i}"

            def rank(r, offset=offset):
                return (
                    r["properties"]["eo:cloud_cover"],
                    abs(offset(r) % 25 - 12),
                    r["id"],
                )

            records[key] = [
                {"id": r["id"], "rank": rank(r)[:2]} for r in sorted(eligible, key=rank)
            ]
            if eligible:
                selected[key] = selection(min(eligible, key=rank))
        report[str(y)] = {
            "receipt": receipt,
            "classification": dict(why),
            "periods": records,
        }
        print(y, dict(why))
    save("catalog", report)
    save("scenes", selected)
    print("Selected", [(k, v["id"]) for k, v in selected.items()])


if __name__ == "__main__":
    if sys.argv[1:] == ["select"]:
        main()
    elif sys.argv[1:] == ["seal"]:
        seal("chosen")
    else:
        raise RuntimeError("select or seal")
