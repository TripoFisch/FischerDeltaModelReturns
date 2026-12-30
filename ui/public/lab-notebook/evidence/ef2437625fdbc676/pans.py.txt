"""Censored daily precipitation, measured pan evaporation, and a separate thermal control."""

from datetime import date, timedelta
import math
from collections import Counter
from pyproj import Geod
from climate import SITE, packet, metaquery
from field_sources import HERE, prior, read, public, sha, emit


def hargreaves(day, latitude, tmin, tmax):
    """FAO-56 equations 21, 23-25 and 52, with Ra in mm-equivalent per day."""
    if tmax < tmin or abs(latitude) > 65:
        raise ValueError("Latitude or extrema outside support")
    phi = math.radians(latitude)
    angle = 2.0 * math.pi * day.timetuple().tm_yday / 365.0
    dist = 1.0 + 0.033 * math.cos(angle)
    decl = 0.409 * math.sin(angle - 1.39)
    sunset = math.acos(-math.tan(phi) * math.tan(decl))
    radiation = (
        (24.0 * 60.0 / math.pi)
        * 0.0820
        * dist
        * (
            sunset * math.sin(phi) * math.sin(decl)
            + math.cos(phi) * math.cos(decl) * math.sin(sunset)
        )
    )
    return max(
        0.0,
        0.0023
        * (0.5 * (tmin + tmax) + 17.8)
        * math.sqrt(tmax - tmin)
        * (0.408 * radiation),
    )


def series():
    active = {}
    sources = {}
    units = ["EVAP", "PRCP", "TMAX", "TMIN"]
    flags = Counter()
    for year in range(2017, 2024):
        records, receipt = packet(year)
        sources[str(year)] = dict(receipt, n=len(records))
        for r in records:
            day = date.fromisoformat(r["DATE"])
            assert day.year == year and day.month <= 5 and day not in active
            assert r["STATION"] == SITE and "DAVIS 2 WSW" in r["NAME"]
            assert (
                float(r["LATITUDE"]) == 38.5349 and float(r["LONGITUDE"]) == -121.7761
            )
            row = active[day] = {}
            for key in units:
                if key not in r:
                    continue
                fields = r[key + "_ATTRIBUTES"].split(",")
                if fields[0] or fields[1]:
                    flags[key] += 1
                    continue
                assert fields[2] == "7"
                value = float(r[key])
                if key in ("PRCP", "EVAP"):
                    assert fields[-1] in ("0800", "0900") and value >= 0
                assert math.isfinite(value)
                row[key] = value
            if "TMAX" in row and "TMIN" in row:
                row["thermal"] = hargreaves(day, 38.5349, row["TMIN"], row["TMAX"])
    url = metaquery(2023).replace("metric", "standard").replace("05-31", "01-05")
    check, support = public(url, "check-us.json", 180000, ("www.ncei.noaa.gov",))
    verified = Counter()
    for r in check:
        for k in units:
            vals = active[date.fromisoformat(r["DATE"])]
            if k not in vals or k not in r:
                continue
            expected = (
                float(r[k]) * 25.4
                if k in ("PRCP", "EVAP")
                else (float(r[k]) - 32.0) * 5.0 / 9.0
            )
            assert abs(expected - vals[k]) < (0.18 if k in ("PRCP", "EVAP") else 0.35)
            verified[k] += 1
    assert all(verified[k] >= 3 for k in units)
    return active, dict(
        receipts=sources,
        flags=dict(flags),
        cross_check=support,
        matched=dict(verified),
        accepted={
            k: sum(k in row for row in active.values()) for k in (*units, "thermal")
        },
    )


def previous(table, key, n):
    day = date.fromisoformat(key)
    # Use only completed earlier calendar days. Never draw from a prior year.
    return [table.get(day - timedelta(days=i), {}) for i in range(n, 0, -1)]


def window(table, key, n):
    rows = previous(table, key, n)
    result = {}
    for k in ("PRCP", "EVAP", "thermal"):
        v = [r[k] for r in rows if k in r]
        result[k] = dict(count=len(v), total_mm=float(sum(v)) if len(v) == n else None)
    for kind in ("EVAP", "thermal"):
        complete = result["PRCP"]["count"] == result[kind]["count"] == n
        result["balance_" + kind] = (
            result["PRCP"]["total_mm"] - result[kind]["total_mm"] if complete else None
        )
    return result


def tests():
    d = date(2023, 2, 13)
    data = {d - timedelta(days=i): dict(PRCP=1.0, EVAP=2.0) for i in range(1, 8)}
    data[d] = dict(PRCP=300.0, EVAP=1.0)
    assert window(data, str(d), 7)["balance_EVAP"] == -7.0
    assert window(data, str(d), 8)["balance_EVAP"] is None
    assert hargreaves(d, 38.0, 12.0, 12.0) == 0
    return dict(complete=True, missing=True, completed_dates=True)


def run():
    all_days, sources = series()
    e = read(HERE / "frame.json")["positions"]["geo"]
    x, y = [sum(z) / 2 for z in zip(*e)]
    distance = Geod(ellps="WGS84").inv(x, y, -121.7761, 38.5349)[-1]
    result = {}
    for cohort, dates in [
        ("prior", prior("retention")["dates"]),
        ("transfer", read(HERE / "targets.json")["dates"]),
    ]:
        rows = {d: {str(n): window(all_days, d, n) for n in (7, 14, 28)} for d in dates}
        support = {
            str(n): {
                name: sum(
                    r[str(n)][name]["total_mm"] is not None for r in rows.values()
                )
                for name in ("PRCP", "EVAP", "thermal")
            }
            for n in (7, 14, 28)
        }
        result[cohort] = dict(rows=rows, coverage=support)
    return dict(
        source=sources,
        station=SITE,
        distance_m=distance,
        groups=result,
        tests=tests(),
        target=sha(HERE / "targets.json"),
    )


if __name__ == "__main__":
    record = run()
    print(record["distance_m"], record["source"]["flags"], record["source"]["accepted"])
    for y, r in record["groups"].items():
        print(y, r["coverage"])
        for d, item in r["rows"].items():
            if d.startswith("2023"):
                print(
                    d,
                    [
                        None
                        if z.get("balance_EVAP") is None
                        else round(z["balance_EVAP"], 1)
                        for z in item.values()
                    ],
                )
    emit(record, "weather")
