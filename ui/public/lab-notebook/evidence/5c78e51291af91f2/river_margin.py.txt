"""Stress the fixed salt estimates across releases and recorded measurements."""

import argparse
import csv
from collections import defaultdict
from math import fsum, isclose, sqrt
from pathlib import Path
from statistics import mean, median
from unittest.mock import patch

import score_salt
from drift_margin import assess
from score_turnover import PIN

HERE = Path(__file__).resolve().parent
TARGET = "excess"
Q = "specific_conductance"


def scan(rows):
    releases = defaultdict(list)
    for r in rows:
        releases[r[-1]].append(r)
    baseline = assess([r[:-1] for r in rows])
    details = []
    gains = []
    balance = []
    for release, subset in sorted(releases.items()):
        differences = [(v - u) * (v + u) for _, _, _, u, v, _ in subset]
        balance.append(mean(differences))
        left = len(rows) - len(subset)
        gain = (
            (baseline["mse_gain"] * len(rows) - fsum(differences)) / left
            if left
            else None
        )
        if left:
            # Direct calculation keeps cancellations from turning a tie into a win.
            direct = mean(
                (v - u) * (v + u) for _, _, _, u, v, b in rows if b != release
            )
            assert isclose(gain, direct, abs_tol=1.0e-6, rel_tol=1.0e-10)
            gains.append(direct)
            gain = direct
        details.append(
            {
                "release": release,
                "pairs": len(subset),
                "launches": len({r[0] for r in subset}),
                "reference": sqrt(mean(r[4] ** 2 for r in subset)),
                "candidate": sqrt(mean(r[3] ** 2 for r in subset)),
                "changed": sum(u != v for _, _, _, u, v, _ in subset),
                "gain": balance[-1],
                "excluding": gain,
            }
        )
    ok = bool(gains) and min(gains) > 0 and mean(balance) > 0
    return {
        **baseline,
        "versions": len(balance),
        "winning_versions": sum(x > 0 for x in balance),
        "worst_omission": min(gains, default=None),
        "release_balanced": mean(balance),
        "release_resistant": ok and baseline["stable"],
    }, details


def compute(rows):
    by_key = defaultdict(list)
    for r, day, obs, target, e in rows:
        site = r["site"]
        if r["param"] != Q:
            continue
        value = r["forecast"]["issued"][r["index"][target]] - e["issued"]
        for w in score_salt.bands(r, day, obs, target):
            if w not in ("full", "d01", "d14", "late", "latest"):
                continue
            for peer in ("DSM2", "issued", "hold", "envelope_steady"):
                if peer == "hold" and peer not in e:
                    continue
                if peer == "envelope_steady" and site not in ("MSD", "FPT"):
                    continue
                by_key[w, site, peer].append(
                    (
                        r["pub"],
                        obs,
                        value,
                        e.get(TARGET, e["issued"]),
                        e.get(peer, e["issued"]),
                        r["release"],
                    )
                )
    p = HERE.parent / "delta_river_turnover_20261231/stations.csv"
    with p.open() as f:
        table = {
            (v["window"], v["site"], v["view"], v["method"]): v
            for v in csv.DictReader(f)
            if v["quantity"] == Q
        }
    detail = []
    versions = []
    groups = defaultdict(list)
    for (window, site, control), items in sorted(by_key.items()):
        result, sub = scan(items)
        for name, key in ((TARGET, "candidate_rmse"), (control, "reference_rmse")):
            record = table[
                window, site, "eligible" if control == "hold" else "all", name
            ]
            assert int(record["pairs"]) == len(items) and isclose(
                float(record["rmse"]), result[key], rel_tol=1.0e-10
            )
        head = {"window": window, "site": site, "control": control}
        detail.append({**head, **result})
        versions.extend({**head, **x} for x in sub)
        groups[window, control].append(detail[-1])
    summary = []
    for (w, c), v in sorted(groups.items()):
        if c != "hold":
            assert len(v) == (2 if c == "envelope_steady" else 23)
        summary.append(
            {
                "window": w,
                "control": c,
                "sites": len(v),
                "pairs": sum(x["pairs"] for x in v),
                "readings": sum(x["readings"] for x in v),
                "median_reference": median(x["reference_rmse"] for x in v),
                "median_trial": median(x["candidate_rmse"] for x in v),
                "wins": sum(x["mse_gain"] > 0 for x in v),
                "ties": sum(x["mse_gain"] == 0 for x in v),
                "distinct": sum(x["distinct_gain"] > 0 for x in v),
                "balanced": sum(x["release_balanced"] > 0 for x in v),
                "all_omissions": sum(
                    x["worst_omission"] is not None and x["worst_omission"] > 0
                    for x in v
                ),
                "two_percent": sum(x["win_2pct"] for x in v),
                "stable": sum(x["stable"] for x in v),
                "resistant": sum(x["release_resistant"] for x in v),
                "fragile": "|".join(
                    x["site"]
                    for x in v
                    if x["mse_gain"] > 0 and not x["release_resistant"]
                ),
            }
        )
    return summary, detail, versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("store", "prior", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    with patch.object(score_salt, "PIN", PIN):
        sample = score_salt.recover(a.store, a.prior)
    assert score_salt.reproduce(sample) == 56418
    tables = compute(sample)
    a.dest.mkdir(mode=0o700)
    for name, table in zip(("summary", "details", "versions"), tables, strict=True):
        score_salt.save(a.dest / (name + ".csv"), table)
        print(name, len(table))


if __name__ == "__main__":
    main()
