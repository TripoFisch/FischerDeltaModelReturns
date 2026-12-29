"""Autumn calendar transfer. No held-out response updates the predictor."""

import sys

from cp_event import evaluate
from cp_intervals import checks
from cp_model import CASES, GROUPS, replay
from cp_score import compact, compare, stability
from cp_source import YEARS, check, save


def transfer(year):
    assert year in YEARS
    sensitivity = {}
    for case in CASES:
        starts, dates, truth, count, pred = replay(year, case)
        summary = compare(pred, truth, count, dates, case == "main")
        sensitivity[case] = compact(summary)
        if case != "main":
            continue
        full = summary
        windows = evaluate(dates, truth, pred)
        stress = stability(year, starts, dates, truth, pred)
        limits = checks(year, starts, dates, truth, pred)
        validity = {
            "starts_utc": starts,
            "dates_utc": dates,
            "hour_counts": count.sum((0, 2)),
            "source_issue_utc": starts - 20 * 3600,
            "weather_grid": [15, 3],
            "cases": list(CASES),
        }
    save(f"clock-{year}", validity)
    save(f"sensitivity-{year}", sensitivity)
    save(f"limits-{year}", limits)
    save(f"windows-{year}", windows)
    save(f"stability-{year}", stress)
    save(f"scores-{year}", full)
    for group in GROUPS:
        r = full[group]
        print(
            year,
            group,
            r["support"]["support"],
            [k for k, v in r["gates"].items() if v["pass"]],
            flush=True,
        )
        for label in ("base", "pulse", "autumn"):
            a = r["results"][label]
            print(
                label,
                *[round(a[q]["rmse"], 4) for q in ("all", "second", "last")],
                flush=True,
            )


if __name__ == "__main__":
    check("chosen")
    for y in YEARS:
        if len(sys.argv) == 1 or str(y) in sys.argv[1:]:
            transfer(y)
