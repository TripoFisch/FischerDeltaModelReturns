"""Only public feature geometry relevant to potential water paths and bank controls."""

from urllib.parse import urlencode
from field_sources import public
from fixedline import line
from map216 import county
from sources216 import BOX, CACHE as OLD
from field_sources import read

LAYERS = {23: "pump", 12: "levee", 35: "gate", 13: "waterway", 41: "weir"}


def sites():
    labels = {v["id"]: v["name"] for v in read(OLD / "mapschema-yolo.json")["layers"]}
    assert line().length == 37
    for num, tag in LAYERS.items():
        assert tag in labels[num].lower()
        url = (
            county
            + "/"
            + str(num)
            + "/query?"
            + urlencode(
                dict(
                    geometry=BOX,
                    geometryType="esriGeometryEnvelope",
                    inSR=4326,
                    spatialRel="esriSpatialRelIntersects",
                    outSR=4326,
                    returnGeometry="true",
                    outFields="",
                    f="geojson",
                )
            )
        )
        records, proof = public(
            url, tag + ".geojson", 900000, ("services2.arcgis.com",)
        )
        assert not records.get("properties", {}).get("exceededTransferLimit")
        yield (
            tag,
            records["features"],
            dict(proof, count=len(records["features"]), label=labels[num]),
        )


if __name__ == "__main__":
    for key, rows, r in sites():
        print(key, len(rows), set(t["geometry"]["type"] for t in rows))
