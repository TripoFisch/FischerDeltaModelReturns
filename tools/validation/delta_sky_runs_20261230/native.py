"""Native Gaussian-grid issue receipts and byte-range verification for GFS."""

from datetime import datetime, timedelta
import json
import math
from urllib.parse import urlencode
from urllib.request import urlopen, Request
import xml.etree.ElementTree as ET

import numpy as np
import rasterio
from scipy.special import roots_legendre

from availability import ISSUES, ROOT, HERE, S3, cycle, eligible, fetch, stamp
from single import single

LAT = np.rad2deg(np.arcsin(roots_legendre(1536)[0][::-1]))


def prefix(run):
    return f"gfs.{run:%Y%m%d/%H}/atmos/gfs.t{run:%H}z.sfluxgrbf"


def native(origin, stride=3):
    run = cycle(origin)
    name = prefix(run)
    url = S3 + "?" + urlencode({"list-type": "2", "prefix": name, "max-keys": 390})
    raw = fetch(url, f"{run:%Y%m%d%H}-surface.xml")
    receipts = {}
    for element in ET.fromstring(raw).findall("{*}Contents"):
        path = element.findtext("{*}Key")
        assert path.startswith(name)
        receipts[path[len(name) :]] = dict(
            at=element.findtext("{*}LastModified"), etag=element.findtext("{*}ETag")
        )
    good = {}
    for h in range(9, 343, stride):
        valid = run + timedelta(hours=h)
        if not origin < valid <= origin + timedelta(days=14):
            continue
        parts = (f"{h:03}.grib2", f"{h:03}.grib2.idx")
        if all(
            k in receipts and datetime.fromisoformat(receipts[k]["at"]) < origin
            for k in parts
        ):
            good[h] = [receipts[k] for k in parts]
    return url, stamp(raw), good


def message(run, h, receipt, code, layer):
    """Never read more than one indexed GRIB message at a time."""
    src = S3 + prefix(run) + f"{h:03}.grib2"
    idx = fetch(
        src + ".idx",
        f"{run:%Y%m%d%H}-{h:03}.surface.idx",
        80000,
        headers={"If-Match": receipt[1]["etag"]},
    )
    rows = idx.decode().splitlines()
    lead = (
        f"{((h - 1) // 6) * 6}-{h} hour ave fcst"
        if code == "TCDC"
        else f"{h} hour fcst"
    )
    match = [
        (a, b)
        for a, b in zip(rows, rows[1:])
        if f":d={run:%Y%m%d%H}:{code}:{layer}:{lead}:" in a
    ]
    assert len(match) == 1, (code, match)
    first, after = [int(row.split(":")[1]) for row in match[0]]
    size = after - first
    assert 0 < size < 6_500_000
    out = ROOT / f"{run:%Y%m%d%H}-{h:03}-{code}.surface.grib"
    if not out.exists():
        headers = {
            "Range": f"bytes={first}-{after - 1}",
            "If-Match": receipt[0]["etag"],
        }
        with urlopen(Request(src, headers=headers), timeout=34) as f:
            assert f.status == 206 and f.headers["Content-Range"].startswith(
                f"bytes {first}-{after - 1}/"
            )
            assert f.headers["ETag"] == receipt[0]["etag"]
            raw = f.read(size + 1)
            assert len(raw) == size
            out.write_bytes(raw)
    raw = out.read_bytes()
    assert len(raw) == size and raw[:4] == b"GRIB" and raw[-4:] == b"7777"
    with rasterio.io.MemoryFile(raw) as mf, mf.open() as ds:
        tags = ds.tags(1)
        assert ds.shape == (1536, 3072) and ds.count == 1 and abs(ds.bounds.left) < 0.1
        assert (
            int(tags["GRIB_REF_TIME"]) == run.timestamp()
            and int(tags["GRIB_VALID_TIME"]) == run.timestamp() + 3600 * h
        )
        assert tags["GRIB_ELEMENT"] == code
        if code != "TCDC":
            assert int(tags["GRIB_FORECAST_SECONDS"]) == 3600 * h
        # The Gaussian latitude spacing is not exactly affine. Derive row and
        # column from the Gaussian roots and east-positive longitude increment.
        j = 442
        i = 2034
        assert abs(LAT[j] - 38.132126) < 0.0001 and i * 360 / 3072 - 360 == -121.640625
        value = float(ds.read(1)[j, i])
        assert math.isfinite(value)
    return dict(
        code=code,
        h=h,
        value=value,
        unit=tags["GRIB_UNIT"],
        offset=first,
        bytes=size,
        sha256=stamp(raw),
        idx_sha256=stamp(idx),
        source=src,
        metadata=receipt,
    )


def main():
    reports = []
    for origin in ISSUES:
        run = cycle(origin)
        data, _, _ = single(origin)
        url, digest, bins = native(origin)
        _, _, main, _ = eligible(origin)
        assert (
            abs(data["latitude"] - LAT[442]) < 0.0001
            and data["longitude"] == -121.640625
        )
        support = sorted(set(bins) & set(main))
        summary = dict(
            issue=origin.isoformat(),
            cycle=run.isoformat(),
            native_source=url,
            native_receipt=digest,
            valid_steps=len(support),
            missing_slots=sorted(set(range(9, 343, 3)) - set(support)),
            latest_publication=max(s["at"] for h in support for s in bins[h]),
            checks=[],
        )
        print(origin, len(support), summary["latest_publication"], flush=True)
        for h in (18, 342):
            if h not in support:
                continue
            sample = message(run, h, bins[h], "TMP", "2 m above ground")
            assert sample["unit"] == "[C]"
            sample["point_c"] = data["hourly"]["temperature_2m"][h]
            sample["delta_c"] = sample["point_c"] - sample["value"]
            summary["checks"].append(sample)
            print(h, sample["delta_c"], flush=True)
        reports.append(summary)
    (HERE / "native.json").write_text(
        json.dumps(reports, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
