"""First weather-dependent Longview hindcast. No later observations enter a prediction."""

import argparse
from collections import defaultdict
import csv
from pathlib import Path
from math import exp, expm1

from weather_inputs import HERE, checked, read, save, utc, H, LEADS, cycles
from intake_columbia import instant, original_time, DAY
import longview as base

AIR_NAME = "USC00454769.csv"
TAU = 14 * DAY
K = 20.0
CAPACITY = 4.186e6
DEPTH = 13.8064
METHODS = (*base.METHODS, "weather")


def air_normal(folder):
    meta = checked(folder, "fetch.jsonl")[AIR_NAME]
    assert meta["url"].endswith("/normals-daily/1991-2020/access/" + AIR_NAME)
    assert original_time(meta) < min(cycles())
    result = {}
    with (folder / AIR_NAME).open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            assert row["STATION"] == "USC00454769" and row["NAME"] == "LONGVIEW, WA US"
            assert float(row["LATITUDE"]) == 46.1506 and float(row["LONGITUDE"]) == -122.9164
            key = row["DATE"]
            assert key not in result and key == row["month"] + "-" + row["day"]
            assert not row["meas_flag_DLY-TAVG-NORMAL"].strip()
            assert row["comp_flag_DLY-TAVG-NORMAL"] == "S" and int(row["years_DLY-TAVG-NORMAL"]) >= 24
            result[key] = (float(row["DLY-TAVG-NORMAL"]) - 32) * 5 / 9
    assert len(result) == 366
    return dict(receipt=meta, celsius=result)


def anomaly(t, air, normal):
    """Linear interpolation of issued air only, against the local standard date."""
    a = t // (6 * H) * (6 * H)
    weight = (t - a) / (6 * H)
    return (1 - weight) * air[a] + weight * air[a + 6 * H] - normal[utc(t - 8 * H)[5:10]]


