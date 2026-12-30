"""Hypothetical unresolved overbank pockets with explicit area and water accounting."""

from datetime import datetime
import math
import numpy as np
from inputs import HERE, digest, emit, read
from history import collect
from retention import context, SENSORS
from measure import counts, combine
from footprint import sample

THRESHOLD = 3.89
DEPTHS = (0.12, 0.5)
ARMS = {"closed": ("closed", 0.0), "instant": ("instant", 0.0)}
ARMS.update(
    {
        mode + str(days): (mode, float(days))
        for mode in ("linear", "gravity")
        for days in (7, 14, 28)
    }
)


def evolve(measured, depth, mode, tau):
    # S = x² D/2 per unit area for a spread of local filling thresholds.
    if (
        not depth > 0
        or mode not in ("instant", "closed", "linear", "gravity")
        or (mode in ("linear", "gravity") and not tau > 0)
    ):
        raise ValueError("Invalid retention limit")
    capacity = depth / 2.0
    v = start = added = drained = 0.0
    previous = None
    active = False
    for when, head in measured:
        if not math.isfinite(head):
            raise ValueError("Missing level")
        dt = when - previous if previous is not None else 0.0
        if dt < 0:
            raise ValueError("Reversed clock")
        previous = when
        # The last observed head sets the state over the following interval.
        before = v
        if active and dt > 0:
            if mode == "linear":
                v *= math.exp(-dt / tau)
            if mode == "gravity":
                v = capacity * max(0.0, math.sqrt(v / capacity) - dt / tau) ** 2
        if mode == "instant" and head <= THRESHOLD:
            v = 0.0
        drained += before - v
        active = head <= THRESHOLD
        occupied = max(0.0, min(1.0, (head - THRESHOLD) / depth))
        refill = max(0.0, capacity * occupied**2 - v)
        added += refill
        v += refill
        assert -1e-14 <= v <= capacity + 1e-14
    residual = start + added - drained - v
    assert abs(residual) < 1.0e-11
    return dict(
        capacity=capacity,
        remaining=v,
        supplied=added,
        removed=drained,
        balance=residual,
        occupancy=math.sqrt(v / capacity),
    )


def check():
    for depth in DEPTHS:
        storm = [(0.0, 4.9), (1.0, 3.0), (4.5, 3.0), (8.0, 3.0)]
        for name, (mode, tau) in ARMS.items():
            totals = evolve(storm, depth, mode, tau)
            assert totals["supplied"] == depth * 0.5
            expected = {
                "closed": 1.0,
                "instant": 0.0,
                "linear": math.exp(-3.5 / (tau or 1.0)),
                "gravity": max(0.0, 1.0 - 7.0 / (tau or 1.0)),
            }[mode]
            assert abs(expected - totals["occupancy"]) < 1.0e-13
            event = evolve(storm + [(8.0, 4.9), (9.0, 4.9)], depth, mode, tau)
            assert (
                abs(event["occupancy"] - 1.0) < 1.0e-13
                and abs(event["removed"] - totals["removed"]) < 1.0e-13
            )
            assert not evolve([(i, 2.0) for i in range(50)], depth, mode, tau)[
                "occupancy"
            ]
    try:
        evolve([(2.0, 4.0), (1.0, 3.0)], 0.1, "closed", 0.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Reversed clock ignored")
    return dict(arms=len(ARMS), repeated=True, closure=True, reversed_clock=True)


def run():
    history = read(HERE / "duration.json")
    field = sample()["median"]
    stage, receipts = collect()
    assert receipts == history["sources"]
    summary = {}
    evidence = read(HERE / "retention.json")["dates"]
    for d, row, initial, areas in context():
        trial = history["dates"][d]
        stamp = datetime.fromisoformat(trial["time"])
        screen = trial["windows"]["28"]
        available = screen["full"]
        series = sorted(
            (
                ((t - stamp).total_seconds() / 86400.0, v)
                for t, v in stage.items()
                if 0 <= (stamp - t).total_seconds() <= 28 * 86400.0
            )
        )
        assert len(series) == screen["samples"]
        eligible = available and row["stage"] < THRESHOLD and series[-1][1] < THRESHOLD
        terrain = (abs(field - THRESHOLD) < 0.005) & areas["reach"] & ~areas["corridor"]
        offer = terrain & ~initial
        report = summary[d] = dict(
            supported=available,
            active=eligible,
            potential_cells=int(terrain.sum()),
            modes={},
        )
        for depth in DEPTHS:
            layer = report["modes"][str(depth)] = {}
            for name, (mode, tau) in ARMS.items():
                value = evolve(series, depth, mode, tau) if available else None
                rec = layer[name] = dict(m_per_unit_area=value)
                p = value["occupancy"] if eligible else 0.0
                for sensor in SENSORS:
                    keep, wet = row["labels"][sensor]
                    clear = keep & areas["reach"]
                    base = evidence[d]["reach_" + sensor]["now"]
                    added = clear & offer
                    good = int((added & wet).sum())
                    misses = int(added.sum()) - good
                    error = sum(base[2:]) + (misses * p * p + good * ((1 - p) ** 2 - 1))
                    overlap = counts(clear, wet, initial | (offer & (p > 0.5)))
                    assert (
                        abs(
                            float(
                                (
                                    (np.where(offer, p, initial)[clear] - wet[clear])
                                    ** 2
                                ).sum()
                            )
                            - error
                        )
                        < 1.0e-8
                    )
                    assert (p > 0.5) or overlap == base
                    rec[sensor] = dict(
                        budget=overlap,
                        squared=error,
                        expected_dry=misses,
                        expected_wet=good,
                    )
    totals = {}
    for period in ("first", "later"):
        days = {
            d: v for d, v in summary.items() if (d[:4] < "2020") == (period == "first")
        }
        by = totals[period] = dict(
            eligible=[d for d, v in days.items() if v["active"]],
            supported=sum(v["supported"] for v in days.values()),
        )
        for sensor in SENSORS:
            for depth in DEPTHS:
                table = by[sensor + "_" + str(depth)] = {}
                for name in ARMS:
                    rows = {
                        d: v["modes"][str(depth)][name][sensor] for d, v in days.items()
                    }
                    basic = combine(x["budget"] for x in rows.values())
                    gain = {
                        d: sum(evidence[d]["reach_" + sensor]["now"][2:]) - v["squared"]
                        for d, v in rows.items()
                    }
                    table[name] = dict(
                        **basic,
                        brier=sum(v["squared"] for v in rows.values())
                        / basic["counts"][0],
                        fractional_gain=sum(gain.values()),
                        drop_best=sum(gain.values()) - max(gain.values()),
                        best=max(gain, key=gain.get),
                        worst=min(gain, key=gain.get),
                        changed=sum(abs(i) > 1.0e-8 for i in gain.values()),
                    )
    return dict(
        tests=check(),
        dates=summary,
        totals=totals,
        inputs=digest(HERE / "duration.json"),
    )


if __name__ == "__main__":
    result = run()
    for name, v in result["totals"].items():
        print(name, v["supported"], v["eligible"])
        for key, x in v.items():
            if key.startswith("green_"):
                print(
                    key,
                    [
                        (
                            k,
                            x[k]["wrong"],
                            round(x[k]["fractional_gain"]),
                            round(x[k]["drop_best"]),
                        )
                        for k in ARMS
                    ],
                )
    emit(result, "pocket")
