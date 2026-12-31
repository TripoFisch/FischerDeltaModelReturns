"""Score an independent file against the same recorded station values."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import score_salt
from rehearse import TRIALS
from score_clock import PIN as ANCESTOR

PIN = "a394ec84a0f4457b2e6a05e8347ffdab7c312052d17dea86197d8e4fb9faa426"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    assert json.loads((a.dest / "seal.json").read_text())["archive"] == ANCESTOR
    with (
        patch.object(score_salt, "PIN", PIN),
        patch.object(
            score_salt,
            "TRIALS",
            ("six", "lasting", "clock_signed", "clock_phase", *TRIALS),
        ),
    ):
        rows = score_salt.recover(a.store, a.dest)
        n = score_salt.reproduce(rows)
        assert n == 56418
        print("Reproduced", n)
        stations, summary = score_salt.score(rows)
    groups = {
        (r["quantity"], r["method"], r["window"]): r
        for r in summary
        if r["view"] == "all"
    }
    checks = []
    for param in ("specific_conductance", "salinity"):
        for method in TRIALS:
            report = {"quantity": param, "method": method}
            for w in ("full", "d01", "late", "latest", "full_exact", "d14"):
                s = groups[param, method, w]
                ref = groups[param, "lasting", w]
                assert (s["pairs"], s["sites"]) == (ref["pairs"], ref["sites"])
                if w == "d14":
                    assert all(s[k] == ref[k] for k in ("rmse", "mae"))
                    continue
                if w == "full_exact":
                    report[w] = s["rmse"] <= ref["rmse"]
                    continue
                for key in ("rmse", "mae"):
                    report[w + "_" + key] = (
                        s[key] <= ref[key] if w == "full" else s[key] < ref[key]
                    )
                report[w + "_guard"] = not s["over10"]
                report[w + "_wins"] = all(
                    2 * s["wins_" + k] >= s["sites"] for k in ("DSM2", "issued")
                )
            report["passes"] = all(v for v in report.values() if isinstance(v, bool))
            checks.append(report)
    score_salt.save(a.dest / "summary.csv", summary)
    score_salt.save(a.dest / "checks.csv", checks)
    score_salt.save(
        a.dest / "stations.csv",
        [
            r
            for r in stations
            if r["view"] in {"all", "eligible"}
            and r["window"] in {"full", "d01", "late", "latest", "full_exact", "d14"}
        ],
    )
    print("Passing", sum(c["passes"] for c in checks), "of", len(checks))


if __name__ == "__main__":
    main()
