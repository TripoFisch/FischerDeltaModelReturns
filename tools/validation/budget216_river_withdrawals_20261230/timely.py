"""Stop before scoring when monthly Sacramento diversions are not available."""

import json
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from ledger_cases import MODES, hourly, receipt, transit, travel
from source_case import HOUR, PREFIX, connect, frame, issues, load_window, output

ZONE = ZoneInfo("America/Los_Angeles")
SOURCE = Path(__file__).with_name("documents.json")


def local_bounds(month):
    d = datetime.fromisoformat(month + "-01").replace(tzinfo=ZONE)
    if not 8 <= d.month <= 12 or d.year != 2026:
        raise ValueError("Outside screened months")
    b = d.replace(month=d.month + 1) if d.month < 12 else d.replace(year=2027, month=1)
    return int(d.timestamp()), int(b.timestamp())


def allowed(r):
    return (
        r["kind"] == "river_diversion"
        and r["source"] == "Sacramento River"
        and r["status"] in ("measured", "preliminary")
        and r["unit"] == "acre-ft"
    )


def alignment(hours, table):
    screen = {}
    for month, n in sorted(hours.items()):
        start, end = local_bounds(month)
        values = [row["months"].get(month) for row in table if allowed(row)]
        count = (end - start) // 3600
        screen[month] = {
            "paired": int(n),
            "month_hours": count,
            "measured_fraction": n / count,
            "eligible_series": sum(v is not None for v in values),
            "eligible": n >= 0.8 * count
            and len(values) > 0
            and all(v is not None for v in values),
        }
    return screen


def masks(database):
    r = receipt()
    route = r["network"]["routes"]["colusa"]
    valid = set()
    with closing(connect(database)) as db:
        for d, t in issues().items():
            x = frame(load_window(db, d, receipt=r), t)
            valid_hours = np.isfinite(hourly(x[route["target"]]))
            for site, m in route["dist_m"].items():
                for mode in MODES:
                    q, _ = transit(hourly(x[site]), travel(m, mode))
                    valid_hours &= np.isfinite(q)
            for j in np.flatnonzero(valid_hours[PREFIX:]):
                stamp = t + int(j) * HOUR + HOUR // 2
                if stamp in valid:
                    raise ValueError("Overlapping target months")
                valid.add(stamp)
    return valid


def report(database):
    from collections import Counter

    hours = masks(database)
    months = Counter(
        datetime.fromtimestamp(t, UTC).astimezone(ZONE).strftime("%Y-%m") for t in hours
    )
    report = alignment(months, json.loads(SOURCE.read_bytes())["tables"])
    if any(z["eligible"] for z in report.values()):
        raise ValueError("Re-evaluate missing-data stop")
    return report


if __name__ == "__main__":
    import sys

    result = report(Path(sys.argv[1]))
    output(result, sys.argv[2])
    print(result)
