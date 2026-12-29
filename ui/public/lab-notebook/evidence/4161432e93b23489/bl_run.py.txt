"""Preserve all six calendars without selecting by later outcomes."""

import numpy as np

from bl_path import estimate
from bl_score import gate, observed_episodes, resilience, terms
from bl_source import SEASONS, YEARS, calendar, check, save


def evaluate(y, season):
    f, met, pred, truth, valid, dates = calendar(y, season, "main")
    paths, log = estimate(f, met)
    for key, v in paths.items():
        corrected = pred["base"].copy()
        corrected[:, 5:8] = v
        np.testing.assert_array_equal(np.isfinite(corrected), np.isfinite(pred["base"]))
        pred[key] = corrected
    support = terms(season, y, truth, pred, dates)
    events = observed_episodes(y, season, pred, truth, dates)
    tests = gate(support, events)
    stress = resilience(y, season, pred, dates, truth, valid)
    name = f"{season}-{y}"
    save("paths-" + name, log)
    save("scores-" + name, support)
    save("events-" + name, events)
    save("stress-" + name, stress)
    print(
        name,
        "cool",
        log["cool"],
        "temperature wins",
        [k for k, r in tests.items() if r["temperature"]],
        flush=True,
    )
    return tests


if __name__ == "__main__":
    check("chosen")
    rows = {f"{s}-{y}": evaluate(y, s) for s in SEASONS for y in YEARS}
    counts = {
        name: {k: sum(d[k][name] for d in rows.values()) for k in rows["spring-2023"]}
        for name in ("temperature", "heat", "both")
    }
    save("results", {"calendars": rows, "counts": counts})
    print("Complete passes", [k for k, n in counts["both"].items() if n == len(rows)])
