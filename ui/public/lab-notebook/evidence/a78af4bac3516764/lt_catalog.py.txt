"""Bounded historical catalogue access and immutable unsigned evidence."""

import json
import os
import sys
import time
from datetime import UTC, date, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ["SCR"])
PLANS = {
    "channel-plan.md": "2edac4d6156f8bd4ce5e388423252998acaaca5cd32dd0b944a902a8d35cdebf",
    "gradient-plan.md": "e62544aac10ddd2c5faacc7c8c4273ed2c738cd250ee5dccf51523f912369df8",
    "inventory-plan.md": "a8815d581704edebfdf9b02073e9edf115d1150464ee33c224648b8611f344c5",
    "uncertainty-plan.md": "c7cf2a65f5ba0ebc77d0000f1dfb275687c46ab863bc900e279de8aef02caeab",
    "warning-plan.md": "d39f4a1181a8014b460fb2bf45ca292f11c1dd802905f136f173dc395f7488b0",
    "water-plan.md": "d49170fbc672f469e0986bd6df4deebd179490c82abf24685fb676195a854294",
}
YEARS = (2021, 2022, 2023, 2024, 2026)
BOX = (-121.72, 39.44, -121.60, 39.55)
URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search?"
COLLECTION = "landsat-c2-l2"
LIMIT = 4_000_000
REF = (-121.63611, 39.45639)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def call(y):
    assert y in YEARS
    return URL + urlencode(
        {
            "collections": COLLECTION,
            "bbox": ",".join(map(str, BOX)),
            "datetime": f"{y}-05-15T00:00:00Z/{y}-07-28T23:59:59Z",
            "limit": 100,
        }
    )


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, obj):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(obj, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def check(k):
    d = read(k)
    assert d["host_plans"] == PLANS and d["urls"] == {str(y): call(y) for y in YEARS}
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name
    for name, h in d["inputs"].items():
        key, f = name.split("/")
        assert Path(f).name == f and digest(Path(os.environ[key]) / f) == h


def seal(k, dependencies=None, inputs=None):
    assert not (HERE / (k + ".json")).exists()
    if k == "pre":
        assert not any(CACHE.iterdir())
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    archive = {
        "SCR/" + p.name: digest(p) for p in sorted(CACHE.iterdir()) if p.is_file()
    }
    save(
        k,
        {
            "host_plans": PLANS,
            "urls": {str(y): call(y) for y in YEARS},
            "files": files,
            "inputs": archive | (inputs or {}),
            "dependencies": dependencies or {},
        },
    )


def items(y):
    key = f"list-{y}"
    p = CACHE / (key + ".bin")
    ledger = CACHE / (key + ".receipt")
    rec = json.loads(ledger.read_bytes())
    assert rec["url"] == call(y) and rec["sha256"] == digest(p)
    if rec["status"] != 200 or not p.stat().st_size:
        return rec, []
    d = json.loads(p.read_bytes())
    assert d["type"] == "FeatureCollection"
    assert not any(link["rel"] == "next" for link in d["links"])
    features = d["features"]
    assert len(features) < 100
    for item in features:
        assert item["collection"] == COLLECTION
        t = datetime.fromisoformat(item["properties"]["datetime"])
        assert t.year == y and 0 <= (t.date() - date(y, 5, 15)).days < 75
    return rec, features


def fetch(y):
    check("pre")
    assert y in YEARS
    assert datetime.now(UTC).date() == date(2026, 12, 29)
    key = f"list-{y}"
    p = CACHE / (key + ".bin")
    ledger = CACHE / (key + ".receipt")
    assert not p.exists() and not ledger.exists()
    for r in CACHE.glob("list-*.receipt"):
        assert json.loads(r.read_bytes())["status"] == 200
    raw = b""
    record = {"url": call(y), "utc": datetime.now(UTC).isoformat(), "status": 0}
    try:
        with requests.get(
            call(y),
            headers={"User-Agent": "Sturgeon/2.1.3 thermal imagery study"},
            stream=True,
            allow_redirects=False,
            timeout=(10, 35),
        ) as r:
            record.update(status=r.status_code)
            if r.status_code == 200:
                data = r.raw.read(LIMIT + 1, decode_content=True)
                if len(data) > LIMIT:
                    record["issue"] = "above size cap"
                elif b"sig=" in data.lower() or b"sig%3d" in data.lower():
                    record["issue"] = "unexpected signed assets"
                else:
                    raw = data
    except (requests.RequestException, OSError) as exc:
        record["issue"] = type(exc).__name__
    p.write_bytes(raw)
    record.update(bytes=len(raw), sha256=digest(p))
    ledger.write_text(json.dumps(record, indent=1) + "\n")
    print(y, record["status"], record["bytes"], flush=True)
    if record["status"] != 200 or not raw:
        raise RuntimeError("Stop catalog request")
    _, rows = items(y)
    print(len(rows), "catalog results", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        seal("pre")
    elif sys.argv[1:] == ["first"]:
        fetch(YEARS[0])
    elif sys.argv[1:] == ["later"]:
        assert items(YEARS[0])[0]["status"] == 200
        for year in YEARS[1:]:
            time.sleep(2)
            fetch(year)
    elif sys.argv[1:] == ["check"]:
        check("pre")
    else:
        raise RuntimeError("pre, first, later or check")
