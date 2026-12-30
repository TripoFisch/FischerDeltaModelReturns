"""Public Census TIGERweb major-road alignments over the registered study window."""

from urllib.request import Request, urlopen
from urllib.parse import urlencode
import json
import sys
from sources216 import CACHE, read, digest, BOX

BASE = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer"


def obtain(suffix, url):
    p = CACHE / ("tiger-" + suffix + ".json")
    if not p.is_file():
        assert "fetch" in sys.argv and url.startswith(BASE)
        with urlopen(
            Request(url, headers={"User-Agent": "Sturgeon research"}), timeout=20
        ) as f:
            assert f.url == url
            content = f.read(800000)
        assert len(content) < 800000
        data = json.loads(content)
        if data.get("error"):
            raise ValueError(data["error"]["message"])
        assert not data.get("exceededTransferLimit") and not data.get(
            "properties", {}
        ).get("exceededTransferLimit")
        with p.open("xb") as f:
            f.write(content)
    return read(p), dict(url=url, sha256=digest(p))


def listing():
    return obtain("layers", BASE + "?f=json")


if __name__ == "__main__":
    try:
        rows, src = listing()
        print([(r["id"], r["name"]) for r in rows["layers"]])
    except (OSError, ValueError, AssertionError) as exc:
        print(type(exc).__name__, getattr(exc, "code", None))


def features(layer):
    assert layer in (2, 6)
    query = (
        BASE
        + f"/{layer}/query?"
        + urlencode(
            dict(
                geometry=BOX,
                geometryType="esriGeometryEnvelope",
                inSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outSR=32610,
                returnGeometry="true",
                outFields="*",
                f="json",
            )
        )
    )
    data, proof = obtain(str(layer), query)
    assert data["spatialReference"]["wkid"] == 32610
    assert all("paths" in row["geometry"] for row in data["features"])
    return data["features"], dict(proof, rows=len(data["features"]))


if __name__ == "__main__":
    for k in (2, 6):
        try:
            a, b = features(k)
            print(k, len(a), [r["attributes"] for r in a[:3]])
        except (AssertionError, KeyError, OSError, ValueError) as exc:
            print(type(exc).__name__, getattr(exc, "code", None), str(exc)[:95])
