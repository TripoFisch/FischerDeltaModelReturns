"""County waterway name linkage and map provenance without additional annotations."""

from urllib.parse import urlencode
from field_sources import public, HERE, sha
from mappedflows import county
from sources216 import BOX
from shapely.geometry import shape
from rasterio.warp import transform_geom
from edge_routes import collect, geom, line

HOSTS = ("services2.arcgis.com",)


def load():
    layer, proof = public(county + "/13?f=json", "county-lines.json", 900000, HOSTS)
    assert layer["name"] == "Waterways Lines"
    request = (
        county
        + "/13/query?"
        + urlencode(
            dict(
                geometry=BOX,
                geometryType="esriGeometryEnvelope",
                inSR=4326,
                spatialRel="esriSpatialRelIntersects",
                outSR=4326,
                returnGeometry="true",
                outFields="Name",
                f="geojson",
            )
        )
    )
    data, more = public(request, "county-names.json", 900000, HOSTS)
    assert not data.get("properties", {}).get("exceededTransferLimit")
    known, _ = collect()
    target = geom(line(), 0.0)
    assert len(data["features"]) == len(known["county-waterway"])
    lines = []
    labels = []
    for r in data["features"]:
        g = shape(transform_geom(4326, 32610, r["geometry"]))
        assert g.geom_type == "LineString" and any(
            g.equals(v) for v in known["county-waterway"]
        )
        lines.append(g)
        labels.append(r["properties"]["Name"])
    candidates = [i for i, v in enumerate(lines) if target.distance(v) <= 10.0]
    assert len(candidates) == 1
    pick = candidates[0]
    meta = dict(
        layer=proof,
        names=more,
        edited=layer["editingInfo"]["dataLastEditDate"],
        anchor=labels[pick],
        n=len(candidates),
        length=lines[pick].length,
        previous=sha(HERE / "controls.json"),
    )
    return lines, labels, pick, meta


if __name__ == "__main__":
    paths, labels, idx, meta = load()
    print("fixed", labels[idx], meta["length"])
    print(sorted({str(k) for k in labels}))
