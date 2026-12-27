"""Date matching in two catch reports. Never merge trip and angler records."""
import argparse
from math import fsum, sqrt
from pathlib import Path
from statistics import fmean, median

import return_rates as rates
from return_sources import HERE, read, save


def per_hundred(r):
    assert r["anglers"] >= 10 and r["kept"] >= 0
    return 100*r["kept"]/r["anglers"]


def means(rows):
    total = sum(r["anglers"] for r in rows)
    return dict(dates=len(rows), effort=total,
                equal=fmean(per_hundred(r) for r in rows),
                weighted=100*sum(r["kept"] for r in rows)/total)


def compare(rows, predictions, leads):
    result = {}
    for method in ("tide", "salmon"):
        errors = [predictions[r["day"], lead][method]-per_hundred(r)
                  for r in rows for lead in leads]
        result[method] = dict(rmse=sqrt(fmean(e**2 for e in errors)),
                              bias=fmean(errors), mae=fmean(map(abs, errors)))
    return result


def summarize(rows, dates, predictions, unit):
    paired = [r for r in rows if r["day"] in dates]
    assert len(paired) == len(dates)
    weeks = {}
    for week in range(3):
        subset = [r for r in paired if (r["day"].day-1)//7 == week]
        weeks[str(week+1)] = means(subset) if subset else dict(dates=0)
    return dict(unit=unit, all_dates=means(rows), common=means(paired), weeks=weeks,
                daily={str(k): compare(paired, predictions, [k]) for k in rates.LEADS},
                bands={f"{a}-{b}": compare(paired, predictions, range(a, b+1)) for a, b in rates.BANDS})


def difference(wa, oregon, dates, unit):
    assert unit == "sampled anglers" and all(d.year == 2024 for d in dates)
    deltas = [per_hundred(oregon[d])-per_hundred(wa[d]) for d in sorted(dates)]
    distribution = rates.spread(deltas, [1]*len(deltas))
    omission = [(fsum(deltas)-v)/(len(deltas)-1) for v in deltas]
    return dict(dates=len(deltas), mean=fmean(deltas), median=median(deltas),
                positive=sum(v > 0 for v in deltas), negative=sum(v < 0 for v in deltas),
                equal=sum(v == 0 for v in deltas),
                p10=distribution["p10"], p90=distribution["p90"],
                min_omission=min(omission), max_omission=max(omission))


def check(reports):
    assert set(reports) == {str(y) for y in rates.TEST}
    failed = []
    for y, pair in reports.items():
        for state in ("WA", "OR"):
            block = pair[state]
            if block["common"]["dates"] < 12 or min(w["dates"] for w in block["weeks"].values()) < 3:
                failed.append(y+" "+state+" coverage")
    year = reports["2024"]
    delta = year["difference"]
    sign = "positive" if delta["mean"] > 0 else "negative"
    if abs(delta["mean"]) <= 5:
        failed.append("small difference")
    if delta[sign]*3 < 2*delta["dates"]:
        failed.append("inconsistent signs")
    if min(delta[k]*delta["mean"] for k in ("min_omission", "max_omission")) <= 0:
        failed.append("one date could change sign")
    contrasts = []
    for state in ("WA", "OR"):
        group = year[state]["bands"]["11-14"]
        contrasts.append(group["salmon"]["rmse"]-group["tide"]["rmse"])
    if contrasts[0]*contrasts[1] >= 0:
        failed.append("same preferred method or tie")
    return dict(passed=not failed, failed=failed)


def calculate(raw):
    # Require the entire original comparison to match, including calibrations.
    frozen = read(HERE/"rates.json")
    assert rates.calculate(raw) == frozen
    base, states, _ = rates.verify_original(raw)
    plans = read(HERE/"support.json")["early_plans"]
    predictions = {(d, k): rates.predict(controls, rates.run_input(plans[str(d.year)], d.year),
                                         frozen["calibration"][str(k)])
                   for (d, k), controls in base.items() if d.year in rates.TEST}
    reports = {}
    for y in rates.TEST:
        (wa, unit), (oregon, other) = [states[s][y] for s in ("WA", "OR")]
        assert unit == "reported anglers"
        a, b = ({r["day"]: r for r in rows} for rows in (wa, oregon))
        assert len(a) == len(wa) and len(b) == len(oregon)
        dates = a.keys() & b.keys()
        pair = dict(WA=summarize(wa, dates, predictions, unit),
                    OR=summarize(oregon, dates, predictions, other))
        if y == 2024:
            pair["difference"] = difference(a, b, dates, other)
        else:
            assert other == "estimated trips"
        reports[str(y)] = pair
    return dict(reports=reports, decision=check(reports))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", nargs="?", type=Path)
    raw = parser.parse_args().raw
    path = HERE/"paired.json"
    output = calculate(raw) if raw else read(path)
    assert output["decision"] == check(output["reports"])
    save(path, output)
    print(output["reports"]["2024"]["difference"], output["decision"])
