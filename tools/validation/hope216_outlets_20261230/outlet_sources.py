"""Open only the previously documented, dated New Hope history. Never retrieve data."""

from pathlib import Path
from datetime import datetime, timedelta, date, timezone
import sys, csv, json, math
from functools import lru_cache
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "hope216_rebank_20261230"
STORM = HERE.parent / "delta_flood_scenes_20261230"
HISTORY = HERE.parent / "new_hope_history_20261230"
METERS = HERE.parent / "delta_island_pump_20261230"
if not __debug__ or len(sys.argv) != 3:
    raise SystemExit("Use python -B outlet_sources.py SURVEY_CACHE EVENT_CACHE")
sys.path.insert(0, str(SOURCE))
from rebank_inputs import sha, read, ARCHIVE, EVENT, FLOOD, DRY, records, INITIAL, pins

WEATHER = ARCHIVE.parent / "floodscenes"
DAY = 86400
OFFSET = 8


def emit(result, key):
    dst = HERE / (key + ".json")
    body = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if dst.exists():
        assert dst.read_text() == body, dst.name
    else:
        with dst.open("x") as out:
            out.write(body)


def prereq():
    prior = read(SOURCE / "checks.json")
    for k in ("scripts", "plans", "results"):
        for p, h in prior[k].items():
            assert sha(SOURCE / p) == h
    assert pins() == INITIAL
    for name in ("verified", "checks"):
        for key, h in read(STORM / (name + ".json"))["sha256"].items():
            assert sha(STORM / key) == h
    return {
        p.parent.name + "/" + p.name: sha(p)
        for p in (
            SOURCE / "checks.json",
            STORM / "verified.json",
            STORM / "checks.json",
            HISTORY / "stage.json",
            HISTORY / "sources.json",
            METERS / "verified.json",
            EVENT / "stations.json",
        )
    }


@lru_cache(maxsize=1)
def clocks():
    return {
        k: datetime.fromisoformat(row["acquisition"])
        .astimezone(timezone.utc)
        .replace(tzinfo=None)
        for k, row in records().items()
    }


def intervals():
    return list(zip(FLOOD[:-1], FLOOD[1:]))


@lru_cache(maxsize=1)
def observed():
    stations = read(EVENT / "stations.json")
    assert stations["offset_ft"] == -0.75
    raw = ARCHIVE / "H.source"
    assert sha(raw) == stations["sources"]["H.source"]["sha256"]
    head = {}
    for row in csv.DictReader(raw.read_text().splitlines()):
        assert (
            row["STATION_ID"],
            row["DURATION"],
            row["SENSOR_NUMBER"],
            row["UNITS"],
        ) == ("BEN", "H", "1", "FEET")
        t = datetime.strptime(row["DATE TIME"], "%Y%m%d %H%M")
        assert not t.minute and t not in head
        if row["OBS DATE"] != row["DATE TIME"] or row["DATA_FLAG"].strip():
            continue
        try:
            value = float(row["VALUE"])
        except ValueError:
            continue
        if -10 < value < 40:
            head[t] = (value - 0.75) * 0.3048
    assert len(head) == stations["valid"]
    airport = {}
    ref = read(STORM / "rain.json")
    code = "USW00023232"
    source = next(v[code] for v in ref.values() if isinstance(v, dict) and code in v)
    path = WEATHER / (code + ".csv")
    assert sha(path) == source["sha256"]
    for row in csv.DictReader(path.read_text().splitlines()):
        day = date.fromisoformat(row["DATE"])
        assert row["STATION"] == code and day not in airport
        fields = row["PRCP_ATTRIBUTES"].split(",")
        assert not fields[1] and fields[0] in ("", "T")
        mm = float(row["PRCP"])
        assert mm >= 0 and (fields[0] != "T" or not mm)
        airport[day] = mm
    assert len(airport) == ref["native_crosscheck"]["matched"] == 46
    point = {}
    file = WEATHER / "daymet.csv"
    assert sha(file) == read(STORM / "verified.json")["weather"]["sha256"]
    for row in csv.DictReader(file.read_text().splitlines()[6:]):
        day = date(1986, 1, 1) + timedelta(days=int(row["yday"]) - 1)
        assert row["year"] == "1986" and day not in point
        point[day] = float(row["prcp (mm/day)"])
    assert len(point) == 365
    names = ("BEN", "airport", "Daymet")
    return (
        head,
        dict(airport=airport, Daymet=point),
        dict(zip(names, map(sha, (raw, path, file)))),
    )


