"""Score the sealed trajectories using the original Delta verification clock."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import score_salt
from early_context import METHODS as NAMES
from score_drift import PIN as PARENT

PIN = "b9d9a28b7a442b6ca1a61d67e09b4df1f297043dd5596bdf536162a9e69a7a5e"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    assert json.loads((a.dest / "seal.json").read_bytes())["archive"] == PARENT
    trials = ("six", "damped", "combined", "joint", *NAMES)
    with (
        patch.object(score_salt, "PIN", PIN),
        patch.object(score_salt, "TRIALS", trials),
    ):
        rows = score_salt.recover(a.store, a.dest)
        print("Reproduced", score_salt.reproduce(rows))
        stations, summary = score_salt.score(rows)
        checks = [
            r for r in score_salt.gates(stations, summary) if r["method"] in NAMES
        ]
    network = {
        (r["quantity"], r["window"], r["method"]): r
        for r in summary
        if r["view"] == "all"
    }
    gauges = {
        (r["quantity"], r["window"], r["method"], r["site"]): r["rmse"]
        for r in stations
        if r["view"] == "all"
    }
    for r in checks:
        q, m = r["quantity"], r["method"]
        for w in ("full", "full_exact"):
            fields = ("rmse",) if w == "full_exact" else ("rmse", "mae")
            control = "combined" if w == "full" else "joint"
            r[w + "_" + control] = all(
                network[q, w, m][f] <= network[q, w, control][f] for f in fields
            )
        r["middle"] = r["sacramento"] = None
        if q == "specific_conductance":
            r["middle"] = all(
                gauges[q, "d14", m, s] < gauges[q, "d14", "combined", s]
                for s in ("MDM", "VCU")
            )
            r["sacramento"] = all(
                gauges[q, "full", m, s] < gauges[q, "full", "issued", s]
                for s in ("GSS", "SDC")
            )
        r["passes"] = all(v for v in r.values() if isinstance(v, bool))
    score_salt.save(a.dest / "checks.csv", checks)
    score_salt.save(a.dest / "summary.csv", summary)
    score_salt.save(
        a.dest / "stations.csv",
        [
            r
            for r in stations
            if r["view"] in ("all", "eligible", "older")
            and r["window"] in ("full", "full_exact", "d14", "d01", "late", "latest")
        ],
    )
    print("Passes", sum(r["passes"] for r in checks), "of", len(checks))


if __name__ == "__main__":
    main()
