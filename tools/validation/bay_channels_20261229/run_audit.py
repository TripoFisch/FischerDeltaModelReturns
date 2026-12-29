"""Aggregate prespecified screens, with the site-start as the unit of weight."""

from pathlib import Path
import json
import numpy as np
import pandas as pd
from port_source import CASES, PCT

PRIMARY = ["whole", "week1", "week2", "d1-2", "d3-5", "d6-10", "d11-14", "d14"]


def record_health():
    summary = []
    for group in ("levels", "points", "bounds", "physical", "throat"):
        a = pd.read_csv(group + "-stations.csv")
        b = pd.read_csv(group + "-matched.csv")
        assert not a.duplicated(["method", "case", "station", "band"]).any()
        for name, d in a.groupby("method"):
            complete = d[d.band == "whole"]
            assert len(complete) == 233
            week = d[d.band.isin(["week1", "week2"])]
            end = d[d.band == "d14"]
            assert len(end) > 200
            pre = complete[complete.case.isin(CASES[:2])]
            later = complete[~complete.case.isin(CASES[:2])]
            pc = complete[complete.station == PCT]
            assert len(pc) == 6
            use = d[d.band.isin(PRIMARY)]
            gain = use.error / use.raw - 1
            worst = use.loc[gain.idxmax()]
            q = b[(b.method == name) & (b.band == "whole")]
            assert len(q) == 21
            summary.append(
                dict(
                    family=group,
                    method=name,
                    n=len(complete),
                    first_n=len(pre),
                    first_pre=pre.raw.mean(),
                    first=pre.error.mean(),
                    later_pre=later.raw.mean(),
                    later=later.error.mean(),
                    wins=(complete.error < complete.raw - 1.0e-7).sum(),
                    unchanged=np.isclose(
                        complete.error, complete.raw, rtol=0, atol=1e-7
                    ).sum(),
                    error=complete.error.mean(),
                    last=end.error.mean(),
                    against_hold=(complete.error < complete.held).sum(),
                    pc=pc.error.mean(),
                    mapped=pc.at66.mean(),
                    pc_won=(pc.error < pc.raw - 1.0e-7).sum(),
                    median_change=100 * (complete.error / complete.raw - 1).median(),
                    windows=len(use),
                    harm=(gain > 0.05).sum(),
                    weeks=len(week),
                    weekly=(week.error > 1.05 * week.raw).sum(),
                    maximum=100 * gain.max(),
                    site=worst.station,
                    case=worst.case,
                    band=worst.band,
                    dsm_wins=(q.margin > 0).sum(),
                    model=q.error.mean(),
                    qual=q.qual.mean(),
                    port_wins=(q.loc[q.station == "Port Chicago", "margin"] > 0).sum(),
                )
            )
    pd.DataFrame(summary).to_csv("run-audit.csv", index=False, float_format="%.10g")
    measured = pd.read_csv("memory-measured.csv")
    assert (
        len(measured) == 350 and not measured.duplicated(["case", "grid", "arm"]).any()
    )
    assert measured["failure"].isna().all()
    assert measured.lowest.min() >= -1e-9 and measured.highest.max() <= 1 + 1e-9
    assert measured.cfl.max() < 0.451
    checks = {}
    for k in ("physical", "throat"):
        items = json.loads(Path(k + "-seal.json").read_text())
        assert len(items) == 30
        checks[k] = dict(
            residual=max(r["residual"] for r in items.values()),
            minimum=min(r["minimum"] for r in items.values()),
            largest_exchange_fraction=max(r["max_turnover"] for r in items.values()),
            roundoff=max(r["closure"] for r in items.values()),
            limited=sum(r["limited"] for r in items.values()),
        )
    assert (
        len(
            pd.read_csv("flow-reversals.csv").query(
                "fit=='base' and shift==0 and method=='blend'"
            )
        )
        == 61
    )
    print(checks)
    Path("run-checks.json").write_text(json.dumps(checks, indent=2) + "\n")


if __name__ == "__main__":
    record_health()
