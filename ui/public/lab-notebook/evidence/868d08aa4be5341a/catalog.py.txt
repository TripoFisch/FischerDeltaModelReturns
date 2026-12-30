"""Resolve 1985–86 scene identifiers. Store no temporary signing tokens."""

from pathlib import Path
import json
import sys
import hashlib
from urllib.request import Request, urlopen
from urllib.parse import urlencode

root = Path(sys.argv[1])
SEARCH = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
params = dict(
    collections="landsat-c2-l2",
    intersects=json.dumps(dict(type="Point", coordinates=[-121.48, 38.23])),
    datetime="1985-12-01T00:00:00Z/1986-05-31T23:59:59Z",
    limit=100,
)
autumn = len(sys.argv) > 2 and sys.argv[2] == "autumn"
if autumn:
    params.update(datetime="1985-09-01T00:00:00Z/1985-11-30T23:59:59Z")
url = SEARCH + "?" + urlencode(params)
cache = root / ("autumn.json" if autumn else "catalog.json")
if not cache.is_file():
    with urlopen(
        Request(url, headers={"User-Agent": "Sturgeon-local-research"}), timeout=35
    ) as stream:
        raw = stream.read(12_000_000)
        assert len(raw) < 12_000_000
        assert b"sig=" not in raw
        cache.write_bytes(raw)
raw = cache.read_bytes()
response = json.loads(raw)
scenes = response["features"]
assert not any(link["rel"] == "next" for link in response["links"])
if __name__ == "__main__":
    print(url, hashlib.sha256(raw).hexdigest(), len(scenes))
    for item in scenes:
        print(
            item["id"],
            item["properties"]["datetime"],
            item["properties"].get("eo:cloud_cover"),
        )
    if scenes:
        print(list(scenes[0]["assets"]))
        print(scenes[0]["assets"]["qa_pixel"]["href"])
