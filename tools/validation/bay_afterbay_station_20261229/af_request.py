"""Single station metadata check with two conditional archived data windows."""

import json
import os
import sys
import time
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ["SCR"])
FIELD = Path(os.environ["VXRAW"])
PLANS = {
    "metadata-plan.md": "2839040112dfce74c505e668fe480de735dddcdadac84e61b0011ee493980017",
    "pair-plan.md": "5e294e76c0ed3e91843861243cae5c68c6ba9b486f0bc4677f36a48ca4e703e5",
    "response-plan.md": "9281b52779031677fe08d5311e0149fc3a191e289e6e5e6564b9cf7e3a5a7699",
}
LIMIT = 5000
CAP = 3_500_000
SITE = "USGS-11406870"
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/"
SLOT = ("2026-12-29T11:30:00+00:00", "2026-12-29T12:15:00+00:00")
WINDOW = {str(y): f"{y}-06-11T00:00:00Z/{y}-06-23T23:59:59Z" for y in (2024, 2026)}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def save(name, data, new=False):
    with (HERE / (name + ".json")).open("x" if new else "w") as f:
        f.write(json.dumps(data, indent=1, allow_nan=False) + "\n")


def read(k):
    return json.loads((HERE / (k + ".json")).read_bytes())


def uri(k):
    endpoint = "time-series-metadata" if k == "metadata" else "continuous"
    params = {
        "monitoring_location_id": SITE,
        "parameter_code": "00010",
        "limit": LIMIT,
        "f": "json",
    }
    if k != "metadata":
        params["time"] = WINDOW[k]
    return API + endpoint + "/items?" + urlencode(params)


def protocol():
    deps = [
        "python/fdmr_adapters/usgs.py",
        "tools/validation/bay_spawn_exposure_20261229/identity.json",
    ]
    return {
        "files": {
            p.name: digest(p)
            for p in sorted(HERE.iterdir())
            if p.is_file() and p.name in ("af_request.py", "design.md")
        },
        "host_plans": PLANS,
        "dependencies": {k: digest(ROOT / k) for k in deps},
        "slot": SLOT,
        "urls": {k: uri(k) for k in ("metadata", *WINDOW)},
    }


def check():
    assert read("pre") == json.loads(json.dumps(protocol()))


def guard():
    now = datetime.now(UTC)
    assert datetime.fromisoformat(SLOT[0]) <= now < datetime.fromisoformat(SLOT[1])
    here = list(CACHE.glob("*.receipt"))
    both = list(FIELD.glob("*.receipt")) + here
    assert len(here) < 3 and len(both) < 35
    assert not any(json.loads(p.read_bytes())["status"] == 429 for p in both)


def fetch(k):
    guard()
    target = CACHE / (k + ".bin")
    receipt = CACHE / (k + ".receipt")
    assert not receipt.exists() and not target.exists()
    url = uri(k)
    meta = {"request": url, "utc": datetime.now(UTC).isoformat(), "status": 0}
    data = b""
    try:
        with requests.get(
            url,
            headers={"User-Agent": "Sturgeon/2.1.3 station comparison"},
            stream=True,
            allow_redirects=False,
            timeout=(10, 45),
        ) as r:
            meta.update(status=r.status_code, modified=r.headers.get("Last-Modified"))
            body = r.raw.read(CAP + 1, decode_content=True)
            if len(body) > CAP:
                meta["problem"] = "large"
            else:
                data = body
    except (OSError, requests.RequestException) as err:
        meta["problem"] = type(err).__name__
    target.write_bytes(data)
    meta.update(size=target.stat().st_size, sha256=digest(target), body=target.name)
    receipt.write_text(json.dumps(meta, indent=1) + "\n")
    print(k, meta["status"], meta["size"], flush=True)
    if meta["status"] == 429:
        raise RuntimeError("Rate limited, stop")
    if meta["status"] != 200 or "problem" in meta:
        raise RuntimeError("Unusable response")


def read_response(k):
    meta = json.loads((CACHE / (k + ".receipt")).read_bytes())
    path = CACHE / (k + ".bin")
    assert meta["request"] == uri(k) and meta["sha256"] == digest(path)
    if meta["status"] != 200 or "problem" in meta:
        return meta, None
    raw = json.loads(path.read_bytes())
    rows = [f["properties"] for f in raw["features"]]
    if len(rows) >= LIMIT or any(x.get("rel") == "next" for x in raw.get("links", [])):
        return meta, None
    if raw.get("numberMatched") not in (None, "unknown", len(rows)):
        return meta, None
    for r in rows:
        assert r["monitoring_location_id"] == SITE and r["parameter_code"] == "00010"
        if k != "metadata":
            t = datetime.fromisoformat(r["time"])
            a, b = map(datetime.fromisoformat, WINDOW[k].split("/"))
            assert t.tzinfo and a <= t <= b
    return meta, rows


def collect():
    check()
    assert not any(CACHE.iterdir())
    fetch("metadata")
    _, rows = read_response("metadata")
    if rows is None:
        raise RuntimeError("Incomplete metadata")
    ok = [r for r in rows if r.get("statistic_id") == "00011"]
    print("series", len(rows), "instantaneous", len(ok), flush=True)
    if len(ok) == 1:
        for y in WINDOW:
            time.sleep(12.0)
            fetch(y)
            read_response(y)


def summarize():
    check()
    data = {}
    for k in ("metadata", *WINDOW):
        if not (CACHE / (k + ".receipt")).exists():
            continue
        meta, rows = read_response(k)
        data[k] = {"receipt": meta, "count": len(rows) if rows is not None else None}
        if k == "metadata" and rows is not None:
            keys = (
                "id",
                "statistic_id",
                "parameter_code",
                "monitoring_location_id",
                "begin_utc",
                "end_utc",
                "begin",
                "end",
                "unit_of_measure",
                "sublocation_identifier",
            )
            data[k]["series"] = [{name: r.get(name) for name in keys} for r in rows]
    assert "metadata" in data
    save("sources", data)
    print({k: v["count"] for k, v in data.items()})


def seal():
    check()
    paths = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    inputs = {
        "SCR/" + p.name: digest(p) for p in sorted(CACHE.iterdir()) if p.is_file()
    }
    save(
        "evaluated",
        {"files": paths, "dependencies": protocol()["dependencies"], "inputs": inputs},
        True,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        assert not any(CACHE.iterdir())
        save("pre", protocol(), True)
    elif sys.argv[1:] == ["check"]:
        check()
    elif sys.argv[1:] == ["collect"]:
        collect()
    elif sys.argv[1:] == ["summarize"]:
        summarize()
    elif sys.argv[1:] == ["end"]:
        seal()
    else:
        raise RuntimeError("pre, check, collect, summarize or end")
