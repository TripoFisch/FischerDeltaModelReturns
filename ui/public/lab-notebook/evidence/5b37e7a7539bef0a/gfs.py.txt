"""Archive compact, validated 10 m forecast wind subsets from one NOAA GFS run."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import http.client
import json
from pathlib import Path
import re
import time
import os

import numpy as np

HOST = "noaa-gfs-bdp-pds.s3.amazonaws.com"
HOUR = 3600
ORIGIN = 1798696800  # 31 December 2026 06 UTC
GFS = 1798653600     # 30 December 2026 18 UTC
STEP = 3
LON = np.arange(1440)*.25
LAT = 90.-np.arange(721)*.25


def require(test, message):
    if not test:
        raise ValueError(message)


def stamp(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%Y%m%d%H")


def digest(data):
    return sha256(data).hexdigest()


def checked_index(data, issue, lead):
    """Pick exactly one earth-relative 10 m pair with explicit byte boundaries."""
    idx = data.decode("ascii").splitlines()
    starts = [int(row.split(":")[1]) for row in idx]
    require(len(idx) > 2 and starts[0] == 0 and np.all(np.diff(starts) > 0), "inconsistent offsets")
    found = []
    for component in ("UGRD", "VGRD"):
        target = f":d={stamp(issue)}:{component}:10 m above ground:{lead} hour fcst:"
        found.append([n for n, row in enumerate(idx) if target in row])
    require([len(x) for x in found] == [1, 1], "missing or ambiguous wind vector")
    i, j = found[0][0], found[1][0]
    require(j == i+1 and j+1 < len(idx), "noncontiguous or unbounded messages")
    a, b, c = starts[i:j+2]
    require(c-a < 6_000_000, "unexpected byte range")
    return a, b, c


def request(path, region=None):
    """Never download a full global forecast object, even on range errors."""
    headers = {"User-Agent": "Sturgeon-research/1.0 (tripofisch.com/sturgeon/)"}
    if region is not None:
        start, stop = region
        headers["Range"] = f"bytes={start}-{stop-1}"
    for attempt in range(3):
        client = http.client.HTTPSConnection(HOST, timeout=20)
        try:
            client.request("GET", path, headers=headers)
            response = client.getresponse()
            if response.status in (429, 500, 502, 503, 504):
                raise OSError("transient NOAA service error")
            limit = 250_000
            if region is None:
                require(response.status == 200, "index unavailable")
            else:
                require(response.status == 206, "range request refused")
                span = response.headers.get("Content-Range", "")
                require(re.fullmatch(f"bytes {start}-{stop-1}/[0-9]+", span), "wrong range")
                limit = stop-start
            data = response.read(limit + 1)
            require(len(data) == int(response.headers["Content-Length"]) <= limit, "bad length")
            if region is not None:
                require(len(data) == limit, "partial download")
            modified = int(parsedate_to_datetime(response.headers["Last-Modified"]).timestamp())
            fetched = int(np.ceil(time.time()))
            require(modified <= fetched, "invalid source timestamp")
            return data, dict(sha256=digest(data), modified=modified, fetched=fetched, size=len(data))
        except (OSError, http.client.HTTPException):
            if attempt == 2:
                raise
            time.sleep(2**(attempt+1))
        finally:
            client.close()


def subgrid(longitude, latitude):
    """One surrounding cell on all sides. This research case avoids the dateline."""
    x = np.asarray(longitude, float) % 360.
    y = np.asarray(latitude, float)
    require(np.isfinite(x).all() and np.isfinite(y).all(), "missing coordinates")
    require(np.ptp(x) < 15 and np.ptp(y) < 15, "oversized or dateline-spanning patch")
    x0, x1 = int(np.floor(x.min()*4))-1, int(np.ceil(x.max()*4))+2
    y0, y1 = int(np.floor((90-y.max())*4))-1, int(np.ceil((90-y.min())*4))+2
    require(0 <= x0 < x1 <= len(LON) and 0 <= y0 < y1 <= len(LAT), "unsupported location")
    return slice(y0, y1), slice(x0, x1)


def decode(raw, issue, lead, number, box):
    import eccodes as ec

    require(raw[:4] == b"GRIB" and raw[-4:] == b"7777" and raw[7] == 2 and
            int.from_bytes(raw[8:16], "big") == len(raw), "bad GRIB framing")
    grib = ec.codes_new_from_message(raw)
    try:
        keys = dict(discipline=0, parameterCategory=2, parameterNumber=number, centre="kwbc",
                    shortName={2: "10u", 3: "10v"}[number], typeOfLevel="heightAboveGround",
                    level=10, stepType="instant", units="m s**-1", startStep=lead, endStep=lead,
                    stepUnits=1, typeOfProcessedData="fc", uvRelativeToGrid=0,
                    gridType="regular_ll", Ni=len(LON), Nj=len(LAT), iScansNegatively=0,
                    jScansPositively=0, jPointsAreConsecutive=0, alternativeRowScanning=0,
                    longitudeOfFirstGridPointInDegrees=0., latitudeOfFirstGridPointInDegrees=90.,
                    iDirectionIncrementInDegrees=.25, jDirectionIncrementInDegrees=.25,
                    bitmapPresent=0, numberOfMissing=0)
        for key, want in keys.items():
            require(ec.codes_get(grib, key) == want, f"invalid {key}")
        for prefix, epoch in (("data", issue), ("validity", issue+lead*HOUR)):
            date = str(ec.codes_get(grib, prefix+"Date"))
            clock = int(ec.codes_get(grib, prefix+"Time"))
            require(date + f"{clock:04d}" == stamp(epoch)+"00", "invalid forecast time")
        region = ec.codes_get_values(grib).reshape(len(LAT), len(LON))[box].copy()
        require(np.isfinite(region).all(), "invalid wind vector")
        return region
    finally:
        ec.codes_release(grib)


def fetch(issue, lead, box):
    code = stamp(issue)
    path = f"/gfs.{code[:8]}/{code[8:]}/atmos/gfs.t{code[8:]}z.pgrb2.0p25.f{lead:03d}"
    idx, inventory = request(path + ".idx")
    a, b, c = checked_index(idx, issue, lead)
    data, message = request(path, (a, c))
    u = decode(data[:b-a], issue, lead, 2, box)
    v = decode(data[b-a:], issue, lead, 3, box)
    require(min(inventory["modified"], message["modified"]) >= issue, "wrong source date")
    record = dict(url="https://"+HOST+path, index=inventory, pair=message, offsets=[a, b, c],
                  lead=lead, t=issue+lead*HOUR)
    return np.stack((u, v), axis=-1), record


def collect(path, longitude, latitude, issue=GFS, origin=ORIGIN):
    first = (origin - issue)//HOUR
    require(first > 0 and first % STEP == 0 and issue + first*HOUR == origin, "misaligned run")
    require(first+336 <= 384, "forecast too short")
    box = subgrid(longitude, latitude)
    path.mkdir(mode=0o700, parents=False, exist_ok=False)
    arrays, records = [], []
    for lead in range(first, first+337, STEP):
        values, record = fetch(issue, lead, box)
        arrays.append(values)
        records.append(record)
        if (lead-first) % 72 == 0:
            print("Verified forecast hour", lead, flush=True)
    times = np.array([r["t"] for r in records])
    target = path / "wind.npz"
    np.savez_compressed(target, t=times, lon=LON[box[1]], lat=LAT[box[0]], uv=np.stack(arrays))
    lock = dict(product="NOAA GFS 0.25 degree 10 m wind", issue=issue, origin=origin,
                unit="m/s", components=["east", "north"], step_h=STEP, sources=records,
                fields=digest(target.read_bytes()), code=digest(Path(__file__).read_bytes()),
                saved_at=int(np.ceil(time.time())))
    with (path/"wind.json").open("x", encoding="utf8") as out:
        json.dump(lock, out, allow_nan=False, sort_keys=True, indent=2)
        out.write("\n")
    print("Captured", target.stat().st_size, "bytes", len(times), "knots", lock["saved_at"])


def main():
    from fdmr_runner.native import Cycle

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cycle", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    os.umask(0o077)
    c = Cycle(args.cycle/"versions/ours")
    coords = [np.concatenate([c.reaches[k].geometry[axis] for k in ("bay", "coast")])
              for axis in ("lon", "lat")]
    collect(args.out, *coords)


if __name__ == "__main__":
    main()
