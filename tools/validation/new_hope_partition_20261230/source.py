"""Fetch only the registered recent USGS lines near New Hope. Public source."""

from pathlib import Path
import sys
import json
from collections import Counter
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from hashlib import sha256

HERE = Path(__file__).resolve().parent
URL = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query"
BOX = "-121.51,38.19,-121.41,38.27"
# USGS flowlines. Retain classes separately even for the broader sensitivity.
TYPES = [336, 460, 558]


def read(folder, name, url, live):
    file = folder / name
    if not file.exists():
        if not live:
            raise FileNotFoundError(file)
        with urlopen(
            Request(
                url,
                headers={
                    "User-Agent": "Sturgeon New Hope local research https://tripofisch.com/sturgeon/"
                },
            ),
            timeout=35,
        ) as stream:
            data = stream.read(8_000_000)
        assert len(data) < 8_000_000
        obj = json.loads(data)
        assert "features" in obj or "objectIds" in obj, obj.get("error")
        with file.open("xb") as out:
            out.write(data)
    raw = file.read_bytes()
    source = json.loads(raw)
    receipt = dict(source=url, sha256=sha256(raw).hexdigest(), bytes=len(raw))
    truncated = source.get("exceededTransferLimit") or source.get("properties", {}).get(
        "exceededTransferLimit", False
    )
    assert not truncated or name == "new-hope-lines.geojson"
    return source, receipt


def obtain(folder, live=False):
    attrs = dict(
        where="ftype IN (336,460,558)",
        outFields="ftype,fcode",
        returnGeometry="true",
        outSR=4326,
        inSR=4326,
        geometry=BOX,
        geometryType="esriGeometryEnvelope",
        spatialRel="esriSpatialRelIntersects",
        f="geojson",
        resultRecordCount=1000,
    )
    first, failed = read(
        folder, "new-hope-lines.geojson", URL + "?" + urlencode(attrs), live
    )
    failed["discarded_rows"] = len(first["features"])
    failed["truncated"] = bool(first.get("exceededTransferLimit"))
    only = {
        k: v
        for k, v in attrs.items()
        if k not in ("f", "outFields", "returnGeometry", "resultRecordCount")
    }
    only.update(f="json", returnIdsOnly="true")
    ids, record = read(folder, "line-ids.json", URL + "?" + urlencode(only), live)
    field = ids["objectIdFieldName"].lower()
    assert field.isidentifier()
    keys = sorted(ids["objectIds"])
    assert len(keys) == len(set(keys)) and 0 < len(keys) <= 10000
    pages = []
    features = []
    for offset in range(0, len(keys), 500):
        subset = keys[offset : offset + 500]
        query = attrs.copy()
        query["where"] += f" AND {field} >= {subset[0]} AND {field} <= {subset[-1]}"
        query["outFields"] += "," + field
        obj, meta = read(
            folder,
            f"line-page-{offset:05d}.geojson",
            URL + "?" + urlencode(query),
            live,
        )
        assert obj["type"] == "FeatureCollection"
        got = []
        for row in obj["features"]:
            p = {k.lower(): v for k, v in row["properties"].items()}
            got.append(int(p[field]) if field in p else int(row["id"]))
        assert sorted(got) == subset
        features.extend(obj["features"])
        pages.append(dict(meta, rows=len(got)))
    numbers = Counter()
    for row in features:
        feature = {
            k.lower(): int(v)
            for k, v in row["properties"].items()
            if k.lower() in ("ftype", "fcode")
        }
        assert feature["ftype"] in TYPES
        assert feature["fcode"] // 100 == feature["ftype"]
        assert row["geometry"]["type"] in ("LineString", "MultiLineString")
        numbers[feature["fcode"]] += 1
    return features, dict(
        rejected=failed,
        id_query=record,
        pages=pages,
        feature_count=sum(numbers.values()),
        codes=dict(sorted(numbers.items())),
    )


if __name__ == "__main__":
    target = Path(sys.argv[1]).resolve()
    assert not target.is_relative_to(HERE.parents[2])
    _, result = obtain(target, live=True)
    path = HERE / "lines-source.json"
    body = (json.dumps(result, indent=2) + "\n").encode()
    if path.is_file():
        assert path.read_bytes() == body
    else:
        with path.open("xb") as out:
            out.write(body)
    print(result)
