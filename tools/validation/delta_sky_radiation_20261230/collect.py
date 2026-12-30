"""Collect compact dated forecasts and a few independently indexed NOAA fields."""

from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import urlencode
from hashlib import sha256
import xml.etree.ElementTree as ET
import time
import json
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "delta_sky_runs_20261230"
EXTRA = HERE.parent / "delta_sky_extra_20261230"
MODEL = "https://single-runs-api.open-meteo.com/v1/forecast"
NOAA = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/"
DATES = ["08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19"]
SAMPLES = {"09-18": [18, 336, 342], "11-19": [18, 330, 342]}
GFS = {"latitude": 38.10515, "longitude": -121.6032}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def get(path, url, limit, headers=None, where=None):
    if not path.exists():
        req = Request(
            url,
            headers={
                "User-Agent": "Sturgeon Delta research https://tripofisch.com/sturgeon/",
                **(headers or {}),
            },
        )
        with urlopen(req, timeout=28) as f:
            if where:
                assert f.status == 206 and f.headers["Content-Range"].startswith(
                    f"bytes {where}/"
                )
                assert f.headers["ETag"] == headers["If-Match"]
            else:
                assert f.status == 200
            raw = f.read(limit + 1)
        assert 0 < len(raw) <= limit
        with path.open("xb") as out:
            out.write(raw)
        time.sleep(0.20)
    return path.read_bytes()


def case(tag):
    assert tag in DATES
    directory = EXTRA if tag == "09-18" else BASE
    row = json.loads((directory / "driver.json").read_bytes())["coverage"][tag]
    issue = datetime.fromisoformat(row["origin"])
    cycle = datetime.fromisoformat(row["cycle"])
    assert issue == datetime.fromisoformat(
        "2026-" + tag + "T" + ("12" if tag == "11-19" else "08") + ":00:00+00:00"
    )
    assert cycle == issue.replace(hour=6 if tag == "11-19" else 0)
    return directory, issue, cycle


def parents(folder, tag):
    # Support the preceding partial average as well as the forecast target.
    # Require the native 3-hour boundary after the last requested interval.
    directory, issue, cycle = case(tag)
    prefix = cycle.strftime("%Y%m%d%H")
    native = next(
        x
        for x in json.loads((directory / "native.json").read_bytes())
        if x["cycle"] == cycle.isoformat()
    )
    atmosphere = next(
        x
        for x in json.loads((directory / "availability.json").read_bytes())["runs"]
        if x["run"] == cycle.isoformat()
    )
    stop = 348
    hours = list(range(1, 121)) + list(range(123, stop + 1, 3))
    metadata = {}
    surface = {}
    for kind, expected, start, suffix, url in [
        (
            "0p25",
            atmosphere["listing"],
            f"gfs.{cycle:%Y%m%d/%H}/atmos/gfs.t{cycle:%H}z.pgrb2.0p25.f",
            "",
            atmosphere["url"],
        ),
        (
            "surface",
            native["native_receipt"],
            f"gfs.{cycle:%Y%m%d/%H}/atmos/gfs.t{cycle:%H}z.sfluxgrbf",
            ".grib2",
            native["native_source"],
        ),
    ]:
        path = folder / (prefix + "-" + kind + ".xml")
        get(path, url, 300000)
        assert digest(path) == expected
        entries = {
            r.findtext("{*}Key"): r for r in ET.parse(path).findall("{*}Contents")
        }
        # The original listing stops at hour 342. The two next slots
        # bound late interpolation and carry their own publication receipts.
        more = folder / (prefix + "-" + kind + "-after.xml")
        follow = (
            NOAA
            + "?"
            + urlencode(
                {
                    "list-type": "2",
                    "prefix": start,
                    "start-after": start + "342" + suffix + ".idx",
                    "max-keys": 8,
                }
            )
        )
        get(more, follow, 20000)
        entries.update(
            {r.findtext("{*}Key"): r for r in ET.parse(more).findall("{*}Contents")}
        )
        stamps = []
        for h in hours:
            source = f"{start}{h:03}{suffix}"
            for extra in ["", ".idx"]:
                rec = entries[source + extra]
                published = datetime.fromisoformat(rec.findtext("{*}LastModified"))
                assert cycle <= published < issue and int(rec.findtext("{*}Size")) > 0
                stamps.append(published)
                if kind == "surface":
                    surface[(h, extra)] = (
                        NOAA + source + extra,
                        rec.findtext("{*}ETag"),
                    )
        metadata[kind] = dict(
            tail_url=follow,
            tail_sha256=digest(more),
            source=url,
            sha256=expected,
            receipts=len(stamps),
            through_h=stop,
            latest=max(stamps).isoformat(),
            margin_s=int((issue - max(stamps)).total_seconds()),
        )
    return metadata, surface


