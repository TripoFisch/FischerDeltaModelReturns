"""Route six independent last-entry tags. Never change hydraulic water."""

import subprocess

import numpy as np

from source import CASES, ST, digest, earlier, finish, read, verify

P = 12.420601 * 3600 / (2 * np.pi)


def alternatives(v, f, channels):
    low = v.min(0)
    high = v.max(0)
    excursion = v - low
    dynamic = f * excursion
    yield "plain", np.zeros_like(v), 0
    yield "fixed", f * (high - low) * v / high, P
    yield "dynamic", dynamic, P
    yield "fast", dynamic, P / 4
    yield "slow", dynamic, P * 4
    yield "passive", dynamic, 0
    yield "ordered", dynamic, 0
    yield "pool297", excursion * (channels == 297), P
    yield "only296", dynamic * (channels == 296), P
    yield "only301", dynamic * (channels == 301), P
    yield "unmasked", excursion * (f > 0), P


def packet(seq):
    return b"".join(np.asarray(a, dtype=np.float64).tobytes(order="C") for a in seq)


def run(arm, n, ids, v, s, x, tau):
    assert (s >= 0).all() and (v > s).all()
    cmd = [str(ST / "route"), str(len(x)), str(tau), str(int(arm == "ordered"))]
    raw = subprocess.run(
        cmd, input=packet([n, ids, v, s, x]), stdout=subprocess.PIPE, check=True
    ).stdout
    y = np.frombuffer(raw, dtype=np.float64).reshape(8, 12)
    assert np.isfinite(y).all()
    given = y[0, :6]
    left = y[1, :6]
    out = y[2:7, :6]
    # Entry time moments have been differenced at exit, one unit is 5 min.
    time = y[2:7, 6:] / 12
    retained_time = y[1, 6:] / 12
    part, deficit, steps, cells = y[-1, :4]
    budget = np.max(abs(left + out.sum(0) - given) / np.maximum(given, 1))
    seconds = len(x) * 300
    max_age_excess = max(
        0,
        (time - out * seconds / 3600).max(),
        (retained_time - left * seconds / 3600).max(),
        -retained_time.min(),
        -time.min(),
    )
    # Any age or partition defect is exposed, no negative amounts are clipped.
    rates = {}
    for key, a, b in (
        ("sac_don", slice(2, 4), slice(1, 3)),
        ("don_sac", slice(0, 2), slice(3, 5)),
        ("sac_back", slice(0, 2), slice(1, 3)),
        ("don_back", slice(2, 4), slice(3, 5)),
        ("broad_sac", slice(0, 2), slice(5, 6)),
        ("sac_broad", slice(4, 5), slice(1, 3)),
        ("broad_don", slice(2, 4), slice(5, 6)),
        ("don_broad", slice(4, 5), slice(3, 5)),
        ("broad_back", slice(4, 5), slice(5, 6)),
    ):
        mass = out[a, b].sum()
        rates[key + "_m3_s"] = mass / seconds
        rates[key + "_h"] = time[a, b].sum() / mass
    rates["sac_don_net_m3_s"] = rates["sac_don_m3_s"] - rates["don_sac_m3_s"]
    rates["initial_exit_share"] = out[:, 0].sum() / out.sum()
    rates["initial_retained_m3"] = left[0]
    rates["fresh_retained_h"] = retained_time[1:].sum() / left[1:].sum()
    age = np.divide(time, out, out=np.zeros_like(time), where=out != 0)
    return {
        "cells": int(cells),
        "substeps": int(steps),
        "partition": part,
        "negative_fraction": deficit,
        "closure": budget,
        "max_age_bound_violation_m3_h": max_age_excess,
        "passed": bool(
            max(part, deficit, budget) < 1e-6
            and max_age_excess < 1e-4
            and min(out.min(), left.min()) >= -1e-7
        ),
        "supply_m3": given.tolist(),
        "exits_m3": out.tolist(),
        "mean_exit_h": age.tolist(),
        "retained_m3": left.tolist(),
        "mean_retained_h": (retained_time / left).tolist(),
        "metrics": rates,
    }


