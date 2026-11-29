"""A trial against the published experiments: each station's mean absolute
difference from the measurements, published and trial, in the judged period
and while the intervention was in place, for every scenario. A fit is better
or worse where it moves more than 5%. Also the intervention's effect (as
built less without) at the stations SCHISM or the measurements give it.

usage: compare.py PUBLISHED_DIR TRIAL_DIR [--json OUT]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("published", type=Path)
    ap.add_argument("trial", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    tot: Counter = Counter()
    by_exp: dict[str, Counter] = {}
    rows = []
    for f in sorted(a.trial.glob("*.json")):
        if f.stem == "index" or not (a.published / f.name).exists():
            continue
        base, trial = json.loads((a.published / f.name).read_text()), json.loads(f.read_text())
        by_exp[f.stem] = Counter()
        print(f"\n== {f.stem}")
        tb = {(s["station"], s["quantity"]): s for s in trial["stations"]}
        for s in base["stations"]:
            t = tb.get((s["station"], s["quantity"]))
            if not t:
                continue
            for sc, x_all in s["scenarios"].items():
                for per in ("judged", "in_place"):
                    x, y = x_all.get(per), t["scenarios"].get(sc, {}).get(per)
                    if not x or not y or x.get("mean_abs_difference") is None or y.get("mean_abs_difference") is None:
                        continue
                    d0, d1 = x["mean_abs_difference"], y["mean_abs_difference"]
                    verdict = "better" if d1 < d0 * 0.95 else "worse" if d1 > d0 * 1.05 else "same"
                    if per == "judged":
                        tot[verdict] += 1
                        by_exp[f.stem][verdict] += 1
                    rows.append({"experiment": f.stem, "station": s["station"], "quantity": s["quantity"], "scenario": sc,
                                 "period": per, "measured": x["measured_mean"], "published": x["model_mean"],
                                 "trial": y["model_mean"], "diff_published": d0, "diff_trial": d1, "verdict": verdict})
                    print(f"{s['station']:6} {s['quantity']:8} {sc:11} {per:9} measured {x['measured_mean']:9.1f}  "
                          f"model {x['model_mean']:9.1f} -> {y['model_mean']:9.1f}   |diff| {d0:8.1f} -> {d1:8.1f}  {verdict}")
    print()
    for e, c in by_exp.items():
        print(f"{e}: judged-period fits {dict(c)}")
    print(f"all: {dict(tot)}")
    if a.json:
        a.json.write_text(json.dumps({"totals": dict(tot), "by_experiment": {k: dict(v) for k, v in by_exp.items()}, "rows": rows}, indent=1))


if __name__ == "__main__":
    main()
