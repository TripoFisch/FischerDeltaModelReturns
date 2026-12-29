"""Use the same launches for each candidate and comparator. No event weighting by length."""

import json, csv, numpy as np
from pathlib import Path
from collections import defaultdict

rows = list(csv.DictReader(open("phase-scores.csv")))
registry = json.load(open("phase-receipts.json"))
data = defaultdict(dict)
for r in rows:
    k = (r["site"], r["target"], r["window"], r["minutes"], r["issue"])
    data[k][r["method"]] = (float(r["error"]), float(r["bias"]))
res = []
for site in ["FPOC1", "VONC1"]:
    for months in ["all", "early", "later"]:
        for target in ["center", "raw"]:
            for band in sorted(set(r["window"] for r in rows)):
                for lag in ("0", "-15", "15"):
                    subset = {
                        i: v
                        for (p, t, w, m, i), v in data.items()
                        if (site, target, band, lag) == (p, t, w, m)
                        and (
                            months == "all" or (i < "2026042312") == (months == "early")
                        )
                    }
                    if not subset:
                        continue
                    for arm in sorted(set.union(*[set(v) for v in subset.values()])):
                        use = sorted(i for i, v in subset.items() if arm in v)
                        y = np.array([subset[i][arm][0] for i in use])
                        x = np.array([subset[i]["standard"][0] for i in use])
                        s = np.array([subset[i]["steady"][0] for i in use])
                        b = np.array([subset[i][arm][1] for i in use])
                        pct = 100 * (y - x) / x
                        leave = (
                            ((y - x).sum() - (y - x)) / (len(y) - 1)
                            if len(y) > 1
                            else np.array([0.0])
                        )
                        res.append(
                            dict(
                                site=site,
                                months=months,
                                target=target,
                                band=band,
                                minutes=lag,
                                arm=arm,
                                n=len(y),
                                rmse=y.mean(),
                                baseline=x.mean(),
                                held=s.mean(),
                                median_change=np.median(y - x),
                                bias=b.mean(),
                                won=int((y < x - 1e-8).sum()),
                                beat_held=int((y < s - 1e-8).sum()),
                                worst_pct=pct.max(),
                                worst_issue=use[pct.argmax()],
                                over5=int((pct > 5).sum()),
                                max_omission=leave.max(),
                            )
                        )
with open("phase-pairs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(res[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(res)
for site in ["FPOC1", "VONC1"]:
    for d in res:
        if (
            d["site"] == site
            and d["months"] == "all"
            and d["minutes"] == "0"
            and d["band"] == "whole"
            and d["target"] == "raw"
        ):
            print(
                site,
                d["arm"],
                d["n"],
                round(d["rmse"], 3),
                d["won"],
                d["over5"],
                round(d["worst_pct"], 2),
            )
