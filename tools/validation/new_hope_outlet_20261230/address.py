"""Extend exactly the frozen USGS line records with direction and name."""

from collections import Counter
from pathlib import Path
from hashlib import sha256
from urllib.request import Request, urlopen
from urllib.parse import parse_qs, urlparse
import json
import sys
import time

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "new_hope_partition_20261230"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, result):
    serialized = (
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
    if path.is_file():
        assert path.read_bytes() == serialized, path.name
    else:
        with path.open("xb") as stream:
            stream.write(serialized)


def rows(path):
    response = json.loads(path.read_bytes())
    assert response["type"] == "FeatureCollection" and not response.get(
        "exceededTransferLimit"
    )
    assert not response.get("properties", {}).get("exceededTransferLimit")
    output = {}
    for feature in response["features"]:
        row = {k.lower(): v for k, v in feature["properties"].items()}
        index = int(row["objectid"])
        assert index == feature["id"] and index not in output
        output[index] = dict(geom=feature["geometry"], **row)
    return output


def query(earlier, folder, online=False):
    receipt = PRIOR / "lines-source.json"
    scope = json.loads(receipt.read_bytes())
    catalog = earlier / "line-ids.json"
    assert digest(catalog) == scope["id_query"]["sha256"]
    identifiers = json.loads(catalog.read_bytes())["objectIds"]
    records = {}
    pages = []
    for i, page in enumerate(scope["pages"]):
        frozen = earlier / f"line-page-{i * 500:05d}.geojson"
        assert digest(frozen) == page["sha256"]
        expected = rows(frozen)
        url = page["source"].replace(
            "objectid&returnGeometry", "objectid%2Cflowdir%2Cgnis_name&returnGeometry"
        )
        assert parse_qs(urlparse(url).query)["outFields"] == [
            "ftype,fcode,objectid,flowdir,gnis_name"
        ]
        path = folder / f"page{i}.geojson"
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
                timeout=35,
            ) as f:
                raw = f.read(3_000_000)
            assert len(raw) < 3_000_000
            assert "features" in json.loads(raw)
            with path.open("xb") as sink:
                sink.write(raw)
            time.sleep(0.4)
        current = rows(path)
        assert current.keys() == expected.keys() and not records.keys() & current.keys()
        for key, row in current.items():
            assert all(row[k] == v for k, v in expected[key].items()), key
            assert "gnis_name" in row and "flowdir" in row
        records.update(current)
        pages.append(dict(source=url, sha256=digest(path), count=len(current)))
    assert sorted(identifiers) == sorted(records)
    report = dict(
        prior=digest(receipt),
        count=len(records),
        pages=pages,
        directions=dict(
            Counter(str(f["flowdir"]) for f in records.values() if f["ftype"] == 336)
        ),
        receiving_lines=dict(
            Counter(
                f["gnis_name"]
                for f in records.values()
                if f["ftype"] != 336 and f["gnis_name"]
            )
        ),
    )
    return records, report


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use ordinary Python with assertions")
    before, folder = map(Path, sys.argv[1:3])
    assert not folder.resolve().is_relative_to(HERE.parents[2])
    records, report = query(before, folder, sys.argv[3:] == ["fetch"])
    save(HERE / "source.json", report)
    print(report["count"], report["directions"], report["receiving_lines"])
    print(Counter((r["ftype"], r["geom"]["type"]) for r in records.values()))
