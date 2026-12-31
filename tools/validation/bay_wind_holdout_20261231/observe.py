"""Retain timestamped provisional buoy files and an independent GPS coverage check."""
import argparse
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.parse
import urllib.request

import numpy as np

BUOYS = ("46013", "46026")
NDBC = "https://www.ndbc.noaa.gov/data/"
AOML = "https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/SBD_RealTime.csv?"
UCSD = "https://erddap.ldl.ucsd.edu/erddap/tabledap/GDP_DMP_Position"
PRODUCTS = {"standard": "realtime2/{site}.txt", "height": "derived2/{site}.dmv"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, payload):
    with path.open("x", encoding="utf8") as f:
        json.dump(payload, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def acquire(url, path):
    request = urllib.request.Request(url, headers={"User-Agent": "Sturgeon weather validation"})
    with urllib.request.urlopen(request, timeout=35) as reply:
        last = reply.headers.get("Last-Modified")
        data = reply.read(5_000_001)
    fetched = int(np.ceil(time.time()))
    require(0 < len(data) <= 5_000_000, "empty or excessive observation file")
    with path.open("xb") as f:
        f.write(gzip.compress(data, mtime=0))
    return data, dict(url=url, fetched=fetched, source_modified=last,
                      bytes=len(data), digest=digest(data), file=path.name)


def rows(data, product):
    lines = data.decode("ascii").splitlines()
    names, units = [line.split() for line in lines[:2]]
    require(names[:5] == ["#YY", "MM", "DD", "hh", "mm"], "timestamp columns")
    wanted = {"WSPD": "m/s", "WDIR": "degT"} if product == "standard" else {"WSPD10": "m/s"}
    indices = {key: names.index(key) for key in wanted}
    require(all(units[i] == wanted[k] for k, i in indices.items()), "units changed")
    found = {}
    for line in lines[2:]:
        parts = line.split()
        if not parts:
            continue
        require(len(parts) == len(names), "bad column count")
        t = int(datetime(*map(int, parts[:5]), tzinfo=timezone.utc).timestamp())
        values = {k: float(parts[i]) if parts[i] != "MM" else None for k, i in indices.items()}
        require(t not in found or values == found[t], "ambiguous station record")
        found[t] = values
    return found


def check_archive(folder):
    receipt = json.loads((folder/"observed.json").read_bytes())
    stations = {}
    for site in BUOYS:
        pair = {}
        for key, template in PRODUCTS.items():
            source = receipt["buoys"][site][key]
            require(source["url"] == NDBC+template.format(site=site), "changed station")
            require(source["file"] == f"{site}-{key}.gz", "unexpected path")
            require(source["fetched"] <= receipt["saved_at"], "bad receipt")
            body = gzip.decompress((folder/source["file"]).read_bytes())
            require(digest(body) == source["digest"], "changed measurement file")
            parsed = rows(body, key)
            for t, record in parsed.items():
                if t > source["fetched"]:
                    continue
                for name, v in record.items():
                    if v is not None and np.isfinite(v) and 0. <= v <= (360. if name == "WDIR" else 100.):
                        pair.setdefault(t, {})[name] = v
        stations[site] = pair
    return receipt, stations


def survey(out, start, stop):
    """Query a broad latitude band. Bound longitudes locally after numeric conversion."""
    def civil(t):
        return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    interval = f'&Timestamp_UTC>="{civil(start)}"&Timestamp_UTC<"{civil(stop)}"'
    select = '&GPS_Latitude_deg=~"3[678][.][0-9]+"'
    cols = "Platform_ID,Platform_WMO,Timestamp_UTC,GPS_Latitude_deg,GPS_Longitude_deg,Drogue,GPS_HDOP,GPS_NumSat"
    url = AOML+cols+urllib.parse.quote(interval+select, safe=",&=")
    data, evidence = acquire(url, out/"positions.gz")
    reader = csv.reader(data.decode("utf8").splitlines())
    require(next(reader) == cols.split(","), "position labels")
    next(reader)
    valid, region, latest, earliest = 0, [], 0, stop
    invalid = 0
    for row in reader:
        try:
            t = int(datetime.fromisoformat(row[2]).replace(tzinfo=timezone.utc).timestamp())
            lat = float(row[3])
            lon = (float(row[4])+180.) % 360.-180.
            require(start <= t < stop and 36 <= lat < 39 and np.isfinite(lon), "invalid GPS fix")
        except (IndexError, ValueError):
            invalid += 1
            continue
        valid += 1
        latest = max(t, latest)
        earliest = min(t, earliest)
        if -125. <= lon <= -121.:
            region.append(dict(id=row[0], time=t, lat=lat, lon=lon, drogue_raw=row[5],
                               hdop_raw=row[6], gps_satellites=row[7]))
    require(valid > 0, "no usable broad-area records")
    save(out/"regional.json", region)
    evidence.update(requested=[start, stop], actual=[earliest, latest], band_fixes=valid,
                    invalid=invalid, regional=len(region), platforms=len({v["id"] for v in region}))
    return evidence


def capture(directory, *, trajectories=True):
    directory.mkdir(mode=0o700, exist_ok=False)
    buoys = {}
    for site in BUOYS:
        group = {}
        for key, template in PRODUCTS.items():
            data, info = acquire(NDBC+template.format(site=site), directory/f"{site}-{key}.gz")
            record = rows(data, key)
            info.update(row_count=len(record), earliest=min(record), latest=max(record))
            group[key] = info
        buoys[site] = group
    metadata = dict(buoys=buoys, code=digest(Path(__file__).read_bytes()))
    if trajectories:
        now = int(time.time())
        try:
            metadata["aoml"] = survey(directory, now-3*86400, now)
        except (OSError, ValueError) as e:
            metadata["aoml"] = dict(unavailable=str(e)[:120])
        try:
            data, source = acquire(UCSD+".das", directory/"ucsd.gz")
            end = re.search(r'time_coverage_end "([^"]+)"', data.decode("latin-1"))
            source["time_coverage_end"] = end.group(1) if end else None
            metadata["ucsd"] = source
        except OSError as e:
            metadata["ucsd"] = dict(unavailable=str(e)[:120])
    metadata["saved_at"] = int(np.ceil(time.time()))
    save(directory/"observed.json", metadata)
    _, stations = check_archive(directory)
    print("Saved", metadata["saved_at"],
          {site: max(t for t, row in values.items() if len(row)==3) for site, values in stations.items()})
    print("GPS", metadata.get("aoml", {}).get("regional"), metadata.get("ucsd", {}).get("time_coverage_end"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    parser.add_argument("--buoys-only", action="store_true")
    args = parser.parse_args()
    capture(args.new_directory, trajectories=not args.buoys_only)
