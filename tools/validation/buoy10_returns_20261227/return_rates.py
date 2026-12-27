"""Separate annual salmon abundance and tidal-range signals in historical catch rates."""
import argparse
from collections import Counter
from datetime import date
from importlib.util import module_from_spec, spec_from_file_location
from math import fsum, sqrt
from pathlib import Path
from statistics import fmean

from return_sources import HERE, read, save, verify

ORIGINAL = HERE.parent/"buoy10_20261227"
SECOND = HERE.parent/"buoy10_confirmation_20261227"
LEADS = range(1, 15)
BANDS = ((1, 1), (2, 5), (6, 10), (11, 14))
CONTROLS = ("flat", "week", "tide", "rescaled")
CAL = range(2018, 2023)
TEST = range(2023, 2027)


def verify_original(raw):
    """Check the earlier source versions and rules. Only August 1–21 is scored."""
    spec = spec_from_file_location("buoy10_verification", SECOND/"verify.py")
    old = module_from_spec(spec)
    spec.loader.exec_module(old)
    confirmation = read(SECOND/"results.json")
    assert old.run(raw) == confirmation
    heights, water = old.tide.water(raw)
    assert water == read(ORIGINAL/"tide.json") and water["passed"]
    wa, _ = old.intake.washington(raw)
    assert old.tide.fishing(wa, "chinook", heights) == read(ORIGINAL/"tide-catch.json")["chinook"]
    parameters = old.calibrated(wa, heights)
    new, check = old.ranges(raw, 2026)
    assert check == confirmation["years"]["2026"]["water"]
    heights.update(new)
    assert all(s["water"]["passed"] for s in confirmation["years"].values())
    # Make all estimates on the calendar, without using any future fishing effort.
    base = {}
    for y in (*CAL, *TEST):
        for i in range(1, 22):
            day = date(y, 8, i)
            for lead in LEADS:
                base[day, lead] = old.predict(day, heights[day, lead], parameters[lead])
    states = {"WA": {}, "OR": {}}
    for y in (*CAL, *TEST):
        if y == 2026:
            reports, info = old.washington(raw)
        else:
            reports = [dict(day=t["day"], kept=t["chinook"], anglers=t["anglers"]) for t in wa if t["day"].year == y]
            info = dict(kind="reported anglers")
        states["WA"][y] = reports, info["kind"]
    oregon, desc = old.intake.oregon(raw)
    for y in TEST:
        if y == 2026:
            reports, info = old.oregon2026(raw)
        else:
            reports = [r for r in oregon if r["day"].year == y and r["day"].month == 8
                       and r["day"].day <= 21 and r["anglers"] >= 10]
            info = desc[str(y)]
        states["OR"][y] = reports, info["kind"]
    return base, states, confirmation


def run_input(item, y):
    """Allow only the planning number printed before the season."""
    assert str(y)+"0101" <= item["created"] <= str(y)+"0630"
    assert item["reported"] > 0 and item["reported"] == sum(item["groups"].values())
    return item["reported"]


