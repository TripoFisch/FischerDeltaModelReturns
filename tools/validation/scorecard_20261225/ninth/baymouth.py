"""Verify storage, crest timing, coverage and station comparisons offline."""

import json
from datetime import datetime
from math import sqrt
from pathlib import Path
from statistics import mean

from gates import HERE as PREVIOUS
from gates import read
from verdict import KB, verify

CASES = json.loads(Path(__file__).with_name("experiments.json").read_bytes())["sandy"]


def shoulders(values, step=6):
    imax = values.index(max(values))
    threshold = values[imax] - 0.2

    def cross(dir):
        j = imax
        while values[j] >= threshold:
            j += dir
            assert 0 <= j < len(values)
        return step * (
            j - dir * (threshold - values[j]) / (values[j - dir] - values[j])
        )

    return [cross(-1), step * imax, cross(1)]


def assess(cases=CASES, read=read, *, widened=False):
    out = {}
    previous = PREVIOUS / "evidence"
    masks = read("weather", previous)
    figure = read("figure18")
    z = figure["plotted_m"]
    assert len(z) == 421 and 0 < figure["max_step_min"] < 25
    for mode, event, scale in cases:
        key = f"{mode}_{event}_{scale}"
        row = read("momentum_" + key)
        ref = read(f"inlet_banks_{event}_{scale}", previous)
        assert row["mode"] == mode and row["locations"] == ref["locations"]
        assert min(row["ports"]) >= 3
        if widened and "wide" in mode.split("-"):
            assert (
                row["ports"][0] > ref["ports"][0] and row["ports"][1] == ref["ports"][1]
            )
        else:
            assert row["ports"] == ref["ports"]
        audit = row["checks"]
        assert (
            audit["lost"] == 0
            and 0 <= audit["closure"] < 1e-9
            and 0 < audit["peakCourant"] < 1
        )
        assert abs(sum(audit["exchange"]) - audit["storage"]) < 1
        assert (
            0 <= min(row["storage_m3"]) and max(row["storage_m3"]) <= audit["peakFlood"]
        )
        if "advect" in mode:
            assert audit["maxTravel"] < 1 and audit["limited"] == 0
        ports = row["propagation"]
        out[key] = {
            "volume": audit["peakFlood"],
            "area": audit["maxFloodArea"],
            "gains_m": [r["level"] - ports[1]["level"] for r in ports[5:7]],
            "sites": {},
        }
        if event == "sandy":
            kb, sa = (row["sites"][site]["trace"] for site in (KB, "01406710"))
            overlap = [
                (a - b) ** 2
                for a, b in zip(z, kb["observed"], strict=True)
                if b is not None
            ]
            assert len(overlap) == figure["n"] == 201
            assert abs(sqrt(mean(overlap)) - figure["overlap_rmse_m"]) < 1e-9
            assert kb["first"] == figure["first"]
            delta = max(sa["model"]) - max(kb["model"])
            at = 189  # 00:54 UTC
            out[key].update(
                crest_difference_m=delta,
                measured_difference_m=row["sites"]["01406710"]["observed"]["crest_m"]
                - 4.20624,
                at_0054_m=[
                    sa["observed"][at] - z[at],
                    sa["model"][at] - kb["model"][at],
                ],
                direction_ok=delta < 0,
                plot_rmse_m=sqrt(
                    mean((x - y) ** 2 for x, y in zip(z, kb["model"], strict=True))
                ),
                plot_lag_min=[
                    m - y for m, y in zip(shoulders(kb["model"]), shoulders(z))
                ],
            )
        for site, r in row["sites"].items():
            w = r["wind"]
            old = ref["sites"][site]
            assert r["plain"] == old["plain"]
            assert (
                w["n"] == old["wind"]["n"] and w["observed"] == old["wind"]["observed"]
            )
            if event == "sandy":
                t = r["trace"]
                assert t["first"] == masks["first"] and t["interval"] == 360
                assert t["observed"] == old["trace"]["observed"] and len(
                    t["model"]
                ) == len(row["storage_m3"])
                valid = [
                    None if i in masks["excluded"][site] else v
                    for i, v in enumerate(t["observed"])
                ]
                verify(dict(t, observed=valid), w)
            if site == KB and event == "sandy":
                assert t["observed"].count(None) == 220 and r["observed"] is None
                peak = r["peak_only"]
                delta = max(t["model"]) - 4.20624
                assert abs(delta - peak["difference_m"]) < 1e-9
                lag = (
                    datetime.fromisoformat(peak["time"])
                    - datetime.fromisoformat("2012-10-30T00:54:00Z")
                ).total_seconds() / 60
                assert lag == peak["lag_minutes"]
                ok = False
            else:
                delta = w["delta_m"]
                rise, lag, fall = w["lag_min"]
                ok = (
                    abs(delta) <= 0.1
                    and abs(lag) <= 15
                    and max(abs(rise), abs(fall)) <= 30
                    and w["rmse"] < r["plain"]["rmse"]
                )
            assert ok == r["passes"]
            out[key]["sites"][site] = {
                "delta_m": delta,
                "lag_min": lag,
                "n": w["n"],
                "rmse": w["rmse"],
                "passed": ok,
            }
    assert not any(
        r["passed"]
        for k, v in out.items()
        if "sandy" in k
        for s, r in v["sites"].items()
        if s == KB
    )
    assert all(not row["sites"][KB]["passed"] for k, row in out.items() if "sandy" in k)
    return out


if __name__ == "__main__":
    for k, r in assess().items():
        print(
            k,
            round(r["volume"] / 1e6, 1),
            *[round(v, 2) for v in r["gains_m"]],
            *[round(100 * v["delta_m"], 2) for v in r["sites"].values()],
        )
