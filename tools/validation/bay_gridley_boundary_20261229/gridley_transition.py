"""Predeclared shift from the launch correction to the upstream release level."""

import sys

import numpy as np

from gridley_bench import SENSITIVITIES, cycle
from gridley_history import NOMINAL, TARGET
from gridley_issued import groups
from gridley_metrics import by_case, influence, matched
from gridley_predict import SOURCES, joined, raw, scheduled
from gridley_sources import DATES, save

PRIMARY = "change_2"


def candidates(path, history):
    q, _ = history.last("GRL20")
    release, _ = history.last("THA85")
    standard = joined(path, q)
    x = path[1:]
    valid = np.isfinite(x)
    options = {
        "raw": x,
        "joined": standard,
        "hold": np.full(336, q),
        "upstream": np.full(336, release),
    }
    change = x - path[0]
    jump = scheduled(path, 6, 1.0)
    discrepancy = abs(q - release) > 0.2 * max(release, q)
    for days in (1, 2, 6):
        weight = np.clip((TARGET - 24) / (24 * days), 0.0, 1.0)
        for name, delta in (
            ("release", 0.0),
            ("change", change),
            ("gate", jump),
            ("conditional", change if discrepancy else jump),
        ):
            after = np.maximum(0.0, release + delta)
            linked = (1.0 - weight) * standard + weight * after
            np.testing.assert_array_equal(linked[:24], standard[:24])
            options[f"{name}_{days}"] = linked
    return {k: np.where(valid, v, np.nan) for k, v in options.items()}


def compare(group, source, settings):
    data = []
    for tag in DATES[group]:
        path = raw(group, tag, source)
        if not np.isfinite(path[1]):
            continue
        row, h = cycle(group, tag, **settings)
        row["f"] = candidates(path, h)
        data.append(row)
    if not data:
        return {"issues": 0}
    focus = ("raw", "joined", "hold", PRIMARY)
    result = {"issues": len(data), "scores": matched(data, list(data[0]["f"]))}
    if settings == {}:
        result["by_case"] = by_case(data, focus)
        result["drop_one"] = influence(data, focus)
    else:
        result["scores"] = {
            k: {a: v[a] for a in focus} for k, v in result["scores"].items()
        }
    return result


def all_issues(group):
    result = {}
    for source in SOURCES:
        options = SENSITIVITIES | {"notice": {"omitted": NOMINAL}}
        result[source] = {
            name: compare(group, source, settings) for name, settings in options.items()
        }
    return result


def main(mode):
    for group in groups(mode):
        z = all_issues(group)
        save("transition-" + group, z)
        for k, v in z.items():
            sample = v["main"]
            if sample["issues"]:
                print(
                    group,
                    k,
                    [
                        round(float(sample["scores"]["all"][name]["rmse"]), 2)
                        for name in (
                            "joined",
                            "hold",
                            PRIMARY,
                            "release_2",
                            "conditional_2",
                        )
                    ],
                )


if __name__ == "__main__":
    main(sys.argv[1])
