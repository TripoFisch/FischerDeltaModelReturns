"""Replay a fixed two-branch translation on the issued Newberg gauge pairs."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
HOUR = 3600
DAY = 24 * HOUR
STEP = HOUR * 6
KCFS = 1000 * 0.3048**3
LAGS = {"SLMO3": 12 * HOUR, "MCMO3": 2 * HOUR}
BANDS = [(1, 1), (2, 5), (6, 10), (11, 14)]


def stamp(value):
    return int(datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp())


def convert(path):
    """Reduce the archived HML export to the two forecast columns actually used."""
    source = json.loads((HERE / "sources.json").read_bytes())["receipts"]["hml.csv"]
    assert sha256(path.read_bytes()).hexdigest() == source["sha256"]
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf8") as raw:
        for row in csv.DictReader(raw):
            lid = row["station"]
            if lid not in LAGS:
                continue
            assert (row["secondaryname"], row["secondaryunits"]) == ("Flow", "kcfs")
            t = stamp(row["forecast_valid[UTC]"])
            groups[lid, stamp(row["issued[UTC]"])].append([t, float(row["secondary_value"])])
    return [dict(lid=k[0], issued=k[1], kcfs=sorted(values)) for k, values in sorted(groups.items())]


def select(drivers, lid, origin, age):
    eligible = [r for r in drivers if r["lid"] == lid and age * HOUR <= origin - r["issued"] <= DAY]
    if not eligible:
        return None
    latest = max(r["issued"] for r in eligible)
    rows = [r["kcfs"] for r in eligible if r["issued"] == latest]
    if len(rows) != 1 or not 37 <= len(rows[0]) <= 40:
        return None
    start = rows[0][0][0]
    if start <= latest or start % STEP:
        return None
    if any(t != start + i * STEP or v < 0 or not math.isfinite(v) for i, (t, v) in enumerate(rows[0])):
        return None
    return latest, rows[0]


def value(curve, t):
    """Hold each edge explicitly. No use of future measurements."""
    i = bisect_left(curve, t, key=lambda item: item[0])
    if i == 0 or i == len(curve):
        return curve[0 if i == 0 else -1][1] * KCFS
    left, right = curve[i - 1], curve[i]
    return KCFS * (left[1] + (right[1] - left[1]) * ((t - left[0]) / STEP))


def translated(drivers, start, age):
    origin, held = start["origin"], start["held"]
    chosen = {lid: select(drivers, lid, origin, age) for lid in LAGS}
    issues = {lid: v[0] if v else None for lid, v in chosen.items()}
    if not all(chosen.values()):
        return issues, None, lambda target: held
    last = max(chosen[lid][1][-1][0] + delay for lid, delay in LAGS.items())

    def predict(target):
        changes = []
        for lid, lag in LAGS.items():
            curve = chosen[lid][1]
            changes.append(value(curve, target - lag) - value(curve, origin - lag))
        return max(0, held + sum(changes))

    return issues, last, predict


def rmse(xs):
    return math.sqrt(math.fsum(xs) / len(xs))


def metrics(pairs, lo, hi):
    selected = [p for p in pairs if lo <= p[1] <= hi]
    # Explicit products give identical squared residuals across the checked
    # platforms. The power operator varied by one float step in two errors.
    result = {}
    for k in ["model", "held", "trial"]:
        by_start = defaultdict(list)
        for issue, day, errors in selected:
            by_start[issue].append(errors[k] * errors[k])
        scores = [rmse(vals) for vals in by_start.values()]
        result[k] = dict(rmse=rmse([e[k] * e[k] for _, _, e in selected]),
                         range=[min(scores), median(scores), max(scores)])
    return dict(days=[lo, hi], n=len(selected), starts=len(by_start), **result)


def compare(drivers, starts, age):
    tests, pairs = [], []
    for row in starts:
        origin, published = row["origin"], row["published"]
        issues, last, predict = translated(drivers, row, age)
        assert predict(origin) == row["held"]
        tests.append(dict(issue=row["issue"], inputs=issues, last_arrival=last))
        for t, observed, model, measured in row["pairs"]:
            day = 1 + (t - published - 1) // DAY
            assert 1 <= day <= 14 and origin <= published < observed
            errors = dict(trial=predict(t) - measured, model=model - measured, held=row["held"] - measured)
            pairs.append((row["issue"], day, errors))
    for start in tests:
        sample = [p for p in pairs if p[0] == start["issue"]]
        start["bands"] = [metrics(sample, lo, hi) for lo, hi in BANDS]
    sections = []
    for split, rows in (("earlier", tests[:6]), ("later", tests[6:])):
        keys = {r["issue"] for r in rows}
        sample = [p for p in pairs if p[0] in keys]
        supported = sum(bool(r["last_arrival"]) for r in rows)
        bands = [metrics(sample, lo, hi) for lo, hi in BANDS]
        passed = supported >= 3 and all(
            b["trial"]["rmse"] <= (0.95 if i in (1, 2) else 1.05) * b[control]["rmse"]
            for i, b in enumerate(bands) for control in ("held", "model"))
        sections.append(dict(split=split, supported=supported, bands=bands, passed=passed))
    return dict(minimum_age=age, starts=tests, sections=sections,
                daily=[metrics(pairs, i, i) for i in range(1, 15)], passed=all(s["passed"] for s in sections))


def study(drivers, data):
    assert data["units"] == "m3/s" and data["station"] == "USGS 14197900"
    starts = data["starts"]
    frozen = json.loads((HERE.parent / "field_outlook_20261227/trials.json").read_bytes())
    assert data["cutoff"] == frozen["end"]
    reference = frozen["regions"]["columbia"]["sites"]["willamette/usgs/14197900"]
    assert len(starts) == len(reference) == 10
    for row, old in zip(starts, reference):
        assert all(row[k] == old[k] for k in ("issue", "history", "published"))
        assert max(max(t, o) for t, o, *_ in row["pairs"]) <= data["cutoff"]
    runs = [compare(drivers, starts, age) for age in (1, 6)]
    return dict(runs=runs, advance=all(test["passed"] for test in runs))


def save(target, result):
    with target.open("x", encoding="utf8") as out:
        json.dump(result, out, indent=2, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path)
    args = parser.parse_args()
    drivers = HERE / "drivers.json"
    results = HERE / "results.json"
    if args.raw:
        save(drivers, convert(args.raw))
    score = study(json.loads(drivers.read_bytes()), json.loads((HERE / "newberg.json").read_bytes()))
    if args.raw:
        save(results, score)
    assert json.loads(results.read_bytes()) == score
    for test in score["runs"]:
        print("Minimum issue age", test["minimum_age"])
        for s in test["sections"]:
            print(s["split"], s["supported"], s["passed"])
            for b in s["bands"]:
                print(b["days"], b["n"], *(round(b[k]["rmse"], 2) for k in ("model", "held", "trial")))
    print("Advance to prospective testing", score["advance"])
