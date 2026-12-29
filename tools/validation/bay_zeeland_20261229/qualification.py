"""Locked selection among fully forced development replays only."""

import json
from pathlib import Path

from harness import TARGETS, save

PRIMARY = ("continuous", "pia")
STEPS = (300, 150)
MASKS = ("paired", "both_00")
GRAPHS = ("line", "fork", "braid", "linewet", "forkwet", "braidwet")


def read(stem):
    return json.loads(Path(f"{stem}.json").read_bytes())


def files(group):
    return {
        (period, step): read(f"{group}-{period}-{step}")
        for period in PRIMARY
        for step in STEPS
    }


def evaluate(group, series, name, reference=None):
    reason = []
    ratio = []
    worst = []
    old_node = []
    largest = 0.0
    worst_site = 0.0
    for (period, step), row in series.items():
        label = (period, step)
        item = row[name]
        if "failure" in item:
            reason.append([period, step, "failed", item["failure"]])
            continue
        checks = item["decision"]
        h = item["hydraulics"]
        if not checks["passes"]:
            reason.append([period, step, "benchmark"])
        if (
            h.get("pool_worst_signed_power_w", 0.0) < -1.0
            or h.get("min_pool_volume_m3", 1.0) < 0.0
        ):
            reason.append([period, step, "pool"])
        if (
            h.get("min_channel_average_section_m2", 1.0) <= 0.0
            or h.get("min_cell_volume_m3", 1.0) <= 0.0
        ):
            reason.append([period, step, "non-positive water"])
        if h.get("n_steps_negative_cell", 0) > 0:
            reason.append([period, step, "dry"])
        if h.get("veerse_peak_absolute_exchange_m3s", 0.0) > 1.0e-5:
            reason.append([period, step, "unexpected additional boundary"])
        for clock in MASKS:
            ratio.append(1.0 - checks[clock]["reduction"])
            worst.append(1.0 + checks[clock]["worst_increase"])
            if reference is not None:
                old = reference[label]
                new = item
                change = abs(new["mean_rmse"][clock] - old["mean_rmse"][clock])
                site = max(
                    abs(
                        new["stations"][k][clock]["rmse"]
                        - old["stations"][k][clock]["rmse"]
                    )
                    for k in TARGETS
                )
                largest = max(largest, change)
                worst_site = max(worst_site, site)
                if change >= 0.02 or site >= 0.05:
                    reason.append([period, step, "unstable", clock])
        old_node.append((period, step, item["mean_rmse"]["paired"]))
    if group == "plane":
        reason.append(["mechanism-only"])
    if group == "depth":
        reason.append(["sensitivity-only"])
    if group == "axis" and ("topology" in name):
        reason.append(["synthetic"])
    return {
        "group": group,
        "name": name,
        "full_series_pass": not reason,
        "errors_paired": old_node,
        "failures": reason,
        "minimax": max(ratio, default=None),
        "worst_individual": max(worst, default=None),
        "max_refinement_change": largest if reference else None,
        "max_refinement_site_change": worst_site if reference else None,
    }


def candidates(groups):
    outcome = []
    for group in groups:
        series = files(group)
        for name in series[(PRIMARY[0], STEPS[0])]:
            outcome.append(evaluate(group, series, name))
    return outcome


def order(rows):
    return sorted(
        [r for r in rows if r["full_series_pass"]],
        key=lambda r: (r["minimax"], r["worst_individual"], r["group"], r["name"]),
    )


def refinement(record, finer, name):
    reference = {
        label: row[record["name"]] for label, row in files(record["group"]).items()
    }
    return evaluate(finer, files(finer), name, reference)


if __name__ == "__main__":
    rows = candidates((*GRAPHS, "axis", "effective"))
    valid = order(rows)
    save("graph-list", {"all": rows, "eligible": valid})
    print(valid[:2])
