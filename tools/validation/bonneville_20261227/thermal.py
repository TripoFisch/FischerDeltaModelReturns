"""Pair the two frozen thermal tests with authentic Bonneville project dates."""
import argparse
import json
import math
from pathlib import Path
from statistics import fmean
import sys
import tomllib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import passage as fish  # noqa: E402

WATER = ("held", "calendar", "residual")
COUNTS = ("held", "calendar", "recent", "thermal")


def forecast(baseline, recent, start):
    """Use a three-day observed average relative to seasonal conditions."""
    assert len(recent) == 3
    offset = fmean(recent) - fmean(baseline[start - 5:start - 2])
    normal = baseline[start:start + 14]
    return dict(calendar=normal, held=[recent[-1]] * 14,
                residual=[t + offset * math.exp(-(i + 3) / 14) for i, t in enumerate(normal)])


def weight_curve(curves, prior, current):
    """Only the previous seven temperatures come from the year being tested."""
    assert len(current) == 7
    if None in current:
        return curves, False
    pool = [(values, fmean(temps)) for values, temps in prior if None not in temps]
    if len(pool) < 8:
        return curves, False
    weights = [math.exp(-.5 * ((t - fmean(current)) / 1.5)**2) for _, t in pool]
    if sum(weights)**2 < 4 * sum(w * w for w in weights):
        return curves, False
    weighted = [sum(w * v[i] for w, (v, _) in zip(weights, pool, strict=True)) / sum(weights)
                for i in range(len(curves["calendar"]))]
    mean = [(a + b) / 2 for a, b in zip(weighted, curves["calendar"], strict=True)]
    return fish.curves_from_mean(curves["season"], mean), True


def metric(trials, days, arm, boundaries):
    sample = [(t[arm][d], t["truth"][d]) for t in trials for d in days]
    errors = [a - b for a, b in sample]
    out = dict(n=len(sample), rmse=fish.rmse(errors), mae=fmean(map(abs, errors)),
               bias=fmean(errors), p10=fish.quantile(errors, .1), p90=fish.quantile(errors, .9))
    if boundaries:
        def band(x):
            return sum(x >= b for b in boundaries)
        # Rows are actual, columns predicted. Empty rows do not earn accuracy.
        mat = [[0] * (len(boundaries) + 1) for _ in range(len(boundaries) + 1)]
        for estimated, actual in sample:
            mat[band(actual)][band(estimated)] += 1
        out["matrix"] = mat
    return out


def summarize(year, trials, arms, boundaries=None):
    split = len(trials) // 2
    def calc(subset, days):
        return {arm: metric(subset, days, arm, boundaries) for arm in arms}
    return dict(year=year, starts=len(trials), daily=[calc(trials, [d]) for d in range(14)],
                bands={b: calc(trials, days) for b, days in fish.BANDS.items()},
                whole=calc(trials, range(14)), within_run={
                    "first": calc(trials[:split], range(14)), "last": calc(trials[split:], range(14))})


def heat(year, temps, boundaries):
    before = [temps[k] for k in range(year - 10, year)]
    valid = [[x for x in group if x is not None] for group in zip(*before, strict=True)]
    if any(len(x) < 8 for x in valid):
        return dict(year=year, excluded="insufficient prior temperature history")
    mean = [fmean(v) for v in valid]
    truth = temps[year]
    expected = len(truth) - 22
    trials = []
    for d in range(9, len(truth) - 13):
        if None in truth[d - 9:d + 14]:
            continue
        trial = forecast(mean, truth[d - 5:d - 2], d)
        trial["truth"] = truth[d:d + 14]
        trials.append(trial)
    if len(trials) < 0.8 * expected:
        return dict(year=year, excluded="under 80% of possible blocks", starts=len(trials), possible=expected)
    return dict(summarize(year, trials, WATER, boundaries), possible=expected)


def migration(year, run, temps, counts, rule, parent):
    if "excluded" in parent:
        return dict(year=year, excluded=parent["excluded"])
    years = parent["prior"]
    assert all(k < year for k in years)
    curves = fish.reference([counts[k] for k in years], run, year, rule)
    truth = counts[year]
    trials = []
    supported = 0
    for d in range(9, len(truth) - 13):
        available = truth[:d - 2]
        prior = [(counts[k], temps[k][d - 9:d - 2]) for k in years]
        alternative, ok = weight_curve(curves, prior, temps[year][d - 9:d - 2])
        supported += int(ok)
        trial = fish.predict(curves, available, d)
        trial["thermal"] = fish.predict(alternative, available, d)["recent"]
        trial["truth"] = truth[d:d + 14]
        trials.append(trial)
    result = summarize(year, trials, COUNTS)
    for day, original in zip(result["daily"], parent["daily"], strict=True):
        for k in ("recent", "held", "calendar"):
            assert all(day[k][key] == value for key, value in original[k].items())
    return dict(result, supported=supported)


def study(root):
    rules = tomllib.loads(fish.RULES.read_text("utf8"))
    parent = json.loads((HERE / "runs.json").read_bytes())
    assert fish.sha256(fish.RULES.read_bytes()).hexdigest() == parent["rules_sha256"]
    raw, temps = {}, {}
    for year in range(2005, 2026):
        raw[year], source = fish.read_year(root / f"BON{year}.csv", year, temps)
        assert source["content_sha256"] == parent["inputs"][str(year)]["content_sha256"]
    out = {"temperature": {}, "passage": {}}
    for run in ("spring", "fall"):
        source_run = "april_may" if run == "spring" else run
        rule = rules[fish.RUNS[run][1]]
        bounds = [b["below"] for b in rule["temperature_bands"][:-1]]
        prior_trials = parent["runs"][source_run]["years"]
        annual = {y: [temps.get(d) for d in fish.dates(y, run)] for y in raw}
        counts = {y: fish.counts(r, y, run)[0] for y, r in raw.items()}
        out["temperature"][source_run] = [heat(y, annual, bounds) for y in range(2015, 2026)]
        out["passage"][source_run] = [migration(row["year"], run, annual, counts, rule, row) for row in prior_trials]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    fish.RUNS["spring"] = "Sp", "spring_chinook_columbia", (4, 1), (5, 31)
    result = study(args.directory)
    raw = (json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode()
    target = HERE / "thermal.json"
    if args.check:
        assert target.read_bytes() == raw
    else:
        with target.open("xb") as f:
            f.write(raw)
    for section, runs in result.items():
        for run, study_years in runs.items():
            print(section, run, "excluded", [(y["year"], y["excluded"]) for y in study_years if "excluded" in y])
