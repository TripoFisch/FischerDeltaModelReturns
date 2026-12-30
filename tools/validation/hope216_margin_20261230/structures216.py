"""Geometric support only. No operations, condition reports or live readings."""

from map216 import county, get, urlencode
from sources216 import BOX, CACHE
from controlsites import service


def requests():
    for name, base, layer, cols in [
        ("station", county, 0, "Type,Name"),
        ("bridge", county, 1, "Name,Bridge_Type"),
        ("crown", county, 34, "Crown_Elevation"),
        ("levee", service("levee"), 7, ""),
        ("embankment", service("levee"), 10, ""),
    ]:
        query = (
            base
            + "/"
            + str(layer)
            + "/query?"
            + urlencode(
                dict(
                    geometry=BOX,
                    geometryType="esriGeometryEnvelope",
                    inSR=4326,
                    spatialRel="esriSpatialRelIntersects",
                    outSR=4326,
                    returnGeometry="true",
                    outFields=cols,
                    f="geojson",
                )
            )
        )
        yield name, query, CACHE / ("network-" + name + ".geojson")


if __name__ == "__main__":
    for name, url, p in requests():
        try:
            response = get(url, p.name)
            features = response["features"]
            assert not response.get("properties", {}).get("exceededTransferLimit")
            print(
                name,
                len(features),
                {f["geometry"]["type"] for f in features},
                features[0]["properties"] if features else None,
            )
        except (OSError, ValueError, AssertionError, KeyError) as e:
            print(name, type(e).__name__)
