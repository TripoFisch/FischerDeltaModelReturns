"""Verification-only. Never import these measurements into a driver."""

from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import fmean
import sqlite3
import sys

from availability import HERE, ROOT, ISSUES, stamp
from fdmr_runner import delta
from fdmr_adapters import noaa_weather

FIELDS = ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
RANGE = {
    "air_temperature": (-60, 60),
    "dew_point": (-75, 50),
    "wind_speed": (0, 80),
    "cloud_cover": (0, 1),
}
GROUPS = [(0, 48), (48, 120), (120, 168), (168, 336), (0, 336)]
CFG = Path("regions/sf-bay-delta")


def values(db, station, field, t0, t1):
    # GHCNh and NWS report the same airport. Use one observation per station
    # and timestamp, with the runner's precedence for duplicate times.
    data = {}
    for src in ("ghcnh", "nws", "ndbc"):
        if src not in station:
            continue
        rows = db.execute(
            """SELECT s.unit,o.t,o.value FROM series s JOIN obs o ON o.series_id=s.id
                        WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=?
                        AND o.value IS NOT NULL ORDER BY o.t""",
            (src, station[src], field, t0, t1),
        )
        for unit, t, v in rows:
            assert unit == noaa_weather.UNITS[field], (src, field, unit)
            lo, hi = RANGE[field]
            if lo <= v <= hi:
                data[t] = v
    return data


def points(raw, time):
    return [v for t, v in raw.items() if abs(t - time) <= 1800]


def score(data):
    if not data:
        return dict(n=0)
    errors = [forecast - measured for forecast, measured in data]
    return dict(
        n=len(data),
        bias=fmean(errors),
        mae=fmean(abs(v) for v in errors),
        rmse=math.sqrt(fmean(e * e for e in errors)),
    )


def report(records):
    out = {}
    for lo, hi in GROUPS:
        slots = [r for r in records if lo < r["lead"] <= hi]
        matches = [r for r in slots if len(r["stations"]) >= 2]
        comparable = [(r["forecast"], fmean(r["stations"].values())) for r in matches]
        stats = score(comparable)
        stats.update(
            slots=len(slots),
            omitted=len(slots) - len(matches),
            average_station_count=fmean(len(r["stations"]) for r in matches)
            if matches
            else None,
            average_station_range=fmean(
                max(r["stations"].values()) - min(r["stations"].values())
                for r in matches
            )
            if matches
            else None,
        )
        out[f"{lo + 1}-{hi}h"] = stats
    return out


def main():
    archive = Path(sys.argv[2]).resolve()
    conn = sqlite3.connect(archive.as_uri() + "?mode=ro&immutable=1", uri=True)
    conn.execute("PRAGMA query_only=ON")
    stations = delta.load(CFG)["temperature"]["stations"]
    frozen = (ROOT / "driver.json").read_bytes()
    assert (
        stamp(frozen)
        == json.loads((HERE / "driver.json").read_bytes())["driver_sha256"]
    )
    forecasts = json.loads(frozen)
    opened = json.loads(
        (HERE.parent / "delta_quality_paths_20261230" / "wired.json").read_bytes()
    )
    all_rows = defaultdict(list)
    receipt = dict(
        driver=stamp(frozen),
        config=stamp((CFG / "dsm2.toml").read_bytes()),
        unit={k: noaa_weather.UNITS[k] for k in FIELDS},
        stations=stations,
        by_run={},
    )
    for origin in ISSUES:
        day = origin.strftime("%m-%d")
        run = forecasts[day]
        init = run["origin"]
        assert init == int(origin.timestamp()) == opened[day]["origin"]
        targets = [x for x in run["points"] if (x["t"] - run["cycle"]) % 21600 == 0]
        assert len(targets) == 56
        per = {}
        for key in FIELDS:
            refs = {
                s.get("nws", s.get("ndbc")): values(
                    conn, s, key, init, init + 14 * 86400
                )
                for s in stations
            }
            match = []
            for target in targets:
                time = target["t"]
                seen = {k: fmean(q) for k, v in refs.items() if (q := points(v, time))}
                match.append(
                    dict(
                        t=time,
                        lead=(time - init) // 3600,
                        forecast=target[key],
                        stations=seen,
                    )
                )
            all_rows[key].extend(match)
            per[key] = dict(
                scores=report(match),
                observations_sha256=stamp(json.dumps(refs, sort_keys=True).encode()),
                by_site={
                    s: score(
                        [
                            (r["forecast"], r["stations"][s])
                            for r in match
                            if s in r["stations"]
                        ]
                    )
                    for s in refs
                },
            )
        receipt["by_run"][day] = per
    conn.close()
    receipt["pooled"] = {k: report(v) for k, v in all_rows.items()}
    for k, v in receipt["pooled"].items():
        print(
            k,
            [
                (
                    interval,
                    row["n"],
                    round(row.get("mae", -1), 4),
                    round(row.get("rmse", -1), 4),
                )
                for interval, row in v.items()
            ],
        )
    (HERE / "truth.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
