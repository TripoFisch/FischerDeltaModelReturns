"""Regroup matched forecast scores and verify descriptive uncertainty and controls."""

import sys
from datetime import UTC, datetime
from math import fsum, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "heat216_residence_20261230"))
from records import finish, load
from thermblocks import contrast

REF = load(ROOT / "yearpulse.json")
BASE = load(ROOT / "yearinputs.json")
METHODS = ["hold", "short", "direct", "entry"]
KIND = ("rmse", "hourly", "bias", "mae")
INDEX = [REF["methods"].index(k) for k in METHODS]


def narrow(row):
    return {k: [row[k][i] for i in INDEX] if k in KIND else row[k] for k in row}


def pool(rows):
    a = {k: sum(r[k] for r in rows) for k in ("n", "hours")}
    for k in KIND:
        metric = "hours" if k == "hourly" else "n"
        squared = k in ("rmse", "hourly")
        y = [
            fsum(r[metric] * r[k][i] ** (2 if squared else 1) for r in rows) / a[metric]
            for i in range(4)
        ]
        a[k] = [sqrt(v) for v in y] if squared else y
    return a


def difference(r, k="rmse"):
    return r[k][3] - r[k][2]


def confirm(y, ref):
    target = narrow(ref)
    for k in ("n", "hours"):
        assert y[k] == target[k]
    for k in KIND:
        assert max(abs(a - b) for a, b in zip(y[k], target[k], strict=True)) < 1e-9


def summarize(data, g):
    dates = data["dates"]
    clocks = [str(d["start"]) for d in BASE["clocks"]]
    assert list(dates) == clocks
    ref = REF["records"][g]
    confirm(pool(list(dates.values())), ref["all"])
    for lead in ("all", "day14"):
        confirm(pool([s[lead] for s in data["signals"].values()]), ref[lead])
        assert abs(difference(data["signals"]["inactive"][lead])) < 1e-12
    phases = [pool(list(dates.values())[i::14]) for i in range(14)]
    confirm(phases[0], ref["spaced"])
    months = {}
    for m in range(7, 12):
        rows = [
            v
            for t, v in dates.items()
            if datetime.fromtimestamp(int(t), UTC).month == m
        ]
        combined = pool(rows)
        confirm(combined, ref["month_" + str(m)])
        months[str(m)] = difference(combined)
    omit = [
        difference(pool([v for t, v in dates.items() if t != date])) for date in clocks
    ]
    sites = {k: difference(narrow(v)) for k, v in ref.items() if k.startswith("site_")}
    worst = max(dates, key=lambda k: difference(dates[k]))
    signs = {k: difference(v["all"]) for k, v in data["signals"].items()}
    tests = {
        "phases": max(map(difference, phases)) < 0,
        "months": max(months.values()) < 0,
        "heating": signs["warming"] < 0,
        "cooling": signs["cooling"] < 0,
        "day14": difference(narrow(ref["day14"])) < 0,
        "omit": max(omit) < 0,
    }
    return {
        "phase_changes": [difference(row) for row in phases],
        "months": months,
        "month_clusters": contrast(list(months.values())),
        "signals": signs,
        "sites": sites,
        "worst_site": max(sites, key=sites.get),
        "worst_omit": max(omit),
        "worst_date": datetime.fromtimestamp(int(worst), UTC).isoformat(),
        "worst_difference": difference(dates[worst]),
        "count_better": sum(difference(v) < 0 for v in dates.values()),
        "tests": tests,
        "pass": all(tests.values()),
    }


def inspect(folder):
    raw = load(folder / "yearrobust.json")
    assert (
        raw["previous"] == REF["previous"] == BASE["arrays"]
        and raw["methods"] == METHODS
    )
    return {g: summarize(raw["groups"][g], g) for g in BASE["groups"]}


if __name__ == "__main__":
    finish("yearrobust", inspect)
