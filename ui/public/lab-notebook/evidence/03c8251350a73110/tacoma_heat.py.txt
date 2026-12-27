"""Tacoma station errors, lead-specific coverage and protected thermal thresholds."""
from collections import defaultdict
from statistics import fmean
import tomllib

from sound_source import HERE, read, save
from tacoma_inputs import SITE
from intake_columbia import DAY, H
from longview import METHODS, agency_hours, compare, decision, evaluate, predict

FISH = HERE.parents[2]/"regions/puget-sound/fishing.toml"
GROUPS = {"1-3": range(1, 4), "4-7": range(4, 8), "8-13": range(8, 14)}


def comparisons(case, delay):
    """Every issue is kept. Remove Columbia-specific threshold counts."""
    row = evaluate(case, delay)
    for group in ("days", "common"):
        for scores in row[group].values():
            for m in (*METHODS, "noaa"):
                if m in scores:
                    del scores[m]["thermal_counts"]
                    scores[m]["width"] = scores[m]["p90"]-scores[m]["p10"]
    row["memory_gate"] = decision(row, False)
    last = row["days"]["8-14"]
    if last["n"] and last["memory"]["width"] >= last["held"]["width"]:
        row["memory_gate"]["failed"].append("week two spread")
        row["memory_gate"]["passed"] = False
    row["agency_gate"] = decision(row, True)
    return row


def within(v):
    return 4 <= v <= 18.5


def daily(rows, eligible):
    """Require a whole UTC date inside the forecast before averaging matching hours."""
    allowed = defaultdict(set)
    for t in eligible:
        allowed[t//DAY].add(t)
    dates = defaultdict(list)
    for t, values in rows.items():
        assert t in eligible and t % H == 0
        dates[t//DAY].append(values)
    return {d: {m: fmean(r[m] for r in g) for m in g[0]} for d, g in dates.items()
            if len(allowed[d]) == 24 and len(g) >= 20}


def subset(case, delay, official):
    measured = dict(case["hourly"])
    by_hour, by_date = [], []
    for p in case["profiles"]:
        cycle = p["cycle"]
        _, forecasts = predict(measured, case["calendar"], cycle, delay)
        agency, valid = agency_hours(p)
        allowed = set(valid) if official else set(forecasts)
        sample = {}
        for t, prediction in forecasts.items():
            if t in measured and (not official or t in agency):
                values = dict(observed=measured[t], **prediction)
                if official:
                    values["noaa"] = agency[t][0]
                sample[t] = values
                by_hour.append((cycle, t, values))
        for d, means in daily(sample, allowed).items():
            by_date.append((cycle, d, means))
    return by_hour, by_date


def mistakes(rows, methods):
    obs = {t: v["observed"] for c, t, v in rows}
    assert all(obs[t] == v["observed"] for c, t, v in rows)
    below = sum(x < 4 for x in obs.values())
    above = sum(x > 18.5 for x in obs.values())
    result = dict(pairs=len(rows), unique=len(obs), below=below, above=above, inside=len(obs)-below-above)
    result["supported"] = [min(n, len(obs)-n) >= 5 for n in (below, above)]
    for method in methods:
        missed = sum(not within(v["observed"]) and within(v[method]) for c, t, v in rows)
        false = sum(within(v["observed"]) and not within(v[method]) for c, t, v in rows)
        result[method] = dict(missed=missed, false=false, wrong=missed+false)
    return result


def thermal(case, delay, official):
    hours, dates = subset(case, delay, official)
    methods = (*METHODS, "noaa") if official else METHODS
    bands = {}
    if not official:
        for label, days in GROUPS.items():
            bands[label] = mistakes([(c, t, v) for c, t, v in dates if t-c//DAY in days], methods)
        assert len(dates) == sum(v["pairs"] for v in bands.values())
    totals = mistakes(dates, methods)
    failed = []
    if not any(totals["supported"]):
        failed.append("insufficient crossing dates")
    elif official:
        if totals["memory"]["wrong"] > totals["noaa"]["wrong"]:
            failed.append("more errors than agency")
    else:
        for k in ("held", "seasonal"):
            if totals[k]["wrong"] == 0 or totals["memory"]["wrong"] > .9*totals[k]["wrong"]:
                failed.append("no 10% gain over "+k)
            for name, g in bands.items():
                if g["memory"]["missed"] > g[k]["missed"]:
                    failed.append(name+" more missed than "+k)
    return dict(dates=totals, hours=mistakes(hours, methods), bands=bands, failed=failed)


def calculate(data):
    assert data["site"] == SITE
    rule = tomllib.loads(FISH.read_text("utf8"))["puget_chinook_salmon"]
    assert rule["kind"] == "protected" and rule["temperature_c"] == [4, 18.5]
    results = {}
    for season, case in data["seasons"].items():
        for lag in (2, 6):
            scores = comparisons(case, lag)
            scores["thermal"] = thermal(case, lag, False)
            scores["thermal_common"] = thermal(case, lag, True)
            results[f"{season}-{lag}"] = scores
    assert set(results) == {f"{s}-{k}" for s in ("summer", "winter") for k in (2, 6)}
    return dict(cases=results, memory=all(v["memory_gate"]["passed"] for v in results.values()),
                official=all(v["agency_gate"]["passed"] for v in results.values()),
                habitat=all(not v[g]["failed"] for v in results.values() for g in ("thermal", "thermal_common")))


if __name__ == "__main__":
    result = calculate(read(HERE/"windows.json"))
    path = HERE/"scores.json"
    if path.exists():
        compare(result, read(path))
    else:
        save(path, result)
    for name, v in result["cases"].items():
        print(name, v["memory_gate"], v["agency_gate"])
        for s, leads in (("days", ("1", "1-3", "4-7", "8-14", "14")), ("common", ("1-3",))):
            for lead in leads:
                r = v[s][lead]
                print(s, lead, r["n"], r["distinct_hours"],
                      [round(r[m]["rmse"], 3) for m in (*METHODS, "noaa") if m in r],
                      round(r.get("profile_minimum_rms", 0), 3))
        print(v["thermal"]["dates"], v["thermal_common"]["dates"])
