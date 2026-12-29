"""Keep response metadata and all measurements, including unused values."""

import gzip
import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from collect_source import CHALLENGE, DEV, FIT, HERE, RAW, batches, read, save


def autumn(y):
    t = datetime(y, 11, 1)
    return t + timedelta(days=(6 - t.weekday()) % 7)


def preserve(y):
    stats = read(f"source-{y}.json")
    results = {}
    path = HERE / f"raw-{y}.zip"
    with ZipFile(path, "w") as archive:
        for k, src, sites, sensor, dur in batches(y):
            content = gzip.decompress((RAW / (k + ".json.gz")).read_bytes())
            record = stats["receipts"][k]
            import hashlib

            assert hashlib.sha256(content).hexdigest() == record["sha256"]
            archive.writestr(
                ZipInfo(k + ".json"),
                content,
                compress_type=ZIP_DEFLATED,
                compresslevel=6,
            )
            rows = json.loads(content)
            differ = sum(r["date"] != r["obsDate"] for r in rows)
            units = Counter(r["units"] for r in rows)
            info = results[k] = {
                "duration": dur,
                "sensor": sensor,
                "date_difference": differ,
                "units": dict(units),
            }
            for site in sites:
                raw = [r["date"] for r in rows if r["stationId"] == site]
                if not raw:
                    continue
                parse = lambda s: datetime.strptime(s, "%Y-%m-%d %H:%M")
                first, final = min(map(parse, raw)), max(map(parse, raw))
                entry = info[site] = {
                    "first": first.isoformat(),
                    "last": final.isoformat(),
                    "offset": (first - datetime.fromisoformat(k[:10])).total_seconds()
                    / 3600,
                }
                start = autumn(y)
                if first <= start and final > start + timedelta(days=1):
                    sampled = [
                        t.hour
                        for t in map(parse, raw)
                        if t.date() == start.date() and t.minute == 0
                    ]
                    entry["hours"] = len(sampled)
                    entry["distinct"] = len(set(sampled))
    save(f"clocks-{y}.json", results)


def restore(y):
    from source_hours import unpack

    RAW.mkdir(exist_ok=True)
    with ZipFile(HERE / f"raw-{y}.zip") as archive:
        for k, *_ in batches(y):
            content = archive.read(k + ".json")
            (RAW / (k + ".json.gz")).write_bytes(gzip.compress(content, mtime=0))
    unpack(y)


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["development"]:
        for year in (*FIT, DEV):
            preserve(year)
    elif sys.argv[1:] == ["challenge"]:
        from freeze_source import verify

        verify()
        for year in CHALLENGE:
            preserve(year)
    elif sys.argv[1:] == ["rebuild"]:
        for year in (*FIT, DEV, *CHALLENGE):
            restore(year)
    else:
        raise ValueError("Specify development, challenge or rebuild.")
