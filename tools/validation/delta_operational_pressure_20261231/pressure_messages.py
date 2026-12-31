"""Fetch each archived operational pressure message once, at its native lead."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen

import numpy as np
from rasterio.io import MemoryFile

HERE = Path(__file__).resolve().parent
BASE = "https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/"
GOOGLE = "https://storage.googleapis.com/ecmwf-open-data/"
ECMWF = "https://data.ecmwf.int/forecasts/"
TIMES = list(range(12, 145, 3)) + list(range(150, 349, 6))
DATES = ["20241216", "20250116"] + [f"2025{m:02d}16" for m in range(3, 13)]
SITES = {"MRZ": ("9415102", 38.027637, -122.140488),
         "Port Chicago": ("9415144", 38.056, -122.0395),
         "Richmond": ("9414863", 37.9283, -122.4),
         "San Francisco": ("9414290", 37.8063, -122.4659),
         "Seattle": ("9447130", 47.60264, -122.3393),
         "Toke Point": ("9440910", 46.7075, -123.96694)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    value = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
    with path.open("xb") as f:
        f.write(value)


def epoch(day):
    return int(datetime.strptime(day, "%Y%m%d").replace(tzinfo=timezone.utc).timestamp())


def href(day, lead, base=BASE):
    require(base in (BASE, GOOGLE, ECMWF), "listed source")
    return base+day+"/00z/ifs/0p25/oper/"+day+"000000-"+str(lead)+"h-oper-fc."


_after = 0.


def get(url, start=0, size=None):
    global _after
    headers = {"Range": f"bytes={start}-{start+size-1}"} if size else {}
    for attempt in range(2):
        time.sleep(max(0, _after-time.monotonic()))
        _after = time.monotonic()+2.
        try:
            with urlopen(Request(url, headers=headers), timeout=24) as response:
                require(response.status == (206 if size else 200), "expected byte range")
                if size:
                    content = response.headers.get("Content-Range", "")
                    require(content.startswith(f"bytes {start}-{start+size-1}/"), "wrong byte range")
                modified = int(parsedate_to_datetime(response.headers["Last-Modified"]).timestamp())
                body = response.read((size or 500_000)+1)
                require(len(body) == size if size else 0 < len(body) <= 500_000, "unexpected length")
            return body, dict(modified=modified, sha256=digest(body), bytes=len(body))
        except OSError:
            _after = time.monotonic()+10*(attempt+1)
            if attempt:
                raise


def validate_catalog(records, day, lead):
    row, = [x for x in records if x.get("param") == "msl"]
    require((row["date"], row["time"], row["class"], row["stream"], row["type"], row["levtype"]) ==
            (day, "0000", "od", "oper", "fc", "sfc") and int(row["step"]) == lead, "not the single run")
    start, size = row["_offset"], row["_length"]
    require(start >= 0 and 0 < size <= 2_000_000, "message extent")
    return start, size


def proof(day, lead, row):
    require(row["date"] == day and row["lead"] == lead, "cycle")
    origin = epoch(day)
    for piece in (row["index"], row["message"]):
        require(origin <= piece["modified"] <= origin+12*3600, "object not evidenced by issue")
    require(row["initialization"] == origin and row["valid"] == origin+lead*3600, "GRIB time")
    require(set(row["points"]) == set(SITES), "weather coverage")
    for entry in row["points"].values():
        require(entry["km"] <= 40 and 800 < entry["hpa"] < 1100, "station pressure")


def sample(raw, day, lead):
    require(raw[:4] == b"GRIB" and raw[-4:] == b"7777" and raw[7] == 2 and
            int.from_bytes(raw[8:16], "big") == len(raw), "GRIB2 message")
    with MemoryFile(raw) as f, f.open() as ds:
        tags = ds.tags(1)
        require(ds.driver == "GRIB" and ds.shape == (721,1440) and ds.count == 1 and
                ds.crs.is_geographic and ds.res == (.25,.25), "regular grid")
        require(tags["GRIB_SHORT_NAME"] == "0-MSL" and tags["GRIB_ELEMENT"] in ("PRES","PRMSL") and
                tags["GRIB_UNIT"] == "[Pa]", "mean sea-level pressure")
        matrix = ds.read(1)
        points = {}
        for site, (_, lat, lon) in SITES.items():
            i, j = ds.index(lon, lat)
            x, y = ds.xy(i,j)
            require(max(abs(lat-y), abs(lon-x)) <= .12501, "nearest grid cell")
            arc = np.sin(np.radians(lat-y)/2)**2 + np.cos(np.radians(lat))*np.cos(np.radians(y))*np.sin(np.radians(lon-x)/2)**2
            km = float(12742*np.arcsin(np.sqrt(arc)))
            points[site] = dict(lat=float(y), lon=float(x), km=km, hpa=float(matrix[i,j])/100)
    return dict(date=day, lead=lead, initialization=int(tags["GRIB_REF_TIME"]), valid=int(tags["GRIB_VALID_TIME"]),
                points=points, field=tags["GRIB_ELEMENT"])


def capture(root, day, lead, source=BASE):
    file = root/day/(str(lead).zfill(3)+".json")
    if file.exists():
        entry = read(file)
        proof(day, lead, entry)
        return digest(file.read_bytes())
    url = href(day, lead, source)
    cached = file.with_suffix(".catalog")
    if not cached.exists():
        raw, index = get(url+"index")
        rows = [json.loads(x) for x in raw.splitlines()]
        validate_catalog(rows, day, lead)
        write(cached, dict(index=index, source=source, row=next(x for x in rows if x.get("param") == "msl")))
    catalog = read(cached)
    require(catalog.get("source", BASE) == source, "catalog endpoint")
    index = catalog["index"]
    start, size = validate_catalog([catalog["row"]], day, lead)
    field, data = get(url+"grib2", start, size)
    entry = dict(sample(field, day, lead), index=index, source=source, message=data, offset=start, received=int(time.time()))
    proof(day, lead, entry)
    write(file, entry)
    return digest(file.read_bytes())


def confirm(root, day, download=False):
    folder = root/day
    old = [read(f) for f in sorted(folder.glob("???.json")) if read(f).get("source", BASE) == BASE]
    if not old:
        return None
    first = old[0]
    # Use a separate directory to verify one overlapping pressure message.
    other = root.parent/"mirror-check"
    lead = first["lead"]
    check = other/day/f"{lead:03}.json"
    if download:
        check.parent.mkdir(exist_ok=True,parents=True)
        capture(other,day,lead,GOOGLE)
    second = read(check)
    proof(day,lead,second)
    require(second["source"] == GOOGLE and first["message"]["sha256"] == second["message"]["sha256"]
            and first["points"] == second["points"], "mirror mismatch")
    return dict(lead=lead, message=first["message"]["sha256"], mirror=digest(check.read_bytes()),
                original_modified=first["message"]["modified"], mirror_modified=second["message"]["modified"])


def collect(root, dates):
    require(set(dates) <= set(DATES) and len(dates) == len(set(dates)), "date outside registration")
    root.mkdir(exist_ok=True, parents=True)
    deadline = time.monotonic()+570.
    for day in dates:
        (root/day).mkdir(exist_ok=True)
        receipts = {}
        errors = {}
        confirm(root, day, download=True)
        for lead in TIMES:
            if time.monotonic() > deadline:
                break
            try:
                receipts[str(lead)] = capture(root, day, lead, GOOGLE)
            except (OSError, ValueError, KeyError, TypeError) as e:
                reason = str(e)[:80]
                errors[reason] = errors.get(reason, 0)+1
        print(day, len(receipts), "of", len(TIMES), errors, flush=True)
        seal = root/day/"native.json"
        if len(receipts) == len(TIMES):
            if seal.exists():
                require(read(seal) == receipts, "changed native capture")
            else:
                write(seal, receipts)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dates", nargs="+")
    collect(**vars(p.parse_args()))
