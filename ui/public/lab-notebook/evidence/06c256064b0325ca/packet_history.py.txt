"""Post-packet review never changes the newest measurement or an earlier release."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import scheduled
from frontier import STEP, panels
from innovation_rule import context, options
from packet_cases import FACTORS, MINUTES, packet
from phase_projection import group
from receipts import save
from river_review import SLOTS, ReviewStream
from warning_clock import choose, merge

ROOT = Path(__file__).resolve().parents[1]


def historical(p, available, ids):
    """Compute each historical state anew with no later observation or later report."""
    issued = []
    for j in ids:
        when = int(available[j])
        idx = np.arange(max(0, j - SLOTS + 1), j + 1)
        previous = idx[available[idx] <= when]
        sample = [(int(p.stamp(i)), float(p.x[i])) for i in previous]
        issued.append(ReviewStream().accept(when, sample))
    return {
        "support": np.array([item.supported for item in issued], bool),
        **{
            k: np.array([item.check(v * item.reading) for item in issued], bool)
            for k, v in {"natural": 1.0, **FACTORS}.items()
        },
    }


def regular(p, d, minutes):
    ids = d.front.index
    when = packet(p.stamp(ids), minutes)
    eligible = when <= p.end
    idx = ids[eligible]
    t = when[eligible]
    # Regular reports are monotone, so the earlier observation support is identical.
    if np.any(np.diff(t) < 0):
        raise ArithmeticError("Nonmonotone packet")
    newest = np.r_[np.diff(t) > 0, True] if len(t) else np.array([], bool)
    return idx, t, newest, eligible


def vector(p, d):
    ctx = context(p, d)
    return {
        "support": ctx.support,
        **{
            k: options(ctx, d.value * v)["both"]
            for k, v in {"natural": 1.0, **FACTORS}.items()
        },
    }


def count(p, idx, t, latest, values, excluded):
    scheduled_idx = np.isin(idx, excluded)
    natural = values["natural"]
    elapsed = t - p.stamp(idx)
    if np.any(elapsed < 0):
        raise ArithmeticError("Early receipt")
    agg = {
        "measurements": len(idx),
        "current": int(latest.sum()),
        "scheduled": int(scheduled_idx.sum()),
        "natural": int(natural.sum()),
        "natural_current": int((natural & latest).sum()),
        "supported": int(values["support"].sum()),
        "supported_current": int(np.sum(latest & values["support"])),
        "elapsed_seconds": int(elapsed.sum()),
        "current_seconds": int(elapsed[latest].sum()),
    }
    for case, scale in FACTORS.items():
        select = (abs(p.x[idx] * (scale - 1)) >= 5) & ~scheduled_idx
        event = select & values[case] & ~natural
        agg[case] = {
            "n": int(select.sum()),
            "distinct": int(event.sum()),
            "current": int(np.sum(latest & event)),
            "eligible_current": int(np.sum(latest & select)),
            "unsupported": int(np.sum(select & ~values["support"])),
        }
    return agg


def records(p):
    regular_d = choose(p, STEP)
    synthetic = vector(p, regular_d)
    excluded = regular_d.front.index[scheduled(p, regular_d.front)]
    out = {}
    for minutes in MINUTES:
        idx, t, latest, mask = regular(p, regular_d, minutes)
        out[str(minutes)] = count(
            p, idx, t, latest, {k: v[mask] for k, v in synthetic.items()}, excluded
        )
    d = choose(p, None)
    ready = d.front.available
    idx = np.flatnonzero((np.arange(len(p.x)) > p.start) & (ready <= p.end))
    data = historical(p, ready, idx)
    current = np.isin(idx, d.front.index)
    expected = vector(p, d)
    if not np.array_equal(idx[current], d.front.index) or not all(
        np.array_equal(data[k][current], q) for k, q in expected.items()
    ):
        raise ArithmeticError("Surviving latest mismatch")
    earlier = d.front.index[scheduled(p, d.front)]
    skip = np.union1d(excluded, earlier)
    out["surviving"] = count(p, idx, ready[idx], current, data, skip)
    return out


def study(path):
    reference = json.loads(
        (ROOT / "budget216_offclock_20261230/results.json").read_bytes()
    )["clock"]
    archive = json.loads(
        (ROOT / "budget216_advisory_20261230/results.json").read_bytes()
    )
    groups = {}
    stations = {}
    for p in panels(path):
        report = records(p)
        stations.setdefault(p.site, []).append(report)
        groups.setdefault(group(p), []).append(report)
    overall = merge([v for row in stations.values() for v in row])
    by = {key: merge(values) for key, values in stations.items()}
    for key, r in by.items():
        for k in FACTORS:
            previous = reference["uniform_15m"]["site"][key][k]["five"]
            trial = r["15"][k]
            if previous["n"] != trial["n"] or previous["both_new"] != trial["distinct"]:
                raise ArithmeticError("Earlier challenge mismatch")
        for label, clock in (("15", "uniform_15m"), ("surviving", "surviving")):
            expected = archive[clock]["sites"][key]
            x = r[label]
            if [x["current"], x["supported_current"], x["natural_current"]] != [
                expected["reports"],
                expected["supported"],
                expected["natural"],
            ]:
                raise ArithmeticError("Current count changed")
    gates = {}
    for k in FACTORS:
        tests = []
        for minutes in MINUTES:
            row = overall[str(minutes)][k]
            tests.append(
                row["distinct"] >= 0.9 * row["n"]
                and (
                    minutes == 15 or row["distinct"] - row["current"] >= 0.1 * row["n"]
                )
            )
        gates[k] = all(tests)
    return {
        "totals": overall,
        "groups": {k: merge(v) for k, v in groups.items()},
        "sites": by,
        "gates": gates,
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    print(obj["gates"])
    for h, r in obj["totals"].items():
        print(h, r)
