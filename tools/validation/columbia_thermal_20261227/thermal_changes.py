"""Repeat yesterday at the same UTC hour. Test whether it catches changes in river heat."""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from intake_columbia import DAY, H, HERE, TARGET, checked, coops, instant, read
from longview import DAYS, METHODS, category, combine, compare, predict, supported
from longview_sources import hour_key

DATES = {"early": ("06-01", "07-24", "06-05", "07-08"), "late": ("09-01", "10-31", "09-05", "10-14")}
TRIALS = (*METHODS, "repeat")
WINDOWS = {"1-3": (1, 3), "8-14": (8, 14)}


def start(year, date):
    return instant(f"{year}-{date}T00:00Z")


def capture(folder):
    receipts = checked(folder, "fetch.jsonl")
    series = {}
    for key, (a, b, _, __) in DATES.items():
        series[key] = {}
        for year in range(2014, 2027):
            name = f"{year}-{key}.json"
            ref = receipts[name]
            values, q = coops(read(folder / name), TARGET, ref["url"])
            begin, end = start(year, a), start(year, b) + DAY
            assert all(begin <= t < end for t in values)
            series[key][str(year)] = dict(
                begin=begin,
                hours=[values.get(t) for t in range(begin, end, H)],
                present=len(values),
                excluded=q,
            )
    return dict(receipts=receipts, series=series)


def unpack(item):
    return {item["begin"] + i * H: x for i, x in enumerate(item["hours"]) if x is not None}


def prior(years, year):
    grouped = defaultdict(list)
    for j in range(year - 10, year):
        for t, x in unpack(years[str(j)]).items():
            grouped[hour_key(t)].append(x)
    return {k: (len(v), fmean(v)) for k, v in grouped.items()}


def daily(source, meta, predictions):
    if not predictions:
        return {}
    last = instant(meta["last"])
    if any(last - i * H not in source for i in range(24)):
        return {}
    return {t: p | dict(repeat=source[last - (last - t) % DAY]) for t, p in predictions.items()}


def transitions(rows):
    result = {}
    for label, high in (("into", True), ("out", False)):
        sample = [
            (c, t, p)
            for c, t, y, p in rows
            if (category(y) == 2) == high and (category(p["held"]) == 2) != high
        ]
        result[label] = dict(
            n=len(sample),
            hours=len({t for c, t, p in sample}),
            errors={m: sum((category(p[m]) == 2) != high for c, t, p in sample) for m in TRIALS},
        )
    return result


def test_year(key, years, year, delay):
    a, b, first, final = DATES[key]
    calendar = prior(years, year)
    data = unpack(years[str(year)])
    origins = []
    groups = defaultdict(list)
    for c in range(start(year, first) + 3 * H, start(year, final) + DAY, 3 * DAY):
        assert c - (delay + 71) * H >= start(year, a) and c + 14 * DAY < start(year, b) + DAY
        status, p = predict(data, calendar, c, delay)
        combined = daily(data, status, p)
        n = [0] * 14
        for t in combined:
            if t in data:
                n[(t - c - 1) // DAY] += 1
        status.update(pairs=n, include=supported(n, [24] * 14))
        if p and not combined:
            status["error"] = "incomplete recent day"
        if not status["include"]:
            status.setdefault("error", "incomplete targets")
        origins.append(status)
        if status["include"]:
            for t, pred in combined.items():
                if t in data:
                    groups[(t - c - 1) // DAY + 1].append((c, t, data[t], pred))
    available = sum(r["include"] for r in origins)
    scores = combine(groups, DAYS | WINDOWS, TRIALS)
    selection = available >= 6
    reasons = []
    if selection:
        for k, row in scores.items():
            target = row["repeat"]["rmse"]
            for m in METHODS:
                limit = row[m]["rmse"]
                if target > limit * (0.95 if k in WINDOWS else 1.05) or (limit == 0 and k in WINDOWS):
                    reasons.append(k + " vs " + m)
    for k, (lo, hi) in WINDOWS.items():
        sample = [r for d in range(lo, hi + 1) for r in groups[d]]
        scores[k]["changes"] = transitions(sample)
    return dict(starts=available, origins=origins, eligible=selection, failed=reasons, scores=scores)


def run(data):
    cases = {}
    for key, years in data["series"].items():
        for delay in (2, 6):
            batches = {str(y): test_year(key, years, y, delay) for y in (2024, 2025, 2026)}
            valid = [v for v in batches.values() if v["eligible"]]
            failures = []
            if len(valid) < 2:
                failures.append("too few years")
            if any(v["failed"] for v in valid):
                failures.append("temperature error")
            changes = {}
            for k in WINDOWS:
                changes[k] = {}
                for direction in ("into", "out"):
                    items = [v["scores"][k]["changes"][direction] for v in valid]
                    # Target dates of different years never overlap.
                    hours = sum(v["hours"] for v in items)
                    errors = {m: sum(v["errors"][m] for v in items) for m in TRIALS}
                    changes[k][direction] = dict(n=sum(v["n"] for v in items), hours=hours, errors=errors)
                    if hours < 24:
                        failures.append(k + " " + direction + " too few changes")
                    if errors["repeat"] > min(errors.values()):
                        failures.append(k + " " + direction + " missed changes")
            cases[f"{key}-{delay}"] = dict(years=batches, failed=failures, changes=changes)
    assert set(cases) == {"early-2", "early-6", "late-2", "late-6"}
    return dict(cases=cases, propose=not any(row["failed"] for row in cases.values()))


def check_or_write(path, payload):
    if path.exists():
        compare(payload, read(path))
    else:
        with path.open("xb") as f:
            f.write((json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n").encode())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    folder = p.parse_args().folder
    path = HERE / "seasonal-inputs.json"
    if folder:
        check_or_write(path, capture(folder))
    out = run(read(path))
    check_or_write(HERE / "seasonal-scores.json", out)
    for key, item in out["cases"].items():
        print(key, item["failed"])
        for y, r in item["years"].items():
            print(
                y,
                r["starts"],
                [
                    (k, *[round(r["scores"][k][m]["rmse"], 3) for m in TRIALS])
                    for k in WINDOWS
                    if r["scores"][k]["n"]
                ],
            )
        for k, r in item["changes"].items():
            print(k, r)
