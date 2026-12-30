"""Within-day concentration variation by sampling technique at the Sacramento inlet."""

import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from field import record_time
from grain_audit import delays, numerical
from river_sites import emit, exact, inventory

SINGLE = "Single vertical DI"
WIDE = "EDI"


@dataclass(frozen=True)
class Reading:
    t: float
    value: float
    depth_ft: float | None
    lag: int | None


def exclude(r):
    checks = [
        (
            "sample",
            r["Activity_TypeCode"] == "Sample-Routine"
            and r["Activity_Media"] == "Water",
        ),
        (
            "total",
            r["Result_SampleFraction"] == "Unfiltered"
            and r["Result_MeasureUnit"] == "mg/L",
        ),
        ("status", r["Result_MeasureStatusIdentifier"] in ("Final", "Provisional")),
        (
            "flag",
            not r["Result_ResultDetectionCondition"]
            and not r["Result_MeasureQualifierCode"],
        ),
        (
            "limit",
            r["DetectionLimit_TypeB"] == "Lower Reporting Limit"
            and r["DetectionLimit_MeasureUnitB"] == "mg/L",
        ),
    ]
    for reason, passed in checks:
        if not passed:
            return reason
    try:
        x = float(r["Result_Measure"])
        limit = float(r["DetectionLimit_MeasureB"])
    except ValueError:
        return "missing"
    if not math.isfinite(x) or not math.isfinite(limit) or not x >= limit > 0:
        return "outside"
    return None


def collect(rows):
    groups = defaultdict(lambda: defaultdict(list))
    omit = Counter()
    limits = Counter()
    for key in ("Result_MeasureIdentifier", "Activity_ActivityIdentifier"):
        if len(rows) != len({r[key] for r in rows if r[key]}):
            raise ValueError("Ambiguous primary key")
    for r in rows:
        reason = exclude(r)
        if reason:
            omit[reason] += 1
            continue
        day = r["Activity_StartDate"]
        d = r["Activity_DepthHeightMeasure"]
        if d and r["Activity_DepthHeightMeasureUnit"] != "ft":
            raise ValueError("Unexpected depth units")
        lag = delays(day, r["LabInfo_AnalysisStartDate"])
        m = r["SampleCollectionMethod_Name"]
        limits[r["DetectionLimit_MeasureB"]] += 1
        groups[m][day].append(
            Reading(
                record_time(r).timestamp(),
                float(r["Result_Measure"]),
                float(d) if d else None,
                lag,
            )
        )
    return groups, omit, limits


def summary(a):
    levels = [r.value for r in a]
    t = [r.t for r in a]
    mid = median(levels)
    spread = max(levels) - min(levels)
    depths = {r.depth_ft for r in a if r.depth_ft is not None}
    return {
        "count": len(a),
        "first_to_last_min": (max(t) - min(t)) / 60,
        "depths_known": len(depths),
        "mid_t": median(t),
        "median_mg_L": mid,
        "range_mg_L": spread,
        "range_over_median": spread / mid,
        "mad_mg_L": median(abs(x - mid) for x in levels),
    }


def repeat(visits, minutes):
    ok = [
        x
        for x in visits.values()
        if x["count"] >= 2 and (minutes is None or x["first_to_last_min"] <= minutes)
    ]
    return {
        "n_dates": len(ok),
        "n_analyses": sum(v["count"] for v in ok),
        "multiple_depths_recorded": sum(v["depths_known"] > 1 for v in ok),
        "range_above_2_mg_L": sum(v["range_mg_L"] > 2 for v in ok),
        "range_above_20_pct": sum(v["range_over_median"] > 0.2 for v in ok),
        **{
            k: numerical([v[k] for v in ok])
            for k in (
                "range_mg_L",
                "range_over_median",
                "mad_mg_L",
                "first_to_last_min",
            )
        },
    }


def compare(a, b, minutes):
    delta = []
    for day in sorted(set(a) & set(b)):
        dt = abs(a[day]["mid_t"] - b[day]["mid_t"]) / 60
        if minutes is None or dt <= minutes:
            delta.append((day, dt, a[day]["median_mg_L"] - b[day]["median_mg_L"]))
    dif = [d for _, _, d in delta]
    positive = sum(x > 0 for x in dif)
    negative = sum(x < 0 for x in dif)
    absolute = [abs(d) for d in dif]
    years = sorted({d[:4] for d, _, _ in delta})
    directional = (
        len(dif) >= 10
        and len(years) == 2
        and max(negative, positive) >= 0.8 * len(dif)
        and median(absolute) > 2.0
    )
    return {
        "n": len(dif),
        "years": years,
        "positive": positive,
        "negative": negative,
        "tie": len(dif) - positive - negative,
        "delta_mg_L": numerical(dif),
        "absolute_mg_L": numerical(absolute),
        "minutes": numerical([t for _, t, _ in delta]),
        "directional": directional,
    }


def method(group, visits):
    raw = list(itertools.chain.from_iterable(group.values()))
    lag = [r.lag for r in raw if r.lag is not None]
    return {
        "n_dates": len(visits),
        "n_analyses": len(raw),
        "dates_by_year": Counter(k[:4] for k in visits),
        "analyses_per_visit": Counter(v["count"] for v in visits.values()),
        "concentration_mg_L": numerical([v["median_mg_L"] for v in visits.values()]),
        "analysis_lag_in_days": numerical(lag),
        "lag_over_90_days": sum(x > 90 for x in lag),
        "recorded_depth_ft": numerical(
            [r.depth_ft for r in raw if r.depth_ft is not None]
        ),
        "variation": {
            f"{m}min" if m else "all": repeat(visits, m) for m in (5, 15, 60, None)
        },
    }


def report(web):
    src, raw = inventory(web)
    rows = [r for r in raw if exact(r)]
    groups, omit, limits = collect(rows)
    visits = {
        m: {d: summary(r) for d, r in dates.items()} for m, dates in groups.items()
    }
    primary = {
        f"{m}min" if m else "all": compare(visits[WIDE], visits[SINGLE], m)
        for m in (15, 60, None)
    }
    contrasts = {
        a + " minus " + b: compare(visits[a], visits[b], None)
        for a, b in itertools.combinations(sorted(visits), 2)
        if {a, b} != {WIDE, SINGLE}
    }
    pattern = all(primary[k]["directional"] for k in ("15min", "60min")) and (
        (primary["15min"]["positive"] > primary["15min"]["negative"])
        == (primary["60min"]["positive"] > primary["60min"]["negative"])
    )
    return {
        "source": src,
        "matched_station_n": len(rows),
        "omitted": omit,
        "reporting_limits_mg_L": limits,
        "methods": {m: method(groups[m], visits[m]) for m in sorted(visits)},
        "EDI_minus_single_vertical_DI": primary,
        "direction_repeats": pattern,
        "other_same_day": contrasts,
    }


if __name__ == "__main__":
    data = report(Path(sys.argv[1]))
    emit(data, Path(sys.argv[2]))
    for m, d in data["methods"].items():
        print(m, d["n_dates"], d["concentration_mg_L"], d["lag_over_90_days"])
        for k, v in d["variation"].items():
            print(
                k,
                v["n_dates"],
                v["range_above_2_mg_L"],
                v["range_above_20_pct"],
                v["range_mg_L"]["min_median_max"],
            )
    print(json.dumps(data["EDI_minus_single_vertical_DI"]))
    for k, d in data["other_same_day"].items():
        if d["n"]:
            print(k, d["n"], d["delta_mg_L"])
