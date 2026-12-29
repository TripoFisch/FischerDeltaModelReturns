"""Paired historical forecasts. Never substitute a target for a missing history."""

import sys

import numpy as np

from memory_sources import (
    CALENDAR,
    CREEK,
    PIERS,
    ST,
    TESTS,
    controls,
    digest,
    lock,
    previous,
    previous_traces,
    prior,
    reports,
    save,
    stamp,
    thermometers,
)
from thermal_memory import checks, forecast


def identity():
    return lock("frozen")


def run(date, site, series, july, gold, comparison, snapshots):
    case = 1 if stamp(date).day == 15 else 2
    info = {}
    for variant in TESTS:
        original = gold[variant]
        sup, hist, y = prior.history(site, series, case, variant, july, False)
        assert sup == original["support"]
        row = info[variant] = {"support": sup}
        if not sup["eligible"]:
            continue
        other, hidden, no_target = prior.history(
            site, series, case, variant, july, True
        )
        assert other["eligible"] and not np.isfinite(no_target).any()
        estimated, details = forecast(date, site, hist, variant, sup["day"])
        without, shadow = forecast(date, site, hidden, variant, sup["day"])
        assert details == shadow
        assert all(np.array_equal(without[k], v) for k, v in estimated.items())
        err = max(abs(z["max_error_C"]) for z in details["budget"].values())
        row["checks"] = {
            "count": len(estimated),
            "hidden_C": 0.0,
            "energy_C": float(err),
        }
        if not sup["score"]:
            continue
        first = variant == "primary"
        errors, observed, limits = prior.thermal_score.stats(
            hist[0], y, estimated, sup["day"], first
        )
        assert all(errors[m] == original["errors"][m] for m in controls)
        if first:
            assert original["limits"] == limits and original["exposure"] == observed
            assert np.array_equal(y, comparison[site + "_thermometer"], equal_nan=True)
            assert np.array_equal(hist[2], comparison[site + "_hours"])
            labels = list(comparison["labels"])
            ref = comparison[site + "_prediction"]
            assert all(
                np.array_equal(estimated[k], ref[labels.index(k)]) for k in controls
            )
            row.update(
                diagnostics=details, targets=observed, limits=limits, errors=errors
            )
            snapshots[site + "_names"] = np.array(list(estimated))
            snapshots[site + "_predictions"] = np.stack(list(estimated.values()))
            snapshots[site + "_all_seconds"] = 3600 * hist[2]
        else:
            row["pair"] = {k: {"sse": v["sse"], "n": v["n"]} for k, v in errors.items()}
    return info


def check_input():
    plan = []
    for date in sorted(CALENDAR):
        earlier = previous(date)
        plan.append({"issue": date, "past": earlier})
    assert sum(bool(v["past"]) for v in plan) == 4
    print("Synthetic checks", checks())
    print("Previous weather launch", plan)
    return plan


def score():
    all_scores = {}
    archive = {}
    for group, sites in [("creek", CREEK), ("piers", PIERS)]:
        for july in (False, True):
            saved = reports(group, july)
            for date, site_info in sorted(saved["records"].items()):
                ref = previous_traces(saved, date)
                raw = thermometers(group, int(date[:4]), july)
                traces = {}
                for site in sites:
                    identity = date + "_" + site
                    results = run(
                        date, site, raw[site], july, site_info[site], ref, traces
                    )
                    assert identity not in all_scores
                    all_scores[identity] = {
                        "date": date,
                        "site": site,
                        "group": group,
                        "season": "July" if july else "transition",
                        "tests": results,
                    }
                folder = ST / "lab" / (group + date + ".npz")
                with folder.open("xb") as f:
                    np.savez_compressed(f, **traces)
                archive[folder.name] = {
                    "bytes": folder.stat().st_size,
                    "sha256": digest(folder),
                }
                print(group, date, len(traces) // 3, "sites", flush=True)
    return {"records": all_scores, "archive": archive}


if __name__ == "__main__":
    calendar = check_input()
    if sys.argv[1:] == ["--score"]:
        trial = {"identity": identity(), "calendar": calendar, "validation": checks()}
        trial.update(score())
        save("runs", trial)
    else:
        assert sys.argv[1:] == ["--smoke"]
