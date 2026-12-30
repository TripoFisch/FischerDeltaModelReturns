"""Screen by date, orbit, dimensions and scene cloud metadata only."""

from collections import Counter
import sys
from datetime import datetime
from urllib.parse import urlsplit
from inputs import catalogue, calibrated, TRAIN, LATER, emit

BANDS = dict(B03=10, B08=10, B11=20, SCL=20)
TILE = "10SFH"
PREFIX = "https://sentinel2l2a01.blob.core.windows.net/sentinel2-l2/10/S/FH/"


def inventory():
    info, proof = calibrated()
    assert info["id"] == "sentinel-2-l2a"
    records = {}
    index = {}
    for year in TRAIN + LATER:
        items, source = catalogue(year)
        discarded = []
        for item in items:
            p = item["properties"]
            assert (
                p["s2:mgrs_tile"] == TILE
                and p["proj:epsg"] == 32610
                and p["sat:relative_orbit"] == 113
            )
            utc = p["datetime"]
            if utc[:10] in records:
                other = records[utc[:10]]
                assert other["properties"]["platform"] == p["platform"]
                key = lambda v: (
                    datetime.fromisoformat(v["properties"]["s2:generation_time"]),
                    v["id"],
                )
                first, last = sorted([item, other], key=key)
                discarded.append(first["id"])
                if first is item:
                    continue
            for band, gsd in BANDS.items():
                a = item["assets"][band]
                assert a["gsd"] == gsd and a["proj:transform"] == [
                    gsd,
                    0.0,
                    600000.0,
                    0.0,
                    -gsd,
                    4300020.0,
                ]
                assert a["href"].startswith(PREFIX) and "?" not in a["href"]
            records[utc[:10]] = item
        index[str(year)] = dict(
            source=source,
            items=len(items),
            discarded=discarded,
            platforms=dict(Counter(v["properties"]["platform"] for v in items)),
            levels=dict(
                Counter(v["properties"]["s2:processing_baseline"] for v in items)
            ),
            cloud_lt40=sum(v["properties"]["eo:cloud_cover"] < 40 for v in items),
        )
    return dict(sorted(records.items())), dict(
        source=proof, years=index, grid=TILE, bands=BANDS
    )


if __name__ == "__main__":
    rows, result = inventory()
    if "fetch" not in sys.argv:
        emit(result, "inventory")
    for year, v in result["years"].items():
        print(year, v["items"], v["levels"], v["cloud_lt40"])
    assets = next(iter(rows.values()))["assets"]
    print(
        {
            k: urlsplit(v["href"]).netloc
            for k, v in assets.items()
            if k.lower().endswith(("metadata", "xml"))
        }
    )
