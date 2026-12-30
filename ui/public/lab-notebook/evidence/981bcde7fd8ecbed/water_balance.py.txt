"""Finite-volume bookkeeping over fitted, dated New Hope stages. No withdrawals fitted as pump data."""

import itertools
import math
import numpy as np
from scipy.optimize import brentq
from outlet_sources import HERE, read, emit, clocks, intervals
from rebank_inputs import geometry_only, geometry, fit, tile, label, hydrology
from storage216 import Storage


def volume(curve, h):
    if not np.isfinite(h):
        raise ValueError("Invalid elevation")
    k = int(np.searchsorted(curve.elevations, h, side="right"))
    if not k:
        return 0.0
    return float(curve.capacity[k - 1] + curve.area * k * (h - curve.elevations[k - 1]))


def area(curve, h):
    return float(curve.area * np.searchsorted(curve.elevations, h, side="left"))


def net(curve, h0, h1, seconds):
    if seconds <= 0:
        raise ValueError("Expected positive elapsed time")
    return (volume(curve, h0) - volume(curve, h1)) / seconds


def limiting():
    box = Storage([0.0, 0.0, 0.0, 1.0, 1.0], [], 2.0)
    assert volume(box, -1) == 0 and volume(box, 1) == 6 and volume(box, 3) == 26
    assert area(box, 1) == 6 and area(box, 2) == 10 and net(box, 1, 3, 10) == -2
    assert net(box, 1, 1, 100) == 0 and net(box, 3, 1, 10) == 2
    assert box.level(0) == 0.0 and box.level(6) == 1.0
    try:
        net(box, 1.0, 2.0, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("Zero interval accepted")


def storage():
    return geometry_only()[2]["mapped"]


def stage_scenarios(curve, start, finish, seconds, d):
    return [
        net(curve, start + i * d, finish + j * d, seconds)
        for i, j in itertools.product((-1, 0, 1), repeat=2)
    ]


def records():
    return read(HERE / "budget.json")["windows"]


def run():
    limiting()
    curve = storage()
    changed = Storage(curve.core + 1.25, curve.fringe + 1.25, curve.area)
    face = geometry()[1][0]
    benchmark = hydrology(curve)
    windows = []
    maximum = 0.0
    for a, b in intervals()[:3]:
        dt = (clocks()[b] - clocks()[a]).total_seconds()
        for phase in (0, 1):
            pair = [np.where(tile == phase, label(d), -1) for d in (a, b)]
            h0, h1, count = fit(face, *pair, phase)
            v0, v1 = map(lambda h: volume(curve, h), (h0, h1))
            q = net(curve, h0, h1, dt)
            # Check a compensated sum and the inverse at every fitted height.
            for z, v in [(h0, v0), (h1, v1)]:
                alt = curve.area * math.fsum(np.maximum(z - curve.elevations, 0.0))
                assert abs(v - alt) < 1e-4 and abs(curve.level(v) - z) < 1e-10
                maximum = max(maximum, abs(v - alt), abs(volume(changed, z + 1.25) - v))
            middle = (h0 + h1) / 2
            assert (
                abs(
                    (net(curve, h0, middle, dt / 2) + net(curve, middle, h1, dt / 2))
                    / 2
                    - q
                )
                < 1e-10
            )
            assert abs(net(changed, h0 + 1.25, h1 + 1.25, dt) - q) < 1e-9
            area_mean = (v0 - v1) / (h0 - h1) if h0 != h1 else area(curve, h0)
            ref = next(
                s
                for s in benchmark
                if s["first"] == a and s["training"] == phase and s["rate"] == "volume"
            )
            assert (
                abs(ref["change_m3s"] - max(0.0, q)) < 1e-8
                and abs(ref["initial_m3"] - v1) < 1e-4
            )
            windows.append(
                dict(
                    a=a,
                    b=b,
                    phase=phase,
                    seconds=dt,
                    fit_cells=count,
                    begin_m=float(h0),
                    end_m=float(h1),
                    begin_m3=v0,
                    end_m3=v1,
                    begin_area_m2=area(curve, h0),
                    end_area_m2=area(curve, h1),
                    linear_height_mean_area_m2=area_mean,
                    net_loss_m3s=q,
                    loss_m3=v0 - v1,
                    sensitivities_m3s={
                        str(cm): stage_scenarios(curve, h0, h1, dt, 0.01 * cm)
                        for cm in (1, 5, 10)
                    },
                )
            )
    changes = []
    for phase in (0, 1):
        for start, stop in zip(windows[phase::2], windows[2 + phase :: 2]):
            assert start["b"] == stop["a"]

            # Move the common endpoint in both fits together. The two fits may
            # use different clear pixels, so their starting levels stay separate.
            def diff(d):
                return net(
                    curve, stop["begin_m"] + d, stop["end_m"], stop["seconds"]
                ) - net(curve, start["begin_m"], start["end_m"] + d, start["seconds"])

            upper = max(start["begin_m"], stop["begin_m"]) + 3.0
            lower = curve.elevations[0] - max(start["end_m"], stop["begin_m"]) - 1.0
            root = (
                brentq(diff, lower, upper) if diff(lower) <= 0 <= diff(upper) else None
            )
            if root is not None:
                assert abs(diff(root)) < 1e-8
            sens = {}
            for key, v in start["sensitivities_m3s"].items():
                w = stop["sensitivities_m3s"][key]
                sens[key] = dict(lower=min(w) - max(v), upper=max(w) - min(v))
            changes.append(
                dict(
                    phase=phase,
                    boundary=start["b"],
                    difference_m3s=diff(0.0),
                    relative_boundary_offset_m=root,
                    separate_fit_jump_m=stop["begin_m"] - start["end_m"],
                    separate_fit_jump_m3=stop["begin_m3"] - start["end_m3"],
                    change_range_m3s=sens,
                )
            )
    assert maximum < 1e-4
    result = dict(
        windows=windows,
        changes=changes,
        max_volume_disagreement_m3=maximum,
        pixel_count=len(curve.elevations),
        full_area_m2=curve.area * len(curve.elevations),
        cell_area_m2=curve.area,
        offsets="Ordered combinations of minus, zero and plus at initial then final height. Differences are later rate less preceding rate.",
    )
    emit(result, "budget")
    print("areas", result["full_area_m2"], maximum)
    for w in windows:
        print(
            w["a"],
            w["phase"],
            *[
                round(w[k], 5)
                for k in [
                    "begin_m",
                    "end_m",
                    "begin_m3",
                    "end_m3",
                    "begin_area_m2",
                    "end_area_m2",
                    "net_loss_m3s",
                ]
            ],
        )
    print(changes)


if __name__ == "__main__":
    run()
