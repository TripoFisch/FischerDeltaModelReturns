"""Capture the fixed GEFS control messages. Keep incomplete receipts separate."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path
import threading
import time

from fdmr_adapters.gefs import source_url

H = 3600
MONTHS = (3, 5, 7, 10)
DAYS = (1, 7, 13)
LEADS = tuple(range(6, 355, 6))
CLIENT = threading.local()


def cycles(year=2026):
    assert year in (2023, 2026)
    for month in MONTHS if year == 2026 else (7, 10):
        for day in DAYS:
            yield int(datetime(year, month, day, 3, tzinfo=timezone.utc).timestamp())


def date(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y%m%d")


def location(root, origin, lead):
    return root / "grib" / date(origin) / f"f{lead:03d}"


def bounds(data, issue, lead):
    if not 0 < len(data) <= 256000:
        raise ValueError("Invalid GEFS index size")
    rows = data.decode("ascii").splitlines()
    offsets = [int(x.split(":")[1]) for x in rows]
    if offsets != sorted(set(offsets)):
        raise ValueError("Out of order messages")
    field = f":d={date(issue)}12:TMP:2 m above ground:{lead} hour fcst:ENS=low-res ctl"
    candidates = [i for i, row in enumerate(rows) if row.strip().endswith(field)]
    if len(candidates) != 1 or candidates[0] + 1 >= len(rows):
        raise ValueError("No unique indexed control")
    i = candidates[0]
    if not 0 < offsets[i + 1] - offsets[i] <= 2000000:
        raise ValueError("Unexpected temperature length")
    return offsets[i], offsets[i + 1]


def fetch(url, start=None, stop=None):
    import requests

    if not hasattr(CLIENT, "session"):
        CLIENT.session = requests.Session()
    headers = {"Accept-Encoding": "identity"}
    if start is not None:
        headers["Range"] = f"bytes={start}-{stop - 1}"
    with CLIENT.session.get(url, headers=headers, timeout=(12, 22), stream=True) as r:
        r.raise_for_status()
        if start is not None:
            if r.status_code != 206 or not r.headers.get("Content-Range", "").startswith(
                f"bytes {start}-{stop - 1}/"
            ):
                raise ValueError("GEFS byte range was not honored")
            size = stop - start
        else:
            if r.status_code != 200:
                raise ValueError("Missing GEFS index")
            size = 256000
        data = r.raw.read(size + 1)
        if not 0 < len(data) <= size or (start is not None and len(data) != size):
            raise ValueError("Bad length")
        modified = int(parsedate_to_datetime(r.headers["Last-Modified"]).timestamp())
        return data, dict(modified=modified, retrieved=int(time.time()), sha256=sha256(data).hexdigest())


def record(root, origin, lead):
    folder = location(root, origin, lead)
    if (folder / "receipt.json").is_file():
        return "already captured"
    folder.mkdir(parents=True, exist_ok=True)
    issue = origin - 15 * H
    url = source_url(issue, "c00", lead)
    for attempt in range(3):
        try:
            idx, index = fetch(url + ".idx")
            start, stop = bounds(idx, issue, lead)
            message, field = fetch(url, start, stop)
            if message[:4] != b"GRIB" or message[-4:] != b"7777":
                raise ValueError("Bad frame")
            for name, data in (("index.idx", idx), ("temperature.grib2", message)):
                path = folder / name
                if path.exists():
                    if path.read_bytes() != data:
                        raise ValueError("Existing partial data differs")
                else:
                    with path.open("xb") as f:
                        f.write(data)
            detail = dict(lead=lead, index=index, field=field, range=[start, stop], url=url)
            with (folder / "receipt.json").open("x", encoding="utf8") as f:
                json.dump(detail, f)
            return "on time" if max(index["modified"], field["modified"]) <= origin else "late"
        except Exception as e:
            if attempt == 2:
                return f"{date(origin)}/{lead}: {type(e).__name__} {e}"
            time.sleep(1 + attempt)


def collect(folder, probe=False, year=2026):
    from collections import Counter

    with ThreadPoolExecutor(max_workers=5) as pool:
        for origin in cycles(year):
            leads = LEADS if not probe else (6, 354)
            counts = Counter(pool.map(lambda lead: record(folder, origin, lead), leads))
            print(date(origin), dict(counts.most_common(4)), flush=True)
            if probe or not any(k in counts for k in ("already captured", "on time", "late")):
                break


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--probe", action="store_true")
    p.add_argument("--year", type=int, choices=(2023, 2026), default=2026)
    a = p.parse_args()
    collect(a.folder, a.probe, a.year)
