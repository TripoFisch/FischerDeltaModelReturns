"""Check historic total sediment bottles without inferring unpublished size splits."""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import field
import numpy as np

SAMPLE_DIGEST = "84e1982698ab65795397642e7bdda4a042d78f697e83802528bffe64f495c4f0"
SOURCE_DIGEST = "41eb44b0bc5996c6b5b2b2c49ce8fca94e24f93387664a70a025178001876e9e"


def verified(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unrecognized archive")
    return path


def receipts():
    src = field.read_json(verified(field.ROOT / "sources.json", SOURCE_DIGEST))
    manifest = {r["file"]: r for r in src}
    if len(src) != len(manifest):
        raise ValueError("Duplicate source")
    return manifest


def samples():
    rows = field.read_csv(verified(field.ROOT / "samples.csv", SAMPLE_DIGEST))
    if len(rows) != 416 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Sample key")
    return rows


def compare(sample, raw):
    if field.rejection(raw) is not None:
        raise ValueError("Sample no longer accepted")
    t = field.record_time(raw)
    expected = (
        raw["Result_MeasureIdentifier"],
        raw["Location_Identifier"],
        t,
        raw["Activity_DepthHeightMeasure"],
        raw["Result_Measure"],
        raw["ResultAnalyticalMethod_Identifier"],
        raw["LabInfo_AnalysisStartDate"],
    )
    given = (
        sample["id"],
        "USGS-" + sample["site"],
        datetime.fromisoformat(sample["time"]),
        sample["ft"],
        sample["ssc"],
        sample["method"],
        sample["analyzed"],
    )
    if expected != given or sample["level"] != field.level(
        sample["site"], float(sample["ft"])
    ):
        raise ValueError("Sample metadata mismatch")
    return t


def delays(taken, lab):
    if not lab:
        return None
    n = (date.fromisoformat(lab) - date.fromisoformat(taken)).days
    if n < 0:
        raise ValueError("Analysis predates sampling")
    return n


def numerical(seq):
    return {
        "n": len(seq),
        "min_median_max": np.percentile(seq, [0, 50, 100]).tolist() if seq else None,
    }


def group(items):
    raw = [r for _, r in items]
    keys = (
        "DataQuality_PrecisionValue",
        "DataQuality_ConfidenceIntervalValue",
        "DataQuality_LowerConfidenceLimitValue",
        "DataQuality_UpperConfidenceLimitValue",
    )
    sampled = [field.record_time(r) - 8 * field.HOUR for r in raw]
    delay = [
        delays(r["Activity_StartDate"], r["LabInfo_AnalysisStartDate"]) for r in raw
    ]
    return {
        "n": len(raw),
        "methods": Counter(s["method"] for s, _ in items),
        "depth_ft": numerical([float(s["ft"]) for s, _ in items]),
        "depth_class": Counter(s["level"] for s, _ in items),
        "local_standard_hour": Counter(t.hour for t in sampled),
        "on_quarter": sum(
            not (t.minute % 15 or t.second or t.microsecond) for t in sampled
        ),
        "zone": Counter(r["Activity_StartTimeZone"] for r in raw),
        "end_time_given": sum(bool(r["Activity_EndTime"]) for r in raw),
        "analysis_delay_days": numerical([d for d in delay if d is not None]),
        "later_than_90_days": sum(d > 90 for d in delay if d is not None),
        "analysis_time_given": sum(bool(r["LabInfo_AnalysisStartTime"]) for r in raw),
        "reporting_limit_mg_L": sorted(
            {float(r["DetectionLimit_MeasureB"]) for r in raw}
        ),
        "n_with_precision_or_interval": sum(any(r[k] for k in keys) for r in raw),
        "matched_cdec": sum(bool(s["cdec"]) for s, _ in items),
        "matched_usgs": sum(bool(s["usgs_fnu"]) for s, _ in items),
        "ssc_mg_L": numerical([float(s["ssc"]) for s, _ in items]),
    }


def tabulate(records, key):
    by = defaultdict(list)
    for sample, raw in records:
        by[key(sample)].append((sample, raw))
    return {k: group(r) for k, r in sorted(by.items())}


def report(web):
    manifest = receipts()
    retained = samples()
    keys = {r["id"] for r in retained}
    raw = {}
    for name in ["earlier.csv", *(s + ".csv" for s in field.SITES)]:
        receipt = manifest[name]
        if parse_qs(urlparse(receipt["url"]).query).get("usgsPCode") != ["80154"]:
            raise ValueError("Query did not select total SSC")
        for row in field.read_csv(verified(web / name, receipt["sha256"])):
            k = row["Result_MeasureIdentifier"]
            if k in keys:
                if k in raw:
                    raise ValueError("Multiple records per result")
                raw[k] = row
    if keys != raw.keys():
        raise ValueError("Missing records")
    pairs = [(sample, raw[sample["id"]]) for sample in retained]
    for s, r in pairs:
        compare(s, r)
        if (
            r["DetectionLimit_MeasureUnitB"] != "mg/L"
            or r["DetectionLimit_TypeB"] != "Lower Reporting Limit"
        ):
            raise ValueError("Unexpected reporting limit")
    if len({r["Activity_ActivityIdentifier"] for r in raw.values()}) != len(raw):
        raise ValueError("Nonunique activity")
    audit = {
        "samples_digest": SAMPLE_DIGEST,
        "manifest_digest": SOURCE_DIGEST,
        "selected_parameter": "80154",
        "characteristic": Counter(r["Result_Characteristic"] for r in raw.values()),
        "physical_fraction": Counter(r["Result_SampleFraction"] for r in raw.values()),
        "samplers": Counter(
            r["SampleCollectionMethod_EquipmentName"] for r in raw.values()
        ),
        "method_names": Counter(r["ResultAnalyticalMethod_Name"] for r in raw.values()),
        "size_resolved_results": sum(
            r["Result_SampleFraction"] != "Unfiltered" for r in raw.values()
        ),
        "scope": "Only total unfiltered concentrations reported in this selection. No independent fraction values.",
        "total": group(pairs),
        "by_station": tabulate(pairs, lambda s: s["site"]),
        "by_station_method": tabulate(pairs, lambda s: s["site"] + "." + s["method"]),
        "by_depth": tabulate(pairs, lambda s: s["level"]),
        "by_method": tabulate(pairs, lambda s: s["method"]),
        "cdec_eligible": tabulate(
            [p for p in pairs if p[0]["unit"]],
            lambda s: "matched" if s["cdec"] else "missing",
        ),
    }
    return audit


if __name__ == "__main__":
    result = report(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:
        f.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["total"])
    for s, r in result["by_station"].items():
        print(s, r["n"], r["methods"], r["matched_cdec"], r["analysis_delay_days"])
