"""Retest only the passing harbor stations from a 14 UTC observation cutoff."""

from harbor_tendency import HERE, evaluate, fishing, fit, prior, read, save

ELIGIBLE = ("8518750", "8531680")
DELAYS = (2, 6)
CUTOFF = 14
OFFSET = 23 - CUTOFF


def run():
    baseline = read(HERE / "tendency.json")
    stations = read(prior.HERE / "stations.json")["hourly"]
    rule = fishing.load(HERE.parents[2] / "regions/ny-harbor")["hudson_striped_bass"]
    results = {}
    for site in ELIGIBLE:
        data = prior.inputs(stations[site])
        for delay in DELAYS:
            key = f"{site}-{delay}"
            assert baseline[key]["decision"]["passed"]
            # The original clock counts backwards from 23 UTC on the same date.
            lag = delay + OFFSET
            model = prior.learn(data, lag)
            adjusted = fit(data, lag, model)
            control = prior.rounded(prior.evaluate(data, lag, model, rule))
            trial = evaluate(data, lag, model, adjusted, rule, control)
            trial.update(cutoff_hour=CUTOFF, delay=delay, base=model)
            results[key] = prior.rounded(trial)
    return results


if __name__ == "__main__":
    reports = run()
    save(HERE / "morning.json", reports)
    for key, report in reports.items():
        early = report["scores"]["1-3"]
        print(key, early["n"], [(m, round(early[m]["rmse"], 4), early[m]["wrong"])
                               for m in ("held", "fixed", "fitted", "trial")])
        print(report["decision"])
