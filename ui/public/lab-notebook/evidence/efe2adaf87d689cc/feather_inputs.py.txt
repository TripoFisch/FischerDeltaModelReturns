"""Supply, local paths and explicit provider clocks for the Feather study."""

import hashlib
import json
import os
import re
import sys
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode

import requests

HERE = Path(__file__).resolve().parent
BIO = HERE.parent / "bay_spawn_exposure_20261229"
THERMAL = HERE.parent / "bay_thermal_source_20261229"
HY = HERE.parent / "bay_hybrid_20261228"
CACHE = Path(os.environ["SCR"])
OBS = Path(os.environ["BIOCACHE"])
CDEC = "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?"
NOAA = "https://noaa-gefs-pds.s3.amazonaws.com/gefs."
YEARS = (2021, 2022, 2023, 2024, 2026)
WEATHER = ("0609", "0701", "0803", "0831")
FRA = ("0803", "0817", "0831", "0914")
H = 3600
DAY = 24 * H


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(name, root=HERE):
    return json.loads((root / (name + ".json")).read_bytes())


def save(name, v):
    (HERE / (name + ".json")).write_text(
        json.dumps(v, allow_nan=False, indent=1, default=lambda x: x.item()) + "\n"
    )


def retrieve(name, url, span=None):
    assert url.startswith((CDEC, NOAA)) and "2025-" not in url
    assert re.fullmatch(r"[a-zA-Z0-9_-]+", name)
    path = CACHE / (name + ".bin")
    limit = 2000000 if url.startswith(CDEC) else 300000
    headers = {"User-Agent": "Sturgeon/2.1.3 Feather radiation study"}
    if span is not None:
        assert url.startswith(NOAA) and 0 < span[1] - span[0] < limit
        headers["Range"] = f"bytes={span[0]}-{span[1] - 1}"
    if not path.exists():
        error = ""
        for wait in (1.25, 9, 24):
            time.sleep(wait)
            try:
                with requests.get(
                    url, headers=headers, stream=True, timeout=(10, 30)
                ) as r:
                    if r.status_code == 429:
                        raise RuntimeError("pause archive retrievals")
                    r.raise_for_status()
                    assert r.url.startswith((CDEC, NOAA))
                    data = r.raw.read(limit + 1, decode_content=True)
                    assert 0 < len(data) <= limit
                    if span is not None:
                        assert r.status_code == 206 and r.headers[
                            "Content-Range"
                        ].startswith(headers["Range"][6:] + "/", 6)
                        assert (
                            len(data) == span[1] - span[0]
                            and data.startswith(b"GRIB")
                            and data.endswith(b"7777")
                        )
                    else:
                        assert r.status_code == 200
                        if url.startswith(CDEC):
                            assert isinstance(json.loads(data), list)
                    m = r.headers.get("Last-Modified")
                    path.write_bytes(data)
                    q = {
                        "url": url,
                        "retrieved": time.time(),
                        "status": r.status_code,
                        "bytes": len(data),
                        "modified": int(parsedate_to_datetime(m).timestamp())
                        if m
                        else None,
                        "range": span,
                        "sha256": digest(path),
                        "path": path.name,
                    }
                    path.with_suffix(".receipt").write_text(
                        json.dumps(q, indent=1) + "\n"
                    )
                    break
            except (requests.RequestException, OSError, ValueError) as e:
                error = str(e)
        if not path.exists():
            raise RuntimeError(error)
    q = json.loads(path.with_suffix(".receipt").read_bytes())
    assert q["url"] == url and q["range"] == span and digest(path) == q["sha256"]
    return path, q


def water(y):
    assert y in YEARS
    if y in (2024, 2026):
        from seal_feather import check

        check()
    raw = {}
    for code in ("H", "E"):
        url = CDEC + urlencode(
            {
                "Stations": "FRA",
                "SensorNums": 25,
                "dur_code": code,
                "Start": f"{y}-08-01",
                "End": f"{y}-10-01",
            }
        )
        p, r = retrieve(f"season-{y}-{code}", url)
        rows = json.loads(p.read_bytes())
        assert all(
            v["stationId"] == "FRA"
            and int(v["SENSOR_NUM"]) == 25
            and v["durCode"] == code
            for v in rows
        )
        raw[code] = {**r, "n": len(rows)}
    save("fetched-" + str(y), raw)
    print(y, {k: v["n"] for k, v in raw.items()})


def probe():
    q = read("air-daily-2023", HY)["20230701"]["checks"]["30"]
    p, r = retrieve("i-20230701-30", q["url"] + ".idx")
    assert r["sha256"] == q["index"]["sha256"]
    print(r["bytes"])
    for line in p.read_text().splitlines():
        if any(w in line for w in ("DSWRF", "DLWRF", "USWRF", "ULWRF", "CSDSF")):
            print(line)


if __name__ == "__main__":
    if sys.argv[1:] == ["probe"]:
        probe()
    elif sys.argv[1:] == ["development"]:
        for y in YEARS[:3]:
            water(y)
    elif sys.argv[1:] == ["challenge"]:
        for y in YEARS[3:]:
            water(y)
    else:
        raise ValueError("Specify probe, development or challenge")
