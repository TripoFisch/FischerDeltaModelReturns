"""Filtered inlet scores on the pre-existing seven release-absent scenarios."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import (
    AGES,
    AHEAD,
    GROUPS,
    ORIGIN,
    SITES,
    STEP,
    forecast,
    metrics,
    sources,
    verifying,
)
from challenge import bound
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window
from tide_center import LABELS, WIDTH, impacts, shift_mean

SOURCE = (
    Path(__file__).resolve().parents[1] / "budget216_inlets_20261230" / "results.json"
)


def volumes(y, p, ref):
    mask = np.isfinite(y)
    if not np.isfinite(p[mask]).all():
        raise ArithmeticError("Changed supported intervals")
    scale = STEP / 1.0e6
    absolute = p[mask].sum() * scale
    delta = (p[mask] - ref[mask]).sum() * scale
    h = ref[mask].sum() * scale
    if not np.isclose(absolute, delta + h):
        raise ArithmeticError("Boundary ledger failed")
    return {
        "samples": int(mask.sum()),
        "mean_flow": float(p[mask].mean()) if mask.any() else None,
        "held_Mm3": h,
        "trial_Mm3": absolute,
        "difference_Mm3": delta,
    }


def summarize(rows):
    out = {}
    methods = next(iter(rows.values()))["metrics"]
    for span in GROUPS:
        stage = {}
        for method in methods:
            data = [r["metrics"][method][span] for r in rows.values()]
            base = [r["metrics"]["hold"][span] for r in rows.values()]
            n = sum(v["n"] for v in data)

            def avg(k, records=data, count=n):
                return sum(v["n"] * v[k] for v in records if v["n"]) / count

            ss = sum(z["n"] * z["rmse"] ** 2 for z in data if z["n"])
            original = sum(z["n"] * z["rmse"] ** 2 for z in base if z["n"])
            stage[method] = {
                "samples": n,
                "rmse": np.sqrt(ss / n),
                "mae": avg("mae"),
                "bias": avg("bias"),
                "gain": 100 * (1 - np.sqrt(ss / original)) if original > 0 else None,
                "wins": sum(
                    z["n"] > 0 and z["rmse"] < h["rmse"]
                    for z, h in zip(data, base, strict=True)
                ),
                "sensitivity": bound(np.sum([w["sensitivity"] for w in data], axis=0)),
            }
        out[span] = stage
    return out


def checks(scores, labels):
    result = {}
    for label in labels:
        count = {}
        for age, summary in scores.items():
            for span in ("first", "full"):
                y = summary[span]
                trial = y[label]
                gain = trial["gain"] > 0 and trial["mae"] < y["hold"]["mae"]
                guard = (
                    age != "1"
                    or trial["gain"] >= 1
                    and trial["wins"] >= 5
                    and trial["sensitivity"]["independent"]["wins_at_5"]
                )
                count[age + "_" + span] = {"gain": gain, "guard": guard}
        result[label] = {
            "slices": count,
            "pass": all(z["gain"] and z["guard"] for z in count.values()),
        }
    return result


def study(path):
    base = json.loads(SOURCE.read_bytes())["cases"]["freeport"]
    net = receipt()
    route = net["network"]["routes"]["freeport"]
    site = SITES["freeport"]
    feeds = sources()
    rows = {str(a): {} for a in AGES}
    with closing(connect(Path(path))) as db:
        for d, t in issues().items():
            q = frame(load_window(db, d, receipt=net), t, STEP)
            y = verifying(q[site], WIDTH)
            for age in AGES:
                last = ORIGIN - 4 * age
                history = {s: q[s][: last + 1].copy() for s in (site, *route["dist_m"])}
                controls, info = forecast(
                    "freeport", route, t, age, history, feeds[site]
                )
                shift, proof = shift_mean(history[site])
                if proof["reason"] == "estimated" and not np.isclose(
                    proof["latest_mean"], controls["hold"][0]
                ):
                    raise ArithmeticError("Historical mean drift")
                raw = controls["hold"]
                trials = {
                    k: raw + addition
                    for k, addition in impacts(shift, age, AHEAD).items()
                }
                predictions = {"hold": raw, "fixed": controls["fixed"], **trials}
                stats = metrics(y, predictions)
                for meth in ("hold", "fixed"):
                    for span in GROUPS:
                        entry = base[str(age)][d]["metrics"][meth][span]
                        if stats[meth][span]["n"] != entry["n"] or not np.isclose(
                            stats[meth][span]["rmse"], entry["rmse"], rtol=1.0e-8
                        ):
                            raise ValueError("Changed earlier score")
                rows[str(age)][d] = {
                    "metrics": stats,
                    "offset": shift,
                    "method": proof,
                    "fallback": info["fallback"],
                    "volumes": {k: volumes(y, p, raw) for k, p in predictions.items()},
                }
    results = {k: summarize(v) for k, v in rows.items()}
    return {"rows": rows, "scores": results, "gates": checks(results, LABELS)}


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print({k: v["pass"] for k, v in obj["gates"].items()})
    for k, s in obj["scores"].items():
        print(k, [round(float(r["offset"]), 2) for r in obj["rows"][k].values()])
        for f in ("first", "full"):
            print(
                f,
                [
                    (m, round(r["rmse"], 3), round(r["mae"], 3), r["wins"])
                    for m, r in s[f].items()
                ],
            )
