"""Frozen Bonneville adult Chinook passage checks. No map or catch forecast."""
from collections import Counter
import argparse
import csv
from datetime import date, timedelta
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import fmean
import tomllib

HERE = Path(__file__).resolve().parent
RULES = HERE.parents[2] / "regions/columbia/fishing.toml"
QUERY = "https://www.cbr.washington.edu/dart/cs/php/rpt/adult_daily.php?outputFormat=csv&year=YEAR&proj=BON&span=no&startdate=1%2F1&enddate=12%2F31&run=&syear=YEAR&eyear=YEAR"
PERIODS = {"earlier": range(2015, 2020), "later": range(2020, 2026)}
RUNS = {"spring": ("Sp", "spring_chinook_columbia", (3, 15), (5, 31)),
        "fall": ("Fa", "fall_chinook_buoy10", (8, 1), (11, 15))}
ARMS = ("season", "calendar", "smooth", "held", "recent")
BANDS = {"1-3": range(0, 3), "4-7": range(3, 7), "8-14": range(7, 14)}


def read_year(path, year, temperatures=None):
    lines = path.read_bytes().decode("utf-8-sig").splitlines()
    i = next(i for i, s in enumerate(lines) if s.startswith("Generated "))
    header = lines[0].split(",")
    assert header[:5] == ["Project", "Date", "Chinook Run", "Chin", "JChin"]
    assert "DART Adult Passage Daily Counts" in lines[i]
    assert any("U.S. Army Corps of Engineers" in s for s in lines[i:])
    assert f"{year} Adult Passage Daily Counts at Bonneville" in lines[:i]
    body = [s for s in lines[1:lines.index("Notes:")] if s.strip()]
    digest = sha256(("\n".join([lines[0], *body]) + "\n").encode()).hexdigest()
    by_day = {}
    for fields in csv.reader(body):
        if len(fields) != len(header) or fields[0] != "Bonneville":
            raise ValueError((year, "unexpected source row", fields[:2]))
        day = date.fromisoformat(fields[1])
        assert day.year == year
        by_day.setdefault(day, []).append((fields[2], fields[3]))
        if temperatures is not None:
            try:
                value = float(fields[header.index("TempC")])
            except ValueError:
                value = None
            valid = value is not None and 0 <= value <= 35 and len(by_day[day]) == 1
            temperatures[day] = value if valid else None
    receipt = dict(url=QUERY.replace("YEAR", str(year)), generated=lines[i].split(". DART")[0],
                   content_sha256=digest, file_sha256=sha256(path.read_bytes()).hexdigest(), rows=len(body))
    return by_day, receipt


def dates(year, run):
    _, _, start, end = RUNS[run]
    t0, t1 = date(year, *start), date(year, *end)
    return [t0 + timedelta(days=i) for i in range((t1 - t0).days + 1)]


def counts(rows, year, run):
    values = []
    invalid = Counter()
    label = RUNS[run][0]
    for day in dates(year, run):
        items = rows.get(day, [])
        if len(items) != 1:
            invalid["duplicate" if items else "missing_day"] += 1
            continue
        flag, value = items[0]
        if flag != label:
            invalid["run_label"] += 1
        elif not value.strip():
            invalid["missing_count"] += 1
        else:
            try:
                n = int(value)
            except ValueError:
                invalid["noninteger"] += 1
                continue
            if n < 0:
                invalid["negative"] += 1
            else:
                values.append(n)
    if not sum(values):
        invalid["no_positive_total"] += 1
    return (None if invalid else values), dict(invalid)


def timing(values, observed):
    def cumulative(xs):
        n = math.fsum(xs)
        assert n > 0
        running = 0
        for v in xs:
            running += v
            yield running / n

    actual, predicted = list(cumulative(observed)), list(cumulative(values))
    def first(series, fraction):
        return next(i for i, v in enumerate(series) if v >= fraction - 1e-12)

    result = {"mean_gap": fmean(abs(a - b) for a, b in zip(predicted, actual, strict=True))}
    for p in (10, 50, 90):
        result[f"d{p}"] = first(predicted, p / 100) - first(actual, p / 100)
    return result