def samples(a, b, offset=OFFSET):
    """Nearest clock hour for each piece of the exact image interval, no filling gaps."""
    start = clocks()[a] - timedelta(hours=offset)
    finish = clocks()[b] - timedelta(hours=offset)
    assert finish > start
    lookup = observed()[0]
    hours = []
    duration = []
    step = timedelta(minutes=30)
    while start < finish:
        hour = (start + step).replace(minute=0, second=0, microsecond=0)
        right = min(finish, hour + step)
        hours.append(lookup.get(hour, np.nan))
        duration.append((right - start).total_seconds())
        start = right
    assert abs(math.fsum(duration) - (clocks()[b] - clocks()[a]).total_seconds()) < 1e-6
    return np.array(hours), np.array(duration)


def calendar(a, b, shift=0):
    first, last = map(date.fromisoformat, (a, b))
    return [first + timedelta(days=i + 1 + shift) for i in range((last - first).days)]


def rain(source, a, b, shift=0):
    readings = observed()[1][source]
    seq = [readings.get(d) for d in calendar(a, b, shift)]
    return math.fsum(seq) if None not in seq else None


def coverage(a, b, offset=OFFSET):
    head, dt = samples(a, b, offset)
    ok = np.isfinite(head)
    longest = run = 0.0
    for good, sec in zip(ok, dt):
        run = 0.0 if good else run + sec
        longest = max(longest, run)
    out = dict(
        span_s=math.fsum(dt),
        samples=len(dt),
        available=int(ok.sum()),
        unsupported_s=math.fsum(dt[~ok]),
        longest_gap_s=longest,
        minimum_m=float(head[ok].min()),
        maximum_m=float(head[ok].max()),
    )
    return out


def run():
    hashes = prereq()
    head, water, src = observed()
    support = []
    for a, b in intervals():
        midnight = datetime.fromisoformat(a)
        subset = [
            midnight + timedelta(hours=i) in head
            for i in range(24 * len(calendar(a, b)))
        ]
        support.append(
            dict(
                first=a,
                last=b,
                midnight_window_hours=len(subset),
                midnight_valid=sum(subset),
                nearest_hour_utc_minus_8=coverage(a, b),
                rain_mm={s: rain(s, a, b) for s in water},
                rain_daily_counts={
                    s: sum(d in days for d in calendar(a, b))
                    for s, days in water.items()
                },
            )
        )
    assert [s["midnight_valid"] for s in support[:3]] == [168, 368, 310]
    assert [round(s["rain_mm"]["airport"], 2) for s in support[:3]] == [21.3, 8.1, 15.0]
    assert [round(s["rain_mm"]["Daymet"], 2) for s in support[:3]] == [
        21.04,
        15.47,
        18.90,
    ]
    assert support[-1]["rain_mm"]["airport"] is None
    images = {
        d: dict(utc=clocks()[d].isoformat() + "Z", sha256=records()[d]["sha256"])
        for d in DRY + FLOOD
    }
    distances = dict(BEN_km=2.44, airport_km=30.7, Daymet_lat=38.23, Daymet_lon=-121.48)
    emit(
        dict(
            previous=hashes,
            forcing_sha256=src,
            imagery=images,
            locations=distances,
            intervals=support,
            role=dict(
                BEN="Hourly CDEC river stage in feet corrected by minus 0.75 ft then converted to metres. Remote proxy only.",
                airport="NOAA USW00023232 daily precipitation in mm. Complete through 25 April only.",
                Daymet="Gridded daily precipitation in mm. No other meteorological variables in this extract.",
                images="Two earlier dry controls and four historical stage proxies. The last image is an area check only.",
                March30="Partial view with opposing labels in the earlier thermal study. No additional stage estimate.",
                Twitchell="Independent 1994 to 1995 farm meter differences. No transfer as a local rate.",
            ),
            unobserved=[
                "simultaneous interior and outlet water levels",
                "1986 station operation, power or discharge",
                "local evaporation and heat exchange",
                "field inflow, groundwater and infiltration",
                "historic terrain changes",
            ],
        ),
        "inventory",
    )
    print(
        [
            (
                s["first"],
                s["midnight_valid"],
                s["nearest_hour_utc_minus_8"]["unsupported_s"],
                s["rain_mm"],
            )
            for s in support
        ]
    )


if __name__ == "__main__":
    run()
