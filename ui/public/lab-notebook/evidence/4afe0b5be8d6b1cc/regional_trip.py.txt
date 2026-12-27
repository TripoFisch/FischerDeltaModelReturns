"""Score regional thermal memory on the same dates at all 14 daily leads."""
import argparse
from math import ceil, fsum, isclose
from pathlib import Path
from statistics import fmean

from harbor_signal import DELAYS, HERE, KEYS, LEADS, PERIODS, RULE, extract, fishing, read, save

BANDS = {"1-3": range(1, 4), "4-7": range(4, 8), "8-14": range(8, 15)}
METHODS = ("flat", "calendar", "temperature")


def weights(month, heat, seasonal):
    return dict(flat=1., calendar=seasonal[month-1], temperature=seasonal[month-1]*heat)


def scale(weighted, positives):
    """Give all three methods the same trip-weighted training encounter rate."""
    assert all(0 < weight <= 1 and n > 0 for n, weight in weighted)
    count = sum(n for n, _ in weighted)
    assert 0 < positives < count
    lo, hi = 0., 1/min(w for _, w in weighted)
    for _ in range(64):
        mid = (hi + lo)/2
        if fsum(n*min(1., mid*w) for n, w in weighted) < positives:
            lo = mid
        else:
            hi = mid
    assert isclose(fsum(n*min(1., hi*w) for n, w in weighted), positives)
    return hi


def fit(train, key, seasonal):
    assert train and all(d.year in PERIODS["earlier"] for d in train)
    mass = [(n, weights(d.month, signals[key][0], seasonal)) for d, (n, _, signals) in train.items()]
    positives = sum(y for _, y, _ in train.values())
    return {m: scale([(n, g[m]) for n, g in mass], positives) for m in METHODS}


def outcomes(later, key, seasonal, factors):
    """Predict first. Use the group size and successes only in scoring."""
    assert all(d.year in PERIODS["later"] for d in later)
    for d, (n, y, signals) in later.items():
        w = weights(d.month, signals[key][0], seasonal)
        predicted = {m: min(1., w[m]*factors[m]) for m in METHODS}
        assert 0 <= y <= n and n > 0
        yield d, n, y, predicted


def score(rows):
    # For a band each lead predicts the same sample. Count its trips just once.
    unique = {d: (n, y) for d, n, y, _ in rows}
    count = sum(n for n, _ in unique.values())
    observed = sum(y for _, y in unique.values())
    if not count:
        return None
    leads = len(rows)//len(unique)
    assert len(rows) == leads*len(unique)
    assert sum(n for _, n, _, _ in rows) == leads*count
    table = dict(trips=count, dates=len(unique), observed=observed, leads=leads)
    for method in METHODS:
        errors, mass, loss, day_loss = [], [], [], []
        for _, n, y, pred in rows:
            p = pred[method]
            errors.append(p-y/n)
            mass.append(p*n)
            e = y*(1-p)**2 + (n-y)*p**2
            loss.append(e)
            day_loss.append(e/n)
        expected = fsum(mass)/leads
        errors.sort()
        table[method] = dict(expected=expected, bias=(expected-observed)/count,
                             brier=fsum(loss)/(count*leads), day_brier=fmean(day_loss),
                             p10=errors[ceil(.1*len(errors))-1], p90=errors[ceil(.9*len(errors))-1])
    return table


def summarize(rows):
    return dict(all=score(rows), annual={str(y): score([r for r in rows if r[0].year == y])
                                         for y in PERIODS["later"]})


