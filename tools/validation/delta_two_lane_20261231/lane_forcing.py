"""Read one frozen issue. Interpolate only between forecast fields on its own clock."""

import json
from dataclasses import dataclass
from datetime import UTC, datetime

import numpy as np

from lane_budget import Lane, Step, readout, solve
from lane_profiles import curves

CLOCK = int(datetime(2026, 12, 31, 7, tzinfo=UTC).timestamp()) + np.arange(93) * 900
DAYS = ["2026-12-31", "2027-01-01"]
FIELDS = {
    "flow_up": "m3/s",
    "flow_down": "m3/s",
    "level": "m",
    "area": "m2",
    "ec": "uS/cm",
    "salinity": "psu",
}
TRACERS = ("ec", "salinity")


def forecast(path, n):
    import fdmr_py

    idx = json.loads((path / "index.json").read_bytes())
    meta = json.loads((path / "source.json").read_bytes())
    pub = meta["published"]
    if (
        idx["version"] != "ours"
        or not pub < CLOCK[0] <= pub + 3600
        or idx["cycle"] != "2026-12-31T04:45Z"
    ):
        raise ValueError("Unexpected forecast")
    arrays = {k: [] for k in FIELDS}
    for suffix in ("", ".quality"):
        actual = []
        for day in DAYS:
            rec = fdmr_py.read_field_file(str(path / "delta" / f"{day}{suffix}.fdf"))
            rid, dims, size, layers, m, t, dt, fields = rec
            if (rid, dims, size, layers, m, dt) != (
                "delta" + suffix.replace(".", ":"),
                1,
                n,
                1,
                96,
                900,
            ):
                raise ValueError("Unexpected file shape")
            window = t + dt * np.arange(m)
            use = np.isin(window, CLOCK)
            actual.extend(window[use])
            for name, unit, data in fields:
                if name in arrays:
                    if unit != FIELDS[name]:
                        raise ValueError("Field unit mismatch")
                    arrays[name].append(
                        np.asarray(data, dtype=float).reshape((m, n))[use]
                    )
        if not np.array_equal(actual, CLOCK):
            raise ValueError("Incomplete interval")
    if any(len(records) != 2 for records in arrays.values()):
        raise ValueError("Missing forecast field")
    return {k: np.vstack(a) for k, a in arrays.items()}


@dataclass
class Forcing:
    dt: int
    count: int
    storage: np.ndarray
    level: np.ndarray
    tracers: np.ndarray
    through: np.ndarray
    velocity: np.ndarray
    incoming: np.ndarray
    supply: np.ndarray
    direction: np.ndarray


def force(net, j, data, dt):
    if 900 % dt:
        raise ValueError("Step must divide the 15-minute forecast interval")
    e = net.elem[j]
    length = e["end_m"] - e["start_m"]
    n = (CLOCK[-1] - CLOCK[0]) // dt
    times = CLOCK[0] + np.arange(n + 1) * dt

    def edge(k, field):
        samples = data[field][:, net.slots[k]]
        if not np.isfinite(samples).all():
            raise ValueError("Missing modeled input")
        return np.interp(times, CLOCK, samples)

    def center(k, field):
        vals = edge(k, field)
        return 0.5 * (vals[1:] + vals[:-1])

    area = edge(j, "area")
    levels = edge(j, "level")
    tracer = np.array([edge(j, f) for f in TRACERS])
    if not (area.min() > 0 and length > 0 and tracer.min() >= 0):
        raise ValueError("No positive support")
    u, v = center(j, "flow_up"), center(j, "flow_down")
    direction = np.where(u * v > 0, np.sign(u), 0)
    q = np.where(direction != 0, np.minimum(abs(u), abs(v)), 0.0)
    total = np.zeros(n)
    load = np.zeros((len(TRACERS), n))
    for sign, node in ((1, e["up"]), (-1, e["down"])):
        for k in net.joins[node]:
            if k == j:
                continue
            # Only a concurrent flow INTO the junction can supply this channel.
            entering = (
                center(k, "flow_down")
                if net.elem[k]["down"] == node
                else -center(k, "flow_up")
            )
            share = np.where(direction == sign, np.maximum(entering, 0.0), 0.0)
            total += share
            load += share * np.array([center(k, f) for f in TRACERS])
    positive = total > 0
    load[:, positive] /= total[positive]
    # Only the supplied part of the through-flow generates contrast. The remaining
    # common source/sink stays in the prescribed parent budget.
    return Forcing(
        dt,
        int(n),
        area * length,
        levels,
        tracer,
        q,
        2 * q / (area[:-1] + area[1:]),
        load,
        np.minimum(q, total),
        direction,
    )


