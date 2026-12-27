"""Build regional indicators before reading any interviews. Never infer a fishing location."""

from datetime import date, timedelta
from pathlib import Path
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hudson_bass_heat_20261227"))
sys.path.insert(0, str(HERE.parent / "harbor_forecast_20261227"))
import harbor_signal as sample
from harbor_tendency import HERE as THERMAL, adjusted, features, fishing, prior, read

SITES = ("8518750", "8531680")
DAY = timedelta(days=1)


def regional_signals():
    """Pair exactly the same two gauges at a common 23 UTC origin for each day and lead."""
    archive = read(sample.HEAT)["hourly"]
    models = read(THERMAL / "tendency.json")
    earlier = read(prior.HERE / "decay.json")
    bands = fishing.load(sample.RULE.parent)["hudson_striped_bass"]["temperature_bands"]
    dates = sorted({date(y, 1, 1) + j * DAY for ys in sample.PERIODS.values() for y in ys
                    for j in range(-14, (date(y + 1, 1, 1) - date(y, 1, 1)).days - 1)})
    by_site = {}
    for site in SITES:
        hours, normal, _ = prior.inputs(archive[site])
        keys, predictions = [], []
        for lag in sample.DELAYS:
            ident = f"{site}-{lag}"
            assert models[ident]["decision"]["passed"]
            base = earlier[ident]["fit"]
            trained = models[ident]["fit"]
            for start in dates:
                state = prior.recent(hours, normal, start, lag)
                if not state:
                    continue
                t = start.toordinal() * 24 + 23 - lag
                last = [hours[i] for i in range(t-23, t+1) if i in hours]
                if len(last) < 20:
                    continue
                signal = features(hours, normal, start, lag, state)
                coeffs = trained[prior.season(start + DAY)]
                for d, p in prior.predict(state, start, normal, base):
                    lead = (d-start).days
                    keys.append((d, lag, lead))
                    predictions.append([adjusted(lead, p[-1], signal, coeffs), fmean(last)])
        scores = fishing.band_score(predictions, bands, False, "temperature_bands")
        assert len(set(keys)) == len(keys)
        by_site[site] = dict(zip(keys, scores, strict=True))
    pair = {}
    for key in by_site[SITES[0]].keys() & by_site[SITES[1]].keys():
        pair[key] = tuple(sample.combine({site: float(by_site[site][key][i]) for site in SITES})
                          for i in range(2))
    return pair


def collect(folder):
    signals = regional_signals()
    daily = sample.grouped_days(folder)
    chosen = [{}, {}]
    for d, (n, y) in daily.items():
        if not all((d, lag, lead) in signals for lag, lead in sample.KEYS):
            continue
        for i in range(2):
            chosen[i][d] = n, y, {key: signals[d, *key][i] for key in sample.KEYS}
    result = dict(hashes=sample.source_hashes(), methods={})
    for label, selected in zip(("forecast", "held"), chosen, strict=True):
        periods = {p: sample.support(daily, selected, p) for p in sample.PERIODS}
        result["methods"][label] = dict(periods=periods, qualified=all(g["qualified"] for g in periods.values()))
    result["qualified"] = all(x["qualified"] for x in result["methods"].values())
    return result, chosen


if __name__ == "__main__":
    coverage, _ = collect(Path(sys.argv[1]))
    sample.save(HERE / "coverage.json", coverage)
    for method, entry in coverage["methods"].items():
        for k, row in entry["periods"].items():
            print(method, k, row["sample"], row["kept"], row["dates"], row["failed"])
