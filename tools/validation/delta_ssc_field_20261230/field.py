"""Build a small, reproducible measurement table from public agency responses.

Usage: python field.py ARCHIVE OUTPUT_FOLDER
Read source paths from sources.json. Never contact agencies or read solver files.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BEN = "11455780"
MAL = "11185185"
SITES = {BEN: None, MAL: "MAL", "11455420": "RVB", "11313315": "OH4",
         "11313431": "HOL", "11311300": "TRN", "11312685": None, "11313434": None}
POSITIONS = ROOT.parent / "delta_ssc_checks_20261230" / "gauges.json"
CDEC = {"MAL": (27, "NTU"), "RVB": (27, "NTU"), "OH4": (221, "FNU"),
        "HOL": (221, "FNU"), "TRN": (221, "FNU")}
HOUR = timedelta(hours=1)
UTC = timezone.utc
FIELDS = ("id", "site", "time", "level", "ft", "ssc", "method", "analyzed", "usgs_fnu", "cdec", "unit")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(path.read_bytes())


def record_time(row):
    """Honor the stated USGS zone even in summer. CDEC always uses PST."""
    shift = {"PST": 8, "PDT": 7}[row["Activity_StartTimeZone"]]
    t = datetime.fromisoformat(row["Activity_StartDate"] + "T" + row["Activity_StartTime"])
    return (t + shift * HOUR).replace(tzinfo=UTC)


def level(site, ft):
    if not math.isfinite(ft) or ft <= 0:
        return None
    if site == BEN:
        return "upper" if ft <= 15 else "lower" if ft >= 50 else None
    if site == MAL:
        return "upper" if ft <= 9 else "lower" if ft >= 12 else None
    return "upper" if ft <= 10 else None


def rejection(r):
    if not (r["Org_Identifier"] == "USGS" and r["USGSpcode"] == "80154"
            and r["Result_Characteristic"] == "Suspended Sediment Concentration (SSC)"
            and r["Result_MeasureUnit"] == "mg/L" and r["Result_SampleFraction"] == "Unfiltered"
            and r["Result_MeasureType"] == "Actual" and r["Activity_Media"] == "Water"):
        return "analyte"
    if r["Activity_TypeCode"] != "Sample-Routine" or r["Result_MeasureStatusIdentifier"] != "Accepted":
        return "type_or_status"
    if not (r["SampleCollectionMethod_Name"] == "Point sample"
            and r["SampleCollectionMethod_EquipmentName"] == "Van Dorn sampler"
            and r["LabInfo_Name"].strip() and r["ResultAnalyticalMethod_Identifier"] in {"SED09", "SED10", "SED16"}):
        return "sampling_or_lab"
    comment = r["Activity_Comment"].strip()
    if (r["Result_MeasureQualifierCode"].strip() or r["Result_ResultDetectionCondition"].strip()
            or r["DataQuality_ResultComment"].strip()
            or (comment and not comment.startswith("Generated activity from observation import file"))):
        return "quality"
    x = float(r["Result_Measure"] or "nan")
    if not math.isfinite(x) or x <= 0 or x < float(r["DetectionLimit_MeasureB"] or 0):
        return "outside_reporting_range"
    if r["Activity_DepthHeightMeasureUnit"] != "ft" or not r["Activity_DepthHeightMeasure"]:
        return "depth_missing"
    return None


def positions(a, b):
    """Short-distance station separation in metres."""
    x, y = map(math.radians, a)
    u, v = map(math.radians, b)
    return 6371000 * math.hypot((u - x) * math.cos((y + v) / 2), y - v)


def optical_usgs(path, site):
    meta = read_json(path / f"ts-{site}.json")["features"]
    units = {}
    for series in meta:
        r = series["properties"]
        assert r["monitoring_location_id"] == "USGS-" + site and r["parameter_code"] == "63680"
        unit = "upper"
        if site in (BEN, MAL):
            name = (r["sublocation_identifier"] or "").split("-")[0].strip()
            unit = name.lower() if name in {"UPPER", "LOWER"} else None
        units[series["id"]] = unit
    obs = defaultdict(list)
    flags = Counter()
    for f in sorted(path.glob(f"inst-{site}-*.csv")):
        values = read_csv(f)
        if len(values) >= 500:
            raise ValueError("Possibly truncated response")
        for r in values:
            if (r["parameter_code"], r["statistic_id"], r["monitoring_location_id"], r["unit_of_measure"]) != (
                    "63680", "00011", "USGS-" + site, "_FNU"):
                raise ValueError("Wrong instrument")
            unit = units[r["time_series_id"]]
            x = float(r["value"] or "nan")
            if r["approval_status"] != "Approved" or r["qualifier"].strip():
                flags[r["qualifier"] or r["approval_status"]] += 1
            elif not unit or not math.isfinite(x) or x <= 0:
                flags["unknown_depth_or_out_of_range"] += 1
            else:
                t = datetime.fromisoformat(r["time"])
                if t.tzinfo is None:
                    raise ValueError("USGS observation has no time zone")
                obs[t, unit].append(x)
    return obs, flags, len(meta)


def optical_cdec(path, station, t):
    code, unit = CDEC[station]
    filename = path / f"read-{station}-{(t - 8 * HOUR).date()}.json"
    records = []
    for r in read_json(filename):
        if (r["stationId"], r["SENSOR_NUM"], r["durCode"], r["units"].strip()) != (station, code, "E", unit):
            raise ValueError("CDEC unit or station mismatch")
        dt = datetime.strptime(r["date"], "%Y-%m-%d %H:%M") + 8 * HOUR
        if dt.replace(tzinfo=UTC) == t:
            records.append(r)
    if len(records) != 1:
        return "", "missing_or_duplicate"
    r = records[0]
    if (r.get("dataFlag") or "").strip():
        return "", "flagged"
    if not 0 < (r["value"] or -1) <= 4000:
        return "", "missing_or_invalid_value"
    return float(r["value"]), "matched"


def sample_table(path, site, recent, coord):
    """Retain one trusted record per local sampling day and level."""
    data = read_csv(path / f"{site}.csv") + [r for r in recent if r["Location_Identifier"] == "USGS-" + site]
    series, flags, instruments = optical_usgs(path, site)
    groups = defaultdict(list)
    reasons = Counter()
    cdec = Counter()
    precision, limits = 0, set()
    identities = Counter(r["Activity_ActivityIdentifier"] for r in data)
    ids = Counter(r["Result_MeasureIdentifier"] for r in data)
    station = SITES[site]
    distances = []
    for r in data:
        if r["Location_Identifier"] != "USGS-" + site or not "2015" <= r["Activity_StartDate"] <= "2026-11-01":
            raise ValueError("Location or date mismatch")
        omit = rejection(r)
        if omit:
            reasons[omit] += 1
            continue
        if ids[r["Result_MeasureIdentifier"]] != 1 or identities[r["Activity_ActivityIdentifier"]] != 1:
            reasons["duplicate_sample"] += 1
            continue
        which = level(site, float(r["Activity_DepthHeightMeasure"]))
        if not which:
            reasons["other_depth"] += 1
            continue
        groups[r["Activity_StartDate"], which].append(r)
    samples = []
    for (day, which), group in sorted(groups.items()):
        if len(group) != 1:
            reasons["multiple_on_day"] += len(group)
            continue
        r = group[0]
        t = record_time(r)
        precision += any(r[k] for k in ("DataQuality_PrecisionValue", "DataQuality_ConfidenceIntervalValue",
                                       "DataQuality_LowerConfidenceLimitValue", "DataQuality_UpperConfidenceLimitValue"))
        if r["DetectionLimit_MeasureB"]:
            limits.add(float(r["DetectionLimit_MeasureB"]))
        optical = series.get((t, which), [])
        fnu = optical[0] if len(optical) == 1 else ""
        ca, unit = "", ""
        if station and which == "upper":
            distance = positions((float(r["Location_Longitude"]), float(r["Location_Latitude"])),
                                 coord[station]["station_xy"])
            distances.append(distance)
            if distance > 1000:
                cdec["distance"] += 1
            else:
                ca, status = optical_cdec(path, station, t)
                unit = CDEC[station][1]
                cdec[status] += 1
        samples.append(dict(id=r["Result_MeasureIdentifier"], site=site, time=t.isoformat(), level=which,
                            ft=r["Activity_DepthHeightMeasure"], ssc=r["Result_Measure"],
                            method=r["ResultAnalyticalMethod_Identifier"], analyzed=r["LabInfo_AnalysisStartDate"],
                            usgs_fnu=fnu, cdec=ca, unit=unit))
    if len(samples) + sum(reasons.values()) != len(data):
        raise ValueError("Drop accounting mismatch")
    audit = dict(name=data[0]["Location_Name"], retrieved=len(data), excluded=reasons, accepted=len(samples),
                 precision_or_interval=precision, reporting_limits_mg_l=sorted(limits), usgs_series=instruments,
                 usgs_sensor_screen=flags, usgs_matched=sum(s["usgs_fnu"] != "" for s in samples),
                 cdec=station, cdec_separation_m=round(max(distances), 1) if distances else None,
                 cdec_join=cdec)
    return samples, audit


def verify_archive(path):
    names = set()
    for entry in read_json(ROOT / "sources.json"):
        name = entry["file"]
        raw = (path / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(f"Response changed: {name}")
        names.add(name)
    if not {p.name for p in path.glob("inst-*.csv")} <= names:
        raise ValueError("Unexpected optical file")


def coverage(path, recent):
    """A true zero is different from an HTTP failure or a missing header."""
    counts = {}
    for name in ("nov02", "nov19", "char-nov02", "char-nov19", "wqp", "wqp-positive"):
        with (path / f"{name}.csv").open(encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if not {"Location_Identifier", "Activity_StartDate", "Result_Characteristic"} <= set(reader.fieldnames):
                raise ValueError(f"Unrecognized response: {name}")
            counts[name] = sum(1 for _ in reader)
    if not counts["wqp-positive"] or not recent:
        raise ValueError("No positive control")
    if any(v for k, v in counts.items() if k != "wqp-positive"):
        raise ValueError("New samples require individual eligibility review before matching")
    ceden = {}
    for name in ("state", "aug"):
        result = read_json(path / f"{name}-analyte.json")
        if not result["success"] or not result["result"]["records"] or len(result["result"]["records"]) >= 100:
            raise ValueError("Unverified California catalog result")
        ceden[name] = sorted(result["result"]["records"], key=lambda r: r["Analyte"])
    latest = max(r["Activity_StartDate"] for r in recent)
    return dict(records=counts, earlier_usgs=len(recent), earlier_usgs_sites=len({r["Location_Identifier"] for r in recent}),
                earlier_usgs_latest=latest, california_statewide_suspended_or_sediment=ceden)


def build(path, out):
    verify_archive(path)
    recent = read_csv(path / "earlier.csv")
    audit = {"search": coverage(path, recent), "stations": {}}
    coord = read_json(POSITIONS)["stations"]
    records = []
    for site in SITES:
        samples, audit["stations"][site] = sample_table(path, site, recent, coord)
        records.extend(samples)
    with (out / "samples.csv").open("w", encoding="utf-8", newline="") as f:
        table = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        table.writeheader()
        table.writerows(records)
    (out / "screening.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
