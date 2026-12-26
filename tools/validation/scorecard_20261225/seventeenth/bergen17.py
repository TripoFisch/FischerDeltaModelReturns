"""Independent six-minute level changes at Bergen Point West Reach."""

import json
from datetime import datetime, timedelta, timezone
from math import isfinite
from statistics import mean

from gates import read

URL = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&application=Sturgeon&begin_date=20121029&end_date=20121031&datum=MSL&station=8519483&time_zone=gmt&units=metric&format=json"


def extract():
    from support import DATA

    data = json.loads((DATA / "seventeenth/bergen.json").read_bytes())
    assert data["metadata"]["id"] == "8519483"
    rows = {
        datetime.strptime(r["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc): r
        for r in data["data"]
    }
    assert len(rows) == len(data["data"])
    start = datetime(2012, 10, 29, 6, tzinfo=timezone.utc)
    selected = [rows[start + timedelta(seconds=360 * i)] for i in range(421)]
    assert all(r["q"] == "v" and isfinite(float(r["v"])) for r in selected)
    return {
        "series": [float(r["v"]) for r in selected],
        "first": start.isoformat().replace("+00:00", "Z"),
        "step": 360,
        "source": URL,
        "datum": "MSL",
        "flags": [r["f"] for r in selected],
        "metadata": data["metadata"],
    }


def center(x):
    mu = mean(x)
    return [v - mu for v in x]


def check(scale, mode):
    rec = read("bergen")
    assert rec["source"] == URL and rec["datum"] == "MSL" and rec["step"] == 360
    assert rec["first"] == "2012-10-29T06:00:00Z"
    a, b = [read("routes_" + m + "_sandy_" + scale) for m in ("control", mode)]
    assert a["locations"] == b["locations"]
    series = [rec["series"], a["series"]["bergen"], b["series"]["bergen"]]
    assert all(len(x) == 421 and all(map(isfinite, x)) for x in series)
    y, x, z = map(center, series)

    def peak(v):
        return v.index(max(v))

    route = {}
    for k, (_, _, offset, bed, old) in a["locations"].items():
        u, v = a["series"][k], b["series"][k]
        assert offset < 500 and min(u) > old and min(v) > bed
        route[k] = [peak(u), peak(v), max(u), max(v), offset]
    return {
        "n": len(y),
        "index": list(map(peak, series)),
        "peak_above_mean_m": list(map(max, [y, x, z])),
        "rmse_m": [
            mean((i - j) ** 2 for i, j in zip(y, r, strict=True)) ** 0.5 for r in (x, z)
        ],
        "lag_min": [6 * (peak(r) - peak(y)) for r in (x, z)],
        "route": route,
    }


if __name__ == "__main__":
    from support import save

    save("bergen", extract())
