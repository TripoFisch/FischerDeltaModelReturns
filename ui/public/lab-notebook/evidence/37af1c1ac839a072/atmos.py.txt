"""Small public NOAA range archive for the primary and shifted weather launches."""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from fdmr_adapters.gefs import source_url
from rasterio.io import MemoryFile

from collect_strait import coops, get, sha
from support_strait import civil, dump, number, timestamp

CACHE = Path(os.environ["ST"]) / "pressure"
DATES = [
    str(y) + v
    for y in (2023, 2024)
    for v in ("0402", "0508", "0613", "0719", "0824", "0929")
]
ALTERNATE = [
    str(y) + v
    for y in (2023, 2024)
    for v in ("0420", "0526", "0701", "0806", "0911", "1017")
] + ["20241122"]
LEADS = list(range(0, 349, 12))
GRID = ((-123.0, 38.0), (-122.5, 38.0))
H = 3600


def archive(name, url, interval=None):
    path = CACHE / name
    stamp = CACHE / (name + ".json")
    if stamp.exists():
        metadata = json.loads(stamp.read_bytes())
        data = path.read_bytes()
        assert (
            metadata["url"] == url
            and metadata["range"] == interval
            and metadata["sha256"] == sha(data)
        )
        return data, metadata
    if interval:
        start, stop = interval
        assert start >= 0 and (stop is None or start < stop < start + 1200000)
        header = {
            "Range": f"bytes={start}-" + (str(stop - 1) if stop is not None else "")
        }
    else:
        header = {}
    assert url.startswith("https://noaa-gefs-pds.s3.amazonaws.com/")
    if name.split("-")[0] in ALTERNATE:
        # Cap the additional pressure-only archive, including indexes.
        used = sum(
            p.stat().st_size
            for p in CACHE.iterdir()
            if p.name.split("-")[0] in ALTERNATE
        )
        if used + 1200000 > 100000000:
            raise ValueError("Pressure archive allowance reached")
    for attempt in range(3):
        try:
            time.sleep(0.22 + attempt)
            with urlopen(Request(url, headers=header), timeout=18) as r:
                data = r.read(1200001)
                modified = int(
                    parsedate_to_datetime(r.headers["Last-Modified"]).timestamp()
                )
                amount = None
                if interval:
                    assert r.status == 206 and len(data) < 1200000
                    prefix, size = r.headers["Content-Range"].split("/")
                    amount = int(size)
                    end = amount if stop is None else stop
                    assert (
                        prefix == f"bytes {start}-{end - 1}"
                        and len(data) == end - start
                    )
                else:
                    assert r.status == 200 and len(data) < 256000
                metadata = {
                    "name": name,
                    "url": url,
                    "range": interval,
                    "modified": modified,
                    "size": amount,
                    "length": len(data),
                    "sha256": sha(data),
                }
                path.write_bytes(data)
                stamp.write_text(json.dumps(metadata))
                return data, metadata
        except OSError:
            if attempt == 2:
                raise


