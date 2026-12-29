"""Bounded public NOAA snapshots. No API access except explicit collection."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import sys
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from collect_strait import GET, LEVELS
from fdmr_adapters.gefs import source_url
from support_strait import timestamp

ST = Path(os.environ["ST"])
RAW = ST / "raw"
WX = ST / "pressure"
COAST = ("9416841", "9413450", "9412110")
SITES = (*LEVELS, *COAST)
BAR = ("9414290", *COAST)
H = 3600
DAYS = tuple(
    (dt.date(2021, 1, 5) + dt.timedelta(days=21 * i)).strftime("%Y%m%d")
    for i in range(14)
)
LEADS = tuple(range(0, 349, 12))
assert DAYS[-1] == "20211005"
PUBLIC_S3 = "https://noaa-gefs-pds.s3.amazonaws.com/"
ALLOWANCE = 105_000_000


def sha(buf):
    return hashlib.sha256(buf).hexdigest()


def retrieve(name, url, interval=None):
    assert name.replace("-", "").isalnum()
    met = url.startswith(PUBLIC_S3)
    assert met or (url.startswith(GET) and interval is None)
    cache = WX if met else RAW
    path = cache / name
    note = cache / (name + ".stamp")
    gap = cache / (name + ".missing")
    if note.exists():
        receipt = json.loads(note.read_bytes())
        x = path.read_bytes()
        assert (
            receipt["sha256"] == sha(x)
            and receipt["url"] == url
            and receipt["interval"] == interval
        )
        return x, receipt
    if gap.exists():
        raise LookupError(gap.name)
    assert not path.exists()
    if "fetch" not in sys.argv:
        raise FileNotFoundError(path.name)
    limit = 1_000_000 if met else 5_000_000
    if met:
        taken = sum(p.stat().st_size for p in WX.iterdir())
        if taken + limit > ALLOWANCE:
            raise RuntimeError("GEFS allowance exhausted")
    headers = {"User-Agent": "Sturgeon-2.1.3-coastal-research"}
    if interval is not None:
        lo, hi = interval
        assert lo >= 0 and (hi is None or 0 < hi - lo < limit)
        headers["Range"] = f"bytes={lo}-" + (str(hi - 1) if hi else "")
    values = {"name": name, "url": url, "interval": interval}
    error = None
    for ix in range(2):
        time.sleep((0.55 if met else 0.85) + 4 * ix)
        try:
            with urlopen(Request(url, headers=headers), timeout=35) as response:
                data = response.read(limit + 1)
                modified = response.headers.get("Last-Modified")
                assert 0 < len(data) <= limit
                if met:
                    timestamp_modified = int(
                        parsedate_to_datetime(modified).timestamp()
                    )
                    if interval is not None:
                        assert response.status == 206
                        locations, full = response.headers["Content-Range"].split("/")
                        end = hi if hi else int(full)
                        assert (
                            locations == f"bytes {lo}-{end - 1}"
                            and len(data) == end - lo
                        )
                    else:
                        assert response.status == 200
                else:
                    timestamp_modified = None
                    if error_body := json.loads(data).get("error"):
                        values["problem"] = str(error_body)
                        gap.write_text(json.dumps(values))
                        raise LookupError(name)
                values.update(
                    sha256=sha(data),
                    bytes=len(data),
                    last_modified=timestamp_modified,
                    collected=dt.datetime.now(dt.UTC).isoformat(),
                )
                path.write_bytes(data)
                note.write_text(json.dumps(values))
                return data, values
        except HTTPError as exc:
            if exc.code == 429:
                raise RuntimeError("Service limit reached. Halt collection.") from exc
            error = str(exc)
            if exc.code in (403, 404):
                break
        except OSError as exc:
            error = str(exc)
    values["problem"] = error
    gap.write_text(json.dumps(values))
    raise LookupError(f"{name} {error}")


def stamp(seconds):
    return dt.datetime.fromtimestamp(seconds, dt.UTC).strftime("%Y%m%d %H:%M")


def coops(site, product, start, stop):
    assert site in SITES and "20200101" <= start[:8] <= stop[:8] <= "20211019"
    args = {
        "application": "Sturgeon_research",
        "station": site,
        "product": product,
        "begin_date": start,
        "end_date": stop,
        "format": "json",
        "time_zone": "gmt",
        "units": "metric",
    }
    if product == "predictions":
        args["interval"] = "h"
    if product != "air_pressure":
        args["datum"] = "MLLW"
    return GET + urlencode(args)


def inputs():
    # Two calendar blocks avoid a leap-year upper bound. Include support
    # before the first 2021 start with no duplicated station observation.
    for site in SITES:
        for label, start, stop in (
            ("training", "20200101", "20201227"),
            ("later", "20201228", "20211019"),
        ):
            yield f"{site}-{label}", coops(site, "hourly_height", start, stop)
        yield f"{site}-tide", coops(site, "predictions", "20201228", "20211019")
    for day in DAYS:
        issue = timestamp(day) + 9 * H
        for site in BAR:
            yield (
                f"{day}-{site}",
                coops(
                    site, "air_pressure", stamp(issue - 77 * H + 360), stamp(issue - H)
                ),
            )


def bounds(day, lead):
    assert day in DAYS and lead in LEADS
    member = source_url(timestamp(day), "c00", max(12, lead))
    if lead == 0:
        member = member[:-3] + "000"
    label = f"{day}-{lead}"
    idx, header = retrieve(label + "-idx", member + ".idx")
    lines = [line.split(":") for line in idx.decode("ascii").splitlines()]
    (pos,) = [k for k, r in enumerate(lines) if r[3:5] == ["PRMSL", "mean sea level"]]
    first = int(lines[pos][1])
    after = int(lines[pos + 1][1]) if pos + 1 < len(lines) else None
    raw, body = retrieve(label + "-p", member, [first, after])
    assert (
        raw[:4] == b"GRIB"
        and raw[-4:] == b"7777"
        and int.from_bytes(raw[8:16], "big") == len(raw)
    )
    return raw, max(header["last_modified"], body["last_modified"])


def main():
    for folder in (RAW, WX):
        folder.mkdir(exist_ok=True)
    action = sys.argv[-1]
    if action == "probe":
        for key, url in list(inputs())[:3]:
            data, _ = retrieve(key, url)
            print(key, len(data))
        for lead in [0, 348]:
            buf, last = bounds(DAYS[0], lead)
            print(lead, len(buf), "lag h", (last - timestamp(DAYS[0])) / H)
    elif action == "stations":
        for key, url in inputs():
            try:
                blob, _ = retrieve(key, url)
                print(key, len(blob), flush=True)
            except LookupError as exc:
                print(key, str(exc), flush=True)
    elif action == "gefs":
        for day in DAYS:
            for h in LEADS:
                try:
                    bounds(day, h)
                except LookupError as exc:
                    print(day, h, str(exc), flush=True)
                    break
            print(day, sum(p.stat().st_size for p in WX.iterdir()), flush=True)
    else:
        raise ValueError("Specify probe, stations or gefs")


if __name__ == "__main__":
    main()
