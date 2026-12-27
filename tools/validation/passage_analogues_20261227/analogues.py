"""A fixed previous-week similarity rule for two sites. Historical passage only."""
import argparse
from hashlib import sha256
import json
from math import exp, fsum, isclose, log2
from pathlib import Path
from statistics import fmean
import sys
import tomllib

HERE = Path(__file__).resolve().parent
BON = HERE.parent/"bonneville_20261227"
LOCK = HERE.parent/"ballard_passage_20261227"
sys.path.insert(0, str(BON))
sys.path.insert(0, str(LOCK))
import passage as bon
import lock_passage as locks

BANDS = bon.BANDS
FLOW = ("held", "calendar", "smooth", "recent", "similar")
DELAY = (3, 7)


def read(path):
    return json.loads(path.read_bytes())


def features(week):
    assert len(week) == 7 and min(week) >= 0
    return log2(1+fmean(week)), log2(1+fmean(week[-3:]))-log2(1+fmean(week[:3]))


def similarity(available, donor):
    level, change = features(available)
    other, trend = features(donor)
    a, b = level-other, change-trend
    return 1/(1+a*a+b*b)


def smoothed(counts, radius):
    assert radius in (2, 3)
    return [fmean(counts[max(0, j-radius):j+radius+1]) for j in range(len(counts))]


def projection(prior, available, start, lag, radius):
    """Only the prefix through the last allowed day can enter from this year."""
    last = start-lag
    assert last >= 6 and lag in DELAY and len(available) == last+1
    assert len(prior) >= (5 if radius == 2 else 8)
    weights = [similarity(available[-7:], raw[last-6:last+1]) for raw in prior]
    total = fsum(weights)
    profiles = [smoothed(raw, radius)[start:start+14] for raw in prior]
    assert all(len(p) == 14 for p in profiles)
    return [fsum(x*w for x, w in zip(col, weights, strict=True))/total
            for col in zip(*profiles, strict=True)]


def dam_controls(curves, known, start, lag):
    stop = start-lag+1
    assert len(known) == stop and stop >= 7
    reg = 7*fmean(curves["calendar"])
    multiplier = (sum(known[-7:])+reg)/(sum(curves["smooth"][stop-7:stop])+reg)
    baseline = {k: v[start:start+14] for k, v in curves.items()}
    baseline["held"] = [known[-1]]*14
    baseline["recent"] = [x*(1+(multiplier-1)*exp(-i/14)) for i, x in enumerate(baseline["smooth"])]
    if lag == 3:
        assert baseline == bon.predict(curves, known, start)
    return baseline


def river_inputs(folder, season):
    study = read(BON/"runs.json")
    assert sha256(bon.RULES.read_bytes()).hexdigest() == study["rules_sha256"]
    code, rule, first, end = bon.RUNS["spring" if season == "april_may" else "fall"]
    # Local dates for the verified spring subset. Keep the original spring definition.
    added = season == "april_may"
    if added:
        assert season not in bon.RUNS
        bon.RUNS[season] = code, rule, (4, 1), end
    try:
        config = tomllib.loads(bon.RULES.read_text("utf8"))[rule]
        history = {}
        for year in range(2005, 2026):
            raw, stamp = bon.read_year(folder/f"BON{year}.csv", year)
            assert stamp["content_sha256"] == study["inputs"][str(year)]["content_sha256"]
            history[year], _ = bon.counts(raw, year, season)
        cases = {}
        for record in study["runs"][season]["years"]:
            year = record["year"]
            previous = [y for y in range(year-10, year) if history[y] is not None]
            assert previous == record["prior"]
            if history[year] is None or len(previous) < 8:
                assert record["excluded"]
                continue
            assert "excluded" not in record
            prior = [history[y] for y in previous]
            curve = bon.reference(prior, season, year, config)
            cases[year] = prior, curve, history[year]
        return cases
    finally:
        if added:
            del bon.RUNS[season]


def lock_inputs():
    snapshot = read(LOCK/"counts.json")
    assert snapshot["chart_species"] == "sockeye"
    counts = {}
    for y in locks.TRAIN+locks.TEST:
        assert snapshot["years"][str(y)]["eligible"]
        counts[y] = {d: snapshot["observations"][str(y)][d] for d in locks.DATES}
    calendar = locks.calendar({y: counts[y] for y in locks.TRAIN})
    prior = [list(counts[y].values()) for y in locks.TRAIN]
    return {y: (prior, {"calendar": calendar}, list(counts[y].values())) for y in locks.TEST}


def forecast(prior, base, known, start, lag, ballard):
    if ballard:
        history = dict(zip(locks.DATES[:len(known)], known, strict=True))
        record = locks.predict(history, base["calendar"], locks.DATES[start], lag)
        methods = {k: [r[k] for r in record["predictions"]] for k in locks.METHODS}
        methods["smooth"] = methods["calendar"]
    else:
        methods = dam_controls(base, known, start, lag)
    radius = 2 if ballard else 3
    profiles = [smoothed(p, radius)[start:start+14] for p in prior]
    equal = [fmean(col) for col in zip(*profiles, strict=True)]
    assert all(isclose(x, y) for x, y in zip(equal, methods["smooth"], strict=True))
    methods["similar"] = projection(prior, known, start, lag, radius)
    return methods


