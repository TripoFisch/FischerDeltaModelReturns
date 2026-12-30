"""List only the development GFS runs, without downloading whole global files."""

import hashlib
import json
from pathlib import Path
import sys
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

HERE = Path(__file__).parent
S3 = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"
GRID = "https://api.weather.gov/gridpoints/MTR/116,114"
ISSUES = [
    datetime(2026, month, day, hour, tzinfo=timezone.utc)
    for month, day, hour in [
        (8, 19, 8),
        (9, 3, 8),
        (10, 3, 8),
        (10, 18, 8),
        (11, 2, 8),
        (11, 19, 12),
    ]
]
ROOT = Path(sys.argv[1])


def fetch(url, name, maximum=200000, headers=None):
    path = ROOT / name
    if not path.is_file():
        h = {"User-Agent": "Sturgeon Delta research https://tripofisch.com/sturgeon/"}
        if headers:
            h.update(headers)
        with urlopen(Request(url, headers=h), timeout=22) as f:
            assert f.status == 200
            raw = f.read(maximum)
            assert len(raw) < maximum
        path.write_bytes(raw)
    return path.read_bytes()


def stamp(raw):
    return hashlib.sha256(raw).hexdigest()


def point():
    path = ROOT / "polygon.json"
    if not path.exists():
        with urlopen(
            Request(
                GRID,
                headers={
                    "User-Agent": "Sturgeon Delta research https://tripofisch.com/sturgeon/"
                },
            ),
            timeout=30,
        ) as f:
            prefix = f.read(2048).decode("utf8", "ignore")
        # Geography only. No live NWS values are used or saved.
        item, _ = json.JSONDecoder().raw_decode(
            prefix.split('"geometry":', 1)[1].lstrip()
        )
        assert item["type"] == "Polygon"
        path.write_text(json.dumps(item))
    ring = json.loads(path.read_bytes())["coordinates"][0]
    assert ring[0] == ring[-1] and len(ring) == 5
    lon, lat = [sum(v) / 4 for v in zip(*ring[:-1])]
    assert abs(lon + 121.6) < 0.02 and abs(lat - 38.1) < 0.02
    return dict(source=GRID, geometry=ring, lon=lon, lat=lat)


def cycle(origin):
    return origin.replace(hour=(origin.hour - 6) // 6 * 6)


def key(run, resolution="0p25"):
    return f"gfs.{run:%Y%m%d/%H}/atmos/gfs.t{run:%H}z.pgrb2.{resolution}.f"


def eligible(origin, resolution="0p25"):
    run = cycle(origin)
    prefix = key(run, resolution)
    url = S3 + "?" + urlencode({"list-type": "2", "prefix": prefix, "max-keys": 390})
    raw = fetch(url, f"{run:%Y%m%d%H}-{resolution}.xml")
    items = {}
    for entry in ET.fromstring(raw).findall("{*}Contents"):
        k = entry.findtext("{*}Key")
        assert k.startswith(prefix)
        items[k[len(prefix) :]] = dict(
            at=entry.findtext("{*}LastModified"),
            bytes=int(entry.findtext("{*}Size")),
            etag=entry.findtext("{*}ETag"),
        )
    supported = {}
    missing = []
    for hour in list(range(1, 121)) + list(range(123, 343, 3)):
        valid = run + timedelta(hours=hour)
        if not origin < valid <= origin + timedelta(days=14):
            continue
        field = f"{hour:03}"
        keys = (field, field + ".idx")
        if not all(
            k in items and datetime.fromisoformat(items[k]["at"]) < origin for k in keys
        ):
            missing.append(hour)
            continue
        supported[hour] = {k: items[k] for k in keys}
    return url, stamp(raw), supported, missing


def main():
    out = dict(grid=point(), runs=[])
    for origin in ISSUES:
        url, digest, objects, missing = eligible(origin)
        run = cycle(origin)
        latest = max(
            (item["at"] for record in objects.values() for item in record.values()),
            default=None,
        )
        out["runs"].append(
            dict(
                issue=origin.isoformat(),
                run=run.isoformat(),
                url=url,
                listing=digest,
                through=max(objects, default=None),
                native_steps=len(objects),
                unconfirmed=missing,
                latest_source_or_index=latest,
                six_hour_steps=sum(h % 6 == 0 for h in objects),
                available_hours=[h for h in objects if h % 6 == 0],
            )
        )
        print(origin, run, len(objects), latest, missing[:12], flush=True)
    (HERE / "availability.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