def run(forcing, profile, rule, offset=0.0, side=None):
    """No model state is fed back into the archived mean or its downstream channel."""
    f = forcing
    stage = f.level + offset
    desired, _, _ = curves(profile, stage)
    _, k, opening = curves(profile, 0.5 * (stage[1:] + stage[:-1]))
    capacity = f.velocity * opening
    states = [Lane.mixed(desired[0], f.storage[0], values[0]) for values in f.tracers]
    # Channel and sensor are separate. [step,tracer,side].
    trace = np.zeros((f.count + 1, 2, 2))
    trace[0, :, 0] = trace[0, :, 1] = f.tracers[:, 0]
    residual = np.zeros(3)
    transfer = np.zeros((f.count, 2))
    fraction = np.zeros(f.count + 1)
    fraction[0] = desired[0]
    for i in range(f.count):
        step = Step(
            f.dt,
            float(f.storage[i]),
            float(f.storage[i + 1]),
            float(desired[i + 1]),
            float(f.supply[i]),
            float(k[i]),
            float(capacity[i]),
        )
        for col, state in enumerate(states):
            donor = float(f.incoming[col, i]) if f.supply[i] > 0 else None
            nxt, moved, pair, budget = solve(
                state,
                step,
                float(f.tracers[col, i]),
                float(f.tracers[col, i + 1]),
                donor,
                rule,
            )
            states[col] = nxt
            trace[i + 1, col] = nxt.values(step.v1)
            residual = np.maximum(residual, budget)
            if col == 0:
                transfer[i] = moved, pair
                fraction[i + 1] = nxt.left_fraction
            elif fraction[i + 1] != nxt.left_fraction or tuple(transfer[i]) != (
                moved,
                pair,
            ):
                raise ValueError("Different water motion for the two tracers")
    if not np.isfinite(trace).all() or trace.min() < 0:
        raise ValueError("Invalid endmember")
    if rule == "sealed" and transfer.any():
        raise ValueError("Unexpected flow through a sealed divider")
    if transfer[opening == 0].any():
        raise ValueError("Unexpected flow below crest")
    clock = slice(None, None, 3600 // f.dt)
    sample = trace[clock]
    report = readout(f.tracers[:, clock].T, sample[:, :, 0], sample[:, :, 1], side)
    diff = np.abs(sample[:, :, 0] - sample[:, :, 1])
    moved = transfer[:, 0]
    row = {
        "rule": rule,
        "stage_shift_m": offset,
        "step_s": f.dt,
        "steps": f.count,
        "through_steps": int((f.through > 0).sum()),
        "supply_steps": int((f.supply > 0).sum()),
        "supplied_percent": round(float(100 * f.supply.sum() / f.through.sum()), 5)
        if f.through.any()
        else None,
        "open_steps": int((opening > 0).sum()),
        "left_to_right_m3": round(float(moved[moved > 0].sum()), 3),
        "right_to_left_m3": round(float(-moved[moved < 0].sum()), 3),
        "paired_m3_each_way": round(float(transfer[:, 1].sum()), 3),
        "left_store_min": round(float(fraction.min()), 5),
        "left_store_max": round(float(fraction.max()), 5),
        "left_flow_min": round(float(k.min()), 5),
        "left_flow_max": round(float(k.max()), 5),
    }
    for col, name in enumerate(TRACERS):
        row[name + "_median_gap"] = round(float(np.median(diff[:, col])), 9)
        row[name + "_max_gap"] = round(float(diff[:, col].max()), 9)
        row[name + "_max_vs_mean"] = round(
            float(np.abs(sample[:, col] - f.tracers[col, clock, None]).max()), 9
        )
        row[name + "_readout_shift"] = round(
            float(abs(report[:, col] - f.tracers[col, clock]).max()), 9
        )
    for key, err in zip(("volume", "load", "face"), residual, strict=True):
        row[key + "_error"] = float(f"{err:.5g}")
    return row, trace[:: 900 // f.dt]
