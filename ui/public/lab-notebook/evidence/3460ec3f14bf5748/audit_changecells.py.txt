"""Keep the earlier fixed mixed-air and paired controls, including station counts."""

import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from air_stats import summarize
from point_stats import ROOT, close, load

MODES = ("omit_west", "omit_south", "omit_north")


def inspect(folder):
    data = load(folder / "changecells.json")
    old = load(ROOT / "changeregime.json")
    for d, r in data.items():
        for width, groups in r["match"].items():
            for band, rows in groups.items():
                for k, x in rows.items():
                    assert x["fixed"] == old[d]["match"][width][band][k]["frozen"]
    report = summarize(folder, "changecells", ("fixed", *MODES))
    report.pop("passes")
    for width, q in report.items():
        q["prior"] = q.pop("tests")
        checks = q["tests"] = {}
        for m in MODES:
            trials = checks[m] = {}
            for band in ("all", "late", "daily"):
                trial = trials[band] = {}
                vals = [r[band] for r in q["launch"].values()]
                for baseline in ("fixed", "pair"):
                    gap = [r[m] - r[baseline] for r in vals]
                    trial[baseline] = {
                        "wins": sum(x < 0 for x in gap),
                        "mean": fmean(gap),
                        "omission": max(
                            fmean(gap[:j] + gap[j + 1 :]) for j in range(7)
                        ),
                    }
    report["better_than_pair"] = all(
        r["pair"]["mean"] < 0
        for q in report.values()
        for t in q["tests"].values()
        for r in t.values()
    )
    return report


if __name__ == "__main__":
    close("changecells", inspect)
