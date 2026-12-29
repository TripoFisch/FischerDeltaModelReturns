"""A separate cap and receipt for the three unrequested Wednesday weather files."""

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from seasonal_inputs import DATES, HERE, get_weather, lock, put, read, sha

DAYS = tuple(DATES[-2:])
LATE = "10-35"
ORDER = ((DAYS[0], LATE), (DAYS[1], "1-10"), (DAYS[1], LATE))
LIMIT = 350000000
STORE = HERE / "wednesday"


def source(date, period):
    assert date in DAYS
    assert datetime.strptime(date, "%Y%m%d%H").weekday() == 2
    assert (date, period) in ORDER
    with patch.multiple(get_weather, STORE=STORE, DATES=DAYS, NAMES=("1-10", LATE)):
        return get_weather.path(date, period)


def main():
    assert sys.argv[1:] in (["--registered"], ["--replay"])
    live = sys.argv[1] == "--registered"
    src = read("weather")
    key = lock("additional.sha256")
    assert len(src["files"]) == 6 and src["files"][-1]["status"] == 404
    assert src["files"][4]["private"] == DAYS[0] + "_1-10.grib2"
    assert src["files"][4]["complete"]
    assert LIMIT == src["cap"]
    used = src["bytes"]
    assert used == sum(v["bytes"] for v in src["files"])
    report = {"identity": key, "first_archive_bytes": used, "cap": LIMIT, "files": []}
    assert not Path("additional.json").exists()
    if live:
        STORE.mkdir(exist_ok=False)
    for date, period in ORDER:
        url, path, receipt = source(date, period)
        assert url not in {v["url"] for v in src["files"]}
        if live:
            if report["files"]:
                time.sleep(3)
            t = datetime.now(UTC)
            assert (
                t.strftime("%Y-%m-%d") == "2026-12-29"
                and t.hour == 12
                and 20 <= t.minute < 45
            )
            assert not (path.exists() or receipt.exists())
            with patch.multiple(
                get_weather,
                STORE=STORE,
                DATES=DAYS,
                NAMES=("1-10", LATE),
                lock=lambda _: key,
            ):
                item = get_weather.fetch(date, period, LIMIT - used)
        else:
            item = json.loads(receipt.read_bytes())
        assert item["url"] == url and item["identity"] == key
        used += item["bytes"]
        assert used <= LIMIT
        report["files"].append(item)
        if not item["complete"]:
            break
        assert sha(path.read_bytes()) == item["sha256"]
    report["cumulative_bytes"] = used
    put(Path("additional.json"), report)


if __name__ == "__main__":
    main()
