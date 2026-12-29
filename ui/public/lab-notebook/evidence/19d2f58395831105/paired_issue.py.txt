"""Paired means by launch. Report missing support explicitly."""

import csv
from collections import defaultdict
import numpy as np
from sherman import HERE
from region_review import csv_rows


def aggregate():
    groups = defaultdict(dict)
    for x in csv.DictReader(open(HERE / "join-comparison.csv")):
        key = tuple(x[k] for k in ["point", "group", "lag", "band", "target"])
        groups[key].setdefault(x["issue"], {})[x["arm"]] = x
    out = []
    for key, entries in groups.items():
        site, group, lag, band, target = key
        for arm in sorted({k for d in entries.values() for k in d}):
            compare = ("issue" if arm.startswith("issue_") else "live") + "_raw"
            v = [x for x in entries.values() if arm in x and compare in x]
            if not v:
                continue

            def vals(k, attr="error"):
                return np.array([float(x[k][attr]) for x in v])

            reference = vals(compare)
            y = vals(arm)
            native = vals("reference_hold")
            w = y / reference - 1
            out.append(
                dict(
                    point=site,
                    group=group,
                    lag=lag,
                    band=band,
                    target=target,
                    arm=arm,
                    n=len(v),
                    mean=y.mean(),
                    baseline=reference.mean(),
                    external_or_held=native.mean(),
                    vs_native_or_held=int((y < native).sum()),
                    wins=int((y < reference).sum()),
                    above5=int((w > 0.05).sum()),
                    worst_pct=100 * w.max(),
                    median=np.median(y - reference),
                    bias=vals(arm, "bias").mean(),
                    direction=vals(arm, "direction").mean(),
                )
            )
    csv_rows("join-pairs", out)
    b = defaultdict(list)
    for x in csv.DictReader(open(HERE / "discharge-bands.csv")):
        assert int(x["last_end"]) < int(x["cutoff"])
        for period in ["whole", "w1" if int(x["day"]) <= 7 else "w2", "d" + x["day"]]:
            b[x["point"], x["arm"], x["typ"], period].append(x)
    results = []
    for (point, arm, typ, period), rows in b.items():
        count = sum(int(x["n"]) for x in rows)
        value = sum(int(x["covered"]) for x in rows)
        results.append(
            dict(
                point=point,
                arm=arm,
                kind=typ,
                period=period,
                n=count,
                coverage=value / count,
                issues=len(set(x["issue"] for x in rows)),
                mean_width=np.mean([float(x["width"]) for x in rows]),
                low_days=sum(int(x["covered"]) / int(x["n"]) < 0.75 for x in rows),
                days=len(rows),
            )
        )
    csv_rows("band-transfer", results)
    for x in out:
        if (
            x["group"] == "transfer"
            and x["lag"] == "0"
            and x["band"] in ("whole", "native")
            and x["target"] == "raw"
            and x["arm"]
            in (
                "live_tide",
                "issue_tide",
                "live_skill",
                "live_gate",
                "live_last",
                "live_flow",
            )
        ):
            print(
                x["point"],
                x["band"],
                x["arm"],
                x["n"],
                x["wins"],
                x["above5"],
                *(round(x[n], 2) for n in ("mean", "baseline", "external_or_held")),
            )
    for x in results:
        if x["period"] == "whole" and x["arm"] in ("live_raw", "live_flow"):
            print(
                x["point"],
                x["arm"],
                x["kind"],
                x["issues"],
                round(x["coverage"], 3),
                round(x["mean_width"], 2),
            )


if __name__ == "__main__":
    aggregate()
