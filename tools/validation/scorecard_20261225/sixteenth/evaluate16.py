"""Extend the predeclared comparison with the residual-tide test."""

from unittest.mock import patch

import evaluate14
import evaluate15
from gates import OUT, read
from period15 import NEW as LAST

from period16 import NEW, OLD


def score(group, method, extra=False, partial=False):
    def fetch(k, *dirs):
        if k in {"nl_base_" + p for p in LAST["nl"]}:
            return read(k.replace("_base_", "_current_"))
        return read(k, *dirs)

    with (
        patch.object(evaluate15, "OLD", OLD),
        patch.object(evaluate15, "NEW", NEW),
        patch.object(evaluate14, "read", fetch),
    ):
        s = evaluate15.score(group, method, extra, partial)
    if group != "nl":
        return s
    misses = s["misses"]
    periods = LAST["nl"]
    if "jan26" in s["rows"]:
        pair = [read("nl_" + m + "_jan26")["tides"][9] for m in ("current", method)]
        u, v = pair
        assert u[:3] == [722, 808, 774] and u[4] == 673
        s["residual"] = {"peak": pair, "minutes": [(x[3] - x[2]) * 10 for x in pair]}
        if v[3] in (v[0], v[1] - 1) or abs(v[3] - v[2]) > 3:
            misses.append("residual time")
        if abs(v[4] - v[5]) > abs(u[4] - u[5]):
            misses.append("residual amplitude")
    if set(periods) <= set(s["rows"]):
        tides = [
            (u, v)
            for p in periods
            for u, v in zip(
                read("nl_current_" + p)["tides"],
                read("nl_" + method + "_" + p)["tides"],
                strict=True,
            )
        ]
        assert len(tides) == 28
        g = s["groups"]["january"] = evaluate14.peak_metrics(tides)
        if g["time"][1] > g["time"][0]:
            misses.append("january timing")
        if g["mae"][1] >= g["mae"][0]:
            misses.append("january peaks")
        for p in periods:
            a, b = s["rows"][p]["lower"]["rmse"][1:]
            if b >= a:
                misses.append(p + " deep")
    if extra and not partial:
        a, b = s["groups"]["reserve"]["time"]
        if b > a:
            misses.append("reserve timing")
    s["qualified"] = s["qualified"] and not misses
    return s


if __name__ == "__main__":
    for f in sorted(OUT.glob("nl_*_jan26.json")):
        m = f.stem.split("_")[1]
        s = score("nl", m, False, True)
        a = s["residual"]
        print(
            m,
            len(s["rows"]),
            a["minutes"][-1],
            round(a["peak"][-1][5]),
            *[round(q["rmse"][2] - q["rmse"][1], 2) for q in s["pooled"].values()],
            round(s["groups"].get("january", {"time": [0, 0]})["time"][1]),
            round(s["returning"]["mae"][2]) if "returning" in s else "-",
            s["misses"][:6],
        )
