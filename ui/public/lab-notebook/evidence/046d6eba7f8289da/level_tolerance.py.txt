"""Separate an initial-level error from an arbitrary common vertical datum."""

import numpy as np
from rebank_inputs import HERE, read, emit, sha
from net_loss import permitted
from storage216 import Storage
from cell_owner import geometry
from compare import pixel_area


def change(curve, volume, elapsed, q, limits):
    if "reason" in limits:
        return dict(reason=limits["reason"])
    minimum, maximum = limits["lower"], limits["upper"]
    # Equivalent loss = given loss - change in issue volume / elapsed time.
    vl = None if maximum is None else volume + elapsed * (q - maximum)
    vh = None if minimum is None else volume + elapsed * (q - minimum)
    if vh is not None and vh < 0.0:
        return dict(reason="negative required volume")
    h = curve.level(volume)
    lo = None if vl is None or vl < 0 else curve.level(vl) - h
    hi = None if vh is None else curve.level(vh) - h
    if lo is not None and hi is not None:
        assert lo < hi
    dv = 0.0
    dh = 0.0
    if hi is not None and hi < 0.0:
        dh = hi
        dv = vh - volume
    elif lo is not None and lo >= 0.0:
        dh = lo
        dv = vl - volume
    return dict(lower=lo, upper=hi, nearest_limit_m=dh, nearest_limit_m3=dv)


def contains(r, x):
    return (
        "reason" not in r
        and (r["lower"] is None or x > r["lower"])
        and (r["upper"] is None or x <= r["upper"])
    )


def common(bounds):
    if any("reason" in b for b in bounds):
        return dict(reason="missing individual support")
    u = max((b["lower"] for b in bounds if b["lower"] is not None), default=None)
    v = min((b["upper"] for b in bounds if b["upper"] is not None), default=None)
    if u is not None and v is not None and u >= v:
        return dict(reason="no overlap")
    return dict(lower=u, upper=v)


def tests():
    flat = Storage(np.array([1.0]), np.array([]), 100.0)
    r = change(flat, 50.0, 10.0, 4.0, dict(lower=3.0, upper=6.0))
    assert np.allclose([r["lower"], r["upper"]], [-0.2, 0.1])
    assert not contains(r, r["lower"]) and contains(r, r["upper"])
    assert "reason" in change(flat, 30.0, 10.0, 0.0, dict(lower=5.0, upper=6.0))
    assert change(flat, 10.0, 10.0, 1.0, dict(lower=0.0, upper=4.0))["lower"] is None
    assert "reason" in common(
        [dict(lower=None, upper=0.0), dict(lower=0.1, upper=None)]
    )
    return dict(direction=True, empty=True, equality=True, negative_excluded=True)


def run():
    r = read(HERE / "loss.json")
    g = geometry()
    z = g["surface"][np.isfinite(g["surface"])]
    curve = Storage(z, np.empty(0), pixel_area)
    raised = Storage(z + 0.10, np.empty(0), pixel_area)
    movements = (-0.10, -0.05, -0.01, 0.0, 0.01, 0.05, 0.10)
    records = {}
    dh = dv = 0.0
    for day, groups in r["targets"].items():
        if "04-" not in day:
            continue
        responses = records[day] = {}
        for view, combination in groups.items():
            if view == "only":
                continue
            series = responses[view] = {}
            for proxy in ["jones", "volume"]:
                constraints = []
                analysis = {}
                for phase in (0, 1):
                    candidate = next(
                        s
                        for s in g["steps"]
                        if (s["target"], s["training"], s["rate"])
                        == (day, phase, proxy)
                    )
                    initial = candidate["initial_m3"]
                    elapsed = candidate["lead_s"]
                    q = candidate["change_m3s"]
                    initial_head = curve.level(initial)
                    ov = abs(
                        sum(raised.volumes(initial_head + 0.10))
                        - sum(curve.volumes(initial_head))
                    )
                    dh = max(dh, abs(raised.level(initial) - initial_head - 0.10))
                    dv = max(dv, ov)
                    test = combination["train_" + str(phase)]
                    limits = test["limits"]
                    result = change(curve, initial, elapsed, q, limits)
                    assert (
                        contains(result, 0.0) == test["prediction"][proxy]["compatible"]
                    )
                    constraints.append(result)
                    held = []
                    for shift in movements:
                        total = sum(curve.volumes(initial_head + shift))
                        equivalent = q - (total - initial) / elapsed
                        agrees = permitted(limits, equivalent)
                        assert agrees == contains(result, shift)
                        if agrees:
                            held.append(shift)
                    analysis[str(phase)] = dict(
                        range=result,
                        compatible_m=held,
                        initial_m=initial_head,
                        initial_m3=initial,
                        original_m3s=q,
                    )
                joint = common(constraints)
                series[proxy] = dict(
                    joint=joint,
                    compatible_m=[v for v in movements if contains(joint, v)],
                    halves=analysis,
                )
    assert dh < 1.0e-8 and dv < 1.0e-4
    return dict(
        source=sha(HERE / "loss.json"),
        targets=records,
        shifts_m=movements,
        tests=tests(),
        datum_delta_m=0.10,
        datum_volume_error_m3=dv,
        datum_level_error_m=dh,
        convention="lower excluded and upper included. null denotes an unrestricted side",
    )


if __name__ == "__main__":
    r = run()
    for d, sets in r["targets"].items():
        for tag, z in sets.items():
            if not tag.endswith("clear"):
                continue
            for mode, v in z.items():
                print(
                    d,
                    tag,
                    mode,
                    v["joint"],
                    v["compatible_m"],
                    [
                        (p, round(q["range"]["nearest_limit_m"], 4))
                        for p, q in v["halves"].items()
                    ],
                )
    print(r["datum_volume_error_m3"], r["datum_level_error_m"])
    emit(r, "uncertainty")
