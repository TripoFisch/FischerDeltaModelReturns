"""Read one 2 m temperature message per matching lead, using the prior verified offsets."""

import hashlib
import json
import sys
import time
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from functools import lru_cache

import numpy as np
import requests
from rasterio.io import MemoryFile
from rasterio.windows import Window
from source_hours import H, stamp

from spawn_inputs import CACHE, ROOT, digest, read, save

HY = ROOT.parent / "bay_hybrid_20261228"
STARTS = ("05-26", "06-09", "07-01")
YEARS = (2023, 2024, 2026)
SITES = ("KWK", "CCR", "BSF", "BND", "RDB", "FTA", "FOW", "GRL", "FRA")
LEADS = [24 * i + h for i in range(15) for h in (6, 12, 18)]


@lru_cache
def prior(y):
    assert y in YEARS
    spring = read("spring-inputs" if y == 2026 else f"may-air-{y}", HY)
    base = read(f"air-daily-{y}", HY)
    extra = read(f"air-extra-{y}", HY)
    key = f"{y}0701"
    assert base[key]["source_issue"] == extra[key]["source_issue"]
    base[key]["checks"].update(extra[key]["checks"])
    return {**spring, key: base[key]}


def field(t, q, issue, pull):
    url = q["url"]
    assert url.startswith("https://noaa-gefs-pds.s3.amazonaws.com/gefs.")
    assert q["status"] == "supported"
    assert min(q["index"]["modified"], q["field"]["modified"]) >= issue
    assert max(q["index"]["modified"], q["field"]["modified"]) <= t
    start, end = q["range"]
    assert 0 < end - start < 500000
    k = f"air-{t}-{q['lead']}"
    path = CACHE / (k + ".bin")
    meta = path.with_suffix(".receipt")
    if pull and not path.exists():
        headers = {
            "Range": f"bytes={start}-{end - 1}",
            "User-Agent": "Sturgeon/2.1.3 river temperature research",
        }
        for delay in (1.1, 8, 22):
            time.sleep(delay)
            try:
                with requests.get(
                    url, headers=headers, timeout=(10, 30), stream=True
                ) as r:
                    if r.status_code == 429:
                        raise RuntimeError("pause weather retrieval")
                    r.raise_for_status()
                    assert r.status_code == 206 and r.headers[
                        "Content-Range"
                    ].startswith(f"bytes {start}-{end - 1}/")
                    raw = r.raw.read(end - start + 1)
                    m = int(
                        parsedate_to_datetime(r.headers["Last-Modified"]).timestamp()
                    )
                    assert m == q["field"]["modified"]
                    assert hashlib.sha256(raw).hexdigest() == q["field"]["sha256"]
                    receipt = {
                        "url": url,
                        "retrieved": time.time(),
                        "modified": m,
                        "range": [start, end],
                        "sha256": q["field"]["sha256"],
                    }
                    path.write_bytes(raw)
                    meta.write_text(json.dumps(receipt, indent=1) + "\n")
                    break
            except (requests.RequestException, OSError):
                pass
    receipt = json.loads(meta.read_bytes())
    assert receipt["url"] == url and receipt["range"] == q["range"]
    assert digest(path) == q["field"]["sha256"] == receipt["sha256"]
    return path, receipt


def sample(path, q, issue, coords, probe):
    raw = path.read_bytes()
    assert raw[:4] == b"GRIB" and raw[-4:] == b"7777"
    with MemoryFile(raw) as m, m.open() as g:
        v = g.tags(1)
        if probe:
            print(v)
        assert (
            g.count == 1
            and v["GRIB_ELEMENT"] == "TMP"
            and v["GRIB_SHORT_NAME"] == "2-HTGL"
        )
        assert v["GRIB_UNIT"] == "[C]" and int(v["GRIB_REF_TIME"]) == issue
        assert int(v["GRIB_VALID_TIME"]) == issue + q["lead"] * H
        assert g.shape == (361, 720) and g.res == (0.5, 0.5)
        r, c = g.index(-124.0, 42.0)
        cell = g.read(1, window=Window(c, r, 10, 11))

        def interpolate(y, x):
            iy, ix = 2 * (42 - y), 2 * (x + 124)
            a, b = int(iy), int(ix)
            assert g.xy(a + r, b + c) == (-124 + b / 2, 42 - a / 2)
            dy, dx = iy - a, ix - b
            return (
                np.array([1 - dy, dy])
                @ cell[a : a + 2, b : b + 2]
                @ np.array([1 - dx, dx])
            )

        delta = interpolate(38.05, -121.6)
        assert abs(delta - q["air"]) < 1e-4, (path.name, delta, q["air"])
        return [interpolate(*coords[s]) for s in SITES], float(abs(q["air"] - delta))


def run(probe, pull):
    meta = read("identity")
    coords = {
        s: [float(v) for v in meta[s]["coordinates"].split()[1::2]] for s in SITES
    }
    data = {}
    for y in YEARS:
        for day in STARTS:
            t = stamp(str(y) + "-" + day)
            index = datetime.fromtimestamp(t, UTC).strftime("%Y%m%d")
            src = prior(y)[index]
            issue = src["source_issue"]
            assert issue == t - 20 * H and src["start"] == t and src["complete"]
            logs = []
            values = []
            for lead in LEADS:
                q = src["checks"][str(lead)]
                assert q["lead"] == lead
                p, info = field(t, q, issue, pull)
                a, err = sample(p, q, issue, coords, probe)
                if probe:
                    print(index, lead, a, err, flush=True)
                    return
                logs.append(
                    {
                        "path": p.name,
                        "delta_repeat_error": err,
                        "retrieved": info["retrieved"],
                        "bytes": p.stat().st_size,
                        "sha256": info["sha256"],
                    }
                )
                values.append(a)
            data[index] = {
                "issue": issue,
                "launch": t,
                "sites": SITES,
                "lead_hours": LEADS,
                "receipts": logs,
                "temperature": values,
            }
            print(
                index,
                len(values),
                max(k["delta_repeat_error"] for k in logs),
                sum(k["bytes"] for k in logs),
                flush=True,
            )
    save("local-air", data)


if __name__ == "__main__":
    run("probe" in sys.argv, "collect" in sys.argv)
