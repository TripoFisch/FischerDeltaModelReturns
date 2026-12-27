"""Partition fixed Little Falls forecast errors. Upstream observations verify only."""
import argparse
from collections import Counter
from math import fsum, isclose, sqrt
from pathlib import Path

from route import BANDS, H, HERE, KCFS, SOURCE, calculate, parse, read, rounded, save, transfer

SITES = {"PINN4": "01381900", "PPPN4": "01388500"}
TERMS = ("pine", "pompton", "balance")
TRIALS = {"autumn": "autumn-6-6", "december": "december-6-snapshot"}


def split(first, second, a, b, outlet, frozen):
    assert isclose(first + second, frozen, abs_tol=1e-7)
    terms = dict(pine=first-a, pompton=second-b, balance=a+b-outlet)
    assert isclose(sum(terms.values()), frozen - outlet, abs_tol=1e-7)
    return terms | dict(total=first+second-outlet)


def quantile(values, weights, p):
    expected = p * fsum(weights)
    mass = 0
    for value, weight in sorted(zip(values, weights)):
        mass += weight
        if mass >= expected - 1e-10:
            return value
    raise ValueError("no weighted sample")


def account(rows, equal_time):
    times = Counter(r["target"] for r in rows)
    weights = [1/times[r["target"]] if equal_time else 1 for r in rows]
    total = fsum(weights)
    denominator = fsum(w*r["total"]**2 for w, r in zip(weights, rows))
    metrics = {}
    if not total or not denominator:
        return dict(priority=None)
    for label in (*TERMS, "total"):
        values = [r[label] for r in rows]
        cross = fsum(w*r[label]*r["total"] for w, r in zip(weights, rows))
        mean = fsum(w*v for w, v in zip(weights, values)) / total
        rms = sqrt(fsum(w*v**2 for w, v in zip(weights, values))/total)
        metrics[label] = dict(mean=mean, rms=rms, share=cross/denominator,
                              p10=quantile(values, weights, .1), p90=quantile(values, weights, .9))
    assert isclose(fsum(metrics[k]["share"] for k in TERMS), 1)
    leaders = [k for k in TERMS if metrics[k]["share"] > .5
               and all(metrics[k]["rms"] > metrics[other]["rms"] for other in TERMS if other != k)]
    return metrics | dict(priority=leaders[0] if leaders else None)


def summarize(rows):
    selected = [r for r in rows if "total" in r]
    return dict(planned=len(rows), n=len(selected), qualified=bool(rows) and len(selected) >= .9 * len(rows),
                starts=len({x["issue"] for x in selected}), distinct=len({x["target"] for x in selected}),
                by_forecast=account(selected, False), by_time=account(selected, True))


def verify(period, logged, controls, archive):
    prior = {s["issue"]: s["earlier_issues"] for s in logged["audit"] if "earlier_issues" in s}
    flows = {site: {row["issued"]: row["kcfs"] for row in archive[site]} for site in SITES}
    details = []
    for row in logged["pairs"]:
        c, t = row["issue"], row["target"]
        times = prior[c]
        assert all(q <= c - 6*H for q in times)
        previous = [flows[site][q] for site, q in zip(SITES, times, strict=True)]
        first, second = transfer(previous, t, 6)
        before = t - 6*H
        info = dict(issue=c, target=t, departure=before)
        if all(before in controls[site] for site in SITES):
            info.update(split(first, second, controls["PINN4"][before], controls["PPPN4"][before],
                              row["observed"], row["predictions"]["sum"]))
        details.append(info)
    scores = {k: summarize([r for r in details if a*H < r["target"] - r["issue"] <= b*H])
              for k, (a, b) in BANDS.items()}
    return dict(period=period, residuals=details, scores=scores)


def report():
    models = read(HERE / "comparison.json")
    assert models == calculate()
    inputs = read(SOURCE / "upstream.json")["archive"]
    actual = read(HERE / "incoming.json")
    controls = {s: {t: q*KCFS/1000 for t, q, _ in obj["measurements"]} for s, obj in actual.items()}
    result = {k: verify(k, models[target], controls, inputs[k]) for k, target in TRIALS.items()}
    blocks = [g for d in result.values() for g in d["scores"].values()]
    winners = {g[key]["priority"] for g in blocks for key in ("by_forecast", "by_time")}
    supported = all(g["qualified"] for g in blocks)
    return rounded(dict(periods=result, qualified=supported,
                        priority=winners.pop() if supported and len(winners) == 1 else None))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    a = p.parse_args()
    if a.folder:
        save(HERE / "incoming.json", {s: parse(a.folder, code, code, 3) for s, code in SITES.items()})
    summary = report()
    save(HERE / "budget.json", summary)
    print(summary["qualified"], summary["priority"])
    for name, result in summary["periods"].items():
        for k, g in result["scores"].items():
            print(name, k, g["n"], g["distinct"], g["by_forecast"]["priority"], g["by_time"]["priority"])
            if g["n"]:
                for key in ("rms", "share"):
                    print(key, [round(g["by_forecast"][term][key], 3) for term in TERMS])
