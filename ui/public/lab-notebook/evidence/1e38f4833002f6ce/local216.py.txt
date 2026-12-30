"""Local and rail crossings. No choice of geometry by measured height."""

from urllib.parse import urlencode
from tiger216 import BASE, BOX, obtain


def read_layer(layer):
    assert layer in (8, 9)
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
    for k in (8, 9):
        try:
            a, b = read_layer(k)
            print(k, len(a), [r["attributes"] for r in a[:2]])
            print(list(set(row["attributes"].get("NAME") for row in a))[:32])
        except (AssertionError, KeyError, OSError, ValueError) as exc:
            print(type(exc).__name__, getattr(exc, "code", None), str(exc)[:95])
