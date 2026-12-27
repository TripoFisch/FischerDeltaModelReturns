"""Apply an early river-mouth forecast to a separate fall passage calendar."""

from math import fsum
from pathlib import Path
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "passage_analogues_20261227"
sys.path.insert(0, str(OLD))
from analogues import BANDS, DELAY, bon, dam_controls, evaluate, locks, metrics, read, river_inputs

YEARS = range(2022, 2026)
METHODS = ("held", "calendar", "smooth", "recent", "annual", "combined")


def preseason():
    plans = read(HERE.parent/"buoy10_returns_20261227/support.json")["early_plans"]
    validated = {}
    for year in range(2018, 2026):
        record = plans[str(year)]
        assert str(year)+"0101" <= record["created"] <= str(year)+"0630"
        assert len(record["groups"]) == 7
        assert sum(record["groups"].values()) == record["reported"] > 0
        validated[year] = record["reported"]
    return validated


def scaled(base, forecasts, counts, year):
    """Accept only four earlier totals and a known spring plan for the test year."""
    assert year in YEARS and set(counts) == set(range(year-4, year))
    assert set(forecasts) == set(range(year-4, year+1))
    assert min(counts.values()) > 0 and min(forecasts.values()) > 0
    ratio = sum(counts.values())/sum(forecasts[y] for y in counts)
    expected = forecasts[year]*ratio
    multiplier = expected/sum(base["smooth"])
    curves = {name: [v*multiplier for v in values] for name, values in base.items()}
    return curves, dict(year=year, training=list(counts), ratio=ratio, mouth=forecasts[year],
                        factor=multiplier, previous=sum(base["smooth"]), expected=expected)


def project(base, candidate, prefix, start, delay):
    assert len(prefix) == start-delay+1 and len(prefix) >= 7
    original = dam_controls(base, prefix, start, delay)
    adjusted = dam_controls(candidate, prefix, start, delay)
    return dict(held=original["held"], calendar=original["calendar"], smooth=original["smooth"],
                recent=original["recent"], annual=adjusted["smooth"], combined=adjusted["recent"])


def scores(records, indices, totals=False):
    dates = {(y, start+i) for y, rows in records.items() for start in rows for i in indices}
    n = sum(len(rows) for rows in records.values())
    table = {}
    for name in METHODS:
        per_year = {}
        for year, starts in records.items():
            samples = [[series[name][i] for i in indices] for series in starts.values()]
            per_year[str(year)] = [fsum(x) for x in samples] if totals else [v for row in samples for v in row]
        by_year = {k: metrics(v) for k, v in per_year.items()}
        table[name] = dict(annual=by_year, mean_rmse=fmean(x["rmse"] for x in by_year.values()),
                           pooled=metrics([v for values in per_year.values() for v in values]))
    return dict(n=n if totals else n*len(indices), dates=len(dates), scores=table)


def judge(result):
    failed = []
    assert result["years"] == list(YEARS)
    for band in ("1-3", "8-14"):
        g = result["bands"][band]["scores"]
        for name in ("recent", "calendar", "held"):
            if g["combined"]["mean_rmse"] > .95*g[name]["mean_rmse"]:
                failed.append(band+" vs "+name)
    week = result["bands"]["8-14"]["scores"]
    wins = [y for y in week["recent"]["annual"]
            if week["combined"]["annual"][y]["rmse"] < week["recent"]["annual"][y]["rmse"]]
    if len(wins) < 3:
        failed.append("annual week two")
    for lead, sample in result["days"].items():
        g = sample["scores"]
        if g["combined"]["mean_rmse"] > 1.10*g["recent"]["mean_rmse"]:
            failed.append("day "+lead)
    total = result["total"]["scores"]
    if total["combined"]["pooled"]["mae"] >= total["recent"]["pooled"]["mae"]:
        failed.append("total absolute error")
    return dict(passed=not failed, failures=failed, week_improved=wins)


def replay(cases, years, lag):
    history, labels = {}, []
    for year in YEARS:
        prior, base, actual = cases[year]
        assert len(prior) >= 8 and len(actual) == 107
        earlier = {k: sum(cases[k][2]) for k in range(year-4, year)}
        estimates = {k: years[k] for k in range(year-4, year+1)}
        curves, info = scaled(base, estimates, earlier, year)
        labels.append(info)
        history[year] = {}
        for i in range(13, len(actual)-13):
            predictions = project(base, curves, actual[:i-lag+1], i, lag)
            truth = actual[i:i+14]
            history[year][i] = {k: [x-y for x, y in zip(values, truth, strict=True)]
                                for k, values in predictions.items()}
    data = dict(years=sorted(history), scaling=labels, starts=sum(len(y) for y in history.values()),
                bands={k: scores(history, ix) for k, ix in BANDS.items()},
                days={str(i+1): scores(history, [i]) for i in range(14)},
                total=scores(history, range(14), True))
    data["decision"] = judge(data)
    return data


def run(folder):
    cases = river_inputs(folder, "fall")
    past = read(OLD/"results.json")["fall_later"]
    for lag in DELAY:
        check = evaluate({y: v for y, v in cases.items() if y in bon.PERIODS["later"]}, lag)
        assert locks.rounded(check) == past[str(lag)]
    assert all(y in cases for y in range(2018, 2026))
    plans = preseason()
    reports = {str(lag): replay(cases, plans, lag) for lag in DELAY}
    return locks.rounded(dict(delays=reports, passed=all(v["decision"]["passed"] for v in reports.values())))


if __name__ == "__main__":
    path = HERE/"passage.json"
    if len(sys.argv) == 2:
        locks.save(path, run(Path(sys.argv[1])))
    report = read(path)
    for delay, r in report["delays"].items():
        assert r["decision"] == judge(r)
        print(delay, r["starts"], r["total"]["dates"], r["decision"])
        for k, block in [*r["bands"].items(), ("14", r["days"]["14"]), ("total", r["total"])]:
            vals = block["scores"]
            print(k, [round(vals[m]["pooled"]["mae"] if k == "total" else vals[m]["mean_rmse"])
                      for m in METHODS])