def reference(training, run, year, rule):
    days = dates(year, run)
    assert all(len(values) == len(days) for values in training)
    # In these two run windows there are no seasonal closure days. A regulatory
    # closure is not a zero in the measurement of passage.
    assert all(t.month not in rule.get("closed_months", ()) for t in days)
    weights = [rule["monthly_season"][t.month - 1] for t in days]
    mean = [fmean(row) for row in zip(*training, strict=True)]
    return curves_from_mean(weights, mean)


def curves_from_mean(weights, mean):
    smooth = [fmean(mean[max(0, i - 3):i + 4]) for i in range(len(mean))]
    return dict(calendar=mean, smooth=smooth,
                season=[v * sum(mean) / sum(weights) for v in weights])


def predict(curves, known, start):
    """known ends at start - 3 inclusive. Nothing else enters a forecast."""
    assert len(known) == start - 2 and len(known) >= 7
    expected = curves["smooth"]
    reg = 7 * fmean(curves["calendar"])
    # Seven counts in [start - 9, start - 3], using only preceding days.
    ratio = (sum(known[-7:]) + reg) / (sum(expected[start - 9:start - 2]) + reg)
    output = {k: v[start:start + 14] for k, v in curves.items()}
    output["held"] = [known[-1]] * 14
    output["recent"] = [v * (1 + (ratio - 1) * math.exp(-i / 14))
                        for i, v in enumerate(output["smooth"])]
    return output


def errors(curves, actual):
    trials = []
    for start in range(9, len(actual) - 13):
        arms = predict(curves, actual[:start - 2], start)
        truth = actual[start:start + 14]
        trials.append({arm: [a - b for a, b in zip(arms[arm], truth, strict=True)] for arm in ARMS})
    return trials


def quantile(seq, p):
    ordered = sorted(seq)
    index = p * (len(seq) - 1)
    a, b = math.floor(index), math.ceil(index)
    return ordered[a] + (index - a) * (ordered[b] - ordered[a])


def rmse(values):
    return math.sqrt(fmean(v * v for v in values))


def score(trials, leads, arm):
    sample = [t[arm][d] for t in trials for d in leads]
    return dict(n=len(sample), rmse=rmse(sample), mae=fmean(map(abs, sample)),
                p10=quantile(sample, .1), p90=quantile(sample, .9))


def evaluate(run, year, history, rule):
    available = [y for y in range(year - 10, year) if history[y] is not None]
    result = dict(year=year, prior=available)
    if len(available) < 8 or history[year] is None:
        return dict(result, excluded="incomplete target" if history[year] is None else "insufficient training")
    curves = reference([history[y] for y in available], run, year, rule)
    actual = history[year]
    trials = errors(curves, actual)
    half = len(trials) // 2
    result.update(
        timing={k: timing(v, actual) for k, v in dict(curves, flat=[1] * len(actual)).items()},
        starts=len(trials),
        daily=[{arm: score(trials, [d], arm) for arm in ARMS} for d in range(14)],
        bands={band: {arm: score(trials, leads, arm) for arm in ARMS} for band, leads in BANDS.items()},
        within_run={name: {arm: score(issues, range(14), arm) for arm in ARMS}
                    for name, issues in (("first_half", trials[:half]), ("second_half", trials[half:]))})
    return result


def study(root):
    config = tomllib.loads(RULES.read_text("utf8"))
    results = dict(rules_sha256=sha256(RULES.read_bytes()).hexdigest(), inputs={}, runs={})
    raw = {}
    for y in range(2005, 2026):
        raw[y], results["inputs"][str(y)] = read_year(root / f"BON{y}.csv", y)
    for run, (_, name, *_) in RUNS.items():
        history = {}
        missing = {}
        for y, rows in raw.items():
            history[y], exclusions = counts(rows, y, run)
            if exclusions:
                missing[str(y)] = exclusions
        result = [evaluate(run, y, history, config[name]) for y in range(2015, 2026)]
        results["runs"][run] = dict(invalid=missing, years=result)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--spring-core", action="store_true", help="Registered April and May follow-up")
    args = parser.parse_args()
    if args.spring_core:
        flag, name, _, end = RUNS["spring"]
        RUNS["spring"] = flag, name, (4, 1), end
    report = study(args.directory)
    for run, result in report["runs"].items():
        print(run, "incomplete or invalid", result["invalid"])
        print("evaluable", [y["year"] for y in result["years"] if "excluded" not in y])
    with args.output.open("x", encoding="utf8") as f:
        json.dump(report, f, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
