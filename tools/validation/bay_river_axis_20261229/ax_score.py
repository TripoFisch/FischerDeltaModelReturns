"""Test unchanged image registration, then disclose all rejected geometries."""

from __future__ import annotations

import sys

import numpy as np
from im_masks import THRESHOLDS

from ax_line import METHODS, points
from ax_sources import combine, frames, read, save, summary, waters


def geometry():
    stats = read("topology")
    return {
        name: {
            "rejected": [k for k, v in stats.items() if not v[name]["accepted"]],
            "displacement": np.mean(
                [v[name]["average_displacement_m"] for v in stats.values()]
            ),
        }
        for name in METHODS
    }


def panel(year):
    all_paths = read("paths")
    tables = {}
    for k, f in frames().items():
        scores = {}
        paths = all_paths[k]
        fit = np.array(paths["use"])
        for cutoff, mask in waters(f, year).items():
            items = {}
            for name in METHODS:
                distances = mask.distance(points(paths, name)[fit])
                assert np.isfinite(distances).all()
                items[name] = summary(distances)
            scores[str(cutoff)] = items
        tables[k] = scores
    agg = {}
    for cut in map(str, THRESHOLDS):
        agg[cut] = {
            name: combine([row[cut][name] for row in tables.values()])
            for name in METHODS
        }
    return {"year": year, "reaches": tables, "aggregate": agg}


def selection(data):
    valid = geometry()
    primary = data["aggregate"]["0.0"]

    def score(k):
        return primary[k]["p50"], primary[k]["p90"], valid[k]["displacement"], k

    ordered = sorted(
        (k for k in METHODS if k != "prior" and not valid[k]["rejected"]), key=score
    )
    return {
        "topology": valid,
        "ranking": ordered,
        "chosen": ordered[0] if ordered else None,
    }


def paired(data):
    random = np.random.default_rng(271229)
    reaches = list(data["reaches"])
    idx = random.integers(0, len(reaches), size=(4000, len(reaches)))
    valid = geometry()
    outcome = {}
    for name in METHODS:
        if name == "prior":
            continue
        effects = {}
        for cut in map(str, THRESHOLDS):
            rows = np.array(
                [
                    [q[cut][name]["percent"][1], q[cut]["prior"]["percent"][1]]
                    for q in data["reaches"].values()
                ]
            )
            diff = rows[:, 0] - rows[:, 1]
            a, b = [data["aggregate"][cut][k] for k in (name, "prior")]
            changes = np.array(a["percent"]) - np.array(b["percent"])
            lo = np.quantile(np.mean(diff[idx], axis=1), [0.025, 0.975])
            okay = bool(
                np.all(changes > 0)
                and a["p50"] < b["p50"]
                and a["p90"] < b["p90"]
                and min(diff) >= -5.0
            )
            effects[cut] = {
                "changes": changes,
                "per_reach": dict(zip(reaches, diff, strict=True)),
                "interval_15": lo,
                "omit_15": {
                    key: np.mean(np.delete(diff, i)) for i, key in enumerate(reaches)
                },
                "pass": okay,
            }
        outcome[name] = {
            "effects": effects,
            "admissible": not valid[name]["rejected"],
            "passes": not valid[name]["rejected"]
            and all(row["pass"] for row in effects.values()),
        }
    return outcome


def run(year):
    from ax_lock import check, selected

    assert year in (2020, 2022)
    if year == 2020:
        check()
    else:
        selected()
    result = panel(year)
    save("geometry-" + str(year), result)
    if year == 2020:
        save("ranking", selection(result))
    else:
        save("transfer", paired(result))
    print(year, read("ranking")["chosen"])


if __name__ == "__main__":
    run(int(sys.argv[1]))