def fields(d, lead):
    assert d in DATES + ALTERNATE and lead in LEADS
    cycle = timestamp(d)
    # Precipitation adapter omits hour zero. Instantaneous pressure and winds
    # have an analysis at zero, with the identical published filename pattern.
    url = source_url(cycle, "c00", max(lead, 12))
    if not lead:
        url = url[:-3] + "000"
    label = f"{d}-{lead}"
    raw, index = archive(label + "-idx", url + ".idx")
    rows = [i.split(":") for i in raw.decode("ascii").splitlines()]

    def find(field, level):
        (i,) = [i for i, r in enumerate(rows) if r[3:5] == [field, level]]
        return i

    u = find("UGRD", "10 m above ground")
    v = find("VGRD", "10 m above ground")
    p = find("PRMSL", "mean sea level")
    assert v == u + 1 and v + 1 < len(rows)
    pos = [int(r[1]) for r in rows]
    if d in DATES:
        winds, uv = archive(label + "-uv", url, [pos[u], pos[v + 1]])
        hi = pos[p + 1] if p + 1 < len(pos) else uv["size"]
    else:
        hi = pos[p + 1] if p + 1 < len(pos) else None
    pbytes, msl = archive(label + "-p", url, [pos[p], hi])
    if d in DATES:
        assert msl["size"] == uv["size"]

    def extract(buf, expected):
        assert (
            buf[:4] == b"GRIB"
            and buf[-4:] == b"7777"
            and len(buf) == int.from_bytes(buf[8:16], "big")
        )
        with MemoryFile(buf) as mem, mem.open() as g:
            tags = g.tags(1)
            assert g.count == 1 and tags["GRIB_ELEMENT"] == expected, tags
            assert int(tags["GRIB_REF_TIME"].split()[0]) == cycle
            assert int(tags["GRIB_VALID_TIME"].split()[0]) == cycle + lead * H
            units = tags["GRIB_UNIT"]
            assert units == ("[Pa]" if expected == "PRMSL" else "[m/s]"), units
            pts = []
            for x, y in GRID:
                if g.bounds.left >= -1:
                    x += 360
                assert np.allclose(g.xy(*g.index(x, y)), (x, y))
                pts.append((x, y))
            vals = np.asarray(list(g.sample(pts)))[:, 0]
            assert np.all(np.isfinite(vals))
            return vals.tolist()

    pressure = extract(pbytes, "PRMSL")
    if d in ALTERNATE:
        assert all(85000 < a < 110000 for a in pressure)
        issued = max(m["modified"] for m in (index, msl))
        return {
            "lead": lead,
            "latest_timestamp": issued,
            "eligible": issued <= cycle + 9 * H,
            "pressure": pressure,
        }
    split = pos[v] - pos[u]
    x = extract(winds[:split], "UGRD")
    y = extract(winds[split:], "VGRD")
    assert all(85000 < a < 110000 for a in pressure) and all(
        abs(a) < 100 for a in x + y
    )
    issued = max(m["modified"] for m in (index, uv, msl))
    return {
        "lead": lead,
        "latest_timestamp": issued,
        "eligible": issued <= cycle + 9 * H,
        "pressure": pressure,
        "east": x,
        "north": y,
    }


def pressure(d):
    assert d in DATES + ALTERNATE
    t = timestamp(d) + 9 * H

    def tag(dt0):
        return dt.datetime.fromtimestamp(dt0, dt.UTC).strftime("%Y%m%d %H:%M")

    raw = get(
        d + "-pressure",
        coops("9414290", "air_pressure", tag(t - 73 * H + 360), tag(t - H)),
    )
    rows = json.loads(raw)["data"]
    assert all(timestamp(i["t"]) <= t - H for i in rows)
    sums = [[] for _ in range(72)]
    for i in rows:
        age = (t - timestamp(i["t"])) // H
        value = number(i["v"])
        if i["f"] == "0,0,0" and np.isfinite(value):
            sums[72 - age].append(value * 100)
    valid = [(j, np.mean(g)) for j, g in enumerate(sums) if len(g) >= 8]
    return {
        "hours": len(valid),
        "last_hour": civil(t - (72 - valid[-1][0]) * H) if valid else None,
        "mean_pa": float(np.mean([v for _, v in valid])) if len(valid) >= 58 else None,
        "recent_pa": float(valid[-1][1]) if len(valid) >= 58 else None,
    }


def collect(days, leads):
    CACHE.mkdir(exist_ok=True)
    for day in days:
        result = {}
        try:
            result["earlier"] = pressure(day)
        except (TypeError, KeyError, OSError, ValueError) as e:
            result["failure"] = str(e)
        responses = []
        for lead in leads:
            try:
                responses.append(fields(day, lead))
            except (KeyError, OSError, ValueError) as e:
                responses.append({"lead": lead, "error": str(e)})
                if lead == 0:
                    break
        result["fields"] = responses
        print(day, result.get("earlier"), len(responses), responses[-1], flush=True)
        if len(leads) > 1:
            dump("weather-" + day, result)


if __name__ == "__main__":
    if sys.argv[1] == "probe":
        collect(DATES[:1], [0, 12])
    elif sys.argv[1] == "repeat":
        collect(ALTERNATE, LEADS)
    elif sys.argv[1] == "repeat-probe":
        collect(ALTERNATE[:1], [0])
    else:
        collect([d for d in DATES if d.startswith(sys.argv[1])], LEADS)
