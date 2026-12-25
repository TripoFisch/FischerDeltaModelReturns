"""Recompute the peak checks from saved scores and enforce identical timestamps and targets."""

import math
from datetime import datetime

from evaluate import OLD, read

KB = "01407081"
SA = "01406710"


def check():
    meta = read("station")
    assert (meta["last_before"], meta["first_after"], meta["missing"]) == (
        "2012-10-29T03:54:00Z",
        "2012-10-30T04:00:00Z",
        240,
    )
    results = {}
    for event in ("sandy", "sandy_5", "dec", "jan"):
        tag = "sandy_wave" if event.startswith("sandy") else event + "_observed"
        before = read("coast_" + tag + "_8_subtidal", OLD)
        data = read("wave_" + event)
        for site in (KB, SA) if tag == "sandy_wave" else (KB,):
            station = data[site]
            cases = station["cases"]
            assert cases["previous"] == before[site]["previous"]
            if event != "sandy_5":
                assert cases["grid"] == before[site]["grid"]
            n = cases["previous"]["wind"]["n"]
            row = {}
            for key, score in cases.items():
                estimate = score["wind"]
                assert (
                    n == estimate["n"]
                    and estimate["observed"] == cases["previous"]["wind"]["observed"]
                )
                assert math.isfinite(estimate["rmse"])
                if key not in ("previous", "grid"):
                    diag = station["diagnostics"][key]
                    assert (
                        diag["peak_depth"] > 0.15
                        and diag["min_setup"]
                        <= diag["setup_at_peak"]
                        <= diag["max_setup"]
                    )
                if tag == "sandy_wave" and site == KB:
                    assert (
                        not score["passes"]
                        and score["observed"] is None
                        and estimate["peak"] is None
                    )
                    peak = score["peak_only"]
                    delta = peak["model_peak_m"] - 13.8 * 0.3048
                    lag = (
                        datetime.fromisoformat(peak["time"])
                        - datetime.fromisoformat("2012-10-30T00:54:00Z")
                    ).total_seconds() / 60
                    assert (
                        abs(peak["difference_m"] - delta) < 1.0e-8
                        and peak["lag_minutes"] == lag
                    )
                    ok = False
                else:
                    delta = estimate["delta_m"]
                    rise, lag, fall = estimate["lag_min"]
                    ok = (
                        abs(delta) <= 0.1
                        and abs(lag) <= 15
                        and max(abs(rise), abs(fall)) <= 30
                        and estimate["rmse"] < score["plain"]["rmse"]
                    )
                    assert ok == score["passes"]
                row[key] = {
                    "passes": ok,
                    "n": n,
                    "rmse": estimate["rmse"],
                    "delta_m": delta,
                    "lag_min": lag,
                }
            results[event + "_" + site] = row
    return {
        "station": meta,
        "events": results,
        "eligible": all(r["sheltered"]["passes"] for r in results.values()),
    }
