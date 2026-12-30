"""New source receipts for a narrow channel. No changes to earlier archives."""

from datetime import datetime, timedelta
from pathlib import Path
import sys, json
from time import sleep
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "hope216_moderate_20261230"
assert len(sys.argv) >= 5 and __debug__
sys.path.insert(0, str(OLD))
from archives import MARGIN as MARGIN, read as read, digest as digest

PRIVATE = Path(sys.argv[4])
assert PRIVATE.is_dir() and not PRIVATE.resolve().is_relative_to(HERE.parents[2])
assert PRIVATE.resolve() != Path(sys.argv[3]).resolve()
TRAIN = (2017, 2018, 2019)
LATER = (2020, 2021, 2022, 2023)
PC = "https://planetarycomputer.microsoft.com/api/stac/v1/"
S2 = "sentinel-2-l2a"
GAUGE = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"


def emit(value, key):
    p = HERE / (key + ".json")
    body = json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if p.is_file():
        assert p.read_text() == body
    else:
        with p.open("x") as f:
            f.write(body)


def obtain(path, url, limit):
    assert url.startswith((GAUGE, PC))
    if not path.is_file():
        assert "fetch" in sys.argv
        req = Request(
            url, headers={"User-Agent": "Sturgeon educational hydrology study"}
        )
        with urlopen(req, timeout=21) as f:
            assert f.url == url
            raw = f.read(limit)
        assert len(raw) < limit and b"sig=" not in raw.lower()
        obj = json.loads(raw)
        if isinstance(obj, dict):
            assert not obj.get("error")
        with path.open("xb") as stream:
            stream.write(raw)
        sleep(0.85)
    return read(path), dict(url=url, sha256=digest(path))


def calibrated():
    return obtain(PRIVATE / "collection.json", PC + "collections/" + S2, 700000)


def catalogue(y):
    assert y in TRAIN + LATER
    payload = dict(
        collections=S2,
        limit=180,
        intersects=json.dumps(
            dict(type="Point", coordinates=[-121.64409243, 38.67765721])
        ),
        datetime=f"{y}-01-01T08:00:00Z/{y}-05-31T23:59:59Z",
    )
    body, origin = obtain(
        PRIVATE / f"catalog-{y}.json", PC + "search?" + urlencode(payload), 13000000
    )
    assert not any(link["rel"] == "next" for link in body["links"])
    for item in body["features"]:
        t = datetime.fromisoformat(item["properties"]["datetime"])
        assert (
            t.year == y and 1 <= t.month <= 5 and t.tzinfo and item["collection"] == S2
        )
    return sorted(body["features"], key=lambda v: v["id"]), origin


def station(t):
    assert t.year in TRAIN + LATER and 1 <= t.month <= 5
    tomorrow = t + timedelta(days=1)
    assert tomorrow.month <= 5
    day = t.date().isoformat()
    url = GAUGE + urlencode(
        dict(
            Stations="YBY",
            SensorNums="1,20",
            dur_code="E",
            Start=day,
            End=str(tomorrow.date()),
        )
    )
    for p in (
        Path(sys.argv[3]) / name / (day + "-joint.json")
        for name in ("extra", "test", "base")
    ):
        if p.is_file():
            return read(p), dict(url=url, sha256=digest(p), retained=True)
    return obtain(PRIVATE / (day + "-joint.json"), url, 240000)
