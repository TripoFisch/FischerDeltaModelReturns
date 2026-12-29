"""Strict paired gauge data at the nominal issue and for its 14 elapsed days."""

import json
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np

from archive_rain import STATIONS, iso
from supply import CACHE, HERE, digest

CFS = 0.028316846592
PROBES = list(STATIONS)
DELTA_INDEX = [PROBES.index(x) for x in ("Cow", "Cottonwood", "Battle", "BND")]
CRE = DELTA_INDEX[:3]
DST = ZoneInfo("America/Los_Angeles")


def read(key):
    return json.loads((HERE / (key + ".json")).read_bytes())


def loc(rec):
    if not hasattr(loc, "mapping") or rec["url"] not in loc.mapping:
        loc.mapping = {
            json.loads(p.read_bytes())["url"]: p.with_suffix("")
            for p in CACHE.glob("*.receipt")
            if p.with_suffix("").is_file()
        }
    path = loc.mapping[rec["url"]]
    assert rec["status"] in (200, 206) and digest(path) == rec["sha256"]
    return path


def series(group):
    q = read("observations-" + group)
    data = {}
    flags = {}
    tally = {}
    for station, site in STATIONS.items():
        raw = json.loads(loc(q[station]).read_bytes())
        assert raw["numberReturned"] == len(raw["features"]) < 5000
        counts = Counter()
        for f in raw["features"]:
            p = f["properties"]
            assert (
                p["parameter_code"] == "00060"
                and p["unit_of_measure"] == "ft^3/s"
                and p["statistic_id"] == "00003"
                and p["monitoring_location_id"] == "USGS-" + site
            )
            d = date.fromisoformat(p["time"])
            assert d.year != 2025
            if group == "fit":
                assert 2018 <= d.year <= 2022
            qual = p["approval_status"] + " " + str(p["qualifier"])
            counts[qual] += 1
            if not p["value"] or group == "fit" and p["approval_status"] != "Approved":
                continue
            i = PROBES.index(station)
            values = data.setdefault(d, np.full(len(PROBES), np.nan))
            flag = flags.setdefault(d, np.full(len(PROBES), True))
            assert not np.isfinite(values[i])
            value = float(p["value"]) * CFS
            values[i] = value if value >= 0 else np.nan
            flag[i] = qual != "Approved None"
        tally[station] = dict(counts)
    return data, flags, tally


def latest(day, group):
    q = read("last-" + group)
    cut = iso(day) - timedelta(hours=2)
    out = []
    details = {}
    for station, site in STATIONS.items():
        prior = {}
        for f in json.loads(loc(q[day + "-" + station]).read_bytes())["features"]:
            p = f["properties"]
            assert (
                p["monitoring_location_id"] == "USGS-" + site
                and p["parameter_code"] == "00060"
                and p["unit_of_measure"] == "ft^3/s"
            )
            t = datetime.fromisoformat(p["time"]).astimezone(UTC)
            if not p["value"] or not cut - timedelta(hours=3) <= t <= cut:
                continue
            qcms = float(p["value"]) * CFS
            if qcms < 0:
                continue
            assert t not in prior
            prior[t] = (qcms, p["approval_status"], p["qualifier"])
        t = max(prior) if prior else None
        out.append(prior[t][0] if t else np.nan)
        details[station] = [t.isoformat(), prior[t][1], prior[t][2]] if t else None
    return np.array(out), details


def snapshot(day, group, series_data, flags):
    d = iso(day).date()
    blank = np.full(len(PROBES), np.nan)
    history = np.array(
        [series_data.get(d - timedelta(days=i), blank) for i in range(28, 0, -1)]
    )
    current, info = latest(day, group)
    targets = [d + timedelta(days=i) for i in range(1, 15)]
    for t in targets + [d]:
        assert datetime.combine(
            t, datetime.min.time(), tzinfo=DST
        ).utcoffset() == timedelta(hours=-8)
    truth = np.array([series_data.get(t, blank) for t in targets])
    estimated = np.array([flags.get(t, np.full(len(PROBES), True)) for t in targets])
    return history, current, truth, estimated, info