def one(c, inventory):
    path = ST / (c + ".npz")
    assert digest(path) == inventory["dates"][c]["private_sha256"]
    with np.load(path) as z:
        v, x, ids, length, f = (z[k] for k in ("v", "x", "ids", "length", "fringe"))
    previous = read(c + "-labels.json")
    results = {}
    for arm, s, tau in alternatives(v, f, np.array(inventory["channels"])):
        q = []
        for r in (0, 1, 2):
            n = np.maximum(1, np.ceil(length / 200) * r)
            y = run(arm, n, ids, v, s, x, tau)
            y["supply_difference_m3"] = float(
                abs(np.array(y["supply_m3"]) - previous["0"]["input_m3"]).max()
            )
            if y["supply_difference_m3"] > 1e-4:
                y["passed"] = False
            if arm == "plain":
                old = previous[str(r)]
                y["old_cell_count"] = old["cells"]
                y["old_worst_pair_m3_s"] = abs(
                    np.array(y["exits_m3"]) - old["exits_m3"]
                ).max() / (300 * len(x))
                y["old_direction_m3_s"] = max(
                    abs(y["metrics"][new] - old[key])
                    for new, key in (
                        ("sac_don_m3_s", "sac_to_donlon_m3_s"),
                        ("don_sac_m3_s", "donlon_to_sac_m3_s"),
                    )
                )
                if (
                    r == 0
                    and max(y["old_direction_m3_s"], y["old_worst_pair_m3_s"]) >= 1e-5
                ):
                    y["passed"] = False
            q.append(y)
        results[arm] = q
    return results


def contrast(days, arm, base):
    pair = {}
    for metric in next(iter(days.values()))["plain"][0]["metrics"]:

        def values(k, metric=metric):
            return np.array(
                [[y["metrics"][metric] for y in case[k]] for case in days.values()]
            )

        b = values(base)
        d = values(arm) - b
        changes = np.abs(d[:, 2] - d[:, 1])
        both_pos = int(((d[:, 1] > 0) & (d[:, 2] > 0)).sum())
        both_neg = int(((d[:, 1] < 0) & (d[:, 2] < 0)).sum())
        # Report individual signs as well as agreement on the same dates.
        effect = abs(np.median(d[:, 2]))
        drift = np.median(abs(b[:, 2] - b[:, 1]))
        pair[metric] = {
            "box": np.median(d[:, 0]),
            "coarse": np.median(d[:, 1]),
            "fine": np.median(d[:, 2]),
            "fine_by_date": d[:, 2].tolist(),
            "same_positive": both_pos,
            "same_negative": both_neg,
            "effect_change": np.median(changes),
            "base_change": drift,
            "robust": bool(
                max(both_pos, both_neg) >= 5 and effect > np.median(changes)
            ),
            "above_base_change": bool(effect > drift),
        }
    return pair


if __name__ == "__main__":
    verify("residence")
    inventory = earlier("geometry")
    days = {c: one(c, inventory) for c in CASES}
    failures = [
        (c, k, r)
        for c, arms in days.items()
        for k, group in arms.items()
        for r, y in enumerate(group)
        if not y["passed"]
    ]
    contrasts = {}
    if not failures:
        for k in days["aug19"]:
            if k != "plain":
                contrasts[k] = contrast(days, k, "plain")
        for arm, ref in (
            ("ordered", "passive"),
            ("dynamic", "fixed"),
            ("fast", "slow"),
        ):
            contrasts[arm + "_vs_" + ref] = contrast(days, arm, ref)
    prior = read("aug19-labels.json")
    finish(
        "residence",
        {
            "sources": prior["source"],
            "sinks": prior["sinks"],
            "date_order": CASES,
            "exchange_s": P,
            "dates": days,
            "failed": failures,
            "paired": contrasts,
        },
    )
