"""Retain the inherited checks against their original controls and compare with the promoted replay."""

import math
import sys
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import evaluate15
import evaluate17
import period17
from evaluate14 import peak_metrics
from gates import OUT, read

from period18 import NEW, OLD

REF = Path(__file__).resolve().parent.parent / "seventeenth" / "evidence"


def rms(x):
    return math.sqrt(mean(v * v for v in x))


def score(group, method, extra=False, partial=False):
    def get(k, *paths):
        if k.startswith("nl_current_") and not paths and k[11:] in OLD["nl"]:
            return read(k, REF)
        if k in {"nl_base_" + p for p in period17.NEW["nl"]}:
            return read(k.replace("_base_", "_current_"), REF)
        return read(k, *paths)

    with (
        patch.object(evaluate17, "OLD", OLD),
        patch.object(evaluate17, "NEW", NEW),
        patch.object(evaluate17, "read", get),
        patch.object(evaluate15, "read", get),
    ):
        s = evaluate17.score(group, method, extra, partial)
    failed = s["misses"]
    rows = s["rows"]
    if group == "bay":
        if "flood" in rows:
            x, z = [
                read("bay_" + m + "_flood")["trace"]["lower"]
                for m in ("current", method)
            ]
            measured = x["observed"]
            scores = s["evacuation"] = {}
            for k, n in [("day", 96), ("post", 36), ("morning", 72)]:
                sl = slice(-n, -48 if k == "morning" else None)
                residual = [
                    [a - b for a, b in zip(t["model"][sl], measured[sl], strict=True)]
                    for t in (x, z)
                ]
                v = scores[k] = {
                    "n": len(residual[0]),
                    "bias": list(map(mean, residual)),
                    "rmse": list(map(rms, residual)),
                }
                if k != "morning" and v["rmse"][1] > v["rmse"][0]:
                    failed.append(k + " rmse")
    else:
        s["earlier_checks"] = list(failed)
        pairs = {}
        olds = {}
        for p, row in rows.items():
            a = olds[p] = read("nl_current_" + p)
            b = read(f"nl_{method}_{p}")
            pairs[p] = list(zip(a["tides"], b["tides"], strict=True))
            for k, v in row.items():
                v["rmse"][1] = a["scores"][k]["rmse"]
                v["bias"][0] = a["scores"][k]["bias"]
            s["peaks"][p] = peak_metrics(pairs[p])
            s["timing"][p][1] = s["peaks"][p]["time"][0]
        s["beats_previous"] = sum(
            v["rmse"][2] < v["rmse"][1]
            for p, row in rows.items()
            if p in period17.PRIOR
            for v in row.values()
        )
        for k, v in s["pooled"].items():
            old = math.sqrt(
                sum(x[k]["rmse"][1] ** 2 * x[k]["n"] for x in rows.values()) / v["n"]
            )
            v["rmse"][1] = old
            v["mean_abs_bias"][0] = mean(abs(x[k]["bias"][0]) for x in rows.values())
            if v["rmse"][2] > old or (k == "lower" and v["rmse"][2] == old):
                failed.append("promoted " + k)

        def tides(periods):
            return peak_metrics([x for p in periods for x in pairs[p]])

        overall = s["overall"] = tides(pairs)
        if overall["mae"][1] >= overall["mae"][0]:
            failed.append("promoted peaks")
        if overall["time"][1] > overall["time"][0]:
            failed.append("promoted timing")
        if abs(overall["bias"][1]) > abs(overall["bias"][0]):
            failed.append("promoted bias")
        recent = period17.NEW["nl"]
        if set(recent) <= set(pairs):
            m = s["groups"]["latest"] = tides(recent)
            m["deep"] = [
                math.sqrt(
                    sum(
                        rows[p]["lower"]["rmse"][j] ** 2 * rows[p]["lower"]["n"]
                        for p in recent
                    )
                    / sum(rows[p]["lower"]["n"] for p in recent)
                )
                for j in (1, 2)
            ]
            for k in ("time", "mae", "deep"):
                if m[k][1] > m[k][0]:
                    failed.append("latest " + k)
        if "feb22nl" in rows:
            a = olds["feb22nl"]["trace"]
            b = read("nl_" + method + "_feb22nl")["trace"]
            vals = []
            for r, k in [(a, "observed"), (a, "model"), (b, "model")]:
                cols = [r[x][k] for x in ("lower", "upper")]
                vals.append(
                    (
                        cols[0],
                        [
                            x - y if None not in (x, y) else None
                            for x, y in zip(*cols, strict=True)
                        ],
                    )
                )
            stats = s["crossing"] = {}
            for j, k in enumerate(("deep", "gradient")):
                y, x, z = [r[j] for r in vals]
                errors = stats[k] = [
                    rms(t[i] - y[i] for i in range(317, 354)) for t in (x, z)
                ]
                if errors[1] >= errors[0]:
                    failed.append("crossing " + k)
            jump = stats["jump"] = [v[0][336] - v[0][335] for v in vals]
            if abs(jump[2] - jump[0]) >= abs(jump[1] - jump[0]):
                failed.append("jump")
            stats["deep_samples"] = [v[0][335:337] for v in vals]
    s["qualified"] = s["qualified"] and not failed
    return s


if __name__ == "__main__":
    for f in sorted(OUT.glob("nl_*_feb22nl.json")):
        method = f.stem.split("_")[1]
        if method == "current":
            continue
        s = score("nl", method, partial="partial" in sys.argv)
        v = s["overall"]
        print(
            method,
            len(s["rows"]),
            *[round(u["rmse"][2] - u["rmse"][1], 3) for u in s["pooled"].values()],
            *[round(v[k][1] - v[k][0], 2) for k in ("mae", "time")],
            round(s["crossing"]["jump"][2]),
            ",".join(s["misses"][:6]),
        )