def judge(output):
    failures = []
    for method in METHODS[:2]:
        for criterion in ("brier", "day_brier"):
            for band, data in output["bands"].items():
                name = " ".join((band, criterion, method))
                overall = data["all"]
                if (overall[method][criterion] == 0
                        or overall["temperature"][criterion] > .98*overall[method][criterion]):
                    failures.append(name + " improvement")
                wins = sum(1 for year in data["annual"].values() if year and
                           year["temperature"][criterion] < year[method][criterion])
                if wins < 3:
                    failures.append(name + " annual")
            for k, data in output["leads"].items():
                block = data["all"]
                if block["temperature"][criterion] > 1.02*block[method][criterion]:
                    failures.append(f"day {k} {criterion} {method} regression")
        g = output["overall"]["all"]
        if abs(g["temperature"]["bias"]) > abs(g[method]["bias"]):
            failures.append(f"bias vs {method}")
    return dict(passed=not failures, failures=failures)


def round_downstream(obj):
    if isinstance(obj, float):
        return round(obj, 10)
    if isinstance(obj, dict):
        return {k: round_downstream(v) for k, v in obj.items()}
    return obj


def evaluate(coverage, chosen):
    if not coverage["qualified"]:
        return {"unscored": True}
    seasonal = fishing.load(RULE.parent)["hudson_striped_bass"]["monthly_season"]
    train = {d: item for d, item in chosen.items() if d.year in PERIODS["earlier"]}
    later = {d: item for d, item in chosen.items() if d.year in PERIODS["later"]}
    assert sum(n for n, _, _ in train.values()) == coverage["periods"]["earlier"]["kept"]
    assert sum(n for n, _, _ in later.values()) == coverage["periods"]["later"]["kept"]
    factors = {k: fit(train, k, seasonal) for k in KEYS}
    scores = dict(training=dict(trips=sum(n for n, _, _ in train.values()),
                                encounters=sum(y for _, y, _ in train.values())), delays={})
    for lag in DELAYS:
        rows = {l: list(outcomes(later, (lag, l), seasonal, factors[lag, l])) for l in LEADS}
        out = dict(scales={str(l): factors[lag, l] for l in LEADS},
                   leads={str(l): summarize(rr) for l, rr in rows.items()},
                   bands={k: summarize([r for l in leads for r in rows[l]]) for k, leads in BANDS.items()},
                   overall=summarize([r for rr in rows.values() for r in rr]))
        out["decision"] = judge(out)
        scores["delays"][str(lag)] = out
    return round_downstream(scores)


def check(scores, coverage):
    assert not scores.get("unscored") and coverage["qualified"]
    n = coverage["periods"]["later"]["kept"]
    for output in scores["delays"].values():
        assert output["decision"] == judge(output)
        for values in (*output["bands"].values(), *output["leads"].values(), output["overall"]):
            total = values["all"]
            years = [block for block in values["annual"].values() if block]
            for key in ("trips", "observed", "dates"):
                assert total[key] == sum(g[key] for g in years)
            assert total["trips"] == n
            for m in METHODS:
                assert isclose(total[m]["expected"], fsum(g[m]["expected"] for g in years), abs_tol=1e-8)
                for metric, weight in (("brier", "trips"), ("day_brier", "dates")):
                    v = fsum(g[m][metric]*g[weight] for g in years) / total[weight]
                    assert isclose(total[m][metric], v, abs_tol=1e-8)
        for band, leads in BANDS.items():
            block = output["bands"][band]["all"]
            for m in METHODS:
                for metric in ("expected", "bias", "brier", "day_brier"):
                    assert isclose(fmean(output["leads"][str(l)]["all"][m][metric] for l in leads),
                                   block[m][metric], abs_tol=1e-8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    raw = parser.parse_args().folder
    evidence = read(HERE / "coverage.json")
    if raw:
        receipt, sample = extract(raw)
        assert receipt == evidence
        save(HERE / "scores.json", evaluate(receipt, sample))
    result = read(HERE / "scores.json")
    check(result, evidence)
    print(result["training"])
    for label, entry in result["delays"].items():
        print(label, entry["overall"]["all"])
        for k, item in entry["bands"].items():
            print(k, [[round(item["all"][m][name], 5) for m in METHODS] for name in ("brier", "day_brier")])
        print("failures", len(entry["decision"]["failures"]))