def extract(folder, run):
    url = (
        MODEL
        + "?"
        + urlencode(
            dict(
                run=f"{run:%Y-%m-%dT%H:%M}",
                **GFS,
                timezone="UTC",
                hourly="shortwave_radiation",
                models="gfs_global",
                elevation="nan",
                cell_selection="nearest",
                forecast_hours=346,
            )
        )
    )
    point = folder / f"{run:%Y%m%d%H}-sun.json"
    data = json.loads(get(point, url, 50000))
    assert (
        data["utc_offset_seconds"] == 0 and abs(data["latitude"] - 38.132126) < 0.0001
    )
    assert data["longitude"] == -121.640625
    assert data["hourly_units"]["shortwave_radiation"] == "W/m²"
    assert data["hourly"]["time"] == [
        f"{run + timedelta(hours=h):%Y-%m-%dT%H:%M}" for h in range(346)
    ]
    values = data["hourly"]["shortwave_radiation"]
    assert len(values) == 346
    return values, dict(
        source=url,
        sha256=digest(point),
        latitude=data["latitude"],
        longitude=data["longitude"],
        unit=data["hourly_units"]["shortwave_radiation"],
    )


def original(folder, cycle, sources, h, code="DSWRF"):
    idx = folder / f"{cycle:%Y%m%d%H}-{h:03}.surface.idx"
    url, etag = sources[h, ".idx"]
    lines = get(idx, url, 80000, {"If-Match": etag}).decode().splitlines()
    match = f":d={cycle:%Y%m%d%H}:{code}:surface:{h - 6}-{h} hour ave fcst:"
    selected = [(a, b) for a, b in zip(lines, lines[1:]) if match in a]
    assert h % 6 == 0 and len(selected) == 1
    first, after = [int(row.split(":")[1]) for row in selected[0]]
    size = after - first
    assert 0 < size <= 6_500_000
    field = folder / f"{cycle:%Y%m%d%H}-{h:03}-{code}.grib"
    src, tag = sources[h, ""]
    where = f"{first}-{after - 1}"
    raw = get(field, src, size, {"If-Match": tag, "Range": "bytes=" + where}, where)
    assert len(raw) == size and raw.startswith(b"GRIB") and raw.endswith(b"7777")
    return field, dict(
        source=src,
        index_row=selected[0][0],
        idx_sha256=digest(idx),
        sha256=digest(field),
        offset=first,
        bytes=size,
        etag=tag,
    )


def main(folder):
    assert not folder.is_relative_to(HERE.parents[2])
    for tag in DATES:
        _, issue, cycle = case(tag)
        _, sources = parents(folder, tag)
        series, rec = extract(folder, cycle)
        print(tag, len(series), series[18], series[342], rec["unit"], flush=True)
    for tag in ["09-18"] + [x for x in DATES if x != "09-18"]:
        _, issue, cycle = case(tag)
        _, sources = parents(folder, tag)
        for h in SAMPLES.get(tag, [18, 342]):
            _, record = original(folder, cycle, sources, h)
            print(tag, h, record["bytes"], flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    main(Path(sys.argv[1]).resolve())
