"""Check daily Chinook thermal categories using the real fishing model's band function."""
from collections import defaultdict
from statistics import fmean
import sys

from arrival import HERE, METHODS, read, rounded, save, trials

sys.path.insert(0, str(HERE.parent / "longview_weather_20261227"))
from daily_habitat import WINDOWS, dates, summarize
from fdmr_plugins.biology import fishing


def daily(cycle, series):
    for index, hours in dates(cycle):
        if not all(t in series for t in hours):
            continue
        pairs = [series[t] for t in hours if series[t][0] is not None]
        if len(pairs) < 20:
            continue
        observed = fmean(v for v, _ in pairs)
        forecast = {m: fmean(p[m] for _, p in pairs) for m in METHODS}
        yield index, (cycle, hours[0], observed, forecast)


def decisions(result):
    failures = []
    if min(result["complete"].values()) < 6:
        failures.append("fewer than six complete starts")
    for label, g in result["pooled"].items():
        if not g["n"] or min(min(x) for x in g["class_support"].values()) < 10:
            failures.append(label + " lacks warm or cool dates")
        if not g["n"]:
            continue
        upstream = g["upstream"]
        for control in ("local", "held"):
            if upstream["wrong"] >= g[control]["wrong"]:
                failures.append(f"{label} vs {control} wrong bands")
            for limit in ("18", "20.5"):
                for metric in ("missed", "false_warm"):
                    if upstream[limit][metric] > g[control][limit][metric]:
                        failures.append(f"{label} vs {control} at {limit} {metric}")
        annual = [y[label] for y in result["years"].values()]
        wins = sum(y["n"] and y["upstream"]["wrong"] < y["local"]["wrong"] for y in annual)
        if wins * 2 <= len(annual):
            failures.append(label + " year repeat")
    return failures


def evaluate(starts, hours, rule):
    pooled, years, complete = defaultdict(list), {}, {}

    def summaries(groups):
        out = {}
        for label, items in groups.items():
            g = summarize(items, rule, METHODS)
            g["sufficient"] = bool(items) and min(min(x) for x in g["class_support"].values()) >= 10
            out[label] = g
        return out

    for year, runs in starts.items():
        groups = {key: [] for key in WINDOWS}
        complete[year] = 0
        for c in runs:
            values = dict(daily(c, hours[c]))
            complete[year] += int(len(values) == 13)
            for label, (lo, hi) in WINDOWS.items():
                groups[label].extend(row for day, row in values.items() if lo <= day <= hi)
        years[year] = summaries(groups)
        for label, rows in groups.items():
            pooled[label].extend(rows)
    data = dict(pooled=summaries(pooled), years=years, complete=complete)
    return rounded(data | dict(failures=decisions(data)))


def calculate():
    rule = fishing.load(HERE.parents[2] / "regions/columbia")["fall_chinook_buoy10"]
    reference = read(HERE / "arrival.json")
    result = {}
    for label, item, series in trials():
        assert item == reference[label]
        result[label] = evaluate(item["starts"], series, rule)
    return result


if __name__ == "__main__":
    report = calculate()
    save(HERE / "daily.json", report)
    for name, data in report.items():
        print(name, data["complete"], len(data["failures"]))
        for key, g in data["pooled"].items():
            print(key, g["n"], g["distinct_dates"], g["class_support"], [g[m]["wrong"] for m in METHODS],
                  [list(g[m]["20.5"].values()) for m in ("held", "local", "upstream")])
