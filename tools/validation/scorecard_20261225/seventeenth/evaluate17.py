"""Repeat all prior gates, plus the previously identified excursions."""

from statistics import mean
from unittest.mock import patch

import evaluate16
from evaluate14 import peak_metrics
from gates import HERE, OUT, read
from period16 import NEW as previous

from period17 import NEW, OLD

PRIOR = HERE.parent / "sixteenth/evidence"


def maxima(tr):
    return [max(tr[j : j + 96]) for j in range(0, 384, 96)]


def score(group, method, extra=False, partial=False):
    def fetch(k, *d):
        if k in {"nl_base_" + p for p in previous["nl"]}:
            k = k.replace("_base_", "_current_")
        return read(k, *d)

    with (
        patch.object(evaluate16, "OLD", OLD),
        patch.object(evaluate16, "NEW", NEW),
        patch.object(evaluate16, "read", fetch),
    ):
        s = evaluate16.score(group, method, extra, partial)
    misses = s["misses"]
    if group == "bay" and "flood" in s["rows"]:
        a, b = [
            read("bay_" + m + "_flood")["trace"]["lower"] for m in ("current", method)
        ]
        y, x, z = [
            maxima(t[k]) for t, k in ((a, "observed"), (a, "model"), (b, "model"))
        ]
        mae = [mean(abs(u - v) for u, v in zip(y, c, strict=True)) for c in (x, z)]
        s["early"] = {"measured": y, "before": x, "trial": z, "mae": mae}
        if mae[1] > mae[0]:
            misses.append("earlier pulses")
    if group == "nl":
        if "feb22nl" in s["rows"]:
            a = read("nl_ebb-50_feb22nl", PRIOR)["trace"]
            b = read("nl_" + method + "_feb22nl")["trace"]
            excursions = s["excursions"] = []
            for j in (335, 632):
                y, x, z = [
                    d["lower"][k][j] - d["upper"][k][j]
                    for d, k in ((a, "observed"), (a, "model"), (b, "model"))
                ]
                excursions.append([y, x, z])
                if abs(z - y) >= abs(x - y):
                    misses.append("spike " + str(j))
        pair = previous["nl"]
        if set(pair) <= s["rows"].keys():
            tides = [
                (u, v)
                for p in pair
                for u, v in zip(
                    read("nl_current_" + p)["tides"],
                    read(f"nl_{method}_{p}")["tides"],
                    strict=True,
                )
            ]
            g = s["groups"]["winter_pair"] = peak_metrics(tides)
            assert g["n"] == 27
            for p in pair:
                a, b = s["rows"][p]["lower"]["rmse"][1:]
                if b >= a:
                    misses.append(p + " deep")
            if g["mae"][1] >= g["mae"][0]:
                misses.append("winter peaks")
            if g["time"][1] > g["time"][0]:
                misses.append("winter timing")
    s["qualified"] = s["qualified"] and not misses
    return s


if __name__ == "__main__":
    for p in sorted(OUT.glob("nl_*_feb22nl.json")):
        m = p.stem.split("_")[1]
        s = score("nl", m, False, True)
        print(
            m,
            len(s["rows"]),
            *[round(v["rmse"][2] - v["rmse"][1], 2) for v in s["pooled"].values()],
            "spikes",
            *[round(q[2]) for q in s["excursions"]],
            "min",
            s.get("residual", {}).get("minutes", [None])[-1],
            s["misses"][:6],
        )
