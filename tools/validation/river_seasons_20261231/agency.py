"""Retrieve the fixed monthly sample of published deterministic river forecasts."""
import datetime as dt
from email.utils import parsedate_to_datetime
import hashlib
import io
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from zipfile import ZipFile, BadZipFile

INDEX = "https://www.cnrfc.noaa.gov/deterministicHourlyProductCSV.php"
ROOT = "https://www.cnrfc.noaa.gov/csv/"
GROUPS = ("UpperSacramento", "LowerSacramento", "FeatherYuba", "SanJoaquin", "N_SanJoaquin", "CachePutah")
TAGS = ["20251208"] + [f"2026{m:02d}08" for m in range(1, 12)] + ["20261128", "20261129", "20261130"]


def issues():
    days = set()
    for value in TAGS:
        d = dt.datetime.strptime(value, "%Y%m%d").date()
        days.update((d, d-dt.timedelta(days=1)))
    for d in sorted(days, reverse=True):
        tag = d.strftime("%Y%m%d12")
        for group in GROUPS:
            yield tag, group


def request(tag, group):
    filename = f"{tag}_{group}_csv_export"
    url = ROOT + filename + ".zip"
    record = dict(url=url, issue=tag, group=group, retrieved=int(time.time()))
    stamp = dt.datetime.strptime(tag, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc)
    try:
        req = Request(url, headers={"User-Agent": "Sturgeon/2.1.6 monthly river verification"})
        with urlopen(req, timeout=20) as response:
            if response.geturl() != url or response.status != 200:
                raise ValueError("unverified source")
            modified = int(parsedate_to_datetime(response.headers.get("Last-Modified", "")).timestamp())
            data = response.read(2_000_001)
            if not stamp.timestamp() <= modified <= stamp.timestamp()+43200:
                raise ValueError("provider clock outside published window")
            if len(data) > 2_000_000:
                raise ValueError("bad size")
            with ZipFile(io.BytesIO(data)) as archive:
                if archive.namelist() != [filename + ".csv"] or archive.infolist()[0].file_size > 8000000:
                    raise ValueError("unexpected member")
                if archive.testzip() is not None:
                    raise ValueError("ZIP checksum")
        record.update(modified=modified, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        return record, data
    except HTTPError as error:
        if error.code in (403, 429, 503):
            raise
        record["error"] = f"HTTP {error.code}"
    except (ValueError, OSError, BadZipFile, URLError) as error:
        record["error"] = str(error)[:120]
    return record, None


def run(destination, limit):
    destination.mkdir(exist_ok=True)
    if destination.is_symlink():
        raise ValueError("invalid storage")
    fetched = 0
    failures = 0
    for tag, group in issues():
        path = destination / f"{tag}_{group}.zip"
        meta = path.with_suffix(".json")
        if meta.exists():
            item = json.loads(meta.read_bytes())
            if item.get("sha256") and hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError("existing issue has changed")
            continue
        if fetched >= limit:
            break
        if fetched:
            time.sleep(5)
        row, data = request(tag, group)
        if data is not None:
            with path.open("xb") as stream:
                stream.write(data)
        with meta.open("x") as f:
            json.dump(row, f, sort_keys=True)
        print(tag, group, row.get("error", row.get("bytes")), flush=True)
        fetched += 1
        failures = failures + 1 if data is None else 0
        if failures >= 6:
            raise RuntimeError("stop after six consecutive misses")


if __name__ == "__main__":
    run(Path(sys.argv[1]), int(sys.argv[2]))
