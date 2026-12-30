"""Passive release and ideal hydraulic work conditional on an external level."""

import numpy as np
from outlet_sources import emit, coverage
from water_balance import storage, records, volume, Storage

WATER_WEIGHT = 1000.0 * 9.80665


def bounds(curve, h0, h1, tail):
    """Unlimited outlet with no resistance and the receiver always at its lowest sample."""
    if not np.isfinite([h0, h1, tail]).all() or h0 < h1:
        raise ValueError("Finite nonincreasing internal elevations required")
    stop = min(h0, max(h1, tail))
    total = volume(curve, h0) - volume(curve, h1)
    passive = volume(curve, h0) - volume(curve, stop)
    short = volume(curve, stop) - volume(curve, h1)
    # Integral of specific weight times lift, over each released water column.
    if stop > h1:
        low = np.maximum(h1, curve.elevations)
        depth = np.maximum(stop - low, 0.0)
        average = tail - (low + stop) * 0.5
        work = float(np.sum(depth * average)) * curve.area * WATER_WEIGHT
    else:
        work = 0.0
    assert min(passive, short, work) >= 0 and abs(passive + short - total) < 1e-6
    assert (
        WATER_WEIGHT * short * (tail - stop) - 0.01
        <= work
        <= WATER_WEIGHT * short * max(0.0, tail - h1) + 0.01
    )
    return dict(
        gravity_limit_m3=passive,
        unexplained_m3=short,
        minimum_work_kwh=work / 3.6e6,
        extra_tailwater_reduction_to_drain_m=max(0.0, tail - h1),
    )


def test():
    box = Storage([0.0, 0.0], [], 5.0)
    assert bounds(box, 5.0, 1.0, 1.0)["unexplained_m3"] == 0.0
    assert bounds(box, 5.0, 5.0, 7.0)["minimum_work_kwh"] == 0.0
    result = bounds(box, 5.0, 1.0, 3.0)
    assert result["unexplained_m3"] == result["gravity_limit_m3"] == 20.0
    assert abs(result["minimum_work_kwh"] * 3.6e6 - WATER_WEIGHT * 20.0) < 1.0e-8
    assert result == bounds(Storage([1.0, 1.0], [], 5.0), 6.0, 2.0, 4.0)
    assert (
        abs(
            bounds(box, 5.0, 1.0, 7.0)["minimum_work_kwh"] * 3.6e6
            - WATER_WEIGHT * 160.0
        )
        < 1.0e-7
    )
    try:
        bounds(box, 1.0, 2.0, 4.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Rise accepted")


def run():
    test()
    curve = storage()
    lines = []
    for r in records():
        for shift in (8, 7, 9):
            timed = coverage(r["a"], r["b"], shift)
            for allowance in (0.0, 0.30, 0.60):
                z = timed["minimum_m"] - allowance
                row = bounds(curve, r["begin_m"], r["end_m"], z)
                cap = {}
                for cfs in (300, 780):
                    # Credit every missing second with maximum opportunity at an
                    # arbitrarily low receiver. No claim about the hours between samples.
                    amount = cfs * 0.3048**3 * timed["unsupported_s"]
                    cap[str(cfs)] = max(0.0, row["unexplained_m3"] - amount)
                assert cap["780"] <= cap["300"] <= row["unexplained_m3"]
                if timed["unsupported_s"] == 0:
                    assert cap["780"] == row["unexplained_m3"]
                lines.append(
                    dict(
                        first=r["a"],
                        last=r["b"],
                        training=r["phase"],
                        utc_minus=shift,
                        local_lower_m=allowance,
                        lowest_tail_m=z,
                        **timed,
                        **row,
                        minimum_mean_kw=row["minimum_work_kwh"] * 3600 / r["seconds"],
                        remainder_after_gap_credit_m3=cap,
                    )
                )
    emit(
        dict(
            water_specific_weight_N_m3=WATER_WEIGHT,
            rows=lines,
            assumptions=[
                "Highest possible passive decline if tailwater never below the stated level. No friction or tidal duration limit.",
                "Work is hydraulic only, if all unexplained volume is discharged to that receiver. Other removal paths can invalidate this inference.",
                "Gap scenarios credit unobserved time at comparison caps, with arbitrary head and no overdraw. No work floor asserted across gaps.",
            ],
        ),
        "gravity",
    )
    for row in lines:
        if row["utc_minus"] == 8 and row["local_lower_m"] == 0:
            print(
                row["first"],
                row["training"],
                *[
                    round(row[k], 3)
                    for k in [
                        "minimum_m",
                        "maximum_m",
                        "unsupported_s",
                        "longest_gap_s",
                        "unexplained_m3",
                        "extra_tailwater_reduction_to_drain_m",
                        "minimum_mean_kw",
                    ]
                ],
                row["remainder_after_gap_credit_m3"],
            )


if __name__ == "__main__":
    run()
