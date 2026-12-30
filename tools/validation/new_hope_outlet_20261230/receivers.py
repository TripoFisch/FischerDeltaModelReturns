"""Independent receiver footprints for ditch contacts. Never infer flow direction."""

from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json
import sys

from address import HERE, digest, save

URL = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/9/query"


def load(folder, online=False):
    args = dict(
        where="ftype=460",
        outFields="objectid,gnis_name,ftype",
        returnGeometry="true",
        outSR=4326,
        inSR=4326,
        geometry="-121.51,38.19,-121.41,38.27",
        geometryType="esriGeometryEnvelope",
        spatialRel="esriSpatialRelIntersects",
        f="geojson",
        resultRecordCount=1000,
    )
    url = URL + "?" + urlencode(args)
    path = folder / "receiver.geojson"
    if not path.exists():
        if not online:
            raise FileNotFoundError(path)
        with urlopen(
            Request(
                url,
                headers={
                    "User-Agent": "New Hope diagnostics https://tripofisch.com/sturgeon/"
                },
            ),
            timeout=45,
        ) as f:
            raw = f.read(10_000_000)
        assert len(raw) < 10_000_000
        assert "features" in json.loads(raw), json.loads(raw).get("error")
        with path.open("xb") as out:
            out.write(raw)
    report = json.loads(path.read_bytes())
    assert not report.get("exceededTransferLimit") and not report.get(
        "properties", {}
    ).get("exceededTransferLimit")
    assert len(report["features"]) < 1000
    water = {}
    for row in report["features"]:
        attrs = {k.lower(): v for k, v in row["properties"].items()}
        assert attrs["ftype"] == 460
        water.setdefault(attrs["gnis_name"] or "unnamed", []).append(row["geometry"])
    return water, dict(
        url=url, sha256=digest(path), counts={k: len(v) for k, v in water.items()}
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions")
    folder = Path(sys.argv[1]).resolve()
    assert not folder.is_relative_to(HERE.parents[2])
    _, result = load(folder, sys.argv[2:] == ["fetch"])
    save(HERE / "water.json", result)
    print(result["counts"])
