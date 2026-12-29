"""Meter, rule-limit and schedule-point archives. No as-of assumption for event records."""

import json
import sys
from collections import Counter
from urllib.parse import urlencode

from orders_source import CDEC, get, save


def source(group, key, sites, sensors, duration, start, end):
    assert start[:4] != "2025" and end[:4] != "2025" and start < end
    suffix = urlencode(
        {
            "Stations": sites,
            "SensorNums": sensors,
            "dur_code": duration,
            "Start": start,
            "End": end,
        },
        safe=",",
    )
    name = group + "-" + key
    path, meta = get(name, CDEC + "req/JSONDataServlet?" + suffix)
    rows = json.loads(path.read_bytes())
    assert all(
        r["stationId"] in sites.split(",")
        and str(int(r["SENSOR_NUM"])) in sensors.split(",")
        and r["durCode"] == duration
        for r in rows
    )
    counts = Counter((r["stationId"] + str(r["SENSOR_NUM"])) for r in rows)
    return rows, {**meta, "file": path.name, "rows": dict(counts)}


def pilot():
    out = {}
    for station, codes, d in (
        ("KES", "7", "E"),
        ("SHA", "94,200,15,76,23", "D"),
        ("SHA,KES", "15,76,23", "H"),
    ):
        start, end = (
            ("2023-11-01", "2024-04-01") if d == "E" else ("2024-01-27", "2024-02-03")
        )
        rows, out[d] = source("pilot", d, station, codes, d, start, end)
        print(d, out[d]["rows"], flush=True)
        if rows:
            print(rows[0], rows[-1])
        if d == "E":
            print("differ", sum(r["date"] != r["obsDate"] for r in rows))
    save("pilot", out)


if __name__ == "__main__":
    if sys.argv[1:] == ["pilot"]:
        pilot()

PANEL = {
    "nov": ["2024-10-01", "2024-12-12"],
    "early": ["2022-10-01", "2023-03-08"],
    "wet": ["2023-10-01", "2024-03-08"],
    "new": ["2026-01-02", "2026-03-08"],
}
HOURS = {
    "nov": "2024-10-27",
    "early": "2022-12-20",
    "wet": "2023-11-20",
    "new": "2026-01-02",
}


def group(k):
    from datetime import date, timedelta

    if k == "new":
        from seal_orders import check

        check()
    if k == "fit":
        for y in range(2018, 2023):
            q = {}
            for s, c in (("SHA", "6,15,76,23,94,200"), ("KES", "6,15,76,23")):
                _, q[s] = source(
                    f"fit{y}", s, s, c, "D", f"{y - 1}-10-01", f"{y}-03-20"
                )
            save(f"fit-{y}", q)
            print(y, {s: q[s]["rows"] for s in q}, flush=True)
        return
    start, end = PANEL[k]
    q = {}
    for s, c in (("SHA", "6,15,76,23,94,200"), ("KES", "6,15,76,23")):
        _, q[s] = source(k, s, s, c, "D", start, end)
    _, q["event"] = source(k, "schedule", "KES", "7", "E", start, end)
    d = date.fromisoformat(HOURS[k])
    final = date.fromisoformat(end)
    while d < final:
        j = min(d + timedelta(days=40), final)
        for sites, code in (("SHA,KES", "15,76,23"), ("KWK,BND,COL,WLK", "20")):
            if sites.startswith("KWK") and k != "new":
                continue
            key = sites[:3] + d.isoformat()
            _, q[key] = source(k, key, sites, code, "H", d.isoformat(), j.isoformat())
            print(k, key, q[key]["rows"], flush=True)
        d = j
    save("water-" + k, q)


if __name__ == "__main__" and sys.argv[1] != "pilot":
    for k in sys.argv[1:]:
        group(k)