def heat(last, targets, air, normal):
    """Exact hourly forcing response, added to the unmodified seasonal memory."""
    factor = exp(-H / TAU)
    gain = -expm1(-H / TAU) * TAU * K / (CAPACITY * DEPTH)
    extra = 0.0
    result = {}
    for t in range(last + H, max(targets) + H, H):
        extra = factor * extra + gain * anomaly(t - H // 2, air, normal)
        if t in targets:
            result[t] = extra
    assert result.keys() == targets.keys()
    return result


def forecast(run, history, calendar, normal, delay):
    c = run["origin"]
    field = run["gefs"]
    assert c in (*cycles(), *cycles(2023)) and delay in (2, 6)
    assert all(t <= c - delay * H for t in history)
    info, out = base.predict(history, calendar, c, delay)
    if not field["complete"]:
        return info | dict(error="incomplete issue"), {}
    if not out:
        return info, {}
    issue = field["issue"]
    assert issue == c - 15 * H and issue <= field["ready"] <= c
    assert [p[0] for p in field["series"]] == [issue + lead * H for lead in LEADS]
    assert [row[0] for row in field["receipts"]] == list(LEADS)
    assert max(max(row[3], row[6]) for row in field["receipts"]) == field["ready"]
    delta = heat(instant(info["last"]), out, dict(field["series"]), normal)
    for t, p in out.items():
        p["weather"] = p["memory"] + delta[t]
    return info, out


def wrong(grid):
    return sum(x for i, row in enumerate(grid) for j, x in enumerate(row) if i != j)


def misses(grid, level):
    return dict(
        missed=sum(sum(r[:level]) for r in grid[level:]), false_warm=sum(sum(r[level:]) for r in grid[:level])
    )


def score(groups, periods, methods):
    output = base.combine(groups, periods, methods)
    for name, (first, last) in periods.items():
        item = output[name]
        item["starts"] = len({r[0] for d in range(first, last + 1) for r in groups[d]})
        if not item["n"]:
            continue
        for method in methods:
            record = item[method]
            record["width"] = record["p90"] - record["p10"]
            grid = record["thermal_counts"]
            record["wrong"] = wrong(grid)
            record["at18"] = misses(grid, 1)
            record["at20_5"] = misses(grid, 2)
    return output


def evaluate(rows, monthly, normal, delay):
    measured = dict(monthly["hourly"])
    assert len(measured) == len(monthly["hourly"])
    full, common = defaultdict(list), defaultdict(list)
    status = []
    for run in rows:
        c = run["origin"]
        assert c == run["sscofs"]["cycle"]
        past = {t: v for t, v in measured.items() if t <= c - delay * H}
        info, trial = forecast(run, past, monthly["calendar"], normal, delay)
        agency, eligible = base.agency_hours(run["sscofs"])
        counts = [0] * 14
        paired = [0] * 3
        for t, p in trial.items():
            if t not in measured:
                continue
            day = (t - c - 1) // DAY + 1
            y = measured[t]
            counts[day - 1] += 1
            full[day].append((c, t, y, p))
            if t in agency:
                assert t in eligible
                estimate, lo, hi = agency[t]
                common[day].append((c, t, y, p | dict(noaa=estimate, bounds=base.bounds(y, lo, hi))))
                paired[day - 1] += 1
        status.append(
            info
            | dict(
                counts=counts,
                paired=paired,
                full=base.supported(counts, [24] * 14),
                official=base.supported(paired, run["counts"]["eligible"]),
            )
        )
    result = dict(
        status=status,
        full=score(full, base.DAYS | base.BANDS, METHODS),
        official=score(common, base.SHORT, (*METHODS, "noaa")),
    )
    return result | dict(failures=decision(result))


def decision(result):
    failures = []
    for scope in ("full", "official"):
        if sum(r[scope] for r in result["status"]) < 2:
            failures.append(scope + " coverage")
        for period in ("1-3", "1", "2-3", "4-7", "8-14") if scope == "full" else tuple(base.SHORT):
            r = result[scope][period]
            if not r["n"]:
                failures.append(scope + " missing " + period)
                continue
            w = r["weather"]
            relative = period in ("1-3", "8-14")
            controls = {"held": r["held"]["rmse"]}
            if scope == "full":
                controls.update({k: r[k]["rmse"] for k in ("seasonal", "memory")})
            else:
                controls["profile_minimum"] = r["profile_minimum_rms"]
            for name, value in controls.items():
                if (relative and value == 0) or w["rmse"] > value * (0.95 if relative else 1.05):
                    failures.append(f"{scope} {period} error vs {name}")
            if period == "8-14" and w["width"] >= r["memory"]["width"]:
                failures.append("week two error spread")
    for name in ("memory", "held"):
        if (
            sum(
                result["full"][str(d)].get("weather", {}).get("wrong", 0)
                - result["full"][str(d)].get(name, {}).get("wrong", 0)
                for d in range(1, 15)
            )
            > 0
        ):
            failures.append("band errors vs " + name)
    return failures


def calculate(source, normal):
    assert [r["origin"] for r in source["runs"]] == list(cycles())
    assert all(len(source["gates"][k]) >= 2 for k in ("full", "official"))
    results = {}
    for m, data in source["months"].items():
        runs = [r for r in source["runs"] if r["month"] == m]
        for delay in (2, 6):
            results[f"{m}-{delay}"] = evaluate(runs, data, normal["celsius"], delay)
    return dict(advance=all(not item["failures"] for item in results.values()), results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--normals", type=Path)
    args = parser.parse_args()
    if args.normals:
        save(HERE / "normals.json", air_normal(args.normals))
    result = calculate(read(HERE / "inputs.json"), read(HERE / "normals.json"))
    save(HERE / "scores.json", result)
    for key, item in result["results"].items():
        print(key, "failures", len(item["failures"]))
        for s, t in (("full", "1-3"), ("full", "8-14"), ("official", "1-3")):
            r = item[s][t]
            print(s, t, r["n"], *[round(r[k]["rmse"], 3) for k in (*METHODS, "noaa") if k in r])
    print(result["advance"])
