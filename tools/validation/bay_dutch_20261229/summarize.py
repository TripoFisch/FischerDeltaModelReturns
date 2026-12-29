"""Compact sufficient statistics, including each exact calendar and rejected variant.

The separate private trace contains modeled interior levels and gate exchange
only. This public file aggregates each existing paired panel in SI units.
"""

import json
from pathlib import Path

import numpy as np

from barrier import CASES
from extract import sha
from zeedata import CALENDAR, LAB, TARGETS, read, save
from zeescore import panels


def terms():
    packed = []
    index = {}
    candidates = list(CASES)
    trace_index = {}
    summary = {}
    for period in CALENDAR:
        streams, _ = read(period)
        for step in (300, 150):
            key = f"{period}-{step}"
            reports = {}
            for kind in ("control", "barriers"):
                reports.update(json.loads(Path(f"{kind}-{key}.json").read_bytes()))
            assert set(reports) == set(candidates + ["exterior"])
            times = None
            policy = {}
            for candidate in candidates + ["exterior"]:
                if candidate != "exterior":
                    f = LAB.parent / "private" / f"{key}-{candidate}.npz"
                    trace_index[f.name] = sha(f)
                    with np.load(f, allow_pickle=False) as z:
                        if times is None:
                            times = z["times"]
                        else:
                            assert np.array_equal(times, z["times"])
                        x = z["interior"]
                for i, site in enumerate(TARGETS):
                    _t, obs, sea, masks, wanted = panels(
                        period, streams, {"times": times}, site
                    )
                    pred = sea if candidate == "exterior" else x[i]
                    r = reports[candidate]["stations"][site]
                    assert r["expected_10min"] == wanted and not np.any(
                        masks["paired"] & ~masks["target_exact"]
                    )
                    for panel, m in masks.items():
                        if panel not in r:
                            continue
                        e = pred[m] - obs[m]
                        assert np.isfinite(e).all()
                        index[f"{key}/{candidate}/{site}/{panel}"] = len(packed)
                        packed.append([e.size, e.sum(), abs(e).sum(), e @ e])
                if candidate == "exterior":
                    continue
                v = reports[candidate]
                control = reports["current"]
                h = v["hydraulics"]
                ch = control["hydraulics"]
                policy[candidate] = {
                    "mean_improvement_pct": {
                        group: 100
                        * (1 - v["mean_rmse"][group] / control["mean_rmse"][group])
                        for group in v["mean_rmse"]
                    },
                    "worst_station_increase_pct": {
                        group: 100
                        * (
                            max(
                                v["stations"][site][group]["rmse"]
                                / control["stations"][site][group]["rmse"]
                                for site in TARGETS
                            )
                            - 1
                        )
                        for group in ("paired", "both_00")
                    },
                    "same_number_closures": h["starts"] == ch["starts"],
                    "same_start_time": h["first_closed"] == ch["first_closed"],
                    "same_end_time": h["last_closed"] == ch["last_closed"],
                    "zero_closed_loss": h["max_abs_flow_shut_m3s"] < 0.01,
                    "passive": h["active_work_count_below_minus_1w"] == 0,
                    "conservative": h["net_storage_fraction_prism"] <= 0.001,
                    "paired_available": v["minimum_coverage"] >= 0.9,
                }
            summary[key] = policy
    assert len(index) == len(packed)
    np.savez_compressed(
        "station-terms.npz", terms=np.array(packed), key=np.array(list(index))
    )
    save("screen", summary)
    save(
        "model-traces",
        {
            "sha256": trace_index,
            "columns": ["times", "discharge", "closed", "interior"],
            "interior_order": TARGETS,
            "raw_inputs": False,
        },
    )
    print(len(packed), "paired panels", len(trace_index), "model traces")
    for name in candidates[1:]:
        failed = []
        for key, record in summary.items():
            a = record[name]
            if any(
                (
                    a["mean_improvement_pct"][p] < 1
                    or a["worst_station_increase_pct"][p] > 5
                )
                for p in ("paired", "both_00")
            ):
                failed.append(key)
        print(name, failed)


if __name__ == "__main__":
    terms()
