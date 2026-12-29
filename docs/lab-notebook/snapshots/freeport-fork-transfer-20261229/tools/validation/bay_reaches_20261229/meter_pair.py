"""Paired error, direction, physical units and relative changes. Equal vote per case."""

import csv, json, sys, hashlib
from collections import defaultdict
import numpy as np
from sherman import HERE, save
from region_review import csv_rows


def compare(year):
    x = defaultdict(dict)
    for r in csv.DictReader((HERE / f"meter-score-{year}.csv").open()):
        id = (r["site"], r["date"])
        for subset in ("all", r["site"]):
            table = x[(subset, r["challenge"], r["period"])]
            table.setdefault(r["method"], {})[id] = r
    out = []
    for (id, test, band), methods in x.items():
        for name, items in methods.items():
            for ref in ("steady", "mean", "clock21", "solver"):
                if ref == name or ref not in methods:
                    continue
                keys = sorted(set(items) & set(methods[ref]))
                if not keys:
                    continue

                def vec(field):
                    return np.array(
                        [
                            [float(m[q][field]) for q in keys]
                            for m in (methods[ref], items)
                        ]
                    )

                assert (np.diff(vec("n"), axis=0) == 0).all()
                a, b = vec("rmse")
                c, d = vec("direction")
                delta = 100 * (b / a - 1)
                worst = keys[delta.argmax()]
                score = dict(
                    site=id,
                    panel=test,
                    band=band,
                    control=ref,
                    arm=name,
                    n=len(keys),
                    before=a.mean(),
                    after=b.mean(),
                    wins=int((b < a).sum()),
                    mean_pct=delta.mean(),
                    median_pct=np.median(delta),
                    losses5=int((delta > 5).sum()),
                    maximum_pct=delta.max(),
                    worst=".".join(worst),
                    dir_before=100 * c.mean(),
                    dir_after=100 * d.mean(),
                    bias=vec("bias")[1].mean(),
                )
                out.append(score)
    csv_rows("meter-comparison-" + str(year), out)
    for v in out:
        if (
            v["site"] == "all"
            and v["panel"] == "stable"
            and v["band"] == "whole"
            and v["control"] == "mean"
        ):
            print(
                v["arm"],
                v["n"],
                v["wins"],
                *[
                    round(v[k], 2)
                    for k in ["before", "after", "median_pct", "dir_after"]
                ],
                v["losses5"],
            )


if __name__ == "__main__":
    compare(int(sys.argv[1]))
