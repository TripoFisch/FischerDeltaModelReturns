"""Test a three-day temperature adjustment. Keep all later estimates unchanged."""

from collections import defaultdict
from datetime import timedelta
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harbor_heat_20261227"))
import local_decay as prior
from thermometers import SEASONS, SITES, fishing, read, save

SHORT = (1, 2, 3)
CONTROLS = ("held", "fixed", "fitted")


def features(hours, normal, start, delay, state):
    """Differences of means at the observation cutoff, with no imputation after it."""
    t = start.toordinal() * 24 + 23 - delay
    available = [hours[h] - normal[h // 24] for h in range(t, t - 24, -1) if h in hours]
    assert len(available) >= 19
    short = sum(h in hours for h in range(t, t - 6, -1))
    day = prior.fmean(available)
    latest = prior.fmean(available[:short]) if short >= 4 else day
    return day - state[2], latest - day


def fit(data, delay, model):
    hours, normal, obs = data
    pairs = defaultdict(list)
    for start in prior.origins(prior.EARLY, 1):
        state = prior.recent(hours, normal, start, delay)
        if state is None:
            continue
        label = prior.season(start + timedelta(days=1))
        signals = features(hours, normal, start, delay, state)
        for target, forecast in prior.predict(state, start, normal, model):
            lead = (target - start).days
            if lead not in SHORT:
                break
            assert target.year in prior.EARLY
            if target in obs:
                pairs[label, lead].append((target.year, signals, obs[target] - forecast[-1]))
    out = {}
    for label in SEASONS:
        out[label] = {}
        for lead in SHORT:
            rows = pairs[label, lead]
            years = sorted({year for year, _, _ in rows})
            assert len(rows) >= 100 and len(years) >= 5
            x = np.array([v for _, v, _ in rows])
            y = np.array([err for _, _, err in rows])
            weights = np.linalg.solve(x.T @ x + 0.01 * len(rows) * np.eye(2), x.T @ y)
            out[label][str(lead)] = dict(n=len(rows), years=years, weights=[round(float(w), 12) for w in weights])
    return out


def adjusted(lead, base, signals, trained):
    if lead not in SHORT:
        return base
    change = sum(a * b for a, b in zip(signals, trained[str(lead)]["weights"], strict=True))
    return base + max(-2., min(2., change))


def assess(scores, starts):
    failures = [k + " coverage" for k, years in starts.items() if sum(n >= 6 for n in years.values()) < 3]
    early = scores["1-3"]
    for control in CONTROLS:
        if early[control]["rmse"] == 0 or early["trial"]["rmse"] > 0.95 * early[control]["rmse"]:
            failures.append("early RMSE vs " + control)
        if early["trial"]["wrong"] > early[control]["wrong"]:
            failures.append("early ratings vs " + control)
        annual = [scores[f"{y}-1-3"] for y in prior.LATE if f"{y}-1-3" in scores]
        if 2 * sum(g["trial"]["rmse"] < g[control]["rmse"] for g in annual) <= len(annual):
            failures.append("years vs " + control)
        for label in [*map(str, SHORT), *("early-" + key for key in SEASONS)]:
            if label not in scores or scores[label]["trial"]["rmse"] > 1.05 * scores[label][control]["rmse"]:
                failures.append(label + " vs " + control)
    for key in ("4-7", "8-14"):
        group = scores[key]
        assert group["trial"] == group["fitted"]
        if group["trial"]["rmse"] >= group["held"]["rmse"]:
            failures.append(key + " vs held")
    return dict(passed=not failures, failures=failures)


def evaluate(data, delay, model, correction, rule, reference):
    hours, normal, obs = data
    groups = defaultdict(list)
    excluded = []
    starts = {label: {str(y): 0 for y in prior.LATE} for label in SEASONS}
    for start in prior.origins(prior.LATE, 7):
        state = prior.recent(hours, normal, start, delay)
        if not state:
            excluded.append([str(start), "inputs"])
            continue
        signals = features(hours, normal, start, delay, state)
        predictions = list(prior.predict(state, start, normal, model))
        label = prior.season(start + timedelta(days=1))
        trial = [adjusted(i, p[-1], signals, correction[label]) for i, (_, p) in enumerate(predictions, 1)]
        if len(predictions) < 14 or any(t not in obs for t, _ in predictions):
            excluded.append([str(start), "targets"])
            continue
        starts[label][str(start.year)] += 1
        for lead, (target, original) in enumerate(predictions, 1):
            band = next(k for k, (a, b) in prior.BANDS.items() if a <= lead <= b)
            keys = [str(lead), label, band, f"{start.year}-{band}"]
            if lead in SHORT:
                keys.append("early-" + label)
            for k in keys:
                groups[k].append((target, obs[target], original, trial[lead - 1]))
    assert starts == reference["starts"] and excluded == reference["excluded"]
    scores = {}
    for key, rows in groups.items():
        old = prior.score([(t, z, p) for t, z, p, _ in rows], rule)
        if not key.startswith("early-"):
            assert prior.rounded(old) == reference["scores"][key]
        single = prior.score([(t, z, [*p[:-1], u]) for t, z, p, u in rows], rule)
        scores[key] = dict(**old, trial=single["fitted"])
    return dict(starts=starts, excluded=excluded, scores=scores, fit=correction, decision=assess(scores, starts))


def run():
    reference = read(prior.HERE / "decay.json")
    stations = read(prior.HERE / "stations.json")["hourly"]
    rule = fishing.load(HERE.parents[2] / "regions/ny-harbor")["hudson_striped_bass"]
    results = {}
    for site in SITES:
        data = prior.inputs(stations[site])
        for delay in (2, 6):
            key = f"{site}-{delay}"
            model = prior.learn(data, delay)
            assert prior.rounded(model) == reference[key]["fit"]
            correction = fit(data, delay, model)
            results[key] = prior.rounded(evaluate(data, delay, model, correction, rule, reference[key]))
    return results


if __name__ == "__main__":
    reports = run()
    save(HERE / "tendency.json", reports)
    for key, report in reports.items():
        early = report["scores"]["1-3"]
        print(key, [(m, round(early[m]["rmse"], 4), early[m]["wrong"]) for m in (*CONTROLS, "trial")])
        print(report["decision"])