def trials(cases, lag, ballard):
    records = {}
    for year, (prior, base, measured) in cases.items():
        starts = [locks.DATES.index(d) for d in locks.STARTS] if ballard else range(13, len(measured)-13)
        records[year] = {}
        for i in starts:
            known = measured[:i-lag+1]
            predictions = forecast(prior, base, known, i, lag, ballard)
            truth = measured[i:i+14]
            records[year][i] = {k: [v-x for v, x in zip(seq, truth, strict=True)]
                                for k, seq in predictions.items()}
    return records


def metrics(sample):
    return dict(rmse=bon.rmse(sample), bias=fmean(sample), mae=fmean(map(abs, sample)),
                p10=bon.quantile(sample, .1), p90=bon.quantile(sample, .9))


def summary(records, indices, ballard, total=False):
    methods = FLOW if ballard else (*FLOW, "season")
    dates = {(year, start+i) for year, attempts in records.items() for start in attempts for i in indices}
    n = sum(len(r) for r in records.values())
    scores = {}
    for name in methods:
        errors = {}
        for year, attempts in records.items():
            by_start = [[row[name][i] for i in indices] for row in attempts.values()]
            errors[str(year)] = list(map(fsum, by_start)) if total else [e for row in by_start for e in row]
        pooled = metrics([e for seq in errors.values() for e in seq])
        annual = {key: metrics(values) for key, values in errors.items()}
        score = pooled["rmse"] if ballard else fmean(a["rmse"] for a in annual.values())
        scores[name] = dict(score=score, pooled=pooled, annual=annual)
    return dict(dates=len(dates), n=n if total else n*len(indices), scores=scores)


def decision(report, ballard):
    bad = []
    years = [str(y) for y in report["years"]]
    if len(years) < 4 or (ballard and report["starts"] != 16):
        bad.append("coverage")
    week = report["bands"]["8-14"]["scores"]
    for name in ("smooth", "recent"):
        if week["similar"]["score"] > .95*week[name]["score"]:
            bad.append("week two vs "+name)
    for name in ("held", "calendar"):
        for label in (BANDS if ballard else ("1-3", "8-14")):
            scores = report["bands"][label]["scores"]
            if scores["similar"]["score"] > .95*scores[name]["score"]:
                bad.append(label+" vs "+name)
        if ballard:
            total = report["total"]["scores"]
            if total["similar"]["pooled"]["mae"] > .95*total[name]["pooled"]["mae"]:
                bad.append("total vs "+name)
            pairs = [(week["similar"]["annual"][y]["rmse"], week[name]["annual"][y]["rmse"]) for y in years]
            if sum(a < b for a, b in pairs) < 3:
                bad.append("annual wins vs "+name)
            if any(a > 1.10*b for a, b in pairs):
                bad.append("annual loss vs "+name)
    if not ballard:
        for lead, block in report["daily"].items():
            scores = block["scores"]
            if scores["similar"]["score"] > 1.1*scores["calendar"]["score"]:
                bad.append("day "+lead+" vs calendar")
    return dict(passed=not bad, failed=bad)


def evaluate(cases, lag, ballard=False):
    records = trials(cases, lag, ballard)
    report = dict(years=sorted(records), starts=sum(map(len, records.values())), lag=lag,
                  daily={str(i+1): summary(records, [i], ballard) for i in range(14)},
                  bands={k: summary(records, band, ballard) for k, band in BANDS.items()},
                  total=summary(records, range(14), ballard, total=True))
    if ballard:
        reference = read(LOCK/"passage.json")["delays"][str(lag)]
        for k in locks.METHODS:
            for label in BANDS:
                assert isclose(report["bands"][label]["scores"][k]["score"],
                               reference["bands"][label][k]["rmse"], abs_tol=1e-6)
    report["decision"] = decision(report, ballard)
    return report


def calculate(folder):
    experiments = {}
    for season in ("april_may", "fall"):
        runs = river_inputs(folder, season)
        for group, years in bon.PERIODS.items():
            cases = {y: v for y, v in runs.items() if y in years}
            experiments[season+"_"+group] = {str(lag): evaluate(cases, lag) for lag in DELAY}
    experiments["ballard"] = {str(lag): evaluate(lock_inputs(), lag, True) for lag in DELAY}
    return locks.rounded(experiments)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    result = calculate(parser.parse_args().folder)
    locks.save(HERE/"results.json", result)
    for group, delays in result.items():
        for key, part in delays.items():
            print(group, key, part["starts"], part["total"]["dates"],
                  [round(part["bands"]["8-14"]["scores"][k]["score"]) for k in FLOW],
                  part["decision"]["passed"])
