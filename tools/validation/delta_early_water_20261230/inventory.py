"""Verify timing and coverage of public inputs, without filling missing intervals.

Usage from this directory
    python inventory.py PUBLIC_RECEIPTS_DIRECTORY OUTPUT.json
The receipt manifest pins the data vintage. No solver, validation observations,
salt variables, production access or network are needed for this check.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path
import sys
import tomllib


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONFIG = ROOT / "regions/sf-bay-delta/dsm2.toml"
UTC = timezone.utc
DAY = timedelta(days=1)
HOUR = timedelta(hours=1)
CODES = {"gage_height": 1, "discharge": 20, "reservoir_outflow": 23, "pumping": 70}
MONTHS = ["2025-12"] + [f"2026-{month:02}" for month in range(1, 8)]


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(folder):
    manifest = read(HERE / "receipts.json")
    if digest(CONFIG) != manifest["config_sha256"]:
        raise ValueError("Hydraulic configuration changed")
    urls = {r["name"]: r["url"] for r in manifest["responses"]}
    for r in manifest["responses"]:
        name = r["name"]
        if name.startswith("again-") and urls[name[6:]] != r["url"]:
            raise ValueError("Not an identical request")
        if digest(folder / r["name"]) != r["sha256"]:
            raise ValueError(f"Changed public response {r['name']}")


def drivers():
    """Build the list from the exact regional configuration and ignore EC."""
    config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    result = {}
    for s in [*config["live"], *config["live_gate"]]:
        if s["parameter"] not in CODES:
            continue
        if s["site"] in result:
            raise ValueError("Duplicate station role")
        result[s["site"]] = {"source": s["source"], "parameter": s["parameter"],
                             "interval_minutes": {"E": 15, "D": 1440, "H": 60}[s.get("duration", "E")],
                             "unit": s.get("units", "CFS"), "role": s["path"].split("/")[2],
                             "duration": s.get("duration", "E"), "average_h": s.get("average_h", 0)}
    return result


def clocks(month):
    issue = datetime.fromisoformat(month + "-15T08:00:00+00:00")
    return issue - 7 * DAY, issue, issue + 14 * DAY


def source_data(folder, month, specs):
    start, issue, _ = clocks(month)
    records, revised = defaultdict(list), Counter()
    for pair in (("11447650", "11303500"), ("11453000", "11335000")):
        with (folder / f"{month}-{pair[0]}.csv").open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if not rows or len(rows) >= 10000:
            raise ValueError("Missing or possibly truncated USGS response")
        for row in rows:
            code = row["monitoring_location_id"].removeprefix("USGS-")
            if (code not in pair or row["parameter_code"] != "00060" or row["statistic_id"] != "00011"
                    or row["unit_of_measure"] != "ft^3/s" or specs[code]["unit"] != "CFS"):
                raise ValueError("Unexpected USGS series")
            when = datetime.fromisoformat(row["time"])
            if when.utcoffset() is None:
                raise ValueError("Missing zone in USGS data")
            if start <= when <= issue and datetime.fromisoformat(row["last_modified"]) > issue:
                revised[code] += 1
            records[code].append((when, float(row["value"] or "nan"), row["approval_status"], row["qualifier"]))
    for code in ("LIS", "MRZ", "CMN", "NHG", "HRO", "TRP", "BKS", "INB", "DLC"):
        # Score individual pump requests even when the multi-station service is empty.
        is_pump = specs[code]["parameter"] == "pumping"
        data = read(folder / (f"again-pump-{code}-{month}.json" if is_pump else f"again-{month}-{code}.json"))
        if not isinstance(data, list):
            raise ValueError("Expected a CDEC list")
        for row in data:
            site = row["stationId"]
            item = specs[site]
            if (site != code or row["SENSOR_NUM"] != CODES[item["parameter"]]
                    or row["durCode"] != item["duration"] or row["units"].strip() != item["unit"]):
                raise ValueError("Unexpected CDEC series")
            # The adapter uses CDEC's fixed PST record label, not receipt time.
            when = datetime.strptime(row["date"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC) + 8 * HOUR
            value = row.get("value")
            records[site].append((when, float(value) if value is not None else math.nan,
                                  "CDEC", (row.get("dataFlag") or "").strip()))
    return records, revised


def summarize(spec, rows, start, end):
    """Both endpoints count. Preserve qualified, provisional and gap counts."""
    step = timedelta(minutes=spec["interval_minutes"])
    intervals, remainder = divmod(end - start, step)
    if remainder or intervals < 1:
        raise ValueError("Window does not align")
    by_time = defaultdict(list)
    outside = 0
    for t, v, state, flag in rows:
        if not start <= t <= end:
            continue
        if (t - start) % step != timedelta(0):
            outside += 1
            continue
        by_time[t].append((v, state, flag))
    status, flags = Counter(), Counter()
    repeats = conflicting = 0
    support, values = [], []
    for i in range(intervals + 1):
        obs = by_time.get(start + i * step, [])
        if len(obs) != 1:
            conflicting += len(obs) > 1
            support.append(False)
            values.append(None)
            continue
        v, state, flag = obs[0]
        if not math.isfinite(v) or v in (-9999, -9998, -9997):
            support.append(False)
            values.append(None)
            continue
        status[state] += 1
        if flag:
            flags[flag] += 1
        support.append(True)
        if values and values[-1] == v:
            repeats += 1
        values.append(v)
    gaps = [len(list(g)) for available, g in groupby(support) if not available]
    return dict(ticks=len(support), available=sum(support), missing=sum(gaps), longest_missing=max(gaps, default=0),
                duplicate_times=conflicting, off_grid=outside, status=status, flags=flags, identical_adjacent=repeats)


def interval(folder, month, specs):
    start, issue, end = clocks(month)
    data, revised = source_data(folder, month, specs)
    count = {k: summarize(s, data[k], start, end) for k, s in specs.items()}
    prefix = summarize(specs["11447650"], data["11447650"], start - 25 * HOUR, start)
    return dict(start_utc=start.isoformat(), issue_utc=issue.isoformat(), end_utc=end.isoformat(),
                present=[k for k in specs if count[k]["available"]], complete=[k for k in specs if not count[k]["missing"]],
                freeport_25h_prefix=prefix, usgs_warmup_rows_modified_later=revised,
                drivers={k: v for k, v in count.items() if v["available"]},
                absent=[k for k in specs if not count[k]["available"]])


def supplemental_stage(folder, month):
    start, _, end = clocks(month)
    reply = read(folder / ("stage.json" if month == "2026-06" else f"stage-{month}.json"))
    if reply["metadata"]["id"] != "9415102":
        raise ValueError("Wrong NOAA tide gauge")
    raw = reply["data"]
    rows = [(datetime.strptime(r["t"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC), float(r["v"] or "nan"),
             r["q"], r["f"] if r["f"] != "0,0,0,0" else "") for r in raw]
    return dict(noaa_navd_m=summarize({"interval_minutes": 6}, rows, start, end),
                noaa_at_exact_quarters=summarize({"interval_minutes": 15}, rows, start, end))


def supplemental(folder):
    toe = read(folder / "toe-meta.json")["features"]
    cross = read(folder / "cross.json")["features"]
    return dict(stage={month: supplemental_stage(folder, month) for month in MONTHS},
                usgs_cross_channel_discharge_end=[r["properties"]["end_utc"] for r in cross],
                usgs_cross_channel_response_bytes=(folder / "cross.csv").stat().st_size,
                usgs_toe_drain_nearby_discharge_series=len(toe),
                cdec_first_control_oct_2024={k: len(read(folder / f"control-{k}.json")) for k, v in drivers().items()
                                            if v["source"] == "cdec"},
                cdec_repeat_control_oct_2024={k: len(read(folder / f"again-control-{k}.json")) for k, v in drivers().items()
                                               if v["source"] == "cdec"},
                cdec_repeat_june_short={k: len(read(folder / f"again-short-{k}.json"))
                                        for k in ("DLC", "HRO", "LIS", "MRZ", "NHG")},
                cdec_first_june_short={k: len(read(folder / f"short-{k}.json")) for k in ("DLC", "HRO", "LIS", "MRZ", "NHG")})


def repeated(folder):
    totals = Counter()
    by_station = defaultdict(Counter)
    for pattern in ("202?-??-*.json", "control-*.json", "pump-*.json", "short-*.json"):
        for source in sorted(folder.glob(pattern)):
            current = folder / ("again-" + source.name)
            before, after = read(source), read(current)
            if not isinstance(before, list) or not isinstance(after, list):
                raise ValueError("Unexpected CDEC schema")
            if before == after:
                state = "identical" if before else "empty_twice"
            elif not before:
                state = "empty_then_populated"
            elif not after:
                state = "populated_then_empty"
            else:
                state = "changed"
            site = source.stem.split("-")[1] if source.stem.startswith("pump-") else source.stem.split("-")[-1]
            if site == "HRO" and source.stem.startswith("20"):
                site = "four_pumps_grouped"
            totals[state] += 1
            by_station[site][state] += 1
    return dict(counts=totals, by_station=by_station)


def run(folder):
    verify(folder)
    roles = drivers()
    if len(roles) != 13:
        raise ValueError("Changed station contract")
    windows = [interval(folder, month, roles) for month in MONTHS]
    common = sorted(set.intersection(*(set(w["absent"]) for w in windows)))
    return dict(sites=roles, windows=windows, absent_everywhere=common, supplemental=supplemental(folder),
                cdec_repeated_requests=repeated(folder))


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2) + "\n", encoding="utf-8")
