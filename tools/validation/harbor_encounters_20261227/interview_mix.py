"""Decompose reported striped bass encounters without saving individual interviews."""

from collections import Counter, defaultdict
from math import isclose
from pathlib import Path
from statistics import fmean
import sys
import zipfile

from forecast_region import HERE, read, sample
from harbor_signal import interviews

PERIODS = sample.PERIODS
KINDS = ("kept", "released_only", "any_bass")
UNCERTAIN = ("shared_or_unknown", "group_or_unknown", "adjusted_or_partial", "no_detail", "missing_count")


def screen(z, year, wave, removed):
    """Keep interview state in memory while applying the archived boat screen."""
    candidates, duplicates = {}, set()
    for trip in interviews.source(z, year, wave, "trip"):
        why = interviews.reason(trip, True)
        if why:
            removed[why] += 1
            continue
        key = trip["ID_CODE"]
        if key in candidates:
            duplicates.add(key)
            removed["duplicate_trip"] += 1
        candidates[key] = trip
    detail = defaultdict(list)
    for record in interviews.source(z, year, wave, "catch", candidates):
        detail[record["ID_CODE"]].append(record)
    for key, trip in candidates.items():
        values = "duplicate_trip" if key in duplicates else interviews.tally(trip, detail[key])
        if isinstance(values, str):
            removed[values] += 1
        else:
            yield interviews.interview_day(trip), trip["ST"], values


def samples(folder):
    baseline = read(sample.BOATS)
    assert interviews.receipts(folder) == baseline["receipts"]
    data, dropped = {}, {}
    for label, years in PERIODS.items():
        data[label], dropped[label] = [], Counter()
        for y in years:
            removed, daily = Counter(), defaultdict(Counter)
            with zipfile.ZipFile(folder / interviews.archive(y)) as z:
                for wave in range(1, 7):
                    for d, state, values in screen(z, y, wave, removed):
                        assert y == d.year and state in {"34", "36"}
                        daily[d].update(values)
                        data[label].append((d, state, values))
            monthly = defaultdict(Counter)
            for d, row in daily.items():
                month = monthly[str(d.month)]
                month.update(row)
                month.update(days=1, positive_days=int(bool(row["positive"])))
            assert baseline["years"][str(y)] == dict(exclusions=dict(removed), months=dict(monthly))
            dropped[label].update(removed)
    return data, dropped


def counts(rows):
    total = Counter()
    for d, state, values in rows:
        total.update(values)
    n, kept, any_bass = total["trips"], total["kept_trips"], total["positive"]
    assert 0 <= kept <= any_bass <= n == len(rows)
    return dict(trips=n, kept=kept, released_only=any_bass-kept, no_bass=n-any_bass, any_bass=any_bass,
                hours=total["hours"], released_fish=total["released"])


def cell(rows):
    daily = defaultdict(list)
    for row in rows:
        daily[row[0]].append(row)
    c = counts(rows)
    parts = list(map(counts, daily.values()))
    yr = len({d.year for d in daily})
    assert c["trips"]
    return dict(counts=c, dates=len(parts), years=yr,
                eligible=c["trips"] >= 10 and len(parts) >= 5 and yr >= 2,
                trip={k: c[k]/c["trips"] for k in KINDS},
                date={k: fmean(g[k]/g["trips"] for g in parts) for k in KINDS})


def raw(rows, dropped):
    c = counts(rows)
    missing = sum(dropped[k] for k in UNCERTAIN)
    total = missing + c["trips"]
    assert total and c["hours"]
    return dict(counts=c, rates={k: c[k]/c["trips"] for k in KINDS}, exclusions=dict(dropped),
                released_per_hour=c["released_fish"]/c["hours"], unresolved=missing,
                expanded_range=[c["any_bass"]/total, (c["any_bass"] + missing)/total])


def standardize(data, duration):
    partitions = {}
    for label, rows in data.items():
        cells = defaultdict(list)
        for d, state, values in rows:
            key = f"{d.month:02d}-{state}"
            if duration:
                key += "-short" if values["hours"] < 4 else "-long"
            cells[key].append((d, state, values))
        partitions[label] = {k: g for k, rows in cells.items() if (g := cell(rows))["eligible"]}
    groups = sorted(partitions["earlier"].keys() & partitions["later"].keys())
    kept = {p: sum(partitions[p][k]["counts"]["trips"] for k in groups) for p in PERIODS}
    ok = len(groups) >= 4 and all(kept[p] >= .60 * len(data[p]) for p in PERIODS)
    out = dict(coverage=ok, kept=kept, groups={k: {p: partitions[p][k] for p in PERIODS} for k in groups})
    if not ok:
        return out
    weights = {k: fmean(partitions[p][k]["counts"]["trips"]/kept[p] for p in PERIODS) for k in groups}
    assert isclose(sum(weights.values()), 1.)
    out["weights"] = weights
    for method in ("trip", "date"):
        shares = {p: {s: sum(weights[k]*partitions[p][k][method][s] for k in groups)
                      for s in KINDS} for p in PERIODS}
        delta = {k: 100 * (shares["later"][k] - shares["earlier"][k]) for k in KINDS}
        assert isclose(delta["kept"] + delta["released_only"], delta["any_bass"], abs_tol=1e-8)
        out[method] = dict(shares=shares, increase_pp=delta)
    return out


def checks(baseline, matched):
    before, after = [baseline[p] for p in PERIODS]
    increase = 100 * (after["rates"]["any_bass"] - before["rates"]["any_bass"])
    overlap = max(g["expanded_range"][0] for g in baseline.values()) <= min(
        g["expanded_range"][1] for g in baseline.values())
    passed = increase > 0 and all(g["coverage"] for g in matched.values())
    for item in matched.values():
        if item["coverage"]:
            for method in ("trip", "date"):
                change = item[method]["increase_pp"]
                passed &= change["any_bass"] >= increase/2 and change["released_only"] >= change["any_bass"]/2
    return dict(raw_increase_pp=increase, descriptive_support=passed, expanded_overlap=overlap)


def evaluate(data, dropped):
    baseline = {p: raw(data[p], dropped[p]) for p in PERIODS}
    matched = {k: standardize(data, flag) for k, flag in [("month_state", False), ("month_state_hours", True)]}
    return dict(baseline=baseline, matched=matched, decision=checks(baseline, matched))


if __name__ == "__main__":
    report = HERE / "mix.json"
    if len(sys.argv) == 2:
        sample.save(report, evaluate(*samples(Path(sys.argv[1]))))
    data = read(report)
    assert data["decision"] == checks(data["baseline"], data["matched"])
    for key, values in data["baseline"].items():
        print(key, values["counts"], values["expanded_range"])
    for name, row in data["matched"].items():
        print(name, len(row["groups"]), row["kept"], row["coverage"])
        if row["coverage"]:
            print(row["trip"]["increase_pp"], row["date"]["increase_pp"])
    print(data["decision"])
