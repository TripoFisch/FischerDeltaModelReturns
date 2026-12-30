"""Collection-level evidence before any independent sensor fitting."""

from urllib.parse import urlencode, urlsplit
from collections import Counter
import json
from sources216 import CACHE, STAC, YEARS, fetch, digest


def source(year):
    assert year in YEARS
    query = STAC + urlencode(
        dict(
            collections="sentinel-1-rtc",
            limit=160,
            intersects=json.dumps(
                dict(type="Point", coordinates=[-121.644339, 38.677487])
            ),
            datetime=f"{year}-01-01T08:00:00Z/{year}-05-31T23:59:59Z",
        )
    )
    file = CACHE / f"radar-{year}.json"
    data = fetch(query, file, 8_000_000)
    assert not any(a["rel"] == "next" for a in data["links"])
    items = []
    for v in data["features"]:
        p = v["properties"]
        assert (
            v["collection"] == "sentinel-1-rtc"
            and f"{year}-01" <= p["datetime"][:7] <= f"{year}-05"
        )
        if set(["vv", "vh"]).issubset(v["assets"]):
            items.append(v)
    return sorted(items, key=lambda v: v["properties"]["datetime"]), dict(
        url=query, sha256=digest(file), n=len(data["features"])
    )


if __name__ == "__main__":
    for year in YEARS:
        try:
            items, src = source(year)
            print(
                year,
                src["n"],
                len(items),
                Counter(
                    (
                        r["properties"]["sat:orbit_state"],
                        r["properties"]["sat:relative_orbit"],
                    )
                    for r in items
                ),
            )
            if items and year == YEARS[0]:
                print(items[0]["properties"])
                print(
                    items[0]["assets"]["vv"].keys(),
                    urlsplit(items[0]["assets"]["vv"]["href"]).netloc,
                )
        except (ValueError, OSError, AssertionError, KeyError) as e:
            print(year, type(e).__name__, getattr(e, "code", None))
