"""Optional historical daily records. Share the same anonymous 35-call ceiling."""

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
AF = Path(os.environ["AFRAW"])
VX = Path(os.environ["VXRAW"])
PLANS = {
    "flow-plan.md": "2ba92e71443c38822584d1ef9ddb9cbfeada29bf50dbf5d6ddfbf7c18089b95a",
    "inventory-plan.md": "9c35e300340865a6bcaa74d9f7930f0f40ce420b9163ed411638ec762f90cbeb",
    "range-plan.md": "cc5d5c308b05676e55a5a74bd55a964d1b7cf04a15b904c125d37425d39c2c77",
}
WINDOW = ("1987-01-01", "1989-12-31")
SLOT = ("2026-12-29T11:30:00+00:00", "2026-12-29T12:15:00+00:00")
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?"
STATION = "USGS-11406920"
PARAMS = ("00010", "00060")
CAP = 4_000_000


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def url(k):
    assert k in PARAMS
    return API + urlencode(
        {
            "monitoring_location_id": STATION,
            "parameter_code": k,
            "time": "/".join(WINDOW),
            "limit": 5000,
            "f": "json",
        }
    )


def save(name, data):
    p = HERE / (name + ".json")
    raw = (
        json.dumps(data, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert p.read_text() == raw, name
    else:
        p.write_text(raw)


def read(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def check():
    d = read("pre")
    for name, h in d["files"].items():
        assert digest(HERE / name) == h
    assert d["host_plans"] == PLANS
    assert d["urls"] == {k: url(k) for k in PARAMS}


def seal(k):
    if k == "pre":
        assert not any(CACHE.iterdir())
    else:
        check()
    assert not (HERE / (k + ".json")).exists()
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    record = {
        "host_plans": PLANS,
        "files": files,
        "urls": {a: url(a) for a in PARAMS},
        "slot": SLOT,
        "dependencies": {},
        "inputs": {
            "SCR/" + p.name: digest(p) for p in sorted(CACHE.iterdir()) if p.is_file()
        },
    }
    save(k, record)


def quota():
    first = list(VX.glob("*.receipt"))
    second = list(AF.glob("*.receipt"))
    here = list(CACHE.glob("*.receipt"))
    rows = first + second + here
    assert first and second and len(here) < 2
    assert not any(json.loads(p.read_bytes())["status"] == 429 for p in rows)
    assert (
        datetime.fromisoformat(SLOT[0])
        <= datetime.now(UTC)
        < datetime.fromisoformat(SLOT[1])
    )
    return 35 - len(rows)


def collect():
    check()
    assert not any(CACHE.iterdir())
    for i, k in enumerate(PARAMS):
        if i:
            time.sleep(12.0)
        room = quota()
        if room < 1:
            return
        p = CACHE / (k + ".bin")
        receipt = CACHE / (k + ".receipt")
        assert not p.exists() and not receipt.exists()
        record = {
            "call": url(k),
            "utc": datetime.now(UTC).isoformat(),
            "remaining_before": room,
            "status": 0,
        }
        raw = b""
        try:
            with requests.get(
                url(k),
                stream=True,
                allow_redirects=False,
                timeout=(10, 60),
                headers={"User-Agent": "Sturgeon/2.1.3 historical outlet study"},
            ) as r:
                record.update(
                    status=r.status_code, modified=r.headers.get("Last-Modified")
                )
                value = r.raw.read(CAP + 1, decode_content=True)
                if len(value) <= CAP:
                    raw = value
                else:
                    record["issue"] = "exceeds cap"
        except (OSError, requests.RequestException) as err:
            record["issue"] = type(err).__name__
        p.write_bytes(raw)
        record.update(bytes=len(raw), sha256=digest(p))
        receipt.write_text(json.dumps(record, indent=1) + "\n")
        print(k, record["status"], record["bytes"], flush=True)
        if record["status"] == 429:
            raise RuntimeError("Rate limit, stop")
        if record["status"] != 200 or not raw:
            return
        rows = items(k)
        if not rows:
            return


def items(k):
    assert k in PARAMS
    p = CACHE / (k + ".bin")
    receipt = CACHE / (k + ".receipt")
    if not receipt.exists():
        return []
    r = json.loads(receipt.read_bytes())
    assert r["sha256"] == digest(p) and r["call"] == url(k)
    if r["status"] != 200 or not r["bytes"]:
        return []
    d = json.loads(p.read_bytes())
    a = [row["properties"] for row in d["features"]]
    assert len(a) < 5000 and not any(r.get("rel") == "next" for r in d.get("links", []))
    assert d.get("numberMatched") in (None, "unknown", len(a))
    for row in a:
        assert row["monitoring_location_id"] == STATION and row["parameter_code"] == k
        assert WINDOW[0] <= row["time"][:10] <= WINDOW[1]
        assert date.fromisoformat(row["time"][:10]).year in (1987, 1988, 1989)
    return a


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        seal("pre")
    elif sys.argv[1:] == ["end"]:
        seal("evaluated")
    elif sys.argv[1:] == ["collect"]:
        collect()
    elif sys.argv[1:] == ["check"]:
        check()
    else:
        raise RuntimeError("pre, check, collect or end")