def fit(reports, base, runs):
    """Use a separate normalizer per lead with and without the new driver."""
    assert set(runs) == set(CAL) == {r["day"].year for r in reports}
    assert all(t.year in CAL and k in LEADS for t, k in base)
    assert len({r["day"] for r in reports}) == len(reports) >= 60
    weeks = Counter((r["day"].day-1)//7 for r in reports)
    assert min(weeks[i] for i in range(3)) >= 10
    count = 100*sum(r["kept"] for r in reports)
    output = {}
    for lead in LEADS:
        terms = [(r["anglers"]*base[r["day"], lead]["tide"], runs[r["day"].year]) for r in reports]
        output[str(lead)] = dict(rescaled=count/fsum(t for t, _ in terms),
                                 salmon=count/fsum(t*run for t, run in terms))
    return output


def predict(tidal, expected_run, params):
    assert expected_run > 0 and set(tidal) == {"flat", "week", "tide"}
    return dict(**tidal, rescaled=tidal["tide"]*params["rescaled"],
                salmon=tidal["tide"]*expected_run*params["salmon"])


def spread(errors, effort):
    ordered = sorted(errors)

    def q(p):
        u = p*(len(ordered)-1)
        i = int(u)
        return ordered[i]+(u-i)*(ordered[min(i+1, len(ordered)-1)]-ordered[i])

    def avg(values):
        return fsum(n*x for n, x in zip(effort, values, strict=True))/sum(effort)

    return dict(rmse=sqrt(avg(e*e for e in errors)), bias=avg(errors), mae=avg(map(abs, errors)),
                unweighted=sqrt(fmean(v*v for v in errors)), p10=q(.1), p90=q(.9))


def scores(rows, projections, leads):
    pairs = [(r, projections[r["day"], k]) for r in rows for k in leads]
    effort = [r["anglers"] for r, _ in pairs]
    scores = {}
    for key in (*CONTROLS, "salmon"):
        errors = [p[key]-100*r["kept"]/r["anglers"] for r, p in pairs]
        scores[key] = spread(errors, effort)
    return scores


def blocks(rows, projections, kind):
    assert len({r["day"] for r in rows}) == len(rows)
    assert all(r["day"].year in TEST and r["anglers"] >= 10 and r["kept"] >= 0 for r in rows)
    assert all(r["day"].month == 8 and r["day"].day <= 21 for r in rows)
    return dict(denominator=kind, dates=len(rows), effort=sum(r["anglers"] for r in rows),
                weeks=[sum((r["day"].day-1)//7 == i for r in rows) for i in range(3)],
                kept=sum(r["kept"] for r in rows),
                daily={str(k): scores(rows, projections, [k]) for k in LEADS},
                bands={f"{i}-{j}": scores(rows, projections, range(i, j+1)) for i, j in BANDS})


def check_blocks(report):
    failures = []
    if report["dates"] < 14 or min(report["weeks"]) < 1 or len(report["daily"]) != 14:
        failures.append("coverage")
    for unit, limit in (("daily", 1.05), ("bands", .95)):
        for label, block in report[unit].items():
            best = min(CONTROLS, key=lambda k: block[k]["rmse"])
            if block["salmon"]["rmse"] > limit*block[best]["rmse"]:
                failures.append(f"{unit} {label} vs {best}")
    return failures


def decision(wa, combined, oregon):
    assert set(wa) == set(oregon) == {str(y) for y in TEST}
    errors = check_blocks(combined)
    if combined["dates"] < 50 or any(v["dates"] < 14 or min(v["weeks"]) < 1 for v in wa.values()):
        errors.append("annual coverage")
    for k in ("tide", "rescaled"):
        weeks = {y: x["bands"]["11-14"] for y, x in wa.items()}
        if sum(w["salmon"]["rmse"] < w[k]["rmse"] for w in weeks.values()) < 3:
            errors.append("few years vs "+k)
        for y, w in weeks.items():
            if w["salmon"]["rmse"] > 1.10*w[k]["rmse"]:
                errors.append(y+" vs "+k)
    transfer = {y: check_blocks(blocks) for y, blocks in oregon.items()}
    return dict(washington_failures=errors, oregon_failures=transfer,
                washington_pass=not errors, transfer_pass=not any(transfer.values()))


def calculate(raw):
    support = read(HERE/"support.json")
    verify(support)
    plans = support["early_plans"]
    base, states, previous = verify_original(raw)
    training = [r for y in CAL for r in states["WA"][y][0]]
    params = fit(training, {k: t for k, t in base.items() if k[0].year in CAL},
                 {y: run_input(plans[str(y)], y) for y in CAL})
    # The same forecasts serve both states. Their outcome reports stay separate.
    predictions = {(d, k): predict(control, run_input(plans[str(d.year)], d.year), params[str(k)])
                   for (d, k), control in base.items() if d.year in TEST}
    assert len(predictions) == 4*21*14
    for y in (*CAL, *TEST):
        assert len(states["WA"][y][0]) == support["eligible_dates"][str(y)]
    reports = {}
    for state in ("WA", "OR"):
        reports[state] = {}
        for y in TEST:
            rows, unit = states[state][y]
            report = blocks(rows, predictions, unit)
            source = previous["years"][str(y)].get("oregon" if state == "OR" else "washington")
            if source:
                assert (report["dates"], report["effort"]) == (source["dates"], source["effort"])
                for item in source["leads"]:
                    for method in ("flat", "week", "tide"):
                        before = item[method]["rmse"]
                        after = report["daily"][str(item["lead"])][method]["rmse"]
                        assert abs(before-after) < 1e-9
            reports[state][str(y)] = report
    merged = blocks([r for y in TEST for r in states["WA"][y][0]], predictions, "reported anglers")
    return dict(training_dates=len(training), training_effort=sum(r["anglers"] for r in training),
                calibration=params, WA=reports["WA"], combined_WA=merged, OR=reports["OR"],
                decision=decision(reports["WA"], merged, reports["OR"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", nargs="?", type=Path)
    raw = parser.parse_args().raw
    path = HERE/"rates.json"
    output = calculate(raw) if raw else read(path)
    assert output["decision"] == decision(output["WA"], output["combined_WA"], output["OR"])
    save(path, output)
    print(output["training_dates"], output["training_effort"], output["decision"])
