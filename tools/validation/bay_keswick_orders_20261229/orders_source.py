"""Public archives, explicit source identity and prior study paths."""

import hashlib
import json
import os
import re
import time
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ["SCR"])
PREVIOUS = HERE.parent / "bay_tributary_route_20261229"
PRIOR = Path(os.environ["DNIN"])
RAIN = Path(os.environ["RAINCACHE"])
FIRST = HERE.parent / "bay_tributary_rain_20261229"
H = 3600
DAY = 24 * H
CFS = 0.028316846592
ACREFT = 1233.48183754752
CDEC = "https://cdec.water.ca.gov/dynamicapp/"
CNRFC = "https://www.cnrfc.noaa.gov/"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(key, v):
    (HERE / (key + ".json")).write_text(
        json.dumps(v, allow_nan=False, default=lambda z: z.item(), indent=1) + "\n"
    )


def read(key, root=HERE):
    return json.loads((root / (key + ".json")).read_bytes())


def get(key, url, limit=6200000):
    assert url.startswith((CDEC, CNRFC))
    assert re.fullmatch(r"[A-Za-z0-9_-]+", key)
    path = CACHE / (key + ".bin")
    if not path.exists():
        for delay in (2.0, 8.0, 22.0):
            time.sleep(delay)
            try:
                with requests.get(
                    url,
                    headers={
                        "User-Agent": "Sturgeon/2.1.3 archived discharge comparison"
                    },
                    stream=True,
                    timeout=(10, 44),
                ) as r:
                    if r.status_code == 429:
                        raise RuntimeError("pause data gathering")
                    if r.status_code not in (403, 404, 410):
                        r.raise_for_status()
                    assert r.url.startswith((CDEC, CNRFC))
                    raw = r.raw.read(limit + 1, decode_content=True)
                    assert len(raw) <= limit
                    m = r.headers.get("Last-Modified")
                    if "JSONDataServlet" in url:
                        assert isinstance(json.loads(raw), list)
                    path.write_bytes(raw)
                    q = {
                        "url": url,
                        "retrieved": time.time(),
                        "modified": int(parsedate_to_datetime(m).timestamp())
                        if m
                        else None,
                        "sha256": digest(path),
                        "status": r.status_code,
                        "bytes": len(raw),
                    }
                    path.with_suffix(".receipt").write_text(
                        json.dumps(q, indent=1) + "\n"
                    )
                    break
            except (requests.RequestException, OSError, ValueError):
                pass
    q = json.loads(path.with_suffix(".receipt").read_bytes())
    assert q["url"] == url and q["sha256"] == digest(path)
    return path, q


def locations():
    out = {}
    for s in ("SHA", "KES", "KWK", "SPC", "TRI", "WHI"):
        p, out[s] = get("metadata-" + s, CDEC + "staMeta?station_id=" + s)
        html = p.read_text()
        print(s, re.findall(r"<h2>(.+?)</h2>", html), flush=True)
        for line in html.splitlines():
            if "<td align=left><b>" in line:
                print(re.sub("<[^>]*>", "", line).strip()[:70])
    p, out["archive"] = get("cnrfc-search", CNRFC + "arc_search.php")
    for line in p.read_text().splitlines():
        if "option" in line and re.search(
            r"Reservoir|Flood|Release|Hydro", line, re.IGNORECASE
        ):
            print(line[:145])
    save("metadata", out)


if __name__ == "__main__":
    locations()
