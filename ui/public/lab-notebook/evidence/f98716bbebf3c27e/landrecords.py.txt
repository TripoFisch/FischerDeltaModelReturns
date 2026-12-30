"""Read selected scientific fields from DWR service layers, no property attributes."""

from urllib.parse import urlencode
from field_sources import CACHE, public, read
from layers import available
from pyproj import Transformer

HOST = ("utility.arcgis.com",)
COLUMNS = [
    "SYMB_CLASS",
    "CLASS1",
    "CLASS2",
    "SUBCLASS1",
    "IRR_TYP1PA",
    "SPECOND1",
    "MULTIUSE",
]


def source(y, path):
    meta = read(CACHE / f"paddock-{y}-0.json")
    assert (
        meta["geometryType"] == "esriGeometryPolygon"
        and "geojson" in meta["supportedQueryFormats"].lower()
    )
    assert set(COLUMNS) <= {item["name"] for item in meta["fields"]}
    extent = (615800, 4280300, 620000, 4283480)
    bounds = Transformer.from_crs(32610, 4326, always_xy=True).transform_bounds(*extent)
    url = (
        path
        + "/0/query?"
        + urlencode(
            dict(
                geometry=",".join(str(round(v, 7)) for v in bounds),
                geometryType="esriGeometryEnvelope",
                inSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outSR=4326,
                returnGeometry="true",
                outFields=",".join(COLUMNS),
                f="geojson",
            )
        )
    )
    records, receipt = public(url, f"crop-{y}.geojson", 3000000, HOST)
    assert records["type"] == "FeatureCollection" and not records.get(
        "properties", {}
    ).get("exceededTransferLimit")
    assert len(records["features"]) < int(meta["maxRecordCount"])
    return records["features"], receipt


if __name__ == "__main__":
    for year, path in available():
        try:
            rows, info = source(year, path)
            print(
                year, len(rows), info["bytes"], rows[0]["properties"] if rows else None
            )
        except (ValueError, OSError, AssertionError, KeyError) as exc:
            print(year, type(exc).__name__, getattr(exc, "code", None))
            break
