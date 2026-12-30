"""Check GPS timing separately from the terrain comparison."""

from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import sys
import json
import numpy as np
from sources216 import CACHE, digest, read, report, HERE
from state216 import URL
from comparison216 import ZONES, clock

DAY = "2019-03-12"
LINK = URL + urlencode(
    dict(Stations="YBY", SensorNums=1, dur_code="E", Start=DAY, End="2019-03-13")
)
STORE = CACHE / "flightday.json"


def utc(a):
    # GPS adjusted standard time in LAS 1.4. From 2017-01-01 UTC,
    # GPS minus UTC is 18 seconds over the declared acquisition interval.
    t = datetime(1980, 1, 6, tzinfo=timezone.utc) + timedelta(
        seconds=float(a) + 1e9 - 18.0
    )
    assert (
        datetime(2018, 8, 3, tzinfo=timezone.utc)
        <= t
        < datetime(2019, 3, 13, tzinfo=timezone.utc)
    )
    return t


def acquire():
    if not STORE.exists():
        from cloud216 import data

        seen = set()
        for _, points in data():
            each = points.gps_time
            seen |= {
                utc(each.min()).date().isoformat(),
                utc(each.max()).date().isoformat(),
            }
        assert seen == {DAY}
        with urlopen(
            Request(LINK, headers={"User-Agent": "Sturgeon educational hydrology"}),
            timeout=18,
        ) as f:
            assert f.url == LINK
            raw = f.read(250000)
        assert len(raw) < 250000
        values = json.loads(raw)
        assert all(r["stationId"] == "YBY" for r in values)
        with STORE.open("xb") as file:
            file.write(raw)
    print(len(read(STORE)))


if __name__ == "__main__" and "fetch" in sys.argv:
    acquire()


def assess():
    from cloud216 import point_groups
    from geometry216 import relief

    flat = (np.rint(relief()["median"] * 100) == 389).ravel()
    vals = list(point_groups())
    k, z, cl, gps, strip = (
        np.concatenate([r[j] for r in vals]) for j in (2, 3, 4, 5, 6)
    )
    zero = read(HERE / "reference.json")["forward"]["usgs"]["converted_m"]
    out = dict(
        survey=digest(HERE / "cloud.json"),
        stage_input=digest(STORE),
        source=LINK,
        zero_m=zero,
        time_range=[utc(gps.min()).isoformat(), utc(gps.max()).isoformat()],
        strips={},
        paired=[],
    )
    assert all(v[:10] == DAY for v in out["time_range"])
    heights = {}
    for unit in np.unique(strip):
        use = (strip == unit) & (cl == 9)
        eligible = use & flat[k]
        note = out["strips"][str(unit)] = dict(
            all_water=int(use.sum()), on_shelf=int(eligible.sum())
        )
        if eligible.sum() < 100:
            continue
        p = k[eligible]
        h = z[eligible]
        t = gps[eligible]
        mid = utc(np.median(t))
        note.update(
            n_heights=len(np.unique(h)),
            n_cells=len(np.unique(p)),
            utc_min=utc(t.min()).isoformat(),
            utc_max=utc(t.max()).isoformat(),
            utc_middle=mid.isoformat(),
            p05_50_95_m=np.percentile(h, [5, 50, 95]).tolist(),
            clocks={},
        )
        parts = np.bincount(p, minlength=len(flat))
        full = np.bincount(p, weights=h, minlength=len(flat))
        heights[str(unit)] = np.where(parts > 0, full / np.maximum(parts, 1), np.nan)
        for label, zone in ZONES.items():
            row = clock(read(STORE), zone, mid)
            if row["supported"]:
                level = zero + 0.3048 * row["value"]
                row.update(
                    surface_m=level,
                    minus_grid_m=level - 3.89,
                    water_minus_station_m=float(np.median(h) - level),
                )
            note["clocks"][label] = row
    from itertools import combinations

    for a, b in combinations(heights, 2):
        delta = heights[a] - heights[b]
        ok = delta[np.isfinite(delta)]
        if len(ok):
            out["paired"].append(
                dict(
                    a=a,
                    b=b,
                    n=len(ok),
                    median_abs_m=float(np.median(abs(ok))),
                    p05_50_95_m=np.percentile(ok, [5, 50, 95]).tolist(),
                )
            )
    out["multiple"] = len(heights) > 1
    out["varying"] = sum(row.get("n_heights", 0) > 1 for row in out["strips"].values())
    return out


if __name__ == "__main__" and "fetch" not in sys.argv:
    assert __debug__
    result = assess()
    print(result)
    report(result, "flight")
