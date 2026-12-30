"""Catalogue only. The orthophotos serve as static pre-flood field geometry."""

from urllib.parse import urlencode
from field_sources import public

QUERY = "https://planetarycomputer.microsoft.com/api/stac/v1/search?"


def request():
    query = QUERY + urlencode(
        dict(
            collections="naip",
            bbox="-121.659,38.664,-121.654,38.675",
            datetime="2018-01-01T00:00:00Z/2022-12-31T23:59:59Z",
            limit=50,
        )
    )
    response, receipt = public(
        query, "aerial-pages.json", 1300000, ("planetarycomputer.microsoft.com",)
    )
    assert not any(item["rel"] == "next" for item in response["links"])
    for item in response["features"]:
        assert (
            item["collection"] == "naip"
            and 2018 <= int(item["properties"]["datetime"][:4]) <= 2022
        )
    return response["features"], receipt


if __name__ == "__main__":
    rows, _ = request()
    for r in rows:
        print(r["id"], r["properties"]["datetime"], r["bbox"])
    if rows:
        print(rows[0]["properties"])
        print(rows[0]["assets"].get("image", {}))
